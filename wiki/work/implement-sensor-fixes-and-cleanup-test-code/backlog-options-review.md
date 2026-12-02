---
title: "Linux mixed-sensor backlog: retrospective and repair options"
type: concept
confidence: medium
grounded_by:
  - wiki/work/implement-sensor-fixes-and-cleanup-test-code/verification.md
  - ../wintap/wintap/core/infrastructure/ProcessResolver.cs
  - ../wintap/wintap/core/infrastructure/EventChannel.cs
  - ../wintap/wintap/core/infrastructure/EventOwnerSelection.cs
  - ../wintap/wintap/core/infrastructure/AttributionRetryQueue.cs
  - ../wintap/wintap/core/infrastructure/DuckDbOperationMetrics.cs
  - ../wintap/wintap/platform/linux/sensor/shared/BaseEbpfSensor.cs
  - ../wintap/wintap/platform/linux/sensor/ebpf/FileOpsSensor.cs
  - ../wintap/wintap/platform/linux/sensor/ebpf/tracers/file_ops_tracer.bpf.c
policy: agent-editable
last_validated: 2026-11-28
repo_scope: cross-repo
implementation_area: data-pipeline
event_domain: cross-domain
audience: mixed
status: draft
source_paths: ../wintap/wintap/core/infrastructure; ../wintap/wintap/platform/linux/sensor
tags: [backlog, retrospective, attribution, design-options]
---

# Outcome and disposition

**Milestone update — 2026-11-29:**
[[wiki/work/implement-sensor-fixes-and-cleanup-test-code/milestone-engineering-report]]
records the subsequent implementation and qualification results. Bounded read reuse
is a measured improvement, but two fresh-state burst cells and a one-worker control
leave original-load coverage/tails unqualified. This page's initial recommendations
remain historical design context; the proposed next bounded synchronous iteration,
structural escalation and effort estimate are pending milestone review.

Recommend a bounded resolver-read amplification repair as the first candidate, with
lifecycle-isolated ingestion as the structural fallback. Process-only is the strongest
immediate restricted-mode evidence. These are recommendations, not implementation
approval, a completed B0 checkpoint, or a claim of repaired capture.

## What the progression establishes

Parent-attribution correctness improved and the corrected lower-load one-hour runs
passed 12,528 pairs combined. That did not qualify the original higher-load pattern.
The versioned oracle, instrumentation smoke, process-only reference, process+file,
process+network and two all-three cells then established a repeatable mixed-load
failure. Process-only passed 7,376 child lifecycle/lineage checks; Network alone is
sufficient to reproduce severe process delay, so FileOps cannot be the sole cause.
FileOps adds its own large sender backlog and prolonged stop. Increasing wait time or
observing empty serializers did not restore upstream completeness. Failed launch
attempts remain excluded; process+file remains forced-stop/incomplete.
<!-- GROUND_TRUTH: wiki/work/implement-sensor-fixes-and-cleanup-test-code/verification.md -->

## Deeper retained-log analysis

Read-only analysis on the development VM normalized reported cumulative DB-lock hold
by elapsed time between diagnostic summaries. Select summary endpoints 240–1,140
seconds after the first resolver maintenance receipt: 15 intervals per cell.

| Cell | Median reported lock hold / elapsed interval |
|---|---:|
| Process-only | 21.41% |
| Process+file (incomplete cell) | 98.17% |
| Process+network | 98.30% |
| All-three | 98.12% |
| Reverse-order all-three | 98.06% |

These are approximate completion-window occupancy estimates, not perfectly clipped
lock-ownership intervals: timers spanning a report boundary and non-atomic counter
snapshots can move work between intervals, occasionally exceeding 100%. The sustained
contrast is stronger evidence than cumulative wait totals alone.

A representative 60-second process+network interval reported 58.98 seconds hold;
historical owner SQL took 39.59 seconds, hash SQL 8.99 seconds and registration SQL
9.78 seconds. The reverse all-three representative interval reported 58.83 seconds
hold, with 27.69 seconds owner SQL, 21.16 seconds hash SQL and 9.31 seconds registration
SQL. Thus identity-read SQL accounts for roughly 82–83% of reported hold in these
selected intervals; these are not whole-run caller shares. Procfs fallback took only
72 milliseconds and 199 milliseconds respectively. Maintenance peaked around nine
seconds in mixed cells versus 120 milliseconds in the process-only cell's recorded
sweeps. Maintenance is an additional stall amplifier, not an explanation for nearly
continuous serialized work by itself.
<!-- SYNTHESIS: retained private VM logs re-read 2026-11-28; metrics definitions grounded in ../wintap/wintap/core/infrastructure/DuckDbOperationMetrics.cs and ProcessResolver.cs -->

Source explains a plausible positive-feedback path: lifecycle and identity reads
share `_dbLock`; active identities publish after synchronous Start persistence;
producer cache misses may call `GetPidHash`; channel misses and individual retries
perform historical resolution; failed final resolution can repeat a hash lookup.
File and Network poller callbacks can therefore wait on the same serialized store
needed to make lifecycle identities available. Delayed births generate more misses
and repeated work. This localizes a saturated shared stage and prioritizes a repair,
but per-stream/unique-event attribution and an intervention are still needed to prove
the feedback loop and classify missing events.
<!-- GROUND_TRUTH: ../wintap/wintap/core/infrastructure/ProcessResolver.cs §RegisterProcess, ResolveProcessAtTime, GetPidHash; ../wintap/wintap/core/infrastructure/EventChannel.cs §TryPopulateCurrentProcessIdentity, SendCore; ../wintap/wintap/core/infrastructure/AttributionRetryQueue.cs §Pump -->

### Correction to earlier counter interpretation

FileOps `self_drop` is intentional rejection of the configured collector PID's own
I/O. It is not workload loss, ring overflow, or evidence that workload payloads were
dropped. Retain the recorded counts as filter accounting only. Zero reported file
ring failures still do not prove lifecycle completeness or full hook coverage.
<!-- GROUND_TRUTH: ../wintap/wintap/platform/linux/sensor/ebpf/tracers/file_ops_tracer.bpf.c §should_drop_self_pid; ../wintap/wintap/platform/linux/sensor/ebpf/FileOpsSensor.cs §InitializeSelfPidFilter -->

## Options

1. **Recommended first candidate: bounded lifetime-aware read reuse.** Reduce
   redundant producer/channel/final-fallback lookups, retain qualified closed
   lifetimes in a bounded cache at Stop, and coalesce unresolved lookup work with
   per-member lifetime validation, deadlines and event/byte limits. Preserve current
   persistence and parent semantics initially. Measure hits versus repeated misses
   before selecting the first single-hypothesis edit. If misses dominate, prioritize
   coalescing; if repeated closed-lifetime hits dominate, prioritize cache coverage.
   Target substantially lower read SQL and lock occupancy with restored lifecycle
   tails—not merely fewer retry attempts. Risk: cache invalidation/PID reuse and
   grouped fairness. This is smaller than redesign, not a guaranteed sufficient fix.
2. **Structural fallback: lifecycle-isolated ingestion.** Copy native payloads into
   bounded queues before enrichment, reserve lifecycle service/capacity, separate
   identity visibility from ordered durable persistence where necessary, and keep
   bulk attribution off the lifecycle critical path. Queueing alone merely relocates
   backlog; shared DB blocking must also be addressed. Requires Wintap design review
   and explicit crash, ordering, persistence-failure and overload semantics.
3. **Immediate compromise: restricted supported collection.** Process-only has the
   strongest original-load evidence, though not all B4 acceptance gates. Lower-rate
   mixed capture has historical process/lineage evidence but no demonstrated full
   file/TCP correctness envelope. Targeted filtering or best-effort bulk output could
   protect lifecycle at the cost of explicitly reduced coverage; neither is presently
   a verified mode. Do not silently change defaults or relabel reduced-load results
   as an original-load pass.

## Decisive next experiment and stopping rule

Do not run another unchanged all-three soak. Use process+network, the cleanly
completed failing isolation, with a same-candidate baseline and one controlled
intervention. Add caller/stream and hit/miss accounting, first-arrival/final-fate
counts and named stop phases. A diagnostic-only bulk durable-lookup bypass can test
whether removing bulk read pressure restores lifecycle while keeping lifecycle
registration and normal process ETL. It intentionally changes ancillary semantics
and cannot pass mixed-data acceptance. Disabling retries alone is weaker: final
fallback reads can replace the work and unknown ownership may increase.

If lifecycle delay and occupancy collapse together, proceed to one bounded B1
candidate and the prescribed original-load comparison. If not, reject resolver-read
amplification as a sufficient explanation and use thread/CPU evidence to choose the
next stage rather than adding more cache variants. Independent kernel/managed/output
accounting and staged detach/drain remain required regardless of throughput outcome.
Never restore timed native-resource cleanup while callbacks can still access memory.
<!-- SYNTHESIS: proposed causal intervention; not executed or approved by this review -->

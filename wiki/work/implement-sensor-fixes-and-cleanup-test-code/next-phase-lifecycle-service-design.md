---
title: "Next Phase: Durable Lifecycle Service Design Checkpoint"
type: concept
confidence: medium
grounded_by:
  - wiki/work/implement-sensor-fixes-and-cleanup-test-code/designer-update-closed-lifetime-reuse.md
  - wiki/work/implement-sensor-fixes-and-cleanup-test-code/verification.md
  - ../wintap/developer_docs/audits/lmb-02-closed-lifetime-reuse.md
  - ../wintap/wintap/core/infrastructure/ProcessResolver.cs
  - ../wintap/wintap/core/infrastructure/EventChannel.cs
  - ../wintap/wintap/core/infrastructure/DuckDbOperationMetrics.cs
policy: agent-editable
last_validated: 2026-11-29
repo_scope: cross-repo
implementation_area: data-pipeline
event_domain: cross-domain
audience: mixed
status: draft
source_paths: wiki/work/implement-sensor-fixes-and-cleanup-test-code; ../wintap/wintap/core/infrastructure
tags: [feature-work, design-checkpoint, backlog, attribution, durability]
---

# Next phase: durable lifecycle service design checkpoint

## Review disposition

Accept rejection/withdrawal of the tested `lmb-02` implementation and retain `lmb-01`
plus the measurement/tooling improvements. In the repeat, identity SQL fell by
1.678 s while other/population-inclusive SQL rose by 4.301 s; summed reported SQL
rose from 21.186 to 24.598 s (about 16%). Coverage and receipt tails regressed.
This is adequate evidence not to retain the candidate, without claiming every loss
was caused by population queries. Test/publish restoration to the frozen baseline
hash is appropriate closeout evidence.

The four cells do **not** prove a structural rewrite is necessary. Baseline repeat
has zero checked gaps/refusals and receipt maxima below four seconds, while the first
baseline has three missing Writes/Deletes. Earlier one-worker failures were much
worse. Short-run variability and different input/background timing matter. Neither
one successful baseline nor one failed candidate establishes a reliable envelope.
<!-- GROUND_TRUTH: wiki/work/implement-sensor-fixes-and-cleanup-test-code/designer-update-closed-lifetime-reuse.md §Evidence for the decision; ../wintap/developer_docs/audits/lmb-02-closed-lifetime-reuse.md -->

## Selected next scope and budget

**Proceed to structural design plus narrowly targeted attribution, not another cache
repair or immediate asynchronous-persistence implementation.** Wintap owns any
diagnostic source and instruction/audit; Analytics owns this design/handoff record.
The implementor should prepare the corresponding Wintap instruction through its
existing workflow before instrumentation edits/captures.

Use **at most 90 minutes elapsed** for this checkpoint, entirely within the original
six-hour outer deadline **2026-11-29 23:28:46 UTC**. Record actual start/end; no clock
reset or automatic extension. If less than 90 minutes remains, reduce scope and
return explicit unknowns. Stop collectors and preserve evidence before the deadline.
Unused time is not authorization for a new architecture or another repair iteration.

| Elapsed | Deliverable |
|---|---|
| 0–20 min | Reconcile frozen artifact/configuration and retained four-cell timelines; map registration/read callers and identify measurement gaps. |
| 20–55 min | Minimal diagnostic changes if needed, focused checks, and at most two fixed 35-batch bursts using unchanged behavior. Scope instrumentation to the burst and immediate recovery so trace budgets survive startup. |
| 55–75 min | Cost budget, state/ownership diagram, design alternatives and failure/ordering contract. |
| 75–90 min | Select the smallest justified implementation slice or return insufficient evidence; update handoff/verification and stop safely. |

No repeated unchanged long soak, DuckDB upgrade, worker retuning, cache variant,
retry/queue enlargement or package/default change belongs in this phase. Existing
249-test baseline applies; rerun relevant tests for diagnostic changes and report
anything not run. This checkpoint's success is a defensible design decision, not a
telemetry qualification pass.

## Questions the measurement must answer

1. **Where does each burst lifecycle event wait?** Measure callback entry, resolver
   request, outermost lock acquisition, durable mutation completion and identity
   publication. Keep occurrence/receipt timestamps distinct from these stages.
2. **How much serialized service is unavoidable?** Break registration into fork,
   exec, Refresh, Stop and reconciliation; count SQL statements/transactions and
   service tails, separating necessary writes from repeated equivalent work. Do
   not sum enclosing registration timers with nested SQL timers.
3. **Who delays it?** Attribute outermost wait/hold to lifecycle, owner read, retry,
   fallback and maintenance. Reentrant acquisitions are nested work, not additional
   lock occupancy. Observe one-second burst/recovery windows, not just minute totals.
4. **Can priority alone suffice?** Estimate the idealized lifecycle-only serialized
   service demand during the 128-pair burst, including background lifecycle work,
   against the original p99 <2 s / max <5 s registration objectives. Report this as
   a bound/estimate, not a predicted pass. If lifecycle work alone exceeds the budget,
   scheduling cannot be the whole solution.
5. **Where do controlled file/TCP observations disappear?** Use bounded, private
   diagnostic correlation through owner lookup/retry, Esper projection and output.
   Retries retain the original diagnostic identity. Record trace loss and unknown
   kernel/hook gaps; do not equate refusal attempts with unique missing events.

Start with retained evidence. For fresh cells preserve the restored baseline hash,
one DuckDB worker, opt-in readiness/barrier, tracing budget, normal ETL and zero
post-workload wait. Use captured boot metadata and fixed 35 batches/672 pairs; record
burst duration, actual rates and background/Refresh activity. Compare diagnostic
overhead if a traced run changes behavior. If no failure occurs in two cells, use
them for timing only and report non-reproduction; do not increase load to manufacture
an original-load failure or silently keep testing beyond the bound.

## Design direction and selection rule

**Preferred candidate to evaluate: a bounded single-owner resolver service with
explicit lifecycle scheduling, preserving successful persistence before publication.**
This replaces uncontrolled competition for a shared lock with an explicit service
policy; it is not merely a larger FIFO. Evaluate it against the simpler current
synchronous path using measured demand before selecting implementation.

Required design elements:

- Fast copy of native records into owned bounded memory if poller isolation is
  needed. No native pointer survives its callback. A queue admission acknowledges
  capture only, not durable registration or downstream delivery.
- A serialized mutation owner commits lifecycle work, publishes validated identity,
  then releases eligible downstream work. Durable means the configured database
  commit boundary; state its crash guarantees, not an assumed power-loss guarantee.
- Separate lifecycle and bulk admission budgets with explicit entry/byte limits.
  Lifecycle gets reserved service; bulk gets a nonzero bounded service quota so
  priority cannot fix process latency by starving file/network output. Select numeric
  quotas from measured costs and declare maximum nonpreemptible DB operation time.
- Preserve arrival ordering of mutations for a lifetime and existing event-time
  handling of cross-sensor races. Do not assume PID identifies a lifetime or that
  different kernel rings provide a global order. Reads must validate the requested
  lifetime against committed state.
- Reads must not re-enter the service synchronously while holding its own execution
  context. Notifications/retry wakeups occur outside mutation locks; define how
  parent/history lookups avoid cycles and Stop processing avoids head-of-line blocking.
- Keep existing telemetry payloads, event times, parent rules and individual retry
  deadlines. Shared Windows behavior remains unchanged unless separately designed.

**If write service itself exceeds the budget:** compare bounded ordered transaction
batching or removal of provably redundant mutations before recommending this service.
Specify maximum batch size/time, deterministic same-lifetime ordering, atomic commit,
failure/rollback and post-commit publication. Batch visibility cannot precede commit.
Do not bundle batching and service isolation into the first implementation trial.

**Do not select speculative in-memory identity before persistence.** That changes the
durability contract and requires a separate explicit human decision. Likewise,
separate reader connections are an alternative requiring snapshot visibility and
connection-thread-ownership analysis, not a free concurrency improvement.
<!-- SYNTHESIS: design alternatives for review; no implementation, numeric service quota, or performance result claimed -->

## Frozen correctness and failure contract

| Scenario | Required behavior / test specification |
|---|---|
| Start/exec/Refresh | Preserve actual birth and current metadata rules; identify commit/publication points; redundant work may be removed only with equivalent externally visible state. |
| Stop before Start; late parent | Preserve pending-exit and parent-repair semantics; never invent birth or parent hash. Later reads honor the stored lifetime interval. |
| PID reuse / late telemetry | Select by event-time lifetime; invalidation/generation handling prevents cross-lifetime identity assignment. |
| SQL failure / retry | No new identity from failed mutation; explicit error/outstanding state. Retrying cannot double-apply a semantic transition or silently drop its event. |
| Retention / maintenance | Coordinate mutation and cache invalidation; bounded work per turn and documented retention behavior under load. |
| Queue/byte capacity | Explicit admission failure/drop classification; no silent drop or unbounded fallback. Controlled 1x workload must have zero overflow. |
| Fairness | Lifecycle and each bulk stream progress under noisy-owner load; waiting work cannot reset original deadlines. |
| Crash/restart | Committed identities recover under existing database guarantees; uncommitted/volatile queue work is not claimed durable. Persisted run/session gaps identify unclean shutdown limits. |
| Shutdown | Quiesce producers, drain readable kernel records, complete queued commits/publication, attribution, windows and serializers in order. Timeout reports incomplete stage; never free memory still referenced by callbacks. |

The design must name the owner of every state transition and counters for accepted,
committed, published, delivered, rejected/lost and outstanding work. A successful
managed drain alone cannot close unknown kernel or output gaps.

## Required return and implementation gate

Return in the existing feature folder:

1. A concise measured burst cost table with stage tails, demand/throughput, missing
   evidence and the scheduling-versus-write-capacity conclusion.
2. State/sequence diagram and alternatives table: current path, priority service,
   bounded batching/redundant-write reduction, and separately deferred speculative
   visibility. Include memory bounds, fairness and native callback ownership.
3. The smallest proposed implementation, files affected, opt-in/rollback boundary,
   focused failure/race tests, source/native test commands and estimate. Performance
   claims must be falsifiable before coding.
4. A next-tranche instruction draft linked from the handoff, with **ready for review**
   or **blocked on specified evidence/decision**. No immediate architecture deployment.

Only after that implementation is reviewed should behavior changes resume. First
qualification is repeated fixed-burst baseline/candidate comparisons requiring
supported operation coverage, conflict-free identity, zero controlled refusals/
exhaustion, direct registration tails, bounded memory and explicit shutdown outcomes.
Passing those unlocks the two 20-minute cells; stop-under-load, aged-state/resource
plateau, kernel accounting, one-hour target captures and applicable Windows tests
remain feature gates. Caldera validation is a later integration check, not their
replacement. No new commit/push authorization is implied.

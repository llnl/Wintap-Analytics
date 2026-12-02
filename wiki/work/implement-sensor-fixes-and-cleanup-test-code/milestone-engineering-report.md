---
title: "Milestone Engineering Report: Linux Mixed-Sensor Backlog Repair"
type: concept
confidence: medium
grounded_by:
  - wiki/work/implement-sensor-fixes-and-cleanup-test-code/dev_handoff.md
  - wiki/work/implement-sensor-fixes-and-cleanup-test-code/verification.md
  - wiki/work/implement-sensor-fixes-and-cleanup-test-code/backlog-options-review.md
  - ../wintap/developer_docs/audits/lmb-01-bounded-identity-read-coalescing.md
  - ../wintap/wintap/core/infrastructure/ProcessResolver.cs
  - ../wintap/wintap/core/infrastructure/ProcessLookupSnapshotCache.cs
  - ../wintap/wintap/core/infrastructure/EtlShutdownBarrier.cs
  - ../wintap/devtools/linux_mixed_interval_readback.py
  - wiki/work/implement-sensor-fixes-and-cleanup-test-code/observer-sensitivity-return.md
policy: human-review-required
last_validated: 2026-11-29
repo_scope: cross-repo
implementation_area: data-pipeline
event_domain: cross-domain
audience: mixed
status: draft
source_paths: wiki/work/implement-sensor-fixes-and-cleanup-test-code; ../wintap/wintap/core/infrastructure; ../wintap/devtools
tags: [milestone, engineering-report, backlog, attribution, qualification, feature-work]
---

# Milestone Engineering Report: Linux Mixed-Sensor Backlog Repair

**Report date:** 2026-11-29

**Disposition:** measured improvement retained; original burst envelope **not qualified**.

**Review requested:** alpha candidate and remaining installation/qualification gates.
The human-authorized narrow live-fallback guard is implemented; queue repair and broad
observation are deferred, not the next automatic investigation.

<!-- REVIEW NEEDED: reviewers should confirm the proposed qualification tiers, next-iteration checkpoint and estimates. This report is not implementation, release or deployment authorization. -->

## Executive assessment

### Additional CALDERA test — latest disposition

<!-- REVIEW NEEDED: installed alpha has expected Write missing at path; review moderate-confidence FD redirection explanation before release. -->
Explicitly disposable Ubuntu arm64 apt/systemd install/restart test now complete;
two cells pass 5/5 CALDERA steps, 18/18 process lifecycles and parent identity edges.
Installed payload Write absent under any owner, exact-size shell Write appears at
pipe target. Moderate-confidence callback FD redirection/path race, no syscall-level
proof; no repair or completeness promotion. Prior pending-install statements are
historical. [[wiki/work/implement-sensor-fixes-and-cleanup-test-code/caldera-graph-coverage-return]].

### Alpha candidate wrap-up

<!-- REVIEW NEEDED: review exact dirty-source/package artifacts, partial acceptance and human release prerequisites. -->
Native **271/271**, frozen Ubuntu arm64 self-contained Release `.deb`, experimental
observers/upload adapters off. Live-start hash fallback now rejects references before
that live birth (collector UTC FILETIME), preserving historical precedence and valid
fallback. This correctness finding is independent of the captured sentinels. Full
disposable package-manager/systemd installation gate remains pending; extracted payload
has readable three-stream output and preserved prior output/agent state, but controlled
oracle failed 0/32 and a further restart was tool-timeout interrupted. Partial smoke
is not a passed acceptance gate. Release/restoration guidance and bounded existing-diagnostics
plan: [[wiki/work/implement-sensor-fixes-and-cleanup-test-code/alpha-candidate-return]].
No commit, push, real alpha deployment or original-burst promotion. The following
contract/audit subsections preserve historical pre-wrap-up checkpoints.

### Deterministic contract update

Native **266/266** passes. Actual queue/resolver/fallback tests reproduce initial
overflow at attempt 0 and dequeued retry displacement at attempt 1 by a competing
arrival, without exhaustion. Collection policy remains unchanged; a small fallback
helper extraction avoids mocking its identity assignments. Real hash/Unknown name
can arise after intervening registration or live-start fallback, including a distinct
predating-live-birth correctness concern. None identifies the captured sentinel rows'
exact admission path. Proposal: retain bounded admission ownership through in-flight
callbacks; not implemented and not a cure for first-arrival overflow. No capture or
promotion. Full state table:
[[wiki/work/implement-sensor-fixes-and-cleanup-test-code/unknown-owner-timing-contract-return]].

### Latest identity-independent audit

**The original seven Write/four Delete gaps are delivered unknown-owner output,
not absent file output.** Each has one same-PID, lifetime-compatible exact path/
activity row. Two TCP gaps have unknown-owner endpoint candidates; unique connection
correspondence remains ambiguous because ephemeral-port evidence is missing and raw
TCP first/last timestamps project receiveTime, not kernel event time. Expected child
lifecycle and final closed process/parent state exist; earlier lookup-time visibility
is unproven. An earlier baseline corroborates six unknown-owner file gaps.

Native Python **10/10 fixtures pass**, including two new audit fixtures; C# 257/257
is the prior checkpoint, not a new rerun. Original exact-identity checks still fail
and qualification remains open. Next review is focused refusal/fallback/registration
timing, not broad observer expansion. No repair, live capture or promotion selected.
Per-gap results and prerequisites:
[[wiki/work/implement-sensor-fixes-and-cleanup-test-code/failed-output-identity-audit-return]].
Earlier observer/localization results below retain their original exact-oracle scope.

### Latest report update — operation localization and observer sensitivity

**Original burst qualification remains open.** Operation-aware readback and captured
boot validation are improved, but no missing controlled event was reliably traced.
The reviewed observer investigation is complete; its four-additional-cell cap is
reached. No collector remains running and no collection repair is selected.

| Diagnostic group | Checked file activity / TCP owner result | Evidence disposition |
|---|---|---|
| Original trace-off control | Seven Writes/four Deletes missing; TCP 670/672; file/TCP refusals 40/22 | Failing cell has no managed trace; last missing-event stage unknown |
| Original trace-on | Activities complete; TCP 672/672; zero refusals | Complete accepted trace, no failure to localize |
| Frozen reverse trace-on/off pair | Both activity checks complete; TCP 672/672; zero refusals | Variability remains; observer causality not established |
| Compact trace-on/off pair | Both activity checks complete; TCP 672/672; zero refusals | Compact trace overflows; cannot establish absence-based fate |

All six cells use fixed 35 batches/672 pairs and the original rate controls, one
worker, normal ETL, readiness/barrier and zero post-workload wait. Actual burst
rates range **189.96–199.58 pairs/s**, so arguments alone do not establish identical
offered load. Five cells pass presence; this does not erase the failing control or
establish exactly-once, lineage, successful-byte or endpoint/time conservation.
Start/Stop receipt p99 remain above two seconds; these are not direct successful
registration measurements. All stops are clean, **4.57–7.09 s**, with zero exits.

Latest native suite **253/253**, zero failures/skips, plus **six native Python
fixtures**; isolated publish succeeds. Readback now checks individual activities,
unknown-hash managed EventId chains, captured boot prerequisites, identity conflicts
and actual parsed record/sequence consistency. Actual mutation markers distinguish
statement completion from bare `register-return`, not crash durability. Aggregation/
projection objects are not automatically linked by the managed-message EventId.

The frozen reverse trace exported **167,927 complete accepted records** and about
**97.94 MB** before summary. Shared-gate work and substantial I/O are demonstrated
observer costs, not causal proof. Compact mode defers output and moves cheap scope
checks ahead of admission, but its **32,768-record** buffer filled with **84,606
diagnostic refusals**; disarm metadata was not retained. Output completed without
I/O errors/truncation. This is an explicit diagnostic coverage failure, not telemetry
loss. Compact tracing is not qualified or promoted; accepted records still take a
shared gate, scope includes background traffic and boundary metadata lacks a reserve.

**Next review boundary:** reduce admitted stage volume and scope, with workload ports
known before traffic, bounded relevant-lifecycle correlation and reserved arm/disarm/
shutdown evidence. Preserve unresolved-owner evidence and test memory, overflow,
freeze/flush and export completeness before further captures. Do not select resolver,
retry-capacity, batching or Esper/serializer changes without a failed-event boundary.
Provisional diagnostic design/test effort: **half to one engineering day**, excluding
new capture/qualification scope and requiring approval. Earlier broad delivery ranges
remain historical, not revised commitments. The old exact-cutoff wording is superseded
by human approximate-window guidance; no extension was needed for this investigation.

Full ordered cells, hashes, trace bounds and precise blocker:
[[wiki/work/implement-sensor-fixes-and-cleanup-test-code/observer-sensitivity-return]].
No further run, commit/push, defaults, installed-package/service replacement or deployment.

### Subsequent experiment results — 2026-11-29

The reviewed follow-ups have not qualified the original burst envelope:

- Closed-lifetime reuse was rejected and withdrawn after its repeat missed six TCP
  owners, 15 Writes and 14 Deletes and reported 93/76 file/TCP refusals. Restoration
  passed 249/249 tests and matched the instrumented baseline publish hash.
- Two structural-attribution cells exposed substantial lifecycle work and reproduced
  coverage/refusal failures. Their observer ended after lock release; reported scope
  durations are **not physical occupancy** or a rigorous capacity bound. Neither
  priority-only sufficiency nor batching necessity is established.
- Fork conflict-no-op `RETURNING` feasibility passed file-backed completion/visibility/
  reopen checks. Production-shaped insertion was faster, duplicates roughly three
  times slower; inferred mix-weighted savings were only 0.09–0.10 s across 534 calls.
  The prototype was deferred before collector implementation. At that checkpoint,
  native suite **251/251 passed**, zero failures/skips; this is not workload qualification.

No new collector behavior/default/deployment is promoted by these follow-ups. The
original milestone improvement remains retained, evidence gaps remain open, and
the next scope awaits designer decision. Earlier effort ranges remain historical
projections, not approval or updated delivery commitments. Detailed results and
unrun gates: [[wiki/work/implement-sensor-fixes-and-cleanup-test-code/verification]];
design return: [[wiki/work/implement-sensor-fixes-and-cleanup-test-code/lifecycle-service-checkpoint-return]].

This spike materially reduced resolver read amplification, restored lifecycle presence
in several mixed-load captures and reduced shutdown from minutes to seconds. It also
produced independent workload/readback tools and separated startup readiness and TCP
projection-window residue from sustained-load backlog.

However, two fresh-state burst tests reproduced severe delays, missing file/TCP
observations and retry refusals/exhaustion. A one-worker resolver configuration
improved recovery but still failed latency and coverage. The bounded lookup repair
is useful, but **does not reliably sustain the original workload's burst envelope**.

The investigation can be closed as a measured, partial milestone. A qualified
implementation requires further repair and end-to-end accounting, not another
presence-only passing soak. Estimated remaining effort is **11–21 engineering days
(roughly 2–4 working weeks)** if bounded synchronous repairs suffice; approximately
**4–7 working weeks total from this checkpoint** if structural isolation is required.
These estimates are projections, not commitments or elapsed-time measurements.
<!-- SYNTHESIS: assessment from retained comparisons in verification.md; estimates are engineering judgment, not measured source facts. -->

## 1. Starting point and scope

The active assignment was to repair severe Linux lifecycle backlog under mixed
process/file/network collection while preserving the preceding parent-attribution
milestone. It was not a general sensor rewrite or a package-release exercise.

The controlled source baseline was `318f14e`. The original workload was **16
parent/child pairs per batch, 128 every twentieth batch, three-second inter-batch
pause, acknowledged file/TCP activity and five-minute process Refresh**. Normal
Esper/ETL remained part of the qualification contract.

| Baseline cell | Retained outcome |
|---|---|
| Process-only | 7,376 lifecycle/lineage checks passed |
| Process + network | 4,067/7,456 complete lifecycle/lineage assertions; receipt delays reached roughly six minutes; shutdown 99 s |
| All three sensors | 2,649/7,472 complete lifecycle/lineage assertions; shutdown 8m29s |
| Reverse-order all-three | 2,737/7,488 complete assertions; shutdown 9m06s |
| Process + file | Workload completed; FileOps shutdown stalled and required forced termination |

The repeated mixed-load failures, contrasted with process-only, established a
real backlog problem. They did not initially identify missing events' exact stage.
<!-- GROUND_TRUTH: wiki/work/implement-sensor-fixes-and-cleanup-test-code/dev_handoff.md §B0; wiki/work/implement-sensor-fixes-and-cleanup-test-code/verification.md §B0 cells -->

**Ownership and boundaries:** Wintap owns sensor/resolver/ETL implementation and
its instruction/audit records. Wintap-Analytics hosts analysis and this wiki. Linux
packaging infrastructure is supporting context, not the primary implementation.
Source changes and evidence remain uncommitted; no installed package/service
replacement, default promotion, commit, push or deployment is claimed.

**Local milestone commit update:** the human subsequently authorized cross-repo
milestone commits. Wintap implementation/tools/tests and its instruction/audit are
recorded in **`8f25193`**, based on tested baseline `318f14e`, on
`feature/implement-sensor-fixes-and-cleanup-test-code`. The divergent prior feature
tip was preserved under an archive branch rather than merged into tested code.
This report and related wiki records accompany that source checkpoint. Historical
no-commit statements describe the diagnostic phase; the milestone commit does not
close review/qualification gates or authorize push, defaults or deployment.

## 2. What changed and what was learned

### Measurement and independent evidence

The spike added versioned workload/oracle and readback tools; resolver SQL/lock,
poller and retry diagnostics; bounded attribution tracing; and process/VM resource
sampling. Identity checks join PID with independently observed birth, rather than
PID alone. Operation-level analysis distinguishes any-operation path presence from
specific Write/Delete coverage.

Measurement limits remain: trace budgets saturated early in longer diagnostics;
aggregate/nested timing scopes are not exact physical lock occupancy; attempts are
not unique events; unavailable kernel counters are not zero. Raw capture manifests
and evidence remain private. This report uses aggregate results and repository-relative
citations only.
<!-- GROUND_TRUTH: ../wintap/devtools/linux_mixed_process_readback.py; ../wintap/devtools/linux_mixed_trace_readback.py; ../wintap/devtools/linux_mixed_interval_readback.py; ../wintap/devtools/linux_mixed_candidate_run.py -->

### Bounded resolver lookup reuse

Candidate `lmb-01` bounds Linux identity-read snapshots to **2,048 PIDs × 16
lifetimes**, with 100 ms expiration, event-time containment, lifecycle/maintenance
invalidation and truncated-history SQL fallback. It coalesces reads, not telemetry.
Synchronous registration, parent rules, payloads/timestamps and retry bounds remain.

| Matched all-three steady-window measure | Baseline | Lookup candidate |
|---|---:|---:|
| Identity-read SQL calls | 686,156 | 78,853 |
| Identity-read SQL time | 728.02 s | 118.91 s |
| Median reported resolver hold ratio | 98.1% | 34.1% |

Candidate process+network and all-three runs passed **7,392/7,392** and
**7,376/7,376** lifecycle/lineage presence checks, respectively. Shutdown took
3.46 s and 8.58 s. The intervention supports read amplification as a major backlog
mechanism, but not the exclusive cause or full downstream completeness.
<!-- GROUND_TRUTH: ../wintap/wintap/core/infrastructure/ProcessLookupSnapshotCache.cs; ../wintap/wintap/core/infrastructure/ProcessResolver.cs; wiki/work/implement-sensor-fixes-and-cleanup-test-code/verification.md §lmb-01 comparisons -->

### Readiness and shutdown boundaries

Early workload launch could precede ETL callbacks. Explicit readiness gating
recovered file-path presence in a diagnostic comparison. Missing final-batch TCP
owners were consistent with unexpired ten-second Esper contexts; an explicit
pre-stop wait recovered presence but did not qualify shutdown.

The existing opt-in readiness/shutdown-barrier paths were then tested without a
pre-stop wait. A short probe retained **97,168 trace records with zero refusals or
errors**, verified readiness before collector startup and producer stop/retry flush
before synchronous window advancement. Advancement emitted **146 TCP projection
rows**, followed by all nine callback sets joining at zero active callbacks and
serializer/ETL completion.

A 20-minute opt-in all-three run passed **7,392 lifecycle/TCP-owner** and
**29,568 file owner/path** presence checks, with 6.68 s shutdown and zero pre-stop
wait. It still had 27 file/8 TCP retry capacity refusals, rising RSS, approximately
12-second receipt tails and operation gaps. Existing shared readiness/barrier tests
were linked into the native Linux suite: **249/249 passed**, zero skips/failures.
Default readiness/barrier behavior remains unchanged.
<!-- GROUND_TRUTH: ../wintap/wintap/core/infrastructure/EtlShutdownBarrier.cs; ../wintap/wintap/core/etl/WintapETL.cs; ../wintap/tests/Lintap.Tests/Lintap.Tests.csproj; wiki/work/implement-sensor-fixes-and-cleanup-test-code/verification.md §Opt-in readiness/barrier results -->

### Residual burst failures and worker sensitivity

| Fresh-state diagnostic | Pairs | Lifecycle presence | TCP owners | File owner/path pairs | Start / Stop max receipt delay | Shutdown |
|---|---:|---:|---:|---:|---:|---:|
| Original worker configuration | 672 | 672/672 | 413/672 | 2,108/2,688 | 28.96 / 31.08 s | 19.20 s |
| Pressure-instrumented repeat | 672 | 672/672 | 396/672 | 1,826/2,688 | 36.27 / 29.40 s | 26.59 s |
| One resolver worker | 656 | 656/656 | 627/656 | 2,606/2,624 | 16.30 / 16.52 s | 6.88 s |

All used the original workload pattern, opt-in readiness/barrier, no pre-stop wait
and tracing off. The one-worker cell completed one fewer normal batch, so this is
not a perfectly equal event-count comparison. Configuration/scheduling differences
and timing completion windows limit causal inference.

The pressure repeat averaged approximately **28% aggregate CPU busy** during burst
recovery, with roughly one collector core, zero reported steal/memory pressure and
nonzero I/O pressure. This does not support whole-system CPU/memory saturation as
the sole explanation; storage or host scheduling effects are not excluded.

The one-worker cell reduced file/TCP refusals to **530/283**, but TCP still exhausted
89 attempts. All its absent payload activities localized to burst batch 19:
64 Writes and 61 Deletes, among other gaps. In the longer opt-in cell, four missing
Writes and five Deletes coincided with the worst late 128-pair burst.
<!-- GROUND_TRUTH: wiki/work/implement-sensor-fixes-and-cleanup-test-code/verification.md §Fresh-state burst and one-worker results; ../wintap/devtools/linux_mixed_interval_readback.py -->

**Interpretation:** aged state is not necessary for failure. Snapshot reuse and
worker tuning improve measured behavior but do not remove the burst bottleneck.
The shared resolver is still a strong candidate capacity limit. Negative hash
lookups and mutation-safe closed-lifetime reuse merit review before structural
changes. No missing activity is classified solely from aggregate retry totals.
<!-- SYNTHESIS: contrasts above plus ../wintap/wintap/core/infrastructure/ProcessResolver.cs §GetPidHash, RegisterProcess, ResolveProcessIdentityAtTime -->

## 3. Definition of completion and qualification

### Tier A — Completed investigation milestone

A reviewable causal/limits report, retained pass/failure comparisons, reproducible
tools, explicit supported/unsupported envelope and a justified bounded next repair
or structural escalation. **This report is the proposed Tier A closeout artifact;
review is pending.** Closing the investigation does not claim the collector is fixed.

### Tier B — Development-qualified implementation

The following are proposed engineering targets from the handoff, not existing
product guarantees. Reviewers should freeze definitions before further qualification,
not relax them retrospectively after a failure.

| Gate | Required evidence | Current disposition |
|---|---|---|
| Identity/lineage | All expected parent/child/fork/Stop observations and applicable lineage; no fabricated birth or PID-reuse cross-link | Tested presence improved; broader race/exact observation accounting incomplete |
| File/TCP correctness | Supported controlled observations, ownership and aggregate counts reconcile; hook limits explicit | Fails burst coverage/operation gates |
| Byte semantics | Reconcile supported requested-at-entry/aggregation semantics against the oracle; distinguish successful transfer from requested bytes | Incomplete; requested-byte probes cannot prove successful-transfer conservation |
| Latency | Occurrence-to-registration p99 <2 s, max <5 s after declared startup rundown; validated clock mapping and separate callback/receipt delay | Not qualified; receipt metrics are not direct registration measurements |
| Recovery | No growing queue age/depth; baseline-range recovery within 30 s after bursts | Incomplete; severe fresh burst recovery episodes |
| Accounting | Zero unexplained gaps/overflow and zero controlled-workload refusal/exhaustion at 1× | Fails/incomplete; aggregate refusals not assigned to individual events |
| Resources | Bounded queues/caches and RSS/retained-byte plateau across repeated load/recovery and retention cycles; CPU/GC reported | Bounds present; plateau/GC qualification incomplete |
| Shutdown | Every kernel-to-Parquet stage accounted for; explicit failure outcomes; safe native lifetime; no forced termination; within 90 s | Short managed barrier proof passes; kernel drain/fault/stop-under-load gates incomplete |
| Repeatability | Two passing 20-minute original-load development captures, aged-state and stop-under-load tests, bounded rate ramp and recovery | Not met; presence-only captures do not count as full passes |
| Regression | Current 249 native Linux tests plus relevant new race/failure tests; applicable shared-platform checks | Current Linux suite passes; future edits require revalidation |

The rate ramp should cover 0.5×/1×/1.5×/2×, stop at the first clear overload,
then measure 1× and idle recovery. Overload may have explicit loss; it must not be
relabeled as a passing 1× result. Cover PID reuse, Stop-before-Start, repeated exec,
late parent, no birth, noisy-owner fairness, retention and pending-retry shutdown.
<!-- GROUND_TRUTH: wiki/work/implement-sensor-fixes-and-cleanup-test-code/dev_handoff.md §B3, B4, Acceptance gates -->

### Tier C — Broader platform and release qualification

One-hour original-load mixed captures on each authorized disposable target, matched
manifests and independent readback. Native Windows acceptance remains separate.
Target work requires separate authorization; Tier B does not authorize package
replacement, default promotion or deployment. Release work is outside this estimate.

## 4. Proposed next decision and stopping rule

Allow **one further tightly scoped bounded synchronous repair iteration**, subject
to review, with a **3–5-engineering-day decision checkpoint**:

1. Freeze stage/clock and supported-operation definitions; measure lookup competition.
2. Review mutation-safe closed-lifetime reuse and qualified-negative hash fallback.
3. Preserve synchronous durable registration, parent/lifetime rules, payloads,
   deadlines, bounds and native-resource safety; test ordering and SQL failures.
4. Run the failing burst first, then the original 20-minute comparison. Require
   operation completeness, retry outcomes and tails to improve together.
5. If shared-stage saturation remains or correctness becomes complicated, stop cache
   tuning and take the structural isolation design/instruction checkpoint.

The original plan allows up to three source-repair iterations after B0. Configuration
and readiness diagnostics must not become an unlimited substitute for that bound.
Queue enlargement, longer waits, worker-default promotion and unchanged soaks alone
are not acceptance repairs. Asynchronous persistence is a separate architectural
tradeoff requiring ordering, durability/crash, overload and failure semantics.
<!-- SYNTHESIS: proposed next checkpoint based on measured failures; not new implementation authorization. -->

## 5. Projected remaining effort

Assumption: one engineer-equivalent, available native Linux development environment,
timely review and no unrelated scope expansion. Estimates include implementation,
tests, failed comparisons, analysis and documentation—not capture runtime alone.

| Work package | Engineering days |
|---|---:|
| Consolidate evidence, freeze definitions, approve next bounded hypothesis | 1–2 |
| Mutation-safe reuse/reduced lookup competition, correctness tests and comparisons | 3–6 |
| Supported-operation and kernel/managed accounting, failure/shutdown-race tests | 3–6 |
| Repeatability, aged-state/plateau, rate ramp and stop-under-load qualification | 3–5 |
| Final review, durable documentation and handoff | 1–2 |
| **Bounded synchronous path total** | **11–21** |

**Planning range: roughly 2–4 working weeks from this checkpoint.** The 3–5-day
decision checkpoint is part of this total, not additional effort. Dependencies and
failed qualification reduce the benefit of overlapping work.

If lifecycle isolation or ordered/batched persistence is required, re-estimate at
approximately **4–7 working weeks total from this checkpoint**, including design
review and fresh qualification. This is an alternative total, not an additional
4–7 weeks on top of the bounded path. Confidence is lower until the structural
ordering/durability design is agreed.

Broader target qualification adds approximately **2–4 engineering days plus target
availability**, assuming no platform-specific failures and explicit authorization.
These ranges do not include package deployment, production acceptance or all-platform
release testing. Successful-transfer byte conservation, if requested beyond current
probe semantics, would require a separate instrumentation scope and re-estimate.
<!-- SYNTHESIS: provisional engineering estimates; not a delivery commitment, measured duration or approval. -->

## 6. Reviewer questions and requested disposition

- Is Tier A sufficient to close this spike as a partial milestone while leaving
  implementation qualification open?
- Are Tier B targets and supported-hook/byte semantics appropriate and measurable?
- Is one additional bounded synchronous repair the right next step, or is the
  measured competition sufficient to proceed directly to structural design?
- Are the 3–5-day checkpoint and 2–4-week/4–7-week planning ranges reasonable?
- Which broader target/platform gates should be funded and separately authorized?

Record reviewer decisions and any changed scope in the existing work artifacts.
Until then, this report remains **draft / human-review-required**. No acceptance,
default promotion, release, commit or deployment decision is implied.

## Related evidence and plans

- [[wiki/work/implement-sensor-fixes-and-cleanup-test-code/verification]] — detailed measured results, retained failures and evidence limitations.
- [[wiki/work/implement-sensor-fixes-and-cleanup-test-code/dev_handoff]] — original workload, invariants and B0–B4 contract.
- [[wiki/work/implement-sensor-fixes-and-cleanup-test-code/implementation_plan]] — execution checklist and pending work.
- [[wiki/work/implement-sensor-fixes-and-cleanup-test-code/backlog-options-review]] — baseline mechanism and repair alternatives.
- Wintap implementation audit: `../wintap/developer_docs/audits/lmb-01-bounded-identity-read-coalescing.md`.

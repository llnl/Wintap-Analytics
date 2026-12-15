---
title: "Dev Handoff: Linux Mixed-Sensor Backlog Repair"
type: concept
confidence: medium
grounded_by:
  - wiki/work/implement-sensor-fixes-and-cleanup-test-code/verification.md
  - wiki/work/implement-sensor-fixes-and-cleanup-test-code/implementation_plan.md
  - ../wintap/tests/Wintap.Tests/README.md
  - ../wintap/global.json
  - ../Wintap-PyUtil/tests/README.md
  - streamlit/projects/SmokeTests/tests/README.md
  - ../wintap/wintap/core/infrastructure/ProcessResolver.cs
  - ../wintap/wintap/core/infrastructure/EventChannel.cs
  - ../wintap/wintap/core/infrastructure/AttributionRetryQueue.cs
  - ../wintap/wintap/platform/linux/sensor/shared/BaseEbpfSensor.cs
  - wiki/work/host-process-identity-patch/grouped-retry-design-notes.md
  - wiki/work/implement-sensor-fixes-and-cleanup-test-code/milestone-engineering-report.md
  - ../wintap/wintap/core/infrastructure/ProcessLookupSnapshotCache.cs
policy: agent-editable
last_validated: 2026-11-29
repo_scope: cross-repo
implementation_area: data-pipeline
event_domain: cross-domain
audience: mixed
status: draft
source_paths: wiki/work/implement-sensor-fixes-and-cleanup-test-code; ../wintap/tests; ../Wintap-PyUtil/tests
tags: [feature-work, dev-handoff, sensor-fixes, testing, cross-repo]
---

# Dev Handoff: Linux Mixed-Sensor Backlog Repair

## Current disposition — alpha freeze, 2026-11-30

Human subsequently authorized commit/push and required existing branches only.
Both repositories publish `feature/implement-sensor-fixes-and-cleanup-test-code`.
Wintap commit `1f275f7` records the candidate; `8e3a2cb` reconciles the remote feature
history with an identical tree. The runtime freeze remains.

Human directed **freeze here for alpha release and begin PR preparation**. This
supersedes earlier recommendations to implement FD-lifetime, exec-name or retry
repairs for this candidate. Retain the tested artifact and existing evidence.
Release-facing issues: [[wiki/ALPHA_KNOWN_ISSUES]].
PR preparation: [[wiki/work/implement-sensor-fixes-and-cleanup-test-code/alpha-release-pr-draft]].
Remaining work is final diff review and publication preparation; source/manifest
reconciliation is complete below. No further behavior changes or captures selected. Earlier assignments
below are historical context. Commit/push/PR publication not performed by this freeze.

**Reconciliation completed, 2026-11-30:**
[[wiki/work/implement-sensor-fixes-and-cleanup-test-code/alpha-source-reconciliation]].
Current source matches all 841 frozen files, archive and 424-file package payload
verify. Eleven untracked candidate files belong in the implementation commit; 24
ignored instruction/audit files are selected as additional supporting documentation.
No source changes needed. Full PR review, staging/commit and publication remain.

## Alpha candidate handoff — 2026-11-29

**Latest designer review, 2026-11-30:**
[[wiki/work/implement-sensor-fixes-and-cleanup-test-code/ten-operation-consistency-review]].
Accept completed baseline; prioritize operation-time file identity repair design and
separate deterministic exec/name provenance tests. No further unchanged baseline
captures recommended. Original burst and file correctness qualification remain open.

**Subsequent completed test / authorization:**
[[wiki/work/implement-sensor-fixes-and-cleanup-test-code/ten-operation-consistency]]:
10/10 spaced operations, 30/30 steps, 110/110 command lifecycles/parent identity
edges and 10/10 curl tuples. Payload Write 0/10; five wrong pipe Writes. Round 10
curl name inherits `dash` despite correct PID/hash and Exec Starts. Aggregate File
capacity refusals remain; no source fix selected/performed. Human explicitly permits
tactical sensor fixes/retests, superseding earlier no-repair wording below, but not
broad schema redesign. General FD-lifetime repair and deterministic exec metadata
interleavings are next; baseline retained and test environment restored.

Latest approved **design-only** direction:
[[wiki/work/implement-sensor-fixes-and-cleanup-test-code/fd-lifetime-design-direction]],
based on repeated [[wiki/work/implement-sensor-fixes-and-cleanup-test-code/fd-redirection-network-evidence]].
General object/descriptor lifetime handling, not shell special case. Conditional
0/6→6/6 recovery target; no global coverage percentage, no source/schema authorization.

Latest human-requested test:
[[wiki/work/implement-sensor-fixes-and-cleanup-test-code/caldera-graph-coverage-return]].
Disposable Ubuntu arm64 apt/systemd acceptance now completed; 18/18 CALDERA process
lifecycles/parent edges, but expected payload Write missing with exact-size wrong pipe
target. FD redirection/path lookup race is moderate-confidence explanation; no repair
authorized/performed. Earlier pending-install and 0/32 statements below are historical.

**Current human-approved assignment:** [[wiki/work/implement-sensor-fixes-and-cleanup-test-code/alpha-candidate-wrap-up-direction]].
Candidate return: [[wiki/work/implement-sensor-fixes-and-cleanup-test-code/alpha-candidate-return]].
Narrow live-birth compatibility guard implemented, native 271/271, Ubuntu arm64 package
and exact dirty-source manifests frozen. Release/restoration/observation guidance is
returned. At that checkpoint package-manager/systemd acceptance was pending and the
extracted-payload oracle failed 0/32 despite readable three-stream output. Subsequent
installed CALDERA testing completed disposable package/systemd acceptance, while
revealing the persistent Write-path defect summarized above. Queue
repair and broad tracing remain deferred. Human review and release are next; no
automatic commit/push or real-system deployment.

**Completed contract return:** [[wiki/work/implement-sensor-fixes-and-cleanup-test-code/unknown-owner-timing-contract-return]].
First-admission and re-admission refusals reproduced; competitor displaces attempt-1
retry. Native 266/266. Actual fallback helper extracted without policy change; live
hash/Unknown name and predating-live-birth concern separated from captured sentinels.
Admission-lease proposal deferred; deterministic findings accepted with captured-cause
limits. The live-fallback concern is addressed by the wrap-up assignment above.

**Completed designer direction:** [[wiki/work/implement-sensor-fixes-and-cleanup-test-code/unknown-owner-timing-review]].
Audit accepted: file gaps are unknown-owner delivery. Proceed with deterministic
first-admission/refusal versus in-flight re-admission timing tests and actual fallback
identity checks; retain current behavior. Target 60–90 minutes with useful extension
allowed. Return state table and smallest repair proposal; no broad observer expansion
or live captures in this tranche. This direction supersedes the completed audit below.

**Latest completed audit:** [[wiki/work/implement-sensor-fixes-and-cleanup-test-code/failed-output-identity-audit-return]].
All seven Write/four Delete gaps exist under explicit unknown owner; two TCP gaps
have unknown-owner candidates but unique connection correspondence is ambiguous.
Expected lifecycle/eventual durable identity exists; lookup-time visibility unknown.
Native Python 10/10, no runtime changes/captures. Await focused timing-contract review.
The assignment below is complete, not authorization for another capture or repair.

**Completed audit direction:** [[wiki/work/implement-sensor-fixes-and-cleanup-test-code/offline-readiness-review]].
Accept the scope-blocker return and corrected diagnostic failure handling. Defer
observer expansion. Next, audit the original failing raw output independently of
expected owner hashes: classify each Write/Delete/TCP gap as unknown/misattributed,
ambiguous, or absent output. Target 45–60 minutes offline with useful extension
allowed. Surface existing private analysis if already done; no new live capture.

**Latest completed return:** [[wiki/work/implement-sensor-fixes-and-cleanup-test-code/offline-observer-readiness-return]].
Both retained trace replays exceed record/identity limits; readiness blocked. Metadata
reserve/failure accounting corrected, native 257/257; measured slot 768 bytes.
No runtime selector integration or additional live capture. Next scoped design/pair
requires review; prior direction below completed, not capture authorization.

**Completed direction:** [[wiki/work/implement-sensor-fixes-and-cleanup-test-code/compact-observer-review]].
Accept non-reproduction; compact coverage failed. Next is offline diagnostic readiness:
replay both complete retained traces through a smaller online-valid selector, quantify
record/byte/identity bounds and reserve control metadata; test overflow/failed flush/
concurrent freeze. Target 60–90 minutes with useful extension permitted. Return the
capacity/coverage evidence before any additional live capture; no collector repair
selected. This supersedes the completed four-cell direction below.

**Completed return:** [[wiki/work/implement-sensor-fixes-and-cleanup-test-code/observer-sensitivity-return]].
Four new cells pass presence; compact trace overflows (32,768 retained/84,606
diagnostic refusals, missing disarm). No reliable failed-event trace or repair
selected. Native 253/253; cap reached, next design/capture needs review.

**Completed sequence direction:** [[wiki/work/implement-sensor-fixes-and-cleanup-test-code/observer-effect-review-and-direction]].
The human clarified that the six-hour window is approximate and useful extensions
are allowed; exact-cutoff wording below is historical and superseded. Target roughly
two hours for an ordered observer-sensitivity investigation, with about one additional
hour for promising evidence/readback if beneficial. First run a frozen reverse-order
trace-on/off pair; analyze immediately if a traced failure occurs. Otherwise reduce
the trace's shared-lock/allocation/I/O footprint, validate bounds and use at most one
new matched pair. Current sequence allows four additional cells, not unlimited repeats.
Return a concrete loss boundary or precise non-reproduction result.

**Latest return:** [[wiki/work/implement-sensor-fixes-and-cleanup-test-code/operation-loss-localization-return]].
Operation-aware tools/fixtures complete, native suite 252/252. Two-cell cap reached:
trace-off misses seven Writes/four Deletes/two TCP owners; traced cell passes checked
presence with complete accepted trace. No missing-event stage can be assigned in the
failing untraced cell. Non-reproduction/observer ambiguity blocks repair selection;
reviewed above with a new diagnostic sequence. No behavior repair selected.

**Completed tranche direction:** [[wiki/work/implement-sensor-fixes-and-cleanup-test-code/post-fork-loss-localization-direction]].
Accept the fork feasibility stop. Proceed with operation-aware missing-event
localization: fix activity-blind and unresolved-hash-blind trace readback, captured
boot handling and bounded burst tracing. Maximum 120 minutes from actual start,
within original 23:28:46 UTC deadline; at most two cells (trace off/on), with a
45-minute fixture/tool-readiness gate. Return stage evidence and one justified
repair boundary or a precise blocker. Diagnostic/readback work only; prior proposed
fork/priority/batching directions below are historical, not the current assignment.

**Latest execution return:** revised fork-only feasibility stops before collector
implementation. File-backed result completion/visibility/reopen pass; production
insert savings are offset by slower duplicates, estimated net benefit only about
0.09–0.10 s across inferred diagnostic fork mix. Full native suite 251/251. No fork
behavior change or new capture; public-path equivalence and corrected observer
gates remain unrun. See verification and `lmb-04` audit. Reviewed and closed by the
current direction above; unused original-window time does not authorize a repair.

Latest review: [[wiki/work/implement-sensor-fixes-and-cleanup-test-code/lifecycle-checkpoint-review]].
Accept partial diagnostic progress; burst qualification still fails. Recommend the
fork-only feasibility experiment after instruction/budget revision. Correct the
post-lock-disposal timing boundary before treating scope durations as occupancy;
match observer overhead and verify inserted/duplicate cost plus result-completion/
commit semantics. The checkpoint remains closed; no new execution budget implied.

Checkpoint return for review:
[[wiki/work/implement-sensor-fixes-and-cleanup-test-code/lifecycle-service-checkpoint-return]]
and [[wiki/work/implement-sensor-fixes-and-cleanup-test-code/fork-write-reduction-instruction-draft]].
Two diagnostic cells complete; second reproduces activity/TCP gaps. Measured
lifecycle demand does not prove priority alone sufficient or batching necessary.
Proposed smallest next trial is equivalent fork check/insert statement reduction;
behavior changes and a new budget remain gated on designer review.

Read [[wiki/work/implement-sensor-fixes-and-cleanup-test-code/next-phase-lifecycle-service-design]].
Accept withdrawal of `lmb-02`; retain `lmb-01` and diagnostic/tooling improvements.
Next is a **90-minute maximum structural-design and targeted-attribution checkpoint**
within the original 23:28:46 UTC outer deadline, not a reset six-hour allowance.
Preserve persistence-before-identity-visibility. Evaluate lifecycle scheduling against
measured registration service demand before selecting priority service versus bounded
ordered write reduction/batching. At most two short diagnostic bursts; no second
speculative cache repair or asynchronous-persistence implementation. Return a cost
budget, ordering/failure contract and smallest implementation instruction for review.

Reviewed implementor decision package:
[[wiki/work/implement-sensor-fixes-and-cleanup-test-code/designer-update-closed-lifetime-reuse]]
— four-cell comparison, withdrawn candidate, upstream synchronization, remaining
limits and requested next-scope decisions. Its outcome is accepted for this planning
checkpoint; behavior-changing implementation remains gated on the new design return.

## Historical execution constraint — six-hour wall-clock window, 2026-11-29

The human's later approximate-budget clarification and active direction above
supersede the hard deadline and no-extension wording in this historical contract.

**Execution return — 18:18:35 UTC:** the single closed-lifetime reuse candidate was
rejected and withdrawn. Its repeat misses six TCP owners, 15 Writes and 14 Deletes
with 93/76 file/TCP refusals; baseline repeat has none. Receipt tails worsen and
population SQL exceeds read savings. Post-withdrawal suite passes 249/249 and publish
matches the instrumented baseline hash. No collector remains running. Detailed
four-cell results and pass/partial/blocked gates are in
[[wiki/work/implement-sensor-fixes-and-cleanup-test-code/verification]]. Next request:
designer review of lifecycle isolation/ordered persistence, not another speculative
repair. The six-hour maximum was not exhausted; stop on decisive rejection. No
commit/push, defaults, package or deployment decision implied.

**Human-directed priority: one measured, bounded synchronous repair, with a hard
six-hour wall-clock budget including diagnosis, builds, tests, captures, readback
and handoff.** This section supersedes the multi-day next-iteration estimate and
three-iteration allowance for the immediate assignment. The broader B0–B4 contract
and correctness gates remain outstanding; this window does not redefine completion.

Record the actual start and deadline in the private run manifest and verification
record (sanitized as required). Do not restart the clock after a failed build or
capture. Follow the destination Wintap instruction/audit workflow. Package changes,
default promotion, deployment and new commit/push decisions retain their existing
authorization boundaries.

### Highest-impact candidate and first decision

**First choice: make reuse of successfully persisted closed process lifetimes
effective.** File/network attribution for short-lived processes can occur after
exit; repeated durable reads then compete with new lifecycle registration. The
current snapshot cache expires after 100 ms. Investigate the existing bounded
historical-identity cache before adding any new cache or scheduling mechanism.

- Populate historical identity evidence after a successful Stop update, using the
  actual stored birth/exit interval. Do not substitute Stop time for birth time or
  publish evidence for an unmatched/failed durable update.
- Allow eligible identity/hash lookups to reuse that evidence before entering the
  database lock, preserving event-time containment and each caller's lookup policy.
- Define invalidation for later lifetime/metadata mutations, late Start/Stop,
  Refresh, PID reuse, retention and Clear. Keep existing event, cache and retry bounds.
- Preserve synchronous durable registration, parent semantics, payloads, timestamps
  and deadlines. Add no identity visibility ahead of successful persistence.

This is a hypothesis to measure, not an established explanation of the residual
burst failure. **At 45 minutes, stop and choose:** if repeated closed-lifetime reads
are material, proceed; otherwise select one dominant measured redundant lookup path
or return a structural recommendation if necessary registration work already consumes
the burst budget. Do not spend the window implementing a disproven opportunity.
<!-- SYNTHESIS: prioritized bounded repair based on milestone residual-burst evidence and current cache/resolver source; not yet implemented or qualified -->

### Six-hour schedule and stopping rules

| Elapsed wall time | Required work and decision |
|---|---|
| 0:00–0:45 | Freeze baseline artifact/configuration; run the short failing burst; record actual input timing, lookup categories, registration cost and boot metadata. Decide whether closed-lifetime reuse is the right intervention. |
| 0:45–2:30 | Implement one bounded source repair with focused PID-reuse, Stop-before-Start, subsequent-mutation, eviction and failed-persistence tests. Run the current native Linux suite and publish. |
| 2:30–3:30 | Repeat matched burst comparisons. Compare missing supported operations, refusals/exhaustion, lifecycle tails, read SQL and registration costs. Reject on identity regression or negligible benefit. |
| 3:30–5:15 | Only if burst correctness/performance gates pass, run two 20-minute original-load captures with independent readback. Use remaining time for a stop-under-load check. If the burst fails, localize the remaining bottleneck instead of starting another architecture. |
| 5:15–6:00 | Stop/drain test collectors safely, preserve evidence, record artifact/configuration, results, remaining failures and retain/reject/rollback disposition. Finish handoff within the deadline. |

Reserve shutdown/readback time before starting a capture. A test that cannot finish
and be analyzed inside the remaining budget is deferred, not launched at the deadline.
Abort a regressing candidate's qualification early; retain its diagnostic evidence.
No second speculative repair iteration is planned in this window.

### Measurement and comparison essentials

- Start from milestone `8f25193` or record the exact subsequent candidate and diff;
  `318f14e` remains the historical pre-repair baseline. The reported current native
  Linux suite has 249 cases; record actual discovered/passed/skipped counts.
- Use fixed batch-count burst comparisons with the original 16/128/every-twentieth
  pattern and three-second pause. Record actual arrival timing and operation rates;
  identical arguments alone do not establish equal offered load.
- Break lookup work down into positive closed-lifetime hits, qualified misses,
  expired snapshots, truncated history and fallback. Count calls and SQL time by
  caller/stream, separating attempts from original events.
- Measure registration call counts and service-time tails for fork, exec, Refresh,
  Stop and reconciliation. In the cited one-worker interval, registration SQL was
  20.51 s versus 12.80 s identity-read SQL; reads cannot simply be assumed dominant.
- `GetPidHash` can time `_dbLock` and then call a second timed reentrant acquisition
  in `ResolveSnapshotAtTime`. Use outermost wait/hold measurements where practical;
  label existing aggregate/nested totals explicitly and do not treat them as exact
  physical occupancy or sum them with nested SQL duration.
- Persist capture boot ID/epoch, clock tick rate and available clock mapping before
  reboot. Readback currently uses the analysis VM's live boot epoch; use captured
  values for portable analysis and reject missing prerequisites explicitly.
- Check conflicting identity/lineage observations as well as presence. Evaluate
  supported file activities individually and TCP owner/lifetime plus expected
  endpoint/time evidence. Unknown hook coverage and invalid clock samples remain
  explicit limitations, not silently passing or omitted results.
<!-- GROUND_TRUTH: ../wintap/wintap/core/infrastructure/ProcessResolver.cs §GetPidHash, ResolveSnapshotAtTime; ../wintap/devtools/linux_mixed_process_readback.py; ../wintap/devtools/linux_mixed_interval_readback.py; ../wintap/developer_docs/audits/lmb-01-bounded-identity-read-coalescing.md §One-worker resolver profiling control -->

Use `WINTAP_DUCKDB_RESOLVER_THREADS=1` as a controlled configuration comparison if
selected. It controls DuckDB workers, not resolver service-thread scheduling. Keep
worker count, readiness/barrier flags and artifact fixed between repair baseline
and candidate. Report configuration tuning separately from code improvement; no
universal default conclusion follows from one VM. Normal Esper/ETL remains enabled.

### Success and return package for this window

A successful bounded candidate requires repeated burst evidence of:

- No identity/lineage regression or fabricated lifetime evidence.
- No missing supported controlled file/TCP operations and zero controlled-workload
  retry refusals/exhaustion; distinguish background totals where evidence allows.
- Substantially improved lifecycle tails and recovery, quantified against the
  matched baseline. Report the original p99 <2 s / max <5 s registration targets
  separately; receipt latency is not registration latency.
- Passing relevant regressions, a successful publish, and clean accounted shutdown.

These are retention criteria for the short iteration, not full qualification.
Return a baseline/candidate table, exact build/configuration and commands, focused
test results, capture/readback results, and **pass/partial/blocked per gate**. If the
candidate fails, name the remaining synchronous cost and evidence supporting the
next structural decision. A precise failed-result diagnosis is preferable to a
presence-only acceptance claim. Update verification, the implementation checklist
and log; preserve failed evidence and unrelated work.

Defer asynchronous persistence, a new ingestion architecture, comprehensive new
kernel-loss instrumentation and broader platform qualification beyond this window.
Qualified-negative fallback caching is a separate candidate, not an automatic add-on:
a database miss does not prove that retention or live-process fallback should miss.
Do not enlarge queues, extend retries/waits, or bundle worker tuning into the source
repair to manufacture an apparent pass. Both original one-hour target captures
remain feature-completion gates, distinct from package/release work. Caldera
correlation remains a later integration check and does not replace burst qualification.

## Active assignment — 2026-11-28

**Milestone review update — 2026-11-29:** read
[[wiki/work/implement-sensor-fixes-and-cleanup-test-code/milestone-engineering-report]]
before further work. It summarizes retained improvements, replicated fresh-burst
failures, proposed qualification tiers and effort ranges. The original workload,
identity/parent invariants and B0–B4 gates below remain the contract; later results
do not convert diagnostic configuration or presence-only passes into acceptance.
The immediate next iteration is now constrained by the human-directed six-hour
section above. Structural escalation remains a review checkpoint. Target work,
default promotion and deployment retain their existing authorization boundaries.

**Diagnose and repair severe Linux lifecycle backlog under mixed process/file/network
collection, preserving the parent-attribution milestone's correctness.** Return a
measured causal explanation, the smallest effective repair, reproducible qualification
and an explicit supported-load/recovery envelope. This is a developer assignment
plan, not a claim that the backlog is fixed.

Wintap owns implementation in `../wintap`; Wintap-Analytics owns this wiki. Read the
destination `AGENTS.md` and Engineer/Developer instructions before editing; follow
its instruction/audit workflow in `../wintap/developer_docs/`. Preserve historical
telemetry, installed configuration and dirty work. The previous milestone commit
authorization does not authorize another commit/push or package/service replacement.

### Baseline and retained evidence

- Source milestone **`318f14e`**, wiki milestone **`87bb31e`**. Verify ancestry and
  current dirty state rather than assuming a branch name. An incidental arm64-publish
  change to `shared/WintapAPI/packages.lock.json` was deliberately left uncommitted;
  do not silently include or revert it.
- Parent repair: immediate lifecycle registration, separate bounded parent retries,
  known-lineage preservation, removal of child-time-as-parent-birth fallback.
  **222 Linux tests passed**; two one-hour lower-load mixed runs passed **12,528
  pairs**. Retry counters show attempts exercised, not individually traced recoveries.
- Failed high-load development run: **8,576 pairs**, **3,284 failed pair checks**;
  fork receipt lag median **183.24 s**, p95 **348.11 s**, max **357.83 s**.
  File/TCP retry invocations **449,204**, capacity refusals **264,524**. Retained log
  inspection found file sender high-water **13,762**, capacity **524,288**.
  Clean serializer drain did not establish upstream completeness.
- Process-only isolation passed **8,352 pairs**, fork receipt lag median **0.229 s**,
  p95 **1.997 s**, max **2.697 s**. It used the earlier candidate; repeat controlled
  comparisons against the committed milestone.
- Failed-run logs contain no DuckDB timing summaries. Sampled file sends implicate
  resolution more than Esper, but do not establish lock-level causality. Inspected
  file ring counters showed no reservation failures; lifecycle loss remains unlocated.

See [[wiki/work/implement-sensor-fixes-and-cleanup-test-code/verification#Parent attribution follow-up — 2026-11-28]].
Earlier pending states there are historical; corrected one-hour results are the
milestone outcome.
<!-- GROUND_TRUTH: wiki/work/implement-sensor-fixes-and-cleanup-test-code/verification.md -->

Private evidence discovery (substitute locally supplied VM/account roots; persist
only anonymized summaries in the wiki):

- Development VM native home: `lintap-parent-soak-20261128-01/` (failed mixed),
  `lintap-parent-soak-20261128-process-only/` (isolation).
- Each target native home: `lintap-parent-target-soak-20261128-01/` (earlier candidate,
  one target lineage failure), `lintap-parent-target-soak-20261128-02/` (corrected pass).
- Read `expected-links.jsonl`, `lineage-failures.json`, `summary.json`,
  `collector-result.json`, `resources.jsonl`, `runtime/Logs/Lintap.log`,
  `runtime/event_store/main.pid-v2.duckdb`, and `data/raw_sensor/raw_process/`.
- Prior workload/analyzer: `parent_attribution_soak.py` in the initiating session's
  approved private temporary directory. It is uncommitted and may not be portable.
  Recover if available; create a versioned parameterized replacement in Wintap's
  existing validation structure. Preserve old evidence and cite the new live source.
- Previous builds: native Linux SDK **10.0.402**, runtime **10.0.13**, self-contained
  `linux-arm64`. Recheck current tools and available disposable VMs. Use isolated
  native app/runtime/data roots. Prior installed services were stopped/failed;
  confirm exclusive capture instead of assuming their current state.

### Working hypothesis and source map

Owner misses and per-event retries may compete with lifecycle registration for the
resolver lock: late births cause more misses, producing more lookup work and still
later births. Inline maintenance may amplify stalls. Establish the dominant cost
before choosing a structural repair.

Paths below are relative to `../wintap/wintap/`:

| Source | Relevant behavior |
|---|---|
| `platform/linux/sensor/shared/BaseEbpfSensor.cs` | Callbacks execute inside `ring_buffer__poll`; stop lacks explicit detach-and-drain proof. |
| `platform/linux/sensor/ebpf/{CloneSensor,ExecveSensor,ExitSensor,NetworkSensor}.cs` | Synchronous enrichment/delivery; Exit queries historical resolver before constructing its message. |
| `platform/linux/sensor/ebpf/FileOpsSensor.cs` | Identity lookup before sender admission; queue/service counters and aggregation. |
| `core/infrastructure/EventChannel.cs` | Producer/channel/fallback lookup duplication; early retry returns omit measured resolution timing. |
| `core/infrastructure/ProcessResolver.cs` | Shared `_dbLock`; cache publication after Start upsert; procfs and inline maintenance under lock. |
| `core/infrastructure/AttributionRetryQueue.cs` | Individual-event owner retries, shared capacity, synchronous pump. Ten one-second attempts are not a strict ten-second wall-clock bound under load. |
| `core/infrastructure/{DuckDbOperationMetrics,AttributionTrace}.cs` | Existing opt-in diagnostics to extend. |
| `platform/linux/sensor/ebpf/tracers/` | Primary/fallback submission/filter/loss accounting; lifecycle reserve failures currently return without sufficient counters. |
| `core/infrastructure/WintapSvcCore.cs` and ETL subscribers | Sensor/retry/window/serializer shutdown boundaries. |

<!-- GROUND_TRUTH: ../wintap/wintap/core/infrastructure/ProcessResolver.cs §RegisterProcess, GetPidHash, MaybeRunMaintenanceLocked; ../wintap/wintap/core/infrastructure/EventChannel.cs §SendCore; ../wintap/wintap/core/infrastructure/AttributionRetryQueue.cs §Pump; ../wintap/wintap/platform/linux/sensor/shared/BaseEbpfSensor.cs §Stop -->
<!-- SYNTHESIS: feedback-loop hypothesis inferred from synchronous paths and mixed/process-only contrast; dominant cause unproven -->

## Measurement contract

Record per-run manifests: revision/dirty-diff hash, managed and actual loaded tracer
hashes, selected tiers/attached hooks, SDK/runtime/kernel/architecture, VM CPU/RAM,
storage, effective config/environment, queue/cache/retry bounds, workload version/
seed/rate, diagnostic flags and capture/drain times. Use fresh isolated resolver
state for matched comparisons; aged state is a later separate dimension. Normal
Esper/ETL remains enabled for acceptance runs.

| Boundary | Required measurements |
|---|---|
| Workload | Requested/actual pairs per second; file operations/bytes and TCP connections/bytes; burst markers, independent birth/exit evidence, completion acknowledgments and errors. Record slowdown of the generator itself. |
| Kernel | Per sensor/tier: eligible events, deliberate filters, submissions, failed reservations and available pending evidence. Read maps without per-event subprocesses. Unavailable counters are not zero. |
| Poller | Callback entry/exit/count, service time, last progress, poll errors; kernel-occurrence-to-callback p50/p95/p99/max per sensor in fixed windows. Timestamp entry before enrichment. |
| Resolver | Calls/hits/misses by stream/entry point; separate lock wait, lock hold, SQL, procfs and maintenance time; histograms, rates, errors and redundant queries per original event. Distinguish cache and durable misses. |
| Lifecycle | Callback-to-registration latency, cache visibility and durable completion if separated; fork/exec/Stop/Refresh counts, pending exits and parent repair outcomes. |
| Queues | Admissions/removals/refusals/errors, depth, estimated retained bytes, high-water, oldest age, arrival/service rates. Separate file sender, owner retry, parent retry and any new queues. |
| Retries | Unique events, attempts, unresolved groups, success/refusal/exhaustion/shutdown outcomes, actual residence and overdue age; retain first-arrival/deadline. |
| Output | Channel/Esper time, projection acceptance, aggregation counts/bytes, serializer acceptance, durable Parquet readback and window residue. Send return is not durability. |
| Resources | Interval CPU, thread/lock contention, allocations/GC pauses, RSS, thread count, disk latency/throughput; correlate with Refresh, maintenance, bursts and drain. |
| Shutdown | Quiesce/detach, kernel drain, registration/managed drain, retries, Esper and Parquet: elapsed time, outstanding work and incomplete/timeout results at each stage. |

Enable `WINTAP_DUCKDB_DIAGNOSTICS=1`; supplement its mean/max summaries with tail
histograms and stage attribution where needed. Use bounded
`WINTAP_EXPERIMENT_ATTRIBUTION_TRACE_PATH`/trace budgets for selected workload
lifetimes; include parent retries, currently missing a queue observer. Report trace
loss/budget exhaustion and measure overhead with a matched tracing-off control.
Finalize timings on early returns so retry admission is measured. Avoid synchronous
per-event diagnostic I/O on the hot path.

Use monotonic time for elapsed durations and explicit mappings for kernel/managed
clocks; distinguish boot time from monotonic time. Preserve telemetry timestamps.
Birth `EventTime` is not exec occurrence time. Historical fork receipt lag uses a
workload timestamp taken after reading the PID pipe and a message timestamp after
some enrichment; it is not exact ring residence. Add separate diagnostic boundaries.

For each defined capture interval reconcile **input = forwarded + intentional
filter/aggregation contribution + explicit loss + outstanding**. Retry attempts
are not new events. File aggregation requires `EventCount`/byte conservation rather
than row equality; TCP packets do not equal connection rows. At final drain report
all outstanding work and uninstrumented gaps; independently read back Parquet.

### Correct the workload oracle before using it as an acceptance gate

1. Match PID plus independently observed birth/lifetime and run scope, not PID alone.
   Detect reuse and time ambiguity explicitly.
2. Keep 75% parent-waits and 25% parent-exits-first. Check birth lineage on fork;
   require original parent on later Start/Stop only for wait cases. Allow legitimate
   reparenting and retain separate fork/exec observations.
3. Acknowledge every child's file/TCP completion and exit, including orphaned children.
   Original runner waited only for parents. Check ancillary commands individually;
   the final shell `wait` masked unsupported shared-mount `df` failures.
4. Use deterministic file payloads and TCP client/server acknowledgments. Validate
   ownership and count/byte semantics for supported attached hooks; missing capability
   is a separately reported limit, not a silent pass.
5. Replace the fixed 35-second tail with measured recovery/drain and a declared
   timeout. Test both stop-under-load and workload-complete-then-drain. A longer
   wait alone cannot establish a sustained-backlog fix.

## Bounded execution plan

### B0 — Instrumented baseline and localization

Keep instrumentation-only changes separately reviewable against `318f14e`.
Original pattern: **16 pairs/batch, 128 every twentieth batch, three-second
inter-batch pause**, file I/O, loopback TCP and exec, five-minute Refresh. Keep the
workload identical when disabling sensors.

Run process-only, process+file, process+network, and all-three on the same VM/resource
allocation, sequentially to avoid test contention. Smoke first, then **20-minute
runs** spanning the historical failure onset (about eight minutes) and several
Refresh cycles. Target remaining isolation runs if a culprit is already clear.
Repeat the critical contrast once, reversing order, to establish reproducibility.

Deliver a synchronized timeline of actual rates, callback/registration latency,
queue age, lock wait/hold, retry work, maintenance and resource pressure. Classify
missing events as kernel loss, unconsumed kernel tail, managed loss, attribution,
projection/output, oracle error or unlocated. Retry/maintenance/Esper bypasses can
test a hypothesis but are diagnostic-only altered-semantics runs.

**Checkpoint:** establish the dominant measured cost and mechanism. If two matched
original-load runs do not reproduce, compare artifacts/config/rates and report a
reproduction gap instead of optimizing an assumed cause.

**Execution status — 2026-11-28:** process-only completed with its independent
7,376-pair lifecycle/lineage oracle passing. Process+file completed the workload but
required forced termination while stopping FileOps; it is not clean-drain evidence.
Process+network completed 7,456 pairs and reached serializer/ETL completion, but
independent readback found only 4,092 expected child Stops, severe observation-to-
receipt delay, TCP retry capacity refusals/exhaustion, and a 99-second stop. It fails
proposed lifecycle/latency and 90-second shutdown gates; controlled TCP exchange
completeness remains unproven because output is sampled/aggregated. These cells show
serious upstream delay under both FileOps and Network isolation, but do not isolate a
dominant mechanism. The subsequent all-three cell completed **7,472 acknowledged
pairs**, but independent readback found **5,943 Starts, 2,690 Stops and 2,649 full
parent/Start/Stop assertions**. FileOps was partial, with measured kernel self-drops
and an approximately **6m58s FileOps stop**; overall stop-to-shutdown was about
**8m29s**. TCP remained sampled/aggregated and incomplete for the oracle; retries
reported capacity refusals/exhaustion. All-three confirms the lifecycle/backlog and
drain failure under combined load, but does not locate one dominant cause. Complete
the reverse-order critical contrast and stage attribution before source repair. The
reverse-order all-three contrast has since completed **7,488 pairs** and independently
found **5,774 Starts, 2,792 Stops and 2,737 complete lineage assertions**; FileOps
remained partial, and shutdown took **9m06s**. This reproduces the severe all-three
symptoms across run order, but still does not identify a dominant stage or justify a
repair. See [[wiki/work/implement-sensor-fixes-and-cleanup-test-code/verification]].

### B1 — Smallest effective repair

Choose one measured hypothesis per iteration. Preferred sequence when supported:

- Remove redundant owner/history/fallback queries and reuse valid lifetime evidence.
- Shorten critical sections: procfs outside the DB lock with state/lifetime
  revalidation; bounded incremental maintenance. Moving a long sweep to another
  thread while keeping the same lock does not isolate it. Preserve retention policy.
- Coalesce repeated misses if they dominate. Follow
  [[wiki/work/host-process-identity-patch/grouped-retry-design-notes]]: notify outside
  resolver locks, validate each member against lifetime coverage, preserve payloads,
  timestamps and deadlines, bound events/bytes/groups/work per turn and ensure
  fairness. Negative caching needs event-time scope and lifecycle invalidation.

Each iteration: state expected metric movement, add relevant correctness tests,
run Linux regressions, repeat the failing cell/control, and retain or reject based
on measured improvement and correctness. Report CPU/latency/memory tradeoffs.

Budget **up to three source-repair iterations after B0**, each with a smoke and
20-minute comparison. Stop early on a correctness regression. If acceptance remains
out of reach, causality changes or no clear improvement emerges, return the findings
for design review rather than starting a fourth speculative variant.

### B2 — Structural isolation if evidence requires it

If synchronous persistence/callback service remains dominant, take a Wintap design/
instruction review checkpoint before a larger redesign, with measured justification:

- Fast bounded native-payload copying off pollers; never retain native pointers
  past callback lifetime. Reserve lifecycle capacity/service rather than a shared
  bulk FIFO. Preserve source ordering and existing cross-source race handling.
- Lifetime-aware in-memory identity visibility with ordered/batched persistence only
  if necessary. Specify Start/Stop/Refresh/parent repair ordering, pending reads,
  persistence failure, eviction, crash/restart and shutdown behavior. Preserve
  immediate registration semantics; owner retries must not delay lifecycle state.
- Ring/queue enlargement and longer retries are sensitivity experiments, not
  throughput repairs. Define memory bounds and overload policy explicitly.

If B1 suffices, record why B2 is unnecessary rather than implementing it anyway.

### B3 — Complete capture/drain accounting

Implement or prove staged completion: quiesce/detach producers while retaining
readable rings/maps; drain submitted records; finish managed processing/lifecycle
registration; drain retries; complete Esper windows; finish serializers/Parquet.
Cover primary/fallback and auxiliary attachments, stop races and native-pointer
lifetime. Define bounded stage waits and explicit incomplete outcomes instead of
silent abandonment or indefinite joins. Exercise delay/failure injection and a
fresh stop-under-backlog capture independently of the throughput repair.

### B4 — Original-load qualification and overload recovery

After stabilization: **two passing 20-minute original-load development captures**,
then **one-hour original-load mixed captures on each disposable target**, with
matched manifests, isolated resources, normal ETL and independent readback. Do not
substitute the prior four/32-pair target workload. If capacity cannot sustain the
rate, quantify the limit and return an incomplete gate.

Add a bounded 0.5x/1x/1.5x/2x rate ramp, stopping at first clear overload, then 1x
and idle recovery. Hold levels long enough to separate burst recovery from growing
age; measure actual rates. This characterizes capacity, not arbitrary lossless load.
Cover Refresh/retention, PID reuse, no birth, late parent, Stop-before-Start, repeated
exec, noisy-owner fairness, overflow and shutdown during pending retries.

## Acceptance gates and return package

These are **proposed engineering targets**, not existing product guarantees. Freeze
definitions with the baseline; explain requested changes rather than relaxing gates
after failure.

| Original 1x load gate | Pass condition |
|---|---|
| Process correctness | All expected parent/child/fork/Stop observations and applicable lineage pass; no fabricated birth or PID-reuse cross-link. |
| File/TCP correctness | Supported controlled observations, aggregate counts/bytes and ownership reconcile; unsupported hooks/unresolved evidence explicit. |
| Latency | Kernel-occurrence-to-registration p99 <2 s, max <5 s after declared startup rundown; separate callback lag and validate clock mapping. |
| Stability/recovery | No sustained upward queue-age/depth trend; return to baseline range within 30 s after a burst. Report rolling and whole-run tails. |
| Accounting | Zero unexplained loss, zero ring/managed overflow, zero controlled-workload retry refusal/exhaustion at 1x. Overload loss is explicit, not a 1x pass. |
| Resources | Bounded queues/caches; RSS and retained bytes plateau over repeated load/recovery cycles; CPU headroom/GC reported. Final RSS alone is insufficient. |
| Shutdown | Every stage completes, no unexplained outstanding work, within the test VMs' 90-second stop budget, no forced termination. |
| Regression | Existing 222-case Linux baseline plus relevant new tests pass. Shared Windows semantics tested as applicable; native Windows acceptance remains separate. |

Example commands, subject to current destination SDK/test instructions:

```sh
dotnet test tests/Lintap.Tests/Lintap.Tests.csproj --artifacts-path <native-build-root> --logger 'console;verbosity=minimal'
dotnet publish wintap/Lintap.csproj -c Release -r linux-arm64 --self-contained true --artifacts-path <native-build-root> -o <native-publish-root>
```

Build changed BPF objects with the repository's Linux build flow and hash the
actual loaded objects; managed publish alone does not deploy diagnostic probe
changes. Select shared resolver/queue/retention and sensor regressions for the
changed behavior, including lifetime invalidation, fairness and stop races.

Return:

1. Causal explanation with competing hypotheses tested and baseline/candidate timelines.
2. Reviewable source/tracer/test changes plus versioned runner/analyzer and commands.
3. Iteration table: hypothesis, revision/config, measured movement, correctness,
   retain/reject decision and unresolved limits; retain failed evidence.
4. Comparison table: actual input rates; stage p50/p95/p99/max; lock/SQL costs;
   events versus attempts; queue age/bytes; completeness/ownership; resources/drain.
   Private manifests and raw evidence stay private; wiki summaries are anonymized.
5. Updated [[wiki/work/implement-sensor-fixes-and-cleanup-test-code/verification]],
   [[wiki/work/implement-sensor-fixes-and-cleanup-test-code/implementation_plan]]
   checklist and `wiki/log.md`. Promote verified semantics into canonical pages after
   stabilization. Follow `AGENTS.md` privacy rules.
6. **Pass/partial/blocked** for each gate, with next actionable steps and explicit
   package/service, commit/push disposition.

## Earlier feature closeout context — retained, not the active backlog assignment

### Prior checkpoint

Use the latest `feature/implement-sensor-fixes-and-cleanup-test-code` tips, not
the original transfer commits. Feature work is committed/pushed in the related
repositories; this documentation review is not a new commit/push authorization.
Check each destination's instructions, revisions and dirty state; preserve newer work.

- **Test organization:** HostActivity's 59 affected cases pass; PyUtil's initial
  representative gate passes 17 cases and preserves 224 collected identities
  (4 unit / 220 contract). SmokeTests is organized into contract, transport and UI
  packages, with 100 passing cases (86 / 1 / 13), no forwarding copies.
- **Process telemetry:** Linux name evidence, observation/receipt timing, periodic
  Refresh, command-line quality, exec attempt/success distinction, executable-path
  source, exit-code status and Stop timing are implemented and bounded-live tested.
  Birth-based `PidHash` and birth `EventTime` remain unchanged.
- **Repeated exec / DBT:** the fresh Linux capture and deterministic paired-row
  selector are complete. Select latest valid Refresh, otherwise latest successful
  exec, otherwise eligible fallback; take name/path/arguments from one row and
  exclude failed attempts. Focused contracts pass 32 with one existing skip;
  isolated DBT passes 139/139 and legacy-schema checks 13/13.
- **Connections:** .NET owns canonical tuple IDs; DBT and legacy PyUtil preserve
  producer IDs. Loopback is host-scoped, non-loopback uses public context, and
  gateways remain metadata. Release assumes a clean new-data cutover.
- **Publication:** shared S3 upload-time UTC partitions and durable ambiguous-attempt
  bindings are implemented; 8/8 focused tests pass. Dashboard read-only source and
  selected-run validation have executed, but yellow quality results and uploader
  fault/endpoint qualification are not full publication acceptance.
- **SDK/platforms:** stable .NET 10 policy is implemented (minimum 10.0.100,
  `latestMinor`, no prereleases). macOS/Linux feature testing is complete; native
  Windows acceptance remains separate. `Lintap.Tests` now supplies a Linux-focused
  assembly. Historical static-only guidance is superseded.

See [[wiki/work/implement-sensor-fixes-and-cleanup-test-code/verification]] for
scoped passes, failed rounds and evidence limits. Counts are recorded results,
not claims of a fresh rerun during this review.

### Separate closeout gates

1. Run native Windows build/discovery/filtering and focused execution using
   `../wintap/tests/Wintap.Tests/README.md`; record actual stable SDK and platform.
   Do not equate a Linux cross-build or synthetic case with Windows acceptance.
2. Complete separately authorized S3-compatible endpoint and ambiguous PUT/HEAD
   fault scenarios. Keep dashboard reads distinct from uploader mutation tests.
3. If continuing organization, select one remaining validation/PyUtil/coordination
   slice. Freeze identities, move mechanically, compare discovery and run affected
   checks. Do not delete historical qualification evidence based on age or size.
4. Record final human review and any explicit platform deferrals before release.

Separate follow-ups: structured/eBPF argv, syscall-result correlation, BPF
truncation, historical repair, explicit as-of image relation, non-image ANY_VALUE
audit, symmetric private-network namespace, and host OS-family labeling.
Unselected NFS attribution, interactive-session and listening-socket TODOs are
still intake, not an approved implementation queue.

### Ownership and evidence rules

Wintap owns sensor/shared API/ETL code and its `developer_docs` instructions/audits.
PyUtil owns canonical DBT; Lintap owns supporting packaging; Analytics owns tests,
analysis and this wiki. Cross-repo dependencies do not grant write permission.
Go pidstat packaging has its own [[wiki/work/fix-pidstat-collector/dev_handoff]].

For a new capture, agree platform, sensors, privileges, duration, isolated roots,
source revisions and independent workload expectations before launch. Keep normal
ETL separate from direct-Parquet diagnostic output. Classify producer, oracle,
downstream, environment and insufficient-evidence failures; retain failing evidence
and obtain a fresh capture after producer repairs. The old empty RHEL readiness
sample is not a future raw-data gate.

Apply `AGENTS.md` privacy rules to all persisted results. Keep raw telemetry,
identifiers, private configuration and detailed capture reports outside the wiki.

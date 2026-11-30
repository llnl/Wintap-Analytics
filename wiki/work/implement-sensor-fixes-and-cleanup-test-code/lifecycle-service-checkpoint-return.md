---
title: "Lifecycle Service Checkpoint: Cost Budget and Implementation Gate"
type: concept
confidence: medium
grounded_by:
  - wiki/work/implement-sensor-fixes-and-cleanup-test-code/next-phase-lifecycle-service-design.md
  - wiki/work/implement-sensor-fixes-and-cleanup-test-code/verification.md
  - ../wintap/wintap/core/infrastructure/ProcessResolver.cs
  - ../wintap/wintap/core/infrastructure/EventChannel.cs
  - ../wintap/wintap/core/infrastructure/ResolverBurstDiagnostics.cs
  - ../wintap/devtools/linux_mixed_resolver_budget.py
policy: human-review-required
last_validated: 2026-11-29
repo_scope: cross-repo
implementation_area: data-pipeline
event_domain: cross-domain
audience: mixed
status: draft
source_paths: wiki/work/implement-sensor-fixes-and-cleanup-test-code; ../wintap/wintap/core/infrastructure
tags: [feature-work, design-checkpoint, lifecycle, durability, performance]
---

# Lifecycle service checkpoint return

## Latest result — fork feasibility concluded

The subsequent designer-reviewed fork `RETURNING` feasibility trial stopped before
collector implementation. Provider result completion, second-connection visibility
and clean reopen checks pass. Production-shaped inserts improve approximately 22%,
but duplicate handling is roughly three times slower. At the inferred 354-insert /
180-duplicate diagnostic mix, two runs estimate only **0.088 / 0.097 s** total savings.
This is not a measured collector improvement or a statistically established bound.

**Disposition:** defer the prototype as a burst-repair candidate; no behavior change
or candidate capture. Native suite **251/251 passes**, zero failures/skips (249 prior
cases plus two feasibility tests). Public-path equivalence/failure tests and corrected
observer/matched-overhead gates were not run. Earlier proposed decisions below are
historical; next scope requires designer review rather than automatic service/batching
implementation. Full results: [[wiki/work/implement-sensor-fixes-and-cleanup-test-code/verification]].

<!-- REVIEW NEEDED: approve or revise the proposed equivalent fork-write reduction before implementation. Full priority-service selection remains blocked on missing evidence. -->

## Scope and decision rule

Checkpoint started 19:00:28 UTC, maximum end 20:30:28 UTC inside the original outer
deadline. `lmb-02` remains withdrawn, `lmb-01` retained. At most two fixed 35-batch
diagnostic cells, no load increase, worker tuning, queue enlargement or cache variant.

Compare lifecycle-only service demand with the <2 s p99 / <5 s max registration
objectives before recommending service priority. Neither a faster lock nor a passing
presence cell proves direct occurrence-to-registration qualification.

## First diagnostic cell

**Designer correction:** all historical "hold/occupancy" totals below are instrumented
scope durations, **not physical lock occupancy**. The observer disposed after lock
release, allowing post-release preemption to inflate/overlap intervals. These data
are not retroactively corrected; timing must end in a lock-local finally before
release for future occupancy inference. See
[[wiki/work/implement-sensor-fixes-and-cleanup-test-code/lifecycle-checkpoint-review]].

Native suite 249/249, zero failures/skips; isolated Release publish succeeds.
Managed SHA-256 `b3042fd9e3a57969b95bc06697e5559130abf68a85a65963133ae91152874462`;
workload SHA-256 `0649ca7131ec9eadf57014473bebd376176385933b968d04541a079cf969a102`.
35 batches/672 pairs, one DuckDB worker, normal ETL, opt-in readiness/barrier, no
post-workload wait. Shutdown 6.60 s, no force, workload/collector exit 0.
Checked TCP owners 672/672 and supported file activity presence complete; Start/Stop
receipt max 3.539/3.552 s. No failure reproduction in this cell.

Private timing observer is armed before batch 19 until batch 23; 9,366 accepted
records, zero refusals/errors. Scope covers instrumented outermost caller acquisitions,
excluding reentrant acquisitions; it does not cover every resolver method. First-cell
publish lacks the subsequent direct `ResolveProcessAtTime` observer and PID tagging;
second diagnostic adds these, so hashes/coverage must not be presented as identical.

| Caller, full armed interval | Calls | Hold total | Hold max | Wait p99 / max |
|---|---:|---:|---:|---:|
| Fork registration | 537 | 1.424 s | 32.04 ms | 23.34 / 33.87 ms |
| Start/exec registration | 368 | 1.249 s | 11.70 ms | 33.53 / 52.20 ms |
| Stop registration | 537 | 0.932 s | 25.78 ms | 24.57 / 41.10 ms |
| Refresh registration | 139 | 0.401 s | 8.37 ms | 1.03 / 1.36 ms |
| Hash lookup | 4,014 | 0.702 s | 7.74 ms | 23.64 / 58.02 ms |
| Snapshot lookup | 220 | 0.226 s | 9.09 ms | 26.72 / 39.07 ms |

In the first four one-second windows, measured lifecycle occupancy totals **2.895 s**
versus measured reads **0.651 s**. Lifecycle service is approximately 0.63–0.75 s
per second there; priority can remove competition but not this work. These windows
include workload/background processes, not just 128 controlled pairs. Do not equate
2.895 s with a rigorous controlled-event completion bound or predict a p99 pass.
Second cell adds PID tagging to reconcile controlled parent/child demand.

Registration SQL statement scopes: fork 895 calls/1.309 s, Start 368/1.160 s,
Stop 457/0.788 s, Refresh 139/0.397 s. SQL is nested inside hold, not added to it.
Fork scope includes the existence check and insert, while skipped fork inserts have
only the check. Stop also performs state-read work. Reconciliation and parent-repair
SQL are not comprehensively tagged. Statements are not transaction counts.

## Current ownership and sequence

```text
kernel ring -> sensor callback (native record consumed/copied)
  -> synchronous enrichment (identity/parent/history reads)
  -> EventChannel.Send: owner/parent resolution
  -> ProcessResolver.RegisterProcess under shared DB lock
       existing-row checks / mutation / pending-exit application
       active/cache updates after successful statement
  -> optional parent-attribution retry (birth already registered)
  -> Esper projection -> serializers -> Parquet

owner/retry threads -> same resolver lock -> committed lifetime lookup
maintenance         -> same lock -> reconciliation/retention/cache invalidation
```

Current sensor callbacks synchronously perform SQL/enrichment and delivery, so
single-acquisition wait does not measure time queued earlier in a kernel ring or
callback sequence. `EventChannel` registers the birth before scheduling parent retry.
`RegisterProcess` catches some mutation errors; a return alone is not a durable-success
acknowledgment. The DB currently uses successful statement/autocommit boundaries,
not a claimed power-loss guarantee. Multiple Start/pending-exit statements are not
one explicitly atomic transaction today. Full callback/request/commit/publication
correlation remains missing; no speculative in-memory publication is selected.
<!-- GROUND_TRUTH: ../wintap/wintap/core/infrastructure/EventChannel.cs §Send; ../wintap/wintap/core/infrastructure/ProcessResolver.cs §RegisterProcess, UpsertProcessStart -->

## Alternatives for review

| Option | What it addresses | Necessary design work / limit |
|---|---|---|
| Current synchronous path | Existing ordering/visibility behavior | Short-run variability and unavoidable write demand remain; no reliable envelope claim |
| Bounded single-owner priority service | Explicit scheduling and lifecycle reservation | Must isolate pre-registration enrichment too, avoid recursive requests, preserve native ownership and bulk progress; cannot remove lifecycle SQL cost |
| Equivalent ordered write reduction | Remove demonstrably redundant statements | Prove fork-after-exec/Stop equivalence; preserve return semantics and metadata, measure net service reduction |
| Bounded transaction batching | Amortize commits | Separate trial; commit before any publication; deterministic lifetime ordering, failure rollback, max size/age and shutdown rules |
| Separate readers | Reduce read/write competition | Connection ownership and committed snapshot visibility require separate review |
| Speculative identity visibility | Earlier owner resolution | Not selected: violates persistence-before-visibility without an explicit contract change |

## Ordering/failure contract for any proposed service

- **Capture owner:** native callback copies every needed value into bounded owned
  storage before return. Admission is not durable registration; no pointer escapes.
- **Mutation owner:** one serialized lifetime mutation executor; same-lifetime arrival
  order preserved, cross-ring order not invented. Identity is PID + birth/hash, not PID.
- **Publication owner:** publish only after configured successful DB commit; failed
  SQL publishes nothing new. Explicit result distinguishes committed, pending,
  skipped-equivalent and failed—not a bare void return.
- **Reads/parents:** event-time lookup against committed state; no synchronous service
  reentry from its own executor. Resolve parents without dependency cycles; preserve
  pending Stop/late Start and original retry deadline. Notify outside execution locks.
- **Bounds/fairness:** separate lifecycle/bulk entry and byte budgets, per-stream bulk
  progress quota, maximum turn duration/nonpreemptible DB time. Numeric quotas are
  blocked on measured per-job cost, record sizes and arrival envelope; do not guess
  larger capacities. Preserve existing limits until explicitly reviewed.
- **Maintenance:** serialize retention/mutation/invalidation, bounded sweep work;
  do not erase retained exit evidence. Repeated exec and Refresh retain current rules.
- **Failure/crash:** explicit admission rejection, SQL rollback/failure and outstanding
  counters. Volatile accepted work is not crash-durable; recover only committed DB
  state under existing guarantees. No silent retry transition duplication.
- **Shutdown:** quiesce producers, drain readable kernel records, drain admitted
  mutations/commit/publication, attribution, windows, serializers. Stage timeout
  reports incomplete work, not success; callbacks must finish before native release.

Counters must reconcile accepted, committed, published, delivered, rejected and
outstanding by owner/stage. Current diagnostic SQL/lock receipts cannot provide that
end-to-end conservation and must not be marketed as doing so.

## Implementation gate

### Second and final diagnostic; selection

Second native suite **249/249 passes**, publish succeeds. Managed SHA-256
`c8a52872ce5ae6d14f0cab40dc486a4b7f218a535d02b2253ce87a987008099e`;
workload hash unchanged. Added direct durable-read outer scope and registration PID
tagging; this is a diagnostic coverage change, not an equivalent-overhead comparison.
Shutdown **6.75 s**, no force, workload/collector exit 0. Actual burst **194.09 pairs/s**.
Checked TCP owners **664/672**, missing **8 Writes / 4 Deletes**, all file gaps batch
19. File/TCP capacity refusals **46/83**, exhaustion zero. Start/Stop receipt p99
**2.889/3.035 s**, maxima **3.004/3.051 s**. No increased load was used.

Timing observer retained **11,915 records**, zero refusals/errors. Controlled burst
PID set joins independent parent/child records; PID tagging is local to this short
interval, not a general lifetime-safe correlation identifier.

| Armed-window demand | Calls | Measured hold |
|---|---:|---:|
| Controlled parent/child fork registrations | 256 | 0.846 s |
| Controlled parent/child Stop registrations | 256 | 0.381 s |
| Other Start/exec registrations | 364 | 1.165 s |
| Other fork registrations | 278 | 0.446 s |
| Other Stop registrations | 278 | 0.452 s |
| Direct durable reads | 1,041 | 0.889 s |
| Hash reads | 4,803 | 0.650 s |
| Snapshot reads | 252 | 0.223 s |

Controlled measured mutation service **1.227 s**, plus **2.063 s** of other lifecycle
service across the armed interval. This is demand observed over burst/recovery,
not a rigorous two-second deadline bound: arrivals are spread, not all queued at
once, and background work outside this window is unmeasured. Individual registration
wait maxima are **26.26–56.38 ms**; callback backlog and multiple sequential requests
remain distinct. Whole-window read service is **1.762 s**. Lifecycle service is not
negligible; removing read competition alone cannot be assumed to solve all tails.

**Decision:** propose an isolated, equivalent **fork birth check/insert statement
reduction** first, ready for review. Current fork registration checks `COUNT(*)`
then inserts if absent. Under the existing serialized connection, investigate one
parameterized `INSERT ... ON CONFLICT(pid_hash) DO NOTHING RETURNING pid_hash` for
the fork-only branch, leaving the non-fork upsert untouched. A returned row means
birth inserted; no row means existing identity preserved and existing skipped-birth
behavior retained. Confirm provider support/return semantics before selecting syntax.
This targets an observed redundant round trip without adding population reads, new
queues, speculative visibility or asynchronous persistence. It is a proposal, not
an implemented or proven speedup; see the separate instruction draft.

Priority service remains a design alternative, **not selected for immediate coding**.
Numeric quotas/memory limits, full callback-to-commit evidence, bulk fairness,
nonpreemptible cost bounds and explicit mutation-success APIs remain unresolved.
Do not bundle batching/service isolation with the fork trial. If equivalent write
reduction does not produce meaningful service savings and repeatable coverage/tail
benefit, return that result rather than claiming a full service rewrite is proven.

### Evidence still missing

No new event-stage trace was enabled in these two cells; missing file/TCP events
cannot be assigned to kernel, retry, Esper or Parquet stages. Full occurrence-to-
registration, callback entry, per-event commit/publication and conflict-free identity
audits remain incomplete. Owner versus retry readers share method labels, so their
individual occupancy is not separated. The observer includes parameter-free SQL
timing and bounded lock records, not all SQL statements/transaction commits. Focused
observer failure/cap tests were not added; existing 249 native regressions were run.
Diagnostic overhead differs from frozen baseline and has not been isolated. These
limits block qualification and confident numeric service-policy selection.

Requested designer disposition: approve/revise the fork statement-reduction trial
and budget, or require targeted missing-stage evidence before any behavior change.
No third capture or implementation is authorized within this checkpoint.

Proposed instruction: [[wiki/work/implement-sensor-fixes-and-cleanup-test-code/fork-write-reduction-instruction-draft]].
No service/batching code should start from this review draft. Test scope
must include late fork/exec/Stop ordering, PID reuse, pending Stop/late parent,
SQL failure, callback ownership, capacity/fairness and shutdown, followed by repeated
operation-aware original-pattern bursts. Resource plateau, aged state, target and
Windows qualification remain separate gates.

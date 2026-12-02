---
title: "Review: Lifecycle Checkpoint and Fork Write Proposal"
type: diagnostic
confidence: medium
grounded_by:
  - wiki/work/implement-sensor-fixes-and-cleanup-test-code/lifecycle-service-checkpoint-return.md
  - wiki/work/implement-sensor-fixes-and-cleanup-test-code/fork-write-reduction-instruction-draft.md
  - ../wintap/developer_docs/audits/lmb-03-lifecycle-service-checkpoint.md
  - ../wintap/wintap/core/infrastructure/ResolverBurstDiagnostics.cs
  - ../wintap/wintap/core/infrastructure/ProcessResolver.cs
  - ../wintap/devtools/linux_mixed_resolver_budget.py
policy: agent-editable
last_validated: 2026-11-29
repo_scope: cross-repo
implementation_area: data-pipeline
event_domain: cross-domain
audience: mixed
status: draft
source_paths: ../wintap/wintap/core/infrastructure; ../wintap/devtools; wiki/work/implement-sensor-fixes-and-cleanup-test-code
tags: [feature-work, review, lifecycle, performance, diagnostics]
---

# Review: lifecycle checkpoint and fork write proposal

## Disposition

Accept the checkpoint as **partial diagnostic progress**. Original-load burst
qualification still fails; priority service and transaction batching are not yet
justified selections. Recommend the fork-only statement reduction as the next
small experiment, subject to the measurement and equivalence gates below and an
explicit execution budget. The draft's 1–2-day estimate does not extend the human's
six-hour limit. This review does not start another repair or capture.

Reviewed the return, proposed instruction, verification, Wintap audit, live resolver,
observer, summary script and EventChannel registration path. Capture results and
249/249 native test passes are implementor-reported; private capture artifacts and
tests were not independently rerun in this review.

## Results that matter

| Gate | First diagnostic | Second diagnostic |
|---|---:|---:|
| Checked TCP owners | 672/672 | 664/672 |
| Missing supported Writes / Deletes | 0 / 0 | 8 / 4 |
| Start / Stop receipt maximum | 3.539 / 3.552 s | 3.004 / 3.051 s |
| Shutdown | 6.60 s | 6.75 s |

Second-cell file/TCP capacity refusals are 46/83, with zero exhaustion. Shorter
receipt tails coexist with missing observations; tails among observed events cannot
establish completeness. The observer changed between cells, so these are failure
reproduction/diagnostic results, not a matched performance comparison.
<!-- GROUND_TRUTH: wiki/work/implement-sensor-fixes-and-cleanup-test-code/lifecycle-service-checkpoint-return.md §First diagnostic cell, Second and final diagnostic; selection -->

## Findings and required revisions

### 1. Hold intervals extend beyond lock release

The caller uses `using (burst) lock (_dbLock) { ... }`. C# exits the inner lock
before disposing the outer scope; `Scope.Dispose()` then samples `Ended`.
Preemption between release and disposal can inflate a hold interval and overlap
another thread's interval. The summary clips and sums these intervals as occupancy
without excluding that post-release time. Acquired is also sampled after entry.
The measured 1.227 s controlled, 2.063 s other lifecycle and 1.762 s read totals
therefore describe **instrumented scope durations**, not exact physical occupancy
or a rigorous capacity bound. The return already rejects a deadline bound; this
additional source-level limitation should accompany the numbers.

Before using occupancy to choose a service policy, timestamp completion in a
`finally` inside the lock, including early-return/exception paths; enqueue records
after release. Retain explicit observer/scheduler overhead limits and check interval
overlap. Do not retroactively label the existing measurements corrected.
<!-- GROUND_TRUTH: ../wintap/wintap/core/infrastructure/ProcessResolver.cs §RegisterProcess; ../wintap/wintap/core/infrastructure/ResolverBurstDiagnostics.cs §Scope.Dispose; ../wintap/devtools/linux_mixed_resolver_budget.py §main -->

### 2. Measurement overhead is on the hot path

When configured, each eligible outer request calls `File.Exists` to test the arming
file, even outside the armed interval. While armed, SQL record construction and
channel admission also execute within resolver work. Zero trace refusals/errors
does not establish negligible overhead. Both comparison sides need identical
observer coverage/settings; a trace-disabled check is needed before transferring
the result to normal collection. Current native regressions do not independently
verify observer overflow/failure/shutdown behavior.
<!-- GROUND_TRUTH: ../wintap/wintap/core/infrastructure/ResolverBurstDiagnostics.cs §Request, Sql, Record, Close -->

### 3. Fork reduction is plausible, but duplicate cost and commit semantics matter

The existing fork branch checks existence and returns false immediately for a
duplicate; an absent fork proceeds through the parameterized insert/upsert.
Replacing this with conflict-no-op insert/returning may save one execution for new
births, while making duplicate handling more expensive. Total fork hold includes
more than the existence check, so the reported 0.846 s is not a savings estimate.

First verify against the pinned managed/native provider, with a file-backed database:

- Exactly one returned row on insertion and none on conflict, including repeated
  execution and concurrent callers through the existing serialized registration path.
- Fully complete/dispose the statement result before returning success or publishing
  active identity. Verify committed visibility and reopen behavior; a returned row
  alone must not be assumed to prove commit completion.
- Duplicate fork preserves every existing field and skips registration side effects,
  including after exec, Refresh and Stop. Preserve pending Stop, parent linkage,
  PID reuse and failed-write behavior through the public registration path.
- Measure absent and duplicate cases separately, including command construction,
  binding, execution, result consumption and disposal. Use their measured burst mix
  to estimate net work saved; statement-count reduction alone is insufficient.

The current fork/non-fork distinction and publication order are clear enough to
justify this small feasibility check without first designing a new queueing system.
It remains a hypothesis, not a promised backlog fix.
<!-- GROUND_TRUTH: ../wintap/wintap/core/infrastructure/ProcessResolver.cs §UpsertProcessStart, RegisterProcess -->

### 4. Loss location and registration latency remain open

No per-event stage trace was enabled. Capacity refusals count attempts, not unique
missing events, and do not assign all missing observations to the retry queue.
Individual lock waits of tens of milliseconds cannot explain or exclude earlier
callback/ring backlog. Receipt tails are not occurrence-to-successful-registration
tails; EventChannel's register-return marker can follow a caught mutation error.
Future comparisons must retain these distinctions and report conflict checks as
performed or missing, rather than promoting presence checks to identity correctness.
<!-- GROUND_TRUTH: wiki/work/implement-sensor-fixes-and-cleanup-test-code/lifecycle-service-checkpoint-return.md §Evidence still missing; ../wintap/wintap/core/infrastructure/EventChannel.cs §SendCore; ../wintap/wintap/core/infrastructure/ProcessResolver.cs §RegisterProcess -->

## Recommended next decision

Revise the instruction with the above gates. If another trial is budgeted, start
with provider/equivalence and per-case cost feasibility; stop if net benefit is
negligible or return/commit semantics are unsuitable. Only then run a Linux-only
opt-in candidate against an identically instrumented baseline, in repeated matched
fixed-burst comparisons. Preserve the existing deadline unless the human changes it.

Distinguish **useful local optimization** from **burst repair qualified**. A correct,
measurably faster fork path with continuing operation gaps remains an incomplete
repair and cannot unlock longer qualification as a pass. Return that outcome without
adding cache changes, batching, priority service or a dependency upgrade to the trial.

Keep the current two-cell checkpoint closed. Next execution requires the revised
Wintap instruction and budget decision; no commit or push is requested by this review.

---
title: "Catch-up retrospective and next-round improvements"
type: diagnostic
confidence: medium
grounded_by:
  - wiki/work/raw-sensor-compaction-revisited/verification.md
  - ../Wintap-PyUtil/extras/raw-sensor-compact/src/raw_sensor_compact/s3_compaction.py
policy: agent-editable
last_validated: 2026-12-09
repo_scope: cross-repo
implementation_area: data-pipeline
event_domain: cross-domain
audience: mixed
status: draft
source_paths: wiki/work/raw-sensor-compaction-revisited; extras/raw-sensor-compact
tags: [compaction, retrospective, operations]
---

# Catch-up retrospective

## Assessment

The approximately nine-hour session was primarily **preparation and recovery
overhead**, not compaction runtime. Ten recorded batch durations before the final
running invocation total about **27 minutes**. Inventory, development, testing,
reconciliation, uploads and human turnaround are not fully timed, so the remaining
elapsed time cannot be apportioned precisely.

The prior 112-hour run took 19m12s with twelve workers; the current four-worker
milestone took 3m10s for four hours. Different host, resources and inputs make these
unmatched comparisons. More importantly, a routine catch-up became launcher
development and migration rather than use of a ready operational tool.

## Avoidable problems

| Problem | Improvement |
| --- | --- |
| Shipped tests depended on macOS/developer paths. | Test the actual release bundle on Linux before handoff. |
| Recovery cleared S3 but missed existing local spill. | One checked recovery procedure covers receipt, output, spill and audit. |
| Repeated COPY failures before reviewing transport policy. | Inspect timeout/retry settings on first failure; investigate recurrence before unchanged dispatch. |
| Valid compaction exited failed because progress uploads failed. | Report data certification separately from operational/reporting status. |
| Hardcoded migration trust needed repeated repairs. | Version receipt compatibility; exercise every known prior profile/attempt and keep synthetic trust test-only. |
| Worker edited a released local reference. | Read-only release artifacts; separate candidate directories and isolated source patches. |
| Cutoff aged during development. | Prepare the release first, then freeze the latest complete hour when ready to inventory. |
| Repeated reviews, suites and user round trips. | Complete worker acceptance checklist; one combined return per meaningful revision and only actionable operator gates. |
| Documentation stored superseded prompts and every iteration. | Keep current runbook, accepted evidence, limitations and audit references; remove the random walk. |

These include assistant mistakes, not unavoidable safety overhead. Receipt checks,
source retention, scoped cleanup and isolating unrelated work were necessary and
should stay. Request retry and immutable progress snapshots are implemented, but
the successful canary does not establish the root cause of every previous error.

## Next-round priorities

1. **Ready reusable launcher:** routine cutoff/attempt changes should not require
   code or identity-allowlist edits. Separate development from operations.
2. **Complete bounded recovery:** clear only exact unreceipted partial output,
   use fresh spill state, retain audit and cap attempts; automation needs approval.
3. **One reconciliation snapshot:** v7 used 162 new-raw pages out of 3,722 total
   listing pages. Reduce redundant destination/receipt probing without weakening
   validation; page counts are not an elapsed-time attribution.
4. **Concise observable status:** requested/dispatched/certified/failed/deferred and
   reporting errors, phase durations and available retry diagnostics.
5. **Lean tests/docs:** parameterize genuine duplication; keep regressions for
   portability, historical receipts, partial writes, deadlines and report snapshots.

Target: an unchanged-profile catch-up reaches dispatch through one inventory review,
not another coding session. Requalify only relevant changes; then one bounded backlog
invocation and final receipt/output verification. Cron is a separate future task,
not a workaround for unreliable manual recovery. No active-run change is authorized
by this retrospective.

## Subsequent result

The focused manual launcher completed ten newly closed hours through December 9
15 UTC exclusive in 10m55s. The human ran setup, reviewed inventory and dispatched
the backlog. One stale template-cutoff test assertion required a test-only fix;
qualifying prepared configurations, not only templates, remains a release lesson.
No scheduling, automatic cleanup or compactor changes were needed. Exact v7 baseline
trust remains tactical rather than general recurring-continuation support.

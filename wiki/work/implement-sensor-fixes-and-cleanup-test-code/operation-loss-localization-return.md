---
title: "Operation Loss Localization: Non-Reproduction and Evidence Boundary"
type: diagnostic
confidence: medium
grounded_by:
  - wiki/work/implement-sensor-fixes-and-cleanup-test-code/post-fork-loss-localization-direction.md
  - wiki/work/implement-sensor-fixes-and-cleanup-test-code/verification.md
  - ../wintap/developer_docs/audits/lmb-05-operation-loss-localization.md
  - ../wintap/devtools/linux_mixed_trace_readback.py
  - ../wintap/devtools/test_linux_mixed_trace_readback.py
  - ../wintap/tests/Lintap.Tests/BurstTraceControlTests.cs
  - ../wintap/wintap/core/infrastructure/AttributionTrace.cs
  - ../wintap/wintap/core/infrastructure/ProcessResolver.cs
policy: agent-editable
last_validated: 2026-11-29
repo_scope: cross-repo
implementation_area: data-pipeline
event_domain: cross-domain
audience: mixed
status: draft
source_paths: ../wintap/devtools; ../wintap/wintap/core/infrastructure; ../wintap/tests
tags: [feature-work, loss-localization, attribution, non-reproduction]
---

# Operation-aware localization return

## Outcome

**Later scope clarification:** [[wiki/work/implement-sensor-fixes-and-cleanup-test-code/failed-output-identity-audit-return]]
finds all seven Write/four Delete oracle gaps as raw unknown-owner rows. Two TCP
owner gaps have unknown-owner endpoint candidates with ambiguous unique correspondence.
Historical "missing"/"absence" below means absent under expected identity, not proven
absent from all output. Last managed retry/registration stage is still unknown.

**Blocked on traced failure reproduction; no behavior repair selected.** The
trace-disabled control reproduced gaps; the burst-traced cell did not. Both use
the same managed artifact, workload and collection configuration. Offered burst
rates differ by approximately 0.3%, but background activity, scheduling and trace
overhead are not controlled enough to assign causality. Passing the traced cell
does not qualify the original envelope or prove that tracing fixes the cause.

Start **19:59:42 UTC**, readiness gate **20:44:42**, maximum return **21:59:42**;
original **23:28:46** outer limit unchanged. Two-cell cap reached. No third run,
increased load, speculative repair, default change or deployment.

Return completed **20:09:28 UTC**, before the readiness/final deadlines. No collector
remains running. Complete persistent wiki diff/new return/instruction/audit privacy,
links and whitespace checks pass. Early return reflects the decisive two-cell
non-reproduction blocker, not completion of missing-stage qualification.

## Tests and diagnostic changes

- Six Python fixtures pass on native Linux: activity-specific gaps with Open/Close
  present, unknown-hash retry chains, reused-PID/conflicting identity, captured boot
  validation, incomplete/error/refused/truncated trace and explicit projection-row links.
- Native Linux suite **252/252**, zero failures/skips: 251 previous tests plus one
  Unix datagram arm-state test. Isolated Release self-contained publish succeeds.
- Activity-aware keys replace path-only completeness. Candidate discovery does not
  require the final expected hash: path/activity/PID plus captured event lifetime,
  or available TCP port/time evidence, seeds managed EventId chains. Ambiguous
  lifetimes, conflicts and multiple managed events remain explicit.
- Captured epoch/tick/clock mapping required; no live analysis-machine boot fallback.
- Bounded in-memory trace control arms around batches 19–22, while setup/shutdown
  metadata remain recorded. No filesystem probe per event. Existing record/byte
  budgets remain unchanged. The flawed resolver lock observer remains disabled.
- Actual successful birth/Stop mutation markers and failure markers distinguish
  statement completion from bare registration return. These are not crash-durability
  guarantees or full multi-statement transaction acknowledgments.

## Two-cell results

Both: 35 batches/672 pairs, original 16/128/every-twentieth pattern and three-second
pause, one DuckDB worker, normal ETL, opt-in readiness/barrier, zero post-workload wait.

Managed SHA-256 `5273a25eaaf0a84e59116b1cf9642106efd59100a9d080809d5323143dd97a37`;
workload SHA-256 `04aca59b065531d83388fc1cec9cf40f5449b965b78e2005a397942074ca9fa2`.
Private run labels: `linux-mixed-c4-off-20261129`, `linux-mixed-c4-on-20261129`.

| Check | Trace off | Burst trace on |
|---|---:|---:|
| Actual burst pairs/s | 199.58 | 198.95 |
| Checked TCP owners | 670/672 | 672/672 |
| Missing Writes / Deletes | 7 / 4 | 0 / 0 |
| Missing Open / Read / Close | 0 / 0 / 0 | 0 / 0 / 0 |
| File / TCP retry capacity refusals | 40 / 22 | 0 / 0 |
| File / TCP exhaustion | 0 / 0 | 0 / 0 |
| Start receipt p99 / max | 3.396 / 3.632 s | 2.966 / 3.086 s |
| Stop receipt p99 / max | 3.175 / 3.204 s | 3.137 / 3.147 s |
| Shutdown | 5.34 s | 6.01 s |
| Workload / collector exit | 0 / 0 | 0 / 0 |
| Forced stop | No | No |

All control file gaps localize to batch 19. Presence checks do not prove exactly-once,
full lineage or successful-byte conservation. TCP known-port evidence was present
in the traced cell, but full endpoint/time conservation remains unqualified. Retry
refusals count attempts, not unique lost events. Receipt tails are not direct
occurrence-to-registration latency.

## Synthetic gap table and stage boundary

| Synthetic group | Count | Expected evidence | Last positive managed stage | Identity/retry/output interpretation |
|---|---:|---|---|---|
| Control Write gaps W01–W07 | 7 | Controlled child lifetime, payload path, Write | Unknown: tracing disabled | No per-event identity or retry attribution; output absence checked independently |
| Control Delete gaps D01–D04 | 4 | Controlled child lifetime, payload path, Delete | Unknown: tracing disabled | Other activities on a path do not establish Delete delivery; no stage inference |
| Control TCP gaps T01–T02 | 2 | Controlled child lifetime and acknowledged connection | Unknown: tracing disabled | Owner presence absent; no unique refusal/event association or loss boundary |
| Traced missing supported activities/owners | 0 | Same workload contract | No missing event to localize | Non-reproduction, not elimination of underlying defect |

Real per-operation paths, lifetime/hash evidence and detailed traces remain private.
No control gap can be correlated to the other run by PID/hash/path; those are
different process lifetimes and paths. Consequently the gap table returns a precise
unknown boundary rather than borrowing passing-cell receipts as failed-cell evidence.

## Positive trace evidence and completeness

Burst trace accepted/written **162,387 / 162,387** receipts, **93,641,794 bytes**
before terminal-summary accounting. Capacity **32,768**, maximum records **250,000**,
maximum bytes **128 MiB**, string cap **512**. Zero queue/byte refusals, errors,
discarded receipts or truncation; terminal summary closed, arm/disarm observed.
**619,782** scoped-out observations are intentional scope filtering, not loss counts.
Completeness applies to accepted diagnostic scope, not every kernel or managed event.

Across all armed-window traffic, **2,507 managed-message chains** had owner-miss
followed by owner-resolved: **1,232 File / 1,275 TCP**. All include an initially empty
hash followed by a resolved hash. This demonstrates readback retaining unresolved
chains; it does not prove controlled-only recovery or universal attribution correctness.
No mutation-failure markers were observed. Recorded stages include producer preparation,
file aggregation/sender, retry admission/invocation, owner resolution, Esper,
serializer and Parquet finalization, plus query setup and shutdown boundaries.
Aggregation creates new objects; EventId is not an end-to-end conservation identifier.

## Precise blocker and next review boundary

**Missing-event fate is unobserved in the only failing cell.** Tracing may perturb
the scheduling race, and a single off/on pair cannot distinguish this from natural
run variability. No identity defect, retry-admission repair or Esper/serializer
repair can be justified from the missing observations alone.

Next review should authorize a lower-perturbation failed-event observation strategy
before any behavior change: earliest producer-entry and operation/lifetime-qualified
bounded in-memory evidence, retained until after the burst rather than synchronous
record construction/queueing on every retry. This is a diagnostic design boundary,
not an implementation selection. It needs explicit memory/record budgets, scope
coverage, thread-safety and failure/overflow tests, and measured observer effects.
No estimate for a behavior repair is defensible until a traced failing cell exists.
Existing fixture and readback improvements are retained, not promoted as production
instrumentation. Any follow-up budget/capture/implementation requires review.

Qualification, aged state, stop-under-load, broader targets and native Windows
remain open. No commit, push, installed-package/service replacement or default promotion.

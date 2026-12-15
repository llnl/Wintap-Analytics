---
title: "Offline Observer Readiness: Scope Budget Blocker and Tested Corrections"
type: diagnostic
confidence: medium
grounded_by:
  - wiki/work/implement-sensor-fixes-and-cleanup-test-code/compact-observer-review.md
  - wiki/work/implement-sensor-fixes-and-cleanup-test-code/verification.md
  - ../wintap/devtools/linux_mixed_selector_replay.py
  - ../wintap/devtools/test_linux_mixed_selector_replay.py
  - ../wintap/tests/Lintap.Tests/BurstTraceControlTests.cs
  - ../wintap/wintap/core/infrastructure/AttributionTrace.cs
policy: agent-editable
last_validated: 2026-11-29
repo_scope: cross-repo
implementation_area: data-pipeline
event_domain: cross-domain
audience: mixed
status: draft
source_paths: ../wintap/devtools; ../wintap/tests; ../wintap/wintap/core/infrastructure
tags: [feature-work, offline-replay, diagnostics, readiness]
---

# Offline readiness return

## Outcome

**Not ready for further capture.** Both healthy retained traces exceed the proposed
online selector's identity and record budgets. Metadata reservation and compact
failure-path accounting are corrected and tested, but no runtime selector is integrated
or qualified. No collection repair selected; original failed-event fate remains unknown.

Started **22:27:56 UTC**, target 60–90 minutes; no useful extension needed. Stopped on
the demonstrated scope blocker rather than enlarging limits or launching another run.

## Replay evidence

Selector processes records in arrival order, without final expected hashes or future
PID knowledge. Workload payload paths, loopback endpoints and process lifecycle receipts
are eligible. It retains first object/stage/owner-state transitions, separating message,
projection and row namespaces, and counts repeated same-state attempts by stage. It
preserves unknown-owner states, producer evidence, owner transitions, retry outcomes,
successful mutations and selected output receipts. Scope remains broader than controlled
traffic; excludes nonloopback/background files and some intermediate stages explicitly.
This is replay selection, not proof that every required output link is preserved online.

Both source exports pass parsed count/sequence/summary completeness. Proposed limits:
**32,768 bulk records, 8,192 identities, 256 control records**.

| Replay | Original complete on | Reverse complete on |
|---|---:|---:|
| Source receipts | 162,387 | 167,927 |
| Accepted bulk at proposed limits | 25,509 | 22,996 |
| Identity refusals | 25,395 | 28,891 |
| Identity headroom | 0 | 0 |
| Metadata retained / headroom | 126 / 130 | 126 / 130 |
| Full selected bulk demand, analysis-only | 50,904 | 51,887 |
| Full distinct identity demand | 19,474 | 20,446 |
| Full encoded bytes including metadata | 29,037,264 | 29,952,166 |
| Repeated miss/admission receipts collapsed | 524 | 1,168 |
| String occurrences | 267,463 | 273,780 |
| UTF-16 string content bytes | 13,952,794 | 14,994,456 |

Analysis-only larger limits enumerate demand, **not an approved runtime increase**.
Full demand exceeds bulk limits by 18,136/19,119 records and identity limits by
11,282/12,254. Encoded bytes fit 32 MiB but do not establish retained memory. Strings
are counted per occurrence, not deduplicated allocations; headers, weak tables,
correlation keys, counters, serializer and flush allocations remain additional.
Repeat collapse alone saves little because most records represent distinct objects.

Private outputs: `offline-selector-budget.json` and `offline-selector-demand.json`
under retained complete on/reverse-on capture roots. No actual identifiers copied here.
Replay cannot recover events absent from those passing traces or measure runtime cost.

## Tested corrections and memory accounting

Native suite **257/257**, zero skips/failures; two new selector fixtures pass.
Fixtures distinguish known terminal refusal, fallback and pre-Esper handoff from
absent output, count repeat states, and preserve metadata after bulk/identity overflow.
Existing six readback fixtures remain unchanged by this tranche; no new live publish
or capture was performed.

Compact mode now reserves **256 separate metadata slots**, reports their accepted/
refused counters and final armed state, and exports frozen bulk/control receipts in
sequence order. Metadata admission survives bulk overflow. These tests do not establish
metadata output survival after byte-cap exhaustion or failed I/O; those remain explicitly
incomplete evidence. Output byte budget is shared, not independently reserved.

Actual native value-slot size is **768 bytes**. For 32,768 bulk + 256 control slots,
array elements consume **25,362,432 bytes (24.1875 MiB)** plus array headers. At full
analysis demand, slot storage alone would exceed that capacity; no enlarged allocation
was selected. The previous 1 GiB claim is renamed a **derived accounting ceiling**,
not an enforced runtime byte budget. Clipped strings/weak identity metadata and frozen
export allocations remain unmeasured; no low-memory/low-contention claim follows.

Failure tests establish: all accepted unwritten compact slots accounted as discarded
on initial write failure; slow flush causes Close timeout then completes under the same
writer; concurrent Close freezes admission and reconciles accepted/written; metadata
survives bulk exhaustion. Deferred export now boxes/sorts snapshots after freeze, adding
temporary memory not represented by slot storage. Timeout leaves the writer owning the
stream until it completes; tests release a blocked output, not permanent-I/O recovery.
No production durability or telemetry semantics changed.

## Failing/passing conditions and reproduction hypothesis

| Retained cell | Burst pairs/s | Batch duration, s | Burst offset from workload start, s | Maximum RSS, KiB |
|---|---:|---:|---:|---:|
| Original off, failed | 199.58 | 0.6414 | 66.18 | 1,534,448 |
| Original on, passed | 198.95 | 0.6434 | 66.93 | 1,526,520 |
| Reverse on, passed | 192.95 | 0.6634 | 66.11 | 1,496,820 |
| Reverse off, passed | 199.31 | 0.6422 | 65.94 | 1,402,948 |

Arrival rate alone does not separate failure: the untraced reverse pass is nearly as
fast as the failure. Shared resource samples show variable resident memory and trace
I/O; no exclusive background/Refresh/maintenance-phase or GC attribution is available.
Background lifecycle counts are not independently tied to the failed operations.

**Specific hypothesis for review:** an identity-availability/admission race near the
burst depends on within-batch spacing and background service phase rather than average
pair rate. This is speculative, not a repair finding. Testing needs low-volume evidence
of owner miss/admission/registration timing on the failing workload; not more unchanged
successful cells or larger retry queues.

## Next scope proposal—not capture authorization

Do not expand the observer automatically. Proposed diagnostic design effort remains
**half to one engineering day**: preknown port scope, bounded lifecycle relevance and
collapsed per-message state with explicit transition/output links, separate metadata
output reservation, measured allocation/identity accounting. Current first-stage selector
is not sufficient; exact ports must be made available before traffic, not mined from a
completed workload oracle. If port reservation changes workload timing, freeze and
document the revised workload for both comparison sides.

After reviewed capacity/coverage and failure-path readiness, propose **one matched
trace-on/off pair** with the same frozen diagnostic artifact, original controls,
independent operation readback and no post-workload wait. No such pair is launched or
authorized by this return. Existing compact flag remains off outside isolated diagnostics;
preserve all failed evidence/unrelated work. No commit/push/default/package/deployment.

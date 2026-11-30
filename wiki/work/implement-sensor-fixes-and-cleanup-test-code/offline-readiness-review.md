---
title: "Review: Offline Readiness and Failed-Output Identity Audit"
type: diagnostic
confidence: medium
grounded_by:
  - wiki/work/implement-sensor-fixes-and-cleanup-test-code/offline-observer-readiness-return.md
  - ../wintap/developer_docs/audits/lmb-07-offline-observer-readiness.md
  - ../wintap/devtools/linux_mixed_selector_replay.py
  - ../wintap/devtools/linux_mixed_trace_readback.py
  - ../wintap/wintap/core/infrastructure/AttributionTrace.cs
  - ../wintap/tests/Lintap.Tests/BurstTraceControlTests.cs
policy: agent-editable
last_validated: 2026-11-29
repo_scope: cross-repo
implementation_area: data-pipeline
event_domain: cross-domain
audience: developer
status: draft
source_paths: ../wintap/devtools; ../wintap/wintap/core/infrastructure; ../wintap/tests/Lintap.Tests
tags: [feature-work, review, attribution, offline-analysis]
---

# Offline readiness review

## Disposition

Accept the scope-blocker return and retain the diagnostic corrections. Do not
integrate the current selector or launch another capture. Defer the proposed
half-to-one-day observer expansion pending a cheaper examination of the original
failing output. The approximate time budget permits useful work, not an automatic
commitment to a larger diagnostics project.

Both source traces pass their recorded health checks. Full selected demand is
50,904/51,887 records and 19,474/20,446 identities, versus proposed capacities of
32,768 and 8,192. Repeated-state collapse removes only 524/1,168 receipts. These
results show that repeated-state suppression does not solve this scope problem.
They do not establish a minimal evidence requirement for the controlled workload:
the selector still includes all eligible process lifecycle and loopback traffic.

The report's 257/257 native tests and two selector fixtures are implementor-reported.
This review read source and audit; it did not rerun native tests/private replays.

## Corrections accepted, remaining limits

- Separate metadata admission survives bulk overflow; measured 768-byte slots give
  24.1875 MiB of array elements at the current bulk/control capacities. This is a
  real improvement over treating the derived 1 GiB estimate as measured allocation.
- Tests cover initial output failure, slow-flush timeout/completion and freeze with
  writers, but the concurrency test can close before a writer actually enters Record.
  Strengthen its interleaving if making a specific in-flight-freeze guarantee.
- Metadata still shares the encoded-output byte cap, and sorting/boxing adds flush
  allocation. The return correctly leaves these unresolved.
- The selector's repeat counter is per stage across the trace, not per message.
  Its `(object, stage, owner)` set retains the first occurrence of a state, so a
  later return to the same state loses timing/order detail. It is a first-state
  selector, not a complete transition history; do not use it to prove retry timing.
<!-- GROUND_TRUTH: ../wintap/devtools/linux_mixed_selector_replay.py §Selector.feed; ../wintap/tests/Lintap.Tests/BurstTraceControlTests.cs §CompactFreezeRacingWritersReconcilesAcceptedAndWritten; ../wintap/wintap/core/infrastructure/AttributionTrace.cs §constructor worker -->

## Next assignment: audit identity-independent output in the failed capture

Use the retained original untraced failing run: seven Write, four Delete and two
TCP-owner gaps. First verify its manifest, artifact, captured clock/boot metadata
and expected workload observations. Work privately with original identifiers; put
only aggregate counts and synthetic gap labels in the wiki.

The existing readback defines file presence using `(PID, expected hash, path,
activity)` and TCP presence using the expected PID/hash before endpoint checks.
Consequently a gap can mean **absent under the expected identity**, rather than
absent from all output. The current reports do not resolve that distinction.
<!-- GROUND_TRUTH: ../wintap/devtools/linux_mixed_trace_readback.py §file_gaps, main -->

1. For each missing Write/Delete, search all relevant raw file output by exact
   workload path and activity, initially without PID/hash restrictions. Inspect
   observed PID/hash/name, event interval, counts and bytes. Then classify lifetime
   compatibility using captured evidence. Do not repair or relabel the original data.
2. For each missing TCP owner, search by the acknowledged workload connection's
   available endpoint/port/direction/time evidence independently of owner. A port
   alone is not a unique connection; preserve ambiguous matches and clock uncertainty.
3. Cross-reference durable process rows and lifecycle output for expected identities,
   including eventual registration, exit and parent evidence. Final DB state proves
   eventual state, not availability at the earlier owner lookup; keep that limit.
4. Return one row per synthetic gap: correct-identity output, explicit unknown owner,
   different real owner, time/PID mismatch, ambiguous aggregation/connection, or no
   matching output. Preserve both exact-oracle absence and wider-search results.
5. Where inexpensive, apply the same classification to retained earlier failed
   cells as corroboration. Do not equate attempt-level refusal totals with these
   unique operations or infer kernel loss from absent output.

Target approximately **45–60 minutes** using existing artifacts and offline tools;
extend modestly to complete a promising classification. Prepare the corresponding
Wintap instruction for readback changes if needed. Add focused fixtures for output
under unknown/wrong hashes and ambiguous network matches if extending the tools.
No runtime selector work or live capture is needed for this assignment.

## Decision on return

- **Unknown-owner output exists:** delivery occurred with unresolved attribution.
  Inspect the existing refusal/fallback path and timing contracts as the next
  focused question; aggregate refusals alone still do not prove the exact path.
- **Different real owner exists:** prioritize lifetime/identity correctness and
  reject ambiguous endpoint matches before proposing a resolver change.
- **No matching output exists:** return the confirmed output gap and the smallest
  observation points needed to separate producer, managed admission and projection.
  Scope any future observer to this demonstrated question rather than broad history.
- **Ambiguous or missing capture prerequisites:** state the blocker explicitly.

The goal is a sharper failure classification from evidence already collected.
If this audit is already present privately, surface its commands and sanitized
results rather than repeat it. No collection repair, larger buffers, commit/push
or deployment is selected by this review.

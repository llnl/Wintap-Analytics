---
title: "Designer Update: Closed-lifetime reuse rejected; next decision requested"
type: concept
confidence: medium
grounded_by:
  - wiki/work/implement-sensor-fixes-and-cleanup-test-code/verification.md
  - wiki/work/implement-sensor-fixes-and-cleanup-test-code/dev_handoff.md
  - ../wintap/developer_docs/audits/lmb-02-closed-lifetime-reuse.md
  - ../wintap/wintap/core/infrastructure/ProcessResolver.cs
policy: human-review-required
last_validated: 2026-11-29
repo_scope: cross-repo
implementation_area: data-pipeline
event_domain: cross-domain
audience: mixed
status: draft
source_paths: wiki/work/implement-sensor-fixes-and-cleanup-test-code; ../wintap/wintap/core/infrastructure
tags: [feature-work, designer-review, backlog, qualification]
---

# Designer update — decision requested

<!-- REVIEW NEEDED: select the next design/investigation scope and update the handoff before implementation resumes. -->

## Outcome

The single designer-prioritized closed-lifetime reuse implementation was **rejected
and withdrawn**. It reduced repeated identity reads, but added synchronous population
queries outweighed those savings. Its first burst passed checked activity presence;
the repeat failed coverage/refusals, and receipt tails worsened in both comparisons.
The prior bounded `lmb-01` improvement is retained. **Original mixed-burst support
remains unqualified.** This rejects the tested implementation, not every possible
closed-lifetime reuse design.

The authorized six-hour maximum started 17:28:46 UTC and closed early at 18:18:35
UTC after decisive rejection. No second speculative repair or longer soak was run.

## Evidence for the decision

All four cells used frozen managed artifacts, the same workload hash, **35 batches /
672 pairs**, 16 pairs normally and 128 every twentieth batch, three-second pauses,
normal ETL, one DuckDB resolver worker, existing opt-in readiness/barrier, tracing
off and zero post-workload wait. Actual burst arrival differed and was measured.

| Measure | Baseline 1 | Candidate 1 | Baseline repeat | Candidate repeat |
|---|---:|---:|---:|---:|
| Checked lifecycle/lineage presence | 672/672 | 672/672 | 672/672 | 672/672 |
| TCP owners | 672/672 | 672/672 | 672/672 | 666/672 |
| Missing Writes / Deletes | 3 / 3 | 0 / 0 | 0 / 0 | 15 / 14 |
| File / TCP retry refusals | 20 / 0 | 0 / 0 | 0 / 0 | 93 / 76 |
| Start max receipt delay | 3.696 s | 4.040 s | 3.772 s | 4.147 s |
| Stop max receipt delay | 3.353 s | 3.850 s | 3.278 s | 3.666 s |
| Burst arrival, pairs/s | 184.38 | 200.52 | 199.34 | 195.48 |
| Shutdown | 4.15 s | 5.93 s | 5.94 s | 6.52 s |

File owner/path presence passed 2,688/2,688 in every cell despite missing individual
activities. Missing candidate-repeat Writes/Deletes all localized to burst batch 19.
Retry exhaustion was zero in all cells; refusals are attempt counts, not unique loss.

Reported repeat SQL totals: identity **7.252 → 5.574 s**, registration
**13.196 → 13.985 s**, other/population-inclusive SQL **0.738 → 5.039 s**.
Their sum increased **21.186 → 24.598 s**. Initial closed SQL-hit counts fell
**1,940 → 181**, demonstrating read reuse without sufficient overall benefit.
Registration SQL exceeded identity SQL in every cell.
<!-- GROUND_TRUTH: wiki/work/implement-sensor-fixes-and-cleanup-test-code/verification.md §First frozen candidate burst; §Matched repeats -->

These are reported diagnostic scopes with different background/Refresh counts,
not perfectly matched service-work accounting. Nested lock durations are not physical
occupancy. Receipt delay is not direct registration latency. Presence does not prove
exactly-once, all lineage observations, endpoint/time conservation or kernel-to-Parquet
accounting; exact causal attribution of missing events remains incomplete.

## What is ready now

- Rejected candidate source/diff/tests, frozen publish and all four captures preserved
  privately; no raw identifiers or private capture output embedded in this update.
- Reuse code, added cache helpers and candidate-only tests removed from the active tree.
- Post-withdrawal native tests **249/249 pass**, zero failures/skips; Release
  self-contained publish succeeds and matches the instrumented baseline managed hash:
  `5619d845803e94f1dc5e96e725918c657a942884fd251dff3a3f8d099fc4e4ac`.
- Retained changes are lookup/registration-kind diagnostics, fixed-batch comparison
  controls and captured-boot metadata/readback. Native restore also generated an empty
  linux-arm64 lockfile target entry, not a dependency upgrade.
- All four repositories remain on the matching feature branch. After fetching,
  Wintap/Lintap contain all `origin/develop` commits; Analytics/PyUtil have no develop
  branch and contain all `origin/main` commits. No integration was necessary.
- No collector is running. No new commit, push, defaults, installed-service change
  or deployment. Unrelated work is preserved.

## Recommendation and choices for the designer

**Recommended: authorize a structural design and test-contract checkpoint, not
immediate asynchronous persistence implementation.** Review how lifecycle registration
can avoid competing with owner/retry SQL while preserving durable identity visibility
and ordering. Current evidence supports that review, but does not select a proven
architecture or identify every loss stage.

Alternatively, authorize one narrowly specified attribution study if more stage-level
evidence is required before architectural selection. It should measure outermost
resolver contention, registration service/queue tails and caller-specific lookup work,
without another cache/worker/dependency bundle or a presence-only soak.

Please decide:

1. Structural design checkpoint now, targeted attribution first, or hold this work?
2. Must successful durable persistence still precede identity visibility? If yes,
   candidate designs must preserve it; changing this requires an explicit decision.
3. Which ordering/failure guarantees apply to Start/exec/Refresh/Stop, late parent,
   PID reuse, retention, crash/restart and shutdown? Who owns each stage?
4. What bounded overload/fairness policy and supported-load envelope should be tested?
5. What engineering/time budget and approval artifact govern the next tranche?

The resulting handoff should specify the smallest selected implementation, invariants,
focused failure/race tests, frozen baseline/configuration, repeated operation-aware
burst acceptance and explicit rollback/stop rules. Only passing burst gates should
unlock longer development captures; resource plateau, stop-under-load, accounting,
one-hour target and native Windows gates remain separate outstanding work.

No additional implementation or capture is requested by this update. Await the
designer's decision and revised handoff. Previous effort ranges remain provisional;
re-estimate once the architecture and qualification scope are selected.

## References

- [[wiki/work/implement-sensor-fixes-and-cleanup-test-code/verification]] — authoritative four-cell results and gate table.
- [[wiki/work/implement-sensor-fixes-and-cleanup-test-code/dev_handoff]] — execution constraints and return.
- [[wiki/work/implement-sensor-fixes-and-cleanup-test-code/implementation_plan]] — completed and blocked checklist.
- [[wiki/work/implement-sensor-fixes-and-cleanup-test-code/milestone-engineering-report]] — earlier milestone and qualification tiers.

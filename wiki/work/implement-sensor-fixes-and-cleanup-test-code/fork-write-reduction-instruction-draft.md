---
title: "Instruction Draft: Equivalent Fork Birth Write Reduction"
type: concept
confidence: speculative
grounded_by:
  - wiki/work/implement-sensor-fixes-and-cleanup-test-code/lifecycle-service-checkpoint-return.md
  - ../wintap/wintap/core/infrastructure/ProcessResolver.cs
  - ../wintap/tests/Wintap.Tests/ProcessResolverTests.cs
policy: human-review-required
last_validated: 2026-11-29
repo_scope: cross-repo
implementation_area: data-pipeline
event_domain: process
audience: developer
status: draft
source_paths: wiki/work/implement-sensor-fixes-and-cleanup-test-code; ../wintap/wintap/core/infrastructure
tags: [feature-work, instruction-draft, fork, durability]
---

# Proposed fork birth statement reduction — ready for review

## Revised execution authorization — 2026-11-29

**Feasibility disposition:** provider/result-completion/visibility tests pass, but
production-shaped insert savings are largely offset by slower duplicates. Two runs
estimate only 0.09–0.10 s savings across the inferred 534-call burst/recovery fork mix.
Collector implementation deferred at the net-benefit gate; no behavior trial/capture.
Full native suite 251/251. Details in
[[wiki/work/implement-sensor-fixes-and-cleanup-test-code/verification]]. Remaining
equivalence/observer/qualification gates were not run and are not waived.

Human directed proceeding after designer review. Start **19:27:47 UTC**, end no
later than original **23:28:46 UTC**; no new six-hour allowance. Wintap instruction
`lmb-04-fork-feasibility.md` records the revised gates. Begin with provider/equivalence
and separate inserted/duplicate complete-operation cost; candidate captures are
conditional on feasibility/net benefit, not automatically authorized by fewer SQL
statements. Keep previous checkpoint closed and prior observations historical.

Required additions: file-backed second-connection/reopen commit visibility after
full result completion/disposal; duplicate preserves every field and skips public
registration side effects; failed writes publish no new identity. Correct diagnostic
end timestamp in lock-local finally, emit outside; check overlap and compare identical
observer settings plus trace-disabled control. Capture receipt/registration/conflict/
loss limitations explicitly. Designer review:
[[wiki/work/implement-sensor-fixes-and-cleanup-test-code/lifecycle-checkpoint-review]].

<!-- REVIEW NEEDED: designer approval, budget and Wintap instruction required before implementation. -->

## Proposed smallest slice

In `ProcessResolver.UpsertProcessStart`, replace only the fork-specific existing-row
check plus conditional insert with a single parameterized conflict-no-op insert
that reports whether it inserted. Evaluate DuckDB/provider `RETURNING` support in
an isolated test. Do not alter non-fork upsert, schema, cache bounds, payloads,
parent handling, synchronous mutation or publication order. Keep existing lock.

Return false for existing fork identity exactly as today: do not replace exec/
Refresh metadata, revive a stopped lifetime or apply later registration side effects.
Return true only after successful insertion at the existing configured DB commit
boundary. Failed statement publishes nothing. No power-loss guarantee is added.

## Files and boundary

- Source: `../wintap/wintap/core/infrastructure/ProcessResolver.cs`.
- Tests: `../wintap/tests/Wintap.Tests/ProcessResolverTests.cs`, linked Linux suite.
- Wintap instruction/audit and existing analytics verification/plan/log.
- Linux-only opt-in experiment initially; keep default and Windows branch unchanged.
  Disable flag restores the original path; preserve before/after artifact and diff.
  Do not introduce a new queue or batch. If platform branching obscures equivalence,
  pause for review instead of broadening shared behavior.

## Focused contract tests

First fork creates the same complete row; duplicate fork is a no-op; late fork after
exec/Refresh does not overwrite metadata; late fork after Stop does not reopen;
Stop-before-Start still applies pending exit only on actual insertion; reused PID
uses a distinct birth/hash; known-parent preservation is unchanged. Include SQL
failure and concurrent duplicate admission under the serialized resolver, and verify
return value, stored rows, active cache and subsequent identity lookups.

Run native `dotnet test tests/Lintap.Tests/Lintap.Tests.csproj --artifacts-path
<native-build-root>`, then isolated `dotnet publish wintap/Lintap.csproj -c Release
-r linux-arm64 --self-contained true --artifacts-path <native-build-root> -o
<isolated-publish-root>`. Report shared Windows tests not run; no deployment.

## Falsifiable performance and stopping rule

Measure statement calls/service per inserted and duplicate fork. Require reduced
net serialized fork work, not just fewer SQL labels or shifted costs. Compare frozen
baseline/candidate with matched 35 batches/672 pairs, actual input rates, one worker,
normal ETL, readiness/barrier and zero post-workload wait. Repeat, report every
supported activity, conflicting identities, TCP owner/endpoint/time limits, refusals,
direct registration versus receipt tails, resource bounds and shutdown outcomes.

Reject on identity/order regression, negligible net service savings, repeated
coverage/refusal failure or worsened tails. Do not add batching, service priority,
cache tweaks, waits or worker changes. Passing short gates alone does not close the
feature; longer cells and full accounting remain separate.

## Estimate and approval

Provisional **1–2 engineering days** for provider feasibility, isolated implementation,
focused tests and short repeated comparisons, excluding broader qualification.
Budget must be approved separately; unused outer-window time is not approval.
If RETURNING/no-op semantics are unsupported or require broad changes, return a
blocked result and revise design. No source change, commit/push, default promotion
or package/service replacement is authorized by this draft.

---
title: "To-Do: Evaluate DuckDB 2.x and Prepared Resolver Statements"
type: diagnostic
confidence: medium
grounded_by:
  - ../wintap/Directory.Packages.props
  - ../wintap/wintap/core/infrastructure/ProcessResolver.cs
  - ../wintap/wintap/Wintap.Common.props
  - ../wintap/shared/ai/wintap_mcp_server/wintap_mcp_server.csproj
  - ../wintap/platform/windows/WintapCoreSvcMgr/WintapCoreSvcMgr.csproj
  - https://duckdb.org/2026/10/21/announcing-duckdb-200
  - https://duckdb.org/2026/11/20/announcing-duckdb-201
  - https://www.giorgi.dev/database/duckdb-net-2-0-preview-1/
  - https://api.nuget.org/v3-flatcontainer/duckdb.net.data.full/index.json
policy: agent-editable
last_validated: 2026-11-29
repo_scope: cross-repo
implementation_area: data-pipeline
event_domain: cross-domain
audience: mixed
status: draft
source_paths: ../wintap/Directory.Packages.props; ../wintap/wintap/core/infrastructure/ProcessResolver.cs
tags: [todo, duckdb, performance, resolver, dependencies, upgrade]
---

# To-Do: Evaluate DuckDB 2.x and Prepared Resolver Statements

**Priority:** P2 — Medium (provisional; potentially useful, benefit unmeasured).
**State:** Open.
**Likely next step:** After the current bounded backlog repair, benchmark an isolated
provider/engine upgrade against a frozen candidate, then separately evaluate prepared
hot statements if justified. Do not consume the current six-hour repair window.
**Disposition:** Investigation intake only; no dependency upgrade, preview adoption,
source repair, package deployment or sibling-repository edits authorized by this TODO.

## Evidence and expected benefit

Wintap centrally pins `DuckDB.NET.Data.Full` 1.5.6.1, embedding engine 1.5.6. The
dependency also reaches the MCP server and Windows service manager. Several advertised
.NET read/appender performance improvements already shipped in this baseline.
<!-- GROUND_TRUTH: ../wintap/Directory.Packages.props; ../wintap/wintap/Wintap.Common.props; ../wintap/shared/ai/wintap_mcp_server/wintap_mcp_server.csproj; ../wintap/platform/windows/WintapCoreSvcMgr/WintapCoreSvcMgr.csproj -->

On 2026-11-29, engine 2.0.1 is released, while NuGet lists the .NET provider as
`2.0.1-preview.1`. Recheck package maturity and bundled native version at execution.
Keep Data and Bindings versions aligned; do not substitute an arbitrary native library.

The provider's 2.0 migration notes describe real reusable `Prepare()` behavior,
whereas 1.x `Prepare()` was a no-op. Current resolver code repeatedly constructs
commands without calling `Prepare()`; some mutation SQL interpolates values. Explicit
parameterization/preparation is therefore a more concrete opportunity than assuming
a version-only speedup.
<!-- GROUND_TRUTH: https://www.giorgi.dev/database/duckdb-net-2-0-preview-1/; ../wintap/wintap/core/infrastructure/ProcessResolver.cs -->

**No percentage improvement is established.** Plan on no benefit until measured.
Faster SQL could reduce time under the shared resolver lock, but engine upgrades do
not remove application serialization, redundant requests or synchronous registration.
Async reads may benefit offline Parquet/object-storage analysis more than small local
resolver queries. A modest service-time reduction could sharply reduce queue delay
near saturation; this remains a workload-specific hypothesis, not a promise.
<!-- SYNTHESIS: current resolver architecture and engine/provider release descriptions; no 2.x Wintap benchmark performed -->

## Controlled evaluation

1. Freeze the current repaired candidate, workload, actual arrival rates, worker
   count, readiness/barrier flags, VM resources and native storage. Preserve hashes
   and captured clock/boot evidence. Use isolated databases and build/runtime roots.
2. Run the existing provider/engine baseline with normal Esper/ETL.
3. Change only the matched provider/engine packages and necessary compatibility code;
   repeat the same short failing burst. Record actual native engine version at runtime.
4. Only if warranted, parameterize and prepare selected hot statements as a separate
   intervention. Check parameter rebinding, connection lifecycle, schema invalidation,
   bounded prepared-statement retention and failure behavior.
5. Compare identity-read and registration SQL rates/times/tails, outermost lock wait/
   hold, lifecycle registration/receipt delay, queue age, supported operation coverage,
   retry refusals/exhaustion, CPU/RSS and shutdown. Repeat promising contrasts before
   long original-load qualification. Preserve failures and no-benefit results.

Keep the engine/provider experiment distinct from
[[wiki/work/implement-sensor-fixes-and-cleanup-test-code/dev_handoff]]. Wintap owns
implementation; Wintap-Analytics owns this intake and analysis. CLI/Python readers
are compatibility dependencies, not an implicit authorization to upgrade other repos.

## Compatibility questions and likely code impact

- Central package pin and multiple lockfiles; likely a handful of database-access
  classes rather than a sensor rewrite. Actual compilation/runtime findings determine scope.
- Check stricter numeric reads, `HUGEINT` object results changing to `Int128`, date/time
  conversions, BLOB results, and non-DML `ExecuteNonQuery` return changes.
- Check resolver Start/Stop/Refresh/retention semantics, PID reuse, SQL failure and
  restart recovery, plus ETL/MCP/service-manager consumers of the shared dependency.
- Verify Linux ARM64 and Windows native assets and extension compatibility.
- New 2.0-format databases cannot be read by pre-2.0 engines according to the engine
  migration notes. Test existing-file compatibility and rollback separately; align
  CLI/Python readback versions or explicitly verify a compatible storage configuration.
- Are acceptable non-preview bindings available when selected? Does the measured
  benefit justify provider maturity and cross-platform qualification costs?

## Provisional effort estimate

| Scope | Engineering effort |
|---|---:|
| Package/lock updates, compile and Linux smoke, absent significant breakage | 0.5–1 day |
| Matched burst benchmark and basic resolver/ETL compatibility | 1–2 additional days |
| Optional parameterized/prepared hot statements and focused tests | 1–3 additional days |
| Broader Windows/Linux, persisted-state and rollback qualification | Several additional days; findings-dependent |

These are estimates, not elapsed-time evidence or commitments. The initial upgrade
evaluation is approximately 1.5–3 engineering days under the stated assumptions;
prepared-statement adoption and broad qualification are additional work.

## Completion criteria

- Version/package/native-asset inventory and compatibility findings documented.
- Matched baseline/upgrade comparisons establish benefit, no benefit or regression
  with supported process/file/network correctness, not presence-only claims.
- Optional preparation benefits measured independently of the version bump.
- Relevant regressions, persisted-state/restart and reader/rollback checks pass for
  the proposed scope, or remaining platform gates are explicit.
- Record a justified adopt/defer/reject recommendation. No-change is a valid outcome.
  Promote through the feature workflow if implementation is selected.

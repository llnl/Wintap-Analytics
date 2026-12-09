---
title: "Implementation Plan: Hourly Compaction Manifests"
type: concept
confidence: medium
grounded_by:
  - wiki/work/hourly-compaction-manifests/brief.md
  - wiki/work/hourly-compaction-manifests/design.md
  - wiki/work/hourly-compaction-manifests/references.md
policy: agent-editable
last_validated: 2026-12-09
repo_scope: cross-repo
implementation_area: data-pipeline
event_domain: cross-domain
audience: developer
status: draft
source_paths: wiki/work/hourly-compaction-manifests/implementation_plan.md
tags: [feature-work, implementation-plan, compaction, manifest, dbt]
---

# Implementation Plan: Hourly Compaction Manifests

## Scope

Paused development slice: all-family per-UTC-hour manifest construction/publication,
local manifest-backed compacted DBT resolution, and evidence-gap assessment exist.
Durable distributed evidence, historical publication and S3 DBT qualification do not.
Migrate DBT only; do not delete/rewrite shards or migrate dashboards. The unchecked
source-identity, generation, backfill and S3 gates remain prerequisites to qualification.

## Steps

### Phase 0 — Freeze contracts and instrument baseline

- [ ] Confirm current PyUtil branch/worktree and inspect for concurrent/user changes;
  do not overwrite existing work.
- [ ] Trace all outcome statuses, current report fields, source inventory boundaries,
  object naming, S3/local write semantics, and worker orchestration.
- [ ] Add or run bounded instrumentation to count each DuckDB glob/list, footer and
  schema operation and report stage timing without credentials or host identifiers.
- [ ] Record baseline request count and wall time on reproducible fixtures; obtain a
  human-approved 14-day remote acceptance target before feature performance acceptance.

### Phase 1 — Manifest contract and evidence protocol

- [x] Define a versioned canonical manifest schema with explicit 26-family
  statuses, empty outcome, catalog digest, common hour/source/run identity, exact shard
  inventory, bounded metadata and digest. Generation-pointer publication remains open.
- [ ] Define a stable deterministic source-inventory identity across independently run
  family tasks; establish behavior when source listing changes during a run.
- [ ] Define durable, sanitized family/hour outcome records and aggregation/transfer
  path for distributed S3 workers and local runs.
- [ ] Define admissible `skipped_existing` evidence, stale/conflicting outcome handling,
  generation/idempotency rules, local atomic rename, S3 atomic publication and recovery.
- [x] Define maximum manifest size, shard count/key bounds, path validation, credential
  and privacy handling, and compatibility/error contract.
- [ ] Parent/human reviews protocol before writing authoritative manifests.

### Phase 2 — Writer outcomes, finalizer, and publication

- [ ] Extend task outcomes only with the evidence necessary to reconcile and publish;
  preserve current task behavior and fixed Parquet contract.
- [ ] Implement finalizer dry-run and validation over exactly one terminal outcome per
  catalog family/hour, common source identity and destination inventory.
- [ ] Implement immutable generation writes plus atomic/current-generation publication
  on local and S3 backends; fail closed on concurrent conflicting finalizers.
- [ ] Verify explicit all-empty hour manifests, sparse families, retries, interruption
  at every publication boundary, idempotent repeat, and changed-generation re-finalize.
- [ ] Add CLI docs, safe bounded limits, sanitized per-hour summaries, and failure
  recovery instructions.

### Phase 3 — Read-only historical backfill

- [ ] Add dry-run planning over selected existing compacted hours; never rewrite/delete
  Parquet.
- [ ] Validate listed outputs against fixed contract/hour/family and gather required
  task/source identity evidence.
- [ ] Publish only where all family outcomes and common source identity are proven;
  enumerate hours blocked by absent receipts/source inventories and document the
  operator-reviewed recovery path without treating file absence as empty.
- [ ] Test interruption, repeat runs, previously existing generations, and no mutation
  of shard object keys/bytes.

### Phase 4 — DBT manifest reader and range semantics

- [ ] Prototype manifest reads and exact file-list reuse across on-run-start and all
  model connections; validate dbt-duckdb threaded/session behavior before selecting
  temporary-table or in-memory relation strategy.
- [x] Implement strict local manifest validation and contiguous-prefix
  range resolution up to 14 days; clamp only missing tail, fail on missing first hour
  and interior gaps. S3 resolution and immutable generation resolution remain open.
- [x] Report requested/effective start/end dayPK/hourPK, selected manifest digests, full vs.
  truncated state on every compacted build, including success.
- [x] Change compacted source macros/models to scan only exact listed shards; remove
  legacy compacted glob fallback while preserving typed empties and raw/compacted
  isolation.
- [x] Preserve per-shard footer contract/schema validation for the local DBT path;
  S3 DBT qualification remains open.
- [x] Confirm the operator completeness assertion is required and clearly surface
  requested/effective bounds and truncation; operators must reject partial coverage when
  their job requires the full requested range.

### Phase 5 — Tests, benchmark, downstream inventory, and closeout

- [x] Extend manifest/compactor unit tests, DBT real-build synthetic fixtures, and
  partial S3 fake-client tests. Full acceptance matrix remains open.
- [x] Run full PyUtil suite, focused compactor/compacted-input suites, static checks,
  formatting and diff checks. Results and exact chronology are in `verification.md`;
  repeat after further code changes.
- [ ] Compare baseline/manifest request counts and timings locally and on bounded
  representative S3 range; review up-to-14-day behavior against preapproved target.
- [x] Inventory HostActivity and known external prefix readers; document them as
  unchanged/out-of-scope and report any break risk.
- [x] Update DBT/compactor docs with current development-slice limits and historical
  evidence block; add verification results/checklist state. Partial development status
  is logged; production qualification and semantic promotion remain blocked on the open
  gates above.

## Files Likely To Change

PyUtil (implementation authorization required separately):

- `extras/raw-sensor-compact/src/raw_sensor_compact/cli.py`
- new manifest schema/reconciliation/publication module(s) under
  `extras/raw-sensor-compact/src/raw_sensor_compact/`
- `extras/raw-sensor-compact/src/raw_sensor_compact/local_compaction.py`
- `extras/raw-sensor-compact/src/raw_sensor_compact/s3_compaction.py`
- tests under `extras/raw-sensor-compact/tests/`
- `wintap_dbt/macros/validate_source.sql`, `paths.sql`, `relations.sql`, potentially
  `raw_sources.sql` and selected model macros as determined by the DBT reuse spike
- `tests/test_compacted_inputs.py`, `tests/test_dbt_config_contract.py`, new manifest
  contract tests, README/CLI documentation, lock/config only if required

Wintap-Analytics planning artifacts only in current task:

- `wiki/work/hourly-compaction-manifests/` and TODO/index/log promotion updates.
- `streamlit/projects/HostActivity/` is audited for impact, not changed by this feature.

## Tests To Add Or Update

- Canonical manifest serialization/digest, schema version compatibility, strict bounds,
  path traversal/root rejection, duplicate object/family rejection, malformed metadata.
- Twenty-six-family reconciliation, each explicit terminal state, all-empty hour,
  missing/duplicate/failed/mixed identity/stale/conflicting outcomes, source listing
  mutation, invalid skipped-existing state.
- Local/S3 immutable write and pointer protocol, conditional conflict, failure before/
  after generation write, failure before/after pointer publication, restart/retry.
- Read-only backfill does not mutate any shard; missing evidence blocks publication;
  human-approved weaker path (if any) is separate and explicitly tested.
- Requested/effective inclusive bounds, 14-day range, one-hour/day-boundary ranges,
  fully satisfied report, truncated tail report, missing first, interior gap, all-empty
  contiguous hours, corrupt/oversized/missing manifest and listed object.
- Full compacted DBT synthetic suite preserves row values/types, sparse typed empties,
  fixed catalog contract, no raw sentinel, no unlisted files/hours, no legacy fallback.
- Instrumented benchmark checks manifest GET/list count, repeat reads per DBT model,
  per-file metadata checks, preflight and whole-build timings.

## Migration Or Compatibility Notes

- Compacted DBT cutover requires manifests; no silent old-layout fallback.
- Historical read-only backfill is required before compacted DBT reads any existing
  range. If evidence is missing, stop and document/approve a recovery procedure rather
  than invent empty outcomes.
- Raw-mode DBT remains unchanged.
- Parquet data/contract and current partition layout remain unchanged; no canonical
  objects are moved or deleted.
- Local fixture users and S3 operators both receive manifest/finalizer procedures.
- Non-DBT readers continue direct discovery until separately promoted and qualified.

## Rollback Plan

- Before DBT cutover, stop manifest publication; existing Parquet remains untouched.
- After manifest publication but before/after DBT switch, immutable generations remain
  inert for existing readers; do not delete them during rollback.
- Because the chosen DBT behavior requires manifests, rollback must be a reviewed,
  explicit release rollback or temporary named legacy mode authorization, never an
  implicit fallback. Preserve DBT artifacts/output and existing manifest generations.
- Disable finalizer/backfill writes if consistency issues arise; retain diagnostic
  evidence and publish no new current generation until repaired.

## Done Checklist

- [ ] Source-inventory identity and durable distributed outcome contract reviewed.
- [ ] Manifest format and publication/recovery semantics reviewed.
- [ ] Local and S3 finalizer tests pass; all-empty and failure/retry semantics pass.
- [ ] Read-only historical backfill and evidence gap behavior accepted.
- [ ] DBT manifest resolver and exact-file scans pass full synthetic suite.
- [ ] Requested/effective range reporting, tail clamp and interior-gap rejection pass.
- [ ] Two-week S3 benchmark meets preapproved target and request-count goal.
- [ ] Downstream non-DBT consumer inventory complete.
- [ ] Full tests/docs/review/verification complete; durable semantics promoted.

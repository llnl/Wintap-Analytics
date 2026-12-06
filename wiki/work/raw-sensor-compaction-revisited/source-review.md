---
title: "Current Source Review and Removal Map: Compaction Re-visited"
type: concept
confidence: medium
grounded_by:
  - ../Wintap-PyUtil/extras/raw-sensor-compact/src/raw_sensor_compact/cli.py
  - ../Wintap-PyUtil/extras/raw-sensor-compact/src/raw_sensor_compact/compaction.py
  - ../Wintap-PyUtil/extras/raw-sensor-compact/src/raw_sensor_compact/engine.py
  - ../Wintap-PyUtil/extras/raw-sensor-compact/src/raw_sensor_compact/inventory.py
  - ../Wintap-PyUtil/extras/raw-sensor-compact/src/raw_sensor_compact/storage.py
  - ../Wintap-PyUtil/extras/raw-sensor-compact/pyproject.toml
  - ../Wintap-PyUtil/Makefile
  - ../Wintap-PyUtil/wintap_dbt/macros/paths.sql
  - ../Wintap-PyUtil/wintap_dbt/macros/relations.sql
policy: agent-editable
last_validated: 2026-12-06
repo_scope: Wintap-Analytics
implementation_area: data-pipeline
event_domain: cross-domain
audience: developer
status: draft
source_paths: ../Wintap-PyUtil/extras/raw-sensor-compact; ../Wintap-PyUtil/wintap_dbt; ../Wintap-PyUtil/wintappy/coordination
tags: [feature-work, compaction, design, code-reduction]
---

# Current Source Review and Removal Map

Read-only design review, 2026-12-05. This is a proposed future removal/replacement
map, not a deletion record. Implementation remains separately authorized PyUtil
work. Historical plans understate today's entity/coordinator integration.

## Actual current behavior

- At the read-only review, the standalone compactor pinned DuckDB 2.0.0 and boto3,
  while main PyUtil pinned 1.5.6. Human direction now requires DuckDB 2.x for
  compactor and downstream Python/DBT analytics; the active PyUtil milestone aligns
  its main pin to 2.0.0. The .NET sensor integration stays unchanged. Analytics
  application locks remain separate follow-up work; see verification.
- `cli.py` imports entity, evidence and metrics modules at module load. Its command
  surface includes compact/plan/verify, reconcile-delete, entities-init/replay/
  verify and checkpoint/deletion repairs.
- `process_hours` walks hours then families; skips an existing output parent;
  inventories and merges each protocol leaf independently. It accepts optional
  process inventory and run evidence, and defers deletion until families finish.
- `schema()` scans individual footers and unions the observed physical columns;
  identical types or signed integer widening are accepted. This is leaf-local,
  not a fixed family schema across time.
- `copy_parquet()` writes `SELECT *` with name union. Multifile writes use ZSTD,
  `FILE_SIZE_BYTES` and `ROW_GROUP_SIZE 2048`; one source or zero rows bypasses
  the size-based split path.
- `finish_leaf()` compares output schema with that leaf's source union and counts;
  it does not project missing variant fields absent from the entire source hour.
- Source/destination inventory and source identity rechecks are useful independent
  invariants; entity authority and historical completion proofs are not necessary
  for stateless file compaction.
<!-- GROUND_TRUTH: ../Wintap-PyUtil/extras/raw-sensor-compact/src/raw_sensor_compact/cli.py §imports/parser; ../Wintap-PyUtil/extras/raw-sensor-compact/src/raw_sensor_compact/compaction.py §process_hours; ../Wintap-PyUtil/extras/raw-sensor-compact/src/raw_sensor_compact/engine.py §schema/copy_parquet/finish_leaf -->

## Package size baseline

Nineteen top-level Python source modules contain **8,431 physical lines**, including
comments/blanks, excluding tests, caches and the separate coordination package.
This is a scope indicator, not a complexity score or promised line-count reduction.

| Source area | Current size / examples | Proposed disposition |
| --- | --- | --- |
| CLI/orchestration | `cli.py` 679; `compaction.py` 440 | Replace with thin plan/compact/verify and stateless family/hour pipeline |
| Engine | `engine.py` 268 | Retain DuckDB resource/timeout boundary; replace inferred leaf union with fixed family projections and schema validation |
| Storage/discovery/config | `storage.py` 121; `inventory.py` 257; `config.py` 182 | Simplify/reuse narrow root/range/listing/credential checks; support different input and output layouts |
| Deletion | `deletion.py` 180 | Remove from first delivery; human selected source retention and deferred deletion |
| Entity state | `entities.py`, `entity_sql.py`, `entity_store.py`, `entity_authority.py` | Remove from replacement and its dependencies |
| Entity verification | `entity_input_verifier.py`, `entity_operation_verifier.py` | Remove with entity feature; retain direct row/schema tests instead |
| Cross-run evidence/recovery | `completion.py`, `phase_evidence.py`, `processing_metrics.py`, `retry_verifier.py`, `deletion_recovery.py` | Remove entity/coordinator certificate, checkpoint and replay machinery; replace run observability with local summaries |

No compatibility wrapper for old entity flags or lifecycle is proposed. Keep tests
for row fidelity, inventory drift, exact-hour scope and failure/manual cleanup;
replace tests whose only contract is an explicitly retired subsystem. Review
references before physical deletion so old imports do not leave the new CLI broken.

## Removal must extend beyond the compactor package

- `wintappy/coordination/` contains writer, ledger, authority, reader reservation,
  completion, recovery and entity execution/history modules. The new compactor
  must not launch through these routes or require their state.
- The Makefile's `DBT_ROUTE` currently invokes `wintappy.coordination.client`.
  A greenfield downstream path must bypass or replace this dependency; removing
  the package without changing entry points would break builds.
- `wintap_dbt/macros/paths.sql` always includes raw input and optionally compacted;
  entity configuration also activates entity and processing-metrics roots.
- `relations.sql` and `raw_sources.sql` explicitly use `union_by_name=true`.
- Entity bronze/silver/context models and preflight macros require a separate
  dependency walk before complete removal. General ancestry analysis need not be
  deleted merely because entity-cache enrichment is retired; explicitly retain
  raw-observation-based analysis without promising missing-ancestor recovery.
- Analytics HostActivity Status/Runs currently consume advisory coordinator
  exports. Track their retirement/adaptation as an Analytics follow-up when
  authorized; do not build replacement coordinator state to keep those views alive.

The first-round plan therefore identifies a **future PyUtil reader/removal slice**,
not just a replacement writer. Its precise file deletion set requires reference
analysis during authorized implementation. No current source is described as
already removed.
<!-- GROUND_TRUTH: ../Wintap-PyUtil/Makefile §DBT_ROUTE; ../Wintap-PyUtil/wintap_dbt/macros/paths.sql §active_input_roots/raw_event_input_paths; ../Wintap-PyUtil/wintap_dbt/macros/relations.sql §parquet_relation -->

## Design consequences

1. Uniform schemas must be fixed before worker dispatch. Independent inferred
   unions do not produce equal outputs for sparse or schema-diverse hours.
2. TCP/UDP already share a logical family, and process/stop already share a source
   directory; the new work is projection and output structure, not new event joins.
3. A compacted-only reader is required to realize the simple-schema benefit while
   retaining raw inputs. Removing a name-union flag from the current mixed scanner
   would be incorrect.
4. Replacing the smallest core is preferable to continuing to parameterize away
   entity/coordinator dependencies. Keep essential source/output invariants and
   test them directly.

## Runtime-version directive and observed compatibility boundary

Human direction on 2026-12-05 sets DuckDB 2.x as the required Python compactor and
downstream analytics baseline, with 2.0.0 as the reproducible milestone pin. The
.NET sensor's DuckDB 1.5.6.1 package remains unchanged. PyUtil's DBT adapter 1.9.6
imports/registers and executes a representative SQL query against DuckDB 2.0.0;
the focused DBT/source-validation suite also passes. However, a full main-PyUtil
test run fails because existing coordinator code explicitly rejects any runtime
except DuckDB 1.5.6. The new compactor path must not retain or depend on that ledger.
RC-04 must retire/migrate the coordination entry point and runtime guard before
claiming the entire PyUtil tree is 2.x compatible. Analytics apps with separate
DuckDB declarations/locks are inventoried in verification and require separately
authorized follow-up; this source review made no such application edits.

## Closure pass: concrete downstream removal checklist

The next authorized PyUtil slice must cover these live dependencies together:

| Path relative to PyUtil | Required disposition |
| --- | --- |
| `Makefile` DBT_ROUTE and DBT_DIRECT_ROUTE | Invoke DBT without coordination; even today's direct route wraps the coordinator client |
| `scripts/check_dbt_config.py` | Replace coordination.inputs import and mixed-root resolution; remove entity/metrics/identity-store checks |
| `wintap_dbt/dbt_project.yml` | Remove validate_process_entities on-run-start hook; keep ordinary source access setup |
| `wintap_dbt/macros/process_entities.sql`, `entity_authority.sql` | Remove entity authority, cache validation and processing-metrics dependencies; check references to helper macros before deleting files |
| `wintap_dbt/models/bronze/stg_process_entities.sql`, `stg_processing_metrics.sql` | Remove retired inputs |
| `wintap_dbt/models/silver/process_entities.sql`, `process_context.sql` | Remove cached entity/ancestry enrichment |
| `wintap_dbt/models/silver/process.sql`, `process_path.sql` | Remove entity_mode branches; retain raw-observation-derived process/ancestry calculations |
| `wintap_dbt/models/monitoring/process_ancestry_quality.sql`, `wintap_dbt/tests/process_entity_context_integrity.sql` | Retire entity-context-dependent model/test with their references |
| `wintap_dbt/macros/paths.sql`, `relations.sql`, `raw_sources.sql` | Select one input mode/root; compacted-only mode disables name union in data scans AND column discovery; no raw fallback |
| `wintappy/coordination/`, associated entry points/config/tests/docs | Remove runtime package after callers replaced; no hidden direct-mode wrapper |

Review tests, example settings and docs for retired switches/imports. Existing
private run settings are not a migration target. Preserve independent SELinux
context analysis: its use of the word context does not make it process-cache code.
Final import/reference checks and DBT parse/build evidence belong to implementation.
<!-- GROUND_TRUTH: ../Wintap-PyUtil/Makefile §DBT_ROUTE/DBT_DIRECT_ROUTE; ../Wintap-PyUtil/scripts/check_dbt_config.py §validate; ../Wintap-PyUtil/wintap_dbt/dbt_project.yml §on-run-start; ../Wintap-PyUtil/wintap_dbt/macros/raw_sources.sql §raw_columns; ../Wintap-PyUtil/wintap_dbt/models/silver/process.sql §enriched; ../Wintap-PyUtil/wintap_dbt/models/silver/process_path.sql; ../Wintap-PyUtil/wintap_dbt/models/silver/process_context.sql -->

See [[wiki/work/raw-sensor-compaction-revisited/design]] and
[[wiki/work/raw-sensor-compaction-revisited/schema-contract]].

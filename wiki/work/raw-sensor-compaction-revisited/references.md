---
title: "Feature References: Raw Sensor Compaction Re-visited"
type: concept
confidence: medium
grounded_by:
  - wiki/work/raw-sensor-file-aggregation/brief.md
  - wiki/work/raw-sensor-file-aggregation/implementation_plan.md
  - wiki/decision/raw-sensor-compaction-fixed-hours-and-manual-cleanup.md
policy: agent-editable
last_validated: 2026-12-06
repo_scope: Wintap-Analytics
implementation_area: analytics
event_domain: none
audience: developer
status: draft
source_paths: wiki/work/raw-sensor-compaction-revisited/references.md
tags: [feature-work, references, raw_sensor, parquet, compaction]
---

# Feature References: Raw Sensor Compaction Re-visited

## Live Repo Sources

- `../Wintap-PyUtil/extras/raw-sensor-compact/README.md` — current standalone
  compactor usage and supported behavior; inspect the live path during future
  design/implementation work.
- `../Wintap-PyUtil/extras/raw-sensor-compact/src/raw_sensor_compact/cli.py` —
  existing CLI surface and command orchestration.
- `../Wintap-PyUtil/extras/raw-sensor-compact/src/raw_sensor_compact/compaction.py` —
  existing partition selection, merge, skip, and validation behavior.
- `../Wintap-PyUtil/extras/raw-sensor-compact/src/raw_sensor_compact/engine.py` —
  DuckDB/S3 execution and Parquet engine boundary.
- `../Wintap-PyUtil/extras/raw-sensor-compact/src/raw_sensor_compact/deletion.py` —
  optional validated source deletion/reconciliation complexity to evaluate.
- `../Wintap-PyUtil/wintap_dbt/macros/paths.sql` — existing consumer path
  discovery for raw and compacted data; consumer changes are not currently in scope.

These sibling-repository paths are read-only in this feature phase. Any later
implementation in Wintap-PyUtil requires separate explicit authorization.

## External Sources

- None gathered for this planning kickoff. If a benchmark or storage guarantee
  requires external claims, cite the authoritative source in the design.

## Related Wiki Pages

- [[wiki/work/raw-sensor-compaction-revisited/family-catalog-v1]] — v1 design
  baseline: 26 producer-derived routes, exact field expansion and physical-type rules.

- [[wiki/work/raw-sensor-compaction-revisited/source-review]] — current-source
  subsystem and proposed removal map, including integrations outside the package.
- [[wiki/work/raw-sensor-compaction-revisited/schema-contract]] — candidate
  uniform process/network contracts and cross-hour schema invariants.
- [[wiki/work/raw-sensor-compaction-revisited/verification]] — bounded live footer
  evidence, aggregate file counts and limits of the design sample.
- [[wiki/work/raw-sensor-file-aggregation/brief]] — prior requirements and
  accepted raw-to-compacted flow.
- [[wiki/work/raw-sensor-file-aggregation/interview]] — previous human decisions,
  including fixed-hour output and the move of executable ownership to PyUtil.
- [[wiki/work/raw-sensor-file-aggregation/implementation_plan]] — prior detailed
  behavior, validation, recovery, resource bounds, and unfinished benchmark gates.
- [[wiki/work/raw-sensor-file-aggregation/verification]] — historical test,
  isolated-copy migration, and performance evidence; distinguish recorded results
  from current live qualification.
- [[wiki/work/raw-sensor-file-aggregation/process-context-options]] — explicitly
  separate optional context proposal; not part of this feature.
- [[wiki/decision/raw-sensor-compaction-fixed-hours-and-manual-cleanup]] —
  accepted fixed paths, skip, manual cleanup, and optional deletion contract.
- [[wiki/tension/raw-sensor-compaction-publication-vs-glob-readers]] — resolved by
  accepting direct fixed output and visible partial failures, not atomic publish.
- [[wiki/tension/raw-sensor-compaction-conditional-writes-vs-endpoint]] —
  historical endpoint observation; reservation protocol was removed from scope.
- [[wiki/tension/dbt-arbitrary-representatives-vs-compaction-equivalence]] —
  accepted downstream ANY_VALUE quality debt and equivalence limits.

## Libraries And APIs

- DuckDB 2.0.0 is the human-directed Python compactor/downstream baseline and is
  now pinned in the active PyUtil pyproject/uv lock. Legacy requirements/Pipfile
  manifests and separate Analytics app locks remain follow-up inventory items;
  .NET sensor package versions are explicitly outside this Python upgrade.
- Boto3/S3 and DuckDB `httpfs` behavior, retry/resource limits, and deployment
  endpoint assumptions need current-source review before implementation.

## Notes

Additional sources read for round one:

- `../wintap/wintap/core/etl/load/RawSensorWriter.cs` §MapEventType — process-stop
  routing and TCP/UDP family/protocol partition mapping.
- `../wintap/wintap/core/etl/model/ProcessObjectModel.cs`, `ProcessData.cs`, and
  `ProcessConnIncrData.cs` — producer meanings for unioned payload fields.
- `../Wintap-PyUtil/wintap_dbt/macros/relations.sql` and `raw_sources.sql` —
  current name-union reader and column discovery.
- `../Wintap-PyUtil/wintap_dbt/models/bronze/stg_raw_process_conn_incr.sql` —
  downstream `protoPK` filtering; proposed physical column preserves the predicate.
- `../Wintap-PyUtil/wintap_dbt/models/bronze/stg_pidstat_metrics.sql` — virtual
  filename exposure and typed pidstat fields.
- `../Wintap-PyUtil/Makefile` §DBT_ROUTE and `wintappy/coordination/` — current
  coordinator entry point and additional entity/removal review surface.
- A private PyUtil runtime configuration file — live inspection settings only;
  configuration values, endpoints, object names and payload identifiers are not
  copied into the wiki.

- Prior test totals and live-copy results are historical evidence, not proof of
  the redesigned greenfield implementation.
- The primary simplification review should classify each prior subsystem as
  required contract, useful safety check, optional feature, or removable legacy
  complexity.
- No raw input, S3 output, DBT model, schema, or sibling code is changed by these
  Analytics planning artifacts.

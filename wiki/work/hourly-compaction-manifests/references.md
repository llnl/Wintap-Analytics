---
title: "Feature References: Hourly Compaction Manifests"
type: concept
confidence: medium
grounded_by:
  - ../Wintap-PyUtil/extras/raw-sensor-compact/src/raw_sensor_compact/cli.py
  - ../Wintap-PyUtil/extras/raw-sensor-compact/src/raw_sensor_compact/s3_compaction.py
  - ../Wintap-PyUtil/extras/raw-sensor-compact/src/raw_sensor_compact/local_compaction.py
  - ../Wintap-PyUtil/wintap_dbt/macros/validate_source.sql
  - ../Wintap-PyUtil/wintap_dbt/macros/paths.sql
  - ../Wintap-PyUtil/wintap_dbt/macros/relations.sql
policy: agent-editable
last_validated: 2026-12-07
repo_scope: cross-repo
implementation_area: data-pipeline
event_domain: cross-domain
audience: developer
status: draft
source_paths: wiki/work/hourly-compaction-manifests/references.md
tags: [feature-work, references, compaction, manifest, dbt]
---

# Feature References: Hourly Compaction Manifests

## Live Repo Sources

- `../Wintap-PyUtil/extras/raw-sensor-compact/src/raw_sensor_compact/cli.py` —
  orchestration over family/hour tasks; separate outcomes and S3 worker reporting.
- `../Wintap-PyUtil/extras/raw-sensor-compact/src/raw_sensor_compact/s3_compaction.py` —
  S3 task statuses, output validation, fixed contract metadata, operation accounting,
  and sanitized JSONL task records.
- `../Wintap-PyUtil/extras/raw-sensor-compact/src/raw_sensor_compact/local_compaction.py` —
  local task statuses, empty and skipped-existing behavior, output validation.
- `../Wintap-PyUtil/extras/raw-sensor-compact/src/raw_sensor_compact/contracts.py` —
  producer-defined family catalog, contract identity/digest and embedded metadata.
- `../Wintap-PyUtil/wintap_dbt/dbt_project.yml` — compacted validation on-run-start hook.
- `../Wintap-PyUtil/wintap_dbt/macros/validate_source.sql` — current per-hour/family
  object discovery and per-shard contract/schema validation.
- `../Wintap-PyUtil/wintap_dbt/macros/paths.sql` — requested range expansion, family
  partition globs, and runtime source discovery.
- `../Wintap-PyUtil/wintap_dbt/macros/relations.sql` — typed empty family relations and
  compacted Parquet scan mode.
- `../Wintap-PyUtil/tests/test_compacted_inputs.py` — real DBT synthetic compacted
  integration coverage; extend for manifests, contiguous ranges, and no fallback.
- `../Wintap-PyUtil/tests/test_dbt_config_contract.py` — compacted mode configuration
  and operator completeness assertion.
- `streamlit/projects/HostActivity/partition_status.py` and
  `streamlit/projects/HostActivity/s3_source.py` — Analytics-side direct raw/compacted
  S3 listing; inventory as out of scope, do not silently imply migration.

## External Sources

- None required for initial design; prefer the live S3/local implementation contracts
  and bounded experiments.

## Related Wiki Pages

- [[wiki/todo/compaction-hour-manifests]] — parent intake record.
- [[wiki/todo/daily-compacted-tier]] — separate daily-tier idea and readiness concerns.
- [[wiki/tool/raw-sensor-compaction]] — canonical compactor and DBT tested scope.
- [[wiki/work/raw-sensor-compaction-revisited/verification]] — acceptance and bounded
  live DBT evidence.

## Libraries And APIs

- DuckDB 2.0.0 SQL `glob`, `read_json`/JSON support, Parquet scan and metadata/schema
  functions; validate exact 2.0 behavior before adopting a manifest reader technique.
- boto3/S3 client and filesystem semantics used by current compactor; determine
  conditional put/versioning semantics and least-privilege needs from actual deployment.
- dbt-duckdb 1.9.x adapter and dbt 1.12 orchestration; verify hook/model connection
  lifetime and threaded execution before relying on temporary tables or session state.

## Notes

Treat a manifest as a bounded discovery and readiness contract, not a full table
catalog. Its writer evidence and reader's requested-range resolution are both in scope;
the user selected all-family hourly publication and DBT-only migration.

---
title: "Implementation Plan: Telemetry Explorer"
type: concept
confidence: medium
grounded_by:
  - streamlit/projects/HostActivity/main.py
  - streamlit/projects/HostActivity/telemetry_explorer.py
  - streamlit/projects/HostActivity/tests/contract/test_telemetry_explorer.py
policy: agent-editable
last_validated: 2026-12-01
repo_scope: Wintap-Analytics
implementation_area: analytics
event_domain: process
audience: mixed
status: draft
source_paths: streamlit/projects/HostActivity
tags: [host-activity, telemetry-explorer, process-search, raw-process, streamlit, duckdb]
---

# Implementation Plan: Telemetry Explorer

## Scope

Prototype two-stage `raw_process` exploration in HostActivity. Materialize an
exact UTC interval and optional host selection from intersecting `hourPK`
partitions to session-local Parquet; then run process filters and summary/detail
queries against that local file. Host selection is URL-bound using Streamlit's
built-in query-parameter binding.

## Steps

- [x] Add schema-aware, parameterized DuckDB summary/detail query helpers.
- [x] Add bounded partition discovery reuse and fail-closed row/group/resource limits.
- [x] Materialize exact UTC-window and selected-host rows to temporary local Parquet.
- [x] Split snapshot creation/refresh from local summary/detail query actions.
- [x] Add app-owned snapshot replacement/clear cleanup.
- [x] Add synthetic query and Streamlit AppTest coverage.
- [x] Apply query resource ceilings before partition discovery and schema inspection.
- [x] Document behavior in the HostActivity README.
- [x] Record verification results and update wiki discovery/log.
- [x] Prototype exact-window/host snapshot then local-only search; record phase timings.
- [x] Add bounded local snapshot overview metrics, event-volume timeline, and optional activity-type breakdown.
- [x] Make summary groups multi-selectable and retrieve combined details for selected groups.
- [x] Add raw/transposed comparison, with detail fields as rows and each distinct process identity as a labeled column.
- [x] Add an explicit DuckDB UI launch/stop control over the local snapshot.
- [x] Make the snapshot materialization timeout configurable (30–600 seconds; default 300).

## Files Likely To Change

- `streamlit/projects/HostActivity/main.py`
- `streamlit/projects/HostActivity/telemetry_explorer.py`
- `streamlit/projects/HostActivity/tests/contract/test_telemetry_explorer.py`
- `streamlit/projects/HostActivity/README.md`
- `wiki/work/telemetry-explorer/brief.md`
- `wiki/work/telemetry-explorer/design.md`
- `wiki/tool/recent-host-activity-dashboard.md`
- `wiki/work/telemetry-explorer/verification.md`
- `wiki/index.md`
- `wiki/log.md`

## Tests To Add Or Update

- Synthetic Parquet alias, filtering, glob escaping, summary/detail, exact-window snapshot, cap and cleanup tests.
- AppTest confirming navigation and that entering Telemetry Explorer does not read S3.
- Full offline HostActivity contract suite.
- Streamlit Agent API smoke check for rendered controls.

## Migration Or Compatibility Notes

No schema or source-data migration. URL query parameters intentionally make the
selected host values shareable; this is accepted in favor of cross-reload
functionality. Existing Activity and Host inventory view semantics remain
unchanged.

## Rollback Plan

Remove the navigation branch and its renderer/module/tests/documentation. No
persisted server data or source objects are modified.

## Done Checklist

- [x] Snapshot reads only raw_process from intersecting exact dayPK/hourPK prefixes.
- [x] Host selection permits multiple, empty/all-host, and user-entered values.
- [x] Host selections match case-insensitive hostname substrings with implicit wildcards.
- [x] Populate a bounded username dropdown from local snapshot distinct values.
- [x] Exact timestamp and host predicates are applied in snapshot COPY before local queries.
- [x] Summary/detail work reads local snapshot only; explicit clear removes app-owned temp data.
- [x] Snapshot dashboard is computed from local Parquet once at snapshot creation, includes zero-filled adaptive buckets, and stays independent of search filters.
- [x] Summary table row selection drives bounded multi-group detail retrieval; transposition operates on loaded rows only and is limited to six processes.
- [x] Filters use bound SQL values and fail clearly if their schema field is absent.
- [x] Summary and detail limits return no partial result on overflow.
- [x] URL-bound host selection is exercised by the Streamlit runtime smoke check.
- [x] Verification and documentation are recorded.
- [x] Snapshot phase reports file count, row count, local bytes, discovery/copy/total durations; local queries report their duration.

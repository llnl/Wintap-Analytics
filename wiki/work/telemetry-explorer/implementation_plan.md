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

Implement the first raw_process point-query view in HostActivity. Search the
latest N UTC hourPK partitions (default 2, includes current hour), with optional
multi-host and case-insensitive glob filters. Show a hostname/process-name
summary and allow raw detail loading for one summary group. Host selection is
URL-bound using Streamlit's built-in query-parameter binding.

## Steps

- [x] Add schema-aware, parameterized DuckDB summary/detail query helpers.
- [x] Add bounded partition discovery reuse and fail-closed row/group/resource limits.
- [x] Add a finite hard partition-hour ceiling without imposing a product/UI maximum.
- [x] Add Telemetry Explorer navigation, filters, all-host warning, summary and detail UI.
- [x] Add synthetic query and Streamlit AppTest coverage.
- [x] Apply query resource ceilings before partition discovery and schema inspection.
- [x] Document behavior in the HostActivity README.
- [x] Record verification results and update wiki discovery/log.

## Files Likely To Change

- `streamlit/projects/HostActivity/main.py`
- `streamlit/projects/HostActivity/telemetry_explorer.py`
- `streamlit/projects/HostActivity/tests/contract/test_telemetry_explorer.py`
- `streamlit/projects/HostActivity/README.md`
- `wiki/tool/recent-host-activity-dashboard.md`
- `wiki/work/telemetry-explorer/verification.md`
- `wiki/index.md`
- `wiki/log.md`

## Tests To Add Or Update

- Synthetic Parquet alias, filtering, glob escaping, summary/detail, cap, and UTC partition tests.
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

- [x] Search only raw_process from exact dayPK/hourPK prefixes.
- [x] Host selection permits multiple, empty/all-host, and user-entered values.
- [x] Filters use bound SQL values and fail clearly if their schema field is absent.
- [x] Summary and detail limits return no partial result on overflow.
- [x] URL-bound host selection is exercised by the Streamlit runtime smoke check.
- [x] Verification and documentation are recorded.

---
title: "Verification: Telemetry Explorer"
type: concept
confidence: medium
grounded_by:
  - streamlit/projects/HostActivity/tests/contract/test_telemetry_explorer.py
  - streamlit/projects/HostActivity/telemetry_explorer.py
  - streamlit/projects/HostActivity/main.py
policy: agent-editable
last_validated: 2026-12-01
repo_scope: Wintap-Analytics
implementation_area: analytics
event_domain: process
audience: mixed
status: draft
source_paths: streamlit/projects/HostActivity
tags: [host-activity, telemetry-explorer, verification, streamlit, duckdb]
---

# Verification: Telemetry Explorer

## Test Commands

Run from `streamlit/projects/HostActivity`:

```bash
uv run python -m unittest discover -s tests/contract -p 'test_*.py' -v
uv run python -m py_compile main.py telemetry_explorer.py
uv run ty check main.py telemetry_explorer.py  # unavailable: ty is not installed
```

## Manual Checks

- Streamlit Agent API started on a local loopback port with a synthetic dataset
  URI configured; no live AWS profile or dataset was used.
- Initial page rendered ready; navigating to **Telemetry Explorer** rendered the
  partition-count widget (default 2), URL-bound hostname multiselect, four
  filters, explicit search button, and empty-host warning without accessing S3.
- Local server emitted the standard watchdog-installation advisory only.

## Results

- All 83 HostActivity contract tests passed, including 9 Telemetry Explorer tests.
- Python bytecode compilation passed.
- `ty` type checking was attempted but the checker is not installed in the app environment.
- Query tests exercised synthetic Parquet data, case-insensitive glob matching,
  exact decimal PID matching, summary/detail correspondence, missing-filter
  failure, unknown ProcessName grouping, UTC partition bounds, and over-cap
  fail-closed behavior.
- No actual hostnames, usernames, command lines, or raw telemetry were persisted
  in this record.

## Known Gaps

- No live S3 schema/dataset qualification was performed.
- AppTest exercised a full search-to-detail flow over synthetic local Parquet;
  `CommandLine` and PID appeared in the rendered raw-detail dataframe.
- Streamlit's Agent API smoke check verified page rendering and the query-bound
  host multiselect; a real browser reload with selected values was not manually
  performed.
- An all-host search remains bounded by the 10,000-file, 20,000-summary-group,
  10,000-partition-hour, 1 GB DuckDB memory/temp, 120-second query, and
  2,000-row per-detail-group limits; operator datasets may hit them.

## Follow-Ups

- Confirm raw schema aliases and performance on an explicitly authorized
  representative dataset before treating live behavior as qualified.
- Consider whether event-time display should use additional observation-time
  fields if representative raw schemas establish a need.

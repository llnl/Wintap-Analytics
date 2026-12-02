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

## Local Snapshot Prototype — 2026-12-01

- Replaced latest-N-hour direct query controls with exact UTC start/end controls
  (default preceding 30 minutes), optional host selection, explicit snapshot
  creation/refresh and clear, then a separate local-only search action.
- Snapshot discovery uses only intersecting `raw_process` `dayPK/hourPK`
  partitions. Snapshot COPY filters normalized event time to `[start,end)` and
  selected hosts, then writes Zstandard Parquet in an app-owned temporary
  directory. Local summary/detail queries read only that file.
- Added a fail-closed 2,000,000-row snapshot limit, plus existing 10,000 source
  files, 10,000 partition-hours, 20,000 summary groups, 2,000 detail rows, 1 GB
  DuckDB memory/temp and 120-second query limits. UI reports source file count,
  snapshot row count/size, discovery/copy/total duration, and local summary/detail
  durations.
- Added a snapshot-only dashboard with nonblank host count, distinct
  `(hostname, PID, process name)` identity count when those columns exist, event
  count, observed time bounds, adaptive UTC event-volume line chart with at most
  96 buckets (including zero buckets), and bounded ActivityType counts when that
  optional field exists. Dashboard aggregates are queried from the local Parquet
  file and cached in snapshot session state.
- Synthetic query tests verify exact start inclusion, exclusive end exclusion,
  host pruning, local summary, over-limit no-partial behavior, and guarded temp
  cleanup. AppTest exercises
  snapshot creation, local summary/detail and clear against local synthetic
  Parquet. No live S3 dataset was accessed.
- Focused telemetry explorer suite: 14 tests passed. Python compilation passed.
- Dashboard aggregate tests verify repeated rows collapse to distinct identities,
  host/activity/time totals, zero-filled buckets, and timeline bounds; AppTest
  assertions were updated for the added snapshot overview table.
- Summary-row selection now drives a combined local detail query (maximum 20
  groups / 2,000 combined rows, fail closed); loaded details support raw rows or
  a transposed comparison with fields as rows and one column per process
  identity. Repeated event values are combined, with raw event count retained;
  the transposed view is bounded to six processes. Synthetic tests cover the
  transformation and bound; AppTest seeds selection state and checks
  detail/comparison flow.
- Complete HostActivity contract suite after selection, transposition, UI-launch,
  and timeout-control changes: 93 tests passed. Python compilation and
  `git diff --check` passed.
- Streamlit Agent API smoke check rendered Telemetry Explorer and the updated
  controls without invoking snapshot creation or accessing S3. A full interactive
  agent selection was unavailable because the agent API does not support
  dataframe selection events; AppTest coverage seeds keyed dataframe selection
  state. The transposed result is normalized to string values to avoid Arrow
  conversion warnings for mixed-type raw columns. `ty` check remains unavailable
  in the app environment.
- DuckDB UI control is covered with mocked `CALL start_ui()`/stop behavior,
  snapshot view registration, retained connection state, and clear-snapshot
  cleanup. No real extension installation or browser launch was performed.
- Snapshot-build timeout slider uses a 30–600 second range and 300-second
  default; AppTest checks its bounds/default and a synthetic snapshot run sets
  420 seconds. Unit tests verify that materialization passes the selected limit
  to the bounded DuckDB executor and rejects out-of-range/non-integer values.
- UserName filter is a dropdown populated from distinct values in local snapshot
  Parquet, capped at 1,000 plus one sentinel row to detect truncation. The query
  compares the selected value case-insensitively; AppTest covers the local option
  and selection/search flow, and unit tests cover deduplication, cap signaling,
  and matching. Existing session snapshots lazily backfill options from local
  Parquet only.
- Remaining performance qualification: compare direct old-flow vs snapshot
  discovery/copy and repeated local summary/detail on an authorized representative
  dataset. S3 GET byte counts are not yet instrumented; reported copy duration
  includes DuckDB remote scan and local Parquet write.

## Manual Checks

- Streamlit Agent API started on a local loopback port with a synthetic dataset
  URI configured; no live AWS profile or dataset was used.
- Initial page rendered ready; navigating to **Telemetry Explorer** rendered the
  exact UTC interval widgets, URL-bound hostname multiselect, four process
  filters, explicit snapshot/search controls, and empty-host warning without
  accessing S3.
- Local server emitted the standard watchdog-installation advisory only.

## Results

- All 95 HostActivity contract tests passed, including 21 Telemetry Explorer tests.
- Python bytecode compilation passed.
- No new Streamlit dataframe serialization warning occurred during the updated
  AppTest flow; the standard bare-mode missing ScriptRunContext messages remain.
- `ty` type checking was attempted but the checker is not installed in the app environment.
- Query tests exercised synthetic Parquet data, case-insensitive hostname substring
  matching with implicit wildcards, case-insensitive glob matching,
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
  10,000-partition-hour, 1 GB DuckDB memory/temp, 120-second query, 20 selected
  detail groups, and 2,000 combined detail-row limits; operator datasets may hit
  them.

## Follow-Ups

- Confirm raw schema aliases and performance on an explicitly authorized
  representative dataset before treating live behavior as qualified.
- Consider whether event-time display should use additional observation-time
  fields if representative raw schemas establish a need.

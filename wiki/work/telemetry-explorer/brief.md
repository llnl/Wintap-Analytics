---
title: "Feature Brief: Telemetry Explorer"
type: concept
confidence: medium
grounded_by:
  - streamlit/projects/HostActivity/main.py
  - streamlit/projects/HostActivity/queries.py
  - streamlit/projects/HostActivity/s3_source.py
  - ../wintap/wintap/core/etl/extract/ProcessSerializer.cs
  - ../wintap/wintap/core/etl/model/ProcessObjectModel.cs
  - ../Wintap-PyUtil/wintap_dbt/models/bronze/stg_raw_process.sql
policy: agent-editable
last_validated: 2026-12-01
repo_scope: Wintap-Analytics
implementation_area: analytics
event_domain: process
audience: mixed
status: draft
source_paths: streamlit/projects/HostActivity
tags: [host-activity, telemetry-explorer, process-search, raw-process, streamlit, duckdb, s3]
---

# Feature Brief: Telemetry Explorer

## Problem

The HostActivity dashboard can chart raw-row volume, but it does not provide a
focused way to find and inspect particular recent process observations. A
researcher needs a point-query view over raw telemetry that uses `hourPK`
partition pruning and can narrow results by host and process attributes.

## Goals

- Add a **Telemetry Explorer** view to the existing HostActivity Streamlit app.
- Start with `raw_process` only; keep the design extensible to additional event
  families later without implying they are already in scope.
- Let the user choose an exact UTC start/end interval, defaulting to the
  preceding 30 minutes. Discover every intersecting UTC `hourPK` partition,
  then clip rows to the exact half-open interval during snapshot creation.
- Allow selection of multiple hostnames for snapshot creation. Host filtering is
  strongly encouraged but not required; all-host snapshots are valid and must be
  visibly warned and bounded. Each selected hostname matches case-insensitively
  as a substring, equivalent to implicit wildcards before and after the value.
- Support filters for PID, ProcessName, Args/command line, and UserName.
- Show a compact top-level summary grouped by hostname and process name. Opening
  a summary row should show the matching raw process rows directly.
- Apply a fail-closed default maximum of 2,000 raw detail rows per drill-down;
  never silently truncate a result.
- Preserve the user's host selection between browser/app runs. Streamlit's
  built-in query-parameter binding is accepted; selection is URL-shareable.

## Non-Goals

- No sensor, schema, Wintappy/DBT, S3, or other source-repository changes.
- No materialized DBT view, write path, background refresh, or coordinated
  compaction interaction.
- No completeness, collector-health, or process-lifetime assertion.
- No event families beyond `raw_process` in the first slice.
- No app-defined maximum for the selected number of hour partitions. Existing
  fail-closed source/query resource budgets still apply.

## User-Facing Behavior

- Add a **Telemetry Explorer** navigation view alongside Activity, Host
  inventory, Status, Runs, and Partitions.
- Select an exact UTC start/end interval (default preceding 30 minutes). Discover
  every intersecting `hourPK` partition, then clip rows to `[start,end)` while
  creating the local snapshot.
- Select zero or more hostnames; each value is a case-insensitive substring
  match with implicit leading/trailing wildcards. If none are selected, explain
  that the query spans all hosts and may be slower; do not prevent execution
  solely because the host filter is empty.
- Offer optional PID, ProcessName, and Args/command-line text filters plus a
  UserName dropdown from distinct local-snapshot values. Wildcard matching is
  supported (`*` for zero or more characters and `?` for one character) in text
  inputs; text matching is case-insensitive. A plain numeric PID is an exact PID
  match; PID patterns may use wildcard matching against its text form. UserName
  selection compares case-insensitively and offers an all-usernames choice.
- Resolve the raw command-line field from `ProcessArgs` where present, with
  `CommandLine` as a legacy/source alias when needed. Confirm actual raw-schema
  aliases during implementation against inspected schemas. Wintap's serializer
  writes a `CommandLine` property; Wintappy's bronze staging model aliases it as
  `ProcessArgs` when that column is absent.
- Present a multi-row-selectable summary grouped by `(Hostname, ProcessName)`,
  with a matching-row count. Selecting rows and choosing **Load details** fetches
  their matching `raw_process` rows together, displaying event time, PID,
  ProcessName, UserName, ActivityType, and Args/command line by default. Allow up
  to 20 groups and 2,000 combined detail rows; overflow fails closed with no
  partial output.
- Let users view loaded details as raw rows or a transposed comparison with
  fields in rows and one column per distinct `(Hostname, PID, ProcessName)`
  identity. Combine repeated event values as distinct values and include the
  raw event count. Bound the comparison to six processes (useful for small
  comparisons); retain the raw-row view for larger results. Operate only on
  details already loaded from the local snapshot.
- Separate explicit **Create / refresh local snapshot** from **Search local
  snapshot**. Only snapshot creation accesses S3. Process-filter edits, summary
  queries, and detail queries read only the temporary local Parquet snapshot.
- Provide **Clear local snapshot** and replace/delete only app-owned temporary
  directories. Snapshots are session-local and are not durable exports.
- Offer an explicit **Launch DuckDB UI** action for a non-empty local snapshot.
  Run `CALL start_ui()` from a retained in-memory connection exposing the
  snapshot as `raw_process_snapshot`; stop the UI on explicit stop or
  snapshot clear/replacement. DuckDB binds to localhost by default. Explain that
  the first launch may download the extension and that the UI provides full SQL
  access to its local connection.
- No special privacy constraint is imposed on host selections or Args display.
  The host selection appears in URL query parameters; no actual query/result
  values are written into wiki content or operation logs.

## Acceptance Criteria

1. Navigation exposes a Telemetry Explorer without changing the semantics of
   existing Activity or Host inventory views.
2. Initial interval covers the preceding 30 minutes in UTC. Partition glob
   discovery is restricted to the exact intersecting `dayPK/hourPK` prefixes;
   COPY applies exact `[start,end)` timestamp filtering.
3. A snapshot uses rows whose hostname case-insensitively contains any selected
   value, permits all-host mode with a warning, reports the source object count /
   copied row count / duration, and can be cleared without touching source data.
4. A multi-host filter narrows rows before local materialization. An empty host
   selection remains executable, displays an all-host warning, and stays within
   the file, time, resource, group and detail limits.
5. PID, ProcessName, Args/command line, and UserName filters work independently
   and in combination; wildcard behavior, case handling, and safe parameter
   binding are covered by tests.
6. Summary rows group by hostname and process name from local Parquet and report
   a matching-row count. Opening a row yields raw details for that group, not a
   silently truncated subset. Neither operation makes an S3 request.
7. Raw detail includes event time, PID, process name, username, activity type,
   and Args/command line by default.
8. Missing optional schema columns produce a clear, safe user-facing condition
   rather than an unhandled query exception or incorrect match.
9. Host selection is bound to URL query parameters using Streamlit's built-in
   widget binding and survives reload when the URL is retained.
10. Synthetic DuckDB Parquet tests and Streamlit UI tests verify interval/host
     snapshot materialization, local filtering, aggregation, drill-down, caps,
     cleanup and error/empty states. No live
    dataset is required for the offline acceptance suite.

## Affected Areas

- `streamlit/projects/HostActivity/main.py`: navigation, controls, summary and
  detail rendering.
- `streamlit/projects/HostActivity/s3_source.py`: partition-bounded source
  discovery reuse or narrowly scoped extension.
- `streamlit/projects/HostActivity/queries.py` or a focused module: raw_process
  schema projection, safe wildcard filters, summary query, and detail query.
- `streamlit/projects/HostActivity/tests/contract/`: offline query and UI
  coverage.
- `streamlit/projects/HostActivity/README.md` and the canonical dashboard page:
  launch/view behavior and semantics after implementation.

No changes to sibling repositories are in scope.

## References

- [[wiki/tool/recent-host-activity-dashboard]] — current HostActivity source,
  time/partition semantics, query budgets, and live-diagnostic limits.
- `streamlit/projects/HostActivity/main.py` — current navigation, refresh,
  source-selection, and snapshot patterns.
- `streamlit/projects/HostActivity/s3_source.py` — UTC hour partition discovery
  and bounded Parquet glob behavior.
- `streamlit/projects/HostActivity/queries.py` — DuckDB query/projection
  conventions and family-aware timestamp interpretation.
- `../wintap/wintap/core/etl/extract/ProcessSerializer.cs` and
  `../wintap/wintap/core/etl/model/ProcessObjectModel.cs` — producer-side raw
  process fields and command-line serialization.
- `../Wintap-PyUtil/wintap_dbt/models/bronze/stg_raw_process.sql` — downstream
  `ProcessArgs` fallback alias; this feature reads raw Parquet directly and does
  not invoke DBT.

## Open Questions

- Confirm raw Parquet aliases and query performance against a representative
  dataset; offline synthetic schema coverage is not live qualification.

## Test Plan

- Synthetic Parquet fixtures covering case-insensitive schema aliases,
  nullable/missing fields, literal matching, `*`/`?` patterns, escaping,
  multiple hosts, and all-host mode.
- Verify the default and configurable hour-partition window at hour/day
  boundaries, including UTC midnight and partial current-hour inclusion.
- Verify the summary grain/count and exact correspondence between a selected
  summary and its raw detail.
- Verify exactly-at-cap succeeds and over-cap fails closed without returning a
  partial table.
- Verify source/config changes invalidate stale results and that edits to
  filters do not trigger reads without explicit query action.
- Verify URL-bound host selection in Streamlit and document that sharing the URL
  shares the selected hosts. Implementation uses `bind="query-params"`.

## Done When

- Human approved implementation; built-in URL-bound persistence is selected.
- Design and implementation plan specify the SQL/resource strategy and
  summary-to-detail interaction.
- The approved first `raw_process` slice passes synthetic query/UI tests and is
  documented; no source or dataset mutation occurs.

---
title: "Design: Telemetry Explorer"
type: concept
confidence: low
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

# Feature Design: Telemetry Explorer

## Summary

Add a focused point-query view to HostActivity, initially for `raw_process`.
Select the latest N UTC hourPK partitions (default two, including the current,
possibly partial partition), optionally narrow to multiple hosts, then filter
process observations. Display a hostname/process-name summary; opening one group
returns its matching raw rows, capped at 2,000 without partial results.

The chosen app-view name is **Telemetry Explorer**. Host selection uses
Streamlit's built-in `bind="query-params"` behavior. The value survives reload
when the URL is retained and is intentionally shareable. Privacy is not a blocker
for this persistence choice or Args display.

## Proposed Approach

1. Add the new view through existing HostActivity navigation and keep the
   current manually refreshed, read-only S3/DuckDB lifecycle.
2. Derive a UTC partition interval ending at the current hour boundary plus one
   hour, so the current `hourPK` is included. The current partition can be
   partial; earlier selected partitions are complete. For N partitions, query from
   `current_hour - (N - 1) hours` through the exclusive end of the current hour.
   Enumerate the exact intersecting `dayPK/hourPK` prefixes and use those
   prefixes for Parquet discovery. Do not apply the old rolling exact two-hour
   timestamp predicate: whole-partition breadth is deliberate for hive pruning.
3. Keep the number of requested partitions unbounded at the product/UI level,
   but reuse/enforce explicit fail-closed source budgets. If discovery exceeds a
   hard object or resource limit, return no partial summary or details and
   explain how to narrow the query. Apply DuckDB memory/temp ceilings before
   listing, schema inspection, and query execution.
4. Inspect `raw_process` schemas and resolve actual column names
   case-insensitively. Use only supported discovered identifiers, safely quoted;
   bind all user values as SQL parameters. Candidate aliases include `PID`,
   `ProcessName`, `UserName`/`Username`/`User`, `ActivityType`, and
   `ProcessArgs`/`CommandLine`. The producer serializes `CommandLine`; the DBT
   bronze model supplies `ProcessArgs` from `CommandLine` only when
   `ProcessArgs` is absent. Since the viewer reads raw Parquet and bypasses DBT,
   this alias behavior must be implemented in the viewer, not assumed from DBT.
5. Translate `*` and `?` into safely escaped SQL LIKE patterns. Text comparisons
   are case-insensitive. Preserve other user characters literally; do not
   interpolate raw wildcard input into SQL. Plain decimal PID input is an exact
   integer predicate; PID input containing glob operators is compared against a
   text representation. Validate whether any additional glob metacharacters are
   needed before broadening the contract.
6. Push host selection and filters into DuckDB so irrelevant rows are not
   materialized in Python. Empty host selection is allowed but produces a
   visible all-host warning. Hostname matching itself should be exact against
   selected values unless a later requirement adds host wildcards.
7. Build a summary grouped by normalized/displayed hostname and ProcessName,
   with matching raw-row count. A selected summary group runs a separate detail
   query for matching source rows. Query detail with a `LIMIT 2001`-style
   sentinel or equivalent bounded count strategy: return at most 2,000 rows;
   if a 2,001st match exists, discard the detail result and show a fail-closed
   over-limit message. Never present the first 2,000 as though complete.
8. Raw details show event time, PID, ProcessName, UserName, ActivityType, and
   Args/command line by default. No special privacy warning or masking is
   required by the product; avoid writing query values or result data into
   persistent logs.
9. Refresh remains explicit. Query/filter edits do not access S3 until the user
   runs the search; a snapshot is bound to source fingerprint, partition window,
   host selection, and filters so stale results cannot masquerade as current.
10. Bind host selection to query parameters with a stable widget key. The
    installed Streamlit API confirms this built-in binding restores selection
    from URL parameters; retaining/reopening that URL preserves the selection.
    Accept URL shareability as intended behavior.

## Data Model Or Schema Changes

None planned. This is a read-only consumer of existing raw Parquet. No DBT
staging or model changes are in scope. Schema inspection must tolerate absent
optional columns and clearly report when a requested filter/display field cannot
be resolved.

## Interfaces And User Experience

- Navigation label: **Telemetry Explorer**.
- Event family is initially fixed to `raw_process`; avoid a selector that
  suggests unsupported families are available.
- Controls: partition count (positive integer, default 2), multi-host selector,
  and optional PID, ProcessName, Args/command-line, and UserName filters.
- Host selection with zero values is permitted; show an all-host query warning
  before execution.
- Results: compact `(Hostname, ProcessName)` summary with row count. Selecting
  a group directly opens/displays its raw rows. Display Args/command line in
  those rows by default.
- Over 2,000 rows for a detail group: show no rows, indicate the cap, and
  require a narrower host/filter/window. No silent sampling or truncation.
- Explicit **Search/Refresh** action; show the selected UTC partition labels,
  read duration, discovered object count, and any fail-closed reason.

## Edge Cases

- Current hour is partial; the requested hour count is partition count, not
  elapsed duration. A query for two partitions spans part or all of two UTC
  hours and may include less than two elapsed hours just after an hour rollover.
- UTC day/year boundaries while deriving and listing partitions.
- A positive partition count whose discovery exceeds hard listing, execution,
  memory, or response limits.
- Empty host selection; no hosts available; host values disappearing between
  searches; persistent host value no longer present in newly discovered data.
- Null/blank hostname, ProcessName, PID, username, and Args; unknown process
  names are retained under `(unknown)`.
- Schema variations/casing and absent optional columns; command-line alias
  precedence is `ProcessArgs`, `CommandLine`, `Args`, then `CommandLineArgs`.
- PID exact/pattern parsing and wildcard-only patterns that are too broad.
- SQL wildcard escaping for literal `%`, `_`, and escape characters, even though
  the user-facing glob syntax is only `*` and `?`.
- More than 2,000 matching detail rows; errors, timeouts, cancellation, or
  DuckDB/S3 failure must not leak partial result tables.
- URL parameters share selected host values by design.

## Error Handling

- Fail closed on file/object cap, query timeout, resource exhaustion, invalid
  schema/projection, or detail-row over-cap. Do not return partial tables.
- Sanitize driver/S3 errors using the existing HostActivity pattern; suppress
  signed URLs, object paths, and sensitive exception details.
- If a requested filter's backing column is missing, explain the unavailable
  field instead of silently dropping that filter.
- Empty matches are a valid result and must be distinguished from unavailable
  or failed queries.

## Risks

- Whole-hour partition counts can produce unexpectedly wide actual time spans
  at the oldest boundary, and no UI maximum risks large discovery work. Hard
  limits and clear partition labels are required.
- Grouped summary followed by raw drill-down repeats some scan work unless the
  chosen Streamlit interaction/snapshot strategy can retain a bounded result.
  Materializing all raw rows to accelerate drill-down may undermine the compact
  point-query goal.
- Raw process observations can include repeated Start/Refresh/Stop or exec
  evidence; summary row count must be labeled as matching raw records, not
  distinct process identities or launches.
- `ProcessArgs` is a DBT compatibility alias, not guaranteed to be a raw
  Parquet column.

## Alternatives Considered

- Exact rolling N-hour time window: not selected; the human chose UTC hourPK
  partitions to use hive partition pruning, accepting the current partial hour
  and a partition-based rather than exact-duration temporal interpretation.
- Require at least one hostname: not selected; all-host search remains valid
  with a warning and strict bounds.
- Return raw rows as the initial result: not selected; the human chose a
  hostname/process-name summary that drills into raw rows.
- Browser local storage, custom component, or server-side identity store for
  cross-run host persistence: not needed; the user accepted URL-bound query
  parameters as the built-in persistence mechanism.

## Resolved In This Slice

- Unknown or blank ProcessName is retained as `(unknown)` in the summary.
- Event time is the existing supported process EventTime/timestamp projection;
  the raw detail retains original fields and adds a normalized UTC event-time
  column.
- Detail cap is 2,000 per group; summary counts remain exact and are separately
  capped at 20,000 groups.
- A dedicated summary-group selector plus **Load matching raw rows** button
  provides the explicit drill-down.
- DuckDB queries use a 120-second interrupt, 1 GB memory and temporary-storage
  limits; summary group, source-file, and detail-row caps fail closed.

## Remaining Validation

- Confirm raw-process field aliases and query performance against a
  representative dataset; no live dataset was used in offline verification.

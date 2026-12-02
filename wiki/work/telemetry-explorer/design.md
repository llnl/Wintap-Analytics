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
The initial implementation searched the latest N UTC hourPK partitions directly.
The current prototype instead has two explicit stages: materialize rows from an
exact UTC interval and optional host selection into a temporary local Parquet
snapshot, then run repeated process filters and summary/detail queries locally.
Discovery remains partition-pruned by every intersecting `dayPK/hourPK`; row
timestamps are clipped to `[start,end)` during the copy.

The chosen app-view name is **Telemetry Explorer**. Host selection uses
Streamlit's built-in `bind="query-params"` behavior. The value survives reload
when the URL is retained and is intentionally shareable. Privacy is not a blocker
for this persistence choice or Args display.

## Proposed Approach

1. Keep the view read-only and make remote work explicit. The **Create / refresh
   local snapshot** action discovers source objects and writes a filtered local
   Parquet file; subsequent **Search local snapshot** and detail actions must not
   open an S3 connection.
2. Accept exact UTC start/end bounds. Enumerate all `dayPK/hourPK` partitions
   intersecting `[start,end)` for S3 discovery, but apply the exact interval to
   normalized raw event time during local materialization. A 15–30 minute
   interval can cross an hour boundary and must discover both partitions.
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
6. Push exact time and optional selected-host filters into the snapshot COPY
   query so irrelevant rows are not materialized in Python. Empty host selection
   is allowed but visibly warns that all hosts will be copied. Host matching is
   exact. PID/process/Args/username filters remain separate and are applied to
   the local snapshot.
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
9. Snapshot refresh and local search are separate explicit actions. Query/filter
   edits and local searches do not access S3. Bind the local snapshot to source
   fingerprint, exact UTC interval, and host selection; bind query results to
   that snapshot identity plus process filters. Snapshot content is temporary,
   session-local, and removed by explicit clear or replacement.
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
- Snapshot controls: exact UTC start/end (default preceding 30 minutes) and
  multi-host selector, a snapshot-materialization timeout slider (30–600 seconds,
  default 300), and separate create/refresh and clear actions. The timeout bounds
  the DuckDB query that filters source rows and writes snapshot Parquet.
- Query controls: optional PID, ProcessName, and Args/command-line text filters,
  plus a UserName dropdown populated with bounded distinct values from the local
  snapshot (including an all-usernames choice), with a separate local-search
  action. The dropdown must not trigger any S3 reads.
- Host selection with zero values is permitted; show an all-host snapshot warning.
  Each selected value matches hostnames case-insensitively as a substring (implicit
  leading/trailing wildcards); `*` and `?` retain their glob meanings.
- Snapshot output: temporary local Zstandard Parquet, exact interval/hosts,
  source-object count, row count, and creation duration. No persistent export.
- For a non-empty snapshot, offer an explicit **Launch DuckDB UI** action. Start
  the UI with `CALL start_ui()` from a retained in-memory DuckDB connection that
  exposes the snapshot through a `raw_process_snapshot` view. Keep its browser UI
  server alive until stopped or the snapshot is cleared/replaced; default to
  DuckDB's localhost binding. First launch may download the UI extension.
- Snapshot overview: nonblank host count, approximate process-identity count
  from distinct `(hostname, PID, process name)` where available, raw row count,
  observed event-time bounds, an adaptive UTC event-volume timeline capped at 96
  buckets (including empty buckets), and ActivityType row counts when available.
  These aggregates are computed from local snapshot Parquet at creation time and
  retained with session state; filters for subsequent process searches do not
  alter the snapshot-level overview.
- Results: compact `(Hostname, ProcessName)` summary with row count in a
  row-selectable table with an explicit selection indicator. A load action retrieves details for selected
  groups together; at most 20 groups and 2,000 total rows are allowed, with no
  partial details on overflow. Display Args/command line by default.
- Loaded detail rows can be viewed raw or transposed for comparison. The
  transposed view puts fields in rows and one column per distinct
  `(Hostname, PID, ProcessName)` identity. Repeated event values are combined as
  distinct values and a raw event count is included. It is limited to six
  processes, aimed at small side-by-side comparisons; the raw view remains
  available for larger results. Transposition operates only on the bounded rows
  already loaded from local Parquet.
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
- More than 2,000 matching detail rows across selected groups, too many selected
  groups, more than six distinct processes for transposition; errors, timeouts, cancellation, or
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
- Snapshot creation still reads candidate remote Parquet objects in the selected
  hour partitions. Host/time predicates may reduce transferred columns/row
  groups, but actual S3 bytes and latency need representative measurement. Local
  materialization costs disk space and duplicates selected rows temporarily.
- “Process identity” is a bounded snapshot-level distinct-field estimate, not a
  guaranteed process lifetime or launch count; Start/Refresh/Stop rows can repeat
  identities and PID reuse may combine lifetimes.
- The session-local snapshot can outlive a failed refresh and temporary files can
  remain after abnormal process termination; only app-owned paths may be removed.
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
- Summary selection supports multiple groups; detail retrieval is capped at 20
  groups and 2,000 combined rows, failing closed rather than returning a subset.
- Loaded detail rows can be shown raw or transposed to compare up to six
  processes side-by-side; this does not query S3 or exceed the detail cap.
- DuckDB queries use a 120-second interrupt, 1 GB memory and temporary-storage
  limits; snapshot row, summary group, source-file, and detail-row caps fail
  closed. Snapshot creation reports source-listing, remote-scan/local-copy, and
  total elapsed durations, copied row count and compressed local file size;
  local summary/detail queries report their own durations.
- Prototype uses exact UTC start/end bounds and a two-stage source/local-query
  workflow. The temporary local Parquet snapshot contains only rows in that
  interval and selected hosts; current synthetic test exercises the half-open
  end boundary and confirms query/detail operate on the local copy.

## Remaining Validation

- Confirm raw-process field aliases and query performance against a
  representative dataset; no live dataset was used in offline verification.

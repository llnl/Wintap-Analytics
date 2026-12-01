---
title: "Verification: Recent Host Activity Dashboard"
type: concept
confidence: medium
grounded_by:
  - streamlit/projects/HostActivity/tests/contract/test_host_activity.py
  - streamlit/projects/HostActivity/README.md
  - streamlit/projects/HostActivity/main.py
  - streamlit/projects/HostActivity/host_inventory.py
policy: agent-editable
last_validated: 2026-12-01
repo_scope: Wintap-Analytics
implementation_area: analytics
event_domain: cross-domain
audience: developer
status: draft
source_paths: wiki/work/recent-host-activity-dashboard
tags: [host-activity, verification, feature-work]
---

# Verification: Recent Host Activity Dashboard

## Latest-host inventory addition — 2026-12-01

- EC2 join extension: synthetic tests cover all-instance-state extraction,
  relative-prefix validation against the configured bucket, tagged-prefix
  resolution with `raw_sensor/` appended, full outer-join preservation of both
  unmatched sides, case/trailing-dot normalization, exact-match preference,
  short-hostname fallback, ambiguous collisions, and preventing cross-prefix
  joins. AppTest verifies the outer-join table appears immediately after the
  existing summary. No AWS resources are modified by the app.
- Join table column ordering now leads with status, sensor event time and EC2
  state, groups the primary/alternate hostname values together (alternate values
  are blank when equivalent to the primary), and places AWS region and instance
  ID last. Synthetic join assertions cover ordering and alias suppression.
- A bounded read-only live join with `AWS_PROFILE=acme` and the selected dataset
  sampled 10 UTC edge-hour partitions across the configured dataset prefix and
  one EC2-tagged data prefix. It listed 169 `raw_host` files in the configured
  prefix and 5 in the tagged prefix, yielding 22 latest sensor hosts. The EC2
  describe pass returned 26 instances across all states. The full outer join
  yielded 22 uniquely matched rows (20 exact normalized matches and 2
  short-hostname fallbacks), 4 EC2-only rows, no sensor-only rows, and no
  ambiguous rows. Identifiers, tag value, bucket/prefix values, and per-host data
  were withheld. This is a sampled recent view, not completeness or
  instrumentation-health proof.
- The app's EC2 client inherits the configured profile and region. No explicit
  region setting was configured for the live pass, so boto3 used its normal
  profile/config-chain default; the table now displays the resolved EC2 region.
- The locked app-scoped command
  `uv run --locked --offline --no-sync python -m unittest discover -s tests -t . -p 'test_*.py' -v`
  passes **74 tests**. New synthetic checks cover latest-per-host ordering and
  ReceiveTime tie-breaks, first/last UTC hour sampling and bounded source listing,
  redacted receipt summaries, Unix-second EventTime formatting, and Host inventory AppTest
  render/refresh path. No live S3 query was used by the suite.
- Earlier read-only full-day schema/aggregate inspection of the operator-selected
  dataset found 1,427 `raw_host` parquet paths and 20 latest-per-host rows: 13
  Linux and 7 Windows. A follow-up with the new default edge sampler read 15
  files from the first/last five hours of one UTC day and returned 3 latest host
  rows. The sample is demonstrably quicker/smaller but not a complete day
  inventory. Raw identifiers and per-host version/receipt values are intentionally
  not recorded here.
- `raw_host.EventTime` was confirmed by the Wintap serializer to be Unix seconds;
  the UI formats it as UTC. The inventory's latest row ordering uses that field,
  then `ReceiveTime` when tied.
- Human clarification: the current `raw_host.WintapVersion` is not being updated
  with sensor builds; it reflects assembly version, which is frozen across the 7.0
  line. The inventory labels it as a reported value and warns that it is not
  verified build/source-tag drift. Robust identity work is tracked in
  [[wiki/todo/sensor-data-schema-versioning]]; no frozen sensor code was changed.
- Live dashboard exercise exposed high listing latency from a recursive full-history
  glob. Inventory listing is now confined to the first and last N UTC hour
  partitions in the selected range (default N=5, adjustable 1–10), and those
  selected prefixes are listed in parallel; Parquet reads remain in DuckDB only
  after object listing completes.
- `git diff --check` passed. AppTest emits benign missing `ScriptRunContext`
  warnings when Streamlit is invoked in bare mode.

**Test-location update, November 22:** current modules are under
`streamlit/projects/HostActivity/tests/contract/`. The historical results below
are unchanged; the separate first-cut run passes all 59 current cases in
[[wiki/work/implement-sensor-fixes-and-cleanup-test-code/verification]].

## Test Commands

- `uv run python -m unittest discover -s . -p 'test_*.py' -v` from
  `streamlit/projects/HostActivity/` — 56 tests passed in the app's locked UV
  environment (DuckDB 1.5.6, Streamlit 1.67.0, Altair 6.3.0, Pandas 2.3.3,
  boto3 1.44.0).
- `uv run python -m compileall -q .` from the app directory — passed.
- `uv lock --check` — passed; the app-scoped `uv.lock` is current.
- `git diff --check` from the repository root — passed.

The app uses `pyproject.toml` and an app-scoped `uv.lock`; no pip requirements
file or DBT runtime is needed.

## Manual Checks

- Streamlit `AppTest` rendered the app with no exceptions, showed the query-mode
  and family controls and manual refresh button, and confirmed neither initial
  render nor changing families creates a snapshot/query before the button is
  clicked. A subsequent AppTest refresh with mocked S3/query helpers verified
  selected-family-only discovery, connection closure, timestamp-source display,
  the over-budget no-chart path, and elapsed-time status without contacting S3.
- The metadata-mode AppTest used mocked S3 listing results and real filename-time
  aggregation to render the host summary plus separate file-count and object-size
  charts. It verified the default all-family selection, client closure, filename
  FILETIME basis, and that no DuckDB connection, Parquet schema inspection, or
  row aggregation was invoked.
- The sidebar AppTest verified the non-secret effective settings box
  and hidden credential values. It selected inclusive UTC day/hour endpoints for
  a 25-hour custom range, observed the >24-hour warning, and confirmed the exact
  `[start,end)` bounds and 25 listed UTC partitions reached metadata discovery.
- Multi-day source tests exercised hourly metadata listing beyond the default
  interval and 24-hour-batched raw glob scans. The implementation lazily keeps
  at most eight metadata partition requests in flight. Duration-aware
  metadata/raw-row chart buckets were verified; a 48-hour synthetic raw
  query retained exact event-time filtering and failed closed at its row budget.
- Focused metadata and raw-row aggregation tests verify missing interior and
  trailing buckets become zero across the selected window while observed values
  and aggregate totals remain unchanged. Adaptive bucket width keeps the
  zero-filled series under the existing chart-point budget.
- Focused Altair chart-spec tests verify hover text contains only UTC bucket
  time, host, and the selected metric: file count/object size, raw-row count, or
  normalized peak ratio. The process-diversity chart likewise exposes only its
  aggregate distinct-process-type count.
- A synthetic raw-process Parquet test verifies that only `Start` events and
  distinct process names per user contribute to fixed 15-minute UTC buckets,
  while the denylisted shell/system names, system user, and stop event do not.
  The process-activity point objects contain only the authorized normalized
  username and aggregate cell count, not raw-row fields or process details.
- Synthetic metadata checks verified paginated `ListObjectsV2` requests scoped
  to requested event/day/hour partitions, nested `protoPK` keys, S3 `Size`
  accounting, invalid-size/object-limit failures, filename event aliases,
  Win32 FILETIME parsing, exact `[start,end)` filtering, and count/byte
  conservation across host/time groups.
- A focused mocked refresh test verified listing, schema, and aggregation
  progress messages and the completed status state.
- Synthetic Parquet verified FILETIME, native timestamp, ISO-offset timestamp,
  Unix-second numeric/string `EventTime`, file `FirstSeen`/`LastSeen` priority,
  connection-increment FILETIME bounds, exact-window filtering, hostname aliases
  (including `Computer`), mixed host/time-column schema drift, blank/null
  hostname accounting, adaptive buckets, and row/point budgets.
- Mocked discovery verified event/day/hour-scoped globs, nested `protoPK`
  preservation, path deduplication, exclusion/rejection of out-of-window hour
  objects, file-budget failure, and out-of-root rejection.
- `secret_sql` configuration was unit-tested, including DBT-compatible bare
  endpoint authority syntax.
- An initial bounded read-only pilot using the operator-provided environment found 3,988
  object paths across 8 families and 13 overlapping hourly partitions; listing
  took about 26 seconds. `raw_process` (1,226 objects) took about 19 seconds for
  schema inspection and 67 seconds for aggregation (1,305,103 exact-window rows,
  6 hosts, 598 chart points). `raw_process_conn_incr` (990 objects) took about
  17 seconds for schema inspection and 7 seconds for aggregation, with no rows
  under the then-current EventTime-as-FILETIME interpretation. A follow-up
  confirmed those families' integer EventTime fields are Unix seconds, and the
  app now uses family-specific timestamp semantics. With corrected decoding,
  `raw_host` (62 objects) aggregated 59 exact-window rows across 6 hosts in about
  0.5 seconds; `raw_process_conn_incr` (972 objects) aggregated 157,821 rows,
  5 hosts and 479 points in about 25 seconds after schema inspection.
- For `raw_process_file`, the serializer writes EventTime as Unix seconds but
  preserves the 10-second batch's event-time bounds as FILETIME `FirstSeen` and
  `LastSeen`. The previous app decoded Unix EventTime as FILETIME, mapping a
  bounded 2,000,001-row sample to 1601 and yielding a misleading empty chart.
  The corrected `FirstSeen` query found about 7.9 million rows in the reported
  exact 12-hour window. The existing 2-million-row cap remains unchanged; the
  before the family-specific aggregate-only path, the dashboard failed closed
  after about 60 seconds at the 2-million-row cap.
  No root, endpoint, object key, host value, credential, or raw event row was
  retained.
- **Initial high-volume strategy probe:** a read-only DuckDB feasibility
  query grouped the entire selected `raw_process_file` interval directly by row
  hostname and five-minute event-time bucket instead of first materializing raw
  rows up to the 2-million limit. Across 502 discovered objects it counted
  7,923,378 exact-window rows, 5 hosts, 479 nonempty host/bucket groups, and no
  rows without a hostname in about 20 seconds. The theoretical five-minute chart
  size is 5 × 144 = 720 points, under the existing 1,000-point budget. The query
  returned only aggregate summary values; it did not fetch the chart series or
  expose host values/raw rows. A subsequent existing-cap query on the same file
  list took 4.9 seconds after the feasibility query had already read the objects,
  so that warm-cache timing is not a comparable cold-run baseline. This supports
  feasibility, not yet an end-to-end performance guarantee. The candidate still
  scans every qualifying row; adopting it would replace the raw-row guard with
  explicit runtime, memory/intermediate-group, and final-point safeguards. The
  operator then authorized implementation.
- **Implemented live validation:** the dashboard's actual `aggregate_family`
  path ran against 513 currently discovered `raw_process_file` objects. In about
  19.9 seconds it returned the complete exact result: 7,923,378 host-attributed
  rows, 5 hosts, five-minute buckets, 479 chart points whose counts sum to the
  total, and zero rows without hostname. The 120-second timer, 1 GB DuckDB memory
  limit, 1 GB temp-storage limit, 20,000 intermediate-group limit, and 1,000
  final-point limit were active. This was a read-only live query; no S3 objects,
  raw rows, endpoint/root values, or hostnames were written to records.

## Results

The user tested the zero-filled chart behavior on 2026-11-16 and confirmed it
matches expectations. The behavior is accepted. An aggregate-only live
validation of the configured read-only `raw_process` family selected 1,176
objects and 1,311,178 raw rows; later user-heatmap validation selected 1,226
objects and 1,304,972 raw rows, producing 784 SQL-generated cells across 14
display users, 231 nonzero cells, and a maximum of 17 distinct process names in
a cell. A subsequent 24-hour aggregate validation selected 2,328 objects and
2,617,339 raw rows: the raw-row series correctly produced zero points after its
2,000,000-row cap, while SQL produced 2,134 heatmap cells across 18 display
users, including 450 nonzero cells and a maximum of 17 distinct process names
in a cell.
No host values, process names, users, paths, commands, or raw rows were
persisted. Custom-range live behavior remains unverified.

The experimental process-diversity metric was implemented as a deliberately
best-effort likely-user-activity heuristic at the user's request. It is not
interactive-session detection; process-instance counts are not used as the
signal. The bounded raw-process scan produces the raw-row and user-by-time
process-diversity groups and SQL-generated zero-filled heatmap cells together.
When the physical raw-process count exceeds 2,000,000, the raw-row series is
withheld but the aggregate user heatmap remains available. Verbatim normalized
usernames are displayed
in the authorized dashboard heatmap, while paths, command lines, and individual
process details are not displayed or persisted. This is accepted only as a
barely acceptable temporary proxy; a real Linux session/logon feed is tracked
in [[wiki/todo/linux-interactive-session-feed]].

The default app mode now provides a metadata-only herd overview through S3
object listings; optional schema-aware raw-row querying remains available. The
rolling 12-hour default is preserved, custom inclusive day/hour ranges have no
duration cap, and >24-hour selections warn. Partition work stays lazy/chunked and
existing object/row/query/group/chart budgets remain fail-closed. No source
schemas, raw files, or S3 objects were changed. Multi-day behavior was verified
synthetically; custom-range and metadata-mode behavior have not been run against
live S3. Missing buckets now display zero for hosts observed in the interval;
this is not a completeness or collector-health assertion.

## Known Gaps

- The deployed root value and credential material are intentionally not
  recorded. Live coverage remains partial: `raw_process`, `raw_process_conn_incr`,
  `raw_process_file`, and `raw_host` were sampled, not every family. The
  user's previous all-family refresh took at least five minutes; `pidstat`
  exceeded the current 2-million-row budget. The app now scans one selected
  family per explicit click. Correct decoding produces chartable `raw_host`,
  `raw_process_conn_incr`, and `raw_process_file` results; the latter now uses
   exact aggregate-only grouping with its own resource guards. `raw_process` takes
   about 86 seconds in the earlier probe; its raw-row chart retains the standard
   cap, while the experimental user heatmap uses the aggregate-only path when
   that cap is exceeded. Per-family query latency, upload lag, performance under
   other source conditions, and acceptable
  operational latency remain open.
- Metadata mode's live listing latency, compatibility with the configured S3
  endpoint, and real-world filename alias coverage have not been measured. The
  mode lists all supported families by default; a bounded live read-only run is
  required before accepting it operationally.

## Follow-Ups

- Exercise timeout and intermediate-group failures against representative
  high-volume inputs, and assess the 1 GB memory/temp limits on deployment hosts.
- Evaluate the `pidstat` raw-row cap and remaining families with the operator
  before operational acceptance. Distinguish bounded live evidence from
  synthetic tests.

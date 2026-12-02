# Recent Host Activity dashboard

Standalone, manually refreshed Streamlit views over S3 `raw_sensor` data. The
default metadata view reads object keys and sizes only; it does not open Parquet
contents. Optional row-count and host-inventory views read Parquet through an
in-memory DuckDB connection. None requires DBT, a materialized database, or
another Analytics app.

The **Host inventory** view shows the latest sampled `raw_host` record per
hostname. For the selected UTC range it reads the first and last N `hourPK`
partitions (N defaults to 5 and can be set from 1 to 10), then groups hosts by
OS/OS version, reported Wintap version, and ETL version. The reported Wintap
version is not a verified build or source-tag identity: the sensor's assembly
version is frozen across the 7.0 line. See
`wiki/todo/sensor-data-schema-versioning.md`. It is a quick point-in-time-ish
version overview, not a complete inventory of the range. Selecting one host shows a
concise subset of hardware metadata and startup-capability status; the full
receipt and detailed feature/configuration values are not displayed. Inventory
reads are capped at 10,000 source files and fail without showing partial results
if the cap is exceeded.

**Telemetry Explorer** has two explicit stages. First, choose an exact UTC start
and end (defaults to the preceding 30 minutes), optional hostnames, and create a
local snapshot. Discovery lists only intersecting `raw_process` `hourPK`
partitions (bounded to 10,000 hours and 10,000 objects); DuckDB then filters rows
to the exact time interval and hostname substring matches and writes a temporary local
Zstandard Parquet file. Each selected hostname is treated as a case-insensitive
substring match (implicit wildcards before and after it); an empty host selection
snapshots all hosts with a warning. A snapshot-build timeout slider ranges from 30 to 600 seconds (default
300) and applies to DuckDB's source-filter-and-Parquet materialization query.
Second, PID, process name, and Args/command line filters run against that local
file without further S3 reads. User name is selected from distinct values in the
local snapshot; selection matches case-insensitively. Text filters accept
case-insensitive `*`/`?` glob syntax; a plain decimal PID is exact. Results are
grouped by hostname/process name with physical matching-row counts. Select one
or more summary rows to load their raw rows together; requests fail closed above
20 selected groups or 2,000 total detail rows. Args/command line is visible by
default. Loaded rows can be viewed raw or transposed for side-by-side comparison:
each detail field is a row and each distinct hostname/PID/process identity is a
column. Repeated event values are combined as distinct values with an event
count. The transposed view is limited to six processes (useful for small
comparisons); raw rows remain available for larger results. Transposition is an
in-memory transformation of the already loaded detail rows.
Snapshots fail closed above 2,000,000 rows and report listing/copy/query timings
and local file size for performance comparisons. The local snapshot overview
shows nonblank host count, distinct host/PID/process-name identities when those
fields are available, raw event count, event-time bounds, and event volume over
an adaptive UTC timeline capped at 96 buckets (including empty buckets). When
present, ActivityType counts provide a compact breakdown of the snapshot.
Snapshot host selection is bound to URL query parameters. **Clear local
snapshot** removes the app-created temporary directory. The snapshot is
session-local, not a durable export or completeness assertion.

With a non-empty local snapshot, **Launch DuckDB UI** opens DuckDB's local UI
with the snapshot available as the `raw_process_snapshot` view. The app keeps
the in-memory DuckDB connection alive while the UI is in use; use **Stop DuckDB
UI** or clear/replace the snapshot to stop it. First launch may download the
DuckDB UI extension and open a browser. The UI listens on localhost by default
and is a full SQL interface to the local connection, so only launch it in a
trusted local environment.

The same view includes a full outer join table of EC2 instances and sampled
sensor hosts after the existing OS/version summary. It includes running and
stopped instances, shows **Matched**, **EC2 only**, **Sensor only**, and
**Ambiguous** states, and uses exact normalized hostname aliases before a
short-hostname fallback. EC2-only rows are possible instrumentation/reporting
gaps, not proof of a sensor failure. Sensor-only rows may be stale or outside
the EC2 account/region. EC2 listing uses the configured `AWS_PROFILE` and
`AWS_REGION`/`AWS_DEFAULT_REGION`; without an explicit region, boto3's normal
profile/config default is used. The table includes the resolved EC2 region.
The table leads with status, sensor event UTC, and EC2 state, followed by
`Hostname`, `EC2 Name`, and `Sensor Name`; alternate name columns are blank when
their normalized value is equivalent to the primary hostname. AWS region and
instance ID are last.

For an instance whose `raw_sensor/` data is intentionally stored outside the
configured dataset prefix, set the EC2 tag `WintapDataPrefix` to the **relative
prefix within the same configured S3 bucket** (no `s3://`, bucket name, leading
slash, or a `raw_sensor/` suffix; a trailing slash is accepted). The app appends `/raw_sensor/` and reads the same
sampled hours beneath that prefix. The tag cannot select another bucket or an
arbitrary URI. Leave it absent for the normal configured dataset. All roots
share a 10,000-file fail-closed limit, with a separate bound on distinct roots
and EC2 instance count. Results show
whether each sensor row came from the configured dataset or an EC2 prefix
override. An explicit prefix narrows matching to EC2 instances using that same
resolved data root.

Activity is always **Live diagnostic — uncoordinated**. Reads can overlap
compaction/entity publication and observe partial, duplicated or mixed-generation
data. They are not a consistent snapshot or authoritative verification, even when
advisory status reports `OPEN`.

## Configure and run

Use the same environment variables as `wintap_dbt`. The dataset value is the
root **containing** `raw_sensor/`, not the `raw_sensor` directory itself:

```bash
export WINTAP_DBT_RAW_SENSOR_DATASET=s3://your-bucket/your-dataset
# Or use WINTAP_DBT_DATASET; WINTAP_DATA_ROOT is the final fallback.
export AWS_PROFILE=your-read-only-profile
# Optional, using the same variable names (region prefers AWS_DEFAULT_REGION):
export AWS_DEFAULT_REGION=us-west-2  # or AWS_REGION
# AWS_ENDPOINT_URL may be a bare host[:port] or an HTTP(S) origin.
export AWS_ENDPOINT_URL=s3-compatible.example
export DUCKDB_USE_SSL=true

cd streamlit/projects/HostActivity
uv sync
uv run streamlit run main.py
```

Credentials come only from the standard AWS credential chain / selected profile;
the app has no credential input, config file, or dashboard-specific S3 variables.
At the bottom of the sidebar, an effective-environment info box shows
the resolved dataset and non-secret AWS/transport settings. Credential values
are never displayed.
Use a profile restricted to read/list access for the selected dataset. Metadata
mode uses boto3 `ListObjectsV2` and S3's `Size` field; it sends no object GETs.
The optional row-count mode creates an in-memory DuckDB S3 secret that is closed
after refresh. No S3 writes are issued. `httpfs` may be installed by DuckDB on
first launch if it is not already available.

## Advisory Status, Runs and Partitions

Navigation also exposes optional **Status** and **Runs** views for bounded advisory
information exported by the raw-sensor compaction coordinator. These views are for
deployments that run coordinated compaction; they are not general host/process
status pages. If the current environment does not run compaction, no status export
is needed and refreshing reports that coordinator activity is not configured here.
When using the export, reads need no dataset/AWS configuration, SDK calls, DuckDB
connection or coordinator lock. Configure all three deployment values before using
**Refresh advisory status**:

```bash
export WINTAP_STATUS_EXPORT=/absolute/path/to/coordinator-state/status.json
export WINTAP_STATUS_BINDING_SHA256='<64-lowercase-hex canonical binding hash>'
export WINTAP_STATUS_LEDGER_ID='<32-lowercase-hex ledger identity>'
```

Use independently trusted operator configuration for the pins, not values copied
automatically from an untrusted export. The binding hash covers the entire canonical
producer binding, including every active root and optional entity policy (PyUtil
`protocol.digest(binding)`). The path must be an absolute regular `status.json`
file, not a final-component symlink, FIFO, device or database. Serving-account read
permission must be explicitly arranged; same server does not imply access. The
producer normally publishes the export with mode `0600`.

- Supported producer contract: `wintappy.coordination.service.status_page` v1,
  at most 1 MiB and 100 records per kind. Only allowlisted summaries are rendered;
  binding roots, authority payloads and free-form block diagnostics are withheld.
- If `WINTAP_STATUS_EXPORT` is unset, refresh reports **not configured**; this is
  expected where coordinated compaction is not deployed. A configured but
  unpinned/unreadable/malformed export or wrong identity/version shows
  **unavailable**, never `OPEN` or zero activity. Observation and retrieval times
  are distinct. An observation over 180 seconds old is visibly stale; age is only
  presentation, never process-death or recovery evidence.
- Within one session, a producer timestamp rollback is refused. V1 has no monotonic
  sequence; same-second changes and whole-session restarts cannot prove freshness.
  Changed deployment pins/path clear cached summaries. Navigation uses the cache
  and never polls automatically or fetches subsequent ledger pages.
- **Status** shows compaction-coordinator-reported mode/cursor/owner and reserved/queued counts. Reserved
  is not grant delivered. Process-lock observation, progress and delivery are unavailable.
- **Runs** shows bounded raw-sensor compaction-run intent markers, sorted by intent time and run ID; it is not general host-process/job history.
  Actual launch/finish and completion certificates are unavailable. `COMPLETED` is
  reported disposition only; maintenance `FINISHED` does not authorize reopening.
  Continuations mean incomplete history, not a seven-day or latest-run selection.
- **Partitions** is a metadata-only raw/compacted hourly-presence overview. It
  defaults to the most recent 42 complete UTC days and discovers the union of
  event-family directories under `raw_sensor/` and `compacted/`. Each heatmap
  cell is `compacted-present-hours / 24`; raw-only hours contribute zero,
  compacted/raw overlap counts as compacted, and a cell is blank only when no
  hour is present in either root. Hover details include raw, compacted, overlap,
  and observed-hour counts. The view performs bounded S3 `ListObjectsV2`
  prefix/delimiter requests only; it does not read Parquet or claim migration
  completeness. A Live diagnostic warning remains visible.
- **Host inventory** reads `raw_host` Parquet rows on explicit refresh, samples
  the first and last N UTC `hourPK` partitions intersecting the selected range,
  chooses the latest sampled `EventTime` per nonblank hostname (breaking
  timestamp ties with `ReceiveTime`), and groups by OS, OS version, Wintap
  version, and ETL version. N defaults to 5 and is configurable from 1 to 10.
  Its concise per-host view includes architecture, processor count, latest host
  event time, and a selected subset of runtime receipt platform/schema/phase and
  per-sensor status/tier. It does not render arbitrary receipt feature values,
  settings, capture IDs, kernel/OS release details, or history. Legacy or
  malformed/missing receipts are labeled unavailable. S3 listing is confined to
  the sampled `dayPK/hourPK` prefixes, uses parallel requests, and has a
   10,000-file fail-closed cap.
- **Telemetry Explorer** first creates a temporary local Parquet snapshot from
  `raw_process` objects in all UTC `dayPK/hourPK` partitions intersecting the
  chosen exact start/end interval. The full hour objects are discovered, but
  DuckDB clips rows to `[start,end)` and filters case-insensitive hostname
  substring matches during the copy.
  Thus a 15–30 minute selection can span one or two `hourPK` partitions without
  scanning the rest of the timeline. Optional filters are subsequently applied
  to the local snapshot and do not re-read S3. Empty host selection snapshots
  all hosts with a warning. Text/glob comparisons are case-insensitive; decimal
  PID input is exact.
  Results group physical raw rows by hostname/process name (unknown names are
  retained under `(unknown)`), with a 20,000-group summary cap and a separate
  2,000-row-per-group fail-closed detail cap. URL-bound host selection persists
  across reloads when the URL is retained. Args/command line is displayed in
  raw details. The snapshot is temporary and session-local; **Clear local
  snapshot** removes it. S3 access occurs only during explicit snapshot creation
  or refresh.

Advisory status is never permission to read, complete, delete, repair or reopen.
Its pins identify only the status source; Activity keeps its separately configured
raw root. Activity remains synchronous/raw-only. Full catalog/timeline, managed
live jobs and optional coordinated refresh are not yet implemented or qualified.
 No recovery controls, scheduler or deployment are added.

## Dashboard semantics and limits

- The default query mode is **File metadata**, intended as a quick herd overview.
  The default time range is the rolling last 12 hours in UTC. Choose **Custom
  dayPK/hourPK range** to select the first and last UTC partition hours; both
  endpoints are inclusive, and the whole selected hours are processed. Custom
  ranges have no duration cap. A short warning appears above 24 hours.
  All-family (or one-family) metadata mode groups per-host file counts and S3
  object sizes over time and shows a per-host summary. Both metrics have their
  own collect-time chart. It does not read Parquet data.
- Filenames normally use `hostname+event_type+timestamp.parquet`; the timestamp
  is treated as collect time, not S3 upload/`LastModified` time. Other families
  use Win32 FILETIME. Pidstat uses Unix epoch seconds and may append
  `-<current-epoch>-<pid>` after the leading window-start epoch on filename
  collisions. The capture time determines `dayPK`/`hourPK`, and the filename
  timestamp is filtered to the exact rolling 12-hour interval. Malformed
  filenames are counted and reported but excluded from host/time totals.
- **Raw Parquet rows** remains available as a separate, slower query mode. It
  requires selecting one family, inspects schemas, and applies row-level event
  time filtering. It reports physical source-row counts, not logical-event totals.
- For `raw_process`, the chart can instead select **Experimental: likely user
  activity**. This deliberately cheap heuristic counts distinct normalized
  process names from `ActivityType = Start` events per user and fixed 15-minute
  UTC bucket, after small documented system/user and process deny-lists. It is
  a process-diversity/background-activity proxy, not interactive-session
  detection. Select one host to see a time-scaled heatmap with usernames on the
  y-axis and process-type diversity as cell intensity. Command lines, paths,
  and individual process details are not shown. The existing raw-row chart
  remains unchanged.
- Refresh is manual; changing query mode, family, or range does not query S3.
  The rolling default can intersect 13 hourly partitions because its boundary
  hours are partial. A custom range selects complete UTC partition hours. Both
  modes then filter filenames/event timestamps to the exact `[start,end)` range.
- Discovery lists only supported event families under overlapping
  `dayPK=YYYYMMDD/hourPK=HH` partitions. Recursive matching preserves nested
  network `protoPK` folders; metadata mode filters exact filename collect time,
  while row mode filters its family-specific event timestamp.
- In row mode, families with supported row-level host/time columns are counted
  as raw Parquet rows. A raw row is not necessarily a logical event, and counts
  from different families are not a universal event total.
- Timestamp interpretation follows producer semantics. Process `EventTime` is
  FILETIME; `raw_host`, `raw_process_file`, `raw_process_conn_incr`, and SELinux
  producer `EventTime` values are Unix seconds. File activity prefers
  `FirstSeen`/`LastSeen` FILETIME, and connection increments prefer
  `FirstSeenMs`/`LastSeenMs` FILETIME. Native timestamps and ISO strings are
  normalized to UTC-naive values; unknown numeric encodings are not guessed.
  For `pidstat`, numeric timestamps are detected per row by scale: Unix epoch
  seconds or Win32 FILETIME (including numeric strings); ISO strings and native
  timestamps remain supported. The selected snapshot shows its timestamp fields
  and encoding priority.
  `Computer` is accepted as a hostname alias alongside `Hostname`/
  `ComputerName`. Unsupported families are listed with a reason.
- The initial bucket is five minutes. It widens to bound host/bucket chart
  points. For each host with at least one accepted observation in the selected
  interval, every bucket across the full interval is plotted; buckets with no
  returned files/rows are zero-filled. A host with no usable observation in the
  interval cannot be identified and does not get a synthetic series.
- Absolute raw-row counts can use linear or symmetric logarithmic scale (which
  remains compatible with zero-valued buckets). Normalized mode
  divides each host's values by that host's own peak and is only for comparing
  temporal shape, not volume.
- Chart hover text stays concise: UTC bucket time, host, and only the selected
  metric. Metadata hovers show file count or object size in MiB; raw-row hovers
  show row count or the normalized peak ratio; the experimental heatmap also
  shows the authorized username and process-type cell count.
- Limits fail closed for every range: at most 10,000 discovered objects and
  1,000 chart points per view. Partition discovery is lazy (metadata listing has
  at most eight concurrent partition requests; raw-row glob scans are chunked
  by 24 hours), so long ranges do not materialize all listing work at once.
  Standard row-mode families also retain the 2,000,000 in-window
  raw-row cap. `raw_process_file` instead aggregates all matching rows directly
  in DuckDB (no sampling/raw-row truncation), under a 120-second query limit,
  1 GB memory and temporary-storage limits, and a 20,000 intermediate
  host/time-group limit; its output still obeys the 1,000-point budget. Any
  exceeded limit yields no partial chart.
  The experimental `raw_process` user heatmap also uses an aggregate-only SQL
  scan and SQL-generated user/bucket cells. It remains available when the
  physical raw-row count exceeds the standard 2,000,000-row chart budget; in
  that case only the raw-row chart is withheld. Its fixed-resolution grid has a
  separate 20,000-cell budget instead of the ordinary 1,000-point line-chart
  budget.
- During refresh, the status panel reports metadata listing and aggregation, or
  row-mode object listing/schema inspection/aggregation. Elapsed time is shown
  in the completed status and alongside the resulting snapshot. Budget/schema
  failures are reported without producing partial charts.

This is an availability snapshot, not a completeness or collector-health
assertion. A zero-filled bucket means no qualifying object/row was returned for
that observed host and bucket; it does not establish true zero activity, complete
collection, or healthy telemetry. Missing files, late arrivals, absent partitions,
malformed names, and missing hostnames can still reduce coverage. File size is S3
object size and does not establish that Parquet content is valid or complete.

## Offline checks

```bash
cd streamlit/projects/HostActivity
uv run --locked --offline --no-sync python -m unittest discover -s tests -t . -p 'test_*.py' -v
```

The first-cut [test inventory](tests/README.md) classifies the 59 existing cases
under `tests/contract/`; mixed UI controls are retained until a later split.
The project-root `discover -s .` command still works. These synthetic regressions
are separate from validation against newly captured sensor datasets.

Tests create temporary local Parquet fixtures and use mocked file-discovery and
S3 metadata results. They do not access AWS or require a live S3 profile. A
bounded live 12-hour pilot confirmed selected-family row reads for representative
families; metadata mode has not been checked against live S3. See the linked wiki
feature record for anonymized measurements.

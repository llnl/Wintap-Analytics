---
title: "Raw sensor fixed-hour compaction"
type: tool
confidence: high
grounded_by:
  - ../Wintap-PyUtil/extras/raw-sensor-compact/README.md
  - ../Wintap-PyUtil/extras/raw-sensor-compact/src/raw_sensor_compact/cli.py
  - ../Wintap-PyUtil/extras/raw-sensor-compact/src/raw_sensor_compact/catchup/cli.py
  - ../Wintap-PyUtil/extras/raw-sensor-compact/src/raw_sensor_compact/contracts.py
  - ../Wintap-PyUtil/extras/raw-sensor-compact/src/raw_sensor_compact/local_compaction.py
  - ../Wintap-PyUtil/extras/raw-sensor-compact/src/raw_sensor_compact/s3_compaction.py
  - ../Wintap-PyUtil/wintap_dbt/README.md
  - ../Wintap-PyUtil/wintap_dbt/macros/paths.sql
policy: agent-editable
last_validated: 2026-12-10
repo_scope: cross-repo
implementation_area: data-pipeline
event_domain: cross-domain
audience: developer
status: draft
source_paths: extras/raw-sensor-compact; wintap_dbt
tags: [raw_sensor, parquet, duckdb, compaction, s3, fixed-hour]
---

# Raw sensor fixed-hour compaction

Wintap-PyUtil owns the standalone `extras/raw-sensor-compact/` writer and DBT
consumer. The supported Python/DBT engine baseline is **DuckDB 2.0.0**. The writer
uses fixed UTC family/hour tasks, source-only raw Parquet, retained originals, fixed
v1 output contracts, and direct local or S3 Parquet writes. Entity/coordinator state,
source deletion, checkpointing and automatic whole-task retry are not part of this route.
Analytics retains this shared documentation and the feature evidence in
[[wiki/work/raw-sensor-compaction-revisited/implementation_plan]] and
[[wiki/work/raw-sensor-compaction-revisited/verification]].

<!-- GROUND_TRUTH: ../Wintap-PyUtil/extras/raw-sensor-compact/README.md; ../Wintap-PyUtil/extras/raw-sensor-compact/src/raw_sensor_compact/cli.py; ../Wintap-PyUtil/extras/raw-sensor-compact/src/raw_sensor_compact/contracts.py -->

## Layout, invocation and task boundaries

Default checkpoint state is durable dataset-local `compaction-state/`, beside
`compacted/`; disposable progress results use `compaction-tmp/`. Never clean the
durable prefix. Explicit `relocate-state --workers-stopped` moves legacy state,
optionally recovering retained versions for a supplied UTC deletion window, without
restoring claims or modifying telemetry. Historical bytes/digests are preserved;
old logical references resolve to the new location. New rounds use the new scope.
Remote recovery remains a separate human-operated gate.
<!-- GROUND_TRUTH: ../Wintap-PyUtil/extras/raw-sensor-compact/src/raw_sensor_compact/catchup/checkpoints.py §StateClient; §relocate_state; §main -->

`uv run --locked create-compact-db` builds a local DuckDB view-only catalog over
available known top-level compacted families. It skips absent families, refuses
existing output and empty catalogs, enables Hive file pruning on VARCHAR
`dayPK`/`hourPK`, and prints manual publication and reader secret/ATTACH commands.
Default authentication explicitly uses EC2 instance roles; optional profiles use
shared-file credentials. Stored partition values must match directory partitions;
network `protoPK` remains physical. No S3
writes or catch-up claims occur; credentials are not embedded. Live globs expose
new hours without rebuilding, but do not constitute a certified output snapshot.
Readers require access to both the catalog and underlying Parquet. Local DuckDB
2.0 tests verify view-only storage, retained partition values and new-hour discovery;
remote publication/attachment remains a human-operated gate.
<!-- GROUND_TRUTH: ../Wintap-PyUtil/extras/raw-sensor-compact/src/raw_sensor_compact/compact_db.py; ../Wintap-PyUtil/extras/raw-sensor-compact/tests/test_compact_db.py -->

The default manual CLI now uses S3-authoritative checkpoint state without WORK or
PREVIOUS variables: `prepare --latest-complete` finds the latest completed checkpoint,
claims exclusive ownership and inventories new hours; `run`, `status`, `verify`
operate on that interval. Completed history is trusted, not recursively rescanned;
`audit` is explicit. Round and command claims never expire automatically. Migration
is a one-time reviewed legacy verification after old workers stop. Explicit
`--workdir` selects the earlier workflow described below. Human Linux/migration
qualification and migration have passed; see feature verification for evidence.
<!-- GROUND_TRUTH: ../Wintap-PyUtil/extras/raw-sensor-compact/src/raw_sensor_compact/catchup/checkpoints.py; ../Wintap-PyUtil/extras/raw-sensor-compact/README.md -->

For quick orientation, `progress` reads bounded recent receipts and checkpoint
metadata without raw/output scans, claims or writes. Its UTC-hour bar and next
action are advisory; `status` checks outputs and `verify` publishes completion.
New checkpoint rounds freeze a five-second source admission allowance after each
partition closes, without extending the processing interval. Existing frozen
configs retain strict behavior; pre/post source identity checks still reject
added or changed files. Boundary arrivals trigger at most five read-only metadata
and bounded version probes, with concise timing findings; longer arrivals block.
Findings distinguish evidence from hypotheses about uploader behavior.
<!-- GROUND_TRUTH: ../Wintap-PyUtil/extras/raw-sensor-compact/src/raw_sensor_compact/catchup/checkpoints.py §progress; §investigate_arrivals; ../Wintap-PyUtil/extras/raw-sensor-compact/src/raw_sensor_compact/catchup/core.py §inventory; §source_recheck -->

Human-driven catch-up uses committed source, not a deployment bundle. From
`extras/raw-sensor-compact/`, run `uv run --locked raw-sensor-catchup --workdir WORK`
with separate `prepare`, `inventory`, `run`, `status` and `verify` commands. Each
prints a concise summary; detailed inventories, receipts and run reports remain
in per-round local/S3 state. Preparation freezes the approved clean tracked HEAD
and cutoff; continuation authenticates inherited manifest/receipt provenance and
fresh output before new-hour raw discovery. `status` is a fresh read-only census;
`verify` additionally saves create-only final evidence. This is not a scheduler,
automatic recovery mechanism or the separate DBT hour-manifest feature. Linux
source-tree qualification and a real successive round remain operator gates.
<!-- GROUND_TRUTH: ../Wintap-PyUtil/extras/raw-sensor-compact/src/raw_sensor_compact/catchup/cli.py; ../Wintap-PyUtil/extras/raw-sensor-compact/src/raw_sensor_compact/catchup/regular.py; ../Wintap-PyUtil/extras/raw-sensor-compact/README.md -->

```text
<raw_sensor>/<event>/dayPK=YYYYMMDD/hourPK=HH/**/*.parquet
<raw_sensor>/raw_process_conn_incr/dayPK=YYYYMMDD/hourPK=HH/protoPK=tcp|udp/<file>.parquet

<compacted>/<event>/dayPK=YYYYMMDD/hourPK=HH/*.parquet
```

Network source inventory permits only canonical TCP or UDP protocol leaves. The
compacted output is flat and stores `protoPK` as a physical VARCHAR field. Each
task covers one whole UTC hour, and the CLI range is inclusive start/exclusive end.
Assign non-overlapping ranges and one writer per output family/hour. If output
already exists, it is skipped; failure after COPY may leave partial visible output
and requires manual inspection before any separately authorized retry. Source files
are not deleted or modified.

The S3 request policy at implementation `8e8bcfa` tolerates bounded transient
failures: boto3 standard retries allow three total attempts with 5-second connect
and 30-second read timeouts; DuckDB HTTP requests allow two retries with 100 ms
base wait and 2× backoff. DuckDB's timeout is set once at connection setup to at
most 30 seconds and the remaining task budget. This does not replay COPY or
authorize overwriting partial output. Ordinary HTTP 400/403 errors are not forcibly
retried by the SDK. Request retry traffic is excluded from existing SDK-call and
DuckDB HTTP traffic metrics; those counters are not physical network-request totals.
Transport retries do not provide a strict end-to-end invocation deadline.
<!-- GROUND_TRUTH: ../Wintap-PyUtil/extras/raw-sensor-compact/src/raw_sensor_compact/s3_compaction.py §s3_session; §_configure_http_retries; ../Wintap-PyUtil/extras/raw-sensor-compact/README.md -->

Example from the PyUtil root:

```sh
uv run --project extras/raw-sensor-compact --locked raw-sensor-compact \
  --source-root s3://<bucket>/<raw-prefix> \
  --destination-root s3://<bucket>/<isolated-compacted-prefix> \
  --start 2026-11-25T21:00:00Z --end 2026-11-25T22:00:00Z \
  --families raw_process_conn_incr raw_process raw_process_file pidstat \
  --worker-id <operator-label> --profile <configured-profile> \
  --report-jsonl /path/outside/source-and-destination/report.jsonl
```

See the [package README](../../../Wintap-PyUtil/extras/raw-sensor-compact/README.md)
for all limit flags and local examples. No STS preflight or AssumeRole flow is used.
S3 credentials use the configured credential chain, with narrowly classified
credential-resolution fallback to an in-memory resolved secret. Permission denial
does not cause fallback.

<!-- GROUND_TRUTH: ../Wintap-PyUtil/extras/raw-sensor-compact/src/raw_sensor_compact/cli.py; ../Wintap-PyUtil/extras/raw-sensor-compact/src/raw_sensor_compact/s3_compaction.py; ../Wintap-PyUtil/extras/raw-sensor-compact/README.md -->

## Fixed-contract validation and resource semantics

### Compacted-only DBT build

From the PyUtil root, `make dbt-build-compacted` runs the full DBT build with
compacted-only input. `make dbt-test-compacted` runs its tests. These Make targets
force `WINTAP_DBT_INPUT_MODE=compacted`, including over conflicting environment or
Make command-line values; the DBT profile target remains `dev`. Configure the dataset,
DuckDB output and selected day/hour window as described in the PyUtil DBT README.
Set `WINTAP_DBT_COMPACTED_WINDOW_VALIDATED=true` only for an independently validated
complete window. Existing compacted directories and valid footers alone do not prove
completion; partial catch-up hours must not be included as complete inputs.

The default full build passes controlled local synthetic integration tests with
process/network/file/host/pidstat data and sparse families, including a raw-only
sentinel that must not appear in compacted results. A bounded live build over one
receipt-verified hour also passed: 54 models, 97 tests and two hooks, reading 15
compacted objects into isolated local DuckDB output. Full-history qualification is
not implied. The dedicated Make entry points and COPY diagnostics are accepted
for the documented tested scope.
<!-- GROUND_TRUTH: ../Wintap-PyUtil/Makefile; ../Wintap-PyUtil/wintap_dbt/README.md; ../Wintap-PyUtil/tests/test_compacted_inputs.py -->

### Writer validation

The v1 catalog defines 26 fixed ordered family schemas. Missing nullable source
fields become typed NULLs; unknown fields, incompatible types, invalid nesting and
partition/protocol conflicts fail. Day/hour and network protocol partition values
are physical VARCHAR output columns. The revised S3 path checks all input schemas,
physical annotations, partition/protocol values, metadata row counts, output schema/
footer contract identity and inventories. It omits per-file SDK footer GETs/HEADs,
auth probes and repeated full-payload/hash/non-NULL/variant scans. Reports explicitly
mark payload and variant checks `not_performed`; same-row-count value corruption
is not ruled out by production verification. The local writer retains its payload
aggregate/variant checks. Sources are re-listed before COPY; the operational launcher
also checks frozen source identity before writing a success receipt.
Independent bounded `EXCEPT ALL` comparisons are test/evidence oracles, not an
unbounded production sort.

Resource/report fields have limited scopes:

- `boto_s3_operations` counts boto3 SDK operations only. It excludes DuckDB
  `httpfs` HEAD/GET/PUT/multipart traffic and retries.
- `boto_footer_bytes` is zero in the revised S3 path (no SDK footer reads), not a
  measurement of DuckDB metadata traffic. `--max-footer-bytes` is a deprecated,
  unenforced compatibility argument. `source_object_bytes` is an inventory-size sum.
- Input object/byte limits are checked before COPY. Output object/file/stored-byte
  limits are checked after COPY; they are acceptance checks, not hard write caps.
- DuckDB interrupts and HTTP timeout/retry settings do not guarantee termination of
  an in-flight HTTP request or a hard process/network deadline. DuckDB memory and
  spill limits bound engine settings, not all process resources.
- Reports include per-task identity, stage, elapsed time and sanitized outcome. Keep
  reports and spills outside source/destination trees and follow local privacy policy.
- COPY failures retain the engine exception class and a bounded redacted reason
  in JSONL. This aids future diagnosis; it cannot reconstruct an earlier discarded
  exception or establish whether a partial object was written.
- `--metadata-concurrency` defaults to eight independent-cursor lanes, capped at 32,
  sharing a DuckDB instance/memory budget. Async I/O uses `min(max(16, threads*4),32)`
  threads and the automatic HTTP pool; read-ahead retains DuckDB's memory-aware
  default. Reports include phase timings and the reduced validation assurance.

`httpfs` is loaded first; installation is attempted only if loading fails. Review
the package README for the current complete explanation.

<!-- GROUND_TRUTH: ../Wintap-PyUtil/extras/raw-sensor-compact/src/raw_sensor_compact/s3_compaction.py; ../Wintap-PyUtil/extras/raw-sensor-compact/src/raw_sensor_compact/local_compaction.py; ../Wintap-PyUtil/extras/raw-sensor-compact/README.md -->

## Accepted test scope and performance status

Accepted direct-S3 fidelity covers representative process, TCP/UDP network,
process-file and pidstat hours with independent fixed-contract comparisons. It does
not certify all historical families, failure modes or hard network deadlines.

Local 64/128/256-MiB shard and reader tests were neutral on one approximately
96-MiB synthetic input; they did not measure many-small-file benefits. Retain the
128-MiB target and default row groups without a general performance claim.
One matched four-hour S3 trial took 298.583/161.804/80.291 seconds with 1/2/4 workers;
exact serial/parallel output multisets matched. This is bounded worker-scaling
evidence, not a downstream-reader or full-history benchmark. Accepted results and
audit references are in [[wiki/work/raw-sensor-compaction-revisited/verification]].

<!-- GROUND_TRUTH: ../Wintap-PyUtil/extras/raw-sensor-compact/README.md; ../Wintap-PyUtil/extras/raw-sensor-compact/src/raw_sensor_compact/cli.py; wiki/work/raw-sensor-compaction-revisited/verification.md -->

### Completed frozen catch-up and retention

The optimized canonical catch-up completed all 269 inventoried hours through
December 7 00 UTC exclusive. Final verification matched frozen source identities,
complete family receipts, live destination identities and reported row counts:
555,221 source files / 25.295 GB became 3,195 files / 8.184 GB, with matching
1,130,246,376 reported rows. This is reduced production assurance, not exact payload
comparison. Five partial hours were archived, cleared and successfully rebuilt;
their archive was deleted only after final verification. Raw data remains retained.

A twelve-worker continuation took 19m12s at approximately 324 files/s. Subsequent
four-worker qualification uses a smaller host and different input; do not interpret
unmatched rates as a regression. Preserve memory headroom when changing profiles.
<!-- GROUND_TRUTH: wiki/work/raw-sensor-compaction-revisited/verification.md §Accepted verification -->

The latest manual continuation is verified complete: **332 inventoried hours
through December 9 15 UTC exclusive**, 823,441 source files / 38.548 GB → 4,040 shards /
12.291 GB, with 1,662,353,827 reported rows matching. All receipts matched frozen source
and fresh destination identities; raw remains retained. The final 35-hour batch took
31m25s with four workers; the subsequent ten-hour manual round took 10m55s.
No full-payload equality or automatic scheduling is implied.
<!-- GROUND_TRUTH: wiki/work/raw-sensor-compaction-revisited/verification.md §Current disposition; §Accepted verification -->

## DBT reader and runtime removals

DBT explicitly selects raw or compacted mode. Compacted scans use flat hourly files,
the generated fixed catalog, and `hive_partitioning=false, union_by_name=false`;
network protocol is physical data. Compacted completeness is an operator assertion
plus selected-window contract preflight, not inferred from an empty family. See the
[DBT README](../../../Wintap-PyUtil/wintap_dbt/README.md) for setup and selected-window
commands. The greenfield PyUtil route has removed the prior entity/coordinator
runtime and associated DBT hooks/models/tests; Analytics application migrations to
DuckDB 2.x remain a separately inventoried follow-up and are not implied complete.

<!-- GROUND_TRUTH: ../Wintap-PyUtil/wintap_dbt/README.md; ../Wintap-PyUtil/wintap_dbt/macros/paths.sql; ../Wintap-PyUtil/wintap_dbt/macros/validate_source.sql; ../Wintap-PyUtil/extras/raw-sensor-compact/README.md -->

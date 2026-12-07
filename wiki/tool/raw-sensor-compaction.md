---
title: "Raw sensor fixed-hour compaction"
type: tool
confidence: high
grounded_by:
  - ../Wintap-PyUtil/extras/raw-sensor-compact/README.md
  - ../Wintap-PyUtil/extras/raw-sensor-compact/src/raw_sensor_compact/cli.py
  - ../Wintap-PyUtil/extras/raw-sensor-compact/src/raw_sensor_compact/contracts.py
  - ../Wintap-PyUtil/extras/raw-sensor-compact/src/raw_sensor_compact/local_compaction.py
  - ../Wintap-PyUtil/extras/raw-sensor-compact/src/raw_sensor_compact/s3_compaction.py
  - ../Wintap-PyUtil/wintap_dbt/README.md
  - ../Wintap-PyUtil/wintap_dbt/macros/paths.sql
policy: agent-editable
last_validated: 2026-12-06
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
source deletion, checkpointing and automatic retry are not part of this route.
Analytics retains this shared documentation and the feature evidence in
[[wiki/work/raw-sensor-compaction-revisited/implementation_plan]] and
[[wiki/work/raw-sensor-compaction-revisited/verification]].

<!-- GROUND_TRUTH: ../Wintap-PyUtil/extras/raw-sensor-compact/README.md; ../Wintap-PyUtil/extras/raw-sensor-compact/src/raw_sensor_compact/cli.py; ../Wintap-PyUtil/extras/raw-sensor-compact/src/raw_sensor_compact/contracts.py -->

## Layout, invocation and task boundaries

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

Parent acceptance for RC-03 is scoped to the tested direct fixed-hour S3 route:
bounded representative process, network (both TCP and UDP), process-file, and
pidstat fidelity with independent fixed-contract comparisons, plus earlier two-hour
pidstat independent workers and a selected compacted DBT network reader check. This
does not certify every family/history, every failure/resource combination, or a hard
network deadline. Detailed retained outputs and exact evidence are in the linked
verification record.

RC-05 local shard-size and reader comparisons use correctness gates and include all
writer validation. The local component is complete with neutral, scoped evidence;
the subsequent bounded EC2 1/2/4-worker S3 trial passed exact output comparisons. No speedup is
promised and no repeated runs are required until a favorable result. Measurements
are recorded in the feature verification. The 1.2-million-row synthetic local run
was neutral/inconclusive: median validated writer times were 1.263/1.241/1.236 s at
64/128/256 MiB, with output shard counts 2/1/1; the reader-mode timings were also
near-equal. DuckDB 2.0.0 default row groups matched explicit 122,880 rows, so no
override was added. Retain the 128 MiB target as an operational default, not a
performance claim. The benchmark used one approximately 96 MiB raw file; it does not
test many-small-file overhead or demonstrate the principal expected compaction
benefit. Treat that as an unmeasured follow-up, not a reason to repeat this bounded
benchmark. Earlier local-host S3 attempts had credential/timeout failures. The
subsequent human-operated EC2 trial completed the same 629-object, four-hour workload
in 298.583/161.804/80.291 seconds with 1/2/4 processes (3.72x serial speedup at four).
All three produced 16 shards and 1,074,201 rows; exact serial/parallel comparisons
passed. This is one bounded trial using the default shared credentials profile,
not a large-scale throughput, downstream reader-speed, or instance-role write
qualification. Temporary qualification data is subject to the subsequent authorized
cleanup recorded in verification. See verification for measured
resource settings, authentication repairs, and the harness timeout discrepancy.

<!-- GROUND_TRUTH: ../Wintap-PyUtil/extras/raw-sensor-compact/README.md; ../Wintap-PyUtil/extras/raw-sensor-compact/src/raw_sensor_compact/cli.py; wiki/work/raw-sensor-compaction-revisited/verification.md -->

### Completed frozen catch-up and retention

The optimized canonical catch-up completed all 269 inventoried hours through
December 7 00 UTC exclusive. Final verification matched frozen source identities,
complete family receipts, live destination identities and reported row counts:
555,221 source files / 25.295 GB became 3,195 files / 8.184 GB, with matching
1,130,246,376 reported rows. This is reduced production assurance, not exact payload
comparison. Five partial hours were archived, cleared and successfully rebuilt;
their archive was deleted only after final verification. Raw data remains retained.

Four/eight-worker disjoint tuning measured 116/213 files/s. A twelve-worker
continuation processed 373,356 files in 19m12s at 324 files/s, with 8.8% mean CPU
and 4.34 GB peak observed compactor RSS on a 32-vCPU host. These different workloads
are operational evidence rather than matched concurrency benchmarks. Future runs
should preserve memory headroom when changing instance size or worker count.
<!-- GROUND_TRUTH: wiki/work/raw-sensor-compaction-revisited/verification.md §Final untouched-hour continuation; §Optimized eight-worker result -->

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

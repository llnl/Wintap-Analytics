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

The v1 catalog defines 26 fixed ordered family schemas. Missing nullable source
fields become typed NULLs; unknown fields, incompatible types, invalid nesting and
partition/protocol conflicts fail. Day/hour and network protocol partition values
are physical VARCHAR output columns. Source/output validation checks schema, row and
payload aggregates, variants, metadata/footer identity and object inventories.
Independent bounded `EXCEPT ALL` comparisons are test/evidence oracles, not an
unbounded production sort.

Resource/report fields have limited scopes:

- `boto_s3_operations` counts boto3 SDK operations only. It excludes DuckDB
  `httpfs` HEAD/GET/PUT/multipart traffic and retries.
- `boto_footer_bytes` is bytes returned by boto3 ranged footer GETs, not all bytes
  transferred. `source_object_bytes` is an inventory-size sum, not transfer volume.
- Input object/byte limits are checked before COPY. Output object/file/stored-byte
  limits are checked after COPY; they are acceptance checks, not hard write caps.
- DuckDB interrupts and HTTP timeout/retry settings do not guarantee termination of
  an in-flight HTTP request or a hard process/network deadline. DuckDB memory and
  spill limits bound engine settings, not all process resources.
- Reports include per-task identity, stage, elapsed time and sanitized outcome. Keep
  reports and spills outside source/destination trees and follow local privacy policy.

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
the separate real-input 1/2/4-worker S3 scaling component is incomplete. No speedup is
promised and no repeated runs are required until a favorable result. Measurements
are recorded in the feature verification. The 1.2-million-row synthetic local run
was neutral/inconclusive: median validated writer times were 1.263/1.241/1.236 s at
64/128/256 MiB, with output shard counts 2/1/1; the reader-mode timings were also
near-equal. DuckDB 2.0.0 default row groups matched explicit 122,880 rows, so no
override was added. Retain the 128 MiB target as an operational default, not a
performance claim. The benchmark used one approximately 96 MiB raw file; it does not
test many-small-file overhead or demonstrate the principal expected compaction
benefit. Treat that as an unmeasured follow-up, not a reason to repeat this bounded
benchmark. The real-input S3 1/2/4 worker comparison is incomplete: 1- and
2-process attempts had credential/timeout failures, and no 4-worker run was made.
No scaling conclusion is supported; all written isolated outputs remain retained.

<!-- GROUND_TRUTH: ../Wintap-PyUtil/extras/raw-sensor-compact/README.md; ../Wintap-PyUtil/extras/raw-sensor-compact/src/raw_sensor_compact/cli.py; wiki/work/raw-sensor-compaction-revisited/verification.md -->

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

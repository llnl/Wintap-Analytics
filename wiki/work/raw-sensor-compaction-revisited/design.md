---
title: "Implementation Design, Round 1: Raw Sensor Compaction Re-visited"
type: concept
confidence: medium
grounded_by:
  - wiki/work/raw-sensor-compaction-revisited/brief.md
  - wiki/work/raw-sensor-compaction-revisited/schema-contract.md
  - wiki/work/raw-sensor-compaction-revisited/source-review.md
  - wiki/work/raw-sensor-compaction-revisited/verification.md
  - ../Wintap-PyUtil/extras/raw-sensor-compact/src/raw_sensor_compact/compaction.py
  - ../Wintap-PyUtil/extras/raw-sensor-compact/src/raw_sensor_compact/engine.py
  - ../Wintap-PyUtil/wintap_dbt/macros/relations.sql
policy: agent-editable
last_validated: 2026-12-06
repo_scope: Wintap-Analytics
implementation_area: data-pipeline
event_domain: cross-domain
audience: developer
status: draft
source_paths: wiki/work/raw-sensor-compaction-revisited; ../Wintap-PyUtil/extras/raw-sensor-compact
tags: [feature-work, design, raw_sensor, parquet, compaction, parallelism, schema]
---

# Implementation Design — Round 1

## Recommendation

**Closure update (current status):** the v1 schema design baseline is fixed in
[[wiki/work/raw-sensor-compaction-revisited/family-catalog-v1]], covering 26
source-defined routes and all 17 listed dataset families. Implementation proceeded
under user start/iterate authorization. Parent accepted the tested RC-01/02, RC-03
and RC-04 scopes as recorded in verification; this does not claim separate exact
human approval for every design detail or historical-data certification. Human
direction requires DuckDB 2.x for the compactor and downstream Python/DBT analytics;
the reproducible qualification pin is 2.0.0. The .NET sensor's DuckDB integration
is explicitly unchanged.

**One independent event-family/hour operation: discover → project to a fixed
family schema → write larger shards → validate.** Run separate invocations over
explicit disjoint UTC ranges for catch-up. Ship static schema definitions with
the executable; workers need neither an entity cache nor a schema service.

The human's additional requirement is a simple, uniform result per event family
that downstream readers can scan without `union_by_name`. The implementation
must do more than union whatever fields happen to occur in one hour: all hours,
protocols, source variants and workers in one output dataset must write the same
ordered, typed schema for that family.

This page began as an **implementation design and milestone record**, with source
and read-only dataset evidence. The following recommendation sections capture the
design-time proposal, not current authorization state. Subsequent implementation
proceeded under user start/iterate authorization; acceptance remains bounded to the
tested scopes recorded above and in verification.

## 1. Evidence driving the design

Read-only footer inspection of one completed hour found:

| Family | Source objects | Source bytes | Observed variant schemas |
| --- | ---: | ---: | --- |
| `raw_process` | 771 | 7,275,470 | 27-field process; 26-field stop; 39-field union |
| `raw_process_conn_incr` | 916 | 9,346,494 | 31-field TCP; 29-field UDP; 31-field union |
| `raw_host` | 37 | 229,415 | 20 fields in sampled files |
| `pidstat` | 158 | 6,905,650 | 26 fields in sampled files |
| `raw_process_file` | 463 | 13,487,106 | 14 fields in sampled files |

These are complete file listings for that hour and **sampled**, not exhaustive,
schema observations. Two additional hour samples found the same process/network
variant field/type signatures. No row payloads were read and no speedup measured.
See [[wiki/work/raw-sensor-compaction-revisited/verification]].

The live implementation independently unions schemas per leaf, writes TCP/UDP
separately, and validates against each leaf's observed union. It cannot guarantee
one schema across hours. Its 19 Python modules total 8,431 physical lines; entity,
authority, evidence, checkpoint and repair machinery account for much of the
surface. See [[wiki/work/raw-sensor-compaction-revisited/source-review]].
<!-- GROUND_TRUTH: ../Wintap-PyUtil/extras/raw-sensor-compact/src/raw_sensor_compact/engine.py §schema/copy_parquet/finish_leaf; ../Wintap-PyUtil/extras/raw-sensor-compact/src/raw_sensor_compact/compaction.py §process_hours -->

## 2. Input and output contract

### Task and ownership

- Work item: `(schema contract, output family, UTC upload hour)`.
- Worker assignment: explicit half-open UTC `[start,end)` ranges, preferably all
  enabled families for each assigned hour. Operators assign each hour once.
- A process handles its families/hours sequentially; DuckDB may parallelize the
  SQL inside a task. Start multiple isolated processes/VMs for catch-up.
- All workers receive the same immutable schema definitions and runtime build.
  They share S3, not a ledger, cursor, queue, host list, or local disk state.
- Any object under a destination family/hour means skip, including failed output.
  Check before source discovery and again before writing. Neither check is a lock.
- Tasks have no dependence on earlier hours, process ancestry, process lifetime
  completion, entity snapshots, or other workers' results.

### Proposed layout

```text
input:
  <raw-root>/raw_process/dayPK=YYYYMMDD/hourPK=HH/*.parquet
  <raw-root>/raw_process_conn_incr/dayPK=YYYYMMDD/hourPK=HH/protoPK=tcp/*.parquet
  <raw-root>/raw_process_conn_incr/dayPK=YYYYMMDD/hourPK=HH/protoPK=udp/*.parquet

output:
  <compacted-root>/raw_process/dayPK=YYYYMMDD/hourPK=HH/part-*.parquet
  <compacted-root>/raw_process_conn_incr/dayPK=YYYYMMDD/hourPK=HH/part-*.parquet
  <compacted-root>/<other-family>/dayPK=YYYYMMDD/hourPK=HH/part-*.parquet
```

**Recommend removing the network `protoPK` output directory level**, combining
TCP and UDP rows into common shards. Retain `protoPK` as a physical string column
derived from the input partition, and retain the original `Protocol` payload
unchanged. This lets existing protocol predicates remain expressible without
forcing two small output files. It changes protocol directory pruning into
column filtering; measure the effect rather than promising equivalent pruning.

An alternative is to keep protocol directories while writing the same wide schema
in each. That also satisfies no-union reads, but preserves a minimum of two shards
for a mixed network hour. The flatter layout was the greenfield recommendation and
was implemented under user start/iterate authorization; parent acceptance is scoped
to the network test evidence recorded in verification, not every historical hour.

Process/exit rows already share the input `raw_process` directory: the producer
maps `raw_processstop` there. Keep them as separate observations in the output,
identified by their original `ActivityType`; do not join Start and Stop or
construct one process-lifetime row. No observed `process_exit` source directory
needs to be invented or supported as a legacy alias.
<!-- GROUND_TRUTH: ../wintap/wintap/core/etl/load/RawSensorWriter.cs §MapEventType -->

## 3. Schema projection: one-time work at compaction

The detailed field proposal and evolution rules are in
[[wiki/work/raw-sensor-compaction-revisited/schema-contract]].

Define the contract from Wintap's producer models **and serializer/writer path**;
the API classes alone are not the emitted schema. Use footer inspection to check
recorded compatibility and historical variants. Supporting producers, including
Lintap's pidstat writer, supply their own definitions. This source-first approach
was confirmed by the human after round one.

1. Load the packaged contract: ordered names, types, nullable rules, recognized
   input variants, lossless conversion rules and derived partition columns.
2. List exactly the selected family/hour and inspect each input footer. Group
   explicit paths by physical schema signature and partition-derived values.
3. For each homogeneous group, build an explicit SELECT in target column order:
   source column with checked cast; `CAST(NULL AS target_type)` for a known absent
   column; or the validated input partition literal for a derived column.
4. Combine these equal-shaped projections with ordinary `UNION ALL` and stream
   into Parquet. `union_by_name` may be used internally while developing the raw
   input adapter, but is unnecessary in the proposed grouped projection and is
   prohibited on the certified compacted-reader path.
5. Validate every output shard against the fixed contract, not the observed
   source union. Missing variants do not remove columns.

Preserve row multiplicity and all supported source values. No deduplication,
aggregation, timestamp conversion, hostname normalization, command-line fallback,
ID rehashing, or endpoint inference. Missing fields become NULL, never invented
zero/empty-string defaults. Unknown columns or unsupported types fail before the
task writes output; do not silently discard them or widen a single worker's schema.

The static contract is deliberate shared **configuration**, not mutable shared
runtime state. One output root is provisioned for one immutable contract release;
mixed releases are unsupported. Put a contract ID/digest in output footer metadata
and the local run report. Metadata is an identity check, not a publication marker.
Workers do not negotiate schema by reading each other's output. An incompatible
schema update uses an explicitly new dataset root and reader selection, rather
than an automatic per-run generation or an ever-growing union of field sets.

## 4. Minimal execution algorithm

For each assigned hour and enabled family:

1. Validate roots/range/resource settings; skip any existing destination hour.
2. List bounded source files and retain key/size/ETag/modified identity. No source
   files means report empty and create no destination.
3. Inspect footers and compile the fixed projections. Check partition/payload
   agreement and reject unknown or incompatible schemas before writes.
4. Recheck source inventory and destination absence. Use explicit file lists, not
   broad globs that can admit arrivals after planning.
5. Execute DuckDB COPY of the projected relation directly into the fixed output
   hour, Zstandard compressed, with approximate shard target and ordinary row
   groups. Bound memory, spill, files and elapsed task time.
6. Reopen the returned shards. Check exact schema/footer contract, output inventory,
   total row count and per-column non-NULL counts, decoding the projected columns in the
   validation scan, rather than claiming footer-only COUNT proves readability.
   Local qualification rechecks complete source-hour membership and stable file
   identity at planning, pre-write and completion boundaries. Query work is grouped
   by exact physical footer schema and partition provenance; each group uses an
   explicit file list, so branch count follows schema signatures, not tiny-file
   count.
7. Recheck source identity; report success only when all checks pass. Local JSONL
   reports capture counts, schema identity, timing, sizes and failure stage, not
   telemetry rows. Reports are operational diagnostics, not a shared control plane.

Object identity rechecks assume immutable keys/quiescent completed upload hours;
ETags are not generally content hashes and are not atomic snapshots. Exact fixture
comparison below provides stronger test evidence. An hour changing during a task
fails with raw inputs retained and any partial output left for manual cleanup.
The local identity is path membership plus size, mtime, ctime, inode and mode;
same-size mutation with restored timestamps or filesystem identity reuse is not a
cryptographic snapshot guarantee.

Unknown event families fail explicit all-family planning, rather than quietly
claiming complete coverage. An explicit family selection can qualify a smaller
subset. The v1 catalog defines all 17 listed families plus nine source-only routes;
every enabled definition needs producer-backed projection qualification before
historical/runtime release acceptance. Synthetic local RC-01/02 write/readback
fixtures now cover all 26 catalog families; neither those fixtures nor the sampled
17-family footer cross-check establishes exhaustive historical compatibility.

## 5. Runtime and shard sizing

Recommend retaining Python + DuckDB + boto3 as the runtime. Pin PyUtil and the
compactor to DuckDB 2.0.0 for a reproducible first 2.x release; downstream Python
and DBT consumers must use the same 2.x baseline and be separately exercised.
The `dbt-duckdb` 1.9.6 adapter currently declares `duckdb>=1.0.0`; an import,
DBT parse and SQL execution smoke check are required because that broad metadata
constraint alone does not certify adapter compatibility. No 1.5.x reader is a
required acceptance target. Do not upgrade the .NET sensor integration in this
slice. No additional schema service, Arrow runtime dependency, or new scheduler is
needed.

- Initial experiment target: **128 MiB**, compared with 64 and 256 MiB.
- Tiny event/hour inputs produce one shard; never pad files or combine hours to
  reach the target. A large single input can split; remove the old unconditional
  single-input/single-output special case. Zero-row known input still emits a typed
  empty shard; entirely absent input creates nothing.
- Compare DuckDB's ordinary default row-group setting against **122,880 rows**
  explicitly; the prior writer forced 2,048-row groups for multifile inputs. Small
  row groups increase metadata overhead; selecting a new setting requires evidence.
- File size is approximate, with row-group/compression effects; no exact byte-size
  or universally smaller-output claim. Wide NULL columns compress well in principle
  but the live-size impact is not yet measured.
- Start with two DuckDB threads and a 1 GiB per-worker memory budget as experiment
  settings, then measure spill/storage throughput. Account for `workers × budget`.
  Apply caps per task so a long catch-up range does not exhaust a cumulative file
  allowance or one short whole-run timeout. SDK timeouts/retries remain bounded.

No internal worker pool is recommended in round one: separate invocations already
meet the isolation requirement and make resource use predictable.

## 6. Source retention versus deletion

| Choice | Benefit | Required complexity / implication |
| --- | --- | --- |
| Retain source | Smallest worker; replay/recovery retains original observations | Extra storage; consumers must explicitly select compacted coverage, not blindly read both copies |
| Optional validated deletion | Avoids duplicate raw/compacted coverage and removes small objects | Validation and closed-hour grace, identity recheck, exact source-scope deletion, per-key error handling, partial-deletion recovery |

**Human decision, 2026-12-05: retain raw sources for the first implementation and
qualification.** Optional deletion is deferred beyond this delivery. This narrows
the earlier optional-deletion scope for the revisit. Recommend compacted-only
consumption for certified windows; that PyUtil reader slice still needs explicit
scope confirmation. Retained originals and their compacted copies must not both
enter the same logical scan through the old raw+compacted UNION ALL reader.
<!-- HUMAN-REQUESTED: conversation 2026-12-05; see wiki/work/raw-sensor-compaction-revisited/interview.md. -->

For a separately approved later extension, deletion would be one final per-family/hour phase after complete schema,
row and source-identity validation. Network deletion covers both source protocol
leaves only after their combined output passes. Preserve the prior end-of-hour
grace (10 minutes default, minimum 5) unless explicitly changed. A failed delete
returns a failure status with valid output retained; rerunning skips output and
must not authorize deletion just because it exists. Reconciliation is an explicit
operator action, never a restart/resume/entity mechanism. Do not design a new
authority journal to support it.

## 7. Reader contract and downstream work

The no-union guarantee is **per family, across compacted files of one contract
release**, not across arbitrary raw files, multiple families, old compacted
outputs or mixed schema releases.

Example intended scan (synthetic path):

```sql
SELECT *
FROM read_parquet(
  '<compacted-root>/raw_process/dayPK=*/hourPK=*/*.parquet',
  union_by_name = false,
  hive_partitioning = false
);
```

Physical `dayPK`/`hourPK` columns make this result self-contained. Readers wanting
directory pruning can enable hive partitioning with explicit matching VARCHAR
hive types; qualify both modes on the pinned engines.

Current DBT macros scan raw and compacted roots together and explicitly enable
`union_by_name`; bronze network also filters `protoPK`. Simply changing the writer
does not simplify that live consumer or remove overlap. The separately authorized
PyUtil plan therefore needs a narrow **compacted-only input mode** using the fixed
schemas, no raw fallback, no entity preflight, and no union-by-name. Keep incomplete
hour coverage explicit; do not treat partial output existence as a completion
certificate. During initial use, the operator selects only validated hours and
keeps readers out of active writes as already agreed.

Recommended minimal selector: exactly one explicit input mode per DBT run,
`raw` or `compacted`, with compacted mode requiring a selected contract/root and
validated hour coverage. Retain ordinary raw-only analytics as a separate source
choice; remove the combined raw+compacted option from this greenfield route.
Compacted mode uses physical partition fields, hive disabled and name union false
in both scans and column discovery. Do not silently switch to raw for missing
compacted hours. An optional absent family can still use its known typed empty
model; missing expected hour coverage is not proof of zero source events.
<!-- GROUND_TRUTH: ../Wintap-PyUtil/wintap_dbt/macros/paths.sql §raw_event_input_paths; ../Wintap-PyUtil/wintap_dbt/macros/relations.sql §parquet_relation; ../Wintap-PyUtil/wintap_dbt/models/bronze/stg_raw_process_conn_incr.sql -->

Pidstat's virtual `filename` will identify compacted shards, not original objects.
Do not add high-cardinality per-row source filenames just to preserve that virtual
column. Existing filename-derived dashboard modes and protocol-specific directory
readers require follow-up review; the new layout is not claimed to be drop-in for
all Analytics tools. No Analytics application edit is part of this planning task.

## 8. Verification and benchmark proposal

**Correctness gates:**

- Every shard of a family has exactly the same ordered physical schema and footer
  contract identity across sparse/mixed hours, independent worker runs and restarts.
- Start-only, stop-only, mixed process and TCP-only, UDP-only, mixed network hours
  scan together using `union_by_name=false` on the pinned DuckDB 2.x runtime.
- Independent expected projections preserve values, NULLs and duplicates; compare
  both directions with `EXCEPT ALL` on bounded fixtures and isolated copies. Counts
  alone cannot detect balanced losses or same-count value substitutions.
- Per-variant counts cannot cancel across TCP/UDP or lifecycle categories. Use
  existing ActivityType and derived protocol values, including NULL categories.
- Unknown fields, case collisions, unsafe casts, changed inputs and corrupt output
  fail; existing/partial output skips without mutation. One large source can shard;
  small inputs compact to one file and empty typed inputs retain schema.
- Two and four isolated workers use disjoint ranges; output logical multisets and
  schemas match serial output (byte order and exact shard boundaries may differ).
- Production hot-path validation uses decoded source/output row and per-column
  non-NULL counts, exact ordered schema,
  footer metadata, output inventory and source-hour identity rechecks. Bidirectional
  `EXCEPT ALL` remains an independent bounded-fixture correctness oracle, not an
  unconditional writer operation; its full-data cost requires separate measurement.
- Local fixture code is not a production resource boundary. CLI/S3 RC-03 must bound
  input listing/page count, DuckDB memory and threads, spill, target/output files,
  elapsed task time, retries/timeouts and concurrent workers. RC-05 was intended to
  measure total validation cost, RSS/spill and throughput on isolated representative
  data.

**Performance experiment (original proposal; see MILESTONE 4 outcome in the plan and
verification for the bounded qualification actually run):**

1. Use an authorized isolated copy of at least 24 completed hours, plus a dense
   hour and a schema-diverse window; keep a frozen inventory for comparison.
2. Choose shard/row-group settings using one worker, then hold settings constant
   for 1/2/4-worker runs. Use fresh destinations and at least three repeated runs;
   separate cold/warm observations and include total validation time.
3. Record wall time, files/bytes/rows, shard distribution, peak RSS/spill and
   network/S3 request/byte metrics where available. Record global resources so
   independent scaling is not confused with free additional hardware.
4. Compare three downstream cases: many raw files with name union, identical new
   compacted files with name union, and those compacted files without name union.
   This separates file-count benefits from schema-resolution benefits. Measure
   bind/first-query and full scan/aggregation latency, not COUNT alone.
5. Require all correctness gates. Proposed performance acceptance: reduced file
   count on genuinely multifile small-shard inputs and lower median wall time for
   two-worker catch-up versus serial; report four-worker saturation. No numeric
   speedup is promised. Confirm gates after the baseline before freezing acceptance.

## 9. Implementation shape and removal

Prefer a small set of modules: CLI/config, S3/local storage discovery, static
family schemas/projection, and task execution/validation. Keep `compact`, read-only
`plan` and source-present `verify` as thin paths sharing the same engine. Do not
carry forward old command compatibility aliases or optional entity modes.

Remove entity reducers/store/authority, entity verifiers, checkpoint/metrics
publication, phase journals, completion certificates, coordinator/reader
reservations and automated repair machinery from the greenfield route. The
future removal plan must cover PyUtil's DBT/entity and Makefile dependencies,
not just delete `entities.py`; inventory is in
[[wiki/work/raw-sensor-compaction-revisited/source-review]]. Historical wiki
evidence remains historical, not a runtime compatibility layer.

## 10. Design-time review decisions (historical checklist)

This checklist records questions at design time. Implementation proceeded under
user start/iterate authorization and parent accepted bounded tested scopes; it does
not claim separate exact approval for each design detail. Current dispositions are
in the implementation plan and verification.

1. Approve flat network hourly output with physical `protoPK` (rather than keeping
   protocol directories with equal wide schemas).
2. Approve immutable packaged family schemas and one contract per output root;
   unknown fields block until a reviewed new contract is deployed.
3. **Resolved:** retain raw sources for the first implementation/qualification;
   optional deletion is deferred.
4. Confirm the future PyUtil scope includes the narrow compacted-only reader path
   and removal of entity/coordinator integration, including the observed legacy
   coordinator's hard-coded 1.5.6 guard, with no legacy support goal.
5. Review benchmark/gates. Producer-derived catalog and targeted 17-family footer
   checks are complete; synthetic physical output is qualified locally for all 26
   catalog routes. Historical compatibility is not certified. RC-03/04 tested scopes
   and RC-05 local timings are recorded; remote RC-05 scaling remains incomplete.
   This design-time checklist is not a current implementation-release gate.

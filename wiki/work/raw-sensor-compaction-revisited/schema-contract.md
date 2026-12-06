---
title: "Proposed Uniform Parquet Schema Contract: Raw Sensor Compaction"
type: schema
confidence: medium
grounded_by:
  - wiki/work/raw-sensor-compaction-revisited/verification.md
  - wiki/work/raw-sensor-compaction-revisited/family-catalog-v1.md
  - ../wintap/wintap/core/etl/model/ProcessObjectModel.cs
  - ../wintap/wintap/core/etl/model/ProcessData.cs
  - ../wintap/wintap/core/etl/model/ProcessConnIncrData.cs
  - ../wintap/wintap/core/etl/load/RawSensorWriter.cs
  - ../wintap/wintap/core/etl/load/ParquetWriter.cs
  - ../wintap/wintap/core/etl/model/SensorData.cs
  - ../wintap/wintap/core/etl/model/Host.cs
  - ../wintap/wintap/core/etl/model/MacpIpV4Record.cs
  - ../wintap/wintap/core/etl/extract/HostSerializer.cs
  - ../wintap/wintap/core/etl/extract/FileSerializer.cs
  - ../wintap/wintap/core/etl/extract/RegistrySerializer.cs
  - ../wintap/wintap/core/etl/extract/DefaultSerializer.cs
  - ../wintap/wintap/core/etl/extract/FocusChangeSerializer.cs
  - ../wintap/wintap/core/etl/extract/SELinuxSerializer.cs
  - ../wintap/wintap/core/etl/extract/TcpConnectionSerializer.cs
  - ../wintap/wintap/core/etl/extract/UdpPacketSerializer.cs
  - ../wintap/shared/WintapAPI/WintapMessage.cs
  - ../wintap/devtools/smoke_parquet.py
  - ../Lintap/pidstat-collector.py
  - ../Lintap/pidstat-go/schema.go
  - ../Wintap-PyUtil/wintap_dbt/models/bronze/stg_raw_process_conn_incr.sql
policy: agent-editable
last_validated: 2026-12-06
repo_scope: Wintap-Analytics
implementation_area: data-pipeline
event_domain: cross-domain
audience: developer
status: draft
source_paths: wiki/work/raw-sensor-compaction-revisited; ../wintap/wintap/core/etl/model
tags: [feature-work, schema, parquet, raw_sensor, compaction]
---

# Proposed Uniform Parquet Schema Contract

## Goal and status

Human requirement: each compacted event family must have a simple schema that
does not require downstream `UNION_BY_NAME`, including the combined TCP/UDP and
process/exit fields. This page supplies the core field definitions and invariants
for the **v1 design baseline**. The completed producer-derived catalog and exact
expansion rules are in [[wiki/work/raw-sensor-compaction-revisited/family-catalog-v1]]:
26 routes, including all 17 listed dataset families. This is a design freeze,
not an implemented or runtime-qualified schema release. See
[[wiki/work/raw-sensor-compaction-revisited/design]].

Input is recorded raw telemetry. Output is a derived **schema-aligned copy** of
those observations, not WintapAPI normalization, entity state or DBT aggregation.
No event observation is collapsed into another. Source sensors remain unchanged.

## Schema authority: producer first

Human direction (2026-12-05): use the Wintap project that produces the output to
define the contracts. Trace **model → serializer projection → Parquet writer →
raw_sensor routing**. Recorded footers cross-check deployed and historical
compatibility; observed sample unions do not define the supported field universe.
<!-- HUMAN-REQUESTED: conversation 2026-12-05. -->

Important source findings:

- `SensorData.ToDynamic()` reflects public properties, including inherited fields.
  Specialized serializers can then add or overwrite fields. TCP adds the two
  address-string columns after converting `ProcessConnIncrData`; UDP does not.
  The candidate process/network tables below remain consistent with this review.
- `WintapBase.ToDynamic()` stringifies enums. `DefaultSerializer.BuildFlatMessage`
  adds/overwrites `PidHash`, `ProcessName`, `PID`, `MessageType`, `ActivityType`,
  `EventTime`, `ComputerName`, `AgentId`, `ActivityId`, and `CorrelationId`.
  In particular, GenericMessage's model declares DateTime EventTime but the
  serializer overwrites it with the envelope's long EventTime. Do not define that
  output from the payload class alone.
- `ParquetWriter.DetermineSchemaFromExpando()` generally infers types from the
  first row's runtime values, using string for NULL. It explicitly pins optional
  process observation clocks to nullable long. Thus a declared nullable numeric
  model property alone does not guarantee a historical physical numeric column.
  Host's separate writer also infers runtime types with a string NULL fallback.
- `RawSensorWriter` copies the intermediate Parquet through DuckDB and routes
  families; it is not a comprehensive fixed-schema registry. Final physical
  timestamp annotations must be checked at that boundary.
<!-- GROUND_TRUTH: ../wintap/wintap/core/etl/model/SensorData.cs §ToDynamic; ../wintap/shared/WintapAPI/WintapMessage.cs §WintapBase/GenericMessageObject; ../wintap/wintap/core/etl/extract/DefaultSerializer.cs §BuildFlatMessage; ../wintap/wintap/core/etl/extract/TcpConnectionSerializer.cs §HandleSensorEvent; ../wintap/wintap/core/etl/extract/UdpPacketSerializer.cs §HandleSensorEvent; ../wintap/wintap/core/etl/load/ParquetWriter.cs §DetermineSchemaFromExpando; ../wintap/wintap/core/etl/extract/HostSerializer.cs §DetermineSchemaFromExpando; ../wintap/wintap/core/etl/load/RawSensorWriter.cs §WriteParquetWithDuckDB -->

For each enabled family, record exact projected names/types, inherited fields,
serializer overwrites, input variants and any physical/logical timestamp mapping.
Generate one reviewed target array from those definitions. A footer mismatch is a
compatibility question to resolve explicitly, not permission to auto-widen or
silently convert. No generic string-to-number exception is approved by this review.

### Producer coverage map

| Family / producer route | Primary definition | Contract implication |
| --- | --- | --- |
| `raw_process` | `ProcessStartData`, `ProcessTerminateData`, `SensorData`, Process/ProcessStop serializers | Combined start/refresh/stop contract below |
| `raw_process_conn_incr` | `ProcessConnIncrData`, TCP/UDP serializers | Include serializer-added fields; combined contract below |
| `raw_process_file` | `FileSerializer.HandleSensorEvent` | Explicit 14-field projection; API FileActivityObject is not the output schema |
| `raw_process_registry` | `RegistrySerializer.BuildFlatMessage` | Preserve `HostHame` spelling; 18 fields, including previous-data fields; EventTime is DateTime while FirstSeenMs/LastSeenMs are long |
| `raw_host` | `HostData` + `SensorData`, `HostSerializer` | 20 properties including RuntimeCapabilitiesJson; matches sampled field count |
| `raw_macip` | `MacIpV4Record` + `SensorData`, `HostSerializer` | 15 properties; own metadata writer path |
| UI/focus-change route | `UIData` + `FocusChangeSerializer` | Adds EventTime, ProcessName, PidHash, Hostname, MessageType, PID, AgentId; overwrites SessionId |
| Default-serializer routes | Matching WintapMessage payload + `WintapBase.ToDynamic` + `DefaultSerializer` | Enumerate each routed payload separately; do not substitute GenericData for all default events |
| SELinux AVC/transition/interaction routes | `SELinuxSerializer` | Explicit common projection and three different payload branches; source types available without waiting for samples |
| `raw_smoke_test` | `devtools/smoke_parquet.py` explicit DuckDB DDL | Separate diagnostic producer; 17 fields, including TIMESTAMPTZ and existing JSON text |
| `pidstat` | Lintap `pidstat-collector.py` export SQL; `pidstat-go/schema.go` | Separate supporting producer, 26 explicitly typed fields; microsecond timestamp without UTC adjustment |

Paths above are relative to Wintap's `wintap/core/etl/{model,extract}` unless
otherwise named. Completed route/prefix reconciliation is in
[[wiki/work/raw-sensor-compaction-revisited/family-catalog-v1]]. All 17 listed
prefixes now have source definitions and sampled-footer checks; runtime
qualification remains open.
<!-- SYNTHESIS: source map from the live producer files listed in grounded_by; no deployment-version inference. -->

`GenericData` in the ETL models is not the default serializer contract: the latter
reflects the payload whose property matches MessageType. The inspected
`Serializer.sendThrottleEvent` constructs GenericData but only logs it, with no
Save call in that method. Distinguish an extensible string Payload from dynamic
top-level columns; the existence of generic messages does not itself require
per-hour schema inference.
<!-- GROUND_TRUTH: ../wintap/wintap/core/etl/extract/DefaultSerializer.cs §BuildFlatMessage; ../wintap/wintap/core/etl/extract/Serializer.cs §sendThrottleEvent; ../wintap/shared/WintapAPI/WintapMessage.cs §GenericMessageObject -->

## One contract across hours

Package an ordered field/type definition per family with the compactor. All
workers use identical definitions. Output column order is fixed by the contract
array, never first-file order: sort exact payload names by case-sensitive code-point
order, then append dayPK/hourPK and network protoPK. The catalog freezes this
expansion rule and the complete field/type inputs for packaging.

- Preserve existing payload names and physical types where possible, including
  mixed case and timestamp precision; do not rename every family into a universal
  naming convention.
- All payload fields nullable. Missing known fields get typed NULLs even when an
  entire hour lacks the variant that normally emits them.
- Identical primitive types pass; signed integers may widen only to the fixed
  contract type. Do not infer per-hour numeric promotion or cast large integers
  through floating point. Reject narrower, fractional, overflow-prone, timezone-
  changing or string/numeric conversions without an explicit lossless rule.
- Preserve API-call uint32 as UINTEGER; signed/unsigned interchange is rejected.
  Present wrong-typed NULL columns are rejected rather than treated as absent.
  Timestamp units and UTC-adjustment flags are fixed per field by the catalog.
- Nested fields require matching explicit nested contracts; do not implicitly
  string-encode a new nested object or place unknown data in a catch-all JSON bag.
- New columns, incompatible types and ambiguous case-colliding names fail
  preflight. Reordered inputs are fine. Even a single-file input is projected.
- No automatic schema evolution during a worker run. Reviewed schema changes
  produce a new immutable contract release and a separately selected clean root;
  do not mix releases under one certified scan glob.
- Footer metadata records contract ID and digest; reports record the same. This
  is not a run manifest, lock, completion certificate or mutable schema service.

The initial contract must account for all selected source fields. Blocking an
unknown field preserves the input for review; silently dropping it would violate
the row/field-preservation goal. Historical datasets requiring additional fields
need a broader reviewed contract, not permissive per-hour widening.

## Candidate process schema: 39 payload columns

Observed process/start/refresh files have 27 fields; stop files have 26; 14 are
shared, giving a 39-column nullable union. The live producer maps `raw_processstop`
to the same `raw_process` family. `process_exit` in the human example is the
termination variant, not an observed additional directory.
<!-- GROUND_TRUTH: ../wintap/wintap/core/etl/load/RawSensorWriter.cs §MapEventType; ../wintap/wintap/core/etl/model/ProcessObjectModel.cs §ProcessStartData; ../wintap/wintap/core/etl/model/ProcessData.cs §ProcessTerminateData -->

| Origin in sampled variants | Type | Fields |
| --- | --- | --- |
| Shared | VARCHAR | `ActivityType`, `AgentId`, `Hostname`, `MessageType`, `ObservationClockDomain`, `ObservationRunId`, `ParentPidHash`, `PidHash`, `ProcessName` |
| Shared | INTEGER | `PID` |
| Shared | BIGINT | `EventTime`, `ObservationTimeFileTimeUtc`, `ObservationTimeMonotonicNanoseconds`, `ReceiveTime` |
| Process variant | VARCHAR | `CommandLine`, `CommandLineCaptureStatus`, `CommandLineSource`, `ExecutablePathSource`, `ExecutionObservationKind`, `FileMd5`, `FileSha2`, `ProcessPath`, `ProcessStartSource`, `UniqueProcessKey`, `UserName` |
| Process variant | INTEGER | `ParentPid` |
| Process variant | BIGINT | `StartTime` |
| Stop variant | VARCHAR | `ExitCodeCaptureStatus` |
| Stop variant | INTEGER | `CPUUtilization`, `HardFaultCount`, `TokenElevationType` |
| Stop variant | BIGINT | `CPUCycleCount`, `CommitCharge`, `CommitPeak`, `ExitCode`, `ReadOperationCount`, `ReadTransferKiloBytes`, `WriteOperationCount`, `WriteTransferKiloBytes` |

Output additionally includes physical `dayPK` and `hourPK` VARCHAR columns:
**41 columns** for this candidate. Start-only hours still contain nullable exit
fields; stop-only hours still contain nullable start fields. Keep ActivityType,
observation clocks and EventTime unchanged. Do not fill StartTime on a stop by
looking up earlier events, or fill missing parents through a process cache.

## Candidate network schema: 31 payload columns

The sampled TCP schema has 31 fields, UDP 29. The two additional TCP fields are
`SourceIpAddressString` and `DestinationIpAddressString`; all shared sampled types
agree. UDP's missing address-string fields become typed NULL, not synthesized IP
values. `InitialSeq` already exists in the sampled UDP schema; preserve it rather
than assuming it is TCP-only and erasing it.

| Type | Fields |
| --- | --- |
| VARCHAR | `ActivityType`, `AgentId`, `ConnId`, `DestinationIpAddressString`, `Hostname`, `IncrType`, `IpEvent`, `LocalIpPrivateGateway`, `MessageType`, `PidHash`, `ProcessName`, `Protocol`, `RemoteIpPrivateGateway`, `SourceIpAddressString` |
| INTEGER | `DestinationPort`, `EventCount`, `InitialSeq`, `LocalPort`, `PID`, `PacketSize`, `RemotePort`, `SourcePort` |
| BIGINT | `EventTime`, `FirstSeenMs`, `LastSeenMs`, `LocalIpAddr`, `MaxPacketSize`, `MinPacketSize`, `PacketSizeSquared`, `ReceiveTime`, `RemoteIpAddr` |

Add physical `dayPK`, `hourPK`, and `protoPK`, all VARCHAR: **34 columns** for
this candidate. One output family/hour contains both protocols, optionally across
multiple size-based shards. Preserve `Protocol` and all endpoint/direction fields
as emitted; no ConnId recalculation or conversion between directed and local/remote
orientation. Validate known Protocol values against the input partition using a
case-insensitive comparison without modifying the original string. Conflicts or
unrecognized partition values fail; a missing/NULL payload Protocol stays NULL,
while `protoPK` continues to carry explicit partition provenance.

## Derived partition fields

Recommend physical `dayPK='YYYYMMDD'`, `hourPK='HH'`, and network
`protoPK='tcp'|'udp'`. These come from the **upload partition**, never an event-time
filter or reconstruction. This preserves late historical observations in their
selected upload hour.

Input reads disable automatic hive injection so payload and partition values can
be checked separately. The sampled files contain no physical partition columns.
For future inputs containing reserved names, accept only values demonstrably
equivalent to the partition; reject NULL/conflicting values rather than silently
overwrite meaningful payload data. Representing these derived fields as canonical
strings is an explicit contract rule, not a generic payload casting policy.

Physical columns permit flat explicit-file reads with hive disabled. Hive-enabled
reads must pin partition types to VARCHAR to avoid reader-dependent integer
inference/leading-zero changes. Test both read modes with the reproducible DuckDB
2.0.0 baseline. Earlier 1.5.6 checks are historical only, not an acceptance gate.

## Other families

The same principle applies separately to each family: a registered fixed schema,
not a giant cross-event table. Producer definitions establish field coverage;
sampled schemas cross-check it but do not qualify every sensor/OS/version. The
closure pass adds one footer sample for each of all 17 listed families and fully
enumerates default/specialized routes in
[[wiki/work/raw-sensor-compaction-revisited/family-catalog-v1]]. Nine additional
source-defined routes remain unsampled in this dataset; synthetic implementation
fixtures and physical-output tests are described below, but do not qualify those
routes across producer versions.

### File projection: 14 payload fields

| Proposed type | Fields |
| --- | --- |
| VARCHAR | `ActivityType`, `ProcessName`, `AgentId`, `PidHash`, `Hostname`, `File_Path`, `File_Hash`, `MessageType` |
| INTEGER | `BytesRequested`, `EventCount`, `PID` |
| BIGINT | `FirstSeen`, `LastSeen`, `EventTime` |

Add dayPK/hourPK for 16 output fields. File EventTime is emitted in Unix seconds;
FirstSeen/LastSeen originate as FILETIME values. Preserve the numbers and their
separate meanings; compaction does not unify timestamp units or reconstruct the
individual events already aggregated by the producer.
<!-- GROUND_TRUTH: ../wintap/wintap/core/etl/extract/FileSerializer.cs §HandleSensorEvent; ../wintap/wintap/core/etl/extract/Serializer.cs §GetUnixNowTime -->

### Pidstat projection: 26 payload fields

| Proposed type | Fields |
| --- | --- |
| TIMESTAMP (microseconds, without time zone) | `time` |
| INTEGER | `uid`, `pid`, `cpu_core`, `iodelay_ticks` |
| BIGINT | `vsz_kb`, `rss_kb`, `pid_ns_inode` |
| FLOAT (32-bit) | `usr_percent`, `system_percent`, `guest_percent`, `wait_percent`, `cpu_percent`, `minflt_per_sec`, `majflt_per_sec`, `mem_percent`, `kb_read_per_sec`, `kb_write_per_sec`, `kb_cancelled_write_per_sec`, `context_switch_per_sec`, `nonvoluntary_context_switch_per_sec` |
| VARCHAR | `command`, `hostname`, `cgroup_path`, `container_runtime`, `container_id` |

Add dayPK/hourPK for 28 output fields. Python export SQL defines these casts; the
Go compatibility schema explicitly retains microseconds with isAdjustedToUTC=false.
This establishes source intent, not proof of which writer version made a sample.
<!-- GROUND_TRUTH: ../Lintap/pidstat-collector.py §Parquet export COPY SELECT; ../Lintap/pidstat-go/schema.go §fieldOrder/pythonSchema -->

Pidstat's sampled `time` is `timestamp[us]`, CPU values are float32 and counters
include int32/int64. Preserve these types; do not silently collapse earlier
timestamp encodings into this one. Any historical alternative needs its own
reviewed conversion or an unsupported-input error.

## Required schema tests

- Process Start-only, Stop-only and mixed hours written by independent workers
  have exactly the same 41-column schema in this candidate.
- TCP-only, UDP-only and mixed hours have exactly the same 34-column schema.
- Default compacted read (and explicit `union_by_name=false`) succeeds regardless
  of which hour/shard is first, without missing columns or silent value loss.
- Missing variants generate typed NULLs; counts, duplicates, large integers and
  timestamp precision survive an independent expected-projection `EXCEPT ALL`
  comparison. Test source NULL separately from absent source fields.
- RC-01/02 maintains a separate static test oracle transcribed from this reviewed
  producer catalog. It compares exact field names/types/order/nullability/partition
  tail for all 26 routes and exercises per-family populated values, a missing field,
  explicit NULLs, timestamp epochs, uint32 maximum, exact text payloads, and physical
  OPTIONAL/primitive/timestamp annotations. These are synthetic fixture results,
  not historical producer or deployment certification. `EXCEPT ALL` is used for
  bounded test fixtures only; production performs decoded row and per-column
  non-NULL count/schema/footer/inventory checks pending separately measured
  validation alternatives.
- Unknown fields, incompatible types, contract changes, physical partition
  conflicts and duplicate/case-colliding fields fail before publication.
- Equal row counts with a deliberately changed value are caught by fixture
  equivalence tests; COUNT alone is not the fidelity oracle.
- Other registered families meet the same cross-hour schema rule before their
  output is advertised as certified. No union-free guarantee for a mixed raw and
  compacted glob.

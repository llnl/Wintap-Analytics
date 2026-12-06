---
title: "Raw Sensor Compaction v1: Producer-Derived Family Catalog"
type: schema
confidence: medium
grounded_by:
  - wiki/work/raw-sensor-compaction-revisited/schema-contract.md
  - wiki/work/raw-sensor-compaction-revisited/verification.md
  - ../wintap/shared/WintapAPI/WintapMessage.cs
  - ../wintap/wintap/core/etl/model/SensorData.cs
  - ../wintap/wintap/core/etl/model/Host.cs
  - ../wintap/wintap/core/etl/model/MacpIpV4Record.cs
  - ../wintap/wintap/core/etl/extract/DefaultSerializer.cs
  - ../wintap/wintap/core/etl/extract/FocusChangeSerializer.cs
  - ../wintap/wintap/core/etl/extract/RegistrySerializer.cs
  - ../wintap/wintap/core/etl/extract/SELinuxSerializer.cs
  - ../wintap/wintap/core/etl/esper/default.epl
  - ../wintap/wintap/core/etl/esper/selinux.epl
  - ../wintap/wintap/core/etl/load/ParquetWriter.cs
  - ../wintap/wintap/core/etl/load/Merge.cs
  - ../wintap/wintap/core/etl/load/RawSensorWriter.cs
  - ../wintap/devtools/smoke_parquet.py
  - ../Lintap/pidstat-collector.py
  - ../Lintap/pidstat-go/schema.go
policy: agent-editable
last_validated: 2026-12-06
repo_scope: cross-repo
implementation_area: data-pipeline
event_domain: cross-domain
audience: developer
status: draft
source_paths: ../wintap/shared/WintapAPI; ../wintap/wintap/core/etl; ../Lintap; wiki/work/raw-sensor-compaction-revisited
tags: [feature-work, raw_sensor, compaction, schema, producer-contract]
---

# Producer-Derived Family Catalog — v1 Design Baseline

## Disposition and exact expansion

This freezes a **v1 design baseline**, not a qualified executable schema release.
The catalog covers 26 source-defined routes: all 17 families listed in the inspected
dataset and nine additional routes absent from that listing. Source definitions
lead; footer samples check recorded compatibility. A future implementation must
qualify every enabled definition before advertising certified output. Wintap owns
sensor/diagnostic producers, Lintap owns pidstat, Analytics owns this planning
record, and the eventual compactor belongs in PyUtil.

Normative expansion for the planned contract:

1. Expand each family's field groups below (or its explicitly referenced table).
   Add common groups only where specified. Fields are exact, case-sensitive names.
2. Sort payload names by ascending ASCII/Unicode code-point order, case-sensitive;
   these names are all ASCII. This rule determines an exact array, independent of
   table order, locale, input order or which variant is present.
3. Append `dayPK VARCHAR`, then `hourPK VARCHAR`; append `protoPK VARCHAR` only
   for `raw_process_conn_incr`. They represent input partition provenance.
4. All payload fields are nullable. Derived partition fields have no NULL values;
   encode them as OPTIONAL as well so every output writer uses one nullability rule.
5. No fields beyond this expansion and no per-hour inference. Missing known payload
   fields become typed NULL. Duplicates and present values remain unchanged.

Type legend: **S** = VARCHAR (UTF8), **I** = INTEGER (signed 32-bit), **L** = BIGINT
(signed 64-bit), **U** = UINTEGER (unsigned 32-bit), **B** = BOOLEAN, **F** = FLOAT
(32-bit), **T** = TIMESTAMP (INT64 microseconds, isAdjustedToUTC=false), **TZ** =
TIMESTAMPTZ (INT64 microseconds, isAdjustedToUTC=true). Preserve signed/unsigned
logical annotations, timestamp units and timezone-adjustment flags. Exact encodings
and reader compatibility are RC-01/02 qualification obligations.

The future packaged release must materialize these expansions as explicit arrays.
Proposed ID: `raw-sensor-compaction-v1`. Compute SHA-256 over UTF-8 compact JSON
with fixed structure `{"contract_id":...,"families":[{"name":...,"columns":...}]}`;
columns is an array of triples `[name,type,true]`, in expanded order. Use family
names sorted by the same rule and types spelled as above's SQL names. The
boolean denotes nullable. No whitespace, terminal newline or Unicode escaping;
include every catalog family, even if a run selects fewer. Store the resulting ID
and digest in footer metadata and reports. Do not invent a digest before packaging.
Contract behavior, type mappings and layout must be versioned with these arrays;
a changed contract needs a new ID/root even if its field digest would be unchanged.

## Four previously enumerated families

The field tables in [[wiki/work/raw-sensor-compaction-revisited/schema-contract]]
are normative inputs to the expansion rule above, not sample-dependent unions:

| Family | Payload count | Total count | Definition |
| --- | ---: | ---: | --- |
| `raw_process` | 39 | 41 | Candidate process table: complete start/refresh/stop field set |
| `raw_process_conn_incr` | 31 | 34 | Candidate network table: complete TCP/UDP field set |
| `raw_process_file` | 14 | 16 | File projection table |
| `pidstat` | 26 | 28 | Pidstat projection table; FLOAT means 32-bit, time is T |

## Metadata and specialized projections

### Common SensorData group H (6 fields)

- S: `MessageType`, `Hostname`, `ActivityType`
- L: `EventTime`, `ReceiveTime`
- I: `PID`

Only host and MAC/IP tables here add H. Default, registry, focus and SELinux
projections do **not** implicitly inherit it.
<!-- GROUND_TRUTH: ../wintap/wintap/core/etl/model/SensorData.cs §public properties/ToDynamic -->

| Family | Common | Additional fields by type | Payload / total |
| --- | --- | --- | --- |
| `raw_host` | H | S: `AgentId`, `Arch`, `Domain`, `DomainRole`, `OS`, `OSVersion`, `WintapVersion`, `ETLVersion`, `Collectors`, `RuntimeCapabilitiesJson`; I: `ProcessorCount`; L: `ProcessorSpeed`, `LastBoot`; B: `HasBattery` | 20 / 22 |
| `raw_macip` | H | S: `Hash`, `PrivateGateway`, `Mac`, `Interface`, `Status`, `Flags`, `AgentId`; L: `IpAddr`; I: `MTU` | 15 / 17 |
| `raw_focuschange` | none | S: `ProcessName`, `PidHash`, `Hostname`, `MessageType`, `AgentId`; I: `SessionId`, `DisplayTimeMS`, `OldProcessId`, `PID`; L: `EventTime` | 10 / 12 |
| `raw_process_registry` | none | S: `AgentId`, `ActivityType`, `ProcessName`, `Reg_Data`, `Reg_DataType`, `Reg_PreviousData`, `Reg_PreviousDataType`, `PidHash`, `HostHame`, `Reg_Path`, `Reg_Value`, `Reg_Id_Hash`, `MessageType`; I: `EventCount`, `PID`; L: `FirstSeenMs`, `LastSeenMs`; T: `EventTime` | 18 / 20 |

`HostHame` is the emitted registry name; do not fix spelling during compaction.
Likewise preserve original casing of field names and payload values. Registry
EventTime's DateTime producer becomes T in the sampled final raw_sensor file;
this does not make FirstSeenMs/LastSeenMs timestamp-typed columns.
<!-- GROUND_TRUTH: ../wintap/wintap/core/etl/model/Host.cs; ../wintap/wintap/core/etl/model/MacpIpV4Record.cs; ../wintap/wintap/core/etl/extract/FocusChangeSerializer.cs §HandleSensorEvent; ../wintap/wintap/core/etl/extract/RegistrySerializer.cs §BuildFlatMessage; wiki/work/raw-sensor-compaction-revisited/verification.md §Family-catalog closure -->

## Default serializer routes

### Common envelope group D (10 fields)

- S: `PidHash`, `ProcessName`, `MessageType`, `ActivityType`, `ComputerName`,
  `AgentId`, `ActivityId`, `CorrelationId`
- I: `PID`
- L: `EventTime`

Each row below adds D exactly once. A payload property overridden by the serializer
is already represented in D and is omitted from the additional-field column.
There is no implicit ReceiveTime, Hostname or ProcessPath. Enum values become
strings before writing. EventTime is the envelope long, including GenericMessage.
<!-- GROUND_TRUTH: ../wintap/wintap/core/etl/extract/DefaultSerializer.cs §BuildFlatMessage; ../wintap/shared/WintapAPI/WintapMessage.cs §WintapBase.ToDynamic -->

| Family | Payload class | Additional fields by type | Payload / total | Footer sampled? |
| --- | --- | --- | --- | --- |
| `raw_apicall` | ApiCallData | S: `ProviderName`, `TargetProcessName`, `LinkSourceName`, `LinkTargetName`, `DesiredAccessString`; I: `TargetPid`, `ThreadId`; U: `DesiredAccess`, `ReturnCode`, `TargetThreatId`; L: `NotifyRoutineAddress` | 21 / 23 | yes |
| `raw_cputrigger` | MicrosoftWindowsCpuTriggerData | S: `EventName`, `UserName`, `AppName`, `AppPath`, `AppDescription`; T: `Timestamp`; I: `AppCpuPercentage`, `TotalCpuPercentage`, `TotalCpuPercentageAllCores`, `TotalCpuPercentageOneCore`, `AppCpuPercentageOneCore`; B: `OnBatteryPower`, `UserBusy` | 23 / 25 | yes |
| `raw_eventlogevent` | EventlogEventObject | S: `LogName`, `LogSource`, `EventMessage`; I: `EventId` | 14 / 16 | yes |
| `raw_imageload` | ImageLoadObject | S: `FileName`, `DefaultBase`, `ImageBase`, `MD5`; L: `BuildTime`; I: `ImageChecksum`, `ImageSize` | 17 / 19 | yes |
| `raw_sessionchange` | SessionChangeObject | S: `UserName`, `Description` | 12 / 14 | yes |
| `raw_wmi` | WmiActivityObject | I: `ClientProcessId`, `CreatedProcessId`, `OperationId`, `ResultCode`; S: `CommandLine`, `Operation`, `User`; B: `IsLocal` | 18 / 20 | yes |
| `raw_windowsshell` | WindowsShellData | S: `CommandText`; I: `SessionId` | 12 / 14 | yes |
| `raw_powershell` | PowerShellData | S: `ProviderGuid`, `ScriptBlockText`, `ScriptBlockId`, `Path`; I: `EventId`, `Version`, `ThreadId`, `MessageNumber`, `MessageTotal` | 19 / 21 | yes |
| `raw_thread` | ThreadStartObject | I: `SourcePid`, `TargetPid`, `TargetParentPid`, `SourceParentPid`; S: `SourceName`, `TargetName` | 16 / 18 | no |
| `raw_genericmessage` | GenericMessageObject | S: `ProviderId`, `ProviderName`, `EventName`, `Payload`; I: `TargetProcessId` | 15 / 17 | no |
| `raw_grouppolicy` | MicrosoftWindowsGroupPolicyData | S: `FormattedMessage` | 11 / 13 | no |
| `raw_memorymap` | MemoryMapData | S: `Description`, `BaseAddress`, `AllocationBaseAddress`, `AllocationProtect`, `PageProtect`, `PageType`; L: `RegionSize`; B: `MZHeaderPresent` | 18 / 20 | no |
| `raw_sysdig` | SysdigEventData | I: `evt_cpu`, `evt_num`, `thread_tid`; L: `evt_outputtime`; S: `evt_dir`, `evt_info`, `evt_type`, `proc_name` | 18 / 20 | no |
| `raw_wintapalert` | WintapAlertData | S: `AlertName`, `AlertDescription` | 12 / 14 | no |

Route derivation: default.epl selects the non-specialized MessageType; the serializer
uses that matching payload property, ParquetWriter names the intermediate file by
lowercase MessageType, and Merge prefixes `raw_` before RawSensorWriter mapping.
These tables summarize live definitions rather than copying source code.
<!-- GROUND_TRUTH: ../wintap/shared/WintapAPI/WintapMessage.cs §payload classes/envelope properties; ../wintap/wintap/core/etl/esper/default.epl; ../wintap/wintap/core/etl/load/ParquetWriter.cs §Batch.SensorData; ../wintap/wintap/core/etl/load/Merge.cs §Start; ../wintap/wintap/core/etl/load/RawSensorWriter.cs §MapEventType -->

`ProcessPartial` has an enum value but no matching payload property in this source;
it cannot be declared a supported default route from that enum alone. Unreferenced
payload classes such as AppUsageMetric, ProcessMetricObject, MemInfoWSData,
MemoryEventData and MicrosoftWindowsBitLockerAPIData likewise do not establish
routes. Unknown observed families fail planning until explicitly defined; do not
invent compatibility aliases from class names.

## SELinux projections (source-defined, no sample in this dataset)

Common group Sx (11 fields): S `MessageType`, `PidHash`, `ProcessName`, `AgentId`,
`Hostname`; I `PID`, `EventCount`, `PolicyEpoch`; L `FirstSeen`, `LastSeen`, `EventTime`.

| Family | Common | Additional fields by type | Payload / total |
| --- | --- | --- | --- |
| `raw_selinuxavc` | Sx | S: `SContext`, `TContext`, `TClass`, `RequestedPerms`, `DeniedPerms`; L: `RequestedMask`, `DeniedMask`, `AuditedMask`; I: `Result`; B: `Enforcing` | 21 / 23 |
| `raw_selinuxtransition` | Sx | L: `OldSid`, `NewSid`; S: `OldContext`, `NewContext`, `ExeFile` | 16 / 18 |
| `raw_selinuxinteraction` | Sx | L: `SSid`, `TSid`, `RequestedMask`; S: `SContext`, `TContext`, `TClass`, `Permission`; B: `Novel` | 19 / 21 |

These are separate families, not a single giant SELinux union. The serializer emits
FirstSeen/LastSeen longs and Unix-second EventTime; EPL already aggregates some
observations, and compaction preserves those emitted rows and EventCount values.
<!-- GROUND_TRUTH: ../wintap/wintap/core/etl/extract/SELinuxSerializer.cs §HandleSensorEvent; ../wintap/wintap/core/etl/esper/selinux.epl; ../wintap/wintap/core/etl/load/Merge.cs §multi-type serializer handling -->

## Diagnostic smoke evidence

`raw_smoke_test` has no common group: **17 payload / 19 total** fields.

- I: `schema_version`, `manifest_version`, `revision`, `exit_code`
- S: `run_id`, `test_name`, `hostname`, `host_id`, `boot_id`, `phase`, `outcome`,
  `manifest_json`, `manifest_sha256`
- TZ: `started_at_utc`, `completed_at_utc`, `published_at_utc`
- B: `stimulus_only`

This is diagnostic evidence, not a sensor event stream. Preserve its existing JSON
text verbatim; no parsing/re-serialization or fragment assembly. The explicit
producer DDL and sampled final footer agree on UTC-adjusted microseconds.
<!-- GROUND_TRUTH: ../wintap/devtools/smoke_parquet.py §publish; wiki/work/raw-sensor-compaction-revisited/verification.md §Family-catalog closure -->

## Physical-type exception decisions for v1

| Case | v1 rule | Rationale / evidence |
| --- | --- | --- |
| API uint fields | Preserve UINTEGER; reject signed/unsigned substitution | uint/uint? producer definitions and sampled uint32 footer agree; include 0 and maximum uint32 in later fixtures |
| Registry EventTime, CPU Timestamp, pidstat time | T; do not attach a timezone | All sampled final footers are INT64 microseconds with UTC adjustment false; a producer's UTC intent is not permission to change stored logical type |
| Smoke timestamps | TZ; preserve instant and microseconds | Explicit DDL and final footer use UTC adjustment true |
| Runtime NULL made numeric property a VARCHAR column | Reject, even if believed to contain only NULL | Avoid a content-dependent coercion exception; a sampled numeric schema does not prove this drift absent historically |
| Missing known numeric column | Typed numeric NULL | Distinct from a present column with the wrong physical type |
| Signed integer width drift | Only lossless widening to that field's fixed signed target | No floats, unsigned reinterpretation, parse-to-number or narrowing |
| Millisecond/nanosecond/INT96 timestamp alternative | Unsupported v1 input; reject | Fixed unit/annotation contract avoids silent precision loss or changed interpretation |
| Unknown or case-colliding field | Reject before writes | Never discard source information or make worker-specific schema changes |

This closes the design choices without claiming universal historical compatibility.
An unsupported hour remains raw and is reported for review. A future exception
requires explicit evidence, tests and a new contract decision; there is no runtime
schema negotiation or mutable shared registry.

## Required implementation evidence

- Enumerate all 26 expanded schemas and compare the implemented arrays against this
  catalog, including field count, exact case, type, nullability and partition tail.
- RC-01/02 adds a separate static test oracle transcribed from this catalog's
  producer tables and compares all 26 exact expansions. Per-family synthetic
  populated/missing/explicit-NULL projections compare against expected values;
  output footers assert OPTIONAL repetition, primitive signed/unsigned/float/string
  annotations and T/TZ microsecond/timezone annotations. These fixtures qualify the
  implementation against the reviewed catalog, not every historical producer
  build or deployment dataset.
- For every enabled family, create independently specified sparse/populated fixtures,
  decode output fields, compare projected values and duplicates, and read multiple
  hours with name union disabled on the reproducible DuckDB 2.0.0 baseline.
- Explicit tests for uint32 above signed max; nonzero microseconds; T versus TZ;
  present wrong-typed NULL versus absent field; enum text and exact script/JSON text.
- Process and network fixtures cover both variants separately and together. Nine
  source-only routes need producer-path fixtures before enablement certification.
- Strict rejection must occur before publication; failed writes retain raw and
  require manual destination cleanup. Sampled schemas alone do not satisfy these gates.

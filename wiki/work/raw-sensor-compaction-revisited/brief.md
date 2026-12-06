---
title: "Feature Brief: Raw Sensor Compaction Re-visited"
type: concept
confidence: medium
grounded_by:
  - wiki/work/raw-sensor-compaction-revisited/interview.md
  - wiki/work/raw-sensor-file-aggregation/brief.md
  - wiki/decision/raw-sensor-compaction-fixed-hours-and-manual-cleanup.md
policy: agent-editable
last_validated: 2026-12-06
repo_scope: Wintap-Analytics
implementation_area: data-pipeline
event_domain: cross-domain
audience: mixed
status: draft
source_paths: wiki/work/raw-sensor-compaction-revisited/brief.md
tags: [feature-work, raw_sensor, parquet, compaction]
---

# Feature Brief: Raw Sensor Compaction Re-visited

## Problem

The earlier raw-sensor compaction workflow established a file-only path from
`raw_sensor` to a sibling `compacted` dataset, but its implementation/evidence
grew beyond the desired minimal model. The feature is being restarted as a
greenfield design: consolidate small Parquet objects into fewer, larger hourly
shards, with a simple execution model that can scale catch-up across isolated
workers. Entity-cache/process-context functionality is not part of the goal.

The earlier implementation lives in Wintap-PyUtil. Wintap-Analytics is the
planning/evidence host for this branch; no executable changes are authorized in
this feature phase.

## Goals

- Project each event family into a fixed, simple physical schema across all
  compacted hours and workers, so subsequent processing does not require
  `union_by_name`. Include all TCP/UDP fields in one network structure and all
  process/start/exit fields in one process structure, with typed NULLs for absent
  variant fields. Preserve observations, not process-lifetime joins.
- Define the smallest useful file-only compaction design and make implementation
  and operational complexity reduction explicit goals.
- Consume existing `raw_sensor` files only and produce larger Parquet shards
  within the existing hourly destination boundary, subject to design review.
- Support catch-up through isolated workers that share S3 but not local state;
  operators provide explicit, non-overlapping UTC hour ranges.
- Preserve the accepted fixed-hour output, skip-existing, row-preserving merge,
  and manual-cleanup behavior unless design identifies a human-approved change.
- Retain raw source files in the first implementation and qualification, as
  explicitly selected after the design comparison; defer optional deletion.
- Define schemas from producer models, serializers and writers, using recorded
  Parquet samples as compatibility checks.
- Define correctness, scale/resource, and performance acceptance for independent
  hour processing.
- Produce a later implementation handoff for Wintap-PyUtil, requiring separate
  code authorization before sibling-repository edits.

## Non-Goals

- Implementing code in this Wintap-Analytics branch or in any sibling repository.
- Entity cache, process/entity context, ancestry projection, or compatibility and
  migration support for those components; they are removed from this greenfield
  scope.
- Reading `compacted` as a source or recursively compacting prior outputs.
- Concurrent writes to the same destination hour, a distributed lock, scheduler,
  or central work coordinator unless separately approved.
- Changing sensor producers, upload partition semantics, or raw input files.
  Compacted physical schemas are intentionally harmonized under the new goal.
  Downstream reader/removal changes are proposed for a later authorized PyUtil
  slice, not implemented in this planning phase.
- Changing the hourly time partition boundary without an explicit decision.
- Production migration, source deletion or S3 writes in this planning phase.
  Bounded read-only schema inspection is human-authorized for design evidence.

## User-Facing Behavior

- An operator can divide a catch-up period into explicit disjoint UTC hour
  ranges and launch isolated compactor workers against the shared S3 dataset.
- Each hour is owned by at most one worker. A worker reads `raw_sensor` source
  partitions and writes the corresponding fixed hourly output under `compacted`.
- Existing destination hours are skipped according to the accepted contract.
  A failed/partial hour can remain visible and requires exact manual cleanup
  before retry; object presence is not completion evidence.
- Successful output preserves rows, fields and duplicate multiplicity through
  fixed-schema projection. Families remain separate; the round-one proposal
  combines TCP/UDP in common hourly shards, retaining protocol as a column.
  This proposed protocol-layout change needs review against the prior ADR.
- Source files are retained in the first implementation and qualification.
  Optional source deletion is deferred beyond this delivery.

## Acceptance Criteria

1. The design identifies a minimal file-only architecture and explicitly removes
   entity-cache/context code paths and dependencies from the proposed greenfield
   implementation.
2. The design defines a larger-hourly-shard policy and how its configurable or
   default target will be selected from representative data.
3. Independent isolated workers can process explicitly disjoint UTC hour ranges
   into a shared S3 destination without shared local state or same-hour writers.
4. The design states how operators form/verify non-overlapping assignments and
   clearly documents that existence-based skip is not a distributed lock.
5. Per-hour correctness gates cover source/output row counts, schema compatibility,
   preserved fields/partition keys, and failure/manual-retry behavior.
6. The design defines a repeatable benchmark comparing serial and parallel
   catch-up, recording input/output file counts and bytes, rows, elapsed time,
   shard distribution, and resource use; the human confirms which measures gate
   acceptance.
7. The design compares retain-source and optional validated deletion complexity,
   risk, and operational benefit, then records the chosen first-delivery scope.
8. This branch changes only Wintap-Analytics wiki artifacts. Any implementation
    handoff names Wintap-PyUtil as the target and explicitly requires separate
    authorization before code changes.
9. All shards of a family within a contract release have the same physical column
   names/order/types, including sparse hours missing an entire source variant.
   Start-only/Stop-only and TCP-only/UDP-only hours scan together without
   `union_by_name`; no worker infers its own output schema.
10. A proposed compacted-only reader path and explicit schema-evolution rule
    identify how downstream users obtain the no-union benefit. It is not claimed
    for the existing mixed raw+compacted scanner. Fixture comparisons prove
    projected value/NULL/duplicate preservation, not just matching row counts.

## Affected Areas

- Wintap-Analytics: feature brief, references, design, implementation plan,
  handoff, verification scaffold, index, and operation log.
- Future, separately authorized Wintap-PyUtil implementation: standalone
  compactor and proposed compacted-only reader/entity-removal integration. Reader
  changes are an explicit design recommendation requiring scope confirmation.
- Shared S3: read-only input footer/listing inspection for this design; writes
  and isolated-copy implementation qualification require later authorization.

## References

- [[wiki/work/raw-sensor-compaction-revisited/family-catalog-v1]] — completed v1
  schema design baseline; synthetic physical-output qualification is recorded in
  verification. Parent accepted RC-01/02 tested local scope; no historical producer
  compatibility is implied.

- [[wiki/work/raw-sensor-compaction-revisited/interview]]
- [[wiki/work/raw-sensor-compaction-revisited/references]]
- [[wiki/work/raw-sensor-compaction-revisited/design]]
- [[wiki/work/raw-sensor-compaction-revisited/schema-contract]]
- [[wiki/work/raw-sensor-compaction-revisited/source-review]]
- [[wiki/work/raw-sensor-file-aggregation/brief]]
- [[wiki/work/raw-sensor-file-aggregation/implementation_plan]]
- [[wiki/decision/raw-sensor-compaction-fixed-hours-and-manual-cleanup]]

## Open Questions

- Approve flat network output with physical `protoPK`, or keep protocol
  directories while enforcing the same wide schema in every leaf?
- Confirm one immutable packaged schema contract per output root, unknown-field
  rejection, and a separately selected root for incompatible evolution?
- Approve the future compacted-only DBT reader and entity/coordinator removal
  slice needed to realize the simplified downstream path?
- What shard-size target/policy balances reduced object counts with scan
  parallelism and bounded memory/runtime?
- Is a future bounded worker pool warranted, or are independent invocations with
  explicit ranges the simpler complete solution?
- What benchmark scale and measured speedup are required; is speedup a gate or a
  diagnostic after correctness passes?
- What operator-facing range validation or preflight is sufficient without a
  coordinator or distributed lock?
- Which prior compactor behaviors/tests are still necessary, and which can be
  deleted rather than carried forward?

## Test Plan

- Review the prior implementation and evidence to identify essential contracts
  versus complexity that can be removed.
- Design deterministic local fixtures for schema union, duplicate preservation,
  partition separation, output sizing, and partial failure/manual cleanup.
- Define isolated S3-copy tests for independent workers on disjoint hour ranges,
  including source inventory stability and output validation.
- Compare serial and parallel runs against identical isolated copied input,
  checking row/schema equivalence and recording wall time/resources. Separately
  compare raw with name union, compacted with name union, and compacted without
  name union to distinguish file-count and schema-binding benefits.
- Validate source retention on isolated copies only after an
  explicit implementation authorization.

## Done When

- Human-approved design resolves the open decisions needed for a minimal
  implementation, including deletion and parallel/performance acceptance.
- Implementation plan and Wintap-PyUtil handoff are ready, with sibling-repo
  implementation clearly gated on separate authorization.
- No executable code or sibling-repo files have been changed in this feature
  branch.

---
title: "Dev Handoff: Raw Sensor Compaction Re-visited"
type: concept
confidence: speculative
grounded_by:
  - wiki/work/raw-sensor-compaction-revisited/brief.md
  - wiki/work/raw-sensor-compaction-revisited/design.md
  - wiki/work/raw-sensor-compaction-revisited/implementation_plan.md
policy: agent-editable
last_validated: 2026-12-06
repo_scope: Wintap-Analytics
implementation_area: analytics
event_domain: none
audience: developer
status: draft
source_paths: wiki/work/raw-sensor-compaction-revisited/dev_handoff.md
tags: [feature-work, handoff, raw_sensor, parquet, compaction]
---

# Dev Handoff: Raw Sensor Compaction Re-visited

## Closeout

Frozen catch-up and five-hour recovery are complete, with 269 verified hour receipts;
raw data is explicitly retained. Compacted-only DBT passed full local tests and a
bounded real-hour build. Human authorizes cleanup of temporary qualification data and
committing reviewed compactor/consumer changes plus documentation. Operational evidence
and receipt state stay in S3. Later-cutoff compaction is a follow-up, not covered by
the frozen completion claim. Authorization history below documents the completed work.

## Active throughput revision — 2026-12-06

### Parallel DBT implementation authorization

The human requests a second Luna worker to implement and test a DBT target for
processing compacted data, prioritizing compacted-only support. Build on the existing
reader implementation and qualify usable target/configuration plus actual DBT model
execution, not just parsing. No mixed raw/compacted scan or silent raw fallback.
Functional bronze/silver/gold qualification is in scope; downstream-query performance
benchmarking remains outside this slice. DuckDB remains pinned to 2.0.0.

The DBT worker owns DBT project, relevant Python runner/config, reusable tests and
main package documentation. The diagnostic worker retains compactor source/test/docs
ownership; parent owns shared wiki and operational integration. Report milestones and
exact commands/results for parent review before commit. Controlled complete local
fixtures first; partial canonical hours must not be presumed complete. Live checks,
if needed, use bounded completed input windows and isolated local derived output.
<!-- HUMAN-REQUESTED: current conversation, second Luna worker; compacted-only first. -->

The human subsequently authorizes using already completed compacted data for live
DBT qualification. Start with one completed canonical hour after checking its success
receipt and destination inventory against the frozen source/contract. Read only the
selected S3 inputs; build full DBT output into isolated local DuckDB storage, keeping
operational configuration/logs outside Git. Report aggregate results without dataset
identifiers. Repair concrete DBT incompatibilities with focused regressions and parent
review before expanding the window. No canonical input/output mutation is required.

The human authorizes immediate PyUtil S3 parallelism improvements and removal of
expensive, redundant Python pre-work and production validation. The retained raw
dataset is considered stable; runtime failure and inspectable partial output are
acceptable tradeoffs for throughput. This supersedes the earlier requirement to
repeat every source/payload check during each production merge, but does not change
the fixed-schema, value/NULL/multiplicity, hourly-boundary or raw-retention contract.

Luna owns PyUtil implementation, meaningful regression tests and package docs;
the parent reviews milestones and owns operational harness integration and shared
wiki evidence. Priorities are bounded parallel metadata work, eliminating redundant
SDK footer/HEAD/auth probes, reducing repeated payload scans, and using DuckDB 2.0
asynchronous I/O effectively. Record actual phase timings and reduced validation
assurance explicitly. Exact multiset comparisons remain bounded qualification tools.
Operation-specific scripts/configs/results stay outside Git and are published in S3.
The running old-version catch-up is separate from the implementation work; inspect
its completion receipts and partial output before resuming affected hours.
<!-- HUMAN-REQUESTED: current conversation, immediate S3 parallelism and validation-cost reduction. -->

## Active worker authorization — 2026-12-05

The human authorized the Luna worker to start implementation and report milestones
to the parent for iterative review. This supersedes the preparatory authorization
gate below. PyUtil branch `feature/raw-sensor-compaction-revisited` was created
from its open workflow branch `feature/implement-sensor-fixes-and-cleanup-test-code`
at `11828104deea7d74690fb58d9262506d714e1bd4`; the worktree was clean at creation.
Select that branch after rechecking current worktree state.

Use the recommended design baseline: fixed immutable family contracts, flat combined
network hourly shards with physical protoPK, retained raw sources, explicit raw-only
or compacted-only consumer selection, and complete entity/coordinator removal.
Begin RC-01/02 locally; parent reviews results and directs subsequent slices.
Subsequent human direction sets **DuckDB 2.0+ for the compactor and downstream
analytics**; the sensor's .NET integration remains on its existing version.
Use a concrete reproducible 2.x pin and verify PyUtil/DBT dependency compatibility.
The original 1.5.6 downstream qualification target below is superseded; its prior
probe results remain historical evidence. Other downstream repository upgrades
must be identified for follow-up within their own source-change scope.
Report changed files, commands/results, failures, unresolved decisions and next
milestone. Benchmark settings/gates were provisional at dispatch; implementation and
RC-05 outcomes are now recorded in the plan/verification. Local timings are neutral
scoped evidence, while remote scaling remains incomplete and was not retried.
The human subsequently authorized a temporary S3 prefix for real test writes.
Use a unique, initially absent prefix in the configured bucket, separate from
canonical raw and compacted roots, with isolated input/output roots and bounded
test scope. Preserve original objects and report remaining test artifacts.
This resolves the isolated test-destination authorization gate. No original
raw-source deletion, deployment, commit or push is authorized by this dispatch.
<!-- HUMAN-REQUESTED: conversation 2026-12-05, start worker with milestone feedback and iteration. -->

## Copy/Paste Prompt

The following is the original preparatory prompt; its startup gate is superseded
by the active worker authorization above. At preparation time:
this handoff did **not** authorize code changes. Before
implementation, the human must explicitly authorize a separate code-development
task in the Wintap-PyUtil repository and create/select its branch.

```text
Do not begin implementation until I explicitly authorize code changes in
Wintap-PyUtil and identify the target branch.

When authorized, switch to code-development mode for the greenfield raw-sensor
file-compaction revisit. Read applicable repository instructions (the PyUtil root
had no AGENTS.md during round-one inspection) and these Analytics artifacts first:

- wiki/work/raw-sensor-compaction-revisited/brief.md
- wiki/work/raw-sensor-compaction-revisited/references.md
- wiki/work/raw-sensor-compaction-revisited/design.md
- wiki/work/raw-sensor-compaction-revisited/schema-contract.md
- wiki/work/raw-sensor-compaction-revisited/family-catalog-v1.md
- wiki/work/raw-sensor-compaction-revisited/source-review.md
- wiki/work/raw-sensor-compaction-revisited/implementation_plan.md
- wiki/work/raw-sensor-compaction-revisited/verification.md

Also read the accepted contract and prior evidence identified in references.md.
The goal is a minimal file-only compactor: raw_sensor inputs, larger hourly
compacted shards, and isolated workers assigned explicit disjoint UTC ranges.
Remove entity-cache/process-context functionality entirely; do not preserve
legacy compatibility for it. Preserve the accepted fixed-hour, skip-existing,
manual-cleanup and row-preserving contract unless the human explicitly changes
it. Retain raw files throughout first implementation/qualification; source deletion
is deferred. The subsequently authorized implementation and parent-tested-scope
acceptance are recorded in the plan/verification; do not infer broader performance
acceptance than the bounded evidence.
Do not edit Wintap-Analytics source/application code or any other
sibling repository.

The added schema goal requires fixed physical schemas across hours/workers:
typed NULLs for absent process/stop and TCP/UDP fields, with downstream
union_by_name disabled. Read the round-one schema contract and source-removal
review. Derive contracts from producer models, serializers and writers; cross-check
recorded Parquet compatibility. Flat network output, immutable schema releases and
a compacted-only DBT reader/removal slice were design proposals; subsequent
implementation proceeded under user start/iterate authorization and parent accepted
tested RC-03/04 scope. This is not universal historical-data or deployment
certification. Follow the milestone dispositions in the plan and verification.

The v1 design baseline defines 26 routes, including all 17 listed dataset families.
Expand the catalog to explicit arrays with exact names, types, nullable fields,
case-sensitive payload order and partition tail. Preserve uint32 and T/TZ logical
types; reject present wrong-typed NULL columns and unsupported timestamp encodings.
Qualify every enabled family. Source-only definitions are not execution evidence.
RC-06 is deferred, not part of first delivery.

After implementation, update this feature's verification and implementation plan,
append the Analytics wiki log entry (in the authorized Analytics checkout), and
report exact repository/branch/file scope and test results.
```

## Handoff Summary

**Round-one design available:** [[wiki/work/raw-sensor-compaction-revisited/design]],
[[wiki/work/raw-sensor-compaction-revisited/schema-contract]] and
[[wiki/work/raw-sensor-compaction-revisited/source-review]]. Current source and
bounded live footer inspection are complete; implementation is not started.

This feature is deliberately restarting the compactor as greenfield work rather
than extending the prior subsystem. The only intended execution is row-preserving
Parquet file consolidation from existing `raw_sensor` partitions into larger
hourly shards under `compacted`. Catch-up may use isolated workers sharing S3,
with manually assigned non-overlapping UTC ranges and one writer per destination
hour. The old entity cache/context proposal is out of scope and should be removed,
not migrated. Raw-source retention is approved for first delivery; deletion is
deferred. Shard sizing and performance gates still require design resolution.

## Primary Sources For The Dev Agent

- Current PyUtil compactor source paths listed in
  [[wiki/work/raw-sensor-compaction-revisited/references]]. Read-only until
  implementation is separately authorized.
- [[wiki/decision/raw-sensor-compaction-fixed-hours-and-manual-cleanup]] —
  accepted fixed-hour/skip/manual-cleanup baseline.
- [[wiki/work/raw-sensor-file-aggregation/implementation_plan]] and
  [[wiki/work/raw-sensor-file-aggregation/verification]] — prior implementation
  behavior and historical evidence, not a mandate to retain its complexity.
- This feature's human-approved design and implementation plan, once resolved.

## Recommended First Implementation Slice

After authorization and design closure, start with a minimal local-only engine
slice that reads explicitly selected raw hourly input, projects fixed family schemas,
writes larger hourly shards, validates counts/schema, and demonstrates independent
disjoint hour ranges. Keep S3 and source deletion out of the first slice until
local behavior and failure semantics pass.

### Ready-to-execute sequence after authorization

1. Confirm PyUtil branch and final layout/versioning/reader scope from design §10.
   Recommended baseline: flat combined network shards, one immutable contract/root,
   explicit raw-only or compacted-only DBT selection, complete entity/coordinator
   removal and retained raw sources. Benchmark gates are still to be confirmed.
2. RC-01: implement all catalog arrays and digest construction, then pure projection
   rules with independent expected schemas and type-boundary fixtures.
3. RC-02: local family/hour pipeline and Parquet readback on both pinned engines;
   fixture equivalence uses values, NULLs and duplicates, not counts alone.
4. RC-03/04: isolated-copy S3 and disjoint-worker checks; implement compacted-only
   scans/discovery, DBT hook removal and every caller in source-review's checklist.
5. RC-05/07: matched benchmark, simplify deployment/docs, report actual code reduction
   and canonical wiki promotion. No source deletion or legacy entity fallback.

SQL-side UINTEGER/TIMESTAMP/TIMESTAMPTZ probes passed on 1.5.6 and 2.0.0. The isolated
2.0.0 environment lacks pytz for Python datetime fetch; keep data in SQL unless that
path is separately qualified. No new dependency is justified by the schema probe.
Neither engine has passed the new contract's Parquet write/readback tests yet.

## Non-Goals For This Slice

- Any Analytics application/source-code change.
- Entity cache or process-context output, compatibility, or migration.
- Compacted-as-input behavior, coarser-than-hour time partitions, same-hour
  concurrent writers, a central coordinator, production data mutation, or
  unapproved source deletion.

## Testing Expectations

- Synthetic local Parquet fixtures first; deterministic row/schema/partition
  assertions and explicit partial-output recovery checks.
- Disjoint UTC worker ranges cover a catch-up interval exactly once.
- Isolated S3 copies only for later qualification; matched serial/parallel
  measurements record corpus, object/byte/row counts, shard sizes, duration, and
  resource use.
- Tests and benchmarks must not modify original live `raw_sensor` data.

## Closeout Instructions

- Update `wiki/work/raw-sensor-compaction-revisited/verification.md` with exact
  commands, outcomes, and limitations.
- Update `implementation_plan.md` done checklist.
- Append a concise entry to `wiki/log.md` after authorized Analytics changes.
- Promote durable behavior into canonical wiki pages only after qualification.
- Report any sibling-repo changes separately; no such changes are authorized by
  this Analytics-only planning branch.

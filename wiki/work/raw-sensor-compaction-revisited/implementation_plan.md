---
title: "Implementation Plan: Raw Sensor Compaction Re-visited"
type: concept
confidence: medium
grounded_by:
  - wiki/work/raw-sensor-compaction-revisited/brief.md
  - wiki/work/raw-sensor-compaction-revisited/design.md
  - wiki/work/raw-sensor-compaction-revisited/schema-contract.md
  - wiki/work/raw-sensor-compaction-revisited/source-review.md
policy: agent-editable
last_validated: 2026-12-06
repo_scope: Wintap-Analytics
implementation_area: data-pipeline
event_domain: cross-domain
audience: developer
status: draft
source_paths: wiki/work/raw-sensor-compaction-revisited
tags: [feature-work, implementation-plan, raw_sensor, parquet, compaction]
---

# Implementation Plan — Round 1

**Current phase:** frozen catch-up complete (269/269 hours), raw retained; partial
recovery complete, compacted-only DBT real-hour qualification passed. Reviewed
COPY diagnostics and DBT entry points are committed in PyUtil `22631c5`. Later
hours remain a separate follow-up. The milestone narrative below is historical.

MILESTONE 4 / bounded RC-05 performance qualification and RC-07
closeout accepted by parent review on 2026-12-06. Subsequent human-operated EC2
testing completed bounded remote RC-05 scaling; see verification for single-trial
results and limits. Parent accepted RC-03 for its tested
scope: direct fixed-hour S3 writer,
bounded representative process/network/file/pidstat fidelity, and earlier two-hour
pidstat independent-worker evidence. This is not universal family/history certification
or a hard network deadline. Subsequent human authorization permits removal of
temporary qualification artifacts; see the final cleanup verification. The active runtime
baseline is DuckDB 2.0.0 for compactor and downstream Python/DBT use; .NET sensor
DuckDB remains unchanged. Analytics applications are read-only inventories here.

## Active throughput follow-up

### Parallel compacted-only DBT follow-up

- [x] Human authorizes a second Luna worker for compacted-only target implementation
  and functional testing alongside ongoing compaction work.
- [x] Inspect existing input-mode/profile/runner path and establish usable DBT target.
- [x] Implement compacted-only invocation; no downstream model changes needed for tested fixtures.
- [x] Execute meaningful DBT integration coverage over complete compacted fixtures,
  including sparse families, process lifecycle, network protocol, file and pidstat data.
- [x] Parent review, documented invocation, verification and durable wiki promotion
  for local synthetic scope, followed by the bounded real-hour qualification below.
- [x] Human authorizes bounded qualification using already completed compacted data.
- [x] Verify one real hour's receipt/inventory and run full compacted-only DBT build
  into isolated local output; inspect model/test outcomes and aggregate results.
  December 4, 05 UTC: 54 models, 97 tests and two hooks succeeded; parent verified
  run-results statuses. No canonical S3 writes or further code changes required.

- [x] Human authorizes stable-source throughput tradeoffs: remove redundant
  production preflight/validation work, accepting runtime/partial failure.
- [x] Dispatch Luna to revise the PyUtil S3 path with parent milestone review.
- [x] Implement bounded metadata parallelism, reduce redundant requests/scans,
  and report phase timings and the actual validation policy.
- [x] Verify fixed contracts, value/NULL/duplicate preservation, and failure/no-overwrite
  behavior using focused regressions; review changed operational report semantics.
- [x] Prepare updated human-operated harness and time bounds, inspect previous
  attempt reports, and measure four/eight-worker throughput on the existing host.
- [x] Finish untouched twelve-worker catch-up: 133 initial successes plus all 112
  continuation hours complete; 264 of 269 frozen hours now have completion receipts.
- [x] Rebuild five partial hours; verify all 269 frozen hours and delete the temporary
  partial-output archive under explicit human authorization. Raw sources retained.
- [ ] Inventory and process later-cutoff arrivals as a separate follow-up.

Parent accepts revision `f82b8ce7871e0affc9803574d80f850dae157466` for its
78-test compactor / 283-test repository scope plus 17-family live source schema/
projection compatibility. Eight metadata lanes, separate bounded async I/O,
removed SDK per-file footer/HEAD/auth probes and production payload/variant scans.
Remote full-hour performance and frozen catch-up are now complete. See verification for repairs
and explicit reduced assurance; old local-writer checks remain stronger.

The completed baseline below is historical qualification, not performance acceptance
of this revision. Source retention and canonical hourly destinations remain approved.

## Completed baseline design work

- [x] Branch and confirmed initial interview scope (planning checkpoint; subsequent
  implementation authorization and milestone acceptance are recorded below).
- [x] Read current CLI, task engine, schema/writer, inventory/config/storage and
  consumer paths; record [[wiki/work/raw-sensor-compaction-revisited/source-review]].
- [x] Inspect bounded S3 inventories and sampled footers without payload reads;
  record [[wiki/work/raw-sensor-compaction-revisited/verification]].
- [x] Draft fixed cross-hour schema contract and process/network field proposals.
- [x] Propose flat network hourly output, independent worker task flow, runtime
  sizing experiments, deletion comparison and benchmark/acceptance gates.
- [x] Initial implementation proceeded under user start/iterate authorization. This
  does not claim a separate recorded approval for each design choice; subsequent
  tested-scope acceptance is recorded by milestone below.
- [x] Human selects source retention for first implementation/qualification;
  deletion deferred, producer source takes priority for schema definition.
- [x] Trace producer schema authority and document initial route map, serializer
  overrides, and source-derived file/pidstat field tables.
- [x] Complete 26-route producer catalog, cross-check all 17 listed family footers,
  and freeze field/type/order expansion as the v1 design baseline in
  [[wiki/work/raw-sensor-compaction-revisited/family-catalog-v1]].
- [x] Resolve unsigned/timestamp/wrong-typed-NULL rules and enumerate concrete
  downstream DBT/configuration removal dependencies.
- [x] Human directs Python compactor/downstream analytics to DuckDB 2.0+ and
  approves a reproducible 2.0.0 pin; preserve the .NET sensor dependency version.
- [x] Package ordered arrays/digest and execute synthetic local projection/write/readback
  fixtures for all 26 catalog families; historical producer compatibility remains
  outside these fixture tests.
- [x] Align PyUtil main/compactor dependency declarations and uv locks to DuckDB
  2.0.0; qualify DBT adapter import/registration, project parse and synthetic SQL
  execution. .NET sensor dependencies remain unchanged.
- [x] MILESTONE 2 removed the legacy coordination route/package and made DBT
  execution direct; post-removal PyUtil and standalone suites pass locally.

## Implementation slices

| ID | Deliverable | Meaningful verification |
| --- | --- | --- |
| RC-01 | Package 26 catalog definitions as explicit immutable arrays/digest; pure projection builder; explicit source variants and partition rules | Independent static schema oracle transcribed from reviewed producer tables; exact names/types/order/nullability/count/partition tail; per-family populated and missing/NULL expected projections; physical optional/type/timestamp annotations; process/stop and TCP/UDP; uint32 max, T/TZ microseconds, wrong-typed NULL, integer precision and case failures |
| RC-02 | Minimal local family/hour pipeline; skip-existing, approximate ZSTD shards, source identity and output schema/readback validation | Single/multifile, dense/sparse/empty hours; large single input splits; nested rejection; add/remove/modify inventory mutations at planning/pre-write/post-write; exact-schema/provenance list grouping; failure leaves raw unchanged; manual cleanup/retry; cross-hour reads with union disabled |
| RC-03 | S3 transport and direct fixed-hour writer; isolated process invocations with disjoint ranges | ACCEPTED FOR TESTED SCOPE by parent: bounded representative process/network/file/pidstat fidelity with independent fixed-contract comparison, canonical TCP/UDP route, selected DBT network reader check, and earlier two-hour independent pidstat workers. Not universal family/history certification or hard network deadline. SDK counters exclude DuckDB httpfs traffic; output caps are post-COPY checks. Preserve all isolated artifacts. |
| RC-04 | Greenfield compacted-only consumer and entity/coordinator removal, including removal/migration of the legacy 1.5.6 coordination runtime guard | Parent accepted the tested local reader/removal scope on DuckDB 2.0.0. This is not exhaustive DBT model qualification or historical producer certification. |
| RC-05 | Shard/row-group benchmark and 1/2/4-worker catch-up experiment | Local sizing/reader component complete: synthetic correctness pilots precede timing; default row groups equal explicit 122,880; neutral scoped results use one ~96 MiB input file and do not test many-small-file overhead. Remote 1/2/4-worker scaling remains incomplete/inconclusive: partial 1/2 attempts, no 4-worker attempt; parent directed no retry or expansion. See verification. |
| RC-06, deferred | Optional validated source deletion, outside first delivery by human decision | Requires a separately approved extension; retain raw files throughout initial implementation/qualification |
| RC-07 | Simplified CLI/docs, old entry-point/test removal and closeout | Relevant PyUtil/standalone regressions, generated catalog check, no stale active entity/coordinator/1.x references, source-backed canonical docs and measured code/test/doc counts |

RC-01/02, tested RC-04 scope and parent-accepted tested RC-03 scope are recorded
above. Remaining RC-03 limits are concrete: only sampled families/hours and bounded
failure/resource cases were qualified; boto counters exclude httpfs; output caps are
   post-COPY; an in-flight HTTP operation has no hard process deadline. These are scope
   limits, not blockers to parent-accepted RC-03 scope. Local RC-05 sizing/readers are
   recorded; remote worker scaling remains incomplete, and no further remote run is
   authorized by this closeout. Existing isolated-prefix artifacts are retained.

## Files likely to change after authorization

- `extras/raw-sensor-compact/`: replace CLI/task pipeline and engine with a small
  file-only design, add packaged schema definitions, retain narrow storage/range
  checks, remove entity/evidence/checkpoint/repair modules and their retired tests.
- `wintap_dbt/macros/{paths,relations,raw_sources}.sql`: proposed compacted-only
  input selection and known-schema reader. Review network `protoPK`, process
  optional fields and pidstat virtual filename behavior.
- `wintap_dbt` entity/context/preflight dependencies, `Makefile` DBT_ROUTE and
  `wintappy/coordination/`: inventory and retire entity/coordinator integration
  for the greenfield route; preserve independently useful raw analytics.
- Analytics wiki feature artifacts, index/log and eventual canonical docs.
  Analytics applications require their own later change scope.

## Minimal correctness invariants

1. One fixed ordered physical schema per event family and contract release.
2. Exact source row multiplicity and supported field values survive projection;
   no joins, entity state, aggregation or deduplication.
3. One writer per family/hour and operator-assigned disjoint worker ranges.
4. Empty input creates no output; any existing output is skipped, not trusted.
5. Raw inputs remain unchanged on success, skip and failure; first delivery has no source-deletion phase.
6. Unsuccessful direct output requires manual cleanup; no atomic publish claim.
7. Compacted-only reads across sparse/mixed hours work with name union disabled
   on the producer and the pinned DuckDB 2.0.0 engine; downstream RC-04 must run
   the selected adapter/reader path on that same 2.x baseline.
8. Legacy and raw inputs are not silently mixed into the certified output scan.

## Compatibility and rollback

Greenfield: no entity-state migration or legacy command support. Retain hourly
boundaries and logical family names; proposed flattened protocol paths and wider
physical schemas intentionally change the compacted representation. Do not place
new-contract files among prior compacted files. Select an absent output root for
initial qualification; a new contract release requires a clean selected root.

With retained raw source, rollback selects raw inputs or rebuilds derived output
after manual cleanup; a consumer still needs raw schema alignment. Deletion is
deferred beyond first delivery. Existing source/event or DBT quality issues are not
repaired by schema alignment.

## Done checklist

- [x] First-release policy approved: retain raw files; optional deletion deferred.
- [x] Layout/schema-version and compacted-only consumer/removal were implemented
  under the user's start/iterate authorization; parent accepted the tested RC-03/04
  scopes. This records implementation authority and tested-scope acceptance, not a
  claim of a separate exact approval for every design detail.
- [x] v1 design defines every listed family and nine additional source routes.
- [x] All 26 catalog families have exact comparisons against a separate static
  test oracle derived from reviewed producer tables, plus synthetic populated,
  missing/NULL projection/write/readback and physical Parquet annotation coverage;
  this is not historical-data certification.
- [x] Parent accepts RC-01/02 tested local projection and test-fixture multiset-fidelity
  scope on DuckDB 2.0.0; this is not historical producer certification.
  Production does not run unconditional `EXCEPT ALL`; it validates decoded row and
  per-column non-NULL counts, ordered schema, footer metadata/output inventory and
  complete source inventory identity. See repair record below.
- [x] Nested input rejection, canonical VARCHAR partition validation, full-hour
  inventory identity rechecks, exact-schema/provenance file-list grouping, range
  prevalidation, and >31-day range acceptance have focused local tests.
- Production validation avoids unconditional full-relation `EXCEPT ALL`; exact
  expected multiset checks remain bounded synthetic test oracles. Broader RC-03
  resource/failure coverage and a hard network deadline remain limitations. Local
  RC-05 timing includes writer validation; remote worker scaling is incomplete.
- [x] RC-03 S3 direct-writer qualification accepted by parent for tested scope:
  bounded representative process/network/file/pidstat fidelity, canonical TCP/UDP,
  independent fixed-contract comparisons, selected compacted DBT network read, and
  earlier two-hour pidstat independent workers. Not universal family/history coverage
  and not a hard network deadline. The following operational boundaries remain explicit:
  SDK counters exclude httpfs; output caps are post-COPY; in-flight HTTP interruption
  is best effort. Preserve all artifacts.
  Historical qualification notes follow; earlier “acceptance pending” language in
  those notes describes the state at that time and is superseded by parent acceptance
  above. The prior synthetic round-trip/disjoint-worker comparison is historical
  transport/local-writer evidence only. Bounded live direct-S3 workers and a serial
  rerun produced matching exact hour multisets. Concurrent output validation
  initially exceeded the configured LIST-page bound after COPY; after removing
  redundant per-input LISTs, concurrent two-hour workers and serial reruns passed
  under the original tighter caps. These historical facts do not broaden the current
  accepted scope.
  Parent review then identified the source network nested-key rejection bug; fixed
  with TCP/UDP path validation. Subsequent bounded S3 hour-21 qualification covered
  network, process, process-file and pidstat. An independent static-contract schema
   and bidirectional multiset comparison passed for all four; selected compacted DBT
  network bronze build/tests passed. At that historical checkpoint, the standalone
  suite had 68 passed; the later pre-final-correction closeout suite had 69 passed.
- [x] Parent accepts RC-04 consumer no-union path, raw/compacted isolation, fixed-contract
  footer check and complete PyUtil entity/coordinator import/config removal for the
  tested local scope on DuckDB 2.0.0; not exhaustive DBT model or historical producer
  certification.
- [x] RC-05 local bounded sizing/reader component complete: correctness gates and
  defaults recorded. Retain 128 MiB operational target and DuckDB row-group default;
  neutral scoped evidence only; one ~96 MiB source file, no many-small-file benefit
  claim. Parent accepted these local measurements as neutral evidence.
- [x] RC-05 remote bounded 1/2/4-worker qualification completed in subsequent
  human-operated EC2 run a3: 298.583/161.804/80.291 seconds, identical source
  inventory and exact output multisets. Accepted for this one-trial four-hour scope;
  default-profile credentials, not instance-role write qualification. See verification.
- [x] RC-06 explicitly deferred by human decision; not implemented.
- [x] RC-07 implementation, targeted regression, evidence and canonical documentation
  closeout complete and accepted by parent review on 2026-12-06. No further work is planned
  unless review identifies a concrete correction.

No implementation item is marked done based on historical compactor test totals.
The parent review rejected the prior 715/2 and 721/2 evidence as insufficient to
accept RC-01/02, in part because those totals included legacy suite tests and the
21 focused v1 tests lacked independent catalog/value oracles. The repaired local
suite includes independent catalog/value oracles plus payload read, per-shard
optional physical schema and source/output variant-count checks. After this repair
iteration, the standalone suite passes 69 tests and the focused DBT/config suite
passes 27 tests; full-suite PyUtil verification passes 283 tests. Ruff format/check,
catalog generation check, DBT parse and `git diff --check` pass. Local DBT raw-only and
compacted-only synthetic builds pass, including no-mix/no-fallback, asserted
empty-window behavior and contract mismatch rejection. Parent accepts RC-03 for the
recorded tested scope; RC-05 local evidence and S3 scaling limitations are recorded
above. RC-07 implementation closeout is accepted by parent review. The final
multi-shard benchmark correction passed its targeted regression; the preceding
69-test standalone and 283-test PyUtil full runs were not repeated afterward.
Preserve all isolated S3 artifacts; cleanup requires separate
authorization.

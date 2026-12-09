---
title: "Feature Brief: Hourly Compaction Manifests"
type: concept
confidence: medium
grounded_by:
  - wiki/todo/compaction-hour-manifests.md
  - ../Wintap-PyUtil/extras/raw-sensor-compact/src/raw_sensor_compact/cli.py
  - ../Wintap-PyUtil/wintap_dbt/macros/validate_source.sql
  - ../Wintap-PyUtil/wintap_dbt/macros/paths.sql
policy: agent-editable
last_validated: 2026-12-07
repo_scope: cross-repo
implementation_area: data-pipeline
event_domain: cross-domain
audience: mixed
status: draft
source_paths: ../Wintap-PyUtil/extras/raw-sensor-compact; ../Wintap-PyUtil/wintap_dbt
tags: [feature-work, compaction, hourly-manifest, s3, dbt, data-pipeline]
---

# Feature Brief: Hourly Compaction Manifests

## Problem

Compacted-only DBT currently discovers selected hourly shards through family/hour
S3 globs, then validates each selected Parquet shard's contract metadata and schema.
The initial compacted preflight is silent and its discovery work scales with the
requested range. In an operator-reported on-premises-to-S3 run, a 24-hour DBT build
took about 6.5 minutes, with about 4.5 minutes in the initial phase. The evidence is
one run, not a controlled latency attribution. The target is to read up to 14 days as
one range without discovery dominating startup.
<!-- GROUND_TRUTH: ../Wintap-PyUtil/wintap_dbt/dbt_project.yml §on-run-start; ../Wintap-PyUtil/wintap_dbt/macros/validate_source.sql §validate_compacted_footer_contract; ../Wintap-PyUtil/wintap_dbt/macros/paths.sql §compacted_selected_window_globs/compacted_selected_family_globs -->
<!-- SOURCE: Human-reported remote timing and target range, conversation 2026-12-07; no host identifiers retained. -->

The compactor currently executes independently per family/hour task. An individual
task can report merged, empty, or skipped-existing outcomes, but a coherent all-family
hour publication boundary must be designed; success of a subset is not proof that an
hour is complete.
<!-- GROUND_TRUTH: ../Wintap-PyUtil/extras/raw-sensor-compact/src/raw_sensor_compact/cli.py §main; ../Wintap-PyUtil/extras/raw-sensor-compact/src/raw_sensor_compact/s3_compaction.py §_compact_s3_hour; ../Wintap-PyUtil/extras/raw-sensor-compact/src/raw_sensor_compact/local_compaction.py §compact_local_hour -->

## Goals

- Publish exactly one logical all-family manifest for a UTC hour only after explicit
  terminal outcomes for all 26 catalog families are verified, including empty families.
- Bind the manifest to the current fixed catalog/contract and sufficient source/run
  identity to prevent stale, partial, or mixed-attempt outcomes from being combined.
- Support local and S3 compacted roots with a bounded, deterministic and recoverable
  publication protocol.
- Add a read-only historical backfill/validation path that does not rewrite Parquet.
- Require manifests for compacted DBT reads; do not silently fall back to unmanifested
  prefix discovery or raw inputs.
- Resolve contiguous manifested hours for a requested range up to 14 days, stop at the
  latest contiguous manifested hour when the request extends into an unmanifested
  future/tail, and fail on an interior manifest gap.
- Always report requested dayPK/hourPK bounds and effective bounds/truncation, even
  when the full requested range is satisfied.
- Preserve fixed-schema validation, compacted-only/no-fallback semantics and typed
  empty relations while reducing remote discovery requests and preflight time.
- Inventory other downstream readers; migrate DBT only in this feature.

## Non-Goals

- Implementing full Iceberg/Delta Lake table snapshots, transactions, catalog service,
  schema evolution, or general table versioning.
- Migrating dashboards or external readers in the first implementation.
- Changing telemetry schemas, Parquet family contracts, hourly partition layout,
  entity state semantics, source retention, or S3 lifecycle/deletion policy.
- Treating a manifest's existence by itself as proof that source ingestion/catch-up is
  complete; completeness evidence and operator range selection remain explicit.
- Changing DuckDB's pinned 2.0.0 runtime baseline.

## User-Facing Behavior

- Compaction tasks continue to produce family/hour outcomes; an explicit finalization
  operation verifies all 26 outcomes and publishes the all-family hourly manifest.
- A read-only backfill/validation operation inspects existing outputs and required
  provenance without rewriting shards, then publishes manifests only for hours it can
  prove satisfy the contract.
- Compacted DBT requires a valid manifest for its start hour. It selects the longest
  contiguous manifested prefix within the requested inclusive day/hour bounds; an
  unmanifested tail truncates the effective range with a clear report, while an
  interior gap, invalid manifest, unsupported contract, or malformed listed object
  fails closed.
- Requested and effective dayPK/hourPK bounds, selected manifest generations, and
  whether the request was fully satisfied or truncated are reported on every run.
- Full requested coverage does not waive the existing human/operator completeness
  assertion for the selected data window.

## Acceptance Criteria

1. Manifest format is versioned, bounded, deterministic, and validates hour identity,
   catalog/contract ID and digest, all 26 explicit family outcomes, shard paths, and
   required object/run/source identity.
2. Finalization rejects missing, duplicate, conflicting, failed, stale, wrong-hour,
   wrong-contract, unsafe-path, or mixed-source-inventory family outcomes; it accepts
   all-empty hours only with explicit empty outcomes for all families.
3. Publication is atomic from a reader's perspective (immutable generation plus a
   defined current-generation selection mechanism, or equivalent); interruptions and
   retries cannot expose partial authority or silently overwrite a reader's snapshot.
4. Local and S3 tests cover successful, empty, partial, failed, retry, re-finalize,
   conflicting generation, crash/restart, and malformed-manifest cases.
5. Read-only backfill changes no Parquet object and refuses to publish when it cannot
   establish all required family outcomes, contract identity, and source/completion
   evidence; its evidence limitations are explicit.
6. Compacted DBT does not use legacy globs as fallback. It reports requested/effective
   ranges for fully satisfied, tail-truncated, and interior-gap cases; tail handling
   and fail-closed gap behavior match this brief.
7. DBT scans exactly manifest-listed files within the effective range, validates
   listed file contract/schema as required, preserves raw-only sentinel exclusion,
   sparse/empty family behavior, and does not scan raw or unlisted hours.
8. A repeatable benchmark compares baseline and manifest paths for request count,
   preflight wall time and total build time on synthetic/local and representative
   remote S3 input; a two-week range meets a human-approved latency target set before
   acceptance rather than inferred after measurement.
9. Other Analytics/dashboard/external compacted readers are inventoried with ownership
   and migration disposition; they are not silently assumed to consume manifests.

## Affected Areas

- `../Wintap-PyUtil/extras/raw-sensor-compact`: family/hour task outcome records,
  all-family finalizer, manifest contract, local/S3 publication and read-only backfill.
- `../Wintap-PyUtil/wintap_dbt`: manifest validation/resolution, exact shard scan
  selection, range reporting, run-start validation and integration tests.
- `../Wintap-PyUtil` tests and documentation: unit, integration, local/S3 contract
  tests, CLI/operator procedures and migration/backfill instructions.
- Wintap-Analytics wiki: verification and durable reader/manifest semantics after
  behavior stabilizes.
- Downstream inventory: HostActivity partition status and other consumers that list
  compacted prefixes; initial behavior remains unchanged.

## References

- [[wiki/todo/compaction-hour-manifests]] — intake finding, measured report, initial
  candidate and follow-up questions.
- [[wiki/todo/daily-compacted-tier]] — adjacent daily-tier concept; separate scope.
- [[wiki/tool/raw-sensor-compaction]] — current accepted compactor and DBT contract.
- [[wiki/work/raw-sensor-compaction-revisited/verification]] — qualification evidence
  and bounded live DBT result.

## Open Questions

- What stable source-inventory identity can bind independently executed family/hour
  tasks, especially when workers own disjoint hours or retries inventory at different
  times? Existing report fields may not be sufficient; verify before designing reuse.
- How are all-family outcomes assembled across separate workers and invocations, and
  how is each family outcome made durable/trusted without exposing private host data?
- Should the current-generation pointer be conditionally written via S3 preconditions,
  versioned key lookup, or another protocol portable to local filesystems?
- How can DBT resolve the manifest set once and efficiently reuse exact file lists
  across 54 models and threaded connections without repeating manifest GETs or
  introducing fragile shared temporary-table assumptions?
- How is the latest contiguous manifest boundary discovered without searching every
  possible future hour, while detecting interior gaps and reporting complete requested
  ranges? Is a small stable range index needed, or is a bounded per-hour key strategy
  adequate for 14 days?
- How much per-file footer/schema validation is required after manifest validation,
  and which recorded object identity can safely avoid repeated metadata reads?
- What policy applies when the operator completeness assertion covers a larger range
  than the manifest-contiguous effective build range?
- What is the approved latency acceptance target and representative S3 test scope?
- How should historical backfill establish explicit empty outcomes and source
  completeness when original task reports/inventories are absent?

## Test Plan

- Unit-test manifest schema, canonical serialization/digest, path safety, all-family
  outcome reconciliation, source/run identity, generation choice, and range resolver.
- Use local synthetic Parquet fixtures and fake S3 clients to test publication failure
  at each stage, no partial manifest visibility, conflict/retry behavior, and read-only
  backfill.
- Run real DBT full-build integration tests over manifest-backed compacted fixtures,
  including all existing sparse-family, row/type, sentinel exclusion, and no-fallback
  assertions.
- Test inclusive day/hour normalization, 14-day selection, all-empty hours, missing
  first manifest, unmanifested tail, interior gap, future tail, invalid generation,
  and exact requested/effective bound reporting.
- Benchmark S3 API/DuckDB request counts and wall time for the preflight and complete
  DBT build; compare against the current per-family/hour validation baseline.
- Audit downstream compacted discovery in DBT and Analytics dashboards; record
  explicitly out-of-scope readers and any compatibility risk.

## Done When

The above acceptance criteria pass in both local fixtures and the agreed bounded S3
qualification; a full 14-day-range result and range diagnostics are reviewed; historical
backfill behavior is documented and verified read-only; downstream ownership and
non-migrated consumers are documented; implementation plan and verification are
complete; and durable manifest/reader behavior is promoted to canonical wiki pages.

---
title: "To-Do: Publish Hourly Compaction Manifests for Efficient DBT Discovery"
type: diagnostic
confidence: medium
grounded_by:
  - ../Wintap-PyUtil/extras/raw-sensor-compact/src/raw_sensor_compact/compaction.py
  - ../Wintap-PyUtil/wintap_dbt/macros/validate_source.sql
  - ../Wintap-PyUtil/wintap_dbt/macros/paths.sql
  - ../Wintap-PyUtil/wintap_dbt/dbt_project.yml
policy: agent-editable
last_validated: 2026-12-09
repo_scope: cross-repo
implementation_area: data-pipeline
event_domain: cross-domain
audience: mixed
status: draft
source_paths: ../Wintap-PyUtil/extras/raw-sensor-compact; ../Wintap-PyUtil/wintap_dbt; wiki/todo/daily-compacted-tier.md
tags: [todo, backlog, p2, compaction, manifests, s3, dbt, data-pipeline, downstream]
---

# To-Do: Publish Hourly Compaction Manifests for Efficient DBT Discovery

**Priority:** P2 — Medium (provisional).

**State:** Promoted; a partial local development slice is implemented and paused.
It is not production/remote qualified. See the current checkpoint and remaining gates
in [[wiki/work/hourly-compaction-manifests/dev_handoff]] and
[[wiki/work/hourly-compaction-manifests/verification]].

**Likely next step:** Resume from the handoff; address durable source/task evidence,
generation publication, historical evidence and S3 DBT qualification before any
production cutover.

## Finding and evidence

The compacted DBT start hook validates the selected window by probing each hour and
catalog family for files, then reading each matching shard's Parquet contract
metadata and schema. This preserves strong file-level contract validation, but the
number of remote discovery requests grows with the window, including hour/family
combinations that have no objects. The hook does not emit per-hour progress, so this
work appears as a silent delay before DBT starts its models. The DBT path layer also
constructs hour/family globs for input discovery.
<!-- GROUND_TRUTH: ../Wintap-PyUtil/wintap_dbt/dbt_project.yml §on-run-start; ../Wintap-PyUtil/wintap_dbt/macros/validate_source.sql §validate_compacted_footer_contract; ../Wintap-PyUtil/wintap_dbt/macros/paths.sql §compacted_window_globs/compacted_selected_window_globs/compacted_selected_family_globs -->

The operator reported that a 24-hour compacted DBT build took about 6.5 minutes,
with roughly 4.5 minutes spent in this initial hook. The host was on-premises and
accessed S3, so network latency likely contributes; the timing is one reported run,
not a controlled benchmark or a claim that all elapsed time is request latency.
<!-- SOURCE: Human-reported remote test result in conversation 2026-12-07; no host identifiers retained. -->

The target operating goal is to process up to two weeks as one DBT date range without
preflight discovery becoming the dominant startup cost. A three-week configured
range that included future days was also observed to spend time in the initial phase;
empty/future partitions should not require an unbounded family-by-hour sequence of
remote probes merely to establish that no shards exist.

## Candidate direction

Evaluate a durable manifest published for each completed UTC hour, with one manifest
covering all catalog families. A reader could enumerate a two-week range by looking
up at most one manifest per hour, then use its exact shard inventory rather than
probing every family/hour prefix. An hourly manifest can explicitly distinguish a
complete hour with no shards for a family from a missing, incomplete, or not-yet-
finalized hour.

The manifest should be published only after that hour's outputs have completed and
passed the writer's selected verification contract. Consider immutable generations
and an explicit current-generation pointer or equivalent selection rule for retries
and re-compaction; readers must not observe a partially written inventory as
authoritative. Candidate contents include the UTC hour, contract/catalog identity and
digest, completion/publication state, per-family exact shard keys, and bounded object
metadata/fingerprints sufficient for reader validation. The design must define which
fields are authoritative and how manifest size is bounded.

The selected planning direction is one all-family manifest per completed UTC hour,
published only after explicit terminal outcomes for all 26 catalog families are
reconciled. This gives the reader a single coherent readiness record for the hour.
<!-- HUMAN-DECISION: conversation 2026-12-07; detailed planning confirms all-family hourly manifest. -->

Treat this as a narrowly scoped discovery/readiness index, not as a claim of full
Iceberg/Delta Lake semantics. Table snapshots, general transactions, schema evolution,
and catalog services are outside this intake unless later justified separately.

## Downstream impact

- **Compactor (PyUtil):** owns manifest format, generation/version selection,
  publication ordering, recovery, and explicit representation of absent families,
  empty hours, partial failures, and late/reprocessed input.
- **DBT reader (PyUtil):** must resolve the requested two-week range from manifests,
  validate manifest identity and paths, select only listed shards, and preserve the
  existing fixed-contract checks without silently falling back to legacy compacted
  prefix discovery or raw inputs, and without mixing raw and compacted inputs. The
  selected cutover requires manifests for the effective range.
- **Dashboards and other downstream readers:** identify consumers that perform their
  own compacted prefix discovery or depend on current partition layout; either keep
  them on direct discovery or migrate them to a shared, documented reader contract.
  Include missing-manifest and stale-generation diagnostics rather than interpreting
  absence as an empty successful hour.
- **Operational evidence and permissions:** decide the S3 read/write permissions,
  retention, bounded manifest size, monitoring, and independent completeness evidence.
  A manifest's existence alone must not be treated as proof that source catch-up is
  complete unless the writer can establish that fact.
- **Adjacent daily-tier idea:** coordinate with [[wiki/todo/daily-compacted-tier]].
  Hour manifests could provide hourly readiness/inventory inputs to a future daily
  roll-up, but do not themselves authorize daily-tier precedence, hourly deletion, or
  late-data policy.

## Open questions

- What exactly proves an hour is complete, including expected empty families and
  source arrivals that have not yet been compacted?
- How are manifest generations selected atomically after retry, correction, or
  re-compaction, and what must a reader do if a pointer is missing or invalid?
- Which object identity fields are stable and useful (keys, sizes, checksums/ETags,
  contract digest, writer receipt/inventory identity), and which cannot be relied on
  across storage modes?
- Can DuckDB/DBT consume the listed shard keys efficiently without reintroducing
  per-object metadata calls or losing current schema/contract checks?
- What is the compatibility period and fail-closed behavior for old data with no
  manifests?
- Which dashboard and external readers need migration, and is manifest lookup
  available to their deployment roles?
- What portion of the observed 4.5-minute initial delay is remote request latency,
  local DBT/DuckDB overhead, number of selected objects, or per-shard contract reads?

## Likely investigation and completion criteria

1. Instrument a representative build to separate fixed startup, listing/glob calls,
   per-shard metadata/schema checks, transfer time, and local processing; compare a
   bounded local fixture with remote reads where practical.
2. Specify and review manifest schema, stable keys, generation/atomic-publication
   protocol, empty/missing/partial states, retry and late-arrival handling, source
   completeness evidence, and legacy compatibility.
3. Prototype/benchmark the one-hour and up-to-14-day discovery path against the
   current implementation, measuring remote request count, preflight wall time,
   bytes, and total build time on an on-prem-to-S3 path.
4. Define downstream reader migration and security boundaries; test malformed,
   stale, truncated, conflicting, missing, and partially published manifests, as
   well as intentionally empty families/hours and re-compaction generations.
5. Preserve or improve the existing compacted contract/schema validation and
   raw-only exclusion/no-fallback guarantees, and establish an explicit acceptance
   target for a two-week single-range build before proposing implementation.

## Disposition

This is a cross-repo PyUtil compactor/DBT/downstream-reader enhancement. The development
slice and its local/synthetic verification are recorded in the feature folder; they do
not authorize production S3 writes, legacy backfill publication, or DBT cutover. No
canonical data object is changed by this TODO.

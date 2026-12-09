---
title: "Feature Design: Hourly Compaction Manifests"
type: concept
confidence: medium
grounded_by:
  - wiki/work/hourly-compaction-manifests/brief.md
  - ../Wintap-PyUtil/extras/raw-sensor-compact/src/raw_sensor_compact/cli.py
  - ../Wintap-PyUtil/extras/raw-sensor-compact/src/raw_sensor_compact/contracts.py
  - ../Wintap-PyUtil/wintap_dbt/macros/validate_source.sql
  - ../Wintap-PyUtil/wintap_dbt/macros/paths.sql
policy: agent-editable
last_validated: 2026-12-07
repo_scope: cross-repo
implementation_area: data-pipeline
event_domain: cross-domain
audience: developer
status: draft
source_paths: wiki/work/hourly-compaction-manifests/design.md
tags: [feature-work, design, compaction, manifest, dbt, s3]
---

# Feature Design: Hourly Compaction Manifests

## Summary

Introduce one all-family manifest for each finalized UTC hour. A finalizer reconciles
explicit terminal outcomes for all 26 fixed-catalog family/hour tasks and publishes an
immutable manifest generation only after validation. A read-only backfill path applies
the same gate to existing outputs when it has sufficient evidence. Compacted DBT
requires manifests, resolves a contiguous requested prefix, reports requested/effective
bounds, and scans exact listed shards. Local and S3 are supported; dashboards are
inventoried but not migrated.

## Proposed Approach

### 1. Task outcome evidence and finalization

Keep compaction's family/hour work unit. Define a versioned, sanitized task-outcome
record that finalization can trust and reconcile. Required evidence should include the
UTC hour, exact catalog family, terminal status (`merged`, explicitly `empty`, or a
carefully defined verified-existing result), contract ID/digest, output object inventory
and bounded identities, and a shared source-inventory/run identity. Failure and
in-progress states can never satisfy finalization.

The source-inventory identity is not yet established by the inspected task records.
Design a deterministic identity over the hour's expected source inventory and bind all
26 outcomes to it; do not use only per-family counts or assume independent task-local
inventories imply a coherent snapshot. Specify behavior if source arrivals change while
family tasks run. Existing JSONL reports are local operational evidence and may not be
durable/shared across separate S3 workers, so identify an explicit staging/aggregation
location or operator-provided collection mechanism without persisting credentials or
actual host identifiers.

Add an explicit finalize command/phase after task completion. It validates exactly one
acceptable outcome per catalog family, matching hour, contract/catalog digest, shared
source identity, unique in-root output keys, and destination inventory. Empty outcomes
are explicit. The current `skipped_existing` status is not automatically a valid
success: prove that the existing objects match the same contract and expected hour and
define how their source identity is established. Reject missing, duplicate, conflicting,
failed, mixed-generation, or stale outcomes.

### 2. Manifest contract and publication

Specify a canonical, versioned bounded document. Candidate logical contents:

- manifest format version, UTC `dayPK`/`hourPK`, fixed catalog/contract ID and digest;
- finalization generation/run identifier and the source-inventory identity;
- explicit status for every one of 26 families, including empty;
- for populated families, exact relative/in-root Parquet keys and only the object
  attributes needed for safe resolution and validation (for example size and stable
  storage identity where available);
- summary counts/sizes and publication metadata needed for diagnostics.

Do not commit to JSON field names or embed private host data until the schema/security
review. Bound total document size, key count and field lengths; canonicalize and digest
the serialized content. Define path normalization and reject traversal, foreign roots,
unexpected suffixes, duplicate keys, unknown families, wrong partition keys and
unsupported contract versions.

Use immutable generation objects and an atomic/current-generation selection rule. The
reader must either see the previous complete generation or the new complete generation,
never a partial manifest. Decide how local atomic rename and S3 conditional/versioned
publication map to the same semantics. A failed finalization leaves no new authoritative
pointer. Re-finalization is idempotent when evidence and inventory are identical and
creates a distinct reviewed generation when content changes; conflicting concurrent
finalizers fail closed.

### 3. Read-only historical backfill

Provide an explicit planning/validation and publish mode, defaulting to dry-run. It
enumerates existing selected hour outputs, validates every found shard against the
fixed catalog/Parquet contract, and requires explicit independent evidence for each
family's outcome and shared source inventory. Existing absence alone cannot prove an
empty family/hour. If old task reports or source inventory are unavailable, the tool
must report the evidence gap and refuse publication unless a human-approved bounded
reconstruction procedure supplies equivalent evidence. It never rewrites/deletes
Parquet and never silently upgrades an unverifiable hour to complete.

### 4. Requested-range resolution and diagnostics

Resolve requested inclusive UTC hour bounds as day/hour partitions. Find the latest
contiguous manifested prefix from the requested start. If the first requested hour has
no manifest, fail with exact missing hour and no models run. If a later requested tail
has no manifest and no later manifest exists within the bounded requested range, clamp
the effective end to the preceding hour and report truncation. If a missing manifest is
followed by another present manifest within the requested bounds, fail as an interior
gap. A manifest with invalid generation, state, catalog identity, or file inventory is
an error, not an empty hour.

Always report requested and effective start/end dayPK/hourPK, selected manifest count
and generation summary, full/partial status, truncation reason, and interior gaps/errors.
For fully satisfied requests, report bounds explicitly rather than suppressing them.
No manifest beyond requested bounds is relevant to the invocation.

The 14-day target bounds manifest lookup to 336 hours, but repeated serial S3 GETs may
still be costly. Compare deterministic per-hour GETs against a small bounded range index
or immutable manifest catalog. Any index must avoid becoming an unbounded Iceberg-like
catalog, retain a clear generation/consistency contract, and not turn absence at a
future boundary into a false completeness claim.

### 5. DBT resolution and scans

Replace compacted path discovery with validated manifest resolution. Use the exact
manifest-listed files, grouped by the 26 contract families. Preserve fixed schema,
footer contract, no Hive inference/union-by-name, typed-empty family relations, and
raw-only exclusion. Do not retain a legacy prefix-glob fallback in compacted mode.

Before implementation, spike how the selected file set can be resolved once and reused
across the on-run-start hook and model SQL under dbt-duckdb threaded execution. Evaluate
DuckDB JSON reading into a validated temporary/connection-scoped relation versus a
generated bounded path list or another explicit mechanism. Verify connection/session
lifetime, parallel model safety, URL escaping, SQL-size limits, manifest GET counts,
and exact-path `parquet_scan` behavior on both local and S3 roots. Avoid re-fetching all
hour manifests per model. Preserve per-shard Parquet contract/schema checks unless a
manifest-stored identity is proven sufficient and the brief's acceptance review
approves that assurance change.

### 6. Downstream and compatibility

DBT is the only migrated consumer. Inventory HostActivity partition status and other
compacted readers, record current ownership and expected behavior, and explicitly leave
them on their existing direct discovery path in this feature. New manifest files should
not break prefix-based consumers. Do not delete or relocate shards. Coordinate the
manifest contract with [[wiki/todo/daily-compacted-tier]] only as a future input to
readiness; daily-tier selection/rollup remains out of scope.

## Data Model Or Schema Changes

Add a separate versioned manifest document; do not alter producer Parquet family
schemas or contract digest. Manifest schema must explicitly encode per-family empty vs.
populated outcomes and the common hour/catalog/source identity. Exact serialization,
generation keys, object identity fields, source inventory digest definition, and maximum
document size remain design decisions for a reviewed schema contract before code.

## Interfaces And User Experience

- Compactor: explicit finalize operation with destination root, UTC hour, outcome
  evidence source, dry-run/validate controls, and bounded resource/time behavior.
- Backfill: read-only plan/validate first; explicit publish option only after every
  selected hour passes evidence gates; clear per-hour status and no shard mutation.
- DBT: continue the compacted build target and existing range settings; log requested
  and effective day/hour bounds, manifest-resolution result and truncation/gap reason.
  Do not add a silent legacy mode. Any temporary migration utility must be explicit.
- Reports: aggregate, sanitized status only; no credentials, actual hostnames, account
  names or IP addresses in committed wiki evidence.

## Edge Cases

- All 26 families explicitly empty; an hour with only sparse family outputs.
- Missing first manifest, contiguous unmanifested tail, interior gap, future hours,
  day boundary and partial hour-window range.
- Duplicate/conflicting family outcomes, same-count but changed source inventory,
  retries, skipped-existing tasks, partial destination leftovers and concurrent workers.
- Failure before generation write, after immutable object write but before pointer
  publication, after pointer publication but before acknowledgment, and process restart.
- Missing/corrupt/truncated/oversized manifest; unsupported version/digest; unsafe,
  duplicate, out-of-root or wrong-hour shard path; missing shard; altered object.
- Legacy existing shards with no outcome/source-inventory evidence; backfill must refuse
  or explicitly disclose a human-approved weaker evidence tier.
- S3 credential/list/read failures; local filesystem atomic rename differences; clock
  and UTC normalization; object versioning/ETag semantics.
- DBT threaded models and hook connections; path-list size for high-shard hours; no raw
  fallback and exact requested/effective reporting on errors.

## Error Handling

Fail closed for missing evidence, bad manifest identity, interior gaps, unsafe paths,
unsupported contract, missing listed objects, or conflicting generations. Report the
hour/family and failure category without leaking S3 credentials or sensitive values.
An unmanifested requested tail is the only permitted incomplete-range condition and is
reported as truncation; it is not treated as a complete requested build. Finalizer and
backfill dry-run output should identify publish-blocking reasons without writing
authoritative state.

## Risks

- Incorrect source/run identity can combine individually successful but inconsistent
  family tasks into a false complete hour.
- Daily S3 requests may remain significant if 336 manifests are fetched serially; path
  resolution may simply move the latency unless batched/reused.
- Manifest file lists may grow large or duplicate per-shard requests across DBT models.
- ETags are not universally content hashes; do not call them checksums without validated
  storage semantics.
- Historical backfill may be impossible for hours whose original task/source evidence
  was not retained; do not weaken acceptance silently to reach coverage.
- Requiring manifests is a reader cutover gate; incomplete historical backfill will
  prevent compacted DBT from reading those ranges until resolved.
- A range clamp can surprise operators unless requested/effective range reporting is
  prominent and CI/automation can reject partial coverage when full coverage is required.
- Dashboards remain on direct discovery and may show a different view of completion.

## Alternatives Considered

- **Current per-family/hour prefix discovery:** baseline only; measured 24-hour remote
  run reports substantial startup cost and grows with selected hours/families.
- **Treat absent manifest as empty or silently retain legacy fallback:** rejected;
  absence cannot distinguish empty from missing/incomplete and violates required
  manifest cutover.
- **Skip interior gaps:** rejected; selected behavior clamps only an unmanifested tail
  and fails on an interior gap.

## Open Questions

- Source inventory fingerprint and common run identity algorithm, ownership and
  availability to every independent family task.
- Durable/replayable outcome aggregation location for S3 workers and local tasks.
- Final manifest schema, canonical digest, exact object metadata, size/key bounds, and
  privacy/security review.
- Portable atomic publication/generation selection and concurrent finalizer behavior.
- Efficient latest-contiguous lookup and whether a bounded index is justified.
- DBT connection-scoped inventory reuse and DuckDB 2.0 manifest-read API constraints.
- Historical evidence tiers and explicit human authorization needed where original
  receipts are unavailable.
- Acceptance target for request count/preflight and total up-to-14-day build time.

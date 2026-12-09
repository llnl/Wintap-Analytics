---
title: "Feature Interview: Hourly Compaction Manifests"
type: concept
confidence: medium
grounded_by:
  - wiki/todo/compaction-hour-manifests.md
  - ../Wintap-PyUtil/extras/raw-sensor-compact/src/raw_sensor_compact/cli.py
  - ../Wintap-PyUtil/wintap_dbt/macros/validate_source.sql
policy: agent-editable
last_validated: 2026-12-07
repo_scope: cross-repo
implementation_area: data-pipeline
event_domain: cross-domain
audience: developer
status: draft
source_paths: wiki/work/hourly-compaction-manifests/interview.md
tags: [feature-work, interview, compaction, hourly-manifest, dbt]
---

# Feature Interview: Hourly Compaction Manifests

## Initial Idea

Start detailed implementation planning for hourly compaction manifests; the all-family
hourly manifest is preferred, and the comparison with per-event manifests should be
removed.

## Context Established Before Questioning

- Read `AGENTS.md`, wiki index/log, feature workflow/template, the compaction-manifest
  TODO, and daily-compacted-tier TODO.
- Inspected PyUtil's current compactor CLI and local/S3 family-hour result paths. The
  CLI runs one family/hour task at a time, reports `merged`, `empty`, and
  `skipped_existing` states, and requires separate S3 workers to identify their runs.
- Inspected DBT's `on-run-start` compacted validator and path macros. Current validation
  enumerates requested-hour/family globs and inspects each found Parquet footer/schema;
  runtime model macros also resolve partition globs.
- Recorded operator evidence: a 24-hour remote build took about 6.5 minutes, with about
  4.5 minutes attributed by the operator to the initial phase, on an on-prem host
  accessing S3. Goal: one range up to two weeks. This is a reported sample, not a
  controlled benchmark.

## Interview Log

### Round 1 — publication, reader migration, storage, historical data

**Q:** When is an hourly manifest publishable, given current family/hour tasks and
separate workers?
**A:** After all 26 family tasks have completed.
**Outcome:** Decision — require all-family completion before publish.

**Q:** What should DBT do for existing hours without manifests?
**A:** Require manifests; add a catch-up/validation manifest path.
**Outcome:** Constraint — no implicit legacy fallback; historical migration is required.

**Q:** Which consumers migrate first?
**A:** DBT only; inventory dashboards/other consumers, do not migrate them initially.
**Outcome:** Scope decision.

**Q:** Which storage modes?
**A:** Local and S3.
**Outcome:** Constraint — both must be supported.

### Round 2 — completeness proof and missing range behavior

**Q:** What evidence does finalization require?
**A:** Explicit outcomes for every family.
**Outcome:** Decision — empty is an explicit outcome, not inferred solely from no files.

**Q:** Historical path?
**A:** Read-only backfill/validation over existing shards; do not rewrite them.
**Outcome:** Decision — include a read-only historical backfill path.

**Q:** Requested range beyond latest manifest?
**A:** Stop at the latest manifest and always report requested dayPK/hourPK bounds,
including fully satisfied ranges.
**Outcome:** Decision — refine to longest contiguous manifested prefix; report requested
and effective bounds. Clarified that an interior gap before a later manifest is a
fail-closed error, not a gap to skip.

**Q:** Should all-empty hours have manifests?
**A:** Yes; every finalized hour has a manifest even when all 26 families are empty.
**Outcome:** Decision — explicit empty-hour manifests define the contiguous frontier.

### Playback Confirmation

Human confirmed the planning scope: one all-family UTC-hour manifest; finalization
requires explicit outcomes for all 26 family/hour tasks, tied to run/source-inventory
identity; local and S3 support; read-only historical backfill; compacted DBT requires
manifests with no silent fallback; DBT is the only initial reader migration; requested
tail beyond the latest manifest is clamped to the longest contiguous available prefix;
interior gaps fail; requested/effective dayPK/hourPK bounds are always reported.

The exact existing source-inventory identity mechanism, finalizer coordination,
manifest-generation publication mechanism, and DBT path-list caching are open design
questions to resolve before implementation.

## Decisions

- All-family manifest per UTC hour; no per-event manifest alternative is carried in
  this feature plan.
- Require terminal explicit success/empty outcome for all 26 catalog families.
- Require source/run identity sufficient to reject mixed or stale task outcomes.
- Support local and S3 publication.
- Require a read-only historical backfill/validation path.
- DBT compacted reads require manifests; no implicit legacy or raw fallback.
- Clamp only an unmanifested requested tail to the latest contiguous manifest; fail on
  interior gaps; report requested and effective bounds every time.
- Every finalized hour, including all-empty hours, has a manifest.
- Migrate DBT only; inventory but do not migrate dashboard/external readers in this
  feature.

## Constraints

- Preserve the fixed compacted v1 catalog, per-file contract/schema safeguards, and
  raw-only exclusion/no-fallback semantics.
- Do not rewrite historical Parquet as part of backfill.
- Keep manifest publication bounded, recoverable, and invisible until complete.
- No full Iceberg/Delta catalog/transaction/snapshot scope.
- No S3 object deletion or lifecycle change.

## Delegations

- None. Implementation details remain for feature design and later code-development
  authorization.

## Deferred / Open Questions

- Define an immutable task-outcome evidence record and how source inventory/run identity
  is computed and shared across independently scheduled family tasks.
- Define exact manifest schema, stable location, generation selection and atomic
  publication on both S3 and local filesystems.
- Define bounded strategy for locating latest contiguous manifest and detecting
  interior gaps without returning to thousands of family/hour probes.
- Determine how DBT shares one resolved exact-file inventory across hooks/models and
  threaded adapter connections.
- Define proof limits for historical backfill when original outcomes/source inventory
  are missing; never invent explicit empty/source-complete evidence.
- Set a measured, human-approved performance target for up-to-14-day reads.

## Sealed — human estimates

**Q: If you had to build this exact scope alone, without AI, how many working hours
would it take? And on what date would it realistically have been available?**
**A:** solo: 12 hours, 4 days from now (2026-12-11).

**Q: With the AI workflow, on what date do you predict this feature will be
available?**
**A:** today (2026-12-07). The full estimate response was: “solo: 12 hours, 4 days
from now, ai: 6 hours, today.” The 6-hour figure was retained as volunteered context;
the requested AI-workflow availability prediction is today.

SEALED: Only use these human estimates at feature close-out.

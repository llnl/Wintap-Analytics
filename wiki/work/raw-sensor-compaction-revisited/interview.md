---
title: "Feature Interview: Raw Sensor Compaction Re-visited"
type: concept
confidence: medium
grounded_by:
  - wiki/work/raw-sensor-file-aggregation/brief.md
  - wiki/decision/raw-sensor-compaction-fixed-hours-and-manual-cleanup.md
policy: agent-editable
last_validated: 2026-12-06
repo_scope: Wintap-Analytics
implementation_area: analytics
event_domain: none
audience: mixed
status: draft
source_paths: wiki/work/raw-sensor-compaction-revisited/interview.md
tags: [feature-work, raw_sensor, parquet, compaction, interview]
---

# Feature Interview: Raw Sensor Compaction Re-visited

## Initial Idea

> We're starting a new workflow feature: implement raw_sensor compaction re-visited
>
> Create a new branch based off the current feature branch for this. For now, only the WIntap-Analytics project.
>
> We're going to pick back up the parquet file compaction we started in a previous workflow feature.

## Context Established Before Questioning

- The current branch was `feature/implement-sensor-fixes-and-cleanup-test-code`; the feature branch created for this work is `feature/raw-sensor-compaction-revisited`.
- The prior feature, [[wiki/work/raw-sensor-file-aggregation/brief]], specifies `raw_sensor` input, fixed hourly `compacted` output, existence-based skip, manual cleanup after partial output, name-aligned `UNION ALL`, optional validated source-prefix deletion, and no atomic-publication claim.
- The accepted fixed-hour decision is [[wiki/decision/raw-sensor-compaction-fixed-hours-and-manual-cleanup]]. Prior implementation and DBT consumer ownership were corrected to Wintap-PyUtil; Analytics owns the wiki/evidence.
- Prior implementation evidence leaves benchmark/default selection and broader qualification incomplete. Original-data rollout was not performed.
- The old process-context proposal is explicitly separate from row-preserving compaction: [[wiki/work/raw-sensor-file-aggregation/process-context-options]].

## Interview Log

### Round 1 — Outcome and repo boundary

**Q:** What should the revisit deliver first, and does Analytics-only mean planning-only or Analytics code changes?
**A:** Reassess the design: abandon the entity-cache approach and reduce the implementation to only compact existing files into coarser shards, with the eventual goal of embarrassingly parallel execution. Keep this feature planning-only in Wintap-Analytics; plan a later Wintap-PyUtil implementation, which requires separate authorization/branching. Simplification and code reduction are goals.
**Outcome:** Constraint — this branch changes only Analytics wiki artifacts. Delegated future implementation target — Wintap-PyUtil, subject to separate authorization.

**Q:** Keep or reopen the accepted raw-to-compacted fixed-hour contract?
**A:** Keep the accepted contract.
**Outcome:** Decision — existing fixed-hour/skip/manual-cleanup decision remains in force unless a later explicit decision changes it.

### Round 2 — Parallel work model

**Q:** What is the independent unit, and is a local worker pool in scope?
**A:** Parallelize independent hours, not concurrent workers writing one hour. Ultimately, run parallel hour compactions from completely isolated workers, generally for catch-up. Whether to implement a local worker pool is open.
**Outcome:** Constraint — one writer per destination hour. Deferred — execution mechanism.

**Q:** What source files are consumed, how are hours assigned, and what is failure recovery?
**A:** Read `raw_sensor` only; workers share S3 but have isolated local/process state; operators supply explicit disjoint UTC ranges; retain manual cleanup for partial output.
**Outcome:** Decision — no compacted-input recursion, no shared local state/coordinator, explicit non-overlapping assignment, and existing manual recovery behavior.

### Round 3 — Output granularity and deletion

**Q:** What does “coarser shards” mean for partition layout?
**A:** Keep hourly outputs but emit larger shards within each hour.
**Outcome:** Constraint — do not coarsen the time partition in this feature; revisit target shard sizing/output layout only within the hourly boundary.

**Q:** Retain-only or optional validated deletion?
**A:** Compare both in design.
**Outcome:** Deferred — decide whether deletion's value justifies its implementation/operational complexity.

**Q:** What happens to entity cache/context projection?
**A:** Remove it entirely; treat this as greenfield deployment with no legacy components to retain.
**Outcome:** Decision — no entity cache, process-context projection, compatibility/migration support, or related legacy component in the feature scope.

### Round 4 — Acceptance

**Q:** Should parallel acceptance require correctness plus speedup, correctness only, or be defined in design?
**A:** Define in design.
**Outcome:** Deferred — propose measurable correctness and performance gates in design, then confirm them before implementation.

## Decisions

- Use this branch for planning-only Wintap-Analytics artifacts.
- Eventual executable compactor work belongs in Wintap-PyUtil and needs separate authorization.
- Keep the accepted fixed-hour output, skip, manual cleanup, and row-preserving merge contract as the starting point.
- Input is `raw_sensor` only; output remains hourly, with larger shards within an hour as the target.
- Catch-up workers are isolated and share S3 only; operators assign non-overlapping UTC hour ranges; one writer per hour.
- Remove entity cache/context projection completely; no legacy compatibility or migration work.

## Constraints

- No code, schema, source, or sibling-repository changes in this feature branch.
- No worker coordination mechanism or shared local state is assumed.
- No concurrent writers to the same destination hour.
- Preserve the existing hourly partition boundary unless an explicit later decision changes it.

## Delegations

- The design should simplify the old approach and make code reduction an explicit objective.
- The design should compare source retention with optional validated deletion.
- The design should define parallel correctness/performance acceptance and determine whether a worker-pool implementation is needed.

## Deferred / Open Questions

- What shard-size policy/default best reduces file count without harming scan parallelism or resource bounds?
- Is parallel execution only an operational pattern using separate invocations, or should the future implementation include a bounded local worker pool?
- What representative benchmark and measured speedup, if any, is required for acceptance?
- Source deletion is deferred beyond the first implementation/qualification (see the later decision below).
- What operational checks are sufficient to prevent or detect accidental overlap in manually assigned worker ranges without introducing a coordinator/lock?

## Playback Summary

Confirmed by the human: greenfield, file-only compaction; raw files in, larger hourly Parquet shards out; isolated S3-sharing workers can catch up independent hours from explicit disjoint UTC ranges; maintain one writer per hour and manual cleanup on partial failures. Remove entity cache/context projection. Initial planning preceded separate authorization for PyUtil implementation. Design still needed to settle deletion, execution mechanism, shard sizing, and measurable acceptance.

## Design direction — 2026-12-05

After confirming the initial brief, the human authorized the first implementation
design round and optional read-only inspection using the private dataset settings.
The supplied environment-file name used an underscore; the existing sibling file
uses a private runtime configuration file. Configuration was read without persisting its values.

**New goal:** produce a simple schema for each event type so downstream processing
does not require `UNION_BY_NAME`. Combine the fields of TCP/UDP in one wide
structure and likewise process/process_exit. Expected downstream simplification
and performance gains are goals to measure, not benchmark results.

**Outcome (historical):** Physical output schema harmonization entered scope; the
initial “no event schema changes” wording applied to producers/raw inputs, not the
new compacted representation. The first delegation was source review, schema design
and read-only evidence gathering. Implementation then remained planning-only in
Analytics. Subsequent user start/iterate authorization and parent tested-scope
acceptance are recorded in the implementation plan and verification; they do not
imply separate approval for every detailed design choice. Flat network paths,
contract versioning and reader integration were recommendations at this checkpoint.
Source deletion remains deferred by the later decision below.

## Source retention and schema authority — 2026-12-05

**Human:** Agreed with retaining raw files for the first implementation and
qualification. Also directed attention to the Wintap project that produces the
output as a source for schema definitions/contracts.

**Outcome:** First delivery retains raw sources; optional deletion is deferred.
Define family contracts primarily from live producer models, serializer projections
and final writers. Use recorded Parquet footers to cross-check deployed/historical
compatibility, rather than infer the contract from whatever appears in a sample.
Supporting feeds such as pidstat require their own producer source.

This settled retention only. At that point the proposed DBT reader scope, flat
network layout, contract versioning and benchmark gates had not been independently
settled, and PyUtil implementation still required separate authorization. Later
user start/iterate authorization and parent tested-scope acceptance are recorded in
the implementation plan and verification; no exact per-detail approval is inferred.
<!-- HUMAN-REQUESTED: conversation 2026-12-05. -->

## Planning continuation — 2026-12-05

Historical planning continuation: the human's subsequent “Proceed!” authorized
completing remaining family definitions/type exceptions and preparing the v1 design
baseline and handoff; at that point it did not authorize PyUtil implementation.
Subsequent user start/iterate authorization and parent tested-scope acceptance are
recorded in the implementation plan and verification. Results:
[[wiki/work/raw-sensor-compaction-revisited/family-catalog-v1]].
<!-- HUMAN-REQUESTED: conversation 2026-12-05. -->

## Sealed — human estimates

**Q: If you had to build this exact scope alone, without AI, how many working hours would it take? And on what date would it realistically have been available? (Forced counterfactual — answer even if you would not have attempted it solo. The hours are the feature's solo-hours: the Velocity numerator and portfolio weight. The calendar date absorbs weekends and distractions.)**
**A:** `20 hours: 2026-12-11`

**Q: With the AI workflow, on what date do you predict this feature will be available? (Calendar prediction, open date to availability.)**
**A:** `8 hours: 2026-12-06`

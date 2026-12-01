---
title: "To-Do: Version sensor data schema and S3 layout"
type: diagnostic
confidence: speculative
grounded_by:
  - ../wintap/Directory.Build.props
  - wiki/workflow/package-release-versioning.md
  - wiki/component/sensor-upload-cache-pipeline.md
  - ../Wintappy/wintap_dbt
policy: agent-editable
last_validated: 2026-12-01
repo_scope: cross-repo
implementation_area: data-pipeline
event_domain: cross-domain
audience: mixed
status: draft
source_paths: ../wintap/Directory.Build.props; ../Lintap/packaging; ../Wintappy/wintap_dbt; ../wintap/wintap/core/etl/load
tags: [todo, sensor-versioning, schema, dbt, s3, wintap, lintap, compatibility]
---

# To-Do: Version sensor data schema and S3 layout

**Priority:** P3 — Low.
**State:** Open; design idea only, not implementation authorization.
**Evidence / motivation:** The human requested a sensor data/schema compatibility
version for both Wintap and Lintap. The version should change when a sensor data
content/schema change breaks or requires modification to DBT processing, and the
version should also be represented in the S3 data path. This is intended to allow
a gradual fleet rollout where old and new producer versions may publish
simultaneously.
**Likely next step:** Define the version's compatibility contract and migration
semantics across sensor producers, S3 layout, and Wintappy DBT before selecting a
version encoding or changing code.

## Design questions

- What exactly is versioned: physical Parquet schema, field semantics/content,
  partition/key layout, or the compatibility contract consumed by DBT? Which
  changes require a bump, including additive fields and producer-only changes?
- Is this a data-contract version independent of the product/package version
  described by [[wiki/workflow/package-release-versioning]]? How is it assigned
  and kept consistent across Wintap and Lintap builds?
- Where in the S3 path should the version appear while keeping dataset identity,
  event type, UTC partitions, protocol partitions, and any tenant/user prefixes
  unambiguous?
- How will DBT discover and process multiple schema versions concurrently during
  rollout? Should versions map to separate staging models, normalized unions, or
  an explicit migration layer?
- What is the compatibility and retirement policy for old agent versions, delayed
  uploads, rollback, historical backfill, compaction, dashboards, and direct raw
  readers?
- How will deployed agents expose their emitted data-contract version in
  provenance/host metadata, and how can the value be verified against the path?
- How should existing unversioned S3 data be interpreted without moving objects or
  making historical datasets unreadable?

## Completion criteria

- A cross-repo contract defines bump rules, ownership, naming, and relation to
  package/product versions.
- A versioned S3 path is specified with backward-compatible treatment of existing
  data and clear Wintap/Lintap parity requirements.
- DBT source discovery and normalization support overlapping versions during a
  staged rollout and define behavior for unknown or unsupported versions.
- Roll-forward, rollback, late-arrival, compaction, historical query, and eventual
  old-version retirement scenarios are covered by a migration plan.
- Tests and operator visibility can detect path/metadata disagreement and prove
  mixed-version ingestion.

## Disposition

This is a low-priority compatibility and rollout design intake. It does not select
an S3 path shape, define concrete semantic-version bump rules, change DBT behavior,
or authorize sensor/configuration changes. Relevant current context includes
[[wiki/workflow/package-release-versioning]] for package identity and
[[wiki/component/sensor-upload-cache-pipeline]] for the current raw-sensor S3
layout.

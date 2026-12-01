---
title: "To-Do: Tie sensor version identity to builds, source tags, and telemetry"
type: diagnostic
confidence: medium
grounded_by:
  - ../wintap/Directory.Build.props
  - ../wintap/.github/workflows/release.yml
  - ../wintap/wintap/core/etl/extract/HostSerializer.cs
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
source_paths: ../wintap/Directory.Build.props; ../wintap/.github/workflows/release.yml; ../wintap/wintap/core/etl/extract/HostSerializer.cs; ../Lintap/packaging; ../Wintappy/wintap_dbt; ../wintap/wintap/core/etl/load
tags: [todo, sensor-versioning, build-identity, source-tagging, host-feed, schema, dbt, s3, wintap, lintap, compatibility]
---

# To-Do: Tie sensor version identity to builds, source tags, and telemetry

**Priority:** P2 — Medium (provisional).
**State:** Open; design idea only, not implementation authorization.
**Evidence / motivation:** The human reports that the sensor version number is not
being updated, and that the sensor code is now frozen. The current host feed does
not provide a dependable build/revision identity: `HostSerializer` assigns
`raw_host.WintapVersion` from `Assembly.GetEntryAssembly().GetName().Version`,
while `Directory.Build.props` intentionally freezes `AssemblyVersion` at
`7.0.0.0` across the 7.0 line. Separately, release builds derive
`WintapVersion`/`WintapBuild` from the source tag and carry the source revision in
informational version metadata. Those distinct identities are not currently
joined into a reliable sensor-version value in the host telemetry feed. Thus the
dashboard's current `WintapVersion` grouping must not be interpreted as showing
build or source-tag drift. The human directed that robust versioning be tracked
as future work; do not modify frozen sensor code under this intake.
<!-- GROUND_TRUTH: ../wintap/wintap/core/etl/extract/HostSerializer.cs §GetSendableHost; ../wintap/Directory.Build.props §VERSIONING; ../wintap/.github/workflows/release.yml §Version from tag -->

**Likely next step:** When sensor development is reopened and explicitly
authorized, design an end-to-end identity contract tying build-produced version
metadata to the immutable source tag/commit and the values emitted in the sensor
data feed. Reconcile package/product version, assembly identity, data-contract
compatibility, and any S3 path partition before choosing a representation or
changing code.

## Design questions

- Which identities are needed, and how do they relate: product/package release,
  build number, source tag/commit, frozen assembly binding identity, and a
  DBT-facing data-contract/schema version? Which belong in `raw_host`, package
  metadata, source provenance, and/or the S3 path?
- How can generated build metadata make the host feed report the exact source tag
  and commit used for that binary, rather than the frozen `AssemblyVersion`? How
  should Wintap and Lintap emit equivalent, verifiable identities?
- What data-contract bump rules apply to physical Parquet schema, field
  semantics/content, partition/key layout, or other DBT-relevant changes,
  including additive fields and producer-only changes?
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
- Given that the current sensor code is frozen, what future approval/release
  boundary is required before adding or changing host-feed version fields?

## Completion criteria

- A cross-repo contract defines product/build/source/data-contract identities,
  bump rules, ownership, and their relationships.
- Release artifacts can be traced to immutable source tags/commits, and the
  corresponding identity is emitted in the host feed and verified against build
  provenance; Wintap/Lintap behavior is consistent.
- A versioned S3 path is specified with backward-compatible treatment of existing
  data and clear Wintap/Lintap parity requirements.
- DBT source discovery and normalization support overlapping versions during a
  staged rollout and define behavior for unknown or unsupported versions.
- Roll-forward, rollback, late-arrival, compaction, historical query, and eventual
  old-version retirement scenarios are covered by a migration plan.
- Tests and operator visibility can detect path/metadata disagreement and prove
  mixed-version ingestion.

## Disposition

This is a provisional medium-priority identity and compatibility intake. Sensor
code is frozen; this TODO is not authorization to modify it. It does not select
an S3 path shape, define concrete version/bump rules, change DBT behavior, or
authorize source, build, configuration, or feed changes. Relevant current context includes
[[wiki/workflow/package-release-versioning]] for package identity and
[[wiki/component/sensor-upload-cache-pipeline]] for the current raw-sensor S3
layout. The HostActivity view groups the currently emitted `WintapVersion` value,
but that field is not a reliable build/source version until this work is designed
and authorized.

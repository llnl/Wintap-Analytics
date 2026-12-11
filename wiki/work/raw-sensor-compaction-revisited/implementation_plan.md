---
title: "Implementation Plan: Raw Sensor Compaction"
type: concept
confidence: medium
grounded_by:
  - wiki/work/raw-sensor-compaction-revisited/design.md
  - wiki/work/raw-sensor-compaction-revisited/schema-contract.md
  - wiki/work/raw-sensor-compaction-revisited/verification.md
policy: agent-editable
last_validated: 2026-12-10
repo_scope: cross-repo
implementation_area: data-pipeline
event_domain: cross-domain
audience: developer
status: draft
source_paths: extras/raw-sensor-compact; wintap_dbt
tags: [feature-work, implementation-plan, compaction]
---

# Implementation plan

## Delivered

- [x] RC-01: fixed 26-family contracts and independent schema/value/NULL oracles.
- [x] RC-02: local hourly Parquet consolidation, no-overwrite and retained-source checks.
- [x] RC-03: direct S3 writer and bounded process/network/file/pidstat fidelity;
  accepted tested scope, not exhaustive historical certification.
- [x] RC-04: explicit compacted-only reader; no name union, raw mixing or entity/coordinator.
- [x] RC-05: neutral local sizing/reader benchmark and bounded matched 1/2/4-worker
  S3 qualification. Broader many-small-file reader benefit remains unmeasured.
- [x] RC-07: simplified CLI/legacy removal, diagnostics and compacted-only Make targets.
- [x] Throughput revision and original 269-hour catch-up/recovery verified.
- [x] Real-hour full DBT build: 54 models, 97 tests and two hooks passed.
- [x] Retry-only source `8e8bcfa` isolated, tested and pushed; v7 bundle published.
- [x] Incremental inventory preserves prior source facts and receipts; cutoff December 9 05 UTC.
- [x] V7 isolated-hour and four-worker milestones verified.

## Active closeout

- [x] Move default durable state beside compacted data; dataset-local disposable
  results, explicit version-window relocation excluding claims and compatibility
  for preserved historical documents. Remote relocation remains a manual gate.

- [x] Standalone `create-compact-db` local view-only catalog builder, manual
  publication/reader commands and local tests; remote reader gate remains manual.
- [x] Enable Hive partition pruning with contract-compatible VARCHAR partition
  types and explicit EC2 instance-role authentication by default.

- [x] Freeze narrow five-second boundary allowance for new checkpoint rounds;
  bounded automatic upload timing/version investigation and concise findings.

- [x] Lightweight read-only `progress` with whereabouts, next action and bounded
  UTC-hour receipt bar; no output/raw scans or claims.

- [x] Implement S3 checkpoint continuation and exclusive ownership per
  [[wiki/work/raw-sensor-compaction-revisited/checkpoint-design]]. Preserve the
  currently running legacy round; migration occurs only after final verification.
- [ ] Human Linux/migration/real checkpoint-round acceptance.

- [x] Integrate reusable catch-up into the PyUtil source tree with `uv run`, concise
  GO/NO-GO step summaries and file-based detailed evidence; parent local suites pass.
  Retain per-round operational state outside Git and all safety checks.
- [ ] Human Linux qualification and a real source-tree successive round.

- [x] Reusable manual continuation: verify the preceding completed attempt, preserve
  inherited source facts, and extend only newly closed hours across successive rounds
  without code/allowlist edits. Same compactor/resources; no scheduling or cleanup.

- [x] Tactical manual continuation launcher: accept a fresh attempt/frozen cutoff,
  reuse exact reviewed v7 inventory, and preserve prior v7 receipts. Human-operated
  only; unchanged compactor pin/resources, no scheduling or automatic cleanup.
- [x] Human EC2 setup passed; manual ten-hour continuation through December 9
  15 UTC exclusive completed in 10m55s. Prior 322 source identities unchanged.

- [x] Verify final 35-hour invocation and all 322 inventoried hours; aggregate reported
  rows match at 1,564,867,947. Raw retained.
- [x] Consolidate documentation; review test-fixture deduplication in isolated candidates
  with regression coverage retained. Candidate cleanup is not deployed.
- [ ] Confirm durable required evidence, then provide narrowly scoped obsolete-launcher cleanup.
- [x] Record final outcome and promote durable completion facts without iteration logs.
- [x] Publish both final censuses durably with readback checks; receipts/markers retained.

## Deferred / separate authorization

- RC-06 raw deletion: deferred; raw remains retained.
- Cron scheduling and automatic partial-output recovery.
- Reusable parameterized operational launcher and reconciliation request reduction.
- DBT hourly-manifest publication/consumption: [[wiki/work/hourly-compaction-manifests/brief]].
- Broader Analytics DuckDB upgrades, sensor/.NET dependency changes and new schema releases.

## Acceptance boundaries

One writer per family/hour; fixed contract and raw-only input; supported values,
NULLs and multiplicity preserved; no whole-COPY retry or silent overwrite. Production
S3 verification is metadata/identity based, not full payload equivalence. SDK counters
exclude httpfs/retry traffic; write caps are post-COPY checks. Child deadlines do not
guarantee an end-to-end launcher deadline. Detailed evidence and retained audit
references are in [[wiki/work/raw-sensor-compaction-revisited/verification]].

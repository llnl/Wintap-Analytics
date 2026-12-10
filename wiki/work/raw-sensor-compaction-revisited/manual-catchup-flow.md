---
title: "Manual catch-up: steps, state and S3 scan map"
type: workflow
confidence: medium
grounded_by:
  - wiki/work/raw-sensor-compaction-revisited/verification.md
  - ../Wintap-PyUtil/extras/raw-sensor-compact/src/raw_sensor_compact/s3_compaction.py
  - ../Wintap-PyUtil/extras/raw-sensor-compact/src/raw_sensor_compact/catchup/cli.py
  - ../Wintap-PyUtil/extras/raw-sensor-compact/src/raw_sensor_compact/catchup/regular.py
policy: agent-editable
last_validated: 2026-12-10
repo_scope: cross-repo
implementation_area: data-pipeline
event_domain: cross-domain
audience: mixed
status: draft
source_paths: wiki/work/raw-sensor-compaction-revisited; extras/raw-sensor-compact
tags: [compaction, operations, drawio, workflow, s3]
---

# Manual catch-up infographic

**Legacy explicit-workdir flow:** this diagram remains useful for the running old
round. The new default S3 checkpoint workflow is documented in
[[wiki/work/raw-sensor-compaction-revisited/checkpoint-design]]; it removes manual
predecessor selection and historical scans. Do not update a running checkout.

Open [the editable Draw.io diagram](manual-catchup-flow.drawio) in diagrams.net
or a Draw.io editor. Four columns show **prepare → inventory/review → run → verify**;
the lower lanes show local files, S3 prefixes and scan behavior.

The diagram describes PyUtil's source-tree `raw-sensor-catchup` CLI, not the
separate DBT-manifest feature. Run `uv run --locked raw-sensor-catchup` from
`extras/raw-sensor-compact/`. Analytics hosts this diagram; PyUtil owns the runner
and compactor. Code is committed; per-round configuration and evidence remain
outside Git. Each command prints a short summary and retains detailed evidence
in files; `--json` is optional.

## What makes the workflow complicated

- **Inventory is not just discovery:** it authenticates preceding manifest chains,
  checks batch completion and receipts, scans current destination identities, then
  lists new raw hours and refreshes the combined destination/receipt view.
- **Run repeats safety checks:** certified hours are skipped, selected fresh raw
  hours are re-listed, and DuckDB reads metadata/payload before validating output.
- **Verify is another census:** all output/receipts are checked again. Its local
  `final-verification.json` is required as evidence for the next regular round;
  S3 upload of that report is not a continuation gate.
- **Historical raw is not re-listed.** Inherited source identities rely on the
  human guarantee that closed upload-time partitions do not change. Destination
  checks and receipt GETs still span historical scope.

These repeated checks are real operational work, not a single incremental scan.
The diagram intentionally makes that overhead visible. It does not claim exact
HTTP request counts, payload equivalence or a strict end-to-end launcher deadline.
<!-- GROUND_TRUTH: ../Wintap-PyUtil/extras/raw-sensor-compact/src/raw_sensor_compact/catchup/core.py §inventory_command; §source_recheck_before; §run_tasks; ../Wintap-PyUtil/extras/raw-sensor-compact/src/raw_sensor_compact/catchup/regular.py §validate_chain; §verified_baseline; ../Wintap-PyUtil/extras/raw-sensor-compact/src/raw_sensor_compact/catchup/verify.py §verify. -->

Current acceptance and limitations: [[wiki/work/raw-sensor-compaction-revisited/verification]].
Session lessons: [[wiki/work/raw-sensor-compaction-revisited/retrospective]].

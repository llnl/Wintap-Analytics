---
title: "Verification: Hourly Compaction Manifests"
type: concept
confidence: medium
grounded_by:
  - wiki/work/hourly-compaction-manifests/brief.md
  - wiki/work/hourly-compaction-manifests/implementation_plan.md
policy: agent-editable
last_validated: 2026-12-09
repo_scope: cross-repo
implementation_area: data-pipeline
event_domain: cross-domain
audience: developer
status: draft
source_paths: wiki/work/hourly-compaction-manifests/verification.md
tags: [feature-work, verification, compaction, manifest, dbt]
---

# Verification: Hourly Compaction Manifests

## Test Commands

Commands were run in the PyUtil checkout during implementation and final review
(2026-12-09). These are development checks, not remote S3 or 14-day performance
qualification.

## Manual Checks

- Source-path inspection established the present family/hour task and DBT preflight
  behavior; see `references.md` and `design.md`.
- Human-reported remote observation: 24-hour run about 6.5 minutes total, about
  4.5 minutes in initial phase, on-prem-to-S3. Not independently measured by this agent.
- HostActivity `partition_status.py` discovers event/day/hour presence by listing both
  `raw_sensor_root` and `compacted_root`; it does not consult manifests. `s3_source.py`
  and `telemetry_explorer.py` discover and scan raw input directly. Host inventory and
  related exploration use raw roots. These are unchanged and may present a different
  view of completeness from manifest-backed DBT.

## Results

- `uv run --project extras/raw-sensor-compact --locked pytest -q extras/raw-sensor-compact/tests` — **90 passed, 2 skipped** in final review.
- `uv run --project . pytest -q tests/test_compacted_inputs.py::test_compacted_manifest_required_and_tail_resolution tests/test_compacted_inputs.py::test_asserted_empty_compacted_window_builds_selected_models -x` — **2 passed** after adding DBT checks for run/source identity, shard inventory shape, and summary counts.
- `uv run --project . pytest -q tests/test_compacted_inputs.py -x` — **13 passed**, including compacted build, malformed/schema contract rejection, empty windows, and tail/interior-gap behavior; rerun in final review.
- `uv run --project . pytest -q tests/test_dbt_config_contract.py` — **19 passed**.
- `uv run --project . pytest -q` — **288 passed** in final review.
- `uv run --project extras/raw-sensor-compact --locked ruff check extras/raw-sensor-compact/src/raw_sensor_compact extras/raw-sensor-compact/tests` and `ruff format --check` — passed.
- Python compilation passed for changed PyUtil Python sources/tests.
- DBT parse passed with `WINTAP_DBT_DATASET`, `WINTAP_DBT_DATABASE`, `WINTAP_DBT_START_DAY`, `WINTAP_DBT_END_DAY`, and `WINTAP_DBT_INPUT_MODE=compacted` set, plus compacted mode/completeness vars.
- S3 fake-client checks cover inventory digest determinism/sensitivity and create-only idempotent publication. There is no S3 DBT manifest resolver test or S3 historical output footer/schema validator.
- Read-only local historical assessment validates existing output footer schema/contract, observes source/destination inventory and refuses to publish without durable historical evidence. It must not be treated as backfill qualification. S3 assessment is bounded listing-only and explicitly reports that object schemas were not validated.

## Known Gaps

- No durable distributed outcome receipts/aggregation. Manifest finalization is a single
  all-family invocation and rejects `skipped_existing` outcomes.
- Historical manifest publication is intentionally absent: legacy output/source
  listings cannot prove original family outcomes or a common source snapshot. S3
  historical output schema validation is absent as well.
- DBT manifest resolution is implemented/tested against local filesystems only. S3
  manifest reads and S3 exact-file scans are unverified; current resolver uses DuckDB
  `glob`/`read_text` and must not be represented as qualified for S3.
- No instrumented request-count benchmark, approved 14-day target, or remote
  qualification.
- DBT manifest inventory/state uses persistent DuckDB tables keyed by invocation and
  on-run-end cleanup; crash cleanup and concurrent invocation behavior need review.
- Publication is create-only at one deterministic hour key, not immutable generations
  plus a current-generation pointer. Conflicting re-finalization fails closed.

## Follow-Ups

Complete unchecked items in `implementation_plan.md`, especially durable worker
evidence, evidence-gated historical recovery, S3 DBT resolution, crash/concurrency
safety, broad tests, and performance qualification. Do not cut over compacted DBT for
legacy hours until qualified manifests are provisioned.

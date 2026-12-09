---
title: "Dev Handoff: Hourly Compaction Manifests"
type: concept
confidence: medium
grounded_by:
  - wiki/work/hourly-compaction-manifests/brief.md
  - wiki/work/hourly-compaction-manifests/design.md
  - wiki/work/hourly-compaction-manifests/implementation_plan.md
  - wiki/work/hourly-compaction-manifests/verification.md
policy: agent-editable
last_validated: 2026-12-09
repo_scope: cross-repo
implementation_area: data-pipeline
event_domain: cross-domain
audience: developer
status: draft
source_paths: wiki/work/hourly-compaction-manifests/dev_handoff.md
tags: [feature-work, handoff, compaction, manifest, dbt]
---

# Dev Handoff: Hourly Compaction Manifests

## Copy/Paste Resume Prompt

> Resume hourly compaction-manifest development in `../Wintap-PyUtil` from the
> `feature/raw-sensor-compaction-revisited` branch. First read this handoff and the
> feature `brief.md`, `design.md`, `implementation_plan.md`, and `verification.md` in
> this folder. Inspect both repositories' `git status`, current branch, latest commit,
> and remotes before touching anything; do not overwrite or revert unrelated work.
> Continue from the recorded partial implementation, not from the old planning-only
> handoff. Keep compacted DBT fail-closed and do not treat the current development slice
> as production/remote qualified. Prioritize the unchecked safety/acceptance gates in
> the plan; update verification, this plan and the Analytics log as you go. Do not
> change production data or publish manifests to canonical roots without separate
> explicit authorization.

## Current checkpoint

- Feature work is committed/pushed on `feature/raw-sensor-compaction-revisited` in both
  PyUtil and Analytics. Inspect each repository's latest commit and clean/dirty status
  before resuming; unrelated local work may have appeared since this handoff.
- The work adds `raw_sensor_compact/manifests.py`, per-hour all-family finalization to
  `cli.py`, a diagnostic-only `--backfill-manifests` assessment, manifest-required
  compacted DBT resolution, exact listed-shard reads, tests, and README/wiki updates.
- The diagnostic local assessment validates discovered Parquet schema/footer contract,
  observes source/output state, and always blocks publication because legacy listings
  cannot prove original family outcomes or the common historical source snapshot. The
  S3 assessment only lists keys and explicitly does not validate output Parquet schema.
- Normal finalization handles all 26 families in one sequential invocation, binds the
  manifest to source inventory digests before/after the hour, and rejects
  `skipped_existing`. It is not a distributed task receipt aggregator.
- DBT behavior has been tested against local filesystem fixtures only. The resolver
  persists invocation-keyed inventory/state in the DuckDB file and cleans up on
  `on-run-end`; crash recovery and concurrent invocations need review. Do not claim S3
  DBT support from the writer's S3 manifest PUT support.

## Verification checkpoint

- Final review: `uv run --project . pytest -q` — **288 passed**.
- Final review: compactor package suite — **90 passed, 2 skipped**; compacted DBT integration — **13 passed**; DBT config contract suite — **19 passed**.
- Ruff check/format, Python compilation, DBT parse, and `git diff --check` passed. Rerun all checks after further edits.
- See `verification.md` for exact command context and qualification boundaries.

The first action after resume should be to rerun relevant tests and update these counts;
they describe the paused state, not necessarily the current checkout.

## Highest-priority remaining work

1. **Make source identity/evidence protocol reviewed and durable.** Current deterministic
   inventory fingerprints are measured around one all-family invocation, but separate
   workers cannot currently share/verify a coherent snapshot. Define durable sanitized
   task receipts and conflict/retry policy, including bounded identity fields.
2. **Make publication semantics complete.** Current hour key is create-only/immutable;
   it has no immutable generation plus atomic current-generation selector. Decide and
   implement generation/re-finalization semantics before relying on changed output.
3. **Implement or formally keep blocked historical backfill.** Never infer empty from
   absent output or absent current source. Publication requires retained source/task
   evidence or a separately approved reconstruction protocol. S3 historical output
   schema validation is missing.
4. **Qualify S3 DBT manifest access.** Current DBT uses DuckDB `glob` and `read_text`;
   test manifest reads, listed shard scans, path escaping, request reuse, and S3 identity
   behavior in an isolated fixture. Until then, mark S3 DBT unsupported/unqualified.
5. **Review invocation inventory safety.** Persistent DuckDB tables keyed by `invocation_id`
   are shared with threaded model cursors; test failure before `on-run-end`, retry,
   multiple invocations sharing a database, and cleanup. Avoid stale rows or deleting a
   concurrent invocation's state.
6. **Complete verification/performance gates.** Add malformed/corrupt/oversized and
   symlink/path cases, boundary/14-day tests, S3 fake-client pagination/mutation/conflict
   coverage, remote request-count and latency benchmarks, and an approved 14-day target.
   Keep full-suite, lint, formatting, docs and diff results current.

## Non-negotiable constraints

- One explicit all-family manifest per UTC hour; terminal outcome for all 26 families,
  including truly empty families.
- Compacted DBT requires valid manifests and exact listed shards; never restore legacy
  prefix discovery or fall back to raw input.
- Only an unmanifested requested tail may truncate the effective range; a missing start
  or interior gap fails. Always show requested/effective bounds and truncation.
- DBT is the only consumer to migrate. HostActivity and other direct readers are
  inventory-only; do not change them in this work.
- Never rewrite/delete compacted Parquet as part of manifest planning/backfill.
- Do not accept `skipped_existing` as finalization evidence under the current rule.
- Do not commit the pre-existing untracked PyUtil diagram
  `extras/raw-sensor-compact/raw-sensor-compaction.drawio` unless its ownership is
  established and the human explicitly wants it included.

## Main code paths

- PyUtil: `extras/raw-sensor-compact/src/raw_sensor_compact/manifests.py`
- PyUtil: `extras/raw-sensor-compact/src/raw_sensor_compact/cli.py`
- PyUtil: `extras/raw-sensor-compact/src/raw_sensor_compact/s3_compaction.py`
- PyUtil DBT: `wintap_dbt/macros/validate_source.sql`, `paths.sql`, `relations.sql`,
  and `wintap_dbt/dbt_project.yml`
- Tests: `extras/raw-sensor-compact/tests/test_manifests.py`,
  `extras/raw-sensor-compact/tests/test_s3_compaction.py`, and
  `tests/test_compacted_inputs.py`
- Docs/status: `extras/raw-sensor-compact/README.md` and this feature folder.

## Closeout

Keep plan checkboxes honest: partial/local-only is not all-platform completion. Update
`verification.md` and `implementation_plan.md`; append a concise Analytics `wiki/log.md`
entry for substantial progress. Promote stable semantics only after the source/evidence,
generation, backfill and S3/DBT gates are reviewed and verified.

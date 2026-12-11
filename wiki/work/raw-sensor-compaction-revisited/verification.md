---
title: "Verification: Raw Sensor Compaction Re-visited"
type: concept
confidence: medium
grounded_by:
  - ../Wintap-PyUtil/extras/raw-sensor-compact/src/raw_sensor_compact/s3_compaction.py
  - ../Wintap-PyUtil/extras/raw-sensor-compact/tests/test_s3_compaction.py
  - ../Wintap-PyUtil/extras/raw-sensor-compact/src/raw_sensor_compact/catchup/cli.py
  - ../Wintap-PyUtil/extras/raw-sensor-compact/tests/catchup/test_regular.py
  - ../Wintap-PyUtil/extras/raw-sensor-compact/scripts/rc05_benchmark.py
  - wiki/tool/raw-sensor-compaction.md
policy: agent-editable
last_validated: 2026-12-10
repo_scope: cross-repo
implementation_area: data-pipeline
event_domain: cross-domain
audience: developer
status: draft
source_paths: extras/raw-sensor-compact; wintap_dbt
tags: [feature-work, verification, compaction, parquet, s3]
---

# Verification

## Current disposition

**All 332 inventoried hours are verified complete.** The latest frozen exclusive cutoff
is `2026-12-09T15:00:00Z`, including December 9 14–15 UTC. Final read-only verification
matched frozen source identities, receipts and fresh destination identities for every
hour. Raw remains retained. No cron or automatic cleanup is installed.

Final totals: **823,441 source files / 38,548,469,755 bytes → 4,040 output shards /
12,290,606,917 bytes**, with **1,662,353,827 reported rows** matching on both sides.
This is receipt/metadata assurance, not an exhaustive payload-equivalence scan.

| Implementation | Accepted purpose |
| --- | --- |
| `f82b8ce` | Parallel metadata/throughput revision; original catch-up receipts. |
| `22631c5` | COPY diagnostics and compacted-only DBT entry points; v6 receipts. |
| `8e8bcfaf0e413288cf268ae9cd2b272c9829f2e0` | Bounded HTTP/S3 request retries; current v7 pin. |

Operational configurations, exact inventories, receipts and reports are outside
Git. The current manual runner is integrated into PyUtil's source tree; historical
bundles remain retained evidence, not the deployment path. The published v7 bundle
has 11 objects / 614,334 bytes; all readback
bytes matched. The original v6 manifest is immutable and remains usable as evidence.

## Accepted verification

### December 10 source-tree integration

### S3 checkpoint successor

December 11 durable-state refinement: default state is dataset-local
`compaction-state/`; disposable results use `compaction-tmp/`. Explicit relocation
copies legacy state bytes, validates latest bindings and excludes claims, including
claims deleted during the selected recovery window. Tests cover intact/deleted
state, explicit-window requirement, no-overwrite conflicts, idempotent reruns,
pointer-last publication, old-path redirection and a verified new-only successor.
No remote recovery or telemetry mutation was executed during implementation.
Commands: `uv run --locked pytest -q` — **170 passed, two skipped**;
`uv run --locked ruff check src/raw_sensor_compact/catchup tests/catchup --ignore E501`
and both repository diff checks passed.

View-only catalog bonus: `create-compact-db` builds a local catalog and prints,
but does not execute, publication and reader initialization. Local tests verify
no physical tables/secrets, matching stored/path partition values, new-hour discovery through
read-only attachment, no-overwrite, empty-catalog refusal and CLI guidance.
Hive discovery is enabled with VARCHAR `dayPK`/`hourPK`; EXPLAIN confirms file
filters and scanning one of two files. Default secret SQL explicitly uses the EC2
instance credential chain; explicit profiles retain shared-file selection.
`uv run --locked pytest -q`: **163 passed, two skipped**. Ruff for the new module
and tests excluding long lines passed. No remote build/publication/attachment run;
these remain human-operated acceptance steps, not implied certification.

Boundary-tolerance refinement: new checkpoint configs freeze a five-second
per-partition-close allowance. Both pre/post source rechecks preserve that deadline
and still reject changed identities; old configs are not upgraded. Automatic
exception investigation uses bounded HEAD timestamp/version reads and concise
family/hour timing findings, with exact object evidence outside the wiki.
Parent tool suite: **159 passed, two skipped**; Ruff excluding retained long lines
and diff checks passed. Tests cover 0/1/5/6-second and one-hour delays, successful
receipt verification, changed-object rejection, old-config strictness and bounded
metadata failures. No sensor changes, remote probes or state changes performed
during implementation; the previously inspected one-second boundary crossing is
the motivating evidence, not proof of a sensor defect.

Read-only `progress` adds current workflow position, next command and a scaled UTC
receipt bar (24 hours by default, maximum 96). It reads latest checkpoint/active
metadata and bounded concurrent receipt GETs, not raw/output trees; no source-pin
preflight, claim or remote writes. Receipts are advisory metadata, not fresh output
certification; an operation marker cannot distinguish running from interrupted.
Tests cover request counts/no LIST/no writes, incomplete preparation, command
recovery and receipts awaiting checkpoint publication. Parent tool suite:
**152 passed, two skipped**; Ruff excluding retained long lines passed. No remote
execution. Receipt body sizes/network still affect runtime.

Default-cutoff refinement: `prepare` now defaults to the current UTC hour boundary
without the previous five-minute buffer; no cutoff option is required. Tests cover
minutes 0/1/4/5/59, midnight rollover, already-caught-up state and open-hour refusal.
Source LastModified admission remains unchanged. Parent tool suite: **149 passed,
two skipped**; Ruff excluding retained long lines passed. No remote state changed.

Implemented default S3-authoritative continuation alongside unchanged explicit
legacy workdir commands. Immediate checkpoint admission, new-interval-only
destination/source scope, exclusive round/command claims, portable local cache,
explicit recovery, migration and historical audit are covered by ten new tests.
Two successive rounds do not visit historical hour prefixes; stale pointer and
immutable-evidence conflicts fail, publication interruption is retryable, and two
hosts/concurrent commands fail before dispatch.
PyUtil implementation commit: `6eec0f0` on the existing feature branch.

Parent commands/results:

- Tool: `uv run --locked pytest -q` — **143 passed, two skipped**.
- PyUtil root: `uv run --locked pytest -q` — **288 passed**.
- Tool Ruff excluding retained long lines, CLI help and `git diff --check` — passed.

No AWS calls, migration or EC2 changes performed during this implementation. The
human is completing a legacy run; do not update that checkout mid-run. Migration
requires its successful final report and stopped workers, rechecks legacy evidence
once, then publishes the checkpoint anchor. Human Linux qualification and a real
checkpoint round remain pending. No expiry, automatic takeover/deletion or storage
fencing against incorrectly asserted stopped workers is claimed. Historical
immutability/checkpoint trust replaces routine recursive verification deliberately.

Operator feedback exposed an opaque previous-output check: local preparation GO
was confused with inventory readiness, and a failed whole-tree destination scan
discarded its mismatch details. The reporting repair explicitly limits preparation
GO to local configuration, retains failure evidence in the new workdir's
`diagnostics/`, reports example paths/counts and distinguishes entries at/after the
previous cutoff. It does not relax certification or authorize deletion. Parent tool
suite: `uv run --locked pytest -q` — **132 passed, two skipped**. No remote
diagnosis performed; the operator's actual mismatching paths remain unknown.

Follow-up adds a bounded plain-text failure review, grouping unmatched output by
UTC hour/family/file counts, and up to 24 read-only receipt-owner lookups. The local
`review` command can summarize old failure JSON without source-pin preflight or S3
access, so the existing failed workdir remains usable after source updates. At most
ten hour rows are printed; full evidence is retained. Receipt owner labels are not
certification. Parent tool suite: **133 passed, two skipped**; Ruff excluding
retained long lines passed. No remote execution or scope relaxation.

Parent independently ran:

- PyUtil root: `uv run --locked pytest -q` — **288 passed**.
- `extras/raw-sensor-compact/`: `uv run --locked pytest -q` — **131 passed,
  two skipped**. Includes successive synthetic rounds with distinct source commits,
  prepared configurations, chain/receipt rejection, pending/partial-output status,
  concise summaries and empty-batch handling.
- PyUtil `git diff --check` — passed.
- Source committed as `d210450d961fa91e3a63dad038947a1b9eb56a95` on the existing
  feature branch. Post-commit local `checkout()` preflight passed against actual
  clean tracked HEAD; unrelated untracked diagram preserved.

The single `raw-sensor-catchup` entry point replaces external scripts and interpreter
exports. Default summaries distinguish GO, NO GO and INCOMPLETE; optional `--json`
preserves detailed review. Source preparation pins actual clean tracked HEAD; exact
historical receipt pins remain unchanged. No raw/schema/compactor changes, manifest
finalization, AWS calls or EC2 processing were performed in this qualification.
Linux local tests and an actual subsequent round remain human acceptance gates.

| Gate | Evidence and scope |
| --- | --- |
| Fixed contracts | All 26 families have independent synthetic schema/value/NULL/multiplicity oracles; DuckDB 2.0.0. This is not exhaustive historical producer certification. |
| Direct S3 fidelity | Bounded process/network/file/pidstat source-projection comparisons passed bidirectional `EXCEPT ALL`; TCP/UDP and two independent pidstat hours qualified. Seventeen sampled producer schemas matched projections. |
| Initial worker scaling | Matched four-hour experiment: 1/2/4 workers took 298.583/161.804/80.291 seconds; exact parallel/serial multisets matched. One trial per count, not a general scaling benchmark. |
| Original catch-up | All 269 hours through December 7 00 UTC exclusive verified against frozen source identity, complete receipts and current output: 555,221 files / 25,294,569,717 bytes → 3,195 shards / 8,184,439,074 bytes; reported rows matched at 1,130,246,376. |
| Original throughput | V4: 112 untouched hours in 1,152.38 seconds with 12 workers, about 324 files/s. V5: five partial-hour rebuilds in 203.42 seconds. Different host/profile from current v7. |
| Compacted-only DBT | Full synthetic builds passed. Verified real December 4 05 UTC hour: 54 models, 97 tests, two hooks passed; selected scans excluded raw/other-hour inputs. Wider-window evidence is separate. |
| Wider DBT window | Identical 138-hour compacted-only builds succeeded onsite and on c8g.48xlarge. Fresh EC2 peak RSS was approximately 242.2 GiB: substantial downstream model-memory demand, not compactor memory demand. |
| Retry-only source | Clean-baseline qualification: 83 compactor tests passed; alternate environment 79 passed / two skipped; main repository 287 passed; offline lock and diff checks passed. Only three retry-owned files committed/pushed. |
| V7 launcher | Parent independently ran `python3 -m unittest -q test_catchup` against isolated retry source: 84 passed in 23.681 seconds. Compilation, shell syntax, checksum and EC2 setup tests passed. |
| V7 inventory | 314 prior source records unchanged; eight new hours appended; 282 complete / 40 pending. Pending 173,170 files / 8,660,374,703 bytes. No blocked tasks, unknown routes or output conflicts. Manifest digest independently verified. |
| V7 isolated hour | December 7 13 UTC: 3,810 files / 152,462,678 bytes → 12 shards / 44,150,719 bytes; 6,578,605 reported rows matched; 177.86 seconds. Receipt/output/batch marker verified. |
| V7 four workers | December 7 14–17 UTC: 15,547 files / 666,952,689 bytes → 49 shards / 194,758,606 bytes; 27,874,413 reported rows matched; 189.95 seconds. All four receipts/output/batch marker verified. Peak sampled aggregate RSS 1.47 GiB; minimum available memory 12.39 GiB. |
| Final v7 batch | Remaining 35 hours completed in 1,885.44 seconds (31m25s): 153,813 files / 7,840,959,336 bytes → 487 shards / 2,458,595,244 bytes; 308,983,323 reported rows matched. Completion marker verified. Peak sampled compactor RSS 1.71 GiB; minimum available memory 12.23 GiB. |
| Final census | Read-only verification completed December 9 at 14:41 UTC in 18.91 seconds: 322/322 receipts and fresh destination identities matched; no failed hours. Used the authorized verification profile, without relisting old raw. |
| Latest manual round | Ten hours (December 9 05–14 UTC) completed in 654.93 seconds (10m55s): 44,366 files / 2,363,687,902 bytes → 138 shards / 751,934,976 bytes; 97,485,880 reported rows matched. Peak sampled compactor RSS 2.06 GiB. All 322 inherited source identities unchanged. |
| Latest census | December 9 at 15:57 UTC: 332/332 receipts and fresh output identities verified in 22.91 seconds, no failed hours; aggregate reported rows and per-family counts matched. No old raw relisting. |

V7 incremental raw listing used 162 pages / 35,754 objects; total inventory listing
was 3,722 pages / 39,108 objects, including destination route probes. There were
6,913 destination routes. Reconciliation request-count optimization remains open.

## Failures resolved; limitations retained

Reusable manual continuation candidate passed **106 parent tests in 15.108 seconds**
against the accepted isolated source pin, including two successive synthetic rounds
without future identity/count edits. Per-round configs are outside the immutable
bundle; inherited receipts are task-bound to authenticated persisted manifest chains.
Baseline receipt/output verification precedes new raw listing. Chain depth is bounded
to 64 manifests. No scheduler, cleanup, COPY replay or source-pin change.
Parent read-only bootstrap review verified all 332 actual baseline tasks, unchanged
output identities and matching 1,662,353,827 reported rows; no errors. This exercised
the reusable candidate's baseline verifier against real retained state without raw
relisting. Linux setup and new-round processing remain human-operated acceptance.
Published 17 reusable bundle objects; all readbacks matched. Manifest file hash:
`6466bc571f6226264b8ed1a1245e3f9c5b58c136fa8d81ca0c199b02958cca48`.

Tactical manual continuation candidate: parent independently ran
`python -m unittest -q test_catchup test_continuation test_verify` with an explicit
isolated accepted-source path: **101 passed in 14.885 seconds**. Bash syntax and
all candidate checksums passed. New read-only verifier checks each family's reported
row counts and reconciles the inherited 322-hour totals. No new compactor code,
automatic cleanup or scheduling. Human EC2 local-only setup subsequently passed.
Published 15 objects under the external operational bundle prefix
`__temporary__/raw-sensor-compaction/manual-continuation-20261209/bundle/`;
all readbacks match. `SHA256SUMS` hash:
`525f5165b6e410004eb7245a43f15e20766992dc8b28e3a084919e623ddcfd36`.
EC2 setup exposed one stale test assertion against the template cutoff. Test-only
fix accepts a valid configured cutoff at/after the baseline. Parent reran all 101
tests with a prepared 15 UTC cutoff: passed in 15.356 seconds. Two patch objects
published/readback verified under `manual-continuation-20261209/test-fix-1/`.
No operational configuration, launcher or compactor change.

Cleanup candidate review: shared receipt-test setup removes duplication without
changing assertions; package README retry text is shorter. Worker reports 84 harness
tests, 79 compactor tests (two skipped) and 287 main tests passed. Parent reviewed
both diffs. Candidates remain isolated; the published bundle and active source pin
are unchanged.

- V6 tests depended on a developer-machine fixture and macOS paths. Portable
  bundled fixtures and path resolution fixed EC2 setup; shipped Linux acceptance
  is required for future releases.
- Three v6 waves suffered HEAD timeout/SSL COPY failures. The old request policy
  allowed four seconds and no retries. V7 permits two DuckDB request retries and
  three total SDK attempts, with timeout headroom. The successful v7 wave does
  not prove retries occurred or establish every earlier failure's root cause.
- Progress uploads returned HTTP 400; one repaired hour had a valid receipt despite
  exit 2. V7 uploads bounded immutable snapshots instead of streaming mutable files.
  A body/content-length race is a candidate explanation, not confirmed remote cause.
- Recovery also required preserving a leftover local spill directory before retry.
  Certified hours were never deleted. Partial hours 04, 07 and 11 UTC were cleared
  under explicit approval; 04 UTC was archived first, the others were not.
- Production S3 validation checks schema, source partitions, row-group counts and
  source/output identity, not unconditional decoded payload equivalence. Exact
  multiset comparisons are bounded qualification tools. Counts alone are not value proof.
- SDK counters exclude DuckDB HTTP requests and physical retries. Output limits
  are post-COPY acceptance checks, not hard transfer/write caps.
- Child process groups have enforced task/run deadlines; synchronous launcher SDK
  calls/uploads may extend invocation elapsed time. No strict end-to-end one-hour
  launcher cap is claimed. HTTP timeout is configured once, not recomputed per request.
- Local shard/reader benchmarks were neutral: one approximately 96-MiB synthetic
  input, 64/128/256-MiB targets, no many-small-file benefit proof. Retain 128-MiB
  target and default row groups. Other Analytics DuckDB upgrades and DBT manifests
  are separate work.

## Retained audit evidence

The operational state prefix `__temporary__/raw-sensor-catchup/state/acme5-20261125`
retains shared per-hour receipts, attempt inventories, progress and batch markers.
Final original verification and cleanup records include:

- `final-verification-20261207.json`: original 269-hour verification.
- `archive-deleted-20261207.json`: five-hour recovery archive removed after verification.
- `qualification-cleanup-20261207.json` and `older-qualification-cleanup-20261207.json`:
  156 qualification objects / 38,796,670 bytes removed, separate from that archive.
- `h07-partial-deleted-20261208.json` and `h11-partial-deleted-20261208.json`:
  exact partial-output cleanup audits. Hour 04 archive/cleanup evidence is retained
  under its separate recovery prefix.

No raw or certified output deletion occurred. Old EC2 launcher directories still
require retention-safe cleanup after needed configuration, inventory and audit
evidence are confirmed durable. The human's standing partial-output deletion and
manual-retry approval applies to this batch only, not future sessions or automation.

Final censuses are durably retained as `final-census-20261209.json` under the v7
and latest manual attempt state prefixes; readbacks matched. Receipts and batch
markers remain retained in S3. Local launcher cleanup remains pending until
configuration dependencies and evidence retention are checked.
Session lessons: [[wiki/work/raw-sensor-compaction-revisited/retrospective]].

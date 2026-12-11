---
title: "S3 checkpoint catch-up design"
type: concept
confidence: medium
grounded_by:
  - ../Wintap-PyUtil/extras/raw-sensor-compact/src/raw_sensor_compact/catchup/core.py
  - ../Wintap-PyUtil/extras/raw-sensor-compact/src/raw_sensor_compact/catchup/regular.py
  - ../Wintap-PyUtil/extras/raw-sensor-compact/src/raw_sensor_compact/catchup/checkpoints.py
policy: agent-editable
last_validated: 2026-12-10
repo_scope: cross-repo
implementation_area: data-pipeline
event_domain: cross-domain
audience: developer
status: draft
source_paths: extras/raw-sensor-compact
tags: [compaction, checkpoint, operations, s3]
---

# Authorized implementation direction

Human approved S3-authoritative checkpoints and automatic predecessor discovery.
The current legacy catch-up is running: do not change its checkout or remote state.
Migrate only after its final verification, with explicit confirmation old workers
are stopped. The new namespace must coexist with legacy attempts/receipts.

- Immutable completion checkpoints describe each round's new interval, evidence,
  contract, predecessor reference and cumulative totals. Routine admission reads
  only the immediate checkpoint; historical certification is trusted, not replayed.
- One conditionally updated latest-complete pointer is authoritative. Directory
  timestamps are not completion evidence.
- S3 stores frozen config, new-hour inventory, verification and short summaries;
  local cache/spill is reconstructable scratch, not the history authority.
- Atomic exclusive dataset claim spans manual commands. A second host fails fast.
  No automatic expiry/takeover: explicit stopped-worker confirmation is required
  for recovery. Per-command ownership must also prevent simultaneous dispatch.
- New-interval-only destination checks retain no-overwrite, fixed schemas, source
  identities, receipts and bounded COPY behavior. Full audits are explicit.
- Existing `--workdir` legacy commands remain available during migration; default
  commands discover S3 state and require neither WORK nor PREVIOUS variables.

## Acceptance gates

- [x] Immediate-checkpoint validation rejects corrupt/wrong-scope pointers.
- [x] Two hosts and concurrent commands cannot both dispatch; stale claims require
  explicit recovery, never expiry.
- [x] Publication crash points are resumable without pointer regression or evidence
  overwrite; release only after checkpoint/latest publication.
- [x] Two successive rounds list only new source/output hours; history size does
  not increase routine verification scope.
- [x] Reconstruct local cache from S3; preserve legacy behavior/tests.
- [ ] Human completed-run migration, Linux setup and real new round acceptance.

## Implemented protocol and limits

### Dataset-local durable state (December 11 refinement)

Canonical state now lives at `acme/acme5/20261125/compaction-state/`, a sibling of
`raw_sensor/` and `compacted/`. It retains receipts, inventories, batch evidence,
checkpoints, configs, diagnostics and summaries. Disposable new-round progress
results use `acme/acme5/20261125/compaction-tmp/`; local cache/spill stays local.
The bucket-level temporary prefix is no longer a write target for default rounds.

Explicit `relocate-state --workers-stopped` copies intact legacy state or retained
versions hidden by delete markers within a human-supplied UTC window. It excludes
claims, validates latest checkpoint/config/verification bindings, preserves exact
bytes and publishes the pointer last. Partial identical copies are restartable;
conflicts stop, missing versions stop, telemetry is neither scanned nor modified.
Historical scopes/digests remain unchanged; a scoped S3 adapter resolves old logical
state references to their durable physical location. New rounds use the new scope.
No automatic fallback, takeover, restore or cleanup occurs. Old launchers must not
overlap the updated workflow; remote relocation/qualification remains human-operated.

Without `--workdir`, the CLI selects the checkpoint workflow. Explicit-workdir
commands continue to use the legacy flow. The existing shared receipt/attempt
namespace remains unchanged; `checkpoints-v1/` holds new canonical state.
Preparation combines discovery, claim and new-hour inventory; run/status/verify
remain manual gates. `history` reads latest only; `audit` explicitly walks history.
The default `prepare` interval is `[last verified cutoff, floor(current UTC time,
hour))`, without a five-minute buffer. `--latest-complete` is optional. The current
open hour remains excluded; source modifications beyond the frozen admission
deadline below still block admission. Explicit earlier cutoffs remain available.

New rounds now freeze `boundary_tolerance_seconds: 5`. Source admission is each
partition's closing hour plus five seconds; it does not extend the processing
interval or allow arbitrary delayed uploads under a later round cutoff. Older
frozen configs retain strict behavior. Rechecks use the frozen per-task deadline
and still require identical source objects. Boundary exceptions automatically
trigger bounded HEAD/version inspection (five objects, ten version entries each),
with short timing/acceptance findings and full round evidence. Metadata failures
do not change admission; uploader/clock explanations remain hypotheses.

Claims and command guards use conditional S3 creation/update/deletion. They never
expire; recovery requires `--workers-stopped`, which is a human assertion, not proof
that remote processes have stopped. A falsely asserted takeover is not storage
fencing. Opaque tokens avoid persisting machine/account identifiers. IAM-authorized
checkpoint writers are trusted; digests bind content but are not signatures.

Certified historical output is assumed immutable. Normal rounds do not detect
later historical mutation; explicit audits do. Local scratch paths are excluded
from checkpoint config fingerprints so state can be reconstructed on another host.
The checked-out source must still match the round's frozen commit.
<!-- GROUND_TRUTH: ../Wintap-PyUtil/extras/raw-sensor-compact/src/raw_sensor_compact/catchup/checkpoints.py; ../Wintap-PyUtil/extras/raw-sensor-compact/src/raw_sensor_compact/catchup/core.py §inventory_fingerprint; §audit_destination_routes -->

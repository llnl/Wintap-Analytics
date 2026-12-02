---
title: "PR Draft: Frozen Linux Alpha Attribution Milestone"
type: concept
confidence: medium
grounded_by:
  - wiki/ALPHA_KNOWN_ISSUES.md
  - wiki/work/implement-sensor-fixes-and-cleanup-test-code/alpha-candidate-return.md
  - wiki/work/implement-sensor-fixes-and-cleanup-test-code/ten-operation-consistency.md
  - ../wintap/wintap/core/infrastructure/ProcessResolver.cs
policy: agent-editable
last_validated: 2026-11-30
repo_scope: cross-repo
implementation_area: data-pipeline
event_domain: cross-domain
audience: developer
status: draft
source_paths: ../wintap; wiki/work/implement-sensor-fixes-and-cleanup-test-code
tags: [pull-request, alpha, release, freeze]
---

# PR preparation — frozen alpha

Human directed the alpha freeze on 2026-11-30 and subsequently authorized commit
and push. Further FD-lifetime, name-metadata and retry-ownership repairs are deferred.
This remains a PR body draft; commit/push does not itself open the PR.

## Proposed PR

**Title:** `Improve sensor telemetry, attribution, and test coverage; freeze Linux alpha`

**Implementation repository:** Wintap (`../wintap`).
**Proposed base:** `develop`, based on the local branch's `origin/develop` tracking.
**Publication head:** `feature/implement-sensor-fixes-and-cleanup-test-code`.
Remote state refreshed on 2026-11-30. Its divergent history was already incorporated
by squash merge #76; merge commit `8e3a2cb` reconciles that history on the existing
feature branch. Its complete tree equals frozen candidate commit `1f275f7`.
Both repositories retain their existing feature branch; no force push is needed.
This repository, Wintap-Analytics, holds the accompanying known-issues/evidence docs;
they require a companion documentation change rather than appearing in the Wintap diff.

### Summary

Full feature-branch scope (earlier work was incorporated into `develop` by PR #76;
the current incremental diff adds attribution repairs, diagnostics and alpha evidence):

- Improve process telemetry with observation timing, periodic refresh, command-line
  provenance, exec classification, executable-path evidence and exit-code capture status.
- Repair parent attribution and retry handling, reduce repeated resolver reads with
  bounded lookup reuse, and prevent live fallback from assigning a process born after
  the event.
- Make network connection identity gateway-independent and scope loopback identities
  by host; bind S3 upload attempts to the current UTC partition.
- Organize and expand Windows/Linux regression tests, mixed-sensor workloads and
  readback diagnostics; align development/CI with stable .NET 10 SDK roll-forward.
- Freeze the Ubuntu arm64 Linux alpha with reconciled source/package provenance,
  installation/restart evidence and documented release limitations. Experimental
  observers remain disabled in the packaged configuration.

### Validation

- Separate Wintappy follow-up: fixed `process_summary` fanout by enforcing one row
  per join key across host and process activity summaries, preserving aggregate
  coverage and exposing metadata conflicts. Focused regression suites pass 154 tests;
  the PyUtil change is tracked separately from this Wintap PR.
- Frozen Ubuntu arm64 source: **271/271 native tests**, **10/10 diagnostic Python fixtures**.
- Ubuntu arm64 apt/systemd installation, sensor/pidstat stop/restart and output readback
  completed on a disposable target.
- Continuous ten-operation baseline: **30/30 CALDERA execution steps**, **110/110 checked
  process lifetimes/parent edges**, **10/10 curl conversations**, clean **4.26 s** stop.
- Known failures remain: **0/10 correct-path payload Writes**, five same-shell pipe
  Writes, and stale curl name metadata in one round. These are not passing telemetry
  acceptance tests. Analysis quality-contract regression: **22/22**.

### Known issues and scope

Release-facing summary: [[wiki/ALPHA_KNOWN_ISSUES]]. Original burst qualification,
broader platform acceptance and remote delivery validation remain open. This PR does
not implement the proposed FD object-lifetime repair, exec metadata repair, retry
admission leases, closed-lifetime reuse or fork conflict-no-op prototype.

### Tested artifact

- Package: `lintap_0.1.0-alpha20261130.1_arm64.deb`
- Package SHA-256: `dfd3e2f1dd1ccea95d960ed8c6ec2fc4b68ed6abc4c59ba838460144a9fa8506`
- Collector SHA-256: `b35e79d3d95a77dbb11041c18c0e6e5dc3015dc18cf01b77fc8d93d19c18abe5`
- Source: Wintap `8f25193` plus the private frozen dirty-source manifest; packaging
  source Lintap `108a0ca`. Full provenance:
  [[wiki/work/implement-sensor-fixes-and-cleanup-test-code/alpha-candidate-return]].

## Preparation checklist

- [x] Record human freeze and top-level known issues; prepare PR narrative.
- [x] Inspect local implementation branch and tracked/untracked change inventory.
  Two commits ahead of local `origin/develop`: `318f14e` and `8f25193`.
  Post-milestone tree contains eleven modified tracked paths (462 additions/111
  deletions) and eleven untracked source/test/tool files. Counts exclude ignored files.
- [x] Reconcile candidate source and artifact manifests: 742 Wintap + 99 packaging
  files match; all eleven untracked candidate files included in frozen manifest.
  Archive 841/841 and package payload 424/424 match. Exact inclusion/exclusion lists:
  [[wiki/work/implement-sensor-fixes-and-cleanup-test-code/alpha-source-reconciliation]].
  Also select 24 ignored `lmb-02`–`lmb-13` instruction/audit files as supporting docs;
  these are outside the frozen executable source and were included in `1f275f7`.
- [ ] Review complete implementation/docs diff, privacy and generated/private artifact
  exclusions; preserve unrelated work. Convert wiki links to usable cross-repository
  URLs in the submitted GitHub body once companion documentation location is known.
- [ ] Finalize implementation and companion documentation commits when authorized;
  record the relationship between committed content and the tested dirty-source archive.
  Rebuild/retest if runtime source differs from the tested candidate.
  Implementation committed as `1f275f7`; history reconciliation `8e3a2cb` has the
  identical Git tree. No runtime source differences were introduced by the merge.
- [ ] Confirm remote base/head, push and open the PR when publication is authorized.

No additional collector changes or captures are selected by this freeze. A rebuild
need not be byte-identical to the retained package; preserve the original package's
hash and distinguish new artifacts and their validation explicitly.

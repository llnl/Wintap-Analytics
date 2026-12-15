---
title: "Alpha Source and Artifact Reconciliation"
type: diagnostic
confidence: high
grounded_by:
  - wiki/work/implement-sensor-fixes-and-cleanup-test-code/alpha-candidate-return.md
  - ../wintap/developer_docs/audits/lmb-10-alpha-candidate-wrap-up.md
  - ../wintap/.gitignore
  - ../wintap/wintap/core/infrastructure/ProcessResolver.cs
policy: agent-editable
last_validated: 2026-11-30
repo_scope: cross-repo
implementation_area: data-pipeline
event_domain: cross-domain
audience: developer
status: reviewed
source_paths: ../wintap; ../Lintap; wiki/work/implement-sensor-fixes-and-cleanup-test-code
tags: [alpha, release, reconciliation, provenance, pull-request]
---

# Alpha reconciliation — PASS

**Commit follow-through:** candidate commit `1f275f7` includes the 22 candidate
changes and 24 supporting process records listed below. Existing-feature history
merge `8e3a2cb` has exactly the same Git tree (`b5856b868627600238f154e6bd92f9ca609b8d74`).
Remote feature changes had already landed through squash merge #76. Resolved the
test-project conflict by retaining shared test links and removed two duplicate methods
introduced by auto-merge in `ExitSensor.cs`. Source equivalence remains valid. The
inventory and unstaged-state statements below describe the pre-commit reconciliation.

**The current implementation and packaging source match the frozen alpha manifest.**
No source restoration or runtime change is needed. All eleven untracked candidate
files are present and match; they must be included when the implementation commit is
prepared. The private archive and package also match their recorded hashes.

An additional **24 ignored instruction/audit documents** are outside the frozen source
manifest. Include them as supporting PR documentation using explicit paths when staging
is authorized. They are not changes to the tested executable and do not require a
rebuild. No source files, Git indexes, commits or remote branches were changed during
this reconciliation.

## Independently checked results — 2026-11-30

The manifest was read from the retained native candidate directory and its SHA-256
verified before comparison. Raw manifest and private paths remain outside the wiki.

| Comparison | Result |
| --- | --- |
| Current Wintap source vs frozen manifest | **742/742** file contents match; no missing files or executable-bit differences |
| Current Lintap packaging source vs frozen manifest | **99/99** match; no missing files or executable-bit differences |
| Current tracked Wintap binary diff vs recorded diff hash | Exact match |
| Current tracked Lintap diff vs recorded diff hash | Exact match: empty diff |
| Tracked paths outside either source manifest | None |
| Wintap nonignored untracked paths outside manifest | None |
| Frozen source archive vs source manifest | **841/841** contents and executable bits match |
| Retained `.deb` payload vs payload manifest | **424/424** file hashes match; no extra/missing regular files |
| `.deb`, source archive, source manifest, payload manifest hashes | All match recorded candidate hashes |
| Packaged collector DLL | Matches the ten-operation tested binary hash |
| Retained native test log | `Test Run Successful`, total/passed **271**, 7.5440 seconds |
| Retained Python test log | **10 tests**, `OK` |

Executable-bit comparisons use the portable Git executable distinction, not ownership
or every filesystem permission bit. Payload comparison covers manifest regular-file
contents, not package metadata equivalence or a new installation test. Existing native
logs were inspected; no tests/captures were rerun for this content-identical source.

### Hash anchors

| Item | SHA-256 / revision |
| --- | --- |
| Wintap HEAD | `8f2519386c0e97248f6345fad3887ff3ba31dc02` |
| Packaging HEAD | `108a0cabeed5c46614a6be8bee5ed57375cb3c33` |
| Wintap `git diff --binary HEAD` | `4fda40319602c696e5f25edc51a4046b75145d1b9a2b65f224fce866a37c1d47` |
| Source manifest | `d682da5555a30b07ff1380b3be4f374c83583590a72678466eb38ae3d0ed04dd` |
| Source archive | `e976f6e38d59c51464ea472cc23d191d1cb89dde11aa33c4e7bf3cd97f479392` |
| Payload manifest | `194bc1361758500f6e3f50b79abeac4d16d4fb0a8cfa276de8e9cb5e1a2d410c` |
| `.deb` | `dfd3e2f1dd1ccea95d960ed8c6ec2fc4b68ed6abc4c59ba838460144a9fa8506` |
| Packaged `Lintap.dll` | `b35e79d3d95a77dbb11041c18c0e6e5dc3015dc18cf01b77fc8d93d19c18abe5` |

## Exact post-milestone candidate inclusion list

Paths below are relative to the Wintap repository. All match the frozen source.
Already committed milestones `318f14e` and `8f25193` remain part of the proposed
comparison against local `origin/develop`.

### Eleven tracked modifications

```text
devtools/linux_mixed_candidate_run.py
devtools/linux_mixed_interval_readback.py
devtools/linux_mixed_process_readback.py
devtools/linux_mixed_sensor_soak.py
devtools/linux_mixed_trace_readback.py
tests/Wintap.Tests/AttributionTraceTests.cs
wintap/core/infrastructure/AttributionTrace.cs
wintap/core/infrastructure/DuckDbOperationMetrics.cs
wintap/core/infrastructure/EventChannel.cs
wintap/core/infrastructure/EventOwnerSelection.cs
wintap/core/infrastructure/ProcessResolver.cs
```

### Eleven currently untracked candidate files

```text
devtools/linux_mixed_output_identity_audit.py
devtools/linux_mixed_resolver_budget.py
devtools/linux_mixed_selector_replay.py
devtools/test_linux_mixed_output_identity_audit.py
devtools/test_linux_mixed_selector_replay.py
devtools/test_linux_mixed_trace_readback.py
tests/Lintap.Tests/BurstTraceControlTests.cs
tests/Lintap.Tests/ForkInsertFeasibilityTests.cs
tests/Lintap.Tests/LiveFallbackCompatibilityTests.cs
tests/Lintap.Tests/UnknownOwnerTimingContractTests.cs
wintap/core/infrastructure/ResolverBurstDiagnostics.cs
```

Retain the feasibility test and disabled diagnostic source as tested; their inclusion
does not select the rejected production proposals or enable experimental observers.

## Ignored process-document inclusion

`.gitignore` ignores `/developer_docs/`; `lmb-01` is already tracked, but all files
below are untracked/ignored and absent from the frozen source archive. Their complete
contents were read during reconciliation. Select these documentation paths explicitly
for the PR; do not force-add the whole directory, which contains unrelated work.
<!-- GROUND_TRUTH: ../wintap/.gitignore §/developer_docs/ -->

Each row identifies one file in `developer_docs/instructions/` and one in
`developer_docs/audits/` (24 files total):

| Instruction filename | Audit filename |
| --- | --- |
| `lmb-02-closed-lifetime-reuse.md` | `lmb-02-closed-lifetime-reuse.md` |
| `lmb-03-lifecycle-service-checkpoint.md` | `lmb-03-lifecycle-service-checkpoint.md` |
| `lmb-04-fork-feasibility.md` | `lmb-04-fork-feasibility.md` |
| `lmb-05-operation-loss-localization.md` | `lmb-05-operation-loss-localization.md` |
| `lmb-06-observer-sensitivity.md` | `lmb-06-observer-sensitivity.md` |
| `lmb-07-offline-observer-readiness.md` | `lmb-07-offline-observer-readiness.md` |
| `lmb-08-failed-output-identity-audit.md` | `lmb-08-failed-output-identity-audit.md` |
| `lmb-09-unknown-owner-timing-contract.md` | `lmb-09-unknown-owner-timing-contract.md` |
| `lmb-10-alpha-candidate-wrap-up.md` | `lmb-10-alpha-candidate-wrap-up.md` |
| `lmb-11-caldera-graph-coverage.md` | `lmb-11-caldera-graph-coverage.md` |
| `lmb-12-fd-redirection-and-network-coverage.md` | `lmb-12-fd-redirection-network-evidence.md` |
| `lmb-13-ten-operation-consistency.md` | `lmb-13-ten-operation-consistency.md` |

These are historical records: earlier cutoff, pending-install and next-repair wording
is superseded by later evidence and the human alpha freeze. Preserve that chronology;
the PR body and [[wiki/ALPHA_KNOWN_ISSUES]] state the current disposition.

## Exclusions and companion documentation

- Lintap's unrelated untracked `acme-ssh.sh` is absent from the tested manifest and
  remains excluded and untouched. No packaging source change is needed for this PR.
- Private manifests, source archive, packages, capture data, generated build output
  and VM-specific paths are not selected as Git additions. Retain their hashes and
  private evidence locations through the existing release procedure.
- Wintap-Analytics wiki edits are companion release/evidence documentation, not part
  of the Wintap build manifest. Their publication/privacy/full-diff review remains a
  separate preparation item; source equality does not mark that review complete.

## Reproduction procedure

1. Read the retained `source-manifest.json`; require the hash above.
2. For each repository's `files` entry, hash the corresponding current file and
   compare existence plus executable bit with the recorded `path`, `sha256`, `mode`.
3. Compare `git ls-files -z` and `git ls-files --others --exclude-standard -z` with
   the manifest sets. Check `git diff --binary HEAD` and HEAD against manifest metadata.
4. Read each manifest path from `alpha-candidate-source.tar.gz` without extracting
   over any checkout and repeat hash/executable comparisons.
5. Stream `dpkg-deb --fsys-tarfile <candidate.deb>` and compare each regular-file hash
   against `payload-manifest.json`; verify archive/package/manifest hashes separately.
6. Enumerate `developer_docs/{instructions,audits}/lmb-*.md`, compare against tracked
   paths and use `git check-ignore -v` to identify excluded supporting records.

All comparisons above were performed with Python hashlib/tarfile and Git, using
read-only remote commands for retained artifacts. `git diff --check` passed in both
source repositories. Reconciliation is complete; staging/commit/publication and final
full PR review remain separate. Any later source edit requires rechecking this result.

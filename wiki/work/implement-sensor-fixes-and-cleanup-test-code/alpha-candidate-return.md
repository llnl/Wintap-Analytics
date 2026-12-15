---
title: "Alpha candidate return: Linux arm64"
type: concept
confidence: medium
grounded_by:
  - ../wintap/wintap/core/infrastructure/ProcessResolver.cs
  - ../wintap/tests/Lintap.Tests/LiveFallbackCompatibilityTests.cs
  - ../wintap/tests/Lintap.Tests/UnknownOwnerTimingContractTests.cs
  - ../wintap/developer_docs/audits/lmb-10-alpha-candidate-wrap-up.md
  - ../Lintap/packaging/README.md
  - ../Lintap/packaging/PATHS_AND_CONFIGURATION.md
policy: agent-editable
last_validated: 2026-11-29
repo_scope: cross-repo
implementation_area: data-pipeline
event_domain: cross-domain
audience: mixed
status: draft
source_paths: ../wintap/wintap/core/infrastructure; ../wintap/tests; ../Lintap/packaging
tags: [alpha, release-candidate, attribution, verification]
---

# Reviewable Linux alpha candidate — not a released build

**Subsequent human-authorized test update:**
[[wiki/work/implement-sensor-fixes-and-cleanup-test-code/caldera-graph-coverage-return]]
closes basic Ubuntu arm64 package-manager/systemd install/restart acceptance on an
explicitly disposable VM. Controlled CALDERA lifecycle/parent graph is 18/18, but
expected payload Write is missing with an exact-size wrong-pipe row: coverage remains
incomplete. The following records the earlier wrap-up checkpoint, not the latest
installation disposition.

Human direction: [[wiki/work/implement-sensor-fixes-and-cleanup-test-code/alpha-candidate-wrap-up-direction]].
Started 2026-11-30 02:36:04 UTC (local work date 2026-11-29). No commit, push, real
alpha deployment, queue repair or new tracing capability. Full package-manager/
systemd install acceptance is **pending**: no existing designated disposable full-OS
installation target was identified. Development services/configuration and historical
captures were not replaced. An inventory invocation of the preinstalled `lxc` launcher
unexpectedly auto-installed LXD snap; it was not initialized or used further. This
environment side effect is not package acceptance or a requested dependency change.

## Release notes and source inventory

- Retain `lmb-01` bounded identity-read coalescing and the previously retained parent,
  lifecycle, retry and shutdown improvements. These are measured improvements, not
  qualification of the original mixed-burst envelope.
- New production policy change in this wrap-up: `GetPidHash` only derives a hash from
  a current live process if its start UTC FILETIME is **at or before** the supplied
  reference time. One 100-ns tick before birth is rejected; exact birth and one tick
  after are accepted. No tolerance, rounding or clock conversion change was added.
- Historical exit evidence, lookup snapshots, durable lookup and recently-pruned
  lifetime evidence keep their earlier precedence; missing live start returns null.
  `EventOwnerSelection.ApplyFallback` preserves lazy unknown-sentinel evaluation,
  assigning `Unknown` as the name even when it obtains a real hash. Rejected live
  fallback therefore follows the existing unknown-owner policy, not event-time hashing.
- The guard is shared by Linux and Windows fallback. Native Linux tests passed
  **271/271**, including five new guard cases and updated predating-birth contract case.
  Windows native acceptance remains unavailable and is a separate release gate.
- Dirty changes since retained milestone: eleven tracked paths, 462 insertions/111
  deletions; eleven untracked source/test/tool paths. Runtime changes comprise the
  fallback helper, guard, aggregate diagnostic categories, mutation receipts,
  opt-in compact/full trace and opt-in resolver-burst instrumentation. Tooling includes
  operation-aware readback, captured-boot checks, identity-independent audit, bounded
  selector replay/budget analysis and workload/runner corrections. Tests include burst
  control, fork-insert feasibility, retry timing and live-birth compatibility.
- `lmb-02` closed-lifetime reuse is withdrawn; `lmb-04` fork `RETURNING` remains a test
  prototype, not production policy. No admission-lease repair or terminal-fallback
  recorder was implemented. No unrelated source work was discarded; an unrelated
  untracked packaging helper was excluded from the frozen candidate.

<!-- GROUND_TRUTH: ../wintap/wintap/core/infrastructure/ProcessResolver.cs §GetPidHash, TryGetLiveProcessStartFileTimeUtc, ConvertLinuxProcStartTicksToUtc; ../wintap/wintap/core/infrastructure/EventOwnerSelection.cs §ApplyFallback; ../wintap/tests/Lintap.Tests/LiveFallbackCompatibilityTests.cs -->

## Exact candidate artifacts

Artifacts and raw evidence are retained privately on the native development VM under
`<private-candidate-root>/artifacts/`; source/test/build/payload manifests and logs
are alongside that directory. Source archive contains tracked and selected untracked
files plus private dirty patches/manifests. It contains neither `.git` nor captures.
Keep this archive private: source provenance can contain identifying metadata.

| Artifact | SHA-256 |
|---|---|
| `lintap_0.1.0-alpha20261130.1_arm64.deb` (110,120,532 bytes) | `dfd3e2f1dd1ccea95d960ed8c6ec2fc4b68ed6abc4c59ba838460144a9fa8506` |
| Packaged `Lintap.dll` | `b35e79d3d95a77dbb11041c18c0e6e5dc3015dc18cf01b77fc8d93d19c18abe5` |
| Packaged static Go pidstat | `60dfcff604a4caac14af67e6ece687cf7d7531ad1eb4582babd9d78a3fae1e5b` |
| `alpha-candidate-source.tar.gz` | `e976f6e38d59c51464ea472cc23d191d1cb89dde11aa33c4e7bf3cd97f479392` |
| `source-manifest.json` | `d682da5555a30b07ff1380b3be4f374c83583590a72678466eb38ae3d0ed04dd` |
| `payload-manifest.json` (before isolated test config override) | `194bc1361758500f6e3f50b79abeac4d16d4fb0a8cfa276de8e9cb5e1a2d410c` |

Source base is Wintap `8f2519386c0e97248f6345fad3887ff3ba31dc02` **plus the dirty
manifest**, not that commit alone (742 files). Packaging source is unchanged Lintap
`108a0cabeed5c46614a6be8bee5ed57375cb3c33` (99 files). Frozen source rehash found zero
mismatches after build. Initial staging failed because builder pidstat provenance
requires git metadata; private metadata was added only to frozen build directories,
and packaging retried using the existing publish payload. No source/dependency repair.

## Build and acceptance evidence

Ubuntu 24.04 arm64, kernel `6.8.0-151-generic`, stable .NET SDK `10.0.402`, Go
`1.27.3`. Native CO-RE eBPF build, self-contained Release publish including MCP,
static pidstat verification, staged package checks and mandatory `ldd` checks passed.
Compiler warnings remain; optional .NET diagnostic provider has an unresolved host
library recorded privately in `ldd-optional.txt`. This is not a clean-warning build.

Reproduction commands, with synthetic paths:

```sh
dotnet test <frozen-source>/wintap/tests/Lintap.Tests/Lintap.Tests.csproj \
  --artifacts-path <private-candidate-root>/test-build --logger 'console;verbosity=normal'
GO=<go-toolchain>/bin/go GOTOOLCHAIN=local LINTAP_OUTPUT_DIR=<artifact-dir> \
  bash <frozen-packaging>/packaging/lintap-deb/build-deb.sh \
  --version 0.1.0 --revision alpha20261130.1 --arch arm64 --runtime linux-arm64 \
  --project-dir <frozen-source>/wintap --work-root <fresh-private-build-root>
dpkg-deb --info <candidate.deb>
dpkg-deb -x <candidate.deb> <fresh-private-payload-root>
```

Frozen native suite also passed **271/271** (7.54 seconds); native Python unittest
discovery for `test_linux_mixed*.py` passed **10/10**. Package dependency list:
`libbpf1`, `libc6`, `zlib1g`, `libelf1t64 | libelf1`, `liblttng-ust1t64 |
liblttng-ust1`, `systemd`; recommended `bpftool`. Static pidstat needs no Python/uv/
sysstat bootstrap. Self-contained sensor does not require installed .NET runtime.

**Observer/configuration checks:** packaged environment enables Execve, Exit, Network,
FileOps, Clone and Rundown; normal ETL and hourly Refresh (offset five minutes), Snappy;
MCP/UI disabled. No `WINTAP_EXPERIMENT_*` entries. Full/compact trace needs an explicit
path and resolver observer needs its own explicit path, so both are inert by default.
Isolated payload execution strips inherited Wintap variables, loads packaged flags,
overrides only private data/runtime roots and enables existing aggregate diagnostics.
All three packaged upload adapters are disabled; no endpoint or upload route selected.

**Payload collection/restart/readback: partial smoke, controlled oracle failed.**
Executed packaged binary hash matches the table; isolated runtime configuration hash
is `bf61a7a8e83a7143dbb22afd78ac4f2d2bd504b0150b9c5fce2417cfcc0a4527`.
First attempt required the experimental readiness marker despite leaving that control
off; harness timed out while sensors/output ran, and logs show clean shutdown. Follow-up
used capabilities and prior finalized output. One 32-pair workload invocation returned
zero, collector returned zero, shutdown 4.02 seconds; six prior finalized files and
agent-state bytes were preserved, finalized file count rose to twelve. A further restart
was interrupted by the tool's 120-second background timeout; exact candidate-only
SIGTERM was sent. Final log reports clean shutdown; zero candidate processes remain.
No second fully completed controlled cycle or reliable second-cycle duration claimed.

Final readback via existing DuckDB CLI `1.5.6` (Python duckdb was unavailable) succeeds:
18 finalized files; **2,072 process, 20,556 file and 99 TCP rows**, including 1,179
Start/393 Stop/500 Refresh rows. Explicit unknown identity/name counts were zero in
those three inspected families. These are mixed background/test totals, not workload
conservation. Completed-cycle oracle found **0/32 expected child Starts, Stops or Start
lineage**; sample child PID was absent. The harness may have admitted workload on the
prior log before startup rewrote it; that is an unproven harness explanation, not a
collector causal finding. **Controlled workload acceptance failed; do not release as
oracle-qualified.** No additional capture/investigation selected.

Capabilities: Execve/Clone/Exit/Network/Rundown running; FileOps partial (legacy open/
unlink tracepoints absent on arm64), SELinux failed because filesystem absent. Last-run
File retry summary: 235 scheduled/invoked, 28 shutdown invocations, high-water 99,
zero refusals/exhaustion/callback errors and final pending zero; TCP/UDP scheduled zero.
This checks the packaged executable, not package maintainer scripts, systemd notify/
restart integration or the separately packaged pidstat service. A full disposable
installation with a current-run readiness/output gate and successful independent
workload readback remains required before accepting the package smoke gate.

## Known limitations (do not promote to qualification)

Eleven original file gaps were delivered under unknown owner (seven Write/four Delete),
not absent file output. TCP endpoint candidates remain ambiguous. Deterministic initial
overflow and competitor displacement of a dequeued retry remain; refusal counts are
attempts, not distinct events. The live-birth bug was demonstrated independently and
is **not established as the captured sentinel cause**. `Unknown` name and unknown
identity are different metrics. Physical lock occupancy cannot be inferred from the
old overlapping hold scopes; flawed observer stays off. Compact observer coverage
failed, so missing trace records cannot prove missing collection stages.

Original-load one-hour captures, retry/registration latency, resource plateau, full
kernel-to-Parquet accounting, aged/recovery/ramp/failure/stop-under-load testing remain
feature-completion gates. Ubuntu amd64, RPM/RHEL/Fedora and Windows package/runtime
acceptance are untested here. Ordinary alpha traffic estimates frequency, not proven
completeness. No target route or remote uploader acceptance is implied.

## Human release and restoration procedure

1. Review dirty-source inventory, package hash and limitations; retrieve exact private
   artifacts, not a rebuild from the base commit. Designate a disposable Ubuntu 24.04
   arm64 full-OS target and finish `apt`/`dpkg` installation plus systemd acceptance
   with a fresh current-run gate and successful controlled readback before treating
   installation/collection acceptance as verified. Follow `../Lintap/packaging/README.md`.
2. Privately record prior package/version/hash, service state, environment and ETL
   configuration, agent-state/store identity and data/runtime root inventory. Back up
   configuration and metadata; preserve archived raw_sensor and prior stores in place.
   Stop sensor and pidstat cleanly before changing packages. Never purge data roots.
3. Install the exact `.deb` using `sudo apt install ./<candidate.deb>` on the selected
   disposable target. This package's postinst enables sensor/pidstat services but does
   not start them; inspect maintainer scripts and establish a safe start boundary.
   Review preserved `/etc/lintap/lintap.env`
   and installed `ETLConfig.json` explicitly; do not assume package upgrades preserve
   every non-conffile. Reapply approved roots and disabled experimental/upload settings.
4. Verify installed `Lintap.dll` and tracer hashes against the payload manifest; verify
   runtime config/boot, capabilities, process/file/network output, clean stop/restart,
   stable agent state and byte-preserved previous finalized output. Check pidstat
   service separately. Reject forced stop, empty required streams or schema-read errors.
5. Only after human review/acceptance deploy to the chosen real alpha systems. No such
   deployment is performed by this handoff. For S3/SMB/signed URL delivery, separately
   configure approved endpoint, credentials/access, connectivity and adapter semantics;
   test that selected route. Keep adapters disabled when no route is selected.
6. Restore by stopping sensor/pidstat, reinstalling the privately retained prior package
   through the package manager and restoring approved environment/ETL config. Leave
   raw data, legacy and pid-v2 stores intact; do not silently rekey or delete datasets.
   Restore backed-up mutable runtime metadata only under an explicitly chosen recovery
   policy (never overwrite new evidence blindly). Verify hashes, services, data roots,
   agent identity and readback before resuming. Preserve candidate outputs separately.

## Bounded alpha observation checklist — existing diagnostics only

- Record exact package/binary/config hashes, OS/kernel/architecture, boot clock and UTC
  interval privately; retain only sanitized identifiers/aggregate results in wiki.
- Baseline and interval-delta retry admissions, capacity/stopped refusals, callbacks,
  exhaustion, pending/high-water and shutdown summaries, grouped by stream where present.
  Label absent log categories unavailable, not zero; refusal attempts are not events.
- Measure explicit unknown-sentinel identity rate **and** Unknown-name rate by output
  stream, plus total rows/bytes/files, readable schemas and lifecycle Start/Stop/Refresh
  activity. Check available capability/self-drop/ring-failure summaries independently.
- Capture existing aggregate registration/SQL timing and available occurrence-to-receipt
  latency, CPU/RSS and output-volume trends over comparable windows. Hold-scope totals
  are not physical lock occupancy. Per-event registration availability, terminal
  fallback fate, fixed-deadline retry latency and complete kernel-stage loss accounting
  are **unavailable**; do not fabricate them from summaries.
- Optional short existing mixed workload: independent captured boot/tick births,
  exact file paths/activities and acknowledged TCP endpoints. Run identity-independent
  file audit as well as expected-owner checks. TCP tuple equivalence alone is not
  unique acknowledged-connection correspondence. Do not enable full/compact trace or
  resolver-burst observer for ordinary alpha acceptance.
- Stop and return private evidence for crashes, forced drain, unreadable output,
  persistent required-stream silence, escalating refusals or unexplained resource
  growth. Report frequency and uncertainty; a short clean run is not original-burst
  qualification. Do not start queue repair or terminal tracing from this checklist.

<!-- GROUND_TRUTH: ../wintap/wintap/core/infrastructure/AttributionRetryQueue.cs §Snapshot, TryEnqueue, Shutdown; ../wintap/wintap/core/infrastructure/DuckDbOperationMetrics.cs; ../wintap/wintap/core/infrastructure/AttributionTrace.cs §Create; ../wintap/wintap/core/infrastructure/ResolverBurstDiagnostics.cs; ../Lintap/packaging/lintap-deb/lintap.env; ../Lintap/packaging/PATHS_AND_CONFIGURATION.md -->

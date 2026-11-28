---
title: "Verification: Sensor Fixes and Test Cleanup"
type: concept
confidence: medium
grounded_by:
  - ../wintap/tests/Wintap.Tests/README.md
  - ../wintap/developer_docs/audits/sfx-02-process-observation-refresh.md
  - ../wintap/developer_docs/audits/sfx-03-linux-command-line-provenance.md
  - ../wintap/developer_docs/audits/sfx-04-linux-exec-observation-kind.md
  - ../wintap/developer_docs/audits/sfx-05-linux-executable-path-source.md
  - ../wintap/developer_docs/audits/sfx-06-linux-exit-code-status.md
  - ../wintap/developer_docs/audits/sfx-07-linux-stop-observation-timing.md
  - ../wintap/developer_docs/audits/sfx-08-canonical-connection-identity.md
  - ../wintap/developer_docs/audits/sfx-09-loopback-connection-context.md
  - ../Wintap-PyUtil/tests/test_compacted_inputs.py
  - ../Wintap-PyUtil/wintap_dbt/models/silver/process.sql
  - streamlit/projects/HostActivity/tests/README.md
  - streamlit/projects/SmokeTests/tests/README.md
  - validation/dataset-smoke/README.md
policy: agent-editable
last_validated: 2026-11-25
repo_scope: cross-repo
implementation_area: analytics
event_domain: cross-domain
audience: mixed
status: draft
source_paths: wiki/work/implement-sensor-fixes-and-cleanup-test-code; ../wintap/developer_docs/audits; ../Wintap-PyUtil/tests; streamlit/projects; validation
tags: [feature-work, testing, verification, sensor-fixes]
---

# Verification: Sensor Fixes and Test Cleanup

## Parent attribution follow-up — 2026-11-28

Milestone source commit: `../wintap` **`318f14e`** (human authorized 2026-11-28).
Qualification below is chronological evidence, including earlier pending states
and retained failures; the corrected one-hour results are the current outcome.
High-load backlog remains unresolved. No push or installed-package replacement.

### Longer qualification started — 2026-11-28

**Corrected candidate one-hour target reruns passed:** each target generated 6,264
pairs (4,698 parent-waits, 1,566 parent-exits-first). Every expected parent, child,
fork and child Stop was captured. All wait fork/Start/Stop lineage checks and all
exit-first fork-lineage checks pass: **12,528 pairs combined**, zero retained pair
failures. Target A produced 61,622 process rows; B 61,870. Parent retry admissions/
invocations were 106/416 respectively, zero exhaustion/capacity refusals/callback
errors, pending zero, high-water six each. Counts are admissions, not unique events.
Both have zero parent/owner warnings, channel/parent-lookup exceptions and Error
entries. Both exit zero without forced stops or recorded workload child errors;
every serializer shutdown reports complete, zero remaining/backlog, zero dropped
events/batches and zero Parquet failures. File/TCP output families are present;
their end-to-end completeness was not asserted by the process oracle.

Requested workload 3,600 seconds each; total elapsed A 3,681.2 seconds, B 3,669.7.
Peak RSS A 577,076 KiB/B 591,600 KiB; final sampled RSS 554,492/567,888 KiB.
One-hour sampling is not memory-leak acceptance. Unsupported shared-mount `df`
diagnostics remain an ancillary workload limitation. Packaged services were not
restarted or replaced; candidate collectors exited. Historical roots untouched.

Disposition: **parent-attribution source repair passes Linux synthetic and bounded
live qualification at the tested lower mixed-sensor load**, including naturally
exercised retry paths. No native Windows or package/service acceptance, original
workload before/after comparison, or high-load saturation fix is claimed. The prior
mixed-sensor completeness failure and fabricated-hash target failure remain retained.
Further load/backlog investigation is separate from this successful one-hour gate.

**Thirty-minute target results:** each generated 3,168 pairs, with every expected
parent/child/fork/Stop captured. Target A passes all assertions (31,088 process rows).
Target B has **one retained parent-waits lineage failure** (31,264 rows): 2,375/2,376
wait pairs pass fork/Start/Stop linkage; all 792 parent-exits-first fork checks pass.
Both exit zero without forced stops or workload child errors; zero parent/owner
warnings and Error entries; serializer shutdown complete with zero drops/failures.
Parent queue admissions/invocations: A 57, B 204, zero exhaustion/capacity/errors,
pending zero; high-water three/five. Zero warnings did not mean perfect lineage.
Target-B summary retrieval initially failed from guest shell quoting; stdin-based
readback succeeded and exposed the failure. Private raw evidence retained.

The conflicting hash on the failing pair equals parent PID hashed with **child
birth time (10 ms later than the parent's birth)**. Exec-attempt and fork rows carry
it, a later successful-exec row carries the correct parent identity, and Stop/stored
child context still carry the bad hash. Live helper source permits exactly this
fabrication when parent status exists but start time is unavailable during an exit
race. Source follow-up removes child-event-time fallback: unavailable parent start
leaves attribution unresolved for resolver/retry. Added synthetic parent-status/
missing-birth regression. Full Linux rerun **222 pass, zero skips/failures**. Updated
self-contained Release publish succeeded; previous target evidence applies to the
earlier candidate, **not** this follow-up. **Two one-hour mixed-sensor target reruns
are running** with the corrected helper and the same lower-load four/32-pair pattern,
separate native roots, and unchanged installed packages/services. Results pending.
<!-- GROUND_TRUTH: ../wintap/wintap/platform/linux/sensor/ebpf/helpers/ProcessSensorHelper.cs; ../wintap/tests/Lintap.Tests/ProcessParentAttributionTests.cs -->

**Process-only isolation passed:** same requested 1,200-second workload with file/
network collection disabled generated **8,352 pairs**, 58,750 process rows, zero
retained pair failures. All 6,264 parent-waits pairs have parent/child/fork/Stop
coverage and correct fork/Start/Stop links. All 2,088 parent-exits-first pairs have
parent/child/fork/Stop coverage and correct fork lineage (later reparenting is not
held to the birth-parent oracle). Parent queue: 47 admissions/invocations, zero
exhaustion/capacity refusal/callback errors/shutdown invocations, pending zero,
high-water six. Zero parent/owner warnings and Error entries. Graceful exit zero,
no forced stop; serializer shutdown complete with zero drops/backlog/failures.
Fork receipt lag median **0.229 seconds**, p95 **1.997 seconds**, max **2.697 seconds**.
Elapsed 1,267.6 seconds; peak RSS 504,160 KiB. This strengthens process-path runtime
evidence and associates the severe backlog with mixed collection load; it does not
prove the precise contention mechanism or provide a pre-fix baseline comparison.

Self-contained Release `linux-arm64` publish succeeded on the development VM using
SDK 10.0.402 and native build roots; existing NU1510 warning remains. Candidate
copied into separate native directories on both disposable targets, without package
installation or service edits. **Two 30-minute mixed-sensor tests are running**, each
with four-pair batches/periodic 32-pair bursts, process Refresh and file/TCP workload.
This lower-load qualification deliberately differs from the failed saturation run.
Results pending. Packaged services remain stopped/failed; historical roots untouched.

```sh
dotnet publish wintap/Lintap.csproj -c Release -r linux-arm64 --self-contained true --artifacts-path <native-build-root> -o <native-publish-root> -p:WarningLevel=0
```

**Mixed-sensor result: failed completeness gate.** The 1,200-second requested
workload completed with 8,576 pairs and 44,742 process rows; total collector elapsed
1,331.9 seconds, exit zero, no forced stop or recorded workload child errors.
Parent-waits subset: 6,432 expected pairs, 6,036 parents and 6,113 children seen,
4,390 child Stops seen. Parent-exits-first subset: 2,144 expected pairs, 2,030 parents,
2,043 children and 911 child Stops seen. There are 3,284 retained pair-level failed
assertions, mostly missing Stop records. **No checked fork/wait-Start/wait-Stop row
with a captured parent has a conflicting parent hash.** Missing-parent rows cannot
be counted as wrong hashes or successful lineage checks.

Fork receipt versus workload creation lag: median **183.24 seconds**, p95 **348.11
seconds**, maximum **357.83 seconds**. This measures upstream receipt lag, not
parent-queue residence or exact kernel-event delivery latency. Representative
missing Stops have resolver rows closed later by reconciliation. No permanent loss
location is established: substantial callback backlog and end-of-capture truncation
must be separated from kernel loss and downstream serialization.

Parent queue: 221 admissions/invocations (includes repeat admissions, not 221 unique
events), zero capacity refusals/errors, 15 exhausted, nine shutdown invocations,
zero pending and high-water 20. Shared owner queue: File 253,351 capacity refusals
and 25,245 exhausted; TCP 11,173 capacity refusals and 1,589 exhausted. Logs contain
23 parent and 9,633 owner warnings, no Error entries or channel/parent-lookup
exceptions. All serializer shutdown records report complete, zero remaining/backlog,
zero dropped events/batches and zero Parquet failures. This is downstream drain
evidence, **not proof that every kernel event was received**. File sender backlog
grew substantially despite no reported sender drops. RSS peaked at 924,808 KiB,
initial 888,228 KiB and final sampled 637,096 KiB; not a leak qualification.

Historical `df` workload also prints unsupported shared-mount diagnostics; its
wrapper's wait exit status does not establish every shell command succeeded.
Forked workload child error list is empty. Partial FileOps hooks remain a limit.
Second isolated 20-minute run started with the same workload and process Refresh,
but FileOps/network collection disabled to isolate cross-domain resolver load.
Results pending. Target rollout is held until completeness/backlog cause is clearer.

Human authorized longer development-VM tests followed by the two disposable target
VMs when ready. An isolated **20-minute workload** is running on the development
VM, using the previously tested candidate, normal Esper/ETL output, native private
runtime/data roots, and unchanged installed packages. It includes concurrent
16-pair batches, periodic 128-pair bursts, parent-waits and parent-exits-first modes,
short-lived file writes/reads/removals and loopback TCP, historical shell command
families, and five-minute process Refresh. Startup confirms clone/exec/exit/network
running; FileOps is partial (primary hook attached, some auxiliary hooks failed).
Metrics include process RSS/CPU samples, lineage readback, retained failures,
warning/error signatures, retry diagnostics and bounded shutdown. Results pending;
no longer-run success is claimed. Workload/endpoint identifiers remain private.

**Correction to the earlier target-stop assessment:** systemd reports
`Result=timeout`, `ExecMainStatus=9`, `ActiveState=failed` on both targets, with a
90-second stop timeout. No packaged collector process remains running. The stop
commands' lack of output was not proof of graceful sensor shutdown. Historical
databases remain readable, but those earlier stops are not graceful-drain evidence.
The candidate's previous isolated captures exited zero; longer and target-native
shutdown acceptance remain separate gates.

Human authorized full-log diagnosis, stopping two disposable test sensors, source
repair and development-VM builds. Both target sensors were stopped; packages,
configuration and historical data were preserved. Full logs contained 313 and 210
parent warnings; one also contained 2,012 owner warnings. Exact reported parents
remain in the stopped runtime database: lookup-time absence is not permanent loss.

Source repair separates resolution from log suppression; adds a separate Linux
parent retry queue (1,024 entries, ten one-second attempts) before Esper delivery;
registers lifecycle state immediately/once, and repairs links without replaying
registration. Stop can reuse the exact stored child hash/lifetime's lineage.
Unresolved Stop/pending Stop/Refresh writes preserve known parent hashes. Owner
stream configuration still rejects Process. Linux shutdown drains both queues.
<!-- GROUND_TRUTH: ../wintap/wintap/core/infrastructure/EventChannel.cs; ../wintap/wintap/core/infrastructure/ProcessParentAttribution.cs; ../wintap/wintap/core/infrastructure/ProcessResolver.cs; ../wintap/wintap/core/infrastructure/AttributionRetryQueue.cs -->

Ubuntu arm64 SDK **10.0.402**, runtime **10.0.13**:

```sh
dotnet test tests/Lintap.Tests/Lintap.Tests.csproj --artifacts-path <native-build-root> --filter FullyQualifiedName~ProcessParentAttributionTests
dotnet test tests/Lintap.Tests/Lintap.Tests.csproj --artifacts-path <native-build-root> --no-restore
```

New six-case gate passes. Full Linux assembly initially passes 98; after linking
existing shared resolver/queue tests against the actual Linux assembly, **221 pass,
zero skips/failures**. Existing build warnings remain; whitespace checks pass.

First isolated normal-ETL capture: 60 immediate-parent-exit relationships, all
parents/children observed, 498 rows, graceful exit zero, zero parent retries. The
initial assertion that every child Start/Stop retain its birth parent failed 60/60.
Readback shows fork rows retain the original parent, while exec/Stop rows report
reparented PID 1: invalid lifetime-wide oracle, not a failed missing-parent retry.
Failed assertion and reparenting evidence retained. Second parent-waits-for-child
workload completed in separate native roots: **100/100 parents and children seen,
100/100 child Start and Stop lineage checks pass**, 738 rows, graceful exit zero.
Parent retries again scheduled zero events: this validates normal-path lineage,
not live late-parent recovery. Late-parent recovery remains synthetically verified;
no baseline comparison or induced live missing-parent qualification is claimed.
No target installation, native Windows acceptance, commit or push. Private evidence
stays outside wiki.

## Packaging SDK follow-up — 2026-11-25

Next operator RHEL build reached RPM check-files and rejected the staged
`/usr/share/doc/lintap/pidstat-collector.build.json` as unpackaged. Added its explicit
`%doc` entry to the generated spec and regression coverage in the RPM contract.
Combined focused suite remains **63 passed**; native rebuild required. Operator
output also reports duplicate build IDs for app/MCP DuckDB libraries; that separate
diagnostic is retained, not resolved or suppressed by the manifest ownership fix.

RHEL 8 operator build reached staging/module verification but failed generating
the Go manifest: system Python 3.6 rejects `subprocess.check_output(text=True)`.
Replaced both manifest calls with equivalent `universal_newlines=True`; retained
revision/dirty-state and binary/module hash fields. Two regressions execute the
shipping manifest with a Python-3.6-compatible subprocess shim for clean/dirty
source. Combined installer/SDK/pidstat/provisioning command below now passes
**63 tests**. This is compatibility regression evidence, not an actual Python 3.6
or native RHEL rebuild pass; operator retry remains required.

Subsequent build-host prerequisite repair adds shared checksum-verified native
Go 1.27.3 installation to both Multipass launchers before post-create checks.
Existing VMs use the explicit installer without recreation; package/runtime
installation does not invoke it. Post-create checks validate Go and use the shared
stable .NET SDK preflight instead of equating the selected SDK with the minimum.

```sh
uv run pytest -q tests/test_build_go_setup.py tests/test_dotnet_packaging.py tests/test_pidstat_packaging.py tests/test_multipass_provisioning.py
bash -n packaging/install-build-go.sh multipass-lintap.sh multipass-check-dev.sh packaging/dotnet-common.sh
```

**61 passed**; Bash syntax passes. Provisioning failure stops before build/SSH
changes, including Go installation failure. Fake-download installer tests cover both native
architectures, checksum rejection, valid reinstall and preservation of invalid
existing installations. No actual download/guest installation or PowerShell runtime
execution was performed; live provisioning/package qualification remains separate.

Human authorized replacing Lintap's stale exact-10.0.402 guard with stable .NET 10
project resolution. Both builders retain pre-cleanup rejection and .NET 10 runtime
validation. Tests cover stable minimum/newer patches, wrong major, preview and
below-baseline SDKs, invalid baseline policies, caller-directory resolution and
both builders' failure-before-cleanup behavior. Provisioning's installed SDK is
validated against the minimum rather than required to equal it.

From Lintap:

```sh
uv run pytest -q tests/test_dotnet_packaging.py tests/test_pidstat_packaging.py tests/test_multipass_provisioning.py
bash -n packaging/dotnet-common.sh packaging/lintap-deb/build-deb.sh packaging/lintap-rpm/build-rpm.sh
```

**54 passed**; shell syntax passes. SDK tests use fake tools, not native publish
or installed-service evidence. No guest package build/install or SDK installation
performed by this follow-up; native amd64/RPM qualification remains open.
<!-- GROUND_TRUTH: ../Lintap/packaging/dotnet-common.sh; ../Lintap/tests/test_dotnet_packaging.py -->

## Current acceptance boundary

macOS/Linux feature testing is complete; the initial static-only development
boundary is superseded. Native Windows acceptance is separate. The bounded Linux
repeated-exec producer/capture/DBT tranche is complete. Uploader endpoint/fault
qualification, later organization and final release review remain open.

This consolidated record preserves scoped results and important failures from
2026-11-22 through 2026-11-24. No behavioral tests were rerun for the Markdown
review. Private logs, raw telemetry, identities and capture manifests remain
operator-retained; source/audit citations below locate detailed implementation
evidence where available. Earlier commit/transfer status is historical; use latest
feature-branch tips.

## Test organization — 2026-11-22–24

| Gate | Recorded result |
|---|---|
| HostActivity before/after and Linux destination | 59/59 affected cases; normalized identities preserved |
| PyUtil representative before/after and destination | 17 passed; 224 collected identities preserved, disjoint 4 unit / 220 contract |
| Wintap first mechanical slice | Five unchanged test bodies/fixtures, additive traits, source/build-input comparisons pass; 77 classified / 84 focused are expectations, not executed totals |
| Dataset-readiness helper | 18 synthetic budget/refusal controls pass |
| Wintap stdlib event-name parser | 7/7 on Linux |
| Final SmokeTests | 100/100: 86 contracts, 1 loopback transport, 13 UI; each discovered once |

SmokeTests whole-module contract moves progressed through 34, 56, 69, 80 and 85
cases; transport/UI moves preserved assertions and fixtures with path/import-only
adjustments. Remote diagnostics added a UI case (99 total), hourly discovery a
contract case (100 total). Existing non-failing Streamlit warnings were retained.
Loopback transport defaults on with explicit environment opt-out; it is not
Garage/TLS/authorization or cross-host qualification.

Recorded execution entry points (use each README for environment/current scope):

```sh
# From the corresponding app project:
python -B -m unittest discover -s tests -t . -p 'test_*.py'
# SmokeTests also verified legacy project-root discovery:
python -B -m unittest discover -s . -p 'test_*.py' -v
# From Wintap:
python3 -m unittest discover -s devtools -p test_event_name_contracts.py
```

PyUtil destination checks used strict markers, isolated working directory and
explicit source/config paths, disabled plugin autoload/cache/bytecode, and a
119-second subprocess ceiling. All 375 frozen inputs remained unchanged. Collection
is not execution of every case. Initial Wintap cleanup used source comparisons
because its runner was unavailable; later macOS/Linux feature testing supersedes
that overall development limit without establishing native Windows acceptance.

### Environment and readiness failures retained

- PyUtil's original environment lacked a usable interpreter. `uv --no-sync` tried
  recreation and hit permissions; compatible installed interpreters lacked modules.
- Approved isolated locked provisioning first exhausted space during cross-filesystem
  copying. Only session-created partial files were removed; a cache-symlink retry
  succeeded. This local environment is not portable transfer evidence.
- Initial identity checker omitted baseline rootdir and refused pathless identities;
  corrected runner then confirmed all 224 identities. No test/oracle weakened.
- One-time RHEL readiness sample: database readable with external access disabled,
  bounded memory/time/catalog/sample queries; raw directory empty. Input metadata
  unchanged, no WAL. It was not raw-data/DBT correctness and is not a future gate.

## Linux process units — 2026-11-22

Birth `EventTime` and `PidHash` remain unchanged. Additive fields preserve
observation/receipt time and evidence quality. Full command/results and private
artifact lineage belong to Wintap's cited `sfx-*` audits.

| Unit | Focused / cumulative synthetic | Final bounded live checks |
|---|---|---|
| sfx-01/02: name, timing, periodic Refresh | 65/65 cumulative; Windows periodic synthetic 1/1 on Linux | Repaired timing capture 18/18; repeated-exec controls 8/8 |
| sfx-03: command-line source/status | 6/6; cumulative 71/71 | 28/28; cleared-argv children stay empty, no parent substitution |
| sfx-04: attempt versus success | 7/7; cumulative 78/78 | 26/26; repeated fork → attempt → success sequence, null clone/Refresh kinds |
| sfx-05: executable path source | 5/5; cumulative 83/83 | 37/37; evidence precedence and selected path/name preserved |
| sfx-06: exit-code status | 5/5; cumulative 88/88 | Final repaired round 43/43; CO-RE wait status distinguished from fallback placeholder |
| sfx-07: Stop observation timing | 4/4; cumulative 92/92 | 50/50; converted observation equals Stop occurrence, raw timing retained |

Linux non-incremental Release builds had zero errors with existing warnings.
Windows-targeted cross-build also had zero errors; it is compile evidence only.
Repeat stress passed 1,300 Linux/synthetic cases and 30 Linux-hosted Windows
periodic synthetic runs. Capture sensors, scheduled inventories and graceful
shutdown were checked; no gate-owned process remained in final accepted rounds.

### Failures and limits retained

- Initial focused timing rounds failed before the final repair (60 pass/3 fail,
  then 62/1). The first live direct batch converted absent Refresh monotonic time
  to numeric zero. Narrow projection/schema repair preserves nullable INT64 timing
  in both first-row orders; fresh output confirms Refresh null, kernel Start nonzero.
- Broader Linux-hosted `wpc-10` run was **103 pass / 13 fail**, not acceptance:
  replay-overlap/lifecycle expectations and unsupported Windows SID behavior.
- Command-line unit retained a pre-existing first-row optional `Arguments` schema
  omission; source breadcrumbs covered 7/8 repeated-exec cases, other new-field/
  identity/image checks 8/8. Bounded truncation was synthetic, not live coverage.
- First exit-status live round hit absent-resolver null dereferences before Stop
  output. Narrow guard repaired direct mode; intermediate clean Stop output was
  interrupted before periodic acceptance. Final fresh round closed the live gate.
- Optional-string first-row behavior left observation run ID absent in some exit
  controls; consistent where present. Numeric exit values remain raw wait status,
  not decoded shell status or proof of final thread-group death.
- Direct-Parquet diagnostic acceptance does not establish ordinary ETL delivery,
  deployment, historical repair, or native Windows behavior.

## Connection identity — 2026-11-22–23

The suspected duplicate-port call was absent from available v7 history; older
ACME4 lineage remains unproven. Canonical .NET tests cover endpoint reversal,
same-IP/changed-port sensitivity, protocol/context, opposite-host perspective
and same-host client/server. PyUtil removed DBT and legacy hash generation and
preserves producer IDs.

- Initial source-linked Wintap vectors passed 32/32; PyUtil contracts 222/222.
- Refined loopback/public context passed 33/33; focused PyUtil passthrough 78/78;
  selected real DBT network path passed 11/11 nodes and preserved producer IDs.
- Loopback uses host context, non-loopback public context; both gateway identity
  slots empty. Gateways are metadata, not an asymmetric rekeying input.
- Tuple identity is not a unique connection-instance ID. Clean new-data cutover
  is approved; no mixed historical population or migration acceptance is implied.

Private overlapping-network namespace design and native Windows remain separate.
See [[wiki/decision/canonical-five-tuple-connection-identity]] and
[[wiki/tension/private-gateway-connection-identity]].

## Repeated-exec capture and paired-row DBT — 2026-11-23

The operator completed a bounded multi-round Linux workload with one-minute Refresh
and retained normal ETL/manifest/runtime evidence externally. All 19 targeted
identities matched; graceful shutdown reported no remaining queues, drops or
Parquet failures. Raw evidence showed multiple images under one birth-scoped hash;
failed requests had no matching success and preceded successful replacement.

The initial isolated DBT build passed 139/139 nodes but exposed a semantic defect:
independent ANY_VALUE selections could choose a failed image or disagree with the
latest eligible tuple. Repeated-exec latest-tuple agreement was 3/9, failed-then-
successful controls 7/9, Refresh 1/1. Build success alone did not close correctness.

A read-only paired-row prototype selected all targeted cohorts from eligible source
rows, excluded attempts, and stayed identical across ten randomized input-order
runs. Human-approved production repair prefers latest valid Refresh, latest
successful exec, then eligible fallback; name/path/arguments remain from one row.
Selected evidence role/timing are exposed; raw history and birth aggregates remain.

| Final gate | Result |
|---|---|
| Focused PyUtil contracts | 32 passed, 1 existing skip |
| Isolated finalized-capture DBT | 139/139 nodes, no errors/warnings/skips |
| Legacy raw-schema staging/model | 13/13 |
| Targeted paired fields | 19/19; no selected attempt or failed executable |

No production/historical data rewritten. Explicit as-of/freshness/ambiguity,
non-image ANY_VALUE and native Windows negative controls remain separate. Linux
input still receives hard-coded downstream `os_family='windows'`; that limitation
is not producer evidence. See [[wiki/work/implement-sensor-fixes-and-cleanup-test-code/any-value-audit]].

## S3 dashboard discovery and diagnostics — 2026-11-24

Startup discovers only hourly `raw_smoke_test` evidence; telemetry discovery waits
for explicit run/round validation and uses selector event families and canonical
host filename filtering. Windows/uv guidance selects Python 3.13 with requirements,
not `uv sync`. Remote errors show stage/class and next checks, never raw private
exception text. Upload-hour windows do not derive from event occurrence time.

Recorded checks: focused source/UI 27/27, final full app 100/100; compilation and
diff checks pass. Authorized read-only configured source/evidence loading and
default-page AppTest completed without exceptions or evidence warnings.
Subsequent operator-selected telemetry validation completed 17 cases with **yellow
quality results**, not infrastructure failure or blanket sensor acceptance.

Earlier listing and memory caps failed closed. Hour/event/host pruning reduced
the read scope; checked-in defaults are now 20,000 files and 4 GB, disk spill off.
Prefer narrowing scope to unlimited budget increases. Dashboard read success does
not qualify uploader faults, TLS/authorization matrices or all browser workflows.

## S3 uploader and SDK — 2026-11-24

Shared S3 UTC upload-partition and durable unresolved-attempt binding is implemented.
Focused tests passed 8/8 and Lintap build had zero errors. Tests cover UTC boundaries,
source identity, matching exact-key HEAD, authoritative-miss rebinding,
inconclusive-HEAD exact-key retry and cleanup. No live endpoint in that unit;
authorized ambiguous PUT/HEAD fault qualification remains open.
<!-- GROUND_TRUTH: ../wintap/wintap/core/etl/load/adapters/base/S3UploadAttemptBinding.cs; ../wintap/tests/Wintap.Tests/S3UploadAttemptBindingTests.cs -->

Stable .NET 10 policy is implemented: minimum 10.0.100, `latestMinor`, no prereleases.
Record actual SDK. Historical 10.0.402 builds remain dated evidence; Lintap's exact
package SDK gate is separate. macOS/Linux completion does not imply native Windows.

## Supporting provisioning/package checks — 2026-11-23–24

Bash Multipass repair retained uv environment creation, used pinned pip installs
with bounded retries, bounded cloud-init diagnostics and avoided recursively
re-owning host-mounted data. Full Ubuntu arm64 dependency/eBPF gate and 26 focused
provisioning/package checks passed. Earlier beta.1 package passed payload/native/
maintainer-script inspection only; no install acceptance at that checkpoint.
Later beta.2 Go integration/install/rotation/recovery evidence is maintained in
[[wiki/work/fix-pidstat-collector/verification]], not inferred from beta.1.

## Remaining gates

- Native Windows build, discovery, filtering and execution with stable .NET 10.
- Authorized S3 uploader endpoint/fault matrix and final human release review.
- Remaining organization only as individually selected; no evidence deletion.
- Separate future work described in the current plan/handoff; no historical repair
  or broader platform/consumer acceptance inferred from this record.

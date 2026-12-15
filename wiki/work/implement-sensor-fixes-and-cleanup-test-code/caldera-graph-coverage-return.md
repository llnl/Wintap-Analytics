---
title: "CALDERA alpha activity-graph coverage round"
type: concept
confidence: medium
grounded_by:
  - annotations/acme4/caldera/run_validation.py
  - annotations/acme4/caldera/caldera_report_common.py
  - streamlit/projects/SmokeTests/queries.py
  - ../wintap/developer_docs/instructions/lmb-11-caldera-graph-coverage.md
policy: agent-editable
last_validated: 2026-11-29
repo_scope: cross-repo
implementation_area: data-pipeline
event_domain: cross-domain
audience: mixed
status: draft
source_paths: annotations/acme4/caldera; streamlit/projects/SmokeTests; ../wintap/devtools
tags: [caldera, alpha, activity-graph, coverage, verification]
---

# One additional human-requested CALDERA coverage round

The human requested the existing CALDERA case plus validation of how much of its
start-to-end activity graph is observed. This supersedes the previous stop-at-handoff
boundary for this one test, not for source repairs or deployment. Existing case:
[[wiki/tool/caldera-report-workflow]], two bounded operations/five expected steps:
identity/OS discovery, process discovery, create/read/hash/rename/delete file lifecycle,
HTTP request to the lab server and child shell lifecycle. No credential access,
persistence or lateral movement.

## Scope and evidence

- Frozen Ubuntu arm64 alpha `Lintap.dll`:
  `b35e79d3d95a77dbb11041c18c0e6e5dc3015dc18cf01b77fc8d93d19c18abe5`.
- Fresh private application/data/runtime roots; normal ETL and packaged flags,
  experimental sensor tracing/upload disabled. No installed service/package replaced.
- Gate: fresh-root sensor capabilities **and finalized HOST startup receipt** before
  launching a dedicated unprivileged Sandcat agent. No reuse of the previous smoke log.
- Independent `strace -ff -ttt -T -e trace=process` follows only the dedicated agent's
  process tree. This supplies exec/fork/exit/parent evidence but alters timing; this is
  a traced functional coverage cell, not a throughput or original-burst qualification.
- Existing CALDERA fetch checks operation-scoped links, exit codes and output markers;
  operation `run` is completion, not process birth. Existing SmokeTests normalization/
  evaluation checks observed process lifecycle/lineage, per-path activities and network
  presence. Additional private readback counts graph nodes/edges against OS trace.
- Raw reports, trace, topology, PID/path/host values and endpoint details remain private.
  Only sanitized aggregate results are persisted here.
- Regression controls: CALDERA **6/6**; SmokeTests quality **22/22**. Initial quality
  launch lacked its module search path; corrected `PYTHONPATH` run passes, no source fix.

## Result — two completed cells

Human subsequently explicitly designated two lab VMs as disposable and authorized
stopping/removing old Lintap and deleting old telemetry. One VM retained the CALDERA
server; the other received the exact alpha `.deb` through apt after prior-package
removal. Old default roots proved shared host mounts: cleanup partially ran then
stopped at a busy mount point. No mount was removed or broader host path deleted;
fresh VM-local data/runtime roots were configured for package acceptance. Do not
claim old shared data was fully preserved or fully cleared.

| Check | Isolated payload | Installed package |
|---|---:|---:|
| CALDERA steps / successful output-marker and exit checks | 5/5 | 5/5 |
| Independently traced process births with successful exec | 18 | 18 |
| Expected process Starts / Stops | 18/18 each | 18/18 each |
| Start/Stop sharing identity | 18/18 | 18/18 |
| Parent PID and parent identity edges | 18/18 each | 18/18 each |
| Payload Write / two reading processes | 1 / 2 | **0 / 2** |
| Payload Open / Close rows | 3 / 3 | 3 / 3 |
| Renamed-file Delete | 1 | 1 |
| curl endpoint rows / identities | 4 / 1 | 4 / 1 |
| SmokeTests state | yellow: repeated Start observations | **yellow: missing Write plus repeated Starts** |

Isolated trace also identifies five threads, with no false process Starts/Stops; no
additional fork-only process was found. Each executed process has three source-tagged
Start observations (fork, exec-entry and successful exec), not three births; isolated
readback has zero conflicting lifecycle identities. Initial five parent mismatches
were an analysis error: strace parent TID was compared with producer TGID. Correcting
CLONE_THREAD group mapping produces all 18 correct edges; not a sensor defect.

Installed package hash and binary match [[wiki/work/implement-sensor-fixes-and-cleanup-test-code/alpha-candidate-return]].
Ubuntu 24.04 arm64, kernel `6.8.0-147-generic`; sensor and packaged pidstat services
started via systemd. Both stopped in 2.48 seconds, restarted and stopped again;
nine previous finalized files and agent-state bytes were preserved. Final services
inactive. Isolated collector exit zero, no forced stop, 3.77-second shutdown. Test
agents stopped; CALDERA server left running. This closes basic Ubuntu arm64 package
installation/service acceptance, **not** telemetry-completeness or original-burst gates.

## Concrete expected-telemetry gap and best explanation

**Missing payload Write: found wrong-path output, not established event loss.**
The installed file-step shell successfully created the payload and both readers
observed it. Identity-independent path search finds no payload Write under any PID/
hash. Searching every path for the controlled shell instead finds one **43-byte Write
to a pipe path**. Expected marker plus newline is exactly 43 bytes. Correct payload
Open/Close, subsequent Reads and Delete exist; process identity is present. The
isolated cell contains the expected 43-byte payload Write.

**Best guess, moderate confidence:** operation-time FD identity versus callback-time
path race during shell stdout redirection. Kernel write tracer filters a regular FD
at syscall entry and emits FD/device/inode, not a durable pathname. Userspace resolves
an FD-only record with its `(PID, FD)` cache or live `/proc`, memoizing fallback results;
it does not validate the resolved target against emitted inode/device or follow dup
redirection. Shell `printf > file` can redirect stdout, write, then restore the pipe
before the callback resolves the FD. This fits the exact-size wrong-path row and
cross-cell difference. Absence of dup hooks is source evidence; actual dup/restore
ordering was not captured because independent trace selected process syscalls only.
Do not label that ordering or the exact Write correspondence proven.

<!-- GROUND_TRUTH: ../wintap/wintap/platform/linux/sensor/ebpf/tracers/file_ops_tracer.bpf.c §t_write_ent; ../wintap/wintap/platform/linux/sensor/ebpf/FileOpsSensor.cs §HandleEvent, GetPathFromFd, StoreFdPath -->

**Why not queue/drop/shutdown as leading guess:** a same-shell, exact-size Write row
exists under the wrong target; correct lifecycle/neighboring file actions exist and
service stop succeeds. Installed run did not enable aggregate diagnostic flags, and
restart replaced the prior runtime log; interval ring/queue/path-drop counters and
original serializer summaries are unavailable. Thus no claim of zero installed-run
refusals/drops or definitive rejection of other causes. Isolated diagnostic cell had
zero File retry refusals/exhaustion and ring/queue drops in retained summaries, which
cannot be transferred to the installed cell.

## Expected graph limitations, not demonstrated capture defects

- No dedicated rename or mkdir event: these syscalls are not hooked by the current
  FileOps tracer. File creation is represented through Open/Write, not a guaranteed
  separate Create; directory-open records are intentionally internal. Rename absence
  is a capability gap, not evidence the supported Write/Delete path dropped it.
- File counts aggregate repeated calls; two reader rows do not certify every read
  syscall or successful byte count. Read/write fields are requested entry bytes.
- TCP endpoint presence is verified for curl's own PID/identity and server port; four
  raw rows are not four unique connections, packet conservation or byte completeness.
- Full operation report graph, parent TGID lineage and process lifetime presence are
  established for this bounded workload, not all background traffic or pressure.

## Remaining scoped follow-up (not implemented)

**Subsequently approved and completed evidence tests:**
[[wiki/work/implement-sensor-fixes-and-cleanup-test-code/fd-redirection-network-evidence]]
captures dup/write/restore ordering and repeat controls, strongly supporting a general
FD-lifetime defect. Two TCP conversations represented, Sandcat close unresolved.
The proposed-test wording below records the earlier checkpoint; no sensor repair.

For the missing Write, a future bounded evidence capture should trace only the file
step's open/dup/write/close and validate event inode/device against callback target;
then decide between identity-keyed FD/path evidence or another bounded resolver fix.
No source repair, extra live cycle, automatic commit/push or real alpha deployment was
performed. Existing earlier failed 0/32 smoke remains historical evidence; these fresh
gated CALDERA cells do not retroactively erase that failure.

Private raw capture/report/analysis directories retain manifests, original and corrected
validator results, graph JSON, package/service receipts and sanitized coverage counts.
Persistent summaries contain no actual hosts/accounts/IPs or PID/path values.

<!-- GROUND_TRUTH: annotations/acme4/caldera/run_validation.py; annotations/acme4/caldera/caldera_report_common.py §iter_operation_steps; streamlit/projects/SmokeTests/queries.py §prepare_data, evaluate_run -->

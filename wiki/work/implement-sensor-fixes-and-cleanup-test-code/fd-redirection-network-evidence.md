---
title: "Repeated FD-redirection evidence and interhost network coverage"
type: diagnostic
confidence: high
grounded_by:
  - ../wintap/wintap/platform/linux/sensor/ebpf/FileOpsSensor.cs
  - ../wintap/wintap/platform/linux/sensor/ebpf/tracers/file_ops_tracer.bpf.c
  - ../wintap/wintap/platform/linux/sensor/ebpf/tracers/network_ops_tracer.bpf.c
policy: agent-editable
last_validated: 2026-11-30
repo_scope: cross-repo
implementation_area: data-pipeline
event_domain: cross-domain
audience: mixed
status: reviewed
source_paths: ../wintap/wintap/platform/linux/sensor/ebpf
tags: [linux, alpha, caldera, file-events, network-events, missing-telemetry]
---

# Repeated approved evidence capture — no sensor repair

Follow-up to [[wiki/work/implement-sensor-fixes-and-cleanup-test-code/caldera-graph-coverage-return]].
Exact installed alpha binary unchanged. Fresh VM-local roots and finalized HOST gate;
existing aggregate diagnostics and private strace FD-target annotations, no producer
instrumentation. Human approved repeated evidence gathering, not source repair.

## File results

| Cell | Successful file Write syscalls | Correct payload Write rows |
|---|---:|---:|
| Immediate restore, descendant tracing | 12/12 | 0/12 |
| 250 ms hold, descendant tracing | 6/6 | 0/6 |
| CALDERA file step, annotated tracing | 1/1 | 0/1; same-size wrong pipe row |
| Lower-load immediate restore, shell-only tracing | 6/6 | 0/6 |
| Lower-load two-second hold, shell-only tracing | 6/6 | **6/6** |

Initial trace-generated load confounds interpretation: mean callback delay 710 ms,
maximum 1.71 s, 19 aggregate Write no-path misses and 5,025 File attribution-capacity
refusals. Retained FileOps summary has zero ring/sender-queue drops. Counters are not
mapped to individual operations; do not attribute all missing rows to one mechanism.

Lower-load cell: all 12 shells have consistent Start/Stop identities, all successful
Writes appear in syscall traces. Immediate payloads have writer Open/Close and later
Reads but no Write under any owner, nor any Write elsewhere under those shell PIDs.
All six held controls have exact-sized correct-path Writes. File retry refusals and
exhaustion zero, high water 842; 1,728 scheduled callbacks. Periodic FileOps counters
were not emitted before this shorter cell ended: path/ring counters unavailable.

## Strong evidence of operation-time descriptor lifetime defect

CALDERA trace shows the shell save stdout's pipe, dup3 the payload FD onto stdout,
close the original FD, successfully write 43 bytes **to the payload**, and restore
the saved pipe about 64 microseconds after Write entry. Lintap emits a same-shell,
same-size Write at that **same restored pipe**, not the payload. Reader pipe Writes
belong to different PIDs and are not the compared row.

High confidence in the behavioral defect and descriptor-lifetime explanation; exact
internal cache/fallback branch remains inferred. Kernel checks regular FD and emits
FD/device/inode at entry. Userspace resolves by `(PID, FD)` cache or current `/proc`,
memoizes fallback, and lacks dup tracking or inode/device validation of the target.
The hold postpones both restoration and exit, so it does not isolate those two effects.
<!-- GROUND_TRUTH: ../wintap/wintap/platform/linux/sensor/ebpf/FileOpsSensor.cs §HandleEvent, GetPathFromFd; ../wintap/wintap/platform/linux/sensor/ebpf/tracers/file_ops_tracer.bpf.c §t_write_ent -->

Human asked whether a general fix is needed. Recommended scope: general operation-time
file identity and FD-lifetime handling, not shell/CALDERA special-casing. A regular-file
Write must not acquire an unrelated pipe target from a reused descriptor; preserve
unresolved identity evidence if no validated path exists. Dup tracking alone may not
cover process exit, inheritance, FD reuse, rename, inode reuse or mount context.
[[wiki/todo/linux-file-fd-redirection-path-lifetime]] tracks design, not authorization.

## Network: both observed TCP conversations represented, not all activity

Earlier installed run: 11 TCP increment rows/21 emitted events/two ConnIds (Sandcat
seven rows/17 events; curl four/four), without packet oracle.

New packet capture: 99 packets, **93 IPv4 TCP across two payload-bearing bidirectional
five-tuples**, plus six ARP. Both tuples have correctly owned RAW_PROCESS_CONN_INCR
rows and owners join captured process identities. No unknown network identities in
inspected output, TCP attribution retries zero. Target-side only; no server sensor or
server Accept-owner coverage claim.

| Conversation | Wire packets | Payload packets | Increment rows | Sum EventCount |
|---|---:|---:|---:|---:|
| Sandcat/server | 81 | 55 | 11 | 27 |
| curl/server | 12 | 3 | 4 | 4 |
| Total TCP | 93 | 58 | 15 | 31 |

TCP probes intentionally sample send/recv once per second per socket/direction and
use requested entry lengths. ACKs, retransmissions and ARP are not these process I/O
observations. curl wire payload: 136 request/619 response bytes; Recv row: **102,400
requested bytes**, not actual received bytes. EventCount is emitted observations
aggregated into rows, not packets. No packet/byte completeness claim is possible.
<!-- GROUND_TRUTH: ../wintap/wintap/platform/linux/sensor/ebpf/tracers/network_ops_tracer.bpf.c §kprobe__tcp_sendmsg, kprobe__tcp_recvmsg -->

curl has Connect/Send/Recv/Disconnect. **Sandcat Disconnect is absent**, despite
process Stop, including identity-independent/malformed-tuple searches. No FIN observed;
pcap ended about 36 ms after process death. tcpdump reports 106 filter-received versus
99 captured, zero kernel drops: queued tail may be omitted despite zero drops. Exact
tcp_close task/socket/probe sequence was not traced. Close/shutdown timing or socket
lifetime is a low-confidence hypothesis, not established producer loss; send/recv
sampling does not explain a separate close hook. Further shutdown-tail evidence needed.

Same-agent UDP increment rows lack string addresses and cannot be assigned to the
two-host tuples. IPv6, multicast, all UDP and server-side coverage are unqualified.
Answer: **2/2 observed IPv4 TCP conversations represented, not all network activity**.

## End state

### Additional live validation source

Human identified CALDERA's installed open-source checkout as available for deeper
behavior validation. Confirmed live `/opt/caldera` checkout and Sandcat Go sources at
`/opt/caldera/plugins/sandcat/gocat/` on the disposable server VM; server checkout HEAD
`b24f6e7a99cab19cbf417009bda9b9c6c81abc31`. Sandcat plugin revision/build configuration
must be checked separately before equating server HEAD with downloaded agent source.
Use live source for executor launch, HTTP connection reuse and shutdown expectations;
source intent does not prove actual runtime close/probe behavior. Do not copy source
into raw/wiki or claim further source analysis has already explained the missing close.
<!-- HUMAN-REPORTED: installed CALDERA checkout is available for validation; live path existence and server HEAD verified during this follow-up. -->

Thirty synthetic cases and five CALDERA steps execute successfully. First stop 3.45 s,
lower-load stop 4.22 s. Sensor/pidstat inactive, test agent absent, original environment
restored and temporary diagnostic overrides removed. Quality regressions rerun 22/22.
Private pcap/traces/manifests/parquet/logs/analysis retained outside wiki. No actual
host/account/address/pipe/PID values persisted; no repair, commit or push.

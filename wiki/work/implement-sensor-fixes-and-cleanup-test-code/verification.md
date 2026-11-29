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
last_validated: 2026-11-28
repo_scope: cross-repo
implementation_area: analytics
event_domain: cross-domain
audience: mixed
status: draft
source_paths: wiki/work/implement-sensor-fixes-and-cleanup-test-code; ../wintap/developer_docs/audits; ../Wintap-PyUtil/tests; streamlit/projects; validation
tags: [feature-work, testing, verification, sensor-fixes]
---

# Verification: Sensor Fixes and Test Cleanup

## Milestone report and current disposition — 2026-11-29

Reviewer summary:
[[wiki/work/implement-sensor-fixes-and-cleanup-test-code/milestone-engineering-report]].
Bounded lookup reuse substantially improves measured resolver pressure and lifecycle
presence. Opt-in readiness/window completion has short boundary proof. Two fresh-state
burst failures and a partially improved one-worker control still fail coverage/tail
gates; **original burst support is not qualified**. Current native Linux suite passes
249/249, but test/presence/drain passes do not close kernel/operation accounting,
resource plateau or stop-under-load qualification. Earlier launch/pending descriptions
below are historical; use subsequent results and the report for current disposition.
Report estimates and next-iteration decisions are provisional and pending review.

## Option 1 candidate — 2026-11-28 (testing in progress)

Human authorized implementation/testing of option 1. Candidate `lmb-01` coalesces
Linux durable identity reads using at most 2,048 PID snapshots / 16 lifetimes each,
100 ms expiration, event-time selection and lifecycle/maintenance invalidation.
This groups lookup work, not telemetry messages; payloads, retry bounds, synchronous
registration and parent rules remain unchanged. Full-history reads remain durable.
Native Linux tests now pass **232/232**, including six new cache/resolver cases; the
self-contained Release arm64 publish succeeds. Existing warnings remain.

The first smoke launcher failed before workload generation because the workload
script lacked executable permission; the launcher now invokes the explicit Python
interpreter. That attempt is excluded and retained. The fresh 180-second process+
network smoke completed **1,056 acknowledged pairs**, with all child Start/Stop,
expected parent-record and Start-lineage assertions passing. Present expected Start
receipt delay p50/p95/max was **0.344 / 3.370 / 4.508 s**; Stop was **0.402 / 3.413 /
4.259 s**. Collector status was zero and measured stop-to-exit **5.04 s**. The host
tool connection timed out, but the VM-side capture continued and its manifest and
independent readback were recovered; the run was not relaunched or counted twice.
This is a short process/lineage gate, not file/TCP completeness or sustained-load
acceptance. The 20-minute original-load process+network and all-three comparisons
below use the same repair plus aggregate snapshot diagnostics. Source and existing
dirty work remain uncommitted; no installed service,
package or target was replaced.
<!-- GROUND_TRUTH: ../wintap/wintap/core/infrastructure/ProcessLookupSnapshotCache.cs; ../wintap/wintap/core/infrastructure/ProcessResolver.cs; ../wintap/tests/Lintap.Tests/ProcessLookupSnapshotCacheTests.cs; ../wintap/tests/Wintap.Tests/ProcessResolverTests.cs; ../wintap/devtools/linux_mixed_candidate_run.py -->

### lmb-01 process+network comparison — substantial improvement, partial gates

The candidate completed **1,203.43 seconds / 343 batches / 7,392 acknowledged
pairs**, no workload error, collector status zero and no forced stop. Independent
PID/birth readback passed **7,392/7,392** child Starts, Stops, expected parent records
and Start-lineage assertions (5,544 parent-waits / 1,848 exits-first). Present-row
Start receipt delay p50/p95/max was **0.370 / 4.093 / 5.689 seconds**; Stop was
**0.420 / 4.128 / 5.194 seconds**. This contrasts with baseline Start 161.5/258.8/
269.5 seconds, Stop 236.2/357.6/365.8 seconds and only 4,067 full assertions out of
7,456. Actual candidate input was approximately 6.14 pairs/s, baseline 6.21 pairs/s;
the workload settings/source were unchanged, but this is not an identical event-rate
replay and capture includes uncontrolled VM activity.

Across 15 matched steady diagnostic windows, median reported resolver hold/elapsed
fell from **98.3% to 26.6%**. Identity-read SQL fell from **417,305 calls / 664.26 s**
over 908 elapsed seconds to **48,573 calls / 81.06 s** over 905 elapsed seconds.
These are completion-window aggregate metrics; nested lock scopes and non-atomic
snapshots prevent treating the hold ratio as exact physical lock occupancy. Cache
diagnostics show repeated lookup reuse (for example 8,726 hits / 2,306 misses in a
late interval), with bounded entries. Maintenance sweeps remained at **20–122 ms**
rather than the baseline's multi-second stalls. The intervention plus lifecycle
recovery supports identity-read amplification at the shared resolver as a major
mechanism; it does not classify every previously absent event or prove exclusivity.

TCP retries reported **51,526 scheduled/invoked**, **zero capacity/stopped refusals,
zero exhaustion**, zero pending, high-water 603 and maximum sampled residence
1.964 seconds. Parent retries reported 3,389 attempts, zero refusals/exhaustion and
zero pending. Output had **66,711 TCP rows**, **66,393** for controlled child
identities, representing **7,378/7,392** expected owners; **5,742/5,751** expected
unique ports appeared in unfiltered TCP output. Improved presence is not exact
connection/byte completeness: aggregation/sampling remain, and 14 expected owner
identities lack TCP rows. Every serializer reported complete with zero remaining,
Parquet failures/drops and serializer drops. Stop-to-process-exit was **3.46 seconds**.

**Disposition:** retain candidate for all-three comparison, not full acceptance.
This cell passes its independent child lifecycle/Start-lineage checks and stop
budget, but the strict latency max is exceeded and kernel-to-registration p99/full
producer-loss accounting, TCP completeness and resource plateau are not established.
FileOps was disabled. The subsequent original-load all-three cell is reported below;
no structural redesign, deployment or commit is authorized by this result.
<!-- GROUND_TRUTH: ../wintap/devtools/linux_mixed_process_readback.py; ../wintap/devtools/linux_mixed_candidate_run.py; ../wintap/wintap/core/infrastructure/ProcessLookupSnapshotCache.cs; ../wintap/wintap/core/infrastructure/ProcessResolver.cs; ../wintap/wintap/core/infrastructure/DuckDbOperationMetrics.cs -->

### lmb-01 all-three comparison — lifecycle recovery, remaining coverage/tail gaps

The unchanged workload completed **1,203.00 seconds / 342 batches / 7,376
acknowledged pairs** (approximately 6.13 pairs/s). Workload and collector status
were zero; no forced stop. All **7,376** expected child Starts, Stops, parent records
and Start-lineage presence assertions passed: 5,532 parent-waits and 1,844 exits-first.
Baseline all-three had 5,943 Starts, 2,690 Stops and 2,649 full assertions out of
7,472 pairs. These are presence checks, not exactly-once or separate fork/exec/Stop
lineage validation. Generator rate differs slightly; this is matched configuration,
not deterministic replay.

| Present-row receipt delay | p50 | p95 | p99 | max |
|---|---:|---:|---:|---:|
| Start | 0.411 s | 4.970 s | 5.923 s | 6.702 s |
| Stop | 0.450 s | 4.725 s | 5.300 s | 5.863 s |

Across 15 matched steady windows, median reported resolver hold/elapsed fell from
**98.1% to 34.1%**. Identity-read SQL fell from **686,156 calls / 728.02 seconds**
over 909 elapsed seconds to **78,853 calls / 118.91 seconds** over 904 elapsed
seconds. Maintenance receipts were **18–101 ms**. Completion-window metrics include
nested scopes and are not exact physical occupancy or unique-event accounting.
Together with the process+network intervention, this supports retaining bounded
read reuse as an effective repair for the severe shared-resolver backlog mechanism.

File retries: **39,466 scheduled/invoked**, high-water 457, max sampled residence
2.197 s. TCP: **61,945 scheduled/invoked**, high-water 647, max 2.199 s. Parent:
**4,784 scheduled/invoked**, high-water 62. All reported zero capacity refusals,
exhaustion, callback errors and final pending; stream retries also had zero stopped
refusals. All serializers reported complete, zero remaining, Parquet failures/drops
and serializer drops. Stop-to-exit was **8.58 seconds**, versus baseline **8m29s**.
Sampled FileOps queue reports had zero drops/summary-enqueue failures and late depths
zero; reported kernel reservation failures were zero. These do not close unmeasured
upstream loss or prove staged detach/drain accounting. Collector-self suppression
remains intentional filtering, not workload loss.

Independent domain presence readback found:

- **TCP:** 66,293 rows, 65,971 controlled-child rows; **7,330/7,376** expected
  owners represented (46 absent). Unfiltered port presence: **5,724/5,749** unique
  expected ports. This is not exact connection or transfer-byte completeness.
- **File:** 357,011 rows, 176,272 controlled-child rows; **7,304/7,376** expected
  owners represented (72 absent), **29,210/29,504** exact expected owner/path pairs
  represented (294 absent). Controlled activities included Open, Write, Close, Read
  and Delete; presence does not establish operation/EventCount/byte conservation.
  FileOps remained **partial**, with auxiliary open/unlink hooks unavailable.

The readback tool now retains aggregate domain presence and lifecycle p99 in private
run evidence. It uses the current capture VM boot epoch, so must run before reboot;
per-identity clock ticks come from the oracle. An initial attempt to save aggregate
domain results without privileges failed on evidence-directory permissions; rerunning
the versioned readback with the capture's privileges retained the results successfully.
No sensitive identities or raw paths are copied into the wiki.

**Disposition:** retained, partially qualified candidate; not full mixed-sensor
acceptance. Both original-load cells recovered the tested lifecycle presence and
short shutdown, but latency p99/max, complete file/TCP ownership/conservation,
resource plateau, aged-state/stop-under-load, and staged upstream accounting remain
open. No queue enlargement, extended retry bounds or unsafe timed native cleanup
was introduced. Native Linux regressions now pass **232/232, zero skips/failures**,
including truncation fallback and disabled-cache tests added after publish; these
test-only additions do not change the measured managed artifact. Next iteration
should locate residual file/TCP gaps and burst tail cost with bounded stage evidence,
not repeat an unchanged soak or infer a zero-loss claim from serializer drain.
<!-- GROUND_TRUTH: ../wintap/devtools/linux_mixed_process_readback.py; ../wintap/wintap/core/infrastructure/ProcessLookupSnapshotCache.cs; ../wintap/wintap/core/infrastructure/ProcessResolver.cs; ../wintap/tests/Lintap.Tests/ProcessLookupSnapshotCacheTests.cs; ../wintap/tests/Wintap.Tests/ProcessResolverTests.cs; ../wintap/wintap/platform/linux/sensor/ebpf/FileOpsSensor.cs; ../wintap/wintap/core/infrastructure/DuckDbOperationMetrics.cs -->

## Linux mixed-sensor B0 instrumentation checkpoint — 2026-11-28

### Residual-gap diagnostic follow-up launched — 2026-11-29

Human requested the next test. A fresh **300-second all-three diagnostic capture**
is running on the authorized development VM, using the same measured candidate
binary/tracers and normal ETL, with unchanged 16/128/every-20/three-second workload
settings. Existing bounded attribution tracing is enabled: delivery budget of
32,768 buffered / 250,000 accepted records / 128 MiB, file scope restricted to the
workload root. Non-file records are not prefix-filtered; trace saturation/refusals
must be measured and uncovered gaps must not be classified from absent receipts.
The launcher now samples collector RSS, threads, process CPU counters and I/O every
two seconds to private evidence. No collector semantics or binary were changed.

The diagnostic completed **1,840 pairs**, all expected lifecycle/Start-lineage
presence checks passed; clean stop-to-exit **4.37 seconds**. Start p50/p95/p99/max:
**0.412/4.532/5.221/5.666 seconds**; Stop **0.491/4.833/5.547/5.693 seconds**.
File output represented **1,824/1,840 owners**, **7,291/7,360 owner/path pairs**;
TCP represented **1,838/1,840 owners**. The trace exhausted both budgets: 250,000
accepted, 228,125 written, 21,875 byte refusals and 1,789,531 other refusals, no
reported I/O errors. Retained trace spans only **60.97 seconds**. All 69 absent
file owner/path pairs lack qualified trace receipts, so their fate is unresolved.

Both missing TCP owners have qualified producer-prepared, owner-resolved, Esper-call
and Esper-return receipts at approximately **8.12–8.14 seconds** after first trace
receipt. TCP callback initialization was at **8.204 seconds**, and ETL callbacks
ready at **8.448 seconds**. No TCP projection errors were logged. This supports a
startup readiness/listener ordering explanation for those two owners, not a
resolver miss or proven generic downstream-loss mechanism. The launcher previously
waited only for Network capability, which can precede ETL readiness; earlier
owner-presence deficits must not all be interpreted as steady-state loss.

Resource samples show startup peak RSS around **1.26 GiB**, then approximately
**464–583 MiB** after the first minute with maximum thread count falling from 53
to 49. This short window is not an aged-state plateau or burst-cost causal proof.

The launcher now waits for explicit ETL readiness plus Network capability before
starting the workload. A fresh five-minute comparison with the same artifact and
trace budget is running, without changing collector startup semantics. This
controls workload readiness, not general boot-capture correctness. Trace budget
exhaustion still constrains later-event classification; budgets were not enlarged.

This is a targeted diagnostic, **not another original-load acceptance soak**.

#### Readiness-controlled diagnostic result — 2026-11-29

Fresh run completed **1,824 pairs**, all expected child lifecycle/Start-lineage
presence checks passed, collector/workload status zero, shutdown **5.40 seconds**.
File presence now passes **1,824/1,824 owners** and **7,296/7,296 exact owner/path
pairs**; operation/byte conservation is still unproven. Start p50/p95/p99/max:
**0.406/4.482/5.224/5.759 seconds**; Stop **0.469/4.468/5.218/5.409 seconds**.
TCP represents **1,808/1,824 owners**; every absent owner belongs to the **final
16-pair batch**, across 14 fast and two long children. TCP retries reported zero
refusals/exhaustion/errors/pending; serializer reported complete with zero drops.

Trace again saturates: 250,000 accepted, 226,332 written, 23,668 byte refusals,
1,793,651 other refusals; retained span **65.34 seconds**. The final batch has no
qualified trace coverage, so receipt absence cannot classify its fate. However,
`tcp.epl` emits only on termination of its 10-second context, making unexpired
projection-window residue a specific hypothesis for final-batch absence, separate
from startup readiness and steady-state resolver backlog.
<!-- GROUND_TRUTH: ../wintap/wintap/core/etl/esper/tcp.epl §output snapshot when terminated; ../wintap/devtools/linux_mixed_process_readback.py; ../wintap/devtools/linux_mixed_trace_readback.py -->

A fresh diagnostic comparison is running with the same readiness gate, binary,
workload and bounded trace plus an explicit **15-second post-workload wait before
SIGTERM**. This changes the capture tail, not collector semantics. It tests whether
normal context expiration recovers the absent TCP owners; it is not a staged
shutdown-drain repair or sustained-load acceptance. Resource windows in the ready
run show rising RSS after startup (roughly 482–637 MiB over minutes one through
five), so no resource-plateau claim is made.
<!-- GROUND_TRUTH: ../wintap/devtools/linux_mixed_candidate_run.py -->

#### Readiness plus context-expiration control — 2026-11-29

##### Opt-in readiness/barrier short boundary result

##### Opt-in readiness/barrier 20-minute result — 2026-11-29

**Retained-capture interval/operation analysis — 2026-11-29:** versioned independent
analysis localizes the worst expected tail to **batch 339, a 128-pair burst at
1,187.42 seconds**. Burst generation took 0.904 s. Start max 10.918 s (77/128 over
5 s), Stop max 11.974 s (94/128 over 5 s); successor batches 340/341 also retain
elevated tails. All four absent payload Writes and five absent Deletes belong to
this same burst. Every expected path has Open/Read/Close evidence; exact owner/path
presence alone concealed activity gaps.

Payload Write sums: **29,564 events / 121,094,144 requested bytes**, versus
**29,568 paths / 121,110,528 payload bytes**; four paths lack Write and account for
the 16,384-byte deficit. Delete: **29,563 events/paths**, five absent. Read covers
all 29,568 paths with 59,132 events / 121,153,276 requested bytes, exceeding payload
bytes by 42,748. Read requested-at-entry counts include additional/EOF requests;
this difference is not successful-transfer inflation or a conservation violation.
No missing activity is yet classified as kernel, attribution, managed or projection
loss. Aggregate retry refusals cannot be assigned to these specific paths.

Around the late burst, sampled collector CPU rises to approximately **1–1.25 cores**
for about 14 seconds and RSS rises from roughly 615 to 658 MiB then falls. Maintenance
reports only **51 ms** near this period, so its measured duration cannot explain a
12-second tail alone. Poller diagnostics show lag beyond five seconds across streams,
while FileOps sampled queue depth remains small. This correlates a burst/recovery
episode, not a unique causal stage; aged state, host contention and diagnostics
completion windows remain confounders.

A fresh-state **120-second all-three burst comparison** is running with the same
artifact, original rate/bursts, opt-in readiness/barrier, no pre-stop wait, tracing
off and resource sampling on. It tests early burst recovery against the late-capture
episode without changing queue/cache bounds or collector semantics. Results pending.
<!-- GROUND_TRUTH: ../wintap/devtools/linux_mixed_interval_readback.py; ../wintap/devtools/linux_mixed_sensor_soak.py; ../wintap/devtools/linux_mixed_candidate_run.py -->

**Fresh-state burst result — failed performance/domain gates:** completed **672
pairs**, all lifecycle/Start-lineage checks pass, but Start p50/p95/max
**6.021/26.584/28.962 seconds**, Stop **7.028/28.329/31.075 seconds**. Only
**413/672 TCP owners**, **580/672 file owners**, **2,108/2,688 file owner/path
pairs** represented. Write appears on 1,775/2,688 paths; Delete 1,762/2,688.
Gaps begin at the first 128-pair burst (batch 19) and extend through successors.
No pre-stop wait; status zero, shutdown **19.20 seconds**, ETL reports complete.
Lifecycle completion and ETL drain do not rescue failed domain/performance gates.

File retries report **8,958 capacity refusals / 1,006 exhausted**; TCP **1,710
refusals / 706 exhausted**, final pending zero. Second diagnostic interval reports
resolver hold **61.06 seconds**, wait **273.43 seconds**, identity SQL **27.30
seconds** and registration SQL **24.27 seconds**, versus first-interval hold 25.31 s.
Snapshot reuse remains substantial; no evictions. Initial maintenance was 18 ms.
Fresh state therefore does not prevent recurrence: aged state is **not necessary**,
and the smaller repair is load-sensitive rather than sufficient for unconditional
original-pattern support. Mixed comparisons show improvement, not guaranteed bounds.

One instrumented two-minute repeat is running with VM-wide CPU/load, pressure and
disk counters added to existing two-second private resource sampling. Same artifact,
workload and opt-in barriers; no enlarged queues/cache/retry limits. This distinguishes
host-resource pressure from collector serialized work without attributing either
prematurely. Repeated unchanged soaks beyond this targeted evidence are not planned.
<!-- GROUND_TRUTH: ../wintap/devtools/linux_mixed_interval_readback.py; ../wintap/devtools/linux_mixed_candidate_run.py; ../wintap/wintap/core/infrastructure/DuckDbOperationMetrics.cs -->

**Pressure-instrumented repeat — failure reproduced:** **672/672 lifecycle/Start-
lineage presence checks** pass, but Start p50/p95/max **6.895/33.773/36.267 s**,
Stop **8.304/28.411/29.401 s**. TCP **396/672 owners**, file **501/672 owners**,
**1,826/2,688 owner/path pairs**; payload Write **1,584/2,688 paths**, Delete
**1,590/2,688**. Gaps again begin at burst batch 19 and persist through successors.
Status zero, no pre-stop wait or forced stop, shutdown **26.59 s**. File retries:
**9,221 capacity refusals / 1,853 exhausted**, TCP **1,655 / 864**; final pending
zero does not qualify event completeness.

During the first minute after burst, sampled collector CPU averaged **1.023 cores**,
max 1.274; VM aggregate busy averaged **27.94%**, max 35.65%. Mean I/O-wait
**3.62%** (max 5.57%), reported steal zero; CPU pressure avg10 mean 5.67%, I/O
pressure avg10 mean 4.10%, memory pressure zero. This does **not** support whole-VM
CPU saturation or memory pressure as the sole explanation. I/O latency remains
plausible; pressure and guest steal cannot rule out host scheduling/storage effects.
Process CPU calculations use the development VM's 100 Hz tick scale. Private raw
resource samples retain disk counters for further analysis; no disk-latency proof
is inferred from I/O-wait alone.

Second interval resolver reported hold **55.49 s / approximately 60 s**, wait
**238.30 s**, identity SQL **24.16 s**, registration SQL **21.37 s**. Initial
maintenance only 24 ms. Snapshot reuse did not prevent shared-stage saturation;
individual-event retry work again amplifies delayed lifecycle registration. The
two fresh-state failures establish a repeatable unsupported burst/recovery envelope,
not unique-event or caller-level causal attribution.

**Design checkpoint:** retain bounded lookup reuse as a measured improvement, but
do not promote it to unconditional original-load support. Stop unchanged soaks and
queue/timeout enlargement. Next repair hypothesis must reduce lifecycle competition
with owner/retry SQL or isolate lifecycle ingestion while preserving synchronous
durable identity publication, PID lifetime boundaries, parent rules and bounded
memory. Review mutation-safe closed-lifetime population/read reuse first; asynchronous
persistence is a separate structural tradeoff, not silently authorized by a failing
test. Default readiness/barrier flags remain opt-in. No deployment/commit/push.
<!-- GROUND_TRUTH: ../wintap/devtools/linux_mixed_interval_readback.py; ../wintap/devtools/linux_mixed_candidate_run.py; ../wintap/wintap/core/infrastructure/ProcessResolver.cs; ../wintap/wintap/core/infrastructure/AttributionRetryQueue.cs; ../wintap/wintap/core/infrastructure/DuckDbOperationMetrics.cs -->

**Worker-overhead profiling control launched — 2026-11-29:** before editing
closed-lifetime/cache publication, use the existing documented
`WINTAP_DUCKDB_RESOLVER_THREADS=1` control on the same binary and 120-second original
all-three workload, readiness/barrier flags, no pre-stop wait, tracing off and
resource sampling on. It changes only resolver DuckDB worker configuration, not
query/lifetime/parent/persistence semantics or queue bounds. Compare SQL cost, burst
tails, activity coverage and retry outcomes with the two retained fresh failures.
This is a diagnostic configuration intervention, not default promotion, proof of
exclusive causality or acceptance. Result pending. No new managed implementation.
<!-- GROUND_TRUTH: ../wintap/wintap/core/infrastructure/ProcessResolver.cs §InitializeDatabase; ../wintap/BUILD_AND_TEST.md; ../wintap/devtools/linux_mixed_candidate_run.py -->

**One-worker result — improved recovery, gates still fail:** completed **656 pairs**
(one fewer normal batch than the preceding 672-pair captures; not a perfectly equal
event-count comparison), workload/collector status zero, no forced stop or pre-stop
wait, shutdown **6.88 s**, ETL complete. Effective one-worker setting confirmed in
startup log. All lifecycle/Start-lineage checks pass; TCP **627/656 owners**, file
**656/656 owners**, **2,606/2,624 exact owner/path pairs** represented.

Start p50/p95/p99/max **1.030/14.552/16.045/16.301 s**; Stop
**1.158/15.481/16.327/16.517 s**. Worst tails remain at burst batch 19, with
successor delays declining below five seconds by batch 24. All absent payload
activities localize to batch 19: Open 25, Write 64, Read 24, Close 27, Delete 61.
Write requested-byte deficit **262,144 bytes** equals 64 payloads. File retries:
**530 capacity refusals, zero exhausted**; TCP **283 refusals, 89 exhausted**;
both streams report zero callback errors/stopped refusals/final pending.

Second 60-second diagnostic interval: reported hold **40.16 s**, wait **139.92 s**,
identity SQL **12.80 s / 6,230 calls**, registration SQL **20.51 s / 3,654 calls**.
Compared with the pressure repeat's 55.49 s hold and 24.16 s identity SQL, this
supports worker-configuration sensitivity, not exclusive causality or sufficient
capacity. Different event counts, scheduling and completion windows limit inference.
Default DuckDB worker configuration remains unchanged; do not promote a passing
shutdown or faster recovery to event completeness.

Source-review follow-up: `GetPidHash` only returns early for a positive snapshot;
qualified negative snapshots still enter `_dbLock` and execute procfs fallback.
This cell reports **13,635 fallback calls / 169.1 ms** in its second interval:
procfs duration itself is small, but call/lock amplification merits measurement.
Closed-lifetime identities are cached on later identity resolution or maintenance,
not eagerly after every successful Stop; hash lookups only use the special
exit-evidence cache before snapshots. Any next reuse edit must test out-of-order
Stop/Start, duplicate exec/Refresh, PID reuse, metadata invalidation, SQL failures
and cache bounds without publishing identity before durable registration. No further
unchanged soak or automatic worker-default change follows this diagnostic.
<!-- GROUND_TRUTH: ../wintap/devtools/linux_mixed_process_readback.py; ../wintap/devtools/linux_mixed_interval_readback.py; ../wintap/wintap/core/infrastructure/ProcessResolver.cs §GetPidHash, RegisterProcess, ResolveProcessIdentityAtTime, CacheHistoricalIdentity -->

Original-load all-three cell completed **7,392 acknowledged pairs**, with zero
workload/collector error, no forced stop and **zero post-workload wait**. Independent
readback passes all **7,392** child lifecycle/Start-lineage and TCP-owner presence
checks, **29,568/29,568 file owner/path pairs**, and **5,785/5,785** unfiltered
expected unique TCP port presence checks. SIGTERM-to-exit **6.68 seconds**. ETL
reported complete; no barrier-failure or incomplete-serializer message was found.
Attribution tracing was off; detailed synchronous ordering proof comes from the
short trace above, not invented per-event evidence from this cell.

| Present expected receipt delay | p50 | p95 | p99 | max |
|---|---:|---:|---:|---:|
| Start | 0.440 s | 4.830 s | 6.641 s | 10.918 s |
| Stop | 0.499 s | 5.079 s | 8.586 s | 11.974 s |

Across 15 matched steady windows / 909 elapsed seconds, median reported resolver
hold ratio **33.9%**, identity-read SQL **73,652 calls / 114.14 seconds**.
Maintenance **32–83 ms**. Aggregate/nested-scope occupancy caveats still apply.
Parent retries: 3,127 scheduled/invoked, zero refusals/exhaustion/errors/pending.
File: 37,607 scheduled/invoked, **27 capacity refusals**; TCP: 60,787
scheduled/invoked, **8 capacity refusals**. Both streams have zero exhaustion,
callback errors, stopped refusals and final pending. These refusals are not assigned
to controlled workload events and remain a loss/accounting concern despite complete
owner/path presence. Presence does not establish exactly-once or operation/byte
conservation; controlled Delete rows total 29,563 versus 29,568 expected payload
paths, so any-operation path coverage is specifically not Delete completeness.

Two-second samples show startup RSS peak **1,466.6 MiB**; subsequent four-minute
windows rise from **509.1–620.6 MiB** at minutes 4–8 to **591.7–680.6 MiB** at
minutes 16–20. Threads peak at 51. No stable resource plateau is established.

**Disposition:** existing opt-in readiness/barrier paths pass tested durable
lifecycle/file-path/TCP-owner presence and short no-wait shutdown under this load.
The bounded resolver repair's improvement persists. **Full acceptance fails/ remains
open** on strict receipt tails, retry refusals, resource plateau, operation/byte and
kernel/managed accounting, aged state and stop-under-load. Default readiness/barrier
behavior is unchanged. Do not deploy or declare zero loss from this run. Next
measurement should localize the approximately 12-second tail intervals and refusal
bursts using bounded interval evidence, and reconcile supported file operations;
additional unchanged soaks or larger retry/cache bounds are not justified alone.
<!-- GROUND_TRUTH: ../wintap/devtools/linux_mixed_process_readback.py; ../wintap/devtools/linux_mixed_candidate_run.py; ../wintap/wintap/core/infrastructure/EtlShutdownBarrier.cs; ../wintap/wintap/core/etl/WintapETL.cs; ../wintap/wintap/core/infrastructure/AttributionRetryQueue.cs -->

The 20-second live test completed **96 pairs**: all lifecycle/Start-lineage and TCP
owner presence assertions passed, all **384/384 file owner/path pairs** present.
No pre-stop wait; collector/workload status zero, no forced stop; SIGTERM-to-exit
**5.67 seconds**. Full bounded trace retained **97,168/97,168 records**, zero
refusals, byte refusals, errors or truncation. A fresh native publish had the **same
managed DLL hash** as the retained candidate, so this tested existing opt-in paths,
not a new managed implementation. Linux suite now includes readiness/barrier tests:
**249/249 pass**, zero skips/failures.

Readiness receipts preceded collector startup. Relative to service stop, collectors
returned at **2.162 s**, final retries flushed at **2.167 s**, Esper clock frozen at
**2.304 s**, window advancement completed at **2.359 s**, callback quiescence at
**2.361 s**, ETL shutdown complete at **5.475 s**. Within the synchronous window
advance, trace recorded **146 TCP projection rows** and **736 serializer acceptance
receipts**. All nine callback sets joined with zero active callbacks, and all nine
serializer shutdowns completed; no failed boundary receipt. This directly verifies
active projection-window completion before callback cutoff for this short cell,
without a real-time pre-stop sleep. It is not per-kernel-event reconciliation,
operation/byte conservation, stop-under-load or long-term performance acceptance.

A **20-minute original-load all-three** comparison is now running with opt-in
readiness and shutdown barrier enabled, **zero post-workload wait**, normal ETL,
two-second resource sampling and attribution tracing disabled. This avoids trace
saturation overhead; detailed boundary proof remains from the short trace, while
the longer run will check durable presence, receipt tails/resources and reported
shutdown completion. Default startup/shutdown behavior remains unchanged pending
broader qualification; no deployment, commit or push.
<!-- GROUND_TRUTH: ../wintap/wintap/core/infrastructure/EtlShutdownBarrier.cs; ../wintap/wintap/core/etl/WintapETL.cs; ../wintap/wintap/core/infrastructure/WintapSvcCore.cs; ../wintap/tests/Lintap.Tests/Lintap.Tests.csproj; ../wintap/devtools/linux_mixed_candidate_run.py; ../wintap/devtools/linux_mixed_process_readback.py -->

**Following scoped verification launched:** existing Linux opt-in ETL readiness and
shutdown-barrier paths are being tested on an isolated native publish. A 20-second
all-three workload stops with **zero pre-stop wait**, readiness and shutdown-barrier
flags enabled, normal ETL and bounded trace. This short boundary probe is intended
to retain end-of-run receipts within existing trace budgets, not establish load
acceptance. Verify producer stop → retry flush → Esper clock freeze/window advance
→ callback cutoff/join → serializer/Parquet drain, with explicit failed/incomplete
outcomes. Default collector semantics remain unchanged.

Native Release publish succeeds. Linux tests initially passed 232/232; linking the
existing shared readiness/barrier suites into the Linux test project now yields
**249/249 passing, zero skips/failures**, including timeout, clock failure/overflow,
callback cutoff/join and readiness failure contracts. Live boundary readback remains
pending. The prior candidate artifact is retained; this new publish is separately
fingerprinted and is not silently substituted for earlier measurements.
<!-- GROUND_TRUTH: ../wintap/wintap/core/infrastructure/EtlShutdownBarrier.cs; ../wintap/wintap/core/infrastructure/EtlStartupReadiness.cs; ../wintap/wintap/core/etl/WintapETL.cs; ../wintap/wintap/core/infrastructure/WintapSvcCore.cs; ../wintap/tests/Lintap.Tests/Lintap.Tests.csproj; ../wintap/tests/Wintap.Tests/EtlShutdownBarrierTests.cs; ../wintap/tests/Wintap.Tests/EtlStartupReadinessTests.cs -->

The same-artifact five-minute run with explicit ETL-ready workload gating and a
**15-second post-workload wait before SIGTERM** completed **1,824 pairs**. All
expected child lifecycle/Start-lineage presence checks passed. File presence passed
**1,824/1,824 owners**, **7,296/7,296 owner/path pairs**. TCP presence passed
**1,824/1,824 owners**, with **1,717/1,717** expected unique ports represented in
unfiltered TCP output. Workload/collector status zero, no forced stop; SIGTERM-to-exit
**5.60 seconds**, excluding the deliberately added 15-second pre-stop interval.

Start receipt delay p50/p95/p99/max: **0.383/4.375/4.936/5.213 seconds**;
Stop: **0.443/4.343/4.608/4.727 seconds**. Trace still exhausted its budgets,
with 250,000 accepted / 227,595 written / 22,405 byte refusals / 1,786,910 other
refusals and a **67.55-second** retained span. Completeness here comes from independent
Parquet presence joins, not full trace coverage. Resource sampling does not establish
a long-term plateau or causal burst-cost explanation.

**Finding:** removing early workload startup recovered file presence in the prior
readiness control; allowing normal context expiration recovered TCP owner presence
in this control. Together with the prior final-batch localization and TCP query's
termination-only output, the comparison supports startup-readiness and context-tail
effects as concrete explanations for these diagnostic gaps. These controls do not
retroactively classify every absent owner in the 20-minute captures, repair general
boot collection or prove shutdown flushes live contexts. A longer wait is not a
sustained-backlog or staged-drain fix.

**Next scoped work:** verify collector readiness and active Esper-context termination
at shutdown with explicit boundary accounting before changing startup/shutdown code;
validate file EventCount/requested-byte and TCP sampled-byte semantics separately.
Keep strict latency/resource/aged-state gates open. Candidate lookup reuse remains
retained; no new managed repair, deployment, commit or acceptance claim.
<!-- GROUND_TRUTH: ../wintap/devtools/linux_mixed_process_readback.py; ../wintap/devtools/linux_mixed_trace_readback.py; ../wintap/devtools/linux_mixed_candidate_run.py; ../wintap/wintap/core/etl/esper/tcp.epl -->
After completion, join expected owner/path and TCP identities against the trace and
Parquet, distinguish observed producer/retry/projection/output boundaries, and
correlate burst tails with resource/lock reports. Existing trace entry points begin
after some producer enrichment and cannot prove kernel fate. Results remain pending;
no source repair, commit, push or deployment is claimed by this launch.
<!-- GROUND_TRUTH: ../wintap/devtools/linux_mixed_candidate_run.py; ../wintap/wintap/core/infrastructure/AttributionTrace.cs; ../wintap/wintap/platform/linux/sensor/ebpf/FileOpsSensor.cs; ../wintap/wintap/platform/linux/sensor/ebpf/NetworkSensor.cs -->

**Subsequent retrospective:**
[[wiki/work/implement-sensor-fixes-and-cleanup-test-code/backlog-options-review]]
re-reads retained interval metrics and finds near-continuous resolver lock occupancy
in mixed cells versus about 21% in process-only. It also corrects the interpretation
of FileOps `self_drop` below: those counters are intentional collector-self-I/O
suppression, not controlled-workload loss. No new repair or acceptance run is claimed.

The versioned `linux-mixed-sensor-soak-v2` workload/oracle and opt-in Linux poller,
callback, resolver/SQL/lock/procfs and retry-residence diagnostics are present in the
dirty Wintap checkout. On the authorized development VM, the focused diagnostics tests pass **4/4**;
the complete Linux test project passes **226/226, zero skips/failures**. A
self-contained Release `linux-arm64` publish completed on SDK 10.0.402. Existing
compiler/package warnings remain. The exact build and tracer object hashes and
attachment manifest are retained with private VM evidence, not copied here.

An isolated development-VM **40-second instrumentation smoke** generated 164 parent/child pairs
with acknowledged file payloads and loopback TCP. All five pollers reported zero
poll errors; process, network and FileOps sensors ran, but FileOps capability was
partial (some auxiliary hooks unavailable). The collector stopped sensors, completed
retry/serializer/ETL shutdown, and logged `Shutdown complete`. This smoke did not
perform the handoff's independent full Parquet/workload readback or assert pair
completeness. Its four-pair batches, eight-pair bursts every third batch, one-second
pause and one-minute process Refresh differ materially from the original 16/128/every
twentieth/three-second, five-minute-Refresh workload. It is not an acceptance or
matched-baseline run.

One sampled diagnostic interval reported 12,293 resolver DB-lock-wait samples and
12,292 lock-hold samples; cumulative wait was **53.8 s** versus **15.1 s** hold.
Measured procfs fallback was **6,014 calls / 66.9 ms** in that interval. SQL operation
times were reported separately. These values are preliminary, aggregated
instrumentation evidence: they do not identify the contending caller, establish
critical-path causality, or explain event completeness. Callback and kernel-to-
callback histograms are coarse bounded buckets; clock mapping is wall-clock-sensitive.
The smoke therefore raises resolver lock contention as a testable hypothesis but
does not authorize a repair. At this checkpoint, no matched process-only /
process+file / process+network / all-three original-load captures or reverse-order
repeat had run.

Validation note: initial ad-hoc test-project attempts failed because generated
global-using/compile inputs and NuGet intermediate assets were split across private
roots; these were invocation setup failures, not passing tests. Re-running the
repository's test project with restore and test sharing its artifact root resolved
the issue and produced the 4/4 focused and 226/226 full results above. The VM-side
`wintap/Lintap.csproj` lock path was restored to its original project-relative value;
the shared API lockfile change and other dirty work are to remain preserved.

**B0 remains partial/blocked on stage-level localization.** The reverse-order
all-three contrast and independent readback are now complete and show repeatable
substantial lifecycle, file, TCP and drain gaps. No single dominant causal mechanism
or source repair is established; B1–B4 remain gated. No package/service replacement,
commit or push was performed.
<!-- GROUND_TRUTH: ../wintap/devtools/linux_mixed_sensor_soak.py; ../wintap/wintap/core/infrastructure/LinuxSensorDiagnostics.cs; ../wintap/wintap/core/infrastructure/DuckDbOperationMetrics.cs; ../wintap/wintap/core/infrastructure/AttributionRetryQueue.cs; ../wintap/tests/Lintap.Tests/LinuxSensorDiagnosticsTests.cs -->

### Handoff-rate smoke follow-up — 2026-11-28

A fresh Release `linux-arm64` publish from the current dirty Wintap checkout was
started with root privileges on the authorized development VM, isolated data/runtime
roots, normal ETL, all process/file/network sensors enabled, diagnostics enabled and
five-minute process Refresh. The workload requested 180 seconds at the handoff rate
(16 pairs per batch; 128-pair burst every twentieth batch; three-second pause) and
completed **53 batches / 1,072 acknowledged parent-child pairs in 182.8 seconds**.
All 1,072 child oracle records were present; no workload error was recorded. Runtime
capabilities reported Clone, Execve, Exit, FileOps and Network active. FileOps was
**partial**: the primary `trace_openat` hook attached but auxiliary `t_open_ent`,
`t_open_exit` and `t_unlink` hooks failed to attach. This is not full hook coverage.

The first attempt at this rate was invalid because the collector ran unprivileged and
eBPF sensors could not start. A subsequent root-run attempt initially received
SIGINT while launched as a background shell job; that signal was ignored, and the
collector continued processing the growing FileOps queue. That attempt was not marked
stopped until SIGTERM was sent. The service then reached `Shutdown complete`; final
ETL shutdown and each active serializer reported complete, with zero remaining items,
zero Parquet backlog/failures/dropped batches, and zero serializer-reported drops.
Both setup details are retained here to distinguish the eventual clean shutdown from
the earlier invalid launch/stop observations.

Independent DuckDB reads opened the resulting raw Parquet and found records associated
with the workload under process, file and TCP schemas (including process names with
the synthetic `lmix_` prefix and file paths under the isolated workload root). This
was a schema/readability check and coarse presence check only—not a row-by-row join
against expected PID birth identities, parent lineage, file acknowledgments or TCP
ports. The total Parquet process/file/network rows include unrelated development-VM
activity and are not completeness ratios.

The smoke produced stronger *test-selection* signals, still not causal findings. In
one sampled interval, FileOps queue depth was about 6,014 and delivery latency averaged
1.29 s (maximum 4.97 s); another interval observed depth about 13,858 and mean delivery
latency 4.08 s (maximum 12.94 s). The final queue later drained, and the sensor's
reported queue drops remained zero. The File retry stream ended with 45,606 scheduled,
22,862 capacity refusals, 45,606 invoked and zero pending; the TCP retry stream had
35,564 scheduled, 3,170 capacity refusals and 490 exhausted. A sampled concurrent
resolver interval reported 295.1 s cumulative DB-lock wait versus 58.8 s lock hold
(60.8k calls); procfs fallback was 139 ms total for 23.2k calls. Concurrent cumulative
timings exceed wall time and do not name the waiting callers. These observations make
FileOps/retry pressure and resolver contention candidates to compare—not established
causes. VM background workload, partial hooks, coarse timing buckets and lack of
independent lineage/completeness readback constrain interpretation.

The rebuilt smoke candidate's binaries and loaded-object fingerprints are retained
with the private VM run manifest. This 3-minute smoke does **not** replace any required
20-minute matched B0 cell. It does not establish upstream completeness, identify the
dominant mechanism, or authorize a repair. B0 remains open; B1–B4 remain unstarted.
<!-- GROUND_TRUTH: ../wintap/devtools/linux_mixed_sensor_soak.py; ../wintap/wintap/platform/linux/sensor/ebpf/FileOpsSensor.cs; ../wintap/wintap/core/infrastructure/AttributionRetryQueue.cs -->

### B0 process-only cell — 2026-11-28

The process-only cell used the same Release candidate and workload binary, isolated
state, normal ETL, five-minute process Refresh, and the prescribed 16 / 128-every-20 /
three-second workload pattern. The workload ran **1,202.98 seconds**, completing
**342 batches / 7,376 acknowledged child pairs** (batch generation mean 0.458 s,
maximum 0.677 s; no workload error). Process sensors Clone, Execve and Exit were
running; FileOps and Network were disabled. ProcessRundown was enabled. The candidate
and exact cell-config fingerprints, capabilities, manifest, output and logs remain in
the private evidence root.

Independent DuckDB readback joined each oracle child PID against raw Start, Stop and
parent records. All **7,376/7,376** expected child births had a raw Start and Stop;
all Start parent PIDs and parent birth hashes matched the recorded immediate fork
parent, and all Stop birth hashes matched the child's Start identity. This qualifies
process lifecycle readback for this cell only. It does not assert unrelated event
completeness, file/network output, or kernel-loss accounting. Rows were read from
both process and process-stop Parquet schemas; the latter has a distinct projection.

The service received SIGTERM after workload completion and logged `Shutdown complete`.
The process and process-stop serializers each reported complete with zero remaining,
zero Parquet backlog/failures/dropped batches and zero serializer drops; ETL reported
shutdown complete. All three process pollers reported zero poll errors in final
diagnostics. There were no File/TCP retry events in this sensor-isolated cell. This is
the process-only reference cell, not yet a matched comparison result: remaining B0
cells and the reverse-order critical-contrast repeat have not completed. No repair or
causal localization is claimed.
<!-- GROUND_TRUTH: ../wintap/devtools/linux_mixed_sensor_soak.py; ../wintap/wintap/core/infrastructure/LinuxSensorDiagnostics.cs; ../wintap/wintap/core/infrastructure/AttributionRetryQueue.cs -->

### B0 process+file cell — 2026-11-28 (incomplete)

The matched process+file workload completed **1,202.52 seconds / 349 batches /
7,488 acknowledged child pairs**, without a workload error. It used the same candidate,
handoff workload settings, isolated roots, normal ETL and five-minute process Refresh
as the process-only cell. Clone, Execve and Exit were running, FileOps was **partial**,
and Network was disabled. The workload-result and manifest are retained with the
private cell evidence. This cell does not qualify completeness: independent identity,
lineage, file-payload and Parquet readback were not completed, and graceful shutdown
did not complete.

After SIGTERM, plugin unregistration completed and `SubscriptionManager.Stop()` reached
`Stopping FileOps sensor...`. The collector then remained CPU-active for over twelve
minutes without logging `FileOps sensor stopped`, later process sensor stops, ETL
shutdown, serializer completion or `Shutdown complete`. It was forcibly terminated as
a disposable collector; this is an **incomplete/forced-stop** outcome, not
graceful-drain evidence. The stall is localized to FileOps stop/drain, not plugin
unregistration. Source orders `BaseEbpfSensor.Stop()` as: clear the running flag, join
the poller, run `FileOpsSensor.OnStopping()`, complete its send queue, join the sender,
then release BPF resources. Available evidence does not identify which join or
sub-operation remained active; the sender uses `EventChannel.Send`, while a poller
already processing a ring-buffer batch may continue callbacks before its join returns.
Time spent in callback processing, sender dequeue, attribution/resolver, Esper, or
downstream synchronization is not separated by this capture.

During the run FileOps userspace send-queue depth peaked at **187,106** (capacity
524,288; reported queue drops zero); all **22,569** samples in one interval exceeded
60 seconds of delivery latency. Kernel self-drop counters were nonzero while
ring-failure counters were zero. These are separate accounting categories and do not
measure workload-file completeness. The accumulating sender backlog and unbounded
shutdown join are a measured FileOps-path bottleneck candidate, but their causal
contribution to the original mixed-sensor process lifecycle backlog still requires
matched process+network/all-three comparisons and reverse-order repeat. No repair is
authorized by this single cell.
<!-- GROUND_TRUTH: ../wintap/wintap/core/infrastructure/WintapSvcCore.cs §StopAsync; ../wintap/wintap/core/infrastructure/SubscriptionManager.cs §Stop; ../wintap/wintap/platform/linux/sensor/shared/BaseEbpfSensor.cs §Stop; ../wintap/wintap/platform/linux/sensor/ebpf/FileOpsSensor.cs §OnStopping/§ProcessSendQueue -->

### B0 process+network cell — 2026-11-28 (completeness and shutdown gates fail)

The process+network cell used the same Release candidate, v2 workload/oracle,
20-minute requested duration, 16-pair batches, 128-pair bursts every twentieth
batch, three-second pause, isolated roots, normal ETL and five-minute process Refresh.
It completed **1,200.05 seconds / 347 batches / 7,456 acknowledged pairs**, with no
workload error. Clone, Execve, Exit and Network were running; FileOps was disabled.
All reported Network hooks attached. Network instrumentation explicitly says TCP
send/receive bytes are sampled requested-at-entry values, not successful-transfer
conservation, and the VM capture had no PID filter.

Independent DuckDB readback recomputed the expected `pid-v2` identity from each
oracle PID and `/proc` birth tick, then checked raw process Start, Stop and parent
hash rows. Of 7,456 expected pairs, **6,911** had the expected child Start identity,
**4,092** had the expected child Stop identity, and **6,896** captured Starts had the
expected immediate fork-parent PID and birth hash. There were **15** Start rows whose
parent hash did not match the oracle; those rows carried the unknown-parent sentinel,
not a competing known birth identity. A complete parent/Start/Stop/lineage assertion
passed for **4,067** pairs. Missing observations remain unclassified as kernel loss,
unconsumed ring tail, managed loss, attribution or truncation; process Parquet also
contains unrelated VM activity. The `lmix_` name-filtered totals (6,832 Start, 311
Stop, 3 Refresh) are only a coarse presence check and are not the oracle denominator.

For the expected-identity child rows that were present, `ReceiveTime` minus kernel
observation time measured Start p50/p95/max of **161.5 / 258.8 / 269.5 seconds** and
Stop p50/p95/max of **236.2 / 357.6 / 365.8 seconds**. This independently computed
end-to-end receipt delay is distinct from callback execution time. During sampled
intervals the collector exceeded one CPU core, poll completions fell to zero while
callbacks continued, and kernel-to-callback lag exceeded the diagnostic histogram's
five-second ceiling. Resolver instrumentation simultaneously showed DB-lock wait
accumulating far beyond lock-hold time; concurrent totals do not identify a caller or
prove that resolver contention is the sole cause. These signals establish severe
upstream delay in this cell, not its dominant causal mechanism.

TCP Parquet was readable and contained controlled-name rows for **206** distinct
PID/hash owners (1,173 aggregated rows). The workload acknowledged 7,456 loopback
exchanges, but the Network sensor emits sampled/aggregated activity and the observed
rows/ports are not a one-exchange/one-row oracle. Controlled TCP completeness and
byte reconciliation therefore remain unproven. At shutdown the TCP attribution retry
queue reported **349,979 scheduled/invoked**, **24,827 capacity refusals** and
**28,497 exhausted**; residence mean was 3.31 s and p95/p99 exceeded 5 s. These retry
counts are attempts, not unique connections or a direct count of missing workload
exchanges.

The collector did reach `Shutdown complete`; process, process-stop and TCP serializers
and ETL reported complete with zero serializer backlog/failures/drops. However, stop
request to `Shutdown complete` took **99 seconds**, exceeding the proposed 90-second
shutdown gate. Serializer drain is not upstream completeness. The cell therefore
fails process completeness/latency and shutdown targets and remains partial for
network correctness; it does not localize missing events to a specific producer or
consumer stage. All-three and the reverse-order repeat remain necessary before choosing
a repair. No source repair or rollout is authorized by this evidence.
<!-- GROUND_TRUTH: ../wintap/devtools/linux_mixed_sensor_soak.py; ../wintap/wintap/core/infrastructure/ProcessIdentity.cs; ../wintap/wintap/core/infrastructure/LinuxSensorDiagnostics.cs; ../wintap/wintap/core/infrastructure/DuckDbOperationMetrics.cs; ../wintap/wintap/core/infrastructure/AttributionRetryQueue.cs; ../wintap/wintap/platform/linux/sensor/ebpf/NetworkSensor.cs; ../wintap/wintap/core/etl/extract/ProcessSerializer.cs; ../wintap/wintap/core/etl/extract/ProcessStopSerializer.cs; ../wintap/wintap/core/etl/extract/TcpConnectionSerializer.cs -->

### B0 all-three cell — 2026-11-28 (lifecycle, file/network and shutdown gates fail)

The root-run all-three cell used the same Release candidate, v2 workload/oracle,
20-minute requested duration, 16-pair batches, 128-pair bursts every twentieth
batch, three-second pause, isolated roots, normal ETL and five-minute process Refresh.
The workload completed **1,200 seconds / 348 batches / 7,472 acknowledged child
pairs**, without a workload error. Clone, Execve, Exit and Network were running;
all reported Network hooks attached. FileOps was **partial**: `trace_openat`,
`t_openat_ent`, `t_unlinkat`, `t_close`, `t_read_ent`, `t_write_ent` and `t_mmap`
attached, while `t_open_ent`, `t_open_exit` and `t_unlink` failed. The exact candidate,
configuration, workload and private capture evidence are retained outside the wiki.

Independent DuckDB readback recomputed `pid-v2` from the workload's PID/birth-tick
oracle. Of 7,472 pairs, **5,943** expected child Starts and **2,690** child Stops were
present. Expected parent process records were present for **6,007** pairs; all 5,943
observed Starts had the expected parent PID, and **5,925** also had the expected parent
birth hash. The other 18 Start rows carried the unknown-parent sentinel, not a
competing known parent identity. Only **2,649** pairs passed the complete parent
record/child Start/child Stop/parent-lineage assertion. This is a failed lifecycle
completeness result, not evidence that unmatched events were necessarily lost in the
kernel: the probe's occurrence-to-callback histogram saturated above five seconds,
and attribution, managed handling and capture-tail effects are not fully separated.

The oracle acknowledged **29,888** payload paths. File Parquet contained records for
**29,777** of those paths; Write, Read and Delete appeared on 29,708, 29,759 and
29,718 expected paths respectively. Correct child birth identity was present on only
**14,484 Write**, **15,969 Read** and **14,420 Delete** paths. Correct-identity Write
rows summed to 14,484 events / 59,326,464 bytes; Read rows summed to 29,796 events /
59,315,300 bytes. Thus path-level presence is not proof of payload ownership or
operation/byte reconciliation. FileOps' final counters showed nonzero kernel
self-drop totals (for example, 218,383 open and 107,756 close events), zero ring
reservation failures for those operations, and unrelated VM activity; partial hooks
and those unfiltered counters prevent attributing controlled-payload gaps to one
stage. During shutdown the FileOps send queue remained at 145,704 entries in a sample
after stop began; sampled delivery latency was above 60 seconds for every measured
event. It took about **6m58s** from `Stopping FileOps sensor...` to `FileOps sensor
stopped`.

TCP Parquet held 33,660 TCP rows, including 4,087 rows associated with 721 of the
7,472 expected process identities. The expected local ports were 5,788 unique values;
3,380 appeared in TCP output. These are sampled/aggregated observations and are not
an exchange-count oracle; controlled TCP completeness and byte reconciliation remain
unproven. The VM capture had no PID filter.

Resolver diagnostics during backlog showed a sampled 60-second interval with 358.98
seconds of cumulative DB-lock wait versus 58.98 seconds of lock hold, alongside
callback occurrence-to-callback delays above the five-second histogram ceiling.
Concurrent cumulative timings, coarse/saturated buckets and wall-clock-sensitive
mapping do not identify the waiting callers or establish resolver contention as the
sole cause. At shutdown, File retry totals were **306,064 scheduled/invoked**,
**138,767 capacity refusals**, **22,245 exhausted** and **943 stopped refusals**;
TCP retry totals were **130,837 scheduled/invoked**, **20,424 capacity refusals** and
**8,807 exhausted**. These are retry attempts, not unique workload events.

The collector exited cleanly and logged `Shutdown complete`; serializers and ETL
reported complete with zero serializer/Parquet backlog, failures or drops. But stop
request to shutdown completion took about **8m29s**, including the prolonged FileOps
stop. Empty downstream queues after that drain do not establish upstream completeness.
All-three therefore fails proposed lifecycle, file/TCP correctness and 90-second
shutdown targets. It reinforces a mixed-sensor backlog and drain problem, but does
not distinguish a dominant producer, resolver, attribution, callback or shutdown
mechanism. The reverse-order critical contrast remains required before B0 checkpoint;
no repair is authorized by this capture.
<!-- GROUND_TRUTH: ../wintap/devtools/linux_mixed_sensor_soak.py; ../wintap/wintap/core/shared/ProcessIdentity.cs; ../wintap/wintap/core/infrastructure/LinuxSensorDiagnostics.cs; ../wintap/wintap/core/infrastructure/DuckDbOperationMetrics.cs; ../wintap/wintap/core/infrastructure/AttributionRetryQueue.cs; ../wintap/wintap/platform/linux/sensor/ebpf/FileOpsSensor.cs; ../wintap/wintap/platform/linux/sensor/ebpf/NetworkSensor.cs; ../wintap/wintap/core/etl/extract/FileSerializer.cs; ../wintap/wintap/core/etl/extract/TcpConnectionSerializer.cs -->

### B0 reverse-order all-three contrast — 2026-11-28 (failure reproduced)

The reverse-order contrast was a fresh all-three run after the process+network and
all-three cells, with the same Release candidate, v2 workload, 20-minute request,
16-pair batches, 128-pair bursts every twentieth batch, three-second pause, normal ETL,
isolated roots and five-minute Refresh. It completed **1,200 seconds / 349 batches /
7,488 acknowledged pairs**, with no workload error. Clone, Execve, Exit and Network
were running, Network hooks attached, and FileOps was again **partial** with the same
three failed auxiliary hooks (`t_open_ent`, `t_open_exit`, `t_unlink`). This is an
order-reversed reproduction of the all-three symptom, not a full factorial or a
stage-isolation experiment.

The independent `pid-v2` readback found expected child Starts for **5,774/7,488** and
Stops for **2,792/7,488**. Expected parent records were present for 5,844 pairs. All
5,774 observed Starts had the expected parent PID; **5,744** also had the expected
parent birth hash, while the remaining 30 had the unknown-parent sentinel. Complete
parent-record/Start/Stop/lineage assertions passed for **2,737** pairs. Receive-minus-
observation delay for present expected identities was Start p50/p95/max **320.8 /
356.4 / 367.1 seconds**, Stop **403.3 / 570.4 / 588.6 seconds**. Thus severe lifecycle
backlog repeats under reversed all-three ordering; absent rows are not localized to a
specific producer/consumer boundary.

The oracle acknowledged **29,952** payload paths. File output included 29,934 paths;
Write, Read and Delete appeared for 29,868, 29,922 and 29,864 expected paths. Correct
child birth identity was found for only **13,313 Write**, **14,303 Read** and **13,268
Delete** paths. Correct-identity Write rows accounted for 13,313 events / 54,530,048
bytes; Read rows accounted for 27,228 events / 54,401,628 bytes. FileOps cumulative
kernel self-drops were substantial (open 224,847; close 110,916; write 51,668) with
zero ring reservation failures on those counters. These are unfiltered VM totals, and
partial hooks still constrain controlled-workload loss attribution.

TCP Parquet contained 32,475 TCP rows, 5,747 rows for 905 expected PID/birth-hash
owners out of 7,488 and 3,324 of 5,791 expected unique local ports. Network output is
sampled/aggregated; those counts do not prove exchange or byte completeness. File retry
totals were **326,197 scheduled/invoked**, **144,200 capacity refused**, **27,118
exhausted** and **947 stopped refused**; TCP retry totals were **127,421
scheduled/invoked**, **17,880 capacity refused** and **8,511 exhausted**. Retries count
attempts, not unique missing workload records.

The collector completed orderly shutdown with serializer/ETL completion, but stop
request to `Shutdown complete` took **9m06s**. FileOps stop occupied about **7m37s**;
queue depth was still **145,704** in a sample during stopping, then declined to 6,990
near shutdown. A sampled backlog interval measured 137.1 seconds cumulative DB-lock
wait versus 59.1 seconds hold; process poller occurrence-to-callback timing remained
above the five-second bucket ceiling for Exit. These concurrent/coarse signals do not
attribute the backlog to the resolver or another stage. Together with the first
all-three cell, the reverse-order run reproduces severe lifecycle/output gaps and
prolonged FileOps drain across run order, while leaving dominant causality unresolved.
No repair is selected; B0 now has replicated symptom evidence but still needs
stage-level accounting/localization before B1.
<!-- GROUND_TRUTH: ../wintap/devtools/linux_mixed_sensor_soak.py; ../wintap/wintap/core/shared/ProcessIdentity.cs; ../wintap/wintap/core/infrastructure/LinuxSensorDiagnostics.cs; ../wintap/wintap/core/infrastructure/DuckDbOperationMetrics.cs; ../wintap/wintap/core/infrastructure/AttributionRetryQueue.cs; ../wintap/wintap/platform/linux/sensor/ebpf/FileOpsSensor.cs; ../wintap/wintap/platform/linux/sensor/ebpf/NetworkSensor.cs -->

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

---
title: "Ten spaced CALDERA operations: continuous collection consistency"
type: diagnostic
confidence: medium
grounded_by:
  - annotations/acme4/caldera/run_validation.py
  - ../wintap/developer_docs/instructions/lmb-13-ten-operation-consistency.md
  - ../wintap/wintap/core/infrastructure/EventChannel.cs
  - ../wintap/wintap/core/infrastructure/EventOwnerSelection.cs
  - ../wintap/wintap/core/infrastructure/ProcessResolver.cs
policy: agent-editable
last_validated: 2026-11-30
repo_scope: cross-repo
implementation_area: data-pipeline
event_domain: cross-domain
audience: mixed
status: draft
source_paths: annotations/acme4/caldera; ../wintap/wintap/platform/linux/sensor/ebpf
tags: [caldera, consistency, alpha, file-events, network-events, process-events]
---

# Ten spaced operations — completed baseline

Human requested ten same operations with 2–3 minutes between, investigating collector
consistency. Tactical Lintap fixes/retests authorized; no commit/push or broad schema
redesign. Selected existing file/network/child operation, three steps, ten operations
total (not ten pairs with separate discovery). Command template unchanged, unique
marker for each run. Single continuous collector/agent, frozen alpha, fresh VM-local
roots and finalized HOST gate. Existing aggregate diagnostics, process-only independent
trace and interhost pcap; no broad syscall trace load.

Each next operation scheduled about 150 seconds after prior completion, finite ten
rounds without overlap; independent 45-minute safety stop. Preserve private operation
reports, timing, binary hashes, service/resources, process trace, packet capture and
finalized telemetry, including shutdown tail.

Evaluate lifecycle/parent edges, unique paths under all owners, HTTP/agent increments,
missing/wrong identity, path misses, retry/drop counters and temporal trends. Known
redirected Write defect remains baseline expectation, not full-test acceptance.
Any tactical fix must preserve baseline and use distinct patched build/regressions.

## Results — 2026-11-30 UTC

Ten identical three-step operation templates completed in 26m30.49s. Measured
completion-to-next-creation gaps were 155.49–158.53s (scheduler/launch overhead over
the requested 150s), without overlap. CALDERA execution: **10/10 operations, 30/30
steps**, checked exit status and expected output. This is not full telemetry acceptance.

| Check | Baseline result |
| --- | --- |
| Independent process oracle | 11 command descendants per operation; 110/110 Starts, Stops, matching lifecycle hashes, parent PIDs and parent hashes |
| File paths, all owners | Each operation: 3 Opens, 3 Closes, 2 Reads, 2 Deletes on its marker paths; **0/10 payload Writes** at expected path |
| Wrong-path Writes | Rounds 5–9: one Write under the file-step shell at a pipe path; rounds 1–4 and 10: no Write under that shell |
| Curl connections | 10/10 observed conversations; each has Connect, Send, Recv and Disconnect with matching PID/hash |
| Curl name metadata | Rounds 1–9 name `curl`; round 10 names all four rows `dash`, same PID/hash as two `curl` Exec Starts |
| Agent conversation | Send/Recv plus final Disconnect; one owner PID/hash; initial Connect not asserted because capture began after startup |
| Overall interhost TCP oracle | 11/11 payload-bearing IPv4 TCP tuples represented, 357 raw increment rows / 1,237 emitted events; not wire-byte or packet conservation |
| Packet capture | 2,940 packets: 2,936 IPv4 TCP, 4 non-IPv4; tcpdump reports zero kernel drops |
| Resources | Service active in all 10 samples, same collector PID, 387 open FDs throughout; RSS 470.04–511.92 MiB, 41–47 threads, no monotonic RSS growth |
| Finalization | 40 finalized parquet files; normalization errors zero; service/pidstat inactive, agent absent, prior environment byte-restored; stop 4.26s |

Process-only `strace -ff` provides exec/exit and clone parent evidence; `CLONE_THREAD`
edges are mapped from TID to TGID. Counts assess unique PID/hash lifetimes, not one
Start row per executable observation. Round 10 illustrates why identity completeness
does not establish name/executable correctness. Successful file creation/read/hash
is operation evidence; this series did not trace write syscalls, unlike the prior
annotated redirection oracle. Wrong-path rows cannot alone prove that individual
callback's resolution branch.

Aggregate health is **not clean**: File retries scheduled/invoked 8,754 with 1,556
capacity refusals, zero exhaustion and zero pending at shutdown; parent retries
33/33, no refusals/exhaustion. Logged interval totals include 102 no-path Writes.
File queue drops and reported cumulative kernel ring failures were zero. Maximum
logged file event-to-callback latency was 702.708ms. Serializers shut down complete,
with zero remaining/backlog, failures or dropped batches; ETL reports complete.
Counters cover collection/background/diagnostic traffic, not individual CALDERA
steps, and final sub-minute reset counters need not be included in periodic totals.
Do not infer that capacity refusals explain these ten Writes: earlier lower-load
zero-refusal evidence reproduces the same FD-lifetime defect.

## Tactical repair disposition

Human authorization permits narrow fixes and separate retests. **No source fix or
patched-build retest performed in this baseline.** The strong FD-lifetime evidence
supports general operation-time identity repair, but a cached-path-only/dup-only
or stdout special case can silently associate a recycled descriptor or inode with
the wrong file. Identity validation alone prevents false paths without recovering
all missing Writes. The general bounded repair remains the next engineering task,
with its lifetime/reuse/rename/unresolved-evidence tests, not an unproven quick patch.

Round 10 adds a separate metadata-race candidate: producer prepopulation can preserve
inherited active-cache name before Exec registration, then downstream owner selection
accepts the stamped name. This is source-consistent inference, not a traced branch
diagnosis. Replacing all stamped names with later durable names would mislabel
legitimate pre-exec events. Next: deterministic fork→exec→network/stop interleavings,
with successful-exec observation times and same lifetime hash; scope any tactical
repair to proven post-exec metadata without changing identity or earlier event meaning.
<!-- SYNTHESIS: ../wintap/wintap/core/infrastructure/EventChannel.cs §TryPopulateCurrentProcessIdentity; ../wintap/wintap/core/infrastructure/EventOwnerSelection.cs §ResolveOwner; ../wintap/wintap/core/infrastructure/ProcessResolver.cs §RegisterProcess -->

Baseline capture/reports and private analysis retained outside committed wiki. Exact
collector binary SHA-256 remains
`b35e79d3d95a77dbb11041c18c0e6e5dc3015dc18cf01b77fc8d93d19c18abe5`.
Quality-contract regression command:
`PYTHONPATH=streamlit/projects/SmokeTests annotations/acme4/.venv/bin/python -m unittest discover -s streamlit/projects/SmokeTests/tests/contract -p 'test_quality.py'`
— **22/22 pass**. No commit/push, release, broad schema change or source repair.

References:
[[wiki/work/implement-sensor-fixes-and-cleanup-test-code/fd-redirection-network-evidence]];
[[wiki/work/implement-sensor-fixes-and-cleanup-test-code/fd-lifetime-design-direction]].

---
title: "Observer Sensitivity Return: Variability and Trace Overflow"
type: diagnostic
confidence: medium
grounded_by:
  - wiki/work/implement-sensor-fixes-and-cleanup-test-code/verification.md
  - wiki/work/implement-sensor-fixes-and-cleanup-test-code/observer-effect-review-and-direction.md
  - ../wintap/developer_docs/audits/lmb-06-observer-sensitivity.md
  - ../wintap/wintap/core/infrastructure/AttributionTrace.cs
policy: agent-editable
last_validated: 2026-11-29
repo_scope: cross-repo
implementation_area: data-pipeline
event_domain: cross-domain
audience: mixed
status: draft
source_paths: ../wintap/devtools; ../wintap/wintap/core/infrastructure; ../wintap/tests
tags: [feature-work, observer-effects, non-reproduction]
---

# Observer-sensitivity return

**No failed operation reliably traced; no collection repair selected.** All four
additional cells pass checked presence. Including the retained pair, five of six
cells pass; the sole failing cell is untraced. Variability remains, not exclusive
observer causality. Compact tracing is bounded but inadequate for workload coverage.
Start 20:20:41 UTC, roughly two-hour target; no extension needed. Four-cell cap reached.

## Ordered results

All cells: 35 batches/672 pairs, original 16/128/every-twentieth pattern, three-second
pause, one worker, normal ETL/readiness/barrier, zero post-workload wait, same sampling.
All exits zero, no force; exhaustion zero and checked Open/Read/Close complete.

| Cell / artifact | Trace | Burst pairs/s | Missing Write/Delete | TCP owners | File/TCP refusals | Start receipt p99/max, s | Stop receipt p99/max, s | Stop, s |
|---|---|---:|---|---:|---|---|---|---:|
| Retained / A | Off | 199.58 | 7/4 | 670/672 | 40/22 | 3.396/3.632 | 3.175/3.204 | 5.34 |
| Retained / A | On | 198.95 | 0/0 | 672/672 | 0/0 | 2.966/3.086 | 3.137/3.147 | 6.01 |
| Reverse / A | On | 192.95 | 0/0 | 672/672 | 0/0 | 2.822/2.937 | 3.031/3.042 | 4.57 |
| Reverse / A | Off | 199.31 | 0/0 | 672/672 | 0/0 | 3.645/3.852 | 3.269/3.323 | 7.09 |
| Compact / B | On | 189.96 | 0/0 | 672/672 | 0/0 | 3.237/3.347 | 3.007/3.017 | 6.88 |
| Compact / B | Off | 196.25 | 0/0 | 672/672 | 0/0 | 3.310/3.516 | 3.281/3.304 | 5.53 |

Presence is not exactly-once, full lineage or byte/endpoint/time conservation.
Refusals count attempts, receipt is not successful registration latency. Different
rates/background/GC effects prevent causal performance claims.

A managed hash `5273a25eaaf0a84e59116b1cf9642106efd59100a9d080809d5323143dd97a37`;
B managed hash `197cc6bc5a6a406e9bc045e5b3b3a1e99c3e6ebe872072428b3f0f034f461734`.
Workload hash `04aca59b065531d83388fc1cec9cf40f5449b965b78e2005a397942074ca9fa2`.
Private labels: `linux-mixed-c5-reverse-on-20261129`,
`linux-mixed-c5-reverse-off-20261129`, `linux-mixed-c6-compact-on-20261129`,
`linux-mixed-c6-compact-off-20261129`. Evidence/source retained uncommitted.

## Tests, costs and completeness

Six native Python fixtures pass with parsed-count/sequence checks and unknown
sentinel separation; recovery fixture now uses admitted retry. Native **253/253**,
zero failures/skips; isolated publish passes. Compact test checks concurrency,
identity, immutable hash, overflow and deferred output. Unix test checks arm/disarm.
Full diagnostic stress/platform qualification unrun.

Reverse A trace: **167,927 accepted/written/parsed**, consistent sequence, closed
summary/arm/disarm; zero errors/refusals/truncation/discards. **97,943,945 bytes**
before summary. Retained trace wrote 93,641,794 bytes. Whole-run process writes
roughly 26.3 MiB original off versus 114.9/121.6 MiB original/reverse on. Shared-gate
and I/O costs demonstrated, not observer causality. Burst-isolated CPU/GC incomplete.

B compact declares **32,768 preallocated value slots**, **32 MiB output cap**,
conservative **1 GiB retained-memory ceiling**, not measured allocation. Disabled/
file/nonloopback checks precede gate; accepted snapshots still serialize. Payload
prefix excludes oracle files; loopback/lifecycle scope includes background. Immutable
values/strings, admission-bounded weak identity state, no native/mutable payload;
JSON/output deferred until closed admission at shutdown. Arm races remain explicit.

**Compact trace incomplete:** 32,768 accepted/written/parsed, **84,606 diagnostic
refusals**, disarm missing; **18,103,170 bytes** before summary. Zero I/O error,
byte refusal/truncation/discard, closed writer. Overflow is not telemetry loss.
Metadata shares full buffer: disarm/shutdown lacks reserved space. Scope too broad;
no enlargement/corrected-capacity run. Compact mode not qualified or promoted.

## Precise blocker and next proposal

Original W01–W07/D01–D04/T01–T02 gaps still have **unknown last managed stage**:
failing cell untraced. New cells have no missing checked operation; passing receipts
cannot be assigned to different failed lifetimes. No resolver/retry/Esper/serializer
repair justified.

Next diagnostic proposal for review: reduce stage volume/scope, not increase buffer.
Minimal receipts, workload ports known before traffic, bounded relevant-lifecycle
correlation, independently reserved arm/disarm/shutdown metadata. Preserve unknown
owners; do not require final hash or PID list learned after events. Declare memory/
metadata limits and concurrency/freeze/overflow/error tests before captures.

Files: `AttributionTrace.cs`, workload/runner, readback/native/Python tests. Invariant:
no telemetry mutation/blocking or silent diagnostic loss. Rollback: compact flag off,
preserve artifacts/failed evidence/unrelated work. Provisional design/test effort
**half to one engineering day**, not approval or a behavior-repair estimate.
New scope/captures require review. Original qualification/direct registration,
resources/aged-state/stop-under-load/Windows open. No commit/push/default/deployment.

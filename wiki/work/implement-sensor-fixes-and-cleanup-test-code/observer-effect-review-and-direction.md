---
title: "Review and Direction: Observer Effects in Burst Loss Localization"
type: diagnostic
confidence: medium
grounded_by:
  - wiki/work/implement-sensor-fixes-and-cleanup-test-code/operation-loss-localization-return.md
  - ../wintap/developer_docs/audits/lmb-05-operation-loss-localization.md
  - ../wintap/wintap/core/infrastructure/AttributionTrace.cs
  - ../wintap/devtools/linux_mixed_trace_readback.py
  - ../wintap/devtools/test_linux_mixed_trace_readback.py
policy: agent-editable
last_validated: 2026-11-29
repo_scope: cross-repo
implementation_area: data-pipeline
event_domain: cross-domain
audience: developer
status: draft
source_paths: ../wintap/wintap/core/infrastructure; ../wintap/devtools; wiki/work/implement-sensor-fixes-and-cleanup-test-code
tags: [feature-work, review, observer-effects, attribution, performance]
---

# Review and next direction: observer effects

## Disposition and revised time guidance

Accept `lmb-05` as a useful tooling milestone and an honest non-reproduction result.
Retain operation-aware readback, captured boot validation, managed-message identity
chains and successful-mutation markers. The burst remains unqualified and the loss
boundary remains unknown.

**Human clarification:** the six-hour deadline is approximate; beneficial additional
work is allowed. This supersedes the exact 23:28:46 UTC cutoff and hard-stop wording
in earlier handoffs. Preserve earlier timestamps as execution history. Use progress
checkpoints and stop on diminishing information rather than a clock-only abort.

Proceed with the ordered diagnostic sequence below. Aim for roughly **two hours**;
allow approximately **one additional hour** to finish a promising observation,
readback or focused diagnostic correction. Record why an extension is useful and
the revised estimate. A new broad architecture effort needs a separate scope decision.
Reserve time to stop collectors safely and return evidence throughout.

## What the latest results establish

| Measure | Trace off | Trace on |
|---|---:|---:|
| Missing Writes / Deletes | 7 / 4 | 0 / 0 |
| TCP owners present | 670/672 | 672/672 |
| File / TCP capacity refusals | 40 / 22 | 0 / 0 |
| Burst pairs/s | 199.58 | 198.95 |
| Shutdown | 5.34 s | 6.01 s |

Native 252/252 and six Python fixtures reportedly pass. The source changes address
the earlier activity-blind and final-hash-only correlation defects. No failed event
was traced, so no retry, resolver or projection repair follows from this pair.
The 2,507 unknown-to-resolved chains are positive recovery evidence across armed
traffic, not proof that every controlled observation recovered.

The trace wrote 162,387 receipts / 93,641,794 bytes and counted 619,782 scoped-out
observations. `Record` takes its shared gate before checking armed state or file
scope; projection/row paths also check arming inside that gate. While armed, message
identity assignment, receipt construction and queue admission occur there. Even
disarmed tracing can serialize callers. This is a concrete mechanism for changing
scheduling, not proof it caused the off/on difference. Similar workload pair rates
do not establish identical sensor arrival spacing, CPU/GC or background activity.
<!-- GROUND_TRUTH: ../wintap/wintap/core/infrastructure/AttributionTrace.cs §Record, RecordProjection, RecordRow; wiki/work/implement-sensor-fixes-and-cleanup-test-code/operation-loss-localization-return.md -->

The review inspected the audit, return, live trace/readback and fixture source.
Private capture artifacts and native tests were not independently rerun.

## Step 1 — reverse order before building another observer

Prepare the next Wintap instruction. Keep the existing artifact and workload frozen
and run **one reversed pair: trace on, then trace off**. Together with the retained
off/on pair, this is a small order-balanced diagnostic, not statistical proof.
Keep fresh isolated runtime/data roots, one worker, 35 batches/672 pairs, normal
ETL, readiness/barrier, zero post-workload wait and unchanged workload rate controls.
Record background lifecycle counts and available CPU/RSS/GC/I/O observations using
the same sampling on both sides; do not add heavy sampling to one side only.

- If a traced failure occurs, stop repeating and analyze its operation-level chain.
- If both traced cells pass while untraced cells fail, observer sensitivity is more
  plausible; proceed to Step 2 without declaring causality established.
- If all new cells pass or results are mixed, report variability explicitly. Step 2
  is still useful only if it reduces a demonstrated observation cost and preserves
  enough coverage to locate failures.

This explicitly permits the reversed pair beyond the previous tranche's closed
two-cell cap. It does not reopen that tranche or turn it into a performance trial.

## Step 2 — a smaller observation surface if needed

Prefer a scoped extension of existing diagnostics over a general tracing framework.
Use compact, bounded, preallocated in-memory records for controlled burst traffic
and flush after the observation interval is quiescent. Preserve enough stages to
distinguish producer preparation, sender admission, owner miss/resolution, retry
refusal, successful registration, Esper handoff and aggregate/output evidence.

Before capture, declare record capacity, total byte bound (including correlation
metadata), overflow behavior, scope and safe freeze/flush ownership. Requirements:

- Fast disabled/out-of-scope checks ahead of a shared gate where safe; define arm/
  disarm races and record the effective observation interval. No per-event filesystem
  probes, synchronous JSON or output I/O. Avoid a single cross-sensor gate on every
  out-of-scope call.
- Stable managed-message identity through retries; bounded correlation state. Do not
  retain native pointers or mutable payload objects as frozen evidence. Distinguish
  later aggregation/projection objects from original messages.
- Controlled file prefix and known network tuple/port scope where available, plus
  relevant process lifecycle markers. Scope cannot require a resolved hash or a PID
  list learned only after the event. Keep explicit coverage gaps for earlier producer
  work and background events excluded by the filter.
- Preserve overflow/error counters and fail evidence completeness on any relevant
  loss. Never overwrite the burst evidence silently or block sensor work waiting for
  diagnostic space.
- Focused tests for concurrent writers, arming/disarming, overflow, retry identity,
  bounded metadata, and freeze/flush/stop ordering. Retain existing readback fixtures.

Use at most **one additional off/on pair** with the same new diagnostic artifact;
reverse order relative to the first retained pair if practical. Stop on the first
usable traced failure and analyze it. Four additional cells is the current sequence
cap; a targeted follow-up justified by a discovered boundary can be proposed in the
return rather than repeatedly running unchanged cells.

## Readback guardrails before causal claims

`trace_health` currently checks summary counters, but does not reconcile the actual
parsed receipt count/sequence coverage against the summary. Add that consistency
check before calling an exported trace complete; a retained summary alone cannot
prove no lines were lost in transfer or editing. Account for intentionally scoped-out
attempts and the writer's sequence semantics when interpreting gaps.

Likewise, the shared EventId fixture validates generic chain preservation, but its
capacity-refused-then-resolved sequence is not proof that a refused queue admission
is subsequently retried. Follow actual queue outcomes. An explicit unknown-hash
sentinel followed by correct resolution should be labeled unresolved-to-resolved,
distinct from assignment to a different real lifetime. Final-hash conflicts, trace
window boundaries and clock uncertainty must remain visible in the result.
<!-- GROUND_TRUTH: ../wintap/devtools/linux_mixed_trace_readback.py §trace_health, correlate; ../wintap/devtools/test_linux_mixed_trace_readback.py §test_unknown_refused_then_resolved_chain -->

## Required return and next repair boundary

Return the ordered cell table, observer costs/limits, trace health and per-operation
last positive stage. If a failure is observed, identify the smallest evidence-backed
repair with its invariant, files, focused test and expected measurable effect.
Diagnosis can succeed even if observer influence has not been fully quantified;
performance qualification will still require trace-disabled comparisons.

If no failure is observed with reliable low-volume tracing, return non-reproduction
and a bounded next measurement proposal. Do not select scheduling, batching, retry
capacity or dependency changes solely because more diagnostics have elapsed.
Retain synchronous persistence-before-identity-visibility and current production
behavior. Commit/push, deployment and full target qualification are separate decisions.

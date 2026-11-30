---
title: "Review and Direction: Unknown-Owner Fallback Timing"
type: diagnostic
confidence: medium
grounded_by:
  - wiki/work/implement-sensor-fixes-and-cleanup-test-code/failed-output-identity-audit-return.md
  - ../wintap/devtools/linux_mixed_output_identity_audit.py
  - ../wintap/wintap/core/infrastructure/AttributionRetryQueue.cs
  - ../wintap/wintap/core/infrastructure/EventChannel.cs
  - ../wintap/wintap/core/etl/esper/tcp.epl
policy: agent-editable
last_validated: 2026-11-29
repo_scope: cross-repo
implementation_area: data-pipeline
event_domain: cross-domain
audience: developer
status: draft
source_paths: ../wintap/wintap/core/infrastructure; ../wintap/devtools; ../wintap/tests
tags: [feature-work, attribution, review, retry, timing]
---

# Unknown-owner timing review and next assignment

## Accepted finding

Accept the audit as a substantive narrowing of the failure: all seven Write and
four Delete exact-identity gaps have one same-PID, lifetime-compatible raw row under
the verified unknown-owner sentinel. They are unresolved-attribution delivery, not
absent file output. The earlier three Write/three Delete findings corroborate this
classification. Keep historical oracle failures, but use this corrected meaning.

TCP has unknown-owner endpoint candidates, not proven unique correspondence. The
source confirms `tcp.epl` projects `receiveTime`; those aggregate times cannot reject
a candidate merely because they follow child exit. Eventual correct lifecycle and
durable rows for five affected children do not prove lookup-time visibility.

Reviewed the completed implementor session return, audit page, readback code, queue,
EventChannel fallback and live TCP query. Ten native Python fixture passes are
reported in the session; private capture queries were not independently rerun here.

## Source-level timing questions

1. `TrySchedule` returns false on capacity, stopped state or attempt exhaustion.
   EventChannel then performs hash fallback and can emit Unknown immediately.
   Capacity-refused arrivals do not receive a guaranteed ten-second grace period.
2. `Pump` dequeues and releases the queue gate before invoking the retry callback.
   A concurrent arrival can occupy the freed slot; the unresolved retry may then
   fail re-admission. This interleaving is possible in source, not yet linked to
   the eleven captured file rows.
3. The contract is ten attempts with a due time of `clock()+1000` on each admission,
   serviced by a non-overlapping pump. It is not an absolute ten-second wall-clock
   deadline: callback service and scheduling can extend elapsed residence, while
   capacity/shutdown can terminate retrying early. Preserve actual behavior when
   writing tests; do not silently introduce a different deadline policy.
4. Aggregate zero exhaustion and nonzero refusals are consistent with early fallback,
   but do not identify each event's path. A hash fallback may also succeed after
   full owner lookup failed; distinguish explicit Unknown from a real hash with
   an Unknown display name.
<!-- GROUND_TRUTH: ../wintap/wintap/core/infrastructure/AttributionRetryQueue.cs §TrySchedule, Pump, Shutdown; ../wintap/wintap/core/infrastructure/EventChannel.cs §owner-miss and owner-fallback -->

## Active assignment: deterministic contract reproduction

Proceed under a new Wintap instruction with focused tests and source analysis.
Target roughly **60–90 minutes**, extending usefully under the human's approximate
budget guidance. Keep collection behavior unchanged during this tranche. General
observer expansion and further live captures remain deferred.

Use the queue's injected clock, disabled real timer and synchronization barriers,
plus the existing EventChannel/resolver test seams where available. Avoid sleeps,
test-only production policy changes and tests that merely reproduce a private mock.

Required scenarios:

- First owner miss with available capacity, durable registration before next retry:
  resolve and deliver once with correct event-time lifetime.
- First owner miss at full capacity: demonstrate refusal and actual fallback output;
  register the owner afterward and establish that the already emitted row is not
  retrospectively repaired. This is current behavior, not a proposed fix.
- Dequeued unresolved retry paused before re-admission, a fresh event fills the
  freed slot, then retry resumes: establish whether early fallback occurs before
  MaxAttempts. Record queue plus in-flight bounds and per-event outcomes.
- Corresponding no-competing-arrival case, plus registration becoming visible
  between full owner lookup and hash fallback. Separate real identity/Unknown name
  from explicit unknown-sentinel identity.
- Stop-before-Start, late telemetry/PID reuse, failed persistence and shutdown:
  use existing focused cases where sufficient, and identify gaps rather than
  claiming these interleavings prove all lifecycle correctness.

Return a compact state table: initial admission, attempt, due time, queue occupancy,
in-flight callback, durable visibility, full owner result, hash fallback result,
and emitted identity. Distinguish first-admission refusal from re-admission refusal.
Run focused tests and the relevant native suite for any shared test-seam changes.

## Repair selection after the tests

If re-admission eviction is reproduced, propose the smallest admission-ownership
repair preserving a slot/budget for already admitted in-flight work. Specify whether
capacity counts pending plus in-flight, newcomer fairness, shutdown and callback
failure cleanup. Do not code the behavior change as part of this diagnostic tranche.
Such a repair cannot by itself cure first-arrival overflow; state that limitation.

If first-arrival overflow remains the main plausible mechanism, compare existing
registration service versus incoming unresolved event demand and return a focused
lifecycle-service/admission proposal. Queue enlargement and indefinite waiting are
not substitutes for that design. Avoid broad observer work until the state table
shows exactly what residual runtime fact needs measurement.

If real-run attribution between the two paths is still needed, propose a small
terminal-fallback receipt: immutable event-time/lifetime hints, scope key, attempt,
explicit refusal reason and final fallback outcome, with fixed record/byte bounds,
reserved summary and no synchronous I/O. A terminal-only recorder need not retain
every successful message/projection. Its runtime integration/capture is a subsequent
review decision, not a prerequisite to the deterministic tests.

## Return contract

Return test commands/results, demonstrated versus hypothetical interleavings, and
one smallest repair proposal or precise remaining evidence question. Keep successful
persistence before identity publication, immutable original event timestamps, PID
reuse rules and bounded resource ownership. No retrospective relabeling, dependency
change, commit/push or deployment is directed. This closes the identity audit and
starts a focused contract investigation; original burst qualification remains open.

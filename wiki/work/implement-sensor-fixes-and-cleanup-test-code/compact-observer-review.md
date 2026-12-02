---
title: "Review: Compact Observer Coverage and Offline Readiness Gate"
type: diagnostic
confidence: medium
grounded_by:
  - wiki/work/implement-sensor-fixes-and-cleanup-test-code/observer-sensitivity-return.md
  - ../wintap/developer_docs/audits/lmb-06-observer-sensitivity.md
  - ../wintap/wintap/core/infrastructure/AttributionTrace.cs
  - ../wintap/tests/Lintap.Tests/BurstTraceControlTests.cs
policy: agent-editable
last_validated: 2026-11-29
repo_scope: cross-repo
implementation_area: data-pipeline
event_domain: cross-domain
audience: developer
status: draft
source_paths: ../wintap/wintap/core/infrastructure; ../wintap/tests/Lintap.Tests; wiki/work/implement-sensor-fixes-and-cleanup-test-code
tags: [feature-work, review, diagnostics, observer-effects, coverage]
---

# Compact observer review

## Verdict

Accept the reported non-reproduction result and the decision to stop the four-cell
sequence. **The collection repair is still unresolved; compact observation failed
its coverage gate.** Retain evidence and readback improvements, but do not promote
compact mode as a validated low-overhead observer.

All four new cells passed checked file activities and 672 TCP owners, with zero
attribution refusals/exhaustion. Both new untraced controls also passed. Across the
six-cell table, the sole failing run remains the original untraced cell. This weakens
an exclusive observer explanation; it neither disproves observer effects nor shows
the underlying defect is fixed. These cells span two artifacts and different input
rates, so five passes out of six is not a reliability estimate.

The compact on/off burst rates were 189.96/196.25 pairs/s (about 3.2% apart), and
the compact traced rate was about 4.8% below the original failing run. Near saturation,
that difference can matter. No claim of equal effective load or performance improvement
is supported merely by identical workload arguments.

Reported tests: 253/253 native, six Python fixtures, successful isolated publish.
This review inspected the return, audit, live observer and tests; private artifacts
and native tests were not independently rerun.

## Findings

### 1. The admission budget was not demonstrated before capture

Compact mode retained 32,768 records and refused 84,606: roughly 72% of attempted
admissions were refused. A closed writer and matching accepted/written counts do
not recover that missing coverage. Earlier complete traces already contained roughly
162,000–168,000 records, so reducing to 32,768 slots required a demonstrated scope/
stage reduction. The concurrency test proves predictable overflow, not that the
workload fits. This is a readiness gap, not a reason to enlarge the buffer blindly.

### 2. Essential control metadata competes with bulk records

`RecordBoundary` and `RecordQuery` consume the same `accepted/maxRecords` budget as
message/row records. Full capacity therefore prevents disarm/shutdown receipts.
Reserve bounded control evidence separately and report its own overflow status;
retain an explicit final arm/disarm/admission state even after bulk exhaustion.
The report correctly marks the current missing disarm as incomplete.
<!-- GROUND_TRUTH: ../wintap/wintap/core/infrastructure/AttributionTrace.cs §RecordBoundary, RecordQuery -->

### 3. Deferred output is not yet a demonstrated low-memory/low-contention design

The slot contains storage for every receipt variant, and accepted records still
serialize under one shared gate. The declared 1 GiB is a conservative accounting
ceiling, not an observed allocation and not an enforced runtime byte budget. The
constructor bounds record count; output has a separate byte cap. Quantify actual
slot storage and retained strings/identity metadata before selecting the next limit.
Do not describe a byte ceiling as directly enforced when it is only derived.

Compact writer failure also needs specific coverage: its catch counts the current
receipt and drains the channel, but does not account individually for the remaining
unwritten slots. Accepted/Written/Errors still reveal incompleteness, but discarded
counts do not reconcile the compact buffer. Test slow/failed flush, Close timeout,
and freeze with concurrent writers; ensure failure accounting and resource ownership
are explicit. The current compact test uses successful MemoryStream output after
writers finish, so it does not prove these paths.
<!-- GROUND_TRUTH: ../wintap/wintap/core/infrastructure/AttributionTrace.cs §Slot, constructor worker, Close; ../wintap/tests/Lintap.Tests/BurstTraceControlTests.cs §CompactConcurrentCaptureFreezesWithoutIoAndReportsOverflow -->

## Next direction: offline readiness before live repetition

Proceed with a **diagnostic-only offline refinement**, beginning with the next Wintap
instruction. Target roughly 60–90 minutes to produce a measured record budget and
focused correction; useful additional time is allowed under the human's approximate
budget guidance. If the proposal expands toward the estimated half-to-one-day effort,
return a concrete scope/benefit estimate rather than automatically consuming it.

1. Use both retained complete traces to enumerate records by stage, stream and
   workload relevance. Evaluate a proposed selector/collapsed state representation
   offline. Preserve first producer evidence, owner state transitions, retry outcome,
   successful registration, and relevant output links; count repeated attempts with
   bounded counters where full repeated snapshots add no causal information.
2. Scope using controlled paths and network endpoints known before the traffic.
   Preserve unresolved owners and required lifecycle evidence. Any selector that
   only works with final hashes or future knowledge is not a valid online design.
   If port reservation changes workload timing, freeze and document the revised
   workload for both sides of any later comparison.
3. Show selected record/byte totals, peak retained identities, reserved metadata,
   and headroom on both traces. Offline replay validates selection and accounting,
   not actual runtime overhead or coverage of events those traces never recorded.
4. Validate with a synthetic failing chain whose last stage is known: the selected
   evidence must distinguish refusal/fallback, pre-Esper delivery and output absence.
   Add metadata-after-overflow and compact failure/flush/concurrency tests. Report
   broad-scope exclusions explicitly rather than treating them as telemetry losses.
5. Return the replay table, tested diagnostic diff and one proposed matched capture
   pair. **Do not launch further captures until this readiness return is reviewed.**

This is a targeted correction to failed diagnostic coverage, not another collector
repair or a new tracing framework. Preserve existing collection semantics, retry
bounds and persistence-before-identity-visibility. Keep diagnostics opt-in.

If retained traces cannot yield a bounded useful selector, stop expanding the observer.
Instead return a comparison of failing versus passing run conditions (background
lifecycle load, actual burst timing, refresh/maintenance phase and resource pressure)
and a specific reproduction hypothesis. Additional unchanged successful cells will
not answer the missing-event question.

## Completion and scope

Success for the next return is a demonstrated diagnostic capacity/coverage budget
with failure-path tests, or a precise reason it cannot be achieved cheaply. It is
not a burst qualification pass. The original missing Write/Delete/TCP events still
have unknown managed fate; a resolver, retry or Esper repair is not selected.
No commit/push or deployment is directed by this review.

---
title: "Designer Direction: Localize Missing Burst Operations After Fork Feasibility"
type: diagnostic
confidence: medium
grounded_by:
  - wiki/work/implement-sensor-fixes-and-cleanup-test-code/verification.md
  - ../wintap/developer_docs/audits/lmb-04-fork-feasibility.md
  - ../wintap/tests/Lintap.Tests/ForkInsertFeasibilityTests.cs
  - ../wintap/devtools/linux_mixed_trace_readback.py
  - ../wintap/devtools/linux_mixed_interval_readback.py
  - ../wintap/wintap/core/infrastructure/AttributionTrace.cs
  - ../wintap/wintap/core/infrastructure/AttributionRetryQueue.cs
  - ../wintap/wintap/core/infrastructure/ResolverBurstDiagnostics.cs
policy: agent-editable
last_validated: 2026-11-29
repo_scope: cross-repo
implementation_area: data-pipeline
event_domain: cross-domain
audience: developer
status: draft
source_paths: ../wintap/devtools; ../wintap/wintap/core/infrastructure; ../wintap/tests/Lintap.Tests
tags: [feature-work, designer-review, loss-localization, attribution, bounded-investigation]
---

# Direction after fork feasibility: locate the missing operations

**Superseded execution scope:** this tranche returned in
[[wiki/work/implement-sensor-fixes-and-cleanup-test-code/operation-loss-localization-return]].
The human subsequently clarified that the deadline is approximate. Current budget,
capture sequence and direction are in
[[wiki/work/implement-sensor-fixes-and-cleanup-test-code/observer-effect-review-and-direction]].

## Review disposition

Accept stopping `lmb-04` before collector implementation. Production-shaped inserts
improve by about 0.84–0.88 ms, but duplicates worsen by about 1.12–1.25 ms (roughly
3–3.5 times their prior cost). The inferred 354-insert/180-duplicate mix yields only
0.088–0.097 s saved over 534 calls. That does not justify another collector repair
trial in this window. Retain the existing resolver behavior and feasibility evidence.

The two feasibility tests substantiate provider result completion/clean visibility
and the stated cost comparison. They do not establish public-registration equivalence,
crash durability or collector performance. The production-shaped test does not set
the one-worker control used in the captures; prototype and baseline also have different
helper/measurement overhead. This reinforces treating the weighted estimate as a
screening result, not a predicted burst speedup. No additional benchmarking of this
prototype is required now. Reported native result is 251/251; this review read source
and audit, and did not rerun private tests or captures.
<!-- GROUND_TRUTH: ../wintap/tests/Lintap.Tests/ForkInsertFeasibilityTests.cs; ../wintap/developer_docs/audits/lmb-04-fork-feasibility.md -->

## Active assignment and budget

**Proceed with an operation-aware loss-localization tranche.** The question is:
for each missing controlled Write/Delete or TCP observation, what is its last
positively observed stage, and is identity availability implicated?

This is the next designer-directed scope in response to the human's review/direction
request. Prepare the Wintap instruction before edits. Diagnostic/readback changes
and at most two isolated fixed-burst captures are in scope. Keep the retained `lmb-01`
collection behavior. Budget **at most 120 minutes from actual start**, ending no later
than **2026-11-29 23:28:46 UTC**. Record both deadlines; the earlier one controls.
Reserve the last 20 minutes for safe shutdown, readback and return. If insufficient
time remains, return the completed evidence and specific blocker.

| Elapsed | Required outcome |
|---|---|
| 0–45 min | Correct operation-level readback/correlation; add focused fixture tests; configure bounded burst-scoped tracing and run relevant diagnostic tests. |
| 45 min checkpoint | Proceed to captures only if the fixtures can detect the known missing-activity shape and follow unresolved-owner retries. Otherwise stop with the tool blocker. |
| 45–100 min | Publish isolated candidate with diagnostic-only changes; run at most two 35-batch cells, analyze supported operations and stage evidence. |
| 100–120 min | Finish readback and sanitized gap table, select the next repair boundary from evidence or report non-reproduction/ambiguity. |

The previous two-cell checkpoint stays closed; this tranche has its own two-cell
cap within the same original outer window. No behavior repair is bundled into it.

## Source findings to address first

1. **Activity blindness:** `linux_mixed_trace_readback.py` computes missing
   `(PID, hash, path)` tuples without activity. A path containing Open/Close but no
   Write/Delete is excluded from its missing set. Start from the operation gaps
   identified by the interval readback and preserve activity in the key. TCP owner
   presence also needs endpoint/time evidence where the workload actually records it.
2. **Unresolved identities disappear from correlation:** the trace readback joins on
   the final expected hash, excluding earlier unknown/misassigned hashes. Use private
   EventId to follow the same managed message through retries; discover candidates
   using workload path/activity, PID plus captured lifetime/event time, and available
   network tuple/time evidence. Report ambiguous matches. Never manufacture a hash
   match or merge lifetimes on PID alone.
3. **Nonportable boot reconstruction:** trace readback still reads live `/proc/stat`.
   Use captured boot metadata and validate tick rate as interval readback already does;
   fail explicitly on missing prerequisites. Actual identifiers remain private.
4. **Trace starts too late or runs out:** producer-prepared receipts occur after some
   enrichment; file-prefix scope does not filter all process/network traffic. Arm
   message tracing around the burst with bounded in-memory control, while retaining
   needed query setup/shutdown metadata separately within existing diagnostic bounds.
   Do not spend the record budget on startup or add filesystem checks per event.
<!-- GROUND_TRUTH: ../wintap/devtools/linux_mixed_trace_readback.py §main; ../wintap/devtools/linux_mixed_interval_readback.py §main; ../wintap/wintap/core/infrastructure/AttributionTrace.cs §Record, OutOfScope -->

## Minimum evidence and tests

- Fixture: path present with Open/Close but missing Write/Delete; independently
  identify both gaps and retrieve their matching stage evidence.
- Fixture: same message begins with unknown hash, is refused/retried, then resolves;
  preserve its EventId chain. Include conflicting identity and reused-PID cases.
- Fixture: captured boot data works independently of analysis machine boot; missing
  boot/trace summary, record refusal, truncation, output failure or ambiguous joins
  produce explicit incomplete/unknown evidence rather than inferred loss.
- Follow existing stages through producer preparation, file aggregation/sender,
  owner lookup, retry admission/refusal, fallback, Esper and serializer output.
  Aggregation/projection creates different objects: EventId is not automatically
  a universal end-to-end identifier. Use explicit links where available, otherwise
  qualified aggregate/time/key evidence with ambiguity reported. Never compare raw
  event counts directly to aggregated row counts as a conservation proof.
- For relevant process lifetimes, distinguish occurrence, callback/registration
  request and actual successful mutation completion. `register-return` alone is
  insufficient because the resolver catches mutation failures. Add only bounded
  diagnostic markers needed for this distinction; preserve mutation/publication order.
- Keep the flawed resolver hold observer disabled unless this tranche actually needs
  occupancy. If used, first correct the lock-local end timestamp and test early-return/
  exception paths; emit outside the lock. Do not make a broad profiler rewrite a
  prerequisite for operation-fate evidence.

## Capture controls and interpretation

Use the same diagnostic-only artifact, native engine, one-worker control, original
16/128/every-twentieth pattern, 35 batches/672 pairs, three-second pauses, normal ETL,
readiness/barrier settings and zero post-workload wait. Record hashes, actual input
rates, trace bounds, clock/boot data, independent activity readback and shutdown.

Run one trace-disabled control and one burst-scoped trace-enabled cell. This pair
checks for gross observer effects; it is not statistical overhead qualification or
a baseline/candidate repair comparison. If only the traced cell fails, report the
causal ambiguity. If no traced failure reproduces, return timing/coverage and
non-reproduction; do not add a third run, increase load or extend the deadline.

For every missing supported activity/owner, return: expected lifetime/activity,
available observed identity, first/last supported stage, retry outcome, aggregation/
projection/output evidence, trace completeness and remaining uncertainty. Use aggregate
counts and synthetic gap labels in the wiki; retain real paths/identifiers privately.
Zero exhaustion does not mean zero losses, and capacity refusal is an attempt count.

## Exit decision: select a concrete boundary, not another SQL guess

- **No producer evidence:** classify as pre-observer/unknown unless independent
  native evidence exists; identify the next earliest observation point.
- **Owner absent until successful registration, then refusal/fallback:** propose the
  smallest lifecycle/admission scheduling change, with measured delay and bounded
  fairness requirements. Do not infer that raising capacity fixes the cause.
- **Correct owner reaches Esper but required output is absent:** investigate the
  query/projection/serializer boundary with operation-aware aggregation semantics.
- **Wrong lifetime/hash:** prioritize the attribution correctness defect over tuning.
- **Trace incomplete or non-reproduction:** state the evidence gap and stop; neither
  a passing presence cell nor an unknown stage authorizes a structural rewrite.

Return one evidence-backed repair proposal (files, invariant, focused tests, rollback,
estimated effort), or a precise blocked outcome. Implementation follows review of
that return. Dependency upgrades, fork prototype revival, queues/batching and longer
qualification are outside this assignment. Existing target/platform/stop-under-load
gates remain open. No commit, push, package replacement or deployment is directed.

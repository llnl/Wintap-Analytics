---
title: "Unknown-Owner Timing Contract: Deterministic Admission and Fallback Results"
type: diagnostic
confidence: medium
grounded_by:
  - wiki/work/implement-sensor-fixes-and-cleanup-test-code/unknown-owner-timing-review.md
  - ../wintap/tests/Lintap.Tests/UnknownOwnerTimingContractTests.cs
  - ../wintap/tests/Wintap.Tests/AttributionRetryQueueTests.cs
  - ../wintap/tests/Wintap.Tests/ProcessResolverTests.cs
  - ../wintap/wintap/core/infrastructure/AttributionRetryQueue.cs
  - ../wintap/wintap/core/infrastructure/EventOwnerSelection.cs
  - ../wintap/wintap/core/infrastructure/EventChannel.cs
  - ../wintap/wintap/core/infrastructure/ProcessResolver.cs
policy: agent-editable
last_validated: 2026-11-29
repo_scope: cross-repo
implementation_area: data-pipeline
event_domain: cross-domain
audience: mixed
status: draft
source_paths: ../wintap/tests; ../wintap/wintap/core/infrastructure
tags: [feature-work, deterministic-tests, retry, fallback, attribution]
---

# Deterministic retry/fallback contract return

## Outcome

**Re-admission displacement is reproduced:** a dequeued unresolved retry can lose
its freed pending slot to a fresh arrival and emit fallback at **attempt 1**, well
before MaxAttempts. First-admission overflow is independently reproduced at attempt
0. Neither result establishes which path caused the eleven captured unknown-owner
file rows. TCP correspondence remains ambiguous; original qualification remains open.

Native suite **266/266**, zero failures/skips, including **nine new focused cases**.
Collection policy unchanged: only the existing fallback assignments are extracted
into an actual-path helper called by EventChannel and tests. No queue repair, observer
expansion, live capture, package/default/dependency change, commit/push or deployment.
Start **23:18:47 UTC**, approximate 60–90-minute target; decisive early return without
extension. Failed exploratory test output is retained privately, not erased.

## Actual-path coverage and limits

Tests use the actual `AttributionRetryQueue` with injected scheduling clock, no real
timer, and barriers after full owner miss before re-admission. They use real in-memory
DuckDB `RegisterProcess`, `EventOwnerSelection.ResolveOwner`, `ProcessAttribution.TryApply`
and extracted `ApplyFallback`. The fixture coordinates those production operations
in EventChannel decision order; it does **not invoke the complete static EventChannel
Send path**. Transport is replaced by immutable output-decision receipts, not actual
Esper/Parquet rows. This is not a private mock resolver or queue, but also not end-to-end
delivery qualification. Health inspection, plugin routes and ETL are not tested here.

The helper preserves GetPidHash invocation, null-coalescing sentinel laziness, identity/
display-name assignments, return value and exception propagation. No policy branch or
timestamp mutation is added. Queue admission, due policy and diagnostics are unchanged.
<!-- GROUND_TRUTH: ../wintap/wintap/core/infrastructure/EventOwnerSelection.cs §ApplyFallback; ../wintap/wintap/core/infrastructure/EventChannel.cs §owner-fallback; ../wintap/tests/Lintap.Tests/UnknownOwnerTimingContractTests.cs §Fixture.Send -->

## State table

Clock/due values are injected milliseconds, not captured timestamps. Capacity is one
except the zero-capacity fallback cases. Q is pending; I is callback in flight. Normal
admission increments completed attempt n to scheduled callback n+1, due clock()+1000.
"Durable" means statement-completed process state in this fixture, not crash durability.

| Case/state | Admission / attempt | Clock / due | Q / I | Durable owner | Full owner result | Hash fallback | Output decision |
|---|---|---|---|---|---|---|---|
| Available first miss | Accepted / 0→1 | 0 / 1000 | 1 / 0 | Absent | Miss | Not called | None |
| Available, registered before retry | Callback / 1 | 1000 / 1000 | 0 / 1 | Present | Correct event-time owner | Not called | Correct hash/name once |
| First arrival, queue already full | Refused / 0 | 0 / none for refused event | 1 / 0 | Absent | Miss | Null, non-live synthetic PID | Sentinel / Unknown immediately |
| Owner registered after emitted fallback | No retained work for refused event | Later / none | 1 / 0 (other event) | Present | Later hash lookup correct | Prior receipt immutable | No retrospective repair |
| Dequeued retry paused after miss | Previously accepted / 1 | 1000 / prior 1000 | 0 / 1 | Absent | Miss | Not yet called | None |
| Newcomer fills freed slot | New accepted / 0→1 | 1000 / 2000 | 1 / 1 | Absent | Miss | Not called for newcomer | None |
| Original retry resumes with competitor | Re-admission refused / 1 | 1000 / no new due | 1 / 1→0 | Absent | Miss | Null | Sentinel / Unknown at attempt 1; no exhaustion |
| Original retry resumes, no competitor | Re-admission accepted / 1→2 | 1000 / 2000 | 1 / 1→0 | Absent | Miss | Not called | None |
| No competitor, register before second callback | Callback / 2 | 2000 / 2000 | 0 / 1 | Present | Correct event-time owner | Not called | Correct hash/name once |
| Registration between full miss and fallback | Capacity refused / 0 | 0 / none | 0 / 0 | Absent→present between calls | Prior miss | Correct durable hash | Real hash / Unknown name |
| No durable owner, live PID | Capacity refused / 0 | 0 / none | 0 / 0 | Absent | Miss | Current live start-derived hash | Real hash / Unknown, no durable publication |
| Event predates that live PID's birth | Capacity refused / 0 | 0 / none | 0 / 0 | Absent | Miss | Same current live start-derived hash | Real hash / Unknown; lifetime correctness concern |
| Failed birth SQL, shutdown pending work | Initial accepted; final callback 10 | 0 / 1000 bypassed by shutdown | 1→0 / final callback | Absent after constraint failure | Miss | Null, non-live PID | Sentinel / Unknown; stopped refusal, not normal exhaustion |

At capacity one the competing-arrival barrier proves **Q=1 plus I=1**, even though
pending never exceeds one. A second Pump while blocked performs no overlapping retry.
In general one normal Pump callback can coexist with up to capacity pending entries:
pending capacity does not include that in-flight ownership. Shutdown excludes the pump
through pumpGate, drains at most capacity entries and makes final callbacks serially.
Callbacks failing are counted and not automatically emitted/requeued; errors do not
block other pending callbacks. This is not an exactly-once guarantee across failures.
<!-- GROUND_TRUTH: ../wintap/wintap/core/infrastructure/AttributionRetryQueue.cs §TrySchedule, Pump, Shutdown, Invoke -->

## Timing and lifecycle findings

- Due time is recomputed on each admission. Injecting 500 ms of callback service
  time gives ten attempts completing at **15,000 ms**, not an absolute ten-second
  deadline. Capacity and stopped state can end retries earlier. Original event and
  receive timestamps remain unchanged in the focused retry cases.
- Successful registration before the next retry invalidates the prior lookup miss
  and resolves the original event-time owner. A CHECK constraint rejection exercises
  actual failed birth SQL: zero durable rows and no active-cache publication. A bare
  registration return is not success evidence.
- Existing native tests cover Stop-before-Start, canonical pending exits, closed
  submillisecond lifetimes, late telemetry and reused PID separation, including
  `CanonicalPendingExitDoesNotCloseOlderReusedPidBirth`,
  `ExitEvidenceIsBoundedAndRealLateBirthSupersedesOnlyItsOwnPartialIdentity`, and
  `OwnerIdentityLifecycle_Controls`. Existing queue tests cover shutdown and callback
  exceptions. They do not establish every registration/queue/shutdown interleaving or
  complete Windows sensor correctness.
- **Distinct fallback concern (pre-guard checkpoint):** GetPidHash's live-start fallback did not check that
  the event occurs after that live birth. The new predating-event case reproduces it
  with the actual current-process `/proc` start. A real hash/Unknown name can therefore
  lack durable publication and event-time lifetime compatibility. This is not the
  eleven captured rows, whose hashes were verified sentinels. No change selected in
  this tranche. The subsequently authorized guard rejects this predating reference;
  see [[wiki/work/implement-sensor-fixes-and-cleanup-test-code/alpha-candidate-return]].
<!-- GROUND_TRUTH: ../wintap/wintap/core/infrastructure/ProcessResolver.cs §RegisterProcess, GetPidHash; ../wintap/tests/Lintap.Tests/UnknownOwnerTimingContractTests.cs; ../wintap/tests/Wintap.Tests/ProcessResolverTests.cs -->

## Tests and exploratory evidence

Commands, run on native Linux with isolated native build output:

```text
dotnet test tests/Lintap.Tests/Lintap.Tests.csproj --artifacts-path <native-build> --filter FullyQualifiedName~UnknownOwnerTimingContractTests --logger 'console;verbosity=normal'
dotnet test tests/Lintap.Tests/Lintap.Tests.csproj --artifacts-path <native-build> --logger 'console;verbosity=normal'
```

Full suite **266/266** (prior 257 + nine new cases), no skips/failures. Final focused
gate **9/9**, zero failures/skips. Existing compiler warnings remain;
no dependency change. Private c9 focused/suite logs retain output.

First exploratory gate **4/7 passed**: three sentinel assumptions failed because the
chosen PID existed and real live fallback succeeded. Second gate **7/8 passed**: the
new live-hash expectation used .NET Process.StartTime rather than the collector's
boot/tick `/proc` mapping. Fixture now uses collector `ProcReader` start evidence and
non-live synthetic PIDs where sentinel outcomes are intended. Neither failure justified
changing collector behavior; both are retained as fixture corrections, not discarded
collection evidence. New barrier waits are bounded failure guards, not workload sleeps.

## Captured versus demonstrated versus hypothetical

**Captured:** eleven file rows with sentinel identity and correct path/activity/PID/
event-lifetime compatibility; eventual correct child process state; aggregate file/TCP
refusals 40/22, exhaustion zero. No per-event trace links those rows to attempts.

**Demonstrated deterministically:** first-admission overflow, re-admission displacement
at attempt 1, no-competitor continuation, correct registration-before-retry, real
hash/Unknown name after intervening registration or live-start fallback, failed birth
nonpublication, delayed ten-attempt service and shutdown fallback.

**Not established:** which admission path produced the captured rows, how many unique
events each refusal total represents, actual registration visibility timing in those
runs, TCP unique correspondence, or this proposal's mixed-burst performance effect.

## One smallest repair proposal — review only

**Retain an admission lease for already-admitted in-flight retry work.** Count pending
plus admitted in-flight work against the same capacity; dequeue moves ownership rather
than releasing it. The same callback's unresolved requeue transfers its existing lease
back to pending without competing with newcomers, preserving clock()+1000 and ten
attempts. New arrivals admit only if total owned work is below capacity; do not enlarge
the queue or add indefinite waiting. Specify an explicit message/lease token rather
than trusting arbitrary callers' attempt numbers to bypass capacity.

Release the lease exactly once on successful delivery, terminal fallback, exhaustion
or callback failure, with finally cleanup. Shutdown excludes ongoing Pump, closes new
admissions and drains each owned pending item once at the current final-attempt policy;
reentrant shutdown and callback-requeue/error cleanup need focused tests before adoption.
Newcomers may be refused where today they displace existing work; FIFO pending order
and eventual release bound that preference but do not guarantee newcomer fairness or
prevent first-arrival overflow. Shared parent queues and callback recursion must not
silently acquire duplicate leases.

**Limit:** this only removes re-admission displacement, not initial overflow, slow
registration, lifetime-invalid live fallback or captured-cause uncertainty. No behavior
repair implemented. If captured-path selection is required, the residual evidence is
one bounded terminal-fallback receipt carrying immutable event-time/scope, attempt,
refusal reason and final identity class. Integration/capture remains a later review
decision, not part of this tranche. Original burst qualification stays open.

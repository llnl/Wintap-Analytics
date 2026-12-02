---
title: "Failed-Output Identity Audit: Unknown-Owner Delivery and TCP Ambiguity"
type: diagnostic
confidence: medium
grounded_by:
  - wiki/work/implement-sensor-fixes-and-cleanup-test-code/offline-readiness-review.md
  - ../wintap/devtools/linux_mixed_output_identity_audit.py
  - ../wintap/devtools/test_linux_mixed_output_identity_audit.py
  - ../wintap/wintap/core/infrastructure/EventChannel.cs
  - ../wintap/wintap/core/shared/ProcessHash.cs
  - ../wintap/wintap/core/etl/esper/tcp.epl
  - ../wintap/wintap/core/etl/esper/file.epl
policy: agent-editable
last_validated: 2026-11-29
repo_scope: cross-repo
implementation_area: data-pipeline
event_domain: cross-domain
audience: mixed
status: draft
source_paths: ../wintap/devtools; ../wintap/wintap/core/infrastructure; ../wintap/wintap/core/etl
tags: [feature-work, identity-audit, attribution, offline-analysis]
---

# Failed-output identity audit return

## Outcome

**All seven Write and four Delete gaps exist in raw output under the explicit
unknown-owner sentinel.** Exact expected-identity presence still fails, but these
eleven gaps are unresolved-attribution delivery, not absent file output.
Both TCP-owner gaps have unknown-owner endpoint candidates; unique acknowledged
connection correspondence remains ambiguous. No different real owner or confirmed
no-output case was established for this set. Original qualification remains open.

Started **23:07:54 UTC** under the approximate 45–60-minute direction. Offline
analysis completed by **23:11:56 UTC**; early return reflects decisive existing
evidence, not time spent on new captures. No extension, observer integration,
collector repair, buffer increase, commit/push or deployment.

## Prerequisites and method

Original failed control: **672 pairs**, captured boot ID/epoch/tick rate and clock
mapping present; expected pair count and workload hash agree. Retained managed
artifact SHA-256 matches the capture manifest:
`5273a25eaaf0a84e59116b1cf9642106efd59100a9d080809d5323143dd97a37`.
Workload SHA-256:
`04aca59b065531d83388fc1cec9cf40f5449b965b78e2005a397942074ca9fa2`.
Hash verification covers the retained managed binary, not a fresh attestation of
every runtime input. No live analysis-machine boot fallback is used.

Private audit reads all raw Parquet rows and the final process DB read-only. Files
are searched by exact path/activity before PID/hash checks. TCP candidates are
searched by protocol, both loopback endpoints and recorded listener port in either
direction before owner checks. Original telemetry is neither repaired nor relabeled.
The private `identity-independent-output-audit.json` retains full candidate rows,
expected lifetimes, lifecycle/durable/parent rows, time basis and oracle absence.

Unknown identity is derived from the captured host namespace with PID -1/start 0,
using the same two-stage identity hash convention as the producer. A nonempty hash
is **not automatically a real owner**. Preliminary classification as different real
owner was corrected after sentinel verification; do not use that preliminary result.
<!-- GROUND_TRUTH: ../wintap/wintap/core/shared/ProcessHash.cs §GenPidHash; ../wintap/wintap/core/infrastructure/EventChannel.cs §UnknownPidHash and owner fallback; ../wintap/devtools/linux_mixed_output_identity_audit.py §unknown_hash, audit -->

## Per-gap result

Labels G01–G13 are local audit labels, not managed EventIds or prior W/D/T ordinals.
Every row below remains absent under the original expected PID/hash oracle.

| Gap | Activity | Wider raw search | Count / requested bytes | Classification |
|---|---|---|---|---|
| G01 | Write | One exact path/activity row; same PID, event inside lifetime | 1 / 4,096 | Explicit unknown owner |
| G02 | Delete | One exact path/activity row; same PID, event inside lifetime | 1 / 0 | Explicit unknown owner |
| G03 | Write | One exact path/activity row; same PID, event inside lifetime | 1 / 4,096 | Explicit unknown owner |
| G04 | Delete | One exact path/activity row; same PID, event inside lifetime | 1 / 0 | Explicit unknown owner |
| G05 | Write | One exact path/activity row; same PID, event inside lifetime | 1 / 4,096 | Explicit unknown owner |
| G06 | Delete | One exact path/activity row; same PID, event inside lifetime | 1 / 0 | Explicit unknown owner |
| G07 | Write | One exact path/activity row; same PID, event inside lifetime | 1 / 4,096 | Explicit unknown owner |
| G08 | Delete | One exact path/activity row; same PID, event inside lifetime | 1 / 0 | Explicit unknown owner |
| G09 | Write | One exact path/activity row; same PID, event inside lifetime | 1 / 4,096 | Explicit unknown owner |
| G10 | Write | One exact path/activity row; same PID, event inside lifetime | 1 / 4,096 | Explicit unknown owner |
| G11 | Write | One exact path/activity row; same PID, event inside lifetime | 1 / 4,096 | Explicit unknown owner |
| G12 | TCP owner | Eight endpoint/direction candidates; same PID, all unknown | Eight event-count units | Ambiguous connection with unknown-owner output |
| G13 | TCP owner | Eight endpoint/direction candidates; same PID, all unknown | Eight event-count units | Ambiguous connection with unknown-owner output |

File rows have `ProcessName=Unknown`, each `EventCount=1`; Writes total **28,672
requested bytes**. This is requested-byte accounting, not successful I/O conservation.
No competing exact path/activity row was found. Captured expected lifetime overlap
supports the file attribution classification; it does not prove universal exactly-once.

Each TCP candidate group includes Connect, Accept, Send, Receive and Disconnect
activities, with one recorded `ConnId` per group. A ConnId/port grouping does not prove
unique connection identity: the oracle lacks the ephemeral client port and raw
aggregation loses kernel-event timing. Candidate first/last times are after expected
child exit, but **TCP projects managed `receiveTime`, not kernel `eventTime`**.
Therefore the lack of lifetime overlap cannot reject delivery as a kernel-time
mismatch. Both reversed endpoint directions are searched; no unique pairing to the
acknowledged connection is asserted.
<!-- GROUND_TRUTH: ../wintap/wintap/core/etl/esper/tcp.epl §firstSeen/lastSeen and group by; ../wintap/wintap/core/etl/transform/Transformer.cs §CreateProcessConn; ../wintap/devtools/linux_mixed_output_identity_audit.py §audit -->

## Eventual identity and parent evidence

The gaps span **five distinct expected child identities**. Each has one correct-hash
Start and Stop in lifecycle output and one final durable closed process row. Durable
create time exactly matches the captured birth when timestamps are converted to the
same representation. Each expected child has a durable parent row, and recorded
parent PID agrees with the workload parent observation. This is eventual child/parent
evidence, not full lineage qualification or proof that registration was committed
before the failed owner lookup. The observed unknown sentinel has no matching durable
process row; it is not a different registered lifetime.

The failing capture is untraced. We cannot assign its rows to individual retry
admissions, refusals, fallback attempts or successful registration markers. Existing
file/TCP refusal totals **40/22 count attempts**, not these unique gaps. Source fallback
logic supports the next question but aggregate totals do not prove each row's path.
<!-- GROUND_TRUTH: ../wintap/wintap/core/infrastructure/EventChannel.cs §owner miss, TrySchedule, owner fallback -->

## Corroboration and tests

An earlier retained baseline failure, also **672 pairs**, passes captured prerequisites
and retained managed hash verification. Its **three Write/three Delete** exact-oracle
gaps each have one same-PID, lifetime-compatible unknown-owner output row, correct
Start/Stop and eventual closed process state. Its baseline repeat has no Write/Delete/
TCP endpoint-oracle gaps under this audit. The earlier workload/artifact hashes differ;
this is corroboration, not a matched causal comparison or all-activity qualification.

Native Linux Python discovery: **10/10 fixtures pass**, including two new focused
tests for literal/hashed unknown owners, different real hashes, absent/correct output,
network ambiguity and unknown clocks. The prior C# **257/257** result is historical;
no C# change or rerun was needed for this readback-only tranche.

Reproduction command shape (private roots remain private):

```text
python3 devtools/linux_mixed_output_identity_audit.py <retained-capture> --publish <retained-publish>
python3 -m unittest discover -s devtools -p 'test_linux_mixed_*.py' -v
```

## Next review boundary

Prioritize **owner-resolution/refusal/fallback timing and eventual registration
visibility**, rather than broad producer-loss observation. Inspect the existing
bounded retry contract and identity lookup/mutation ordering for the demonstrated
unknown-owner delivery. Keep event time distinct from receive time; reject fabricated
lifetimes, unconditional final-state replay and retrospective relabeling as fixes.

No repair is selected by this audit. Any next implementation or live evidence scope
requires reviewed direction. TCP unique connection accounting, direct registration
latency, exactly-once/full lineage, resource plateau and original-burst qualification
remain unresolved. Preserve failed evidence and the historical exact-oracle results.

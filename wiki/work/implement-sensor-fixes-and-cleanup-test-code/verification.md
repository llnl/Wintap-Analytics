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

## Additional CALDERA missing-telemetry round — completed

**Subsequent ten-operation continuous baseline:**
[[wiki/work/implement-sensor-fixes-and-cleanup-test-code/ten-operation-consistency]].
26m30.49s, 155.49–158.53s post-completion gaps; 10/10 operations / 30/30 steps,
110/110 process lifetime and parent identity checks; 0/10 payload Writes, five
same-shell pipe Writes. Each curl tuple has four activities/correct PID/hash, but
round 10's name is inherited `dash`. 11/11 observed TCP tuples represented, agent
Disconnect present with shutdown tail. Aggregate 1,556 File capacity refusals,
102 logged no-path Writes; no per-case causal assignment. FDs 387 throughout,
RSS non-monotonic, complete serializer/ETL drain, 4.26s stop, environment restored.
Private analyzer run with `annotations/acme4/.venv/bin/python` over finalized output;
normalization errors zero. SmokeTests quality regression 22/22 pass. No source fix
or patched retest performed; tactical repairs authorized but require bounded evidence.

Approved repeat follow-up completed:
[[wiki/work/implement-sensor-fixes-and-cleanup-test-code/fd-redirection-network-evidence]].
Thirty synthetic file cases, annotated CALDERA dup/write/restore proof, lower-load
0/6 immediate versus 6/6 two-second-held Writes; general FD-lifetime defect strongly
supported. Packet oracle two/two TCP conversations represented, 15 rows/31 emitted
events versus 93 wire packets, no completeness claim; Sandcat close unresolved.
Environment restored, services/agent stopped, quality controls 22/22; no repair.

Human designated disposable lab VMs and authorized old Lintap removal/data deletion.
Exact alpha installed through apt, systemd sensor/pidstat start/stop/restart pass,
2.48-second stop, nine prior finalized files and agent-state bytes preserved. Shared
default-root mount cleanup interrupted; fresh VM-local roots used, no full old-data
preservation/clearance claim. Both installed and isolated cells pass five CALDERA
steps, 18/18 process lifecycle and parent edges. Installed payload Write absent at
expected path, exact-size 43-byte wrong-pipe Write found for shell; moderate-confidence
FD redirection/path-resolution race, not proven syscall causality. Existing validation
yellow; no completeness promotion. CALDERA regressions 6/6, quality 22/22.
[[wiki/work/implement-sensor-fixes-and-cleanup-test-code/caldera-graph-coverage-return]].

## Alpha candidate wrap-up — 2026-11-29 local / 2026-11-30 UTC

Narrow live-start/reference-time UTC FILETIME guard implemented; equal birth accepted,
one tick earlier rejected, historical closed lifetime precedence preserved. Native
working-tree and frozen-source suites each pass **271/271**. Self-contained Ubuntu
24.04 arm64 Release `.deb` built, staged checks/mandatory native dependencies verified,
source and payload manifests hashed with zero frozen-source mismatches. Experimental
observers and upload adapters default off. Exact hashes, commands, runtime smoke
results and remaining install prerequisites:
[[wiki/work/implement-sensor-fixes-and-cleanup-test-code/alpha-candidate-return]].
Full package-manager/systemd acceptance remains pending on a designated disposable
full-OS target; extracted payload has readable three-stream output, one 4.02-second
clean stop and preserved prior files/agent state, but independent controlled child
readback failed 0/32. Further restart was tool-timeout interrupted, then candidate-only
SIGTERM and final clean-shutdown log confirmed; no candidate process remains. This is
partial runtime smoke, not controlled-workload or installation acceptance. No commit,
push, real-system deployment or original-burst qualification. Earlier 266-test finding
below is the pre-guard historical checkpoint, not current fallback behavior.

## Deterministic unknown-owner timing — completed, 2026-11-29

Start 23:18:47 UTC, approximate 60–90-minute target, decisive early return/no extension.
Native **266/266**, zero failures/skips (nine new focused cases). Actual queue/resolver/
owner application/fallback with injected scheduling clock and barriers; fixture mirrors
decision order, does not invoke full EventChannel/Esper/Parquet. Same fallback assignments
extracted to shared actual-path helper; policy unchanged. First admission full emits
at attempt 0; competitor fills dequeued slot and causes original fallback at attempt 1,
no exhaustion, Q=1/I=1 at capacity one. No competitor continues until registration.
Ten callbacks with injected 500-ms service finish at 15 seconds, not fixed deadline.
Failed SQL birth does not publish active identity. Actual live hash fallback also
accepts an event predating live birth: separate correctness concern, not captured cause.
Exploratory fixture failures preserved; no runtime behavior repair or live capture.
State table/test commands/one admission-lease proposal:
[[wiki/work/implement-sensor-fixes-and-cleanup-test-code/unknown-owner-timing-contract-return]].

## Failed-output identity-independent audit — completed, 2026-11-29

Start 23:07:54 UTC; evidence complete by 23:11:56 UTC, no extension/new capture.
Captured boot/clock/workload/pair prerequisites and retained managed artifact hash
verified. Original control's seven Write/four Delete gaps are each one exact path/
activity same-PID, lifetime-compatible raw row under explicit unknown sentinel,
not absent output or different real owner. All remain absent under expected identity.
Two TCP gaps each have eight unknown-owner endpoint candidates; `tcp.epl` projects
receiveTime, so out-of-lifetime first/last fields do not prove kernel-time mismatch.
Unique acknowledged-connection correspondence remains ambiguous.

Five affected child identities have correct Start/Stop and final closed durable state,
exact birth and durable parent/workload parent PID agreement. Eventual state is not
lookup-time availability; 40/22 refusals count attempts, no exact event/path linkage.
Earlier baseline corroborates three Write/three Delete unknown-owner gaps; repeat has
no targeted oracle gap, different workload/artifact preclude causal comparison.
Native Python **10/10 fixtures pass**; no C# change/rerun (257/257 prior checkpoint).
Full per-gap table/commands/limits:
[[wiki/work/implement-sensor-fixes-and-cleanup-test-code/failed-output-identity-audit-return]].
Readback/fixtures only; no observer integration, repair, live capture or promotion.

## Offline observer readiness — active, 2026-11-29

Start **22:27:56 UTC**, target 60–90 minutes under revised approximate guidance.
Wintap `lmb-07` instruction before edits. **No additional live capture authorized**
until readiness return reviewed. Offline selector preserves unknown owners and first
object/stage/identity transitions, with bounded repeat counters and separate metadata.
No final expected hash or future PID oracle required; loopback/process scope remains
broad and explicitly excludes nonloopback traffic.

Both complete traces pass source count/sequence health. At proposed 32,768 records,
8,192 identities and 256 reserved metadata receipts, selector fails identity bounds:
**25,395 / 28,891** refused attempts. Metadata **126/126**, headroom **130** each.
Analysis-only enlarged accounting (not a proposed runtime budget) shows full selected
demand **50,904 / 51,887 records**, **19,474 / 20,446 identities**, encoded output
**29,037,264 / 29,952,166 bytes**. Collapsing repeated misses/admissions removes only
524/1,168 receipts. UTF-16 string content counted per retained occurrence is
**13,952,794 / 14,994,456 bytes**, excluding object headers, arrays/weak-table metadata
and flush allocations. These are demand accounting, not measured runtime memory.

Concrete corrections in progress: 256 independently reserved compact metadata slots,
final armed state, actual slot-size reporting, derived (not enforced) memory ceiling
label, complete unwritten-slot failure accounting and sequence-ordered frozen output.
Two selector fixtures cover known last-stage chains/overflow metadata; native tests
cover failed flush, slow-flush timeout, concurrent freeze and metadata-after-overflow.
Native test gate running. Runtime selector not integrated; no readiness claim or
buffer enlargement. If bounded scope needs broader work, return blocker/estimate.

Offline return: native **257/257**, zero failures/skips; two selector fixtures pass.
Measured slot **768 bytes**, 32,768 bulk + 256 metadata elements **24.1875 MiB** before
headers/strings/identity/flush. Metadata-after-overflow, complete failed-write discard,
slow Close timeout/completion and concurrent freeze tests pass. Shared output-byte cap
and boxed/sorted flush allocations remain limitations. **Readiness blocked** by full
selector demand, no runtime selector integration/new live capture/publish. Detailed
table/conditions/next proposal:
[[wiki/work/implement-sensor-fixes-and-cleanup-test-code/offline-observer-readiness-return]].

## Observer-sensitivity investigation — active, 2026-11-29

Updated designer direction/human proceed supersedes earlier exact outer cutoff.
Start **20:20:41 UTC**, target approximately **22:20 UTC**; approximately one useful
additional hour permitted with recorded reason/estimate. Wintap `lmb-06` instruction
prepared before work. Frozen retained artifact/workload reverse-order trace-on/off
pair first, fresh roots and identical resource sampling. First traced cell running;
analyze immediately on a traced failure. At most four additional cells, conditional
smaller-observer pair only after validation; no behavior repair authorized.

Readback consistency now reconciles actual parsed receipt count/order/unique sequence
against terminal Written and admission sequence semantics. A retained summary alone
does not establish exported completeness. Unknown sentinels separated from conflicting
real hashes; recovery fixture uses admitted retry, not refused-then-resolved semantics.

Reverse trace-on completed: same managed/workload hashes, 35 batches/672 pairs,
actual burst **192.95 pairs/s**, all checked file activities/TCP owners present,
file/TCP refusals/exhaustion zero. Receipt Start p99/max **2.822/2.937 s**, Stop
**3.031/3.042 s**. Shutdown **4.57 s**, both exits zero, no force. Trace accepted/
written/parsed **167,927**, sequence consistency passes, zero errors/refusals/
truncation; **97,943,945 bytes** before summary, 663,792 intentional scoped-out calls.
No traced failure to analyze. Reverse off control running; lower offered rate than
prior cells and unmeasured background effects prevent causal attribution.

Same whole-run resource sampling shows control/prior traced/reverse traced maximum
RSS roughly **1.46/1.46/1.43 GiB**, CPU tick deltas **4,340/4,196/4,478**, process
write-byte deltas roughly **26.3/114.9/121.6 MiB**. These demonstrate substantial
additional traced I/O, not isolated burst overhead; GC events were not independently
sampled. Do not infer plateau or exclusive observer causality from these short runs.

Reverse off also passes checked activities/672 TCP owners, zero refusals/exhaustion.
Actual burst **199.31 pairs/s**, Start receipt p99/max **3.645/3.852 s**, Stop
**3.269/3.323 s**; shutdown **7.09 s**, exits zero, no force. Order-balanced retained
table therefore has one failing off run and three passing cells: variability, not
demonstrated observer causality. Conditional smaller observer justified by concrete
shared-gate/scoped-out costs and about 94–98 MB of trace I/O, not by a selected repair.

Compact diagnostic opt-in declared in Wintap instruction: **32,768 preallocated
value slots**, **32 MiB output bound**, conservative **1 GiB retained-memory ceiling**
including strings/identity metadata (not measured RSS allocation). Disabled/file-scope/
nonloopback checks before shared admission gate; accepted records still serialize
under it. Controlled payload prefix plus loopback traffic/relevant lifecycle receipts;
not exact controlled-port/background isolation. Immutable value/string snapshots,
bounded weak identity admissions, no JSON/output I/O before closed admission at
shutdown. Overflow never overwrites and invalidates completeness; early arm/disarm
races and existing two-second flush timeout remain explicit coverage limitations.
Concurrent immutable-snapshot/identity/overflow/no-early-I/O test added; native
suite and isolated publish running before any compact capture.

Compact native suite **253/253**, zero failures/skips; isolated Release self-contained
publish succeeds. New concurrent test verifies fixed-capacity overflow, stable shared
message identity, immutable captured hash after mutation, and no output before Close.
Compact trace-on capture launched (third of maximum four additional cells); no
overflow/flush completeness assumed before readback. Matched off control pending.

Compact on completed with checked file/TCP presence complete, zero attribution
refusals/exhaustion. Burst **189.96 pairs/s**, Start receipt p99/max **3.237/3.347 s**,
Stop **3.007/3.017 s**; clean shutdown **6.88 s**, exits zero, no force. Managed hash
`197cc6bc5a6a406e9bc045e5b3b3a1e99c3e6ebe872072428b3f0f034f461734`; workload unchanged.

**Compact trace incomplete:** 32,768 accepted/written/parsed, **84,606 diagnostic
refusals**, disarm marker unobserved after capacity exhaustion. 18,103,170 output
bytes before summary; no byte refusal/error/truncation/discard, closed writer.
This is diagnostic overflow, not telemetry retry refusal or unique-event loss.
Scope remains too broad for declared capacity: accepted records include 15,290 File,
7,572 TCP messages, 3,820 Process messages, 6,028 aggregate rows and 58 metadata
receipts. No buffer enlargement/extra capture; final matched off control running.
Deferred output reduced burst I/O by design but trace coverage failed, so this
observer is not qualified for missing-event absence inference. Earlier readiness
tests establish bounded behavior, not sufficient workload coverage.

Final compact off passes activities/TCP **672/672**, zero refusals/exhaustion. Burst
**196.25 pairs/s**, Start receipt p99/max **3.310/3.516 s**, Stop **3.281/3.304 s**;
clean **5.53 s** stop, exits zero/no force. All four new cells pass presence; compact
trace incomplete, cap reached. No repair selected. Full ordered return:
[[wiki/work/implement-sensor-fixes-and-cleanup-test-code/observer-sensitivity-return]].

## Operation-aware loss localization — active, 2026-11-29

Designer direction/human proceed: actual start **19:59:42 UTC**, fixture readiness
gate **20:44:42 UTC**, final **21:59:42 UTC** (earlier than original outer deadline).
Last 20 minutes reserved for shutdown/readback/return. Wintap instruction `lmb-05`
prepared before edits. Diagnostic/readback work only; retained resolver behavior,
lock-scope observer disabled, at most one trace-off and one trace-on fixed cell.

Five Python fixtures pass on native Linux: activity-specific gaps despite path
presence, unknown-hash retry EventId chain, conflicting/reused-PID lifetimes,
captured boot/tick/mapping prerequisites and incomplete summary/refusal/truncation/
output failure. Initial native suite 251/251, zero failures/skips. Added a native
Unix-control test; updated suite/publish/control cell gate running.

Trace readback no longer uses live boot or activity-blind final-hash joins. Candidate
discovery requires path/activity/PID/captured event lifetime (TCP known port where
available); EventId follows managed message retries, not aggregate/projection objects.
Conflicts/overlapping lifetimes/multiple messages remain explicit. Private detailed
gap evidence retains real identifiers; persistent return must use synthetic labels.
Missing receipts mean pre-observer/unknown, not kernel loss. Trace arm state is
in-memory via bounded datagram control, burst batches 19–22; setup/shutdown metadata
remain within existing record/byte bounds. Actual successful mutation/failure markers
distinguish statement completion from bare register-return, not power-loss durability.

### Trace-disabled control completed

Native Unix-control test/publish gates succeed; 35 batches/672 pairs, same one-worker
normal ETL/readiness/barrier, zero post-workload wait. Managed hash
`5273a25eaaf0a84e59116b1cf9642106efd59100a9d080809d5323143dd97a37`, workload
`04aca59b065531d83388fc1cec9cf40f5449b965b78e2005a397942074ca9fa2`.
Actual burst **199.58 pairs/s**. Missing **7 Writes / 4 Deletes** in batch 19,
TCP owners **670/672**; file/TCP retry refusals **40/22**, exhaustion zero.
Receipt Start/Stop maxima **3.632/3.204 s**; clean shutdown **5.34 s**, workload/
collector exit zero, no force. No trace, so no last managed stage assignment.
Second/final burst-traced cell running; same artifact/load, no behavior comparison.

### Operation-localization return — non-reproduction blocker

Final native suite **252/252**, zero failures/skips; six Python fixtures pass natively.
Second/final traced cell uses the same managed/workload hashes. Actual burst
**198.95 pairs/s**, all supported file activities present, TCP owners **672/672**,
file/TCP refusals/exhaustion zero. Receipt Start p99/max **2.966/3.086 s**, Stop
**3.137/3.147 s**; shutdown **6.01 s**, both exits zero, no force.

Trace **162,387 accepted/written**, zero refusals/errors/truncation/discards, closed
summary with arm/disarm. 93,641,794 bytes before summary; 619,782 intentionally
scoped out. Across armed-window traffic 2,507 initially unknown-hash managed chains
progress from owner-miss to owner-resolved (1,232 File / 1,275 TCP), not controlled-
only conservation proof. No mutation failure markers observed.

**Blocked:** the untraced control fails while the traced run passes. No last positive
managed stage can be assigned to the control's seven Write/four Delete/two TCP gaps.
Possible observer/scheduling effects and ordinary variability cannot be separated;
no third run, behavior repair or qualification claim. Full synthetic gap table,
trace coverage and next diagnostic review boundary:
[[wiki/work/implement-sensor-fixes-and-cleanup-test-code/operation-loss-localization-return]].

Returned **20:09:28 UTC** within budget; no collector running. Complete persistent
diff/new-return privacy, links and whitespace checks pass. No further work scheduled
without designer review; early return does not waive missing evidence.

## Revised fork-only feasibility trial — 2026-11-29

Human directed proceeding after designer review. Started **19:27:47 UTC**, original
deadline **23:28:46 UTC**, no reset. Wintap instruction `lmb-04-fork-feasibility.md`
records provider/equivalence, inserted/duplicate cost and observer correction gates.
Initial file-backed pinned-provider feasibility test running: full RETURNING result
completion/disposal before second-connection visibility/reopen, separate complete
insert/duplicate operation timings. Proxy schema timings cannot select production
path alone; full resolver equivalence/cost remains required. No fork behavior change
or new capture yet. Historical checkpoint durations are **scope timings, not physical
occupancy**, because disposal sampled after lock release; designer review correction
must accompany all prior cost-budget interpretation.

### Fork feasibility return — collector trial deferred

File-backed provider test passes one-row insertion/no-row conflict, full result
completion/disposal, second-connection visibility and clean reopen. Does not prove
crash/power-loss durability or public-registration equivalence. Proxy schema was
slower for RETURNING on both cases; production-shaped measurements reverse order
over three rounds and repeat during the full suite.

| Complete command/result cost, mean per call | Existing fork path | RETURNING prototype |
|---|---:|---:|
| Production insert, first run (450 calls each) | 3.976 ms | 3.092 ms |
| Production duplicate, first run | 0.502 ms | 1.756 ms |
| Production insert, repeat (450 calls each) | 3.856 ms | 3.013 ms |
| Production duplicate, repeat | 0.441 ms | 1.560 ms |

The second diagnostic's 534 fork calls / 888 statement scopes imply **354 inserts /
180 duplicates** (66.3% inserts), conditional on one existence scope per call and
one insert scope on success; no independent outcomes recorded. Applying that mix
estimates savings **0.164 / 0.181 ms per call**, about **0.088 / 0.097 s** across
534 calls. Prototype construction omits the non-fork conflict-update clauses and
one unused unknown-parent parameter; it is not a full production implementation.
Timings are sequential file-backed tests, not workload-qualified service bounds;
no statistical significance or full-path speedup claimed.

**Decision: defer/reject this prototype as a burst-repair candidate at the net-benefit
gate.** Insert improvement is offset by substantially slower duplicates and leaves
only a small, mix-sensitive estimated gain. No collector fork behavior changed or
candidate capture launched. Public-path equivalence/concurrency/failed-write tests,
corrected observer/matched overhead and direct registration targets remain unrun;
feasibility stop makes them prerequisites for any future revival, not passing gates.

Initial focused test 1/1, expanded focused suite 2/2, full native suite **251/251**,
zero failures/skips. Private logs `linux-mixed-c3-feasibility.log`,
`linux-mixed-c3-feasibility-production.log`, `linux-mixed-c3-full-repeat.log` retained.
Feasibility test source retained; no new publish, collector, defaults, commit/push
or deployment. Prior `lmb-01` behavior remains. Return to designer for next scope
rather than adding a cache, worker, batching or priority trial to this tranche.

## Active structural-design checkpoint — 2026-11-29

Designer-approved phase started **19:00:28 UTC**, checkpoint deadline **20:30:28 UTC**,
within original 23:28:46 UTC outer limit. Design/targeted attribution only, at most
two fixed diagnostic bursts; behavior-changing implementation still gated.
Wintap instruction `lmb-03-lifecycle-service-checkpoint.md` records scope before edits.

Added Linux-only opt-in private burst timing: bounded 8,192 queued/50,000 total
records, outermost lock scopes (reentrant acquisition excluded), SQL attribution
to the executing caller, armed at batch 19 and disarmed before batch 23. No queue/
retry/default change. Observer coverage and overhead must be reported, not assumed
complete. Native regression/publish/first diagnostic burst gate running; source
stage map and cost-contract return in progress. Diagnostics are not qualification.

### Structural checkpoint measured return

See [[wiki/work/implement-sensor-fixes-and-cleanup-test-code/lifecycle-service-checkpoint-return]]
for full cost table, ownership diagram, limitations and proposed instruction.
Both native suites pass **249/249**, isolated publishes succeed. First diagnostic
checks pass all payload activity/TCP owner presence; second misses eight Writes,
four Deletes (batch 19) and eight TCP owners. File/TCP refusals **46/83**, exhaustion
zero. Second receipt Start/Stop maxima **3.004/3.051 s**, shutdown **6.75 s**, no force.
Timing records **9,366 / 11,915**, zero refusals/errors. Second observer covers
additional durable reads/PID tags; changed overhead is explicit, not a matched
behavior-performance comparison. No full event-stage correlation/loss attribution.

Controlled second-burst parent/child fork/Stop service **1.227 s**; other lifecycle
service **2.063 s** in armed interval, measured reads **1.762 s**. No rigorous
occurrence-to-registration bound or numeric service quota follows. Proposed fork-only
equivalent check/insert reduction is ready for designer review; no implementation.
Two-cell limit reached; no more captures or speculative repair in this checkpoint.

Checkpoint return prepared **19:10:49 UTC**, before the 20:30:28 maximum deadline.
Short duration does not waive the missing measurement gates; return explicitly
limited evidence rather than filling the budget with extra cells. No behavior-changing
implementation, commit/push, defaults or deployment. Diagnostic observer remains
opt-in and unqualified; its failure/cap tests are deferred and it is not a production
logging facility. Private capture evidence retained.

## Designer-reviewed six-hour execution window — 2026-11-29

Started **17:28:46 UTC**, deadline **23:28:46 UTC**, first hypothesis decision
**18:13:46 UTC**. Exact timing is also retained in a private manifest; failed
builds/captures do not restart the clock. Both source and wiki working trees were
clean on the matching feature branch at entry; source baseline `8f25193`.

The initial instrumentation-only baseline is building/testing and running a fixed
**35-batch / 672-pair** original-pattern comparison: same 16/128/every-twentieth/
three-second pattern, normal ETL, one resolver worker, opt-in readiness/barrier,
zero pre-stop wait and tracing off. Worker configuration stays fixed for any source
candidate comparison; this is not default tuning. Added closed snapshot/SQL-hit and
qualified-miss counters plus registration-kind timing before selecting the repair.
Fixed-batch runner and captured boot epoch/tick/clock samples support equal-count
and portable readback. Missing captured boot prerequisites now fail explicitly in
process/interval readback. Native baseline results and opportunity decision pending.
<!-- GROUND_TRUTH: ../wintap/developer_docs/instructions/lmb-02-closed-lifetime-reuse.md; ../wintap/devtools/linux_mixed_sensor_soak.py; ../wintap/devtools/linux_mixed_candidate_run.py; ../wintap/wintap/core/infrastructure/DuckDbOperationMetrics.cs -->

### Instrumented fixed-burst baseline and opportunity decision

Native baseline tests **249/249 passed**, no skips/failures; isolated Release
linux-arm64 self-contained publish succeeded. Managed SHA-256
`5619d845803e94f1dc5e96e725918c657a942884fd251dff3a3f8d099fc4e4ac`;
workload SHA-256 `fa7775abd5a398f6512d61f4c2745cd5e5e6fee4a17487629b78f84c1102f4bb`.
Private evidence label: `linux-mixed-c1-baseline-fixed-burst-20261129`.

- 35 batches, **672 pairs**, workload/collector exit 0, no forced stop; shutdown
  **4.15 s**, zero post-workload wait.
- Independent lifecycle/lineage and TCP owner presence **672/672**; file owner/path
  presence **2,688/2,688**. Operation readback still misses **3 Writes and 3 Deletes**,
  all batch 19. Presence is not operation conservation.
- Start receipt p99/max **3.379/3.696 s**; Stop **3.300/3.353 s**. These are receipt
  metrics, not direct registration target qualification.
- File retry capacity refusals **20**, exhaustion 0; TCP refusals/exhaustion 0.
- Across two reported diagnostic intervals, **1,940 closed SQL hits**, **34 closed
  snapshot hits**, **13,874 qualified snapshot misses**. Identity SQL **8.378 s**,
  registration SQL **13.490 s**. Aggregate/nested hold **28.087 s** is not exact
  physical occupancy. Totals are reported intervals, not whole-capture accounting.

Decision before the 45-minute checkpoint: closed-lifetime reads are a measurable
opportunity; proceed with the single bounded reuse candidate. Necessary registration
cost remains larger, so reuse is not presumed sufficient. No worker change bundled.

### Candidate correctness work and native checks — pending comparison

Reuse uses the existing historical-cache capacity. Durable successful Stop and
late Start/pending-exit application read the actual stored interval/full metadata;
unmatched/failed persistence does not seed evidence. Identity/hash consumers reuse
eligible intervals before the DB lock. PID mutation clears persisted evidence while
preserving unrelated pending exit evidence; parent repair and maintenance invalidate
persisted cached metadata. Clear removes all evidence. Overlap checks prevent an
older closed interval hiding a newer stored birth.

The first candidate suite exposed **six failures**: pending-exit preservation,
three cold-path component expectations and two cache-counter expectations. These
were addressed within the same repair iteration; no identity assertion was relaxed.
Second suite **252/252 passed**. Two additional PID-reuse/eviction cases and final
invalidation edits are now undergoing the full suite/publish before capture. Final
candidate results pending; no retain/acceptance decision yet.

Final-check v3 passed **252/254**: retention-history preservation failed and the
earlier cache population changed a hit counter. The gate prevented publish/capture.
New internal stored-reuse provenance now separates candidate entries from original
retention/pending-exit evidence; maintenance invalidates only candidate entries.
Hash fast-path also requires this provenance, preserving legacy historical lookup
policy. v4 passed **253/254**, with only the corresponding miss-counter expectation
remaining; updated the expected earlier reuse without relaxing identity assertions.
v5 suite/publish/capture gate pending. All failed attempts remain retained privately.

### First frozen candidate burst — 2026-11-29

v5 native suite **254/254 passed**, zero skips/failures; isolated Release publish
succeeded. Candidate managed SHA-256
`a0bff29a4cdcddd6ce55780ca06d33c44aaba828d9ebcdf7a8368130b8487dfd`;
workload hash unchanged. Evidence: `linux-mixed-c1-candidate-fixed-burst-20261129`.

| First fixed-count comparison | Baseline | Candidate |
|---|---:|---:|
| Pairs / checked lifecycle-lineage / TCP owners | 672 / 672 / 672 | 672 / 672 / 672 |
| File owner/path presence | 2,688/2,688 | 2,688/2,688 |
| Missing Writes / Deletes | 3 / 3 | 0 / 0 |
| File retry refusals / exhaustion | 20 / 0 | 0 / 0 |
| TCP retry refusals / exhaustion | 0 / 0 | 0 / 0 |
| Start receipt p99 / max | 3.379 / 3.696 s | 3.886 / 4.040 s |
| Stop receipt p99 / max | 3.300 / 3.353 s | 3.809 / 3.850 s |
| Shutdown, zero post-workload wait | 4.15 s | 5.93 s |
| Burst duration / rate | 0.694 s / 184.38 pairs/s | 0.638 s / 200.52 pairs/s |
| Workload duration including final pause | 121.996 s | 122.151 s |

All candidate supported payload activity presence checks pass. Write requested
bytes **11,010,048** match this oracle payload total; Reads include extra/EOF
requests, not successful-transfer equality. Presence/zero refusals do not prove
exactly-once, every TCP endpoint or complete kernel-to-Parquet accounting.

**Corrected summary extraction:** summing every completed-log timing summary gives
baseline/candidate identity SQL **7.925/5.876 s**, registration SQL **13.652/15.365 s**,
other SQL **0.728/5.355 s**; closed SQL hits **1,940/181**, qualified snapshot misses
**20,162/20,686**. These supersede the initial two-interval time/miss totals above;
the opportunity count 1,940 is unchanged. Different startup/background registration
counts limit equal-work inference. Nested hold **26.470/28.042 s** is not physical
occupancy. Added population SQL outweighs measured identity-read SQL savings.

Correctness/refusal results improved in this cell, but receipt tails did not improve
and the candidate arrival burst was faster. **Retention/performance decision pending**;
no longer qualification yet. Sequential frozen baseline/candidate repeats launched
with the same fixed 35-batch pattern/configuration and unchanged managed artifacts.

### Matched repeats — candidate rejected and withdrawn

Both repeats completed 35 batches/672 pairs, workload/collector exit 0, zero
post-workload wait, no forced termination; managed/workload hashes unchanged.
Evidence labels `linux-mixed-c1-baseline-fixed-burst-repeat-20261129` and
`linux-mixed-c1-candidate-fixed-burst-repeat-20261129`.

| Repeat comparison | Baseline | Candidate |
|---|---:|---:|
| Checked lifecycle/lineage presence | 672/672 | 672/672 |
| TCP owners | 672/672 | 666/672 |
| File owner/path presence | 2,688/2,688 | 2,688/2,688 |
| Missing Writes / Deletes, batch 19 | 0 / 0 | 15 / 14 |
| File / TCP capacity refusals | 0 / 0 | 93 / 76 |
| Exhaustion, both streams | 0 | 0 |
| Start receipt p99 / max | 3.531 / 3.772 s | 3.992 / 4.147 s |
| Stop receipt p99 / max | 3.226 / 3.278 s | 3.604 / 3.666 s |
| Shutdown | 5.94 s | 6.52 s |
| Actual burst duration / rate | 0.642 s / 199.34 pairs/s | 0.655 s / 195.48 pairs/s |
| Workload duration, final pause included | 122.272 s | 122.340 s |
| Reported identity SQL | 7.252 s | 5.574 s |
| Reported registration SQL | 13.196 s | 13.985 s |
| Reported other SQL | 0.738 s | 5.039 s |

Candidate did not repeat its initial completeness/refusal result and receipt tails
worsened again despite slightly slower measured burst input. Summed reported SQL
categories rise **21.186 → 24.598 s** in the repeat; population reads move work onto
the serialized registration path rather than removing enough work overall. Different
background/Refresh counts and nested timing still prevent exclusive causal claims.

**Decision: reject this closed-lifetime reuse implementation.** Preserve all four
captures, candidate publish, failed tests and complete candidate diff/source privately.
Withdraw only this iteration's reuse code, cache helpers and candidate-only tests;
retain instrumentation, fixed-batch runner and captured-boot readback improvements.
Retain the prior `lmb-01` behavior. Native post-withdrawal tests/publish are pending.
No second repair, 20-minute soak or stop-under-load qualification launched.

| Window gate | Final experimental disposition |
|---|---|
| Focused candidate tests/publish | Pass: 254/254 and isolated publish; does not override capture failure |
| Checked identity/lineage | Pass for presence in four cells; conflicting/exact observation audit incomplete |
| Supported operation/TCP owner completeness | Fail: candidate repeat has gaps |
| Zero retry refusals/exhaustion | Fail: refusals reproduced; exhaustion zero |
| Substantial tail/recovery improvement | Fail for receipt tails; direct registration latency/recovery qualification incomplete |
| Accounted shutdown | Partial: clean managed exits in 4.15–6.52 s, not full kernel/fault/under-load proof |
| Longer/resource/target qualification | Blocked/deferred by short-burst rejection |

Recommended next checkpoint: review lifecycle isolation and ordered persistence,
including durability-before-visibility, parent/Stop ordering, mutation invalidation,
bounded overload/fairness, crash/failure accounting and staged shutdown. Registration
SQL remains larger than identity SQL in all four cells; qualified misses still
dominate lookup counts. This supports structural review, not an approved asynchronous
implementation or a proof that all loss originates in the resolver. Do not add a
second negative-cache, worker or dependency experiment to this window.

### Window closeout — 18:18:35 UTC

Post-withdrawal native suite **249/249 passes**, zero skips/failures; isolated Release
self-contained publish succeeds and returns **exactly the instrumented baseline
managed SHA-256** `5619d845803e94f1dc5e96e725918c657a942884fd251dff3a3f8d099fc4e4ac`.
No test collector is running. The experiment stops early after decisive rejection,
approximately **50 minutes** into the six-hour maximum, without restarting the
clock or consuming remaining time on a second speculative repair.

Final working-tree source changes are diagnostics and measurement tools, not the
rejected reuse behavior. Native restore added an empty linux-arm64 target entry to
the shared API lockfile; retained as generated build metadata, no dependency upgrade.
Candidate-only tests/source survive in private evidence, not the active test suite.
Commands used the native Linux test project, isolated `--artifacts-path`, Release
linux-arm64 self-contained publish, fixed `--batch-count 35 --duration 120` runner
and both retained readback analyzers; config/flags/hashes are recorded above.
No commit, push, package/service replacement, defaults or deployment. Original-load
qualification stays open; handoff is the structural design checkpoint recommendation.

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

---
title: "To-Do: Explore Docker NAT network visibility and flow reconstruction"
type: diagnostic
confidence: medium
grounded_by:
  - wiki/diagnostic/docker-published-port-network-correlation.md
  - ../wintap/wintap/platform/linux/sensor/ebpf/NetworkSensor.cs
  - ../wintap/wintap/platform/linux/sensor/ebpf/tracers/network_ops_tracer.bpf.c
  - ../wintap/wintap/platform/linux/sensor/ebpf/tracers/network_tracepoint.bpf.c
  - ../Wintap-PyUtil/wintap_dbt/models/silver/process_conn_incr.sql
policy: agent-editable
last_validated: 2026-12-08
repo_scope: cross-repo
implementation_area: analytics
event_domain: network
audience: mixed
status: draft
source_paths: ../wintap/wintap/platform/linux/sensor/ebpf; ../Wintap-PyUtil/wintap_dbt/models/silver/process_conn_incr.sql
tags: [todo, backlog, docker, nat, network-events, data-quality, graph-analytics]
---

# To-Do: Explore Docker NAT network visibility and flow reconstruction

**Priority:** P1 — High (human-requested; incomplete or misleading experiment
network graphs have significant correctness impact).
**State:** Open — intake finding; root cause in the deployed experiment remains
unverified.
**Likely next step:** Verify the deployed network capability receipt and tracer
object/tier for the inspected recording; qualify execution-context versus socket-
owner attribution and Connect-on-both-ends classification. Retain the read-only
opening/closing candidate inventory while raw data is unavailable, then compare
with independent socket-owner and conntrack evidence in a controlled reproduction.

## Finding and evidence

The human reports client→Docker-host and container/client observations but no
Docker-host→container handoff in a running Linux experiment. Rootful bridge DNAT
can explain an absent **host socket event** without collector loss. Current
Wintap Linux socket probes do not record a NAT translation event, and canonical
`conn_id` does not correlate changed tuples across NAT. Subsequent read-only
inspection confirms container-local tuple observations in the supplied silver
database, but their activity labels and process ownership require qualification.
<!-- HUMAN-REPORTED: anonymized user session summary, 2026-12-08. -->
<!-- GROUND_TRUTH: ../wintap/wintap/platform/linux/sensor/ebpf/NetworkSensor.cs §Start; ../wintap/wintap/platform/linux/sensor/ebpf/tracers/network_ops_tracer.bpf.c §kretprobe__inet_csk_accept; ../wintap/wintap/core/etl/transform/Transformer.cs §CreateProcessConn -->

[[wiki/diagnostic/docker-published-port-network-correlation]] contains the reviewed
diagnosis, real raw/silver field names, candidate DuckDB join, topology/proxy
qualifications and operator inspection examples. It distinguishes source-preserving
DNAT correlation from confirmed translation, socket roles from graph direction,
and managed aggregate times from kernel event times. The initial intake was
source-only; the follow-up below inspected existing experiment silver tables and
an undirected graph export, without running a live capture.

## Read-only experiment follow-up — 2026-12-08

Evidence comes from user-supplied local DuckDB materialized `process_conn_incr`
tables, an undirected process/tuple graph export, and operator-provided Docker
inspection/rules. Actual host/account/IP identifiers, private paths and native
identity values are deliberately omitted. Synthetic sample labels below identify
examples within this review, not durable event keys. Raw staging views are remote-
backed and unavailable; no raw values or deployed object provenance were verified.
<!-- ANALYSIS-EVIDENCE: user-authorized local read-only DuckDB analysis and graph review, conversation 2026-12-08; private artifact locations withheld. -->

### NAT-compatible inventory

The selected daily database contains 30 client-side and 25 container-side silver
rows for three active published TCP service ports (502, 18333 and 30002). There
are 18 distinct native tuples per observer, producing 20 mapped tuple groups:
16 shared, two client-only and two container-only. Each observer has one agent
identity in this selection. The supplied mapping is current operator evidence,
not independently verified historical configuration.

| Evidence class | Groups | Qualification |
| --- | ---: | --- |
| Opening and closing corroborated | 6 | Port 18333; both operations correlate within ±2s. |
| Opening only within ±2s | 5 | Port 18333; one client row has mixed-operation aggregate timing. |
| Opening only at ±5s | 1 | Port 30002; 3.348-second observation difference. |
| Closing only | 2 | Port 502; opening evidence is absent on one side. |
| Tuple-compatible only | 2 | Client opening versus container closing about 59 seconds later; no same-operation timing corroboration. |
| Client-only | 2 | One port-18333 opening/closing pair and one port-30002 opening. |
| Container-only | 2 | Two port-18333 opening observations. |

Here **opening means recorded Connect**, not a verified connect/accept role.
At ±0.25s/±2s/±5s there are respectively 9/11/12 opening pairs and eight closing
pairs at every threshold; 14 distinct groups have some time-correlated evidence
at ±5s. Candidate multiplicity is one-to-one per operation at all three thresholds.
The eight closing differences are 0.062–1.909 ms. No true connection denominator
is available: these are representation statistics, not capture completeness.
No repeated opening count or multiple native ID per side was found within these
selected groups, but tuple grouping still does not prove unique socket lifetimes.

### Specific sanitized examples

- **Synthetic baseline A (port 18333):** opening bounds differ by 0.080 ms and
  closing bounds by 0.072 ms; pre/post-NAT native IDs differ. Client process labels
  change from `Xorg` at opening to `firefox` at closing; container labels change
  from `python3.10` to `xarmcore`. Strong network correlation does not validate
  either observer's process ownership.
- **Synthetic gap B (port 18333):** client opening and closing are recorded about
  119 seconds apart; no corresponding container tuple exists in the inspected
  sample, while neighboring burst examples correlate successfully.
- **Synthetic gap C (port 30002):** client opening only, with no container tuple.
- **Synthetic partial D (port 502):** both closes correlate within 0.656 ms;
  client opening is present but container opening is absent.
- **Synthetic partial E (port 502):** both closes correlate within 1.909 ms;
  container opening is present but client opening is absent.
- **Synthetic delayed F (port 30002):** opening observations differ by 3.348 s;
  ±2s misses it, ±5s includes it. This is a tolerance-dependent candidate, not a
  missing counterpart.
- **Synthetic aggregate G (port 18333):** one client silver row contains both
  opening/closing counts over 6.894 s. Container opening falls inside that interval;
  the first-bound difference cannot be reported as an exact operation-time delta.

The two one-sided container openings and two one-sided client tuples are gaps in
this database, not proof of sensor loss, successful application connections or
SNAT. Do not fabricate missing events or merge native IDs.

### Controls and adjacent-sample limits

- Removing client source-port equality from the port-18333 ±2s opening join
  expands 11 pairs/11 matched clients into 58 pairs/12 matched clients. Timing plus
  service port manufactures alternatives, including a candidate for the otherwise
  unmatched client. Shifting container observation times by 30 seconds yields zero
  exact-tuple ±2s opening matches. These are sensitivity controls, not NAT proof.
- Three direct container-to-container conversations (two port 502, one port 30002)
  retain identical native IDs across reversed socket perspectives. Both ends are
  Connect-labeled; all opening and closing pairs fit ±0.25s. All three change process
  hashes between opening and closing on both ends, including kernel-task labels.
  Activity/attribution anomalies are therefore not confined to published-port NAT.
- Adjacent local December 2/3 samples have no selected remote-client/container
  traffic, even with service-port-only endpoint discovery; substantial loopback
  port-502 activity exists. Their actual observation ranges span approximately
  midday UTC through early the following day, not full UTC days. Absence is scoped
  to those samples; filenames are not coverage or topology-start evidence.

### Xorg/Firefox attribution hypothesis

Across all TCP rows on the two selected hosts, Accept, Send and Recv counters are
zero. Eleven of the 16 shared mapped tuples contain multiple process hashes within
at least one observer. This supports keeping three findings separate: expected
missing host forwarding socket event, missing counterpart observations, and
questionable activity/ownership attribution.

A reasonable explanation for baseline A is **current execution-context attribution
rather than socket ownership**: TCP establishment can be processed in interrupt/
softirq context while an unrelated task is current; a later close can execute in
the actual application's context. A resolver can correctly identify the reported
task while still attaching the wrong task to the socket.

The reviewed tracepoint fallback reads `bpf_get_current_pid_tgid()` directly in
`trace_inet_sock_set_state`, with no socket-owner recovery in that callback. It
labels established transitions Accept only if the preceding state is TCP_LISTEN;
other preceding states are labeled Connect. This supplies a concrete mechanism
compatible with the observed owner and server-role anomalies. **It does not prove
the deployed collector used this fallback object.**
<!-- GROUND_TRUTH: ../wintap/wintap/platform/linux/sensor/ebpf/tracers/network_tracepoint.bpf.c §trace_inet_sock_set_state, lines 112–134. -->
<!-- SYNTHESIS: observed silver/graph patterns plus current fallback callback mechanics; recording tier/build and producer-side origin remain unverified. -->

Legitimate socket inheritance, descriptor transfer, shared references and tuple
reuse remain alternatives. Xorg-to-browser socket transfer is not established by
these rows, and process-name plausibility alone cannot decide ownership. Verify
deployed tier/object and independent operation-time owner evidence before selecting
a repair or assigning a process to inferred NAT relationships.

## Exploration plan

1. Establish deployed package/tracer object provenance, CO-RE versus fallback tier,
   attached Accept hooks, PID restrictions, collector placement, Docker version,
   rootful/rootless mode, backend, network/gateway mode and address family.
2. Inspect raw and silver rows without requiring a successful process-table join:
   enumerate container-local Accept/Recv and partial/unknown-owner evidence; verify
   host-visible PID lifetime and container/netns membership with independent evidence.
   Determine whether the apparent reverse edge is Accept, Send or a real Connect.
3. Freeze a narrow UTC interval and time-valid published binding. Run the documented
   client-tuple/endpoint/interval candidate query; report unmatched rows on both
   sides and one-to-many/many-to-one ambiguity, not just successful matches.
   Measure clock skew, managed delay and sensitivity to the ±2s tolerance.
4. Reproduce remote published-port traffic with conntrack original/reply tuples and
   bounded application/socket or packet evidence. Compare source-preserving DNAT,
   source rewriting, local/hairpin and proxy paths where applicable; include a
   no-NAT control. Address unsupported IPv6 separately rather than claiming parity.
5. Decide whether the gap is expected socket scope, collection/delivery loss,
   endpoint/identity projection error, missing topology metadata, or a combination.
   Compare conntrack ingestion, binding-based inferred edges and NAT/packet hooks.
6. Propose an observation/model boundary: preserve producer `conn_id` on each tuple;
   any translation/forwarding relationship needs host/netns/zone/time provenance,
   confidence and explicit observed-versus-inferred status. Do not assign a host
   process or fabricate TcpIpConnect/Accept solely from forwarded packets/rules.

## Open questions

- Does the installed Linux sensor deliver container-netns inbound rows under the
  Docker host identity with correct role and owner? Container-local tuples are now
  confirmed in silver and the graph, but true Accept coverage remains unresolved.
- Does the recording use the reviewed state-tracepoint fallback or another producer
  with similar execution-context attribution? Can capability receipts/object hashes
  establish this without assuming current source equals the installed build?
- Do process changes reflect wrong task attribution, legitimate shared sockets,
  tuple reuse or downstream projection? Obtain independent owner evidence.
- Does the active path preserve client IP/source port, perform SNAT, use a proxy,
  or avoid NAT altogether? Is binding history available for the experiment?
- Can existing aggregates support useful correlation under measured clock and
  delivery delay, without conflating reused tuples or concurrent flows?
- What cross-platform contract should describe forwarding/NAT without pretending
  Windows ETW socket telemetry or legacy Linux fallback has equivalent coverage?
- Is separate container/netns/conntrack-zone identity required to prevent address-
  space collisions, and how should pidstat's sampled container metadata be used?
- What overhead, loss detection and privacy-safe evidence retention would a new
  observation path require?

## Completion criteria

- A bounded reproduction classifies missing handoff versus genuinely missing
  socket rows, backed by deployed provenance and independent flow evidence.
- Container-side coverage and unmatched/ambiguous correlations are quantified;
  an empty join is not labeled SNAT without evidence.
- Positive and negative tests cover preserved source, rewritten source, tuple
  reuse, concurrent candidates, skew/delay and absent Accept/binding evidence.
- Proposed edges retain both native IDs and process/agent provenance; inferred
  edges cannot inflate socket/event/byte totals or masquerade as collected events.
- A reviewed recommendation selects a bounded next feature or a documented
  no-change/scope limitation, with Windows/Linux ownership and unsupported paths
  explicit.

## Verification

Source review confirms the canonical silver columns and the absence of NAT hooks
in the reviewed network attachment list. Executed the diagnostic page's exact SQL
with local DuckDB against an in-memory synthetic silver-shaped table on 2026-12-08:
five assertions passed (client retention, source-preserving match with distinct
IDs, rewritten-source unmatched, delay outside tolerance unmatched, and preserved
many-to-many ambiguity with counts on both sides). This verifies query mechanics,
not deployed DBT/data compatibility or the experiment diagnosis. Live experiment
validation is not complete.

Follow-up executed read-only local silver queries in temporary in-memory DuckDB
connections: full-outer mapped tuple inventory, separate opening/closing passes,
±0.25/2/5-second sensitivity, candidate multiplicity, aggregate-timing flags,
per-observer ownership variation, direct-container and shifted-time/omitted-port
controls, and adjacent-day service discovery. Only temporary relations were created;
no database updates, raw-view retry, remote capture or source changes. Results above
are bounded to supplied materialized data; raw/deployed provenance and independent
socket/conntrack qualification remain open.

## Disposition

This P1 TODO authorizes **no sensor, schema, DBT, Docker/firewall or deployment
changes**. Sensor code remains frozen. Promote through the existing feature-work
workflow only after investigation scope and implementation authorization are
agreed. No parallel backlog or feature folder is created.

Related: [[wiki/todo/canonical-process-owned-network-grains]],
[[wiki/todo/listening-socket-capture-and-modeling]],
[[wiki/event_type/network-events]].

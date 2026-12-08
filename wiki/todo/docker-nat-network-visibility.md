---
title: "To-Do: Explore Docker NAT network visibility and flow reconstruction"
type: diagnostic
confidence: medium
grounded_by:
  - wiki/diagnostic/docker-published-port-network-correlation.md
  - ../wintap/wintap/platform/linux/sensor/ebpf/NetworkSensor.cs
  - ../wintap/wintap/platform/linux/sensor/ebpf/tracers/network_ops_tracer.bpf.c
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
**Likely next step:** Inspect a bounded experiment interval for container-side
Accept/Recv increments and compare socket tuples with contemporaneous Docker
bindings and conntrack evidence in a controlled reproduction.

## Finding and evidence

The human reports client→Docker-host and container/client observations but no
Docker-host→container handoff in a running Linux experiment. Rootful bridge DNAT
can explain an absent **host socket event** without collector loss. Current
Wintap Linux socket probes do not record a NAT translation event, and canonical
`conn_id` does not correlate changed tuples across NAT. Whether container-side
rows exist, and what generated the displayed graph edges, is still unknown.
<!-- HUMAN-REPORTED: anonymized user session summary, 2026-12-08. -->
<!-- GROUND_TRUTH: ../wintap/wintap/platform/linux/sensor/ebpf/NetworkSensor.cs §Start; ../wintap/wintap/platform/linux/sensor/ebpf/tracers/network_ops_tracer.bpf.c §kretprobe__inet_csk_accept; ../wintap/wintap/core/etl/transform/Transformer.cs §CreateProcessConn -->

[[wiki/diagnostic/docker-published-port-network-correlation]] contains the reviewed
diagnosis, real raw/silver field names, candidate DuckDB join, topology/proxy
qualifications and operator inspection examples. It distinguishes source-preserving
DNAT correlation from confirmed translation, socket roles from graph direction,
and managed aggregate times from kernel event times. No experiment data was read
and no live capture was performed for this intake.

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
  Docker host identity, and are those rows retained by DBT and graph consumers?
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

## Disposition

This P1 TODO authorizes **no sensor, schema, DBT, Docker/firewall or deployment
changes**. Sensor code remains frozen. Promote through the existing feature-work
workflow only after investigation scope and implementation authorization are
agreed. No parallel backlog or feature folder is created.

Related: [[wiki/todo/canonical-process-owned-network-grains]],
[[wiki/todo/listening-socket-capture-and-modeling]],
[[wiki/event_type/network-events]].

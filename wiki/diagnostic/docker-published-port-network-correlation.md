---
title: "Docker published-port network correlation in the Wintap model"
type: diagnostic
confidence: medium
grounded_by:
  - ../wintap/wintap/platform/linux/sensor/ebpf/NetworkSensor.cs
  - ../wintap/wintap/platform/linux/sensor/ebpf/tracers/network_ops_tracer.bpf.c
  - ../wintap/wintap/core/etl/transform/Transformer.cs
  - ../wintap/wintap/core/etl/model/ProcessConnIncrData.cs
  - ../wintap/wintap/core/etl/esper/tcp.epl
  - ../Wintap-PyUtil/wintap_dbt/models/silver/process_conn_incr.sql
  - ../Wintap-PyUtil/wintap_dbt/macros/time.sql
  - ../Lintap/README.md
  - https://docs.docker.com/engine/network/port-publishing/
  - https://docs.docker.com/engine/network/firewall-iptables/
  - https://conntrack-tools.netfilter.org/manual.html
policy: agent-editable
last_validated: 2026-12-08
repo_scope: cross-repo
implementation_area: analytics
event_domain: network
audience: mixed
status: draft
source_paths: ../wintap/wintap/platform/linux/sensor/ebpf; ../Wintap-PyUtil/wintap_dbt/models/silver/process_conn_incr.sql; ../Lintap/README.md
tags: [docker, nat, network-events, telemetry-semantics, duckdb, graph-analytics]
---

# Docker published-port network correlation

## Report and corrected diagnosis

The human reports a running Linux experiment with a remote client and a second
host running a Docker container with a published port. Analytics shows the
client→Docker-host observation and a container/client observation, but no
Docker-host→container handoff. Actual experiment identifiers are omitted.
No experiment rows, deployed object hashes, or Docker rules were inspected in
this review; the topology and event origins below are hypotheses to validate.
<!-- HUMAN-REPORTED: session summary supplied 2026-12-08. -->

For **rootful Linux bridge networking in NAT mode**, remote traffic to a
published port normally undergoes destination translation and forwarding rather
than termination in a host-owned socket. With Docker's iptables backend, the
path includes NAT PREROUTING/DOCKER DNAT and filter FORWARD processing toward
the container bridge/veth. There need not be a new host-process Connect/Accept
event representing that translation. This is an observation/model boundary,
not yet evidence of collector loss.
<!-- GROUND_TRUTH: https://docs.docker.com/engine/network/firewall-iptables/ §Docker and iptables chains; §Match the original IP and ports for requests -->
<!-- SYNTHESIS: forwarding does not require a host-owned application socket; current socket hooks below do not observe the NAT operation. -->

Do not generalize this exact path to nftables, rootless Docker, host networking,
routed gateway mode, Swarm/overlay networking or Docker Desktop's VM boundary.
Record the actual version, backend, gateway mode and proxy behavior first.
`docker-proxy` can create genuine host sockets, but it is **not limited to
hairpin/localhost traffic**: Docker documents host IPv6→container IPv4 mapping
with the userland proxy. A running proxy process alone does not prove a
particular flow traversed it.
<!-- GROUND_TRUTH: https://docs.docker.com/engine/network/port-publishing/ §Publishing ports; §Gateway modes -->

## Wintap/Lintap-specific interpretation

- **Ownership:** the current Linux eBPF sensor and shared WintapAPI/ETL live in
  `../wintap`, built for Linux as Lintap. `../Lintap` supplies packaging/dev
  infrastructure and pidstat; its older sysdig path is a separate implementation.
  Wintappy (`../Wintap-PyUtil` here) owns canonical DBT/DuckDB models;
  Wintap-Analytics owns this investigation/wiki, not a second sensor schema.
  <!-- GROUND_TRUTH: ../Lintap/README.md §Getting Started; ../Wintap-PyUtil/wintap_dbt/models/silver/process_conn_incr.sql -->
- **What is observed:** current CO-RE hooks cover socket connect returns,
  successful IPv4 `inet_csk_accept` returns, data operations, close and socket
  state. The reviewed attachment list has no NAT/conntrack/tc/XDP hook. Accept
  emits remote→local; a container's Accept is **not** a reverse outbound Connect.
  A graph's local→remote edge can be a socket-perspective projection rather than
  traffic direction.
  <!-- GROUND_TRUTH: ../wintap/wintap/platform/linux/sensor/ebpf/NetworkSensor.cs §Start; ../wintap/wintap/platform/linux/sensor/ebpf/tracers/network_ops_tracer.bpf.c §kretprobe__inet_csk_accept -->
- **Container visibility:** these host-kernel hooks have no explicit network-
  namespace exclusion; they use `bpf_get_current_pid_tgid()` for task TGID and
  an optional PID filter. Thus container socket activity is expected to be
  observable by an appropriately privileged host collector, attributed using
  host-visible process identity—not necessarily a separate container hostname
  or agent. Actual coverage depends on deployment, hook attachment, filters,
  address family and delivery/attribution. Current network events do not carry
  a container ID or netns identifier, so a bridge-range local IP alone does not
  prove container identity. pidstat has separate cgroup/container/PID-namespace
  metadata; any enrichment must validate host, PID lifetime and sample time.
  <!-- GROUND_TRUTH: ../wintap/wintap/platform/linux/sensor/ebpf/tracers/network_ops_tracer.bpf.c §network_event, pid_allowed, kretprobe__inet_csk_accept; ../wintap/wintap/platform/linux/sensor/ebpf/NetworkSensor.cs §HandleEvent; ../Lintap/README.md §Managed pidstat collector -->
  <!-- SYNTHESIS: no explicit netns filter in reviewed hooks implies expected cross-netns socket visibility, not deployed completeness. -->
- **Endpoints:** client Connect has local=client IP/source port,
  remote=published host IP/port. Container Accept has local=container IP/port,
  remote=client IP/source port **if source translation is absent**. In raw
  `raw_process_conn_incr`, use `IpEvent`, `LocalIpAddr`, `LocalPort`,
  `RemoteIpAddr`, `RemotePort`, `FirstSeenMs`, `LastSeenMs`, `PidHash`, `AgentId`
  and `Hostname`; newer output also preserves directed `SourcePort` and
  `DestinationPort`. Silver exposes the aliases used in the SQL below.
  <!-- GROUND_TRUTH: ../wintap/wintap/core/etl/transform/Transformer.cs §CreateProcessConn; ../wintap/wintap/core/etl/model/ProcessConnIncrData.cs; ../Wintap-PyUtil/wintap_dbt/models/silver/process_conn_incr.sql -->
- **Identity:** DNAT changes destination IP and/or port, so the client and
  container sides normally have **different `conn_id` values** despite belonging
  to one translated flow. Canonical reversal only unifies unchanged endpoint
  pairs; it does not bridge NAT or identify a unique socket lifetime. Preserve
  both IDs and add a separate correlation/translation relationship rather than
  rehashing or overwriting producer IDs.
  <!-- GROUND_TRUTH: ../wintap/wintap/core/etl/transform/Transformer.cs §CreateProcessConn -->
- **Time/grain:** raw rows are 10-second Esper aggregates with first/last bounds
  from managed `receiveTime`. `FirstSeenMs`/`LastSeenMs` actually carry FILETIME,
  not epoch milliseconds. Silver converts them to `first_seen`/`last_seen` and
  additionally groups at minute-derived `incr_start` with endpoint/process
  dimensions. Use the full bounds, not `incr_start` or whole-history
  `process_net_conn`, for candidate matching. A ±2s tolerance is exploratory:
  cross-host clock skew, resolver delay, backlog and application accept delay
  can exceed it. Matching counts are not packet or syscall conservation.
  <!-- GROUND_TRUTH: ../wintap/wintap/core/etl/esper/tcp.epl; ../wintap/wintap/core/etl/transform/Transformer.cs §CreateProcessConn; ../Wintap-PyUtil/wintap_dbt/models/silver/process_conn_incr.sql; ../Wintap-PyUtil/wintap_dbt/macros/time.sql -->

## DuckDB candidate query using canonical silver fields

Run against a bounded, already-built DBT database containing `process_conn_incr`
(qualify its schema if needed). All host labels and addresses below are
**synthetic**; substitute privately. The `binding` CTE is an analyst-supplied
single mapping, **not an existing Wintappy table**. Obtain its real values and
validity interval from contemporaneous Docker/rules evidence. Resolve wildcard
HostIp bindings to the host address actually contacted. Expand it for multiple
bindings, retaining provenance and non-overlapping validity intervals.

The query requires Connect/Accept evidence, preserves unmatched client rows and
all matching candidates, and reports ambiguity on both sides. A one-to-one
candidate remains provisional, not a confirmed NAT event. Do not filter on
`os_family`: the current silver model still hardcodes `windows`, including for
Linux input; that defect is tracked separately in
[[wiki/diagnostic/duplicate-agent-id-and-os-family]].

```sql
WITH binding AS (
    SELECT
        'synthetic-client' AS client_hostname,
        'synthetic-docker-host' AS docker_hostname,
        '198.51.100.20' AS published_ip,
        8080 AS published_port,
        '192.0.2.10' AS container_ip,
        80 AS container_port,
        TIMESTAMPTZ '2026-12-08 12:00:00+00' AS window_start,
        TIMESTAMPTZ '2026-12-08 12:05:00+00' AS window_end,
        INTERVAL '2 seconds' AS tolerance
), scoped AS (
    SELECT row_number() OVER () AS observation_id, n.*
    FROM process_conn_incr AS n CROSS JOIN binding AS b
    WHERE upper(n.protocol) = 'TCP'
      AND n.hostname IN (b.client_hostname, b.docker_hostname)
      AND n.first_seen < b.window_end + b.tolerance
      AND n.last_seen >= b.window_start - b.tolerance
), clients AS (
    SELECT n.* FROM scoped AS n CROSS JOIN binding AS b
    WHERE n.hostname = b.client_hostname
      AND coalesce(n.tcp_connect_count, 0) > 0
      AND n.remote_ip_addr = b.published_ip
      AND n.remote_port = b.published_port
), accepts AS (
    SELECT n.* FROM scoped AS n CROSS JOIN binding AS b
    WHERE n.hostname = b.docker_hostname
      AND coalesce(n.tcp_accept_count, 0) > 0
      AND n.local_ip_addr = b.container_ip
      AND n.local_port = b.container_port
)
SELECT
    c.observation_id AS client_observation_id,
    a.observation_id AS accept_observation_id,
    c.hostname AS client_hostname, c.agent_id AS client_agent_id,
    c.pid_hash AS client_pid_hash, c.conn_id AS pre_nat_conn_id,
    a.hostname AS accepting_hostname, a.agent_id AS accepting_agent_id,
    a.pid_hash AS accepting_pid_hash, a.conn_id AS post_nat_conn_id,
    c.local_ip_addr AS client_ip, c.local_port AS client_source_port,
    c.remote_ip_addr AS published_ip, c.remote_port AS published_port,
    a.local_ip_addr AS container_ip, a.local_port AS container_port,
    c.first_seen AS client_first_seen, c.last_seen AS client_last_seen,
    a.first_seen AS accept_first_seen, a.last_seen AS accept_last_seen,
    count(a.observation_id) OVER (PARTITION BY c.observation_id)
        AS accept_candidates_for_client,
    CASE WHEN a.observation_id IS NOT NULL THEN
        count(*) OVER (PARTITION BY a.observation_id)
    END AS client_candidates_for_accept,
    CASE WHEN a.observation_id IS NULL THEN 'unmatched'
         ELSE 'candidate-only: source-preserving DNAT hypothesis'
    END AS correlation_status
FROM clients AS c CROSS JOIN binding AS b
LEFT JOIN accepts AS a
    ON a.remote_ip_addr = c.local_ip_addr
   AND a.remote_port = c.local_port
   AND a.protocol = c.protocol
   AND a.first_seen <= c.last_seen + b.tolerance
   AND c.first_seen <= a.last_seen + b.tolerance
ORDER BY c.first_seen, c.observation_id, a.first_seen;
```

Row numbers are query-local observation labels, not durable event IDs. Protocol
values in the canonical model are uppercase; normalize both inputs if querying
noncanonical historical data. No equality on `conn_id`, `pid_hash` or `agent_id`
is required across the two sides. Audit unmatched Accept rows separately as well
as unmatched clients. Do not sum joined counters: many-to-many candidates would
inflate totals. Tighten the data interval and use known client tuple/agent
provenance when hosts or network address spaces are ambiguous.

If no candidate appears, first inspect raw increments for container-local
Accept/Recv and unknown-owner rows, validate deployed CO-RE/fallback attachment
and filters, confirm binding history, clock/delivery bounds, and IPv4 support.
Then test SNAT/proxy hypotheses. Timing plus container port alone is weak
evidence and must not be promoted to an unqualified connection edge.

## Operator validation and possible future observations

Read-only inspection examples on the Docker host (not executed in this review):

```sh
docker port <container>
docker inspect <container> --format '{{json .NetworkSettings}}'
sudo iptables -t nat -S DOCKER
sudo iptables -t nat -S POSTROUTING
sudo nft list ruleset
sudo conntrack -L -p tcp --dport <published-port> -o extended
sudo conntrack -E -p tcp -e NEW,UPDATE,DESTROY -o timestamp,extended
```

Use the rules command appropriate to the active backend. Start the bounded
conntrack subscription before a controlled test and stop it afterward; NEW-only
misses existing flows and useful later state. Inspect original **and reply**
tuples to recover translations: for simple DNAT without SNAT, reply source is
container IP/port and reply destination is client IP/port. Reversing the reply
tuple describes the translated forward tuple. Conntrack is namespace/zone scoped,
can lose notifications, and does not itself supply process ownership or prove
application accept/delivery. Preserve capture scope and loss diagnostics.
<!-- GROUND_TRUTH: https://conntrack-tools.netfilter.org/manual.html §Using conntrack; https://docs.docker.com/engine/network/firewall-iptables/ §Match the original IP and ports for requests -->

Future options, **not implementation decisions**:

1. Conntrack event/snapshot ingestion for observed translation relationships.
2. Time-valid Docker binding/rule inventory plus explicitly inferred analytics edges;
   configuration alone proves a possible mapping, not that a flow used it.
3. NAT-path eBPF instrumentation (for example, assess `nf_nat_manip_pkt` availability
   and semantics per kernel), or packet observation at tc/appropriate XDP points.
   A single bridge/veth observation does not automatically link pre/post NAT tuples
   or attribute a forwarded packet to a host process. Kernel-specific attachment,
   metadata, overhead and loss qualification are required.

Keep host forwarding/translation evidence separate from process-owned socket
events and retain observed-versus-inferred provenance. The exploration queue is
[[wiki/todo/docker-nat-network-visibility]]; related modeling work is
[[wiki/todo/canonical-process-owned-network-grains]] and the baseline contract is
[[wiki/event_type/network-events]].

## Review verification

The initial review was source/schema-only. Subsequent user-authorized inspection
of local materialized silver tables and a graph export confirms container-local
tuple visibility, 14 time-correlated mapped groups, one-sided observation gaps and
activity/ownership anomalies. Actual identifiers are not persisted. The inspected
recording has Connect-labeled container openings and zero Accept/Send/Recv counters
on both selected hosts; the Accept-only SQL above therefore returns unmatched
clients for that recording. Do not silently relabel its Connect rows as Accept.
Separate diagnostic opening/closing passes and provenance qualification are needed.
The source-supported current-task fallback hypothesis is not deployed-object proof.

The SQL remains a bounded diagnostic, not a shipped DBT model. Synthetic checks,
sanitized real-data results, direct-container controls and remaining raw/deployed
evidence limits are recorded in [[wiki/todo/docker-nat-network-visibility]].
No remote host or live capture was accessed for this follow-up.

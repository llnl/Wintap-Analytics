---
title: "Priority To-Do Queue"
type: diagnostic
confidence: medium
grounded_by:
  - wiki/concept/feature-work-template.md
policy: agent-editable
last_validated: 2026-11-29
repo_scope: cross-repo
implementation_area: analytics
event_domain: none
audience: mixed
status: draft
source_paths: wiki/todo
tags: [todo, backlog, findings, feature-work]
---

# Priority To-Do Queue

Intake queue for concrete bugs, data-quality findings, and enhancement ideas
that are not yet ready for a full feature-work folder. Keep one finding per page
under `wiki/todo/`, with its priority, evidence, open questions, and likely next
step. This lets findings accumulate without prematurely deciding their fixes.

## Priority guide

- **P1 — High:** likely to silently misstate or lose canonical data, or otherwise
  has a significant correctness impact.
- **P2 — Medium:** material issue with bounded impact or a useful improvement.
- **P3 — Low:** opportunistic enhancement or research follow-up.

Priority is a triage signal, not an implementation authorization or schedule.
Revisit it as evidence and competing work change.

## Lifecycle

Use `Open` for an intake finding. When selected for deep investigation, create a
feature folder under `wiki/work/<feature-slug>/` using the feature-work workflow
(typically beginning with `brief.md` and `references.md`) and link it here. The
deep dive may conclude in a bug fix, a feature enhancement, a modeling decision,
or a documented no-change recommendation; do not assume the implementation in
the intake record. Mark an item `Promoted` or `Closed` when its disposition is
recorded.

## Open items

| Priority | Item | State | Summary |
| --- | --- | --- | --- |
| P1 — High | [[wiki/todo/docker-nat-network-visibility]] | Open | Read-only silver inventory finds 14 time-correlated NAT-compatible groups, one-sided gaps and owner/role anomalies; verify deployed state-tracepoint attribution while preserving native IDs and inferred-edge provenance. |
| P2 — Medium (provisional) | [[wiki/todo/sensor-data-schema-versioning]] | Open | When sensor development is reopened, tie build version, immutable source tag/commit, and the Wintap/Lintap host-feed identity together; separate this from DBT data-contract versioning and define release/S3 compatibility. Sensor code is frozen; intake is not implementation authorization. |
| P1 — High | [[wiki/todo/s3-upload-binding-forbidden]] | Open | HEAD 403 leaves an old S3 upload binding unresolved and retries its exact denied key; define safe authorization-failure diagnostics and evidence-based recovery. |
| P1 — High | [[wiki/todo/linux-file-fd-redirection-path-lifetime]] | Open | Successful redirected Writes lost or mislabeled as pipe; syscall proof and 0/6 immediate versus 6/6 held-FD control. General lifetime repair design pending. |
| P2 — Medium (provisional) | [[wiki/todo/duckdb-2-upgrade-evaluation]] | Open | Benchmark DuckDB 2.x provider/engine separately from prepared resolver statements; quantify backlog benefit and cross-platform/storage compatibility after the bounded repair. |
| P2 — Medium (provisional) | [[wiki/todo/compaction-hour-manifests]] | Promoted | Detailed plan for all-family hourly manifests, 26-family finalization, read-only history backfill, and strict DBT contiguous-range consumption: [[wiki/work/hourly-compaction-manifests/brief]]. |
| P1 — High (provisional) | [[wiki/todo/linux-process-name-exe-fallback]] | Promoted | Source repair and focused qualification complete; bounded Linux name evidence passes 8/8, while affected-row lineage and historical disposition remain open. |
| P1 — High | [[wiki/todo/linux-process-executable-attribution]] | Promoted | Bounded Linux capture and deterministic paired-row DBT selection complete; as-of/history, broader ambiguity and native Windows remain separate. |
| P1 — High | [[wiki/todo/process-observation-time-separate-from-birth]] | Promoted | Linux Start/Refresh timing repair is accepted and `sfx-07` adds complete Stop occurrence metadata with 50/50 live checks; native Windows and full EventTime migration remain open. |
| P1 — High | [[wiki/todo/lintap-linux-process-command-line-quality]] | Promoted | Bounded procfs quality and child-only clone attribution pass Linux acceptance; paired-row DBT selection complete, immutable exec argv remains separate. |
| P1 — High (provisional) | [[wiki/diagnostic/duplicate-agent-id-and-os-family]] | Open | Replace hardcoded `windows` OS-family labels across canonical DBT models with platform-derived metadata and backward-compatible unknown handling. |
| P2 — Medium (provisional) | [[wiki/todo/linux-nfs-process-network-attribution]] | Open | Qualify why Linux process contexts, including SSH, appear on a shared TCP tuple to the NFS host; distinguish causal I/O attribution from socket ownership. |
| P2 — Medium | [[wiki/todo/canonical-process-owned-network-grains]] | Open | Reconcile documented process/network increment and connection grains; preserve metadata conflicts and process-observation semantics for reusable analytics. |
| P2 — Medium | [[wiki/todo/transformer-five-tuple-connection-port-key]] | Implemented; Windows acceptance deferred | .NET is the sole generator; gateways are metadata, loopback uses hostname context, non-loopback uses `public`, and DBT passthrough qualification passes. Release is a clean new-data cutover with no legacy/mixed-data requirement. |
| P2 — Medium (provisional) | [[wiki/todo/lintap-rpm-amazon-linux-2023]] | Open | Reproduce and classify the current Lintap RPM installation failure on AWS Amazon Linux 2023, then define and qualify the appropriate RPM/build target. |
| P2 — Medium (provisional) | [[wiki/todo/linux-interactive-session-feed]] | Open | Replace the barely acceptable Linux process-start activity proxy with a real interactive session/logon feed, preferring systemd-logind with a PAM fallback. |
| P2 — Medium (provisional) | [[wiki/todo/unify-lintap-runtime-and-etl-configuration]] | Open | Design one canonical operator-facing configuration to replace the split `lintap.env`/`ETLConfig.json` surfaces, with migration and no silent installer overwrite. |
| P3 — Low | [[wiki/todo/daily-compacted-tier]] | Open | Evaluate a verified `compacted2/dayPK` daily roll-up over completed hourly compacted data, with disjoint reader precedence and explicit late-data handling. |
| P3 — Low | [[wiki/todo/dbt-direct-hostname-filter]] | Open | Add case-insensitive filename-based hostname selection to raw-only `make dbt-build-direct`, including source preflight, PIDSTAT coverage, and compacted-input boundaries. |
| P3 — Low | [[wiki/todo/smoke-dashboard-no-list-s3-discovery]] | Open | Evaluate a fixed-key object catalog or other bounded discovery contract so SmokeTests can operate with direct reads but no `s3:ListBucket`; another approved role is the temporary workaround. |
| Untriaged | [[wiki/todo/raw-sensor-upload-time-partition]] | Implemented; endpoint verification pending | S3 now binds UTC upload-time keys with durable unresolved-attempt sidecars and exact-key HEAD validation; live endpoint qualification remains open. |
| Untriaged | [[wiki/todo/listening-socket-capture-and-modeling]] | Open | Investigate process-attributed listening-socket lifecycle capture and a downstream model distinct from peer-oriented connections; priority and platform scope remain open. |
| P1 — High | [[wiki/todo/test-suite-reorganization]] | Promoted | App organization and bounded Linux capture iterations complete; broader cleanup/native Windows remain open. Preserve identities and evidence before merging or archiving cases. |
| P1 — High | [[wiki/todo/periodic-process-refresh-listing]] | Promoted | Linux `live-02` accepts repaired periodic output with null monotonic timing across all Refresh rows; native Windows acceptance remains open. |

## Related

- [[wiki/concept/feature-work-template]] — full feature-work artifact structure.
- [[wiki/concept/llm-assisted-feature-workflow]] — process for promoting an
  intake item into a deep dive.

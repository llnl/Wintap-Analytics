---
title: "Alpha Release — Known Issues"
type: diagnostic
confidence: medium
grounded_by:
  - wiki/work/implement-sensor-fixes-and-cleanup-test-code/alpha-candidate-return.md
  - wiki/work/implement-sensor-fixes-and-cleanup-test-code/ten-operation-consistency.md
  - wiki/work/implement-sensor-fixes-and-cleanup-test-code/unknown-owner-timing-contract-return.md
  - wiki/work/implement-sensor-fixes-and-cleanup-test-code/fd-redirection-network-evidence.md
policy: agent-editable
last_validated: 2026-11-30
repo_scope: cross-repo
implementation_area: data-pipeline
event_domain: cross-domain
audience: mixed
status: reviewed
source_paths: wiki/work/implement-sensor-fixes-and-cleanup-test-code; ../wintap; ../Lintap/packaging
tags: [alpha, release, known-issues, linux]
---

# Alpha release — known issues

**Frozen for alpha release on 2026-11-30.** Scope: the Linux sensor candidate packaged
as `lintap_0.1.0-alpha20261130.1_arm64.deb`, tested on Ubuntu 24.04 arm64. This freeze
retains the current behavior and defers the repairs below. It does not claim that
deployment or full telemetry qualification has completed.

[Exact artifact hashes and source manifest](work/implement-sensor-fixes-and-cleanup-test-code/alpha-candidate-return.md#exact-candidate-artifacts)
identify the tested build; source is milestone `8f25193` **plus the frozen dirty-source
manifest**, not that commit alone.

## Known defects

| Issue | Impact and observed evidence | Details |
| --- | --- | --- |
| **File Writes can be missing or assigned to the wrong path** | Short-lived redirection/FD reuse can resolve against a later descriptor target. Ten repeated operations produced **0/10 correct payload Writes**; five had same-shell pipe-path Writes instead. No reliable workaround is qualified. | [Evidence](work/implement-sensor-fixes-and-cleanup-test-code/fd-redirection-network-evidence.md#file-results), [repair proposal](work/implement-sensor-fixes-and-cleanup-test-code/fd-lifetime-design-direction.md) |
| **Process names can be stale after exec** | Network rows may retain an inherited shell name despite a correct process lifetime hash. One of ten curl operations was labeled `dash`. The metadata race is a source-supported explanation, not a traced branch diagnosis. Do not use the name alone as executable proof. | [Ten-operation results](work/implement-sensor-fixes-and-cleanup-test-code/ten-operation-consistency.md#results--2026-11-30-utc) |
| **Retry pressure can produce unknown ownership** | Initial queue overflow and displacement of an in-flight retry can end attribution early. Eleven earlier file gaps were present under the unknown-owner sentinel. Aggregate refusal counts represent attempts, not unique lost events; the exact refusal path for those rows remains unproven. | [Output audit](work/implement-sensor-fixes-and-cleanup-test-code/failed-output-identity-audit-return.md), [deterministic retry tests](work/implement-sensor-fixes-and-cleanup-test-code/unknown-owner-timing-contract-return.md) |
| **Original mixed-burst workload is not qualified** | Bounded lookup improvements reduce work, but repeated original-load tests have shown attribution/coverage failures and lifecycle delays. Passing spaced operations does not establish sustained burst capacity. | [Engineering report](work/implement-sensor-fixes-and-cleanup-test-code/milestone-engineering-report.md), [verification](work/implement-sensor-fixes-and-cleanup-test-code/verification.md) |

## Collection and analysis limitations

- **File coverage is partial.** Rename and mkdir do not have dedicated hooks in this
  tracer; creation is represented through Open/Write. Unresolved paths can be dropped.
  File Read/Write sizes represent requested entry bytes, not proven successful bytes;
  repeated activity can be aggregated.
  [File coverage details](work/implement-sensor-fixes-and-cleanup-test-code/caldera-graph-coverage-return.md#expected-graph-limitations-not-demonstrated-capture-defects).
- **TCP rows are not packets or transferred-byte totals.** Send/Recv probes are sampled
  and report requested entry lengths. TCP aggregate first/last times use receiveTime,
  not kernel operation time. Eleven observed IPv4 TCP conversations were represented
  in the latest run; this does not qualify all UDP, IPv6, server-side ownership or
  packet/byte completeness. An earlier absent agent Disconnect was observed in the
  later run with a retained tail; the earlier cause remains unresolved.
  [Network semantics](event_type/network-events.md),
  [packet comparison](work/implement-sensor-fixes-and-cleanup-test-code/fd-redirection-network-evidence.md#network-both-observed-tcp-conversations-represented-not-all-activity).
- **Process Start rows are observations, not necessarily distinct births.** Fork,
  exec-entry and successful exec may produce multiple Starts for one lifetime. Analyze
  lifetime hashes and observation sources rather than counting Start rows as processes.
  [Lifecycle interpretation](work/implement-sensor-fixes-and-cleanup-test-code/caldera-graph-coverage-return.md#result--two-completed-cells).
- **Experimental tracing is not qualified for release monitoring.** Compact tracing
  overflowed; the older resolver observer does not measure exact lock occupancy.
  Both remain disabled in the packaged configuration. Use existing summary diagnostics
  with their documented limits.
  [Observer findings](work/implement-sensor-fixes-and-cleanup-test-code/offline-readiness-review.md),
  [alpha observation checklist](work/implement-sensor-fixes-and-cleanup-test-code/alpha-candidate-return.md#bounded-alpha-observation-checklist--existing-diagnostics-only).

## Validation boundaries

- Ubuntu arm64 installation, sensor/pidstat service stop/restart and output readback
  passed on a disposable VM. The latest continuous baseline passed **110/110 checked
  process lifetimes/parent identities** and **10/10 curl conversation checks**, while
  retaining the file and name failures above. Native frozen-source tests: **271/271**;
  Python diagnostic fixtures: **10/10**; analysis quality-contract tests: **22/22**.
- Native Windows, Ubuntu amd64 and RPM/RHEL/Fedora acceptance are not established by
  this candidate. Amazon Linux 2023 has a separate reported RPM installation issue,
  with affected revision and reproduction still unverified.
  [Platform scope](work/implement-sensor-fixes-and-cleanup-test-code/alpha-candidate-return.md#known-limitations-do-not-promote-to-qualification),
  [AL2023 intake](todo/lintap-rpm-amazon-linux-2023.md).
- Long-run resource plateau, full kernel-to-Parquet conservation and original-load
  one-hour target runs remain open. Ten resource samples over 26.5 minutes are not a
  long-duration reliability qualification. Packaged upload adapters are disabled;
  no remote delivery route is qualified by this release evidence.

The live-process fallback assigning an identity from a birth **after** the event time
was corrected in this candidate; it is not an outstanding defect.
[Correction and tests](work/implement-sensor-fixes-and-cleanup-test-code/alpha-candidate-return.md#release-notes-and-source-inventory).

## Release references

- [Latest consistency review](work/implement-sensor-fixes-and-cleanup-test-code/ten-operation-consistency-review.md)
- [Installed-package acceptance](work/implement-sensor-fixes-and-cleanup-test-code/caldera-graph-coverage-return.md)
- [PR preparation draft](work/implement-sensor-fixes-and-cleanup-test-code/alpha-release-pr-draft.md)

---
title: "Review: Ten-Operation Consistency Baseline"
type: diagnostic
confidence: medium
grounded_by:
  - wiki/work/implement-sensor-fixes-and-cleanup-test-code/ten-operation-consistency.md
  - wiki/work/implement-sensor-fixes-and-cleanup-test-code/fd-redirection-network-evidence.md
  - ../wintap/developer_docs/audits/lmb-13-ten-operation-consistency.md
  - ../wintap/wintap/platform/linux/sensor/ebpf/FileOpsSensor.cs
  - ../wintap/wintap/platform/linux/sensor/ebpf/NetworkSensor.cs
  - ../wintap/wintap/core/infrastructure/EventChannel.cs
  - ../wintap/wintap/core/infrastructure/EventOwnerSelection.cs
  - annotations/acme4/caldera/run_validation.py
policy: agent-editable
last_validated: 2026-11-30
repo_scope: cross-repo
implementation_area: data-pipeline
event_domain: cross-domain
audience: mixed
status: reviewed
source_paths: ../wintap/wintap/platform/linux/sensor/ebpf; ../wintap/wintap/core/infrastructure; annotations/acme4/caldera
tags: [review, alpha, consistency, file-events, attribution]
---

# Review disposition

Accept this as a completed baseline and useful consistency evidence, not full
telemetry acceptance. The report appropriately separates execution, identity,
name metadata, tuple presence and requested-byte semantics. No patched behavior
was tested. This review inspected the summary, prior redirection evidence, Wintap
instruction/audit and live source; private trace/pcap/Parquet analyses were not rerun.

## Findings, in priority order

1. **File Write correctness remains the leading repair priority.** Zero of ten
   payload Writes reach the expected path under any owner; five rounds have same-shell
   pipe-path Writes. This is a repeatable failure in an ordinary redirection workload,
   not just a high-burst exact-owner miss. Earlier immediate/held controls reproduced
   the defect with zero attribution refusals. Current source reads event device/inode
   but resolves FD records through bare `(PID, FD)` strings or current procfs, without
   validating that object evidence. Close uses the cached string alone. The callback
   drops unresolved paths. These mechanisms support the diagnosis without proving
   the exact branch of each captured callback.
   <!-- GROUND_TRUTH: ../wintap/wintap/platform/linux/sensor/ebpf/FileOpsSensor.cs §HandleEvent, GetPathFromFd, GetCachedPathFromFd -->
2. **Correct process identity does not ensure correct executable/name metadata.**
   All checked lifetimes/parent identities pass, but round 10 has inherited shell
   names for curl network rows. NetworkSensor initializes ProcessName from producer
   comm; TryPopulateCurrentProcessIdentity can overwrite it with active/exit-cache
   metadata; ResolveOwner accepts populated hash/name without refreshing metadata.
   This is a concrete plausible race, not proof that the captured producer comm was
   curl. Preserve the distinction between task comm and executable identity, including
   truncation, thread naming and deliberate comm changes. Neither blindly trusting
   comm nor replacing every name with the latest durable name is a general fix.
   <!-- GROUND_TRUTH: ../wintap/wintap/platform/linux/sensor/ebpf/NetworkSensor.cs §HandleEvent; ../wintap/wintap/core/infrastructure/EventChannel.cs §TryPopulateCurrentProcessIdentity; ../wintap/wintap/core/infrastructure/EventOwnerSelection.cs §ResolveOwner -->
3. **Attribution pressure remains visible.** 1,556 File capacity refusals despite
   spaced operations deserve follow-up. These are aggregate attempts including
   background/diagnostic traffic, not 1,556 lost operations or an explanation of the
   ten Writes. Zero pending/exhaustion at shutdown does not erase early fallback.
   Prefer per-interval counter deltas versus operation/background timing from existing
   evidence before attributing the pressure to the controlled workload.
4. **Operational evidence is positive but bounded.** Fixed sampled FD count,
   non-monotonic RSS and a 4.26-second complete stop support this 26.5-minute run.
   Ten samples do not establish a long-run resource plateau or exclude short spikes.
   Agent Disconnect is now observed with the retained tail; that does not prove the
   earlier absent Disconnect's cause. Eleven checked tuples do not establish all
   UDP/IPv6 traffic or packet/byte conservation.

## Recommended next work

Stop repeating this unchanged baseline. Prioritize a bounded FD identity design and
deterministic regression against the existing general repair direction: Open, dup,
Write, restore, delayed callback, producer exit and FD reuse. Require both recovered
correct-path Writes when evidence supports them and zero invented pipe/file aliases.
Path validation alone is useful containment, not recovery. An object-keyed cache
must address lifetime/mount/reuse and rename ambiguity, not just device/inode equality.
Explicit unresolved output still needs its representation decision; tactical-fix
authorization does not silently approve a schema redesign.

Investigate metadata independently with deterministic successful-exec and pre/post-exec
event interleavings under one lifetime hash, including delayed callback and Stop.
Establish name provenance and intended semantics before selecting a tactical change.
Retest a corrected artifact with the same controlled template and separate hashes;
retain baseline/private evidence. This review does not launch another worker/capture.

## Evidence handoff improvements

- Record the exact ten-round launcher and private analysis commands/artifact manifest
  reference. The cited `run_validation.py start` creates Discovery plus File/network
  operations; it does not itself implement this selected single-operation ten-round
  scheduler. Its command templates are grounded, but the campaign needs its own
  reproducibility reference. This is a documentation gap, not proof of incorrect runs.
- Clearly label 22/22 quality-contract tests as analysis regression checks, distinct
  from native collector tests and live telemetry correctness.
- Keep the handoff current: disposable package/systemd acceptance was subsequently
  completed; the earlier pending-install and extracted-payload failure remain history.

## Alpha implications

This candidate can support alpha investigation with explicitly known limitations;
these findings do not support calling file Write coverage or executable metadata
reliable. Process lifetime/parent and sampled TCP conversation analysis have stronger
evidence for this workload. Release notes should put redirected Write loss/wrong paths
and occasional stale names prominently, alongside unresolved retry pressure and burst
qualification. Further deployment is the human's decision, not a result of this review.

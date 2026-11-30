---
title: "Design direction: general Linux file identity lifetime repair"
type: concept
confidence: speculative
grounded_by:
  - ../wintap/wintap/platform/linux/sensor/ebpf/FileOpsSensor.cs
  - ../wintap/wintap/platform/linux/sensor/ebpf/tracers/file_ops_tracer.bpf.c
  - wiki/work/implement-sensor-fixes-and-cleanup-test-code/fd-redirection-network-evidence.md
policy: human-review-required
last_validated: 2026-11-30
repo_scope: wintap
implementation_area: data-pipeline
event_domain: file
audience: mixed
status: draft
source_paths: ../wintap/wintap/platform/linux/sensor/ebpf
tags: [design-direction, fd-lifetime, file-identity, linux, impact-estimate]
---

# General Linux file identity lifetime repair — design only

**Subsequent authorization:** human requested ten spaced CALDERA operations and
explicitly authorized tactical Lintap fixes plus retests if evidence warrants them.
General architecture/schema proposal still requires review; narrow source fixes are
no longer categorically unauthorized. Preserve baseline and label patched tests.

<!-- REVIEW NEEDED: human requested design direction and rough impact; implementation and schema changes remain unapproved. -->

Human direction: investigate general behavior, not CALDERA special-casing, and provide
a SWAG at impact if successful. Evidence:
[[wiki/work/implement-sensor-fixes-and-cleanup-test-code/fd-redirection-network-evidence]].
Repair owner is `../wintap`; this repository hosts design/evidence. No source change or
new feature folder is authorized by this direction.

## Desired invariant

**A file observation belongs to the file object observed at operation time, not
whatever a numerical FD happens to reference when userspace handles it.**

Validate any resolved path against captured file identity. Never silently label a
regular-file Write with a restored pipe or another reused file. If identity survives
but a trustworthy path does not, retain explicit unresolved evidence rather than
dropping it or inventing a path. This last requirement needs a reviewed downstream
representation: current callback drops no-path events and existing file analytics
expect paths; no sentinel/schema choice is assumed approved.
<!-- GROUND_TRUTH: ../wintap/wintap/platform/linux/sensor/ebpf/FileOpsSensor.cs §HandleEvent, GetPathFromFd -->

## Recommended direction

1. **Retain/consume operation-time identity.** Current FD records already include
   device/inode. Evaluate adding mount context and an object-lifetime discriminator
   where needed. Device/inode alone is not universally unique across mounts or inode
   reuse; raw kernel pointers must not become durable public IDs.
2. **Resolve through bounded object evidence, not bare FD cache.** Successful Open
   observations already carry path/object evidence. An identity-keyed bounded cache
   can recover the known file path when stdout is duplicated onto a different FD or
   the original FD closes. Keep PID/FD as hints, not identity. Qualify lookup ordering
   and eviction across delayed callbacks, exit and reuse.
3. **Validate live fallback.** A cached/current procfs target is usable only if it
   matches the event's object/context. Mismatch must yield an explicit reason, never
   a pipe/file alias. Validation alone prevents false paths but does not recover lost
   observations; do not call that a complete fix.
4. **Preserve unresolved observations deliberately.** Review identity-only evidence
   transport/storage and analytics handling, including unknown path versus true path.
   Prefer an additive representation after schema review. Do not turn a synthetic
   placeholder into a filesystem path or bypass existing self-feedback filters.
5. **Bound state and disclose ambiguity.** Cap/age object/path evidence, define mount/
   inode/PID reuse behavior, distinguish historic open path from operation-time path
   after rename. This repair does not automatically introduce Rename or directory
   events, which are separate capability decisions.

Dup/dup2/dup3/fcntl tracking may improve FD hints but is **not the primary correctness
contract**: it can miss inherited FDs, dropped Open evidence, producer exit, rename or
delayed event ordering. Kernel-side path/object capture is an alternative if safe
userspace evidence cannot meet the invariant; assess verifier/helper availability,
CO-RE/fallback compatibility and event-size overhead before choosing it.
<!-- SPECULATIVE: proposed identity cache, lifetime discriminator, unresolved representation and kernel path option are not implemented or accepted. -->

## Bounded implementation sequencing for later approval

- First reproduce deterministic Open→dup→Write→restore→callback and FD-reuse cases
  with simulated evidence, plus successful write then exit before callback.
- Establish a narrow regular-file Write solution using valid Open object evidence;
  include stale cache, failed procfs lookup and explicit mismatch behavior.
- Extend the same invariant to Read, Close and mmap-derived Read only after qualifying
  their existing semantics and records. Close currently relies on cached path alone.
- Add inheritance, concurrent FD replacement, rename/unlink, inode/PID reuse, alternate
  mount namespaces, callback reordering and tracepoint-fallback cases.
- Re-run immediate/held controls and untraced CALDERA; compare producer acceptance,
  unresolved counts, attribution and finalized output. Keep syscall-entry requested
  bytes distinct from successful bytes.
- Pressure/soak qualification must verify cache bounds, latency, ring/queue drops and
  downstream unresolved handling. Do not freeze a new alpha on six functional cases.

## SWAG at impact if successful

These are conditional engineering estimates, not measured fleet-wide improvements.

| Area | Expected impact | Confidence / bound |
|---|---|---|
| Reproducer Write coverage | Target **0/6 → 6/6** correct immediate-case Writes, without two-second hold | High confidence in opportunity; implementation result unmeasured |
| Wrong-path attribution | Eliminate regular-file-to-restored-pipe alias in the reproduced case | High confidence in need; broader FD reuse must be tested |
| Bounded CALDERA graph | Restore the missing file Write edge; existing process and TCP tuple coverage should stay unchanged | High expected local benefit; not whole-graph completeness |
| Shell/scripts/build/package activity | Potentially substantial recovery for short-lived redirections, duplicated/inherited FDs and rapid exit | Medium confidence in affected behavior, **no defensible global percentage** |
| Long-lived stable-FD workloads | Likely little coverage uplift; primarily stronger correctness checks | Low-to-medium, workload-dependent |
| Resource cost | Bounded object-cache memory plus identity validation; may reduce repeated procfs fallbacks, may add lookup/stat cost | Unknown until benchmarked; no performance win promised |
| Network | **No expected direct gain** in sampled connection increments, bytes or missing close observation | Separate sensor/semantics work |

A more general fix could recover legitimate file activity beyond this test; however
the high-trace-load cell cannot estimate population loss, and the hold control delays
both restore and exit. Report successful recovery and unresolved evidence separately.
Zero wrong-path output achieved by dropping everything is not success.

**Effort SWAG (one engineer, existing test harness):** 1–2 working days for bounded
design/representation decisions and deterministic regression; 2–4 for a Linux
prototype/live validation; 2–4 for lifetime/reuse/fallback and pressure qualification.
Total approximately **5–10 engineering days**, excluding review queues or unexpected
schema/kernel compatibility changes. Unresolved storage/schema or kernel-side capture
could expand scope materially. This is planning guidance, not an authorized schedule.

## Acceptance and decision gate

CALDERA server/Sandcat live source is available on the disposable server VM under
`/opt/caldera` (Sandcat `plugins/sandcat/gocat/`). Use it to ground workload execution
and transport/shutdown expectations if needed; verify plugin/build revision and cite
in place, not as a copied source. Runtime traces remain the actual-behavior oracle.

- Every supported controlled successful Write is either correctly attributed to its
  operation-time file evidence or retained explicitly unresolved; quantify both.
- Immediate restoration cases recover correct path when valid Open evidence exists;
  no pipe aliases, silent no-path drops or identity/PID-reuse regressions.
- Cache limits, performance and fallback object compatibility verified; existing
  filters, aggregation and file field semantics preserved or explicitly reviewed.
- Obtain human approval for implementation scope and unresolved-data representation
  before editing sensor/schema. Track intake:
  [[wiki/todo/linux-file-fd-redirection-path-lifetime]].

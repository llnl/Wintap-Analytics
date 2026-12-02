---
title: "To-Do: Linux file FD redirection and path lifetime"
type: diagnostic
confidence: high
grounded_by:
  - ../wintap/wintap/platform/linux/sensor/ebpf/FileOpsSensor.cs
  - ../wintap/wintap/platform/linux/sensor/ebpf/tracers/file_ops_tracer.bpf.c
  - wiki/work/implement-sensor-fixes-and-cleanup-test-code/fd-redirection-network-evidence.md
policy: agent-editable
last_validated: 2026-11-30
repo_scope: wintap
implementation_area: data-pipeline
event_domain: file
audience: mixed
status: draft
source_paths: ../wintap/wintap/platform/linux/sensor/ebpf
tags: [todo, linux, file-events, fd-path, missing-telemetry, priority]
---

# Linux file FD redirection and path lifetime

**Priority:** P1 — High: silent supported Write loss or false target.
**State:** Open; evidence investigation complete. Subsequent human authorization
permits tactical source fixes/retests; general architecture/schema repair still needs review.
**Likely next step:** Design general operation-time file identity/path handling and
deterministic FD redirection/reuse/exit tests; not a shell-specific workaround.

## Evidence

Continuous ten-operation baseline:
[[wiki/work/implement-sensor-fixes-and-cleanup-test-code/ten-operation-consistency]]:
0/10 correct payload Writes, five same-shell pipe Writes, all expected command
lifecycles/parent identities and curl conversations represented. Aggregate File
capacity refusals occur in this series; earlier zero-refusal held-FD control still
isolates lifetime sensitivity. No tactical patch selected/performed.

[[wiki/work/implement-sensor-fixes-and-cleanup-test-code/fd-redirection-network-evidence]]:
successful annotated payload Write followed by stdout restore; same-shell/same-size
Write appears at restored pipe. Lower-load immediate restore 0/6 correct Writes,
two-second hold 6/6, all syscall Writes successful, captured shell lifecycles and zero
attribution-capacity refusals. Source resolves FD using cached/current path without
dup tracking or emitted-inode validation.

## Open questions

Human requested general design direction and rough impact, not source changes:
[[wiki/work/implement-sensor-fixes-and-cleanup-test-code/fd-lifetime-design-direction]].
Recommended operation-time identity/validated path/unresolved retention; conditional
reproducer target 0/6→6/6 and rough 5–10 engineering-day effort, no global percentage.

How to preserve inode/device/mount/path semantics with bounded state and safe inode/
PID reuse? Which failures are cache stale paths, live-FD fallback or producer exit?
The hold postpones both restore and exit. Dup tracking alone may not cover inheritance,
rename, descriptor reuse, deleted files, relative paths or callback-time races.

## Completion criteria

Supported successful Writes survive immediate redirect/restore/exit with correct
identity/path or explicit unresolved evidence, never an unrelated pipe target.
Deterministic and repeated live cases cover lifetime/reuse boundaries; other filter,
aggregation and platform contracts preserved, resource bounds reviewed.

## Disposition

Intake itself is **not implementation authorization**. Separate subsequent human
direction permits tactical fixes/retests; no particular general repair is approved.
Preserve captures and counter limitations; do not
promote trace-load-confounded outcomes as a per-event causal oracle.

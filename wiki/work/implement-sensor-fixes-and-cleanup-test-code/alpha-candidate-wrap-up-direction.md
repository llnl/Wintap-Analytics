---
title: "Direction: Alpha Candidate Wrap-Up"
type: concept
confidence: medium
grounded_by:
  - wiki/work/implement-sensor-fixes-and-cleanup-test-code/unknown-owner-timing-contract-return.md
  - ../wintap/wintap/core/infrastructure/ProcessResolver.cs
  - wiki/work/implement-sensor-fixes-and-cleanup-test-code/verification.md
policy: agent-editable
last_validated: 2026-11-29
repo_scope: cross-repo
implementation_area: data-pipeline
event_domain: cross-domain
audience: developer
status: draft
source_paths: ../wintap/wintap/core/infrastructure; ../wintap/tests; wiki/work/implement-sensor-fixes-and-cleanup-test-code
tags: [feature-work, alpha, release-candidate, attribution]
---

# Alpha candidate wrap-up

## Human direction and finish line

The human agreed to wrap today's work as an alpha candidate with known attribution
limitations and asked that the implementor receive the next task. Their next step
is release to real alpha systems; this assignment prepares that release and verifies
on disposable targets. Return a reviewable candidate and release evidence.

Accept the deterministic contract return as evidence of possible first-admission
and re-admission fallback paths, not attribution of the captured failures. Retain
the parent-attribution and bounded lookup milestones. Defer the admission-lease
repair, broad tracing and further burst investigation to follow-up work.

## 1. Narrow live-fallback correctness correction

Prepare the Wintap instruction before implementation. Review `GetPidHash` callers,
timestamp units/UTC conversion and live-start clock precision. Implement a small
guard preventing a current live process identity from being assigned when its birth
is later than the event/reference time. Preserve historical durable/cache lookup
precedence and existing eligible live fallback. Do not publish a synthetic durable
process row or broaden the change into queue or resolver architecture.

Use the actual production fallback path for focused regression coverage: predating
birth rejected; compatible birth/event accepted; valid historical lifetime takes
precedence despite PID reuse; unavailable live start remains unresolved. Exercise
the boundary using the collector's timestamp representation rather than assuming
unrelated clock APIs agree. Check affected shared-platform behavior and run the
relevant native suite. If precision or caller semantics prevent a narrow defensible
fix, return the specific blocker and explicit alpha limitation instead of expanding
scope. Keep the original sentinel-output finding separate from this correctness bug.

## 2. Freeze and verify the candidate

- Inventory the source diff against the retained milestone. Identify retained fixes,
  test/readback additions and experimental diagnostics, including the fallback helper
  extraction. Preserve unrelated work; do not blindly reset the working tree.
- Build with exact source description and artifact/package hashes. If uncommitted,
  retain a reproducible private diff/source manifest; a commit hash alone does not
  identify dirty-tree artifacts. Do not claim this is a committed release.
- Verify full/compact tracing and flawed resolver observer remain disabled in shipped
  configuration. Keep existing useful summary diagnostics; defer the proposed
  terminal-fallback recorder.
- On an existing disposable target matching the intended Linux alpha package, perform
  package checks and install, collect, stop/restart and output readback. Confirm
  process/file/network output, configuration and historical telemetry preservation,
  clean shutdown, and candidate identity actually executed. Use isolated build/data
  roots and disposable service installation; do not replace real alpha services.
- Record OS/architecture coverage and untested targets. If prerequisites are missing,
  finish independent work and report the exact remaining acceptance step. Windows
  release requires native Windows acceptance; cross-build is compile evidence only.

## 3. Release handoff and alpha observation plan

Provide concise release notes: retained improvements; eleven investigated file gaps
were unknown-owner delivery; TCP correspondence remains ambiguous; queue overflow/
re-admission displacement remain; original burst qualification is open. State the
live-fallback correction's actual result.

Provide package/configuration restoration instructions using existing packaging
procedures and preserving historical data. Identify package/uploader prerequisites
relevant to the selected delivery route; do not imply all routes were exercised or
upload to an unselected endpoint.

Prepare an alpha checklist using existing counters: build/config/boot/interval,
retry admissions/refusals/exhaustion and available depth/shutdown summaries, unknown
identity rates by stream, lifecycle activity, available latency metrics, CPU/RSS and
output volume. Label unavailable metrics explicitly. Include an optional short
controlled workload with independent birth and TCP endpoint evidence. Keep raw host,
account and endpoint identifiers private; persist sanitized summaries in the wiki.

Terminal-only fallback receipts are a later scoped enhancement, not available
functionality. Ordinary alpha traffic measures frequency, not independently proven
completeness. Original-load one-hour captures remain feature-completion gates separate
from this alpha candidate.

## Return and boundaries

Aim for a useful end-of-day wrap-up, approximately 60–90 minutes initially, with
beneficial extension allowed. Return correction/diff summary, exact artifacts,
commands/results, package smoke outcome, known limitations and remaining human release
steps. Update verification, implementation checklist, engineering report and canonical
semantics where affected, following review policies. Reconcile stale active headings
so the release state is unambiguous.

No automatic commit, push or deployment to real alpha systems is requested. Stop at
the candidate handoff; do not start another investigation cycle. The human will take
the release step after reviewing the return.

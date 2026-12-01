---
title: "To-Do: Handle forbidden S3 upload-binding checks"
type: diagnostic
confidence: high
grounded_by:
  - ../wintap/wintap/core/etl/load/adapters/S3Adapter.cs
  - ../wintap/wintap/core/etl/load/adapters/base/S3UploadAttemptBinding.cs
  - wiki/workflow/s3-upload-troubleshooting.md
policy: agent-editable
last_validated: 2026-12-01
repo_scope: wintap
implementation_area: data-pipeline
event_domain: none
audience: mixed
status: draft
source_paths: ../wintap/wintap/core/etl/load/adapters/S3Adapter.cs; ../wintap/wintap/core/etl/load/adapters/base/S3UploadAttemptBinding.cs
tags: [todo, s3, upload, authorization, retry, wintap]
---

# To-Do: Handle forbidden S3 upload-binding checks

**Priority:** P1 — High. A stale durable upload binding can leave queued files
unable to progress after destination configuration changes, while the current
diagnostic does not clearly distinguish authorization failure from an unknown
object state.
**State:** Open; behavior and operator recovery documented, source change not
authorized by this intake.
**Evidence:** An operator reported that after correcting an S3 prefix, new files
uploaded but older queued files continued targeting the prior key. Their metadata
HEAD requests returned 403; the uploader treated the result as unknown and retried
the exact key, whose PUT was explicitly denied by bucket policy. The operator
confirmed the host's role had never been authorized to write to the incorrect
prefix, so those particular attempts could not have succeeded. No identifying log
values or object paths are retained here.
**Likely next step:** Review the upload-attempt state machine and design an explicit,
safe authorization-failure/operator recovery path. Do not equate 403 with 404 or
automatically rebind where an earlier PUT may have succeeded.

## Finding

When an existing `.s3upload.json` binding is present, `S3Adapter` performs a HEAD
against its exact recorded key. A confirmed 404 permits rebinding to the current
configured key; an inconclusive result retains the old binding and retries that
exact key. A forbidden HEAD is currently classified as inconclusive. Therefore a
403 can be followed by repeated PUT attempts to a stale or policy-denied key,
without taking advantage of corrected destination configuration. This conservative
behavior avoids duplicate publication when the prior PUT may have succeeded but
could not be confirmed.
<!-- GROUND_TRUTH: ../wintap/wintap/core/etl/load/adapters/S3Adapter.cs §getOrCreateUploadBinding/§inspectExistingBinding; ../wintap/wintap/core/etl/load/adapters/base/S3UploadAttemptBinding.cs §S3UploadAttemptPolicy -->

## Open questions

- Which S3 errors can be reliably identified as authorization failures across the
  supported AWS and S3-compatible endpoints?
- What operator evidence is sufficient to prove that the old PUT could not have
  succeeded, and should recovery be an explicit command, a configuration/version
  transition, or a documented sidecar-clearing procedure?
- How should logs distinguish forbidden HEAD, forbidden PUT, missing object,
  mismatched object, and transient/inconclusive service errors without leaking
  credentials or sensitive object identifiers?
- Should repeated authorization failures be rate-limited or surfaced as a terminal
  actionable state rather than retried every upload cycle?

## Completion criteria

- Tests cover 403/AccessDenied during HEAD and PUT, confirmed 404, inconclusive
  errors, matching prior uploads, and mismatched existing objects.
- The uploader never treats a 403 as proof of absence and never silently risks a
  duplicate by rebinding an ambiguous attempt.
- A supported, explicit recovery path exists for a human-confirmed never-uploaded
  file after destination configuration is corrected; source parquet remains intact.
- Operator-facing diagnostics explain the blocked state and point to the approved
  recovery procedure.

## Disposition

This intake records a correctness and operability defect; it is not implementation
authorization. See [[wiki/workflow/s3-upload-troubleshooting]] for current safe
triage guidance. The already-confirmed incident-specific recovery was to stop the
uploader, remove only stale sidecars after confirming prior PUTs could not have
succeeded, and retry the retained local parquet files with corrected configuration.

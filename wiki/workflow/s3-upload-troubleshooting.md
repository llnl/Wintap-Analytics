---
title: "S3 upload troubleshooting"
type: workflow
confidence: high
grounded_by:
  - ../wintap/wintap/core/etl/load/adapters/S3Adapter.cs
  - ../wintap/wintap/core/etl/load/adapters/base/S3UploadAttemptBinding.cs
  - ../wintap/wintap/core/etl/load/CacheManager.cs
  - wiki/todo/s3-upload-binding-forbidden.md
policy: agent-editable
last_validated: 2026-12-01
repo_scope: cross-repo
implementation_area: data-pipeline
event_domain: none
audience: developer
status: draft
source_paths: ../wintap/wintap/core/etl/load/adapters; ../wintap/wintap/core/etl/load/CacheManager.cs
tags: [operator-guide, troubleshooting, s3, upload, sidecar, wintap, lintap]
---

# S3 upload troubleshooting

This guide covers queued raw-sensor files uploaded by the shared Wintap/Lintap
S3 adapter. Keep the local parquet files while diagnosing delivery failures.
`<file>.s3upload.json` is durable retry state: it binds a source file to an exact
S3 object key and upload identity, and is intentionally retained across process
restart. It is removed after successful local file deletion, not merely because
configuration changed.
<!-- GROUND_TRUTH: ../wintap/wintap/core/etl/load/adapters/base/S3UploadAttemptBinding.cs; ../wintap/wintap/core/etl/load/CacheManager.cs §clearRawSensor -->

## Symptom: corrected prefix works for new files, but older files keep failing

Typical log sequence:

- Existing binding validation reports `Forbidden` / HTTP 403.
- The adapter says it is retrying the exact key recorded in the binding.
- PUT to that old key fails with `AccessDenied` or an explicit resource-policy deny.

The binding is why changing configuration alone does not move already-pending
files: retries continue using the recorded key. In the current implementation,
HEAD 403 is treated as an unknown result, not as an absent object. This is
deliberate: a permission failure cannot establish whether an earlier PUT succeeded.
The adapter only rebinds automatically after an authoritative 404. See
[[wiki/todo/s3-upload-binding-forbidden]] for the behavior gap and proposed work.
<!-- GROUND_TRUTH: ../wintap/wintap/core/etl/load/adapters/S3Adapter.cs §getOrCreateUploadBinding/§inspectExistingBinding -->

## Safe triage and recovery

1. **Confirm the destination configuration.** Check the effective bucket and
   prefix used by the running service, and verify new-file delivery there.
2. **Stop or quiesce the uploader before touching sidecars.** This avoids a race
   between operator recovery and an upload attempt.
3. **Identify the exact queued parquet files and their adjacent sidecars.** Preview
   the intended sidecar set before deleting anything. Do not remove the parquet
   files as part of this recovery.
4. **Determine whether a prior PUT could have succeeded.** A 403 from HEAD does
   not prove the object is absent. Use an identity or administrative check with
   sufficient access, or other authoritative evidence. If the result is unknown,
   retain the sidecar and resolve access or obtain a reviewed recovery decision.
5. **Only when prior publication is known not to have succeeded**, clear the
   affected file's sidecar while the uploader is stopped. On retry, the adapter
   creates a fresh binding from the corrected configuration. Keep the parquet file
   in the local queue until delivery is confirmed.
6. **If the old object exists or prior success is possible**, do not clear the
   binding as a routine fix. Decide whether the object should remain at the old
   location or be deliberately copied/migrated, and avoid accidental duplicate
   publication.
7. Resume the uploader and verify that the affected files are delivered to the
   intended destination before treating recovery as complete.

For a confirmed case where the host's role never had permission to PUT to the
incorrect prefix, the operator established that those attempts could not have
succeeded. With the uploader stopped, removing only the corresponding stale
sidecars while retaining the parquet files is an appropriate recovery. Do not
generalize that conclusion to other incidents without equivalent evidence.

## Other interpretations

| Observation | Interpretation / action |
| --- | --- |
| HEAD returns 404 | The adapter can clear the old binding and bind the current key automatically. |
| HEAD returns 403 / Forbidden | Object existence is unknown; the current adapter retries the exact bound key. Check permissions and follow the cautious recovery above. |
| HEAD fails transiently or is otherwise inconclusive | Keep the binding; the adapter retries the exact key to avoid duplicate publication. |
| Existing object has a different/missing upload identity or does not match | The adapter rejects the binding. Do not delete state or overwrite the object without investigating ownership and content. |
| PUT is explicitly denied | Correct authorization or destination configuration. Existing sidecars still pin retries to their keys; use the safe recovery procedure only if prior success is ruled out. |

## Operational cautions

- Never treat 403 as equivalent to 404.
- Avoid bulk sidecar deletion unless every matching file is in scope and prior
  publication safety has been established for all of them.
- Do not hand-edit JSON sidecars; the object key, upload identity, source length,
  modification time, and attempt time form one validated binding.
- Preserve local parquet until the new delivery is confirmed. Startup deliberately
  retains finalized raw-sensor files as a store-and-forward queue.
- Keep copied log examples sanitized: omit host/account identifiers, credentials,
  and private object paths.

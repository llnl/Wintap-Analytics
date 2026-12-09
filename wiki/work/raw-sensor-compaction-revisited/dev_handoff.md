---
title: "Handoff: Raw Sensor Compaction"
type: concept
confidence: medium
grounded_by:
  - wiki/tool/raw-sensor-compaction.md
  - wiki/work/raw-sensor-compaction-revisited/verification.md
  - ../Wintap-PyUtil/extras/raw-sensor-compact/README.md
policy: agent-editable
last_validated: 2026-12-09
repo_scope: cross-repo
implementation_area: data-pipeline
event_domain: cross-domain
audience: developer
status: draft
source_paths: extras/raw-sensor-compact; wiki/work/raw-sensor-compaction-revisited
tags: [feature-work, handoff, compaction, operations]
---

# Current handoff

## Completed operation

- Source pin: `8e8bcfaf0e413288cf268ae9cd2b272c9829f2e0`, branch
  `feature/raw-sensor-compaction-revisited` in Wintap-PyUtil.
- Latest manual cutoff: `2026-12-09T15:00:00Z`, exclusive.
- The human completed the ten newly closed hours in 10m55s; the prior v7 baseline
  comprises 322 verified hours. Latest aggregate verification is recorded in verification.
- Resource profile: four workers, two SQL threads and 2 GB memory/spill each;
  128-MiB target. Explicit default credentials; no STS preflight or role assumption.
- EC2 remains human-operated. Do not update its checkout or published bundle mid-run.
- Operational configuration/results stay outside Git and in S3. Preserve v6 inventory
  and shared receipts; source upload-time historical immutability is a human guarantee.

## Immediate next steps

The tactical manual launcher passed 101 local tests and human EC2 setup, then
completed the new round without compactor changes. Use the published test-only fix
alongside the bundle; the template-cutoff assertion was corrected. The launcher
trusts the exact v7 baseline, not arbitrary subsequent inventories: it does not yet
support chaining from this 332-hour attempt. Do not infer unrestricted recurring
continuation support. Preserve the prepared configs, inventories and shared receipts.

1. Final censuses, receipts and batch markers are durably retained in S3.
2. Confirm configuration dependencies and required evidence before proposing exact
   obsolete local launcher/spill cleanup. Do not delete raw or certified output.
3. Integrate accepted documentation/test cleanup separately if requested. No deployment
   change, unrelated manifest/DBT cleanup, cron or automatic recovery is implied.

## Invariants

Retain raw; fixed ordered family schemas and UTC hours; preserve supported values,
NULLs and duplicates; no aggregation, enrichment, entity cache, coordinator or
recursive compaction. One writer per output hour/family. Existing output is neither
overwritten nor certified without a matching receipt. Request retries are bounded;
whole COPY is not replayed. Schema changes and broader sibling-repo work require
separate authorization.

## Read first

- [[wiki/tool/raw-sensor-compaction]] — durable writer/reader semantics.
- [[wiki/work/raw-sensor-compaction-revisited/verification]] — accepted scope and audits.
- [[wiki/work/raw-sensor-compaction-revisited/family-catalog-v1]] and
  [[wiki/work/raw-sensor-compaction-revisited/schema-contract]] — schema authority.
- [[wiki/work/raw-sensor-compaction-revisited/retrospective]] — next-round improvements.

For code work: use isolated, scoped patches; preserve unrelated changes; test exact
release artifacts on Linux; submit one review return with diff, results and hashes.
Do not infer a permission gate from superseded planning prompts.

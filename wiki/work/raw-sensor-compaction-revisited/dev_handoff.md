---
title: "Handoff: Raw Sensor Compaction"
type: concept
confidence: medium
grounded_by:
  - wiki/tool/raw-sensor-compaction.md
  - wiki/work/raw-sensor-compaction-revisited/verification.md
  - ../Wintap-PyUtil/extras/raw-sensor-compact/README.md
policy: agent-editable
last_validated: 2026-12-10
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
- EC2 remains human-operated. Do not update its checkout mid-run.
- Operational configuration/results stay outside Git and in S3. Preserve v6 inventory
  and shared receipts; source upload-time historical immutability is a human guarantee.

## Immediate next steps

**Checkpoint successor:** finish the currently running legacy round and its old
verification before updating the EC2 checkout. New default commands find canonical
S3 state without WORK/PREVIOUS; explicit `--workdir` preserves the legacy workflow.
Then run Linux tests and `migrate --from-workdir /path/to/completed/round
--workers-stopped` once. Subsequent `prepare --latest-complete`, `run`, `status`,
`verify` use immediate checkpoints and new-hour-only checks. See
[[wiki/work/raw-sensor-compaction-revisited/checkpoint-design]] and PyUtil README.
Do not run legacy and checkpoint launchers together; legacy does not honor the
new claim. Explicit resume/release requires all old workers actually stopped.

December 10 authorization supersedes bundle execution. Use the committed PyUtil
source tree, with `uv run --locked raw-sensor-catchup` from
`extras/raw-sensor-compact/`; see its README for the short runbook. No interpreter
export, bundle install or external review script is needed.
Source integration commit: `d210450d961fa91e3a63dad038947a1b9eb56a95`.

1. Update the source checkout only between rounds; run Linux local tests before
   remote inventory. Preparation requires the approved branch and clean tracked
   HEAD, freezes that commit and the cutoff, and creates a fresh external workdir.
2. First continuation: retain the completed 332-hour workdir and its exact old
   prepared config. Later rounds read `config.json` from the preceding workdir.
3. Review separate `prepare`, `inventory`, `run`, `status` and `verify` summaries.
   Repeat bounded runs manually; never infer completion from a batch alone.
4. Preserve `final-verification.json` for the next continuation. Inventory authenticates
   manifest chains and prior receipts/output before discovering only new raw hours.
5. Source-tree Linux qualification and a real successive round remain acceptance
   gates. The earlier external candidate passed 106 parent tests and the actual
   332-hour baseline census; this is not proof of a new source-tree EC2 run.

No merges, cleanup, scheduling, automatic recovery or unrelated manifest/DBT changes
are authorized. Preserve old configuration/evidence dependencies and all raw/certified
output; historical source immutability remains a human guarantee.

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

---
title: "Caldera operation report workflow"
type: tool
confidence: high
grounded_by:
  - ../Wintap-Analytics/annotations/acme4/caldera/run_validation.py
  - ../Wintap-Analytics/annotations/acme4/caldera/caldera_report_common.py
  - ../Wintap-Analytics/annotations/acme4/caldera/load_data.py
  - ../Wintap-Analytics/annotations/acme4/caldera/convert_caldera.py
  - ../Wintap-Analytics/annotations/acme4/caldera/caldera_explorer.py
  - ../Wintap-Analytics/annotations/acme4/caldera/test_caldera_reports.py
policy: agent-editable
last_validated: 2026-11-28
repo_scope: Wintap-Analytics
implementation_area: analytics
event_domain: cross-domain
audience: mixed
status: reviewed
source_paths: annotations/acme4/caldera
tags: [caldera, annotations, duckdb, testing, research-workflows]
---

# Caldera operation report workflow

Wintap-Analytics owns the report runner, normalization, DuckDB loader and Streamlit
explorer under `annotations/acme4/caldera/`. These are operation-report tools, not
telemetry collection or proof of process/file/network coverage.

## Current workflow

`run_validation.py start` requires one trusted Linux agent in a dedicated group,
creates two bounded operations, and records a manifest. Commands perform discovery,
unique HOME-directory file creation/read/hash/rename/delete, an HTTP request to the
supplied Caldera server, and child-process execution. The API key is environment-only.
Agent installation and Lintap startup are outside the runner. Sleep is changed to
2–3 seconds for the dedicated agent; the runner is intended for disposable lab use.

`fetch` downloads `POST /api/v2/operations/{id}/report` with
`enable_agent_output: true`, saves metadata separately, and verifies finished state,
expected step count, status zero, exit code zero and output markers. Failed or
unfinished reports remain available and the command fails explicitly.
<!-- GROUND_TRUTH: ../Wintap-Analytics/annotations/acme4/caldera/run_validation.py -->

Operation steps are authoritative for scope. Supporting agent links are joined by
PAW and link ID, never concatenated wholesale into the timeline. Agent history can
include unrelated earlier operations. An explicit empty steps collection is not a
fallback to agent history. `plaintext_command` is not heuristically base64-decoded.
The current server's `run` timestamp denotes completion, not process start; report
output line breaks are stripped by the deployed server. Preserve source reports and
interpret delegation, completion and agent times separately.
<!-- GROUND_TRUTH: ../Wintap-Analytics/annotations/acme4/caldera/caldera_report_common.py; ../Wintap-Analytics/annotations/acme4/caldera/convert_caldera.py -->

The loader normalizes dynamic PAW keys without mutating source JSON, excludes
manifests/metadata, replaces `rpt.raw_report` and its descendants, and exports its
actual dlt schema. No import-time load or swallowed failure remains. The explorer
opens read-only, defaults to `rpt`, supports explicit environment paths, validates
schema table availability, quotes identifiers, and invalidates descendant selections.
The two older renderer entry points now delegate to the same scoped converter.
<!-- GROUND_TRUTH: ../Wintap-Analytics/annotations/acme4/caldera/load_data.py; ../Wintap-Analytics/annotations/acme4/caldera/caldera_explorer.py; ../Wintap-Analytics/annotations/acme4/caldera/gen_reports.py; ../Wintap-Analytics/annotations/acme4/caldera/generate_markdown.py -->

## Live validation — 2026-11-28

Later sensor-backed round:
[[wiki/work/implement-sensor-fixes-and-cleanup-test-code/caldera-graph-coverage-return]].
Two five-step operations suites under isolated/installed alpha show all 18 expected
process lifecycles and TGID parent edges; installed expected file Write absent, with
same-size wrong pipe-path row. Existing SmokeTests per-path validation exposes the gap.
Report-only results below remain historical and are not themselves coverage evidence.

- Dedicated ARM64 Sandcat launched unprivileged on the disposable target.
- Initial encoded-command experiment was invalid: commands must be plaintext at
  ability creation. A later multiline command failed because shell lines were
  collapsed; explicit separators fixed it. Failed captures retained privately.
- Final discovery operation: two successful steps. Final file/network/child
  operation: three successful steps. Finished reports independently checked for
  status, exit code and expected output markers, not just finished state.
- Downloaded JSON reports, metadata and manifests retained privately. Two final
  reports loaded/reloaded into DuckDB with five successful operation steps and no
  failed load jobs. Nullable unused ability fields produced dlt inference warnings;
  they are not evidence of failed steps or required materialized columns.
- Both reports rendered to Markdown/PNG. Streamlit AppTest exercised startup,
  selected root/bundle filtering through to steps, and missing-file setup guidance;
  no app exceptions/errors. This is headless interaction, not a desktop-browser test.
- Six source regression tests pass: five normalization contracts plus synthetic
  DuckDB load/readback and explorer hierarchy/missing-file interaction.
- Test agent stopped after report retrieval. Lintap was never started for these
  operations. Thus **no Lintap telemetry coverage is claimed**; rerun under the
  finished collector for independent event-time/lifetime and file/network correlation.

Reproduction commands and explicit output paths are in the source README. Raw
reports contain private identifiers and remain outside committed wiki content.
[[wiki/tool/streamlit-app-review]] supplies broader historical tool-review context.

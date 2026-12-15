# ACME4 Caldera Notes

This directory contains small utilities and notes for working with Caldera operation reports for ACME4. Consider this an initial proof of concept for leveraging Caldera Operation JSON Reports.

## Layout

- `load_data.py`: load Caldera `*.json` reports into DuckDB via `dlt`.
- `caldera_explorer.py`: Streamlit explorer for the DuckDB tables described by `caldera_report_schema.json`.
- `convert_caldera.py`: JSON report -> Markdown (+ graph image) generator.
- `generate_markdown.py`, `gen_reports.py`: compatibility entry points for the same operation-scoped generator.
- `run_validation.py`: create bounded Linux validation operations and fetch/validate reports through the v2 API.
- `caldera_report_schema.json`: expected table shape when loading into DuckDB.
- `caldera_report_common.py`: shared helpers used by the generators.
- `reports/`: generated markdown reports (and images).

## Running (uv)

From `annotations/acme4/`:

```sh
uv sync
uv run streamlit run caldera/caldera_explorer.py
uv run python caldera/convert_caldera.py /path/to/report.json
uv run python caldera/load_data.py /path/to/caldera/json/dir
```

## Current Caldera workflow

Use a dedicated group containing exactly one trusted Linux Sandcat agent. Download
Sandcat with `file: sandcat.go`, `platform: linux`, and an explicit architecture
header (`arm64` on the test VMs). Agent installation is separate from these tools.
The API key is supplied through `CALDERA_API_KEY`, never a committed file.

```sh
export CALDERA_API_KEY='<red-api-key>'
uv run python caldera/run_validation.py start --server http://<caldera-server>:8888 --group analytics-validation --output /path/to/fresh/run
uv run python caldera/run_validation.py fetch --server http://<caldera-server>:8888 --output /path/to/fresh/run
uv run python caldera/load_data.py /path/to/fresh/run --database /path/to/caldera.duckdb --schema-output /path/to/schema.json --pipelines-dir /path/to/pipeline-state
uv run python caldera/convert_caldera.py /path/to/fresh/run/<operation-id>.json --output-dir /path/to/rendered
CALDERA_DB_PATH=/path/to/caldera.duckdb CALDERA_SCHEMA_PATH=/path/to/schema.json uv run streamlit run caldera/caldera_explorer.py
uv run python -m unittest discover -s caldera -p 'test_*.py' -v
```

`start` creates two operations (discovery and bounded file/network/child lifecycle),
updates the dedicated agent's sleep interval to 2–3 seconds, and stores a manifest.
It uses plaintext ability commands and explicit shell separators. It does not start
Lintap. `fetch` saves reports with agent output plus operation metadata and fails
unless both operations finish with expected link counts, zero exit codes and output
markers. An unfinished report is retained; rerun `fetch` after completion. Output
directories contain sensitive host/account/network details and should stay private.

The loader deliberately replaces the report dataset. It excludes manifests and
`.operation.json` metadata, preserves the source JSON, and exports the actual dlt
schema (not a fixed historical table contract). Run it only against report files.
Failures return a nonzero exit status; importing it does not start a load.

The explorer defaults to `rpt`, handles missing files, validates table availability,
quotes SQL identifiers and clears descendant selections when an ancestor changes.
Use the schema exported alongside the chosen database; checked-in schema describes
the latest validated shape, not every optional Caldera ability field.

### Interpretation

- Operation steps, joined to links by agent PAW and link ID, define the timeline.
  Agent host links can include older operations; they are not all current activity.
- `plaintext_command` is never guessed to be base64. Only `command` is decoded.
- Current report `run` comes from link completion, not process start. Delegation,
  completion and agent-reported timestamps are rendered separately.
- Caldera link status zero is insufficient: require output markers and exit codes.
  The running server also strips line breaks from exported output; retain structured
  markers rather than assuming stdout formatting is preserved.
- The graph represents reported agent/host relationships, not observed Lintap
  process lineage. No telemetry coverage claim follows from this Caldera-only test.

# References
Homepage: https://caldera.mitre.org/
Documentation, etc: https://caldera.readthedocs.io/en/latest/
Blog: https://medium.com/@mitrecaldera/welcome-to-the-official-mitre-caldera-blog-page-f34c2cdfef09
Git repo: https://github.com/apache/caldera

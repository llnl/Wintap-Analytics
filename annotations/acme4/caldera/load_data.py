"""Load current Caldera JSON reports and export their actual dlt schema."""
import argparse
import json
import os
from pathlib import Path

import dlt

from caldera_report_common import load_report, normalize_report


def load_reports(reports_dir, database, schema_output, pipelines_dir):
    files = sorted(Path(reports_dir).glob("*.json"))
    # Manifests and raw operation metadata are not operation reports.
    reports = [normalize_report(load_report(p)) for p in files
               if not p.name.endswith(".operation.json") and p.name != "manifest.json"]
    if not reports or any("host_group" not in r or "steps" not in r for r in reports):
        raise ValueError("Require operation reports with host_group and steps")
    database = Path(database).resolve()
    database.parent.mkdir(parents=True, exist_ok=True)
    pipeline = dlt.pipeline(
        pipeline_name="caldera", destination=dlt.destinations.duckdb(str(database)),
        dataset_name="rpt", pipelines_dir=str(pipelines_dir), dev_mode=False,
    )
    info = pipeline.run(reports, table_name="raw_report", write_disposition="replace")
    Path(schema_output).write_text(json.dumps(pipeline.default_schema.to_dict(), indent=2))
    print(info)
    print(f"Loaded {len(reports)} reports into {database}; schema: {schema_output}")
    return pipeline


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("reports_dir", nargs="?", type=Path,
                        default=Path(os.environ.get("CALDERA_REPORT_DIR", "data/wintapv6/ACME4/caldera")))
    parser.add_argument("--database", type=Path, default=Path("caldera.duckdb"))
    parser.add_argument("--schema-output", type=Path, default=Path(__file__).with_name("caldera_report_schema.json"))
    parser.add_argument("--pipelines-dir", type=Path, default=Path(".dlt/pipelines"))
    args = parser.parse_args()
    load_reports(args.reports_dir, args.database, args.schema_output, args.pipelines_dir)


if __name__ == "__main__":
    main()

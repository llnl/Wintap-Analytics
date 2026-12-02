"""Run with python -m unittest discover -s caldera -p 'test_*.py'."""
import base64
from copy import deepcopy
import unittest
import json
import os
from pathlib import Path
import tempfile
from unittest.mock import patch

from caldera_report_common import iter_operation_steps, iter_steps, normalize_report, step_command


class ReportTests(unittest.TestCase):
    def test_current_steps_enriched_without_history_or_duplicates(self):
        report = {"host_group": [{"paw": "synthetic-agent", "links": [
            {"id": "old", "pid": 1}, {"id": "selected", "pid": 2, "output": "ok"}]}],
            "steps": {"synthetic-agent": {"steps": [{"link_id": "selected", "status": 0}]}}}
        before = deepcopy(report)
        rows = list(iter_operation_steps(report))
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["pid"], 2)
        self.assertEqual(rows[0]["status"], 0)
        self.assertEqual(report, before)

    def test_empty_operation_does_not_include_agent_history(self):
        self.assertEqual(list(iter_operation_steps({"steps": {}, "links": [{"id": "old"}]})), [])

    def test_plaintext_not_guessed_as_base64(self):
        self.assertEqual(step_command({"plaintext_command": "echo"}), "echo")
        self.assertEqual(step_command({"command": base64.b64encode(b"echo ok").decode()}), "echo ok")

    def test_normalization_is_nonmutating_and_roundtrips(self):
        report = {"steps": {"synthetic-agent": {"steps": [{"pid": 2}]}},
                  "skipped_abilities": [{"synthetic-agent": ["test"]}]}
        before = deepcopy(report)
        normalized = normalize_report(report)
        self.assertEqual(list(iter_steps(normalized)), list(iter_steps(report)))
        self.assertEqual(report, before)

    def test_flat_steps_and_legacy_links(self):
        self.assertEqual(len(list(iter_steps({"steps": [{"paw": "synthetic-agent", "pid": 1}]}))), 1)
        self.assertEqual(list(iter_operation_steps({"links": [{"pid": 1}]})), [{"pid": 1}])


class WorkflowTests(unittest.TestCase):
    def test_load_readback_and_explorer_cascade(self):
        import duckdb
        from load_data import load_reports
        from streamlit.testing.v1 import AppTest

        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            reports = root / "reports"
            reports.mkdir()
            report = {"name": "Synthetic validation", "host_group": [{"paw": "synthetic-agent"}],
                      "steps": {"synthetic-agent": {"steps": [{"link_id": "synthetic-link",
                         "status": 0, "pid": 42, "plaintext_command": "echo ok",
                         "output": {"stdout": "ok", "stderr": "", "exit_code": "0"}}]}}}
            (reports / "report.json").write_text(json.dumps(report))
            database, schema = root / "caldera.duckdb", root / "schema.json"
            load_reports(reports, database, schema, root / "pipelines")
            with duckdb.connect(str(database), read_only=True) as conn:
                rid = conn.execute("SELECT _dlt_id FROM rpt.raw_report").fetchone()[0]
                sid = conn.execute("SELECT _dlt_id FROM rpt.raw_report__steps WHERE _dlt_parent_id=?", [rid]).fetchone()[0]
                self.assertEqual(conn.execute("SELECT count(*) FROM rpt.raw_report__steps__steps WHERE status=0").fetchone()[0], 1)
            with patch.dict(os.environ, {"CALDERA_DB_PATH": str(database), "CALDERA_SCHEMA_PATH": str(schema)}):
                app = AppTest.from_file(str(Path(__file__).with_name("caldera_explorer.py"))).run(timeout=30)
                self.assertFalse(app.exception)
                self.assertFalse(app.error)
                app.session_state["selections"] = {"raw_report": rid, "raw_report__steps": sid}
                app.run(timeout=30)
                self.assertFalse(app.exception)
                self.assertFalse(app.error)
                self.assertTrue(any("link_id" in frame.value.columns and len(frame.value) == 1
                                    for frame in app.dataframe))
                app.text_input[1].set_value(str(root / "missing.duckdb")).run(timeout=30)
                self.assertFalse(app.exception)
                self.assertTrue(app.info)


if __name__ == "__main__":
    unittest.main()

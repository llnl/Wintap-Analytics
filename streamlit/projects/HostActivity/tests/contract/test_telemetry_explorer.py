"""Synthetic raw_process contracts for the Telemetry Explorer."""
import datetime as dt
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import duckdb
import s3_source
import telemetry_explorer

from telemetry_explorer import (
    MAX_DETAIL_ROWS,
    _glob_regex,
    inspect_process_schema,
    latest_partition_window,
    query_details,
    query_summary,
)


UTC = dt.timezone.utc


def filetime(value):
    return int(value.timestamp() * 10_000_000) + 116444736000000000


class TelemetryExplorerQueryTests(unittest.TestCase):
    def setUp(self):
        self.con = duckdb.connect()
        self.temp = tempfile.TemporaryDirectory()
        self.path = Path(self.temp.name) / "raw_process.parquet"

    def tearDown(self):
        self.con.close()
        self.temp.cleanup()

    def write_rows(self, sql):
        target = str(self.path).replace("'", "''")
        self.con.execute(f"COPY ({sql}) TO '{target}' (FORMAT PARQUET)")
        return (str(self.path),)

    def test_latest_partition_window_includes_current_utc_hour(self):
        now = dt.datetime(2026, 12, 1, 13, 42, tzinfo=UTC)
        start, end = latest_partition_window(2, now=now)
        self.assertEqual(start, dt.datetime(2026, 12, 1, 12, 0, tzinfo=UTC))
        self.assertEqual(end, dt.datetime(2026, 12, 1, 14, 0, tzinfo=UTC))

    def test_latest_partition_window_validates_positive_integer(self):
        for count in (0, -1, True, 1.5):
            with self.subTest(count=count), self.assertRaises(ValueError):
                latest_partition_window(count)

    def test_glob_translation_anchors_and_escapes_literals(self):
        self.assertEqual(_glob_regex("proc?.exe*"), r"^proc.\.exe.*$")
        self.assertEqual(_glob_regex("a[1]"), r"^a\[1\]$")

    def test_schema_resolution_filters_and_summary_drill_down(self):
        paths = self.write_rows(
            "SELECT * FROM (VALUES "
            f"({filetime(dt.datetime(2026, 12, 1, 13, 1, tzinfo=UTC))}::BIGINT, 'host-a', 42::BIGINT, 'Editor.EXE', '--file alpha', 'Researcher', 'Start'), "
            f"({filetime(dt.datetime(2026, 12, 1, 13, 2, tzinfo=UTC))}::BIGINT, 'host-a', 43::BIGINT, 'editor.exe', '--file beta', 'Researcher', 'Refresh'), "
            f"({filetime(dt.datetime(2026, 12, 1, 13, 3, tzinfo=UTC))}::BIGINT, 'host-b', 42::BIGINT, 'Editor.EXE', '--file gamma', 'Other', 'Start')"
            ") AS rows(EventTime, Hostname, PID, ProcessName, CommandLine, UserName, ActivityType)"
        )
        projection = inspect_process_schema(self.con, paths)
        self.assertEqual(projection["args"][0], "CommandLine")
        summary = query_summary(
            self.con,
            paths,
            projection,
            hosts=("host-a",),
            pid="42",
            process_name="editor.exe",
            args="--file a*",
            username="research??",
        )
        self.assertEqual(summary, ({"Hostname": "host-a", "ProcessName": "Editor.EXE", "MatchingRows": 1},))
        details = query_details(
            self.con,
            paths,
            projection,
            summary[0],
            hosts=("host-a",),
            pid="42",
            process_name="editor.exe",
            args="--file a*",
            username="research??",
        )
        self.assertEqual(len(details), 1)
        self.assertEqual(details[0]["CommandLine"], "--file alpha")
        self.assertEqual(details[0]["Hostname"], "host-a")
        self.assertIn("Event time (UTC)", details[0])

    def test_pid_glob_and_unknown_summary_group(self):
        paths = self.write_rows(
            "SELECT * FROM (VALUES "
            f"({filetime(dt.datetime(2026, 12, 1, 13, 1, tzinfo=UTC))}::BIGINT, 'host-a', 420::BIGINT, NULL::VARCHAR)"
            ") AS rows(EventTime, Hostname, PID, ProcessName)"
        )
        projection = inspect_process_schema(self.con, paths)
        summary = query_summary(self.con, paths, projection, pid="4?0")
        self.assertEqual(summary, ({"Hostname": "host-a", "ProcessName": "(unknown)", "MatchingRows": 1},))

    def test_missing_requested_filter_fails_instead_of_being_ignored(self):
        paths = self.write_rows(
            f"SELECT {filetime(dt.datetime(2026, 12, 1, 13, 1, tzinfo=UTC))}::BIGINT AS EventTime, 'host-a' AS Hostname"
        )
        projection = inspect_process_schema(self.con, paths)
        with self.assertRaisesRegex(ValueError, "ProcessName filter is unavailable"):
            query_summary(self.con, paths, projection, process_name="anything")

    def test_details_fail_closed_above_cap(self):
        values = ",".join(
            f"({filetime(dt.datetime(2026, 12, 1, 13, 1, tzinfo=UTC))}::BIGINT, 'host-a', 'Worker')"
            for _ in range(MAX_DETAIL_ROWS + 1)
        )
        paths = self.write_rows(f"SELECT * FROM (VALUES {values}) AS rows(EventTime, Hostname, ProcessName)")
        projection = inspect_process_schema(self.con, paths)
        with self.assertRaisesRegex(ValueError, "more than 2,000 matching raw rows"):
            query_details(
                self.con,
                paths,
                projection,
                {"Hostname": "host-a", "ProcessName": "Worker"},
            )


class TelemetryExplorerRenderTests(unittest.TestCase):
    def test_view_renders_without_reading_s3_and_host_selector_is_url_bound(self):
        from streamlit.testing.v1 import AppTest

        app_file = Path(__file__).resolve().parents[2] / "main.py"
        configured_env = {
            "WINTAP_DBT_RAW_SENSOR_DATASET": "",
            "WINTAP_DBT_DATASET": "s3://example.invalid/test-dataset",
            "WINTAP_DATA_ROOT": "",
        }
        with patch.dict(os.environ, configured_env):
            app = AppTest.from_file(str(app_file)).run()
            app.selectbox(key="host_activity_view").select("Telemetry Explorer").run()
        self.assertEqual(len(app.exception), 0)
        self.assertTrue(any(item.label == "Latest UTC hourPK partitions" for item in app.number_input))
        self.assertTrue(any(item.label == "Hostnames" for item in app.multiselect))
        self.assertEqual(app.number_input(key="telemetry_partition_count").value, 2)
        self.assertTrue(any("span all hosts" in item.value for item in app.warning))
        self.assertTrue(any("Search raw_process" in item.label for item in app.button))
        self.assertNotIn("telemetry_explorer_snapshot", app.session_state)

    def test_app_search_and_detail_flow_with_local_parquet(self):
        from streamlit.testing.v1 import AppTest

        app_file = Path(__file__).resolve().parents[2] / "main.py"
        configured_env = {
            "WINTAP_DBT_RAW_SENSOR_DATASET": "",
            "WINTAP_DBT_DATASET": "s3://example.invalid/test-dataset",
            "WINTAP_DATA_ROOT": "",
        }
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "raw_process.parquet"
            con = duckdb.connect()
            con.execute(
                "COPY (SELECT 179615886000000000::BIGINT AS EventTime, 'synthetic-host' AS Hostname, "
                "17::BIGINT AS PID, 'worker.exe' AS ProcessName, 'worker --check' AS CommandLine, "
                "'tester' AS UserName, 'Start' AS ActivityType) "
                f"TO '{str(path)}' (FORMAT PARQUET)"
            )
            con.close()
            with patch.dict(os.environ, configured_env), \
                    patch.object(s3_source, "open_connection", side_effect=lambda _settings: duckdb.connect()), \
                    patch.object(telemetry_explorer, "discover_files", return_value={"raw_process": (str(path),)}):
                app = AppTest.from_file(str(app_file)).run()
                app.selectbox(key="host_activity_view").select("Telemetry Explorer").run()
                app.button(key="telemetry_search").click().run()
                self.assertEqual(len(app.exception), 0)
                self.assertEqual(len(app.dataframe), 1)
                self.assertEqual(app.dataframe[0].value.iloc[0]["Hostname"], "synthetic-host")
                app.button(key="telemetry_load_details").click().run()
                self.assertEqual(len(app.exception), 0)
                self.assertEqual(len(app.dataframe), 2)
                detail = app.dataframe[1].value
                self.assertEqual(detail.iloc[0]["CommandLine"], "worker --check")
                self.assertEqual(detail.iloc[0]["PID"], 17)


if __name__ == "__main__":
    unittest.main()

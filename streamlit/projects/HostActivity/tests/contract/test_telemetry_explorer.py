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
    MAX_DETAIL_GROUPS,
    DEFAULT_SNAPSHOT_TIMEOUT_SECONDS,
    MAX_SNAPSHOT_TIMEOUT_SECONDS,
    MIN_SNAPSHOT_TIMEOUT_SECONDS,
    _glob_regex,
    create_process_snapshot,
    distinct_process_usernames,
    inspect_process_schema,
    latest_partition_window,
    query_details,
    query_details_for_groups,
    query_summary,
    remove_process_snapshot,
    summarize_process_snapshot,
    transpose_process_details,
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

    def test_duckdb_ui_uses_a_live_connection_with_local_snapshot_view(self):
        class FakeConnection:
            def __init__(self):
                self.statements = []
                self.closed = False

            def execute(self, statement):
                self.statements.append(statement)
                return self

            def fetchone(self):
                return ("DuckDB UI started at http://127.0.0.1:4213",)

            def close(self):
                self.closed = True

        fake = FakeConnection()
        with patch("duckdb.connect", return_value=fake):
            connection, url = telemetry_explorer.start_duckdb_ui("/tmp/snapshot's.parquet")
        self.assertIs(connection, fake)
        self.assertEqual(url, "http://127.0.0.1:4213")
        self.assertIn("CREATE VIEW raw_process_snapshot", fake.statements[2])
        self.assertIn("snapshot''s.parquet", fake.statements[2])
        self.assertEqual(fake.statements[3], "CALL start_ui()")
        telemetry_explorer.stop_duckdb_ui(fake)
        self.assertIn("CALL stop_ui_server()", fake.statements)
        self.assertTrue(fake.closed)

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

    def test_host_filter_is_case_insensitive_substring_with_implicit_wildcards(self):
        paths = self.write_rows(
            "SELECT * FROM (VALUES "
            f"({filetime(dt.datetime(2026, 12, 1, 13, 1, tzinfo=UTC))}::BIGINT, 'host-alpha', 'Worker'), "
            f"({filetime(dt.datetime(2026, 12, 1, 13, 2, tzinfo=UTC))}::BIGINT, 'HOST-ALPINE', 'Worker'), "
            f"({filetime(dt.datetime(2026, 12, 1, 13, 3, tzinfo=UTC))}::BIGINT, 'other-host', 'Worker')"
            ") AS rows(EventTime, Hostname, ProcessName)"
        )
        projection = inspect_process_schema(self.con, paths)
        summary = query_summary(self.con, paths, projection, hosts=("ALP",))
        self.assertEqual({row["Hostname"] for row in summary}, {"host-alpha", "HOST-ALPINE"})

    def test_local_username_options_are_bounded_and_exact_filter_is_case_insensitive(self):
        paths = self.write_rows(
            "SELECT * FROM (VALUES "
            f"({filetime(dt.datetime(2026, 12, 1, 13, 1, tzinfo=UTC))}::BIGINT, 'host-a', 'Worker', 'Researcher'), "
            f"({filetime(dt.datetime(2026, 12, 1, 13, 2, tzinfo=UTC))}::BIGINT, 'host-a', 'Worker', ' researcher '), "
            f"({filetime(dt.datetime(2026, 12, 1, 13, 3, tzinfo=UTC))}::BIGINT, 'host-a', 'Worker', 'Operator')"
            ") AS rows(EventTime, Hostname, ProcessName, UserName)"
        )
        projection = inspect_process_schema(self.con, paths)
        usernames, truncated = distinct_process_usernames(self.con, paths, projection)
        self.assertEqual(usernames, ("Operator", "Researcher"))
        self.assertFalse(truncated)
        summary = query_summary(
            self.con, paths, projection, username="RESEARCHER", username_exact=True
        )
        self.assertEqual(summary[0]["MatchingRows"], 2)
        old_limit = telemetry_explorer.MAX_USERNAME_OPTIONS
        telemetry_explorer.MAX_USERNAME_OPTIONS = 1
        try:
            usernames, truncated = distinct_process_usernames(self.con, paths, projection)
        finally:
            telemetry_explorer.MAX_USERNAME_OPTIONS = old_limit
        self.assertEqual(usernames, ("Operator",))
        self.assertTrue(truncated)

    def test_selected_summary_groups_load_together_under_one_row_cap(self):
        paths = self.write_rows(
            "SELECT * FROM (VALUES "
            f"({filetime(dt.datetime(2026, 12, 1, 13, 1, tzinfo=UTC))}::BIGINT, 'host-a', 'Worker'), "
            f"({filetime(dt.datetime(2026, 12, 1, 13, 2, tzinfo=UTC))}::BIGINT, 'host-a', 'Editor'), "
            f"({filetime(dt.datetime(2026, 12, 1, 13, 3, tzinfo=UTC))}::BIGINT, 'host-b', 'Worker')"
            ") AS rows(EventTime, Hostname, ProcessName)"
        )
        projection = inspect_process_schema(self.con, paths)
        groups = (
            {"Hostname": "host-a", "ProcessName": "Worker"},
            {"Hostname": "host-b", "ProcessName": "Worker"},
        )
        rows = query_details_for_groups(self.con, paths, projection, groups)
        self.assertEqual(len(rows), 2)
        self.assertEqual({row["Hostname"] for row in rows}, {"host-a", "host-b"})
        with self.assertRaisesRegex(ValueError, "no more than 20"):
            query_details_for_groups(self.con, paths, projection, tuple(groups) * MAX_DETAIL_GROUPS)

    def test_transposed_details_put_detail_records_in_columns_and_fields_in_rows(self):
        import pandas as pd

        frame = pd.DataFrame([
            {"Hostname": "host-a", "PID": 1, "ProcessName": "Worker", "ActivityType": "Start", "CommandLine": "worker --one"},
            {"Hostname": "host-a", "PID": 1, "ProcessName": "Worker", "ActivityType": "Refresh", "CommandLine": "worker --one"},
            {"Hostname": "host-a", "PID": 2, "ProcessName": "Editor", "ActivityType": "Start", "CommandLine": "editor"},
        ])
        comparison = transpose_process_details(frame)
        self.assertEqual(comparison.shape, (6, 3))
        self.assertEqual(comparison.columns[0], "Field")
        worker_column = comparison.columns[1]
        editor_column = comparison.columns[2]
        self.assertEqual(worker_column, "host-a · 1 · Worker")
        self.assertEqual(editor_column, "host-a · 2 · Editor")
        fields = comparison.set_index("Field")
        self.assertEqual(fields.loc["ActivityType", worker_column], "Start | Refresh")
        self.assertEqual(fields.loc["Raw event count", worker_column], "2")
        self.assertEqual(fields.loc["CommandLine", editor_column], "editor")

    def test_transposed_comparison_fails_closed_above_six_processes(self):
        import pandas as pd

        frame = pd.DataFrame({
            "Hostname": ["host-a"] * (telemetry_explorer.MAX_TRANSPOSED_PROCESSES + 1),
            "PID": list(range(telemetry_explorer.MAX_TRANSPOSED_PROCESSES + 1)),
            "ProcessName": [f"process-{index}" for index in range(telemetry_explorer.MAX_TRANSPOSED_PROCESSES + 1)],
        })
        with self.assertRaisesRegex(ValueError, "at most 6 distinct processes"):
            transpose_process_details(frame)

    def test_snapshot_applies_exact_utc_window_and_hosts_before_local_queries(self):
        paths = self.write_rows(
            "SELECT * FROM (VALUES "
            f"({filetime(dt.datetime(2026, 12, 1, 13, 1, tzinfo=UTC))}::BIGINT, 'host-a', 'Worker'), "
            f"({filetime(dt.datetime(2026, 12, 1, 13, 29, tzinfo=UTC))}::BIGINT, 'host-a', 'Worker'), "
            f"({filetime(dt.datetime(2026, 12, 1, 13, 30, tzinfo=UTC))}::BIGINT, 'host-a', 'Worker'), "
            f"({filetime(dt.datetime(2026, 12, 1, 13, 10, tzinfo=UTC))}::BIGINT, 'host-b', 'Worker')"
            ") AS rows(EventTime, Hostname, ProcessName)"
        )
        projection = inspect_process_schema(self.con, paths)
        snapshot_path = Path(self.temp.name) / "snapshot.parquet"
        start = dt.datetime(2026, 12, 1, 13, 0, tzinfo=UTC)
        end = dt.datetime(2026, 12, 1, 13, 30, tzinfo=UTC)
        copied = create_process_snapshot(
            self.con, paths, projection, snapshot_path, start, end, hosts=("OST-A",)
        )
        self.assertEqual(copied, 2)
        local_projection = inspect_process_schema(self.con, (str(snapshot_path),))
        summary = query_summary(self.con, (str(snapshot_path),), local_projection)
        self.assertEqual(summary, ({"Hostname": "host-a", "ProcessName": "Worker", "MatchingRows": 2},))

    def test_snapshot_fails_closed_above_row_cap_without_leaving_file(self):
        old_limit = telemetry_explorer.MAX_SNAPSHOT_ROWS
        telemetry_explorer.MAX_SNAPSHOT_ROWS = 2
        try:
            paths = self.write_rows(
                "SELECT * FROM (VALUES "
                f"({filetime(dt.datetime(2026, 12, 1, 13, 1, tzinfo=UTC))}::BIGINT, 'host-a'), "
                f"({filetime(dt.datetime(2026, 12, 1, 13, 2, tzinfo=UTC))}::BIGINT, 'host-a'), "
                f"({filetime(dt.datetime(2026, 12, 1, 13, 3, tzinfo=UTC))}::BIGINT, 'host-a')"
                ") AS rows(EventTime, Hostname)"
            )
            projection = inspect_process_schema(self.con, paths)
            snapshot_path = Path(self.temp.name) / "over-limit.parquet"
            with self.assertRaisesRegex(ValueError, "exceeds the 2-row limit"):
                create_process_snapshot(
                    self.con, paths, projection, snapshot_path,
                    dt.datetime(2026, 12, 1, 13, tzinfo=UTC),
                    dt.datetime(2026, 12, 1, 14, tzinfo=UTC),
                )
            self.assertFalse(snapshot_path.exists())
        finally:
            telemetry_explorer.MAX_SNAPSHOT_ROWS = old_limit

    def test_snapshot_dashboard_summarizes_identities_times_and_bounded_timeline(self):
        paths = self.write_rows(
            "SELECT * FROM (VALUES "
            f"({filetime(dt.datetime(2026, 12, 1, 13, 1, tzinfo=UTC))}::BIGINT, 'host-a', 10::BIGINT, 'Worker', 'Start'), "
            f"({filetime(dt.datetime(2026, 12, 1, 13, 2, tzinfo=UTC))}::BIGINT, 'host-a', 10::BIGINT, 'Worker', 'Refresh'), "
            f"({filetime(dt.datetime(2026, 12, 1, 13, 31, tzinfo=UTC))}::BIGINT, 'host-a', 11::BIGINT, 'Worker', 'Start'), "
            f"({filetime(dt.datetime(2026, 12, 1, 14, 1, tzinfo=UTC))}::BIGINT, 'host-b', 12::BIGINT, 'Editor', 'Stop')"
            ") AS rows(EventTime, Hostname, PID, ProcessName, ActivityType)"
        )
        projection = inspect_process_schema(self.con, paths)
        start = dt.datetime(2026, 12, 1, 13, 0, tzinfo=UTC)
        end = dt.datetime(2026, 12, 1, 15, 0, tzinfo=UTC)
        snapshot_path = Path(self.temp.name) / "dashboard.parquet"
        self.assertEqual(create_process_snapshot(self.con, paths, projection, snapshot_path, start, end), 4)
        dashboard_projection = inspect_process_schema(self.con, (str(snapshot_path),))
        dashboard = summarize_process_snapshot(self.con, (str(snapshot_path),), dashboard_projection, start, end)
        self.assertEqual(dashboard["row_count"], 4)
        self.assertEqual(dashboard["host_count"], 2)
        self.assertEqual(dashboard["process_count"], 3)
        self.assertEqual(dashboard["first_event"], dt.datetime(2026, 12, 1, 13, 1))
        self.assertEqual(dashboard["last_event"], dt.datetime(2026, 12, 1, 14, 1))
        self.assertEqual(dashboard["activity_type_count"], 3)
        self.assertEqual(sum(item["Raw rows"] for item in dashboard["activity_counts"]), 4)
        self.assertLessEqual(len(dashboard["timeline"]), telemetry_explorer.MAX_TIMELINE_POINTS)
        self.assertEqual(sum(item["Raw rows"] for item in dashboard["timeline"]), 4)
        self.assertTrue(any(item["Raw rows"] == 0 for item in dashboard["timeline"]))

    def test_snapshot_rejects_empty_or_non_utc_bounds(self):
        with self.assertRaisesRegex(ValueError, "No raw process Parquet"):
            create_process_snapshot(
                self.con, (), {}, Path(self.temp.name) / "snapshot.parquet",
                dt.datetime(2026, 12, 1, 13, tzinfo=UTC), dt.datetime(2026, 12, 1, 14, tzinfo=UTC),
            )

    def test_snapshot_timeout_is_validated_and_passed_to_bounded_query(self):
        paths = self.write_rows(
            f"SELECT {filetime(dt.datetime(2026, 12, 1, 13, 1, tzinfo=UTC))}::BIGINT AS EventTime, "
            "'host-a' AS Hostname"
        )
        projection = inspect_process_schema(self.con, paths)
        destination = Path(self.temp.name) / "timeout.parquet"
        start = dt.datetime(2026, 12, 1, 13, tzinfo=UTC)
        end = dt.datetime(2026, 12, 1, 14, tzinfo=UTC)
        with patch.object(telemetry_explorer, "_run_bounded", wraps=telemetry_explorer._run_bounded) as bounded:
            copied = create_process_snapshot(
                self.con, paths, projection, destination, start, end,
                timeout_seconds=DEFAULT_SNAPSHOT_TIMEOUT_SECONDS,
            )
        self.assertEqual(copied, 1)
        self.assertEqual(bounded.call_args.kwargs["limit"], DEFAULT_SNAPSHOT_TIMEOUT_SECONDS)
        for invalid in (MIN_SNAPSHOT_TIMEOUT_SECONDS - 1, MAX_SNAPSHOT_TIMEOUT_SECONDS + 1, 30.0, True):
            with self.subTest(timeout_seconds=invalid), self.assertRaisesRegex(ValueError, "timeout must be between"):
                create_process_snapshot(
                    self.con, paths, projection, destination, start, end,
                    timeout_seconds=invalid,
                )

    def test_remove_snapshot_only_removes_owned_temp_directories(self):
        import tempfile

        directory = tempfile.mkdtemp(prefix="wintap-telemetry-")
        path = Path(directory) / "snapshot.parquet"
        path.touch()
        remove_process_snapshot({"directory": directory})
        self.assertFalse(Path(directory).exists())
        protected = Path(self.temp.name)
        remove_process_snapshot({"directory": str(protected)})
        self.assertTrue(protected.exists())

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
        self.assertTrue(any(item.label == "Snapshot start (UTC)" for item in app.datetime_input))
        self.assertTrue(any(item.label == "Snapshot end (UTC)" for item in app.datetime_input))
        self.assertTrue(any(item.label == "Hostnames" for item in app.multiselect))
        self.assertTrue(any("Create / refresh local snapshot" in item.label for item in app.button))
        timeout_widget = app.slider(key="telemetry_snapshot_timeout")
        self.assertEqual(timeout_widget.value, DEFAULT_SNAPSHOT_TIMEOUT_SECONDS)
        self.assertEqual(timeout_widget.proto.min, MIN_SNAPSHOT_TIMEOUT_SECONDS)
        self.assertEqual(timeout_widget.proto.max, MAX_SNAPSHOT_TIMEOUT_SECONDS)
        self.assertTrue(any("Search local snapshot" in item.label for item in app.button))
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
                f"COPY (SELECT {filetime(dt.datetime(2026, 12, 1, 13, 1, tzinfo=UTC))}::BIGINT AS EventTime, 'synthetic-host' AS Hostname, "
                "17::BIGINT AS PID, 'worker.exe' AS ProcessName, 'worker --check' AS CommandLine, "
                "'tester' AS UserName, 'Start' AS ActivityType) "
                f"TO '{str(path)}' (FORMAT PARQUET)"
            )
            con.close()
            with patch.dict(os.environ, configured_env), \
                    patch.object(s3_source, "open_connection", side_effect=lambda _settings: duckdb.connect()) as open_s3_connection, \
                    patch.object(telemetry_explorer, "discover_files", return_value={"raw_process": (str(path),)}) as discover_s3_files, \
                    patch.object(
                        telemetry_explorer,
                        "start_duckdb_ui",
                        return_value=("fake-ui-connection", "http://127.0.0.1:4213"),
                    ) as start_ui, \
                    patch.object(telemetry_explorer, "stop_duckdb_ui") as stop_ui:
                app = AppTest.from_file(str(app_file)).run()
                app.selectbox(key="host_activity_view").select("Telemetry Explorer").run()
                app.datetime_input(key="telemetry_snapshot_start").set_value(dt.datetime(2026, 12, 1, 13, 0)).run()
                app.datetime_input(key="telemetry_snapshot_end").set_value(dt.datetime(2026, 12, 1, 14, 0)).run()
                app.multiselect(key="telemetry_hosts").set_value(["synthetic-host"]).run()
                app.slider(key="telemetry_snapshot_timeout").set_value(420).run()
                app.button(key="telemetry_snapshot").click().run()
                self.assertEqual(len(app.exception), 0)
                self.assertTrue(any("Local snapshot:" in item.value for item in app.caption))
                self.assertEqual(app.session_state["telemetry_snapshot_timeout"], 420)
                username_widget = app.selectbox(key="telemetry_username")
                self.assertEqual(username_widget.options, ["All usernames", "tester"])
                app.button(key="telemetry_launch_duckdb_ui").click().run()
                self.assertEqual(len(app.exception), 0)
                start_ui.assert_called_once_with(app.session_state["telemetry_local_snapshot"]["path"])
                self.assertTrue(any(item.url == "http://127.0.0.1:4213" for item in app.link_button))
                app.selectbox(key="telemetry_username").select("tester").run()
                app.button(key="telemetry_search").click().run()
                self.assertEqual(len(app.exception), 0)
                self.assertEqual(len(app.dataframe), 2)  # snapshot activity breakdown + query summary
                summary_frame = next(frame.value for frame in app.dataframe if "Hostname" in frame.value.columns)
                self.assertEqual(summary_frame.iloc[0]["Hostname"], "synthetic-host")
                app.text_input(key="telemetry_pid").set_value("17").run()
                app.button(key="telemetry_search").click().run()
                self.assertEqual(len(app.exception), 0)
                self.assertEqual(len(app.dataframe), 2)
                open_s3_connection.assert_called_once()
                discover_s3_files.assert_called_once()
                app.session_state["telemetry_summary_table"] = {"selection": {"rows": [0]}}
                app.run()
                app.button(key="telemetry_load_details").click().run()
                self.assertEqual(len(app.exception), 0)
                self.assertEqual(len(app.dataframe), 3)
                detail_frame = next(frame.value for frame in app.dataframe if "CommandLine" in frame.value.columns)
                detail = detail_frame
                self.assertEqual(detail.iloc[0]["CommandLine"], "worker --check")
                self.assertEqual(detail.iloc[0]["PID"], 17)
                app.segmented_control(key="telemetry_detail_view").set_value("Transposed comparison").run()
                self.assertEqual(len(app.exception), 0)
                pivot_frame = app.dataframe[-1].value
                self.assertIn("Field", pivot_frame.columns)
                self.assertIn("synthetic-host · 17 · worker.exe", pivot_frame.columns)
                self.assertIn("ActivityType", pivot_frame["Field"].values)
                local_snapshot_dir = app.session_state["telemetry_local_snapshot"]["directory"]
                app.button(key="telemetry_clear_snapshot").click().run()
                stop_ui.assert_called_once_with("fake-ui-connection")
                self.assertNotIn("telemetry_local_snapshot", app.session_state)
                self.assertFalse(Path(local_snapshot_dir).exists())


if __name__ == "__main__":
    unittest.main()

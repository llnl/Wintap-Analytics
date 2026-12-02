"""Bounded raw_process point queries for the Telemetry Explorer view."""
from __future__ import annotations

import datetime as dt
import os
import re
import shutil
import tempfile
import threading

import queries
from s3_source import MAX_S3_FILES, discover_files, partition_count


DEFAULT_PARTITIONS = 2
MAX_SUMMARY_GROUPS = 20_000
MAX_USERNAME_OPTIONS = 1_000
MAX_DETAIL_ROWS = 2_000
MAX_DETAIL_GROUPS = 20
MAX_TRANSPOSED_PROCESSES = 6
MAX_TRANSPOSED_VALUES_PER_FIELD = 10
MAX_PARTITION_HOURS = 10_000
MAX_SNAPSHOT_ROWS = 2_000_000
MAX_TIMELINE_POINTS = 96
TIMELINE_BUCKET_SECONDS = (900, 3_600, 21_600, 86_400, 604_800, 2_592_000, 7_776_000, 31_536_000)
QUERY_TIMEOUT_SECONDS = 120
MIN_SNAPSHOT_TIMEOUT_SECONDS = 30
MAX_SNAPSHOT_TIMEOUT_SECONDS = 600
DEFAULT_SNAPSHOT_TIMEOUT_SECONDS = 300
QUERY_MEMORY_LIMIT = "1GB"
QUERY_TEMP_LIMIT = "1GB"
UTC = dt.timezone.utc


HOST_COLUMNS = ("Hostname", "ComputerName", "Computer", "HostName", "host_name")
PID_COLUMNS = ("PID", "ProcessId", "Pid")
PROCESS_NAME_COLUMNS = ("ProcessName", "process_name", "Name")
ARGS_COLUMNS = ("ProcessArgs", "CommandLine", "Args", "CommandLineArgs")
USER_COLUMNS = ("UserName", "Username", "User", "user_name")
ACTIVITY_COLUMNS = ("ActivityType", "activity_type")
TIME_COLUMNS = ("EventTime", "event_time", "EventTimestamp", "event_timestamp", "Timestamp", "Time")


def latest_partition_window(partition_count: int, *, now: dt.datetime | None = None):
    """Return [start, end) for latest N UTC partitions, including the current hour."""
    if not isinstance(partition_count, int) or isinstance(partition_count, bool) or partition_count < 1:
        raise ValueError("UTC hour partition count must be a positive integer")
    current = now or dt.datetime.now(UTC)
    if current.tzinfo is None:
        raise ValueError("Current time must include a timezone")
    current_hour = current.astimezone(UTC).replace(minute=0, second=0, microsecond=0)
    try:
        return current_hour - dt.timedelta(hours=partition_count - 1), current_hour + dt.timedelta(hours=1)
    except OverflowError:
        raise ValueError("Requested partition window is outside the supported UTC date range") from None


def _quoted(identifier: str) -> str:
    return '"' + identifier.replace('"', '""') + '"'


def _column_lookup(schema):
    columns = {}
    for name, column_type, *_ in schema:
        name = str(name)
        key = name.casefold()
        if key in columns:
            raise ValueError("Raw process schema contains case-colliding column names")
        columns[key] = (name, str(column_type))
    return columns


def _resolve(columns, aliases):
    return next((columns[name.casefold()] for name in aliases if name.casefold() in columns), None)


def inspect_process_schema(con, paths):
    if not paths:
        return None
    try:
        schema = con.execute(
            "DESCRIBE SELECT * FROM read_parquet(?, union_by_name=true, hive_partitioning=false)",
            [list(paths)],
        ).fetchall()
    except Exception:
        raise ValueError("Raw process Parquet schema could not be inspected") from None
    columns = _column_lookup(schema)
    host = _resolve(columns, HOST_COLUMNS)
    time_candidates = [columns[name.casefold()] for name in TIME_COLUMNS if name.casefold() in columns]
    if host is None:
        raise ValueError("Raw process data has no supported hostname column")
    if not time_candidates:
        raise ValueError("Raw process data has no supported event-time column")
    time_column = None
    time_expression = ""
    mode = ""
    for candidate in time_candidates:
        candidate_expression, candidate_mode = queries._timestamp_projection(candidate[0], candidate[1], "raw_process")
        if candidate_expression:
            time_column = candidate
            time_expression = candidate_expression
            mode = candidate_mode
            break
    if time_column is None:
        raise ValueError("Raw process event-time field has an unsupported encoding")
    projection = {
        "columns": columns,
        "host": host[0],
        "time": time_column[0],
        "time_expression": time_expression,
        "time_mode": mode,
        "pid": _resolve(columns, PID_COLUMNS),
        "process_name": _resolve(columns, PROCESS_NAME_COLUMNS),
        "user": _resolve(columns, USER_COLUMNS),
        "activity": _resolve(columns, ACTIVITY_COLUMNS),
    }
    projection["args"] = _resolve(columns, ARGS_COLUMNS)
    return projection


def _glob_regex(pattern: str) -> str:
    """Convert the user-facing * and ? glob syntax to a fully anchored regex."""
    escaped = re.escape(pattern)
    return "^" + escaped.replace(r"\*", ".*").replace(r"\?", ".") + "$"


def _host_glob_regexes(hosts):
    """Make each host selection a case-insensitive substring glob."""
    return tuple(
        _glob_regex(f"*{text}*")
        for value in hosts
        if (text := str(value).strip())
    )


def distinct_process_usernames(con, paths, projection):
    """Read a bounded case-insensitive username list from the local process snapshot."""
    user_column = projection.get("user")
    if not user_column:
        return (), False
    expression = f"nullif(trim(cast({_quoted(user_column[0])} AS VARCHAR)), '')"
    from_sql, path_params = _scan_from(paths)
    sql = (
        f"SELECT min({expression}) AS UserName FROM {from_sql} "
        f"WHERE {expression} IS NOT NULL GROUP BY lower({expression}) "
        f"ORDER BY lower(min({expression})) LIMIT ?"
    )
    rows = _run_bounded(con, sql, [*path_params, MAX_USERNAME_OPTIONS + 1])
    truncated = len(rows) > MAX_USERNAME_OPTIONS
    return tuple(row[0] for row in rows[:MAX_USERNAME_OPTIONS]), truncated


def _where_clauses(
    projection, *, hosts=(), pid="", process_name="", args="", username="", username_exact=False
):
    clauses = []
    params = []
    host_column = _quoted(projection["host"])
    host_patterns = _host_glob_regexes(hosts)
    if host_patterns:
        clauses.append(
            "(" + " OR ".join(
                f"regexp_full_match(coalesce(trim(cast({host_column} AS VARCHAR)), ''), ?, 'i')"
                for _ in host_patterns
            ) + ")"
        )
        params.extend(host_patterns)

    filters = (
        ("pid", pid, "PID"),
        ("process_name", process_name, "ProcessName"),
        ("args", args, "Args/command line"),
        ("user", username, "UserName"),
    )
    for projection_key, value, label in filters:
        if value is None or not str(value).strip():
            continue
        field = projection.get(projection_key)
        if field is None:
            raise ValueError(f"The requested {label} filter is unavailable in this raw process schema")
        expression = f"cast({_quoted(field[0])} AS VARCHAR)"
        text = str(value).strip()
        if projection_key == "pid" and text.isdecimal():
            clauses.append(f"try_cast({expression} AS HUGEINT) = try_cast(? AS HUGEINT)")
            params.append(text)
        elif projection_key == "user" and username_exact:
            clauses.append(f"lower(trim({expression})) = lower(?)")
            params.append(text)
        else:
            clauses.append(f"regexp_full_match(coalesce({expression}, ''), ?, 'i')")
            params.append(_glob_regex(text))
    return clauses, params


def _scan_from(paths):
    if not paths:
        raise ValueError("No raw process Parquet files were found in the selected UTC partitions")
    return "read_parquet(?, union_by_name=true, hive_partitioning=false)", [list(paths)]


def configure_connection(con):
    """Apply fail-closed resource ceilings before listing, schema reads, or queries."""
    try:
        con.execute(f"SET memory_limit = '{QUERY_MEMORY_LIMIT}'")
        con.execute(f"SET max_temp_directory_size = '{QUERY_TEMP_LIMIT}'")
    except Exception:
        raise ValueError("DuckDB could not apply the Telemetry Explorer resource limits") from None


def start_duckdb_ui(snapshot_path):
    """Start the DuckDB browser UI on a connection exposing the local snapshot."""
    import duckdb

    con = duckdb.connect(database=":memory:")
    try:
        configure_connection(con)
        escaped_path = str(snapshot_path).replace("'", "''")
        con.execute(
            "CREATE VIEW raw_process_snapshot AS "
            f"SELECT * FROM read_parquet('{escaped_path}', union_by_name=true, hive_partitioning=false)"
        )
        result = con.execute("CALL start_ui()").fetchone()
        message = str(result[0]) if result and result[0] is not None else ""
        match = re.search(r"https?://[^\s'\"]+", message)
        return con, match.group(0).rstrip(".,)") if match else None
    except Exception:
        con.close()
        raise


def stop_duckdb_ui(con):
    """Stop a UI server and close the connection that owns it."""
    if con is None:
        return
    try:
        con.execute("CALL stop_ui_server()")
    except Exception:
        pass
    finally:
        try:
            con.close()
        except Exception:
            pass


def _run_bounded(con, sql, params, *, limit=QUERY_TIMEOUT_SECONDS):
    configure_connection(con)
    timed_out = threading.Event()
    finished = threading.Event()

    def interrupt():
        if not finished.is_set():
            timed_out.set()
            try:
                con.interrupt()
            except Exception:
                pass

    timer = threading.Timer(limit, interrupt)
    timer.daemon = True
    timer.start()
    try:
        result = con.execute(sql, params).fetchall()
    except Exception:
        if timed_out.is_set():
            raise ValueError(f"Query exceeded its {limit}-second time budget; no partial results were shown") from None
        raise ValueError("Raw process query could not complete within source or resource limits; no partial results were shown") from None
    finally:
        finished.set()
        timer.cancel()
        timer.join()
    if timed_out.is_set():
        raise ValueError(f"Query exceeded its {limit}-second time budget; no partial results were shown")
    return result


def query_summary(
    con, paths, projection, *, hosts=(), pid="", process_name="", args="", username="", username_exact=False
):
    clauses, params = _where_clauses(
        projection, hosts=hosts, pid=pid, process_name=process_name, args=args,
        username=username, username_exact=username_exact,
    )
    where = " WHERE " + " AND ".join(clauses) if clauses else ""
    host_expr = f"nullif(trim(cast({_quoted(projection['host'])} AS VARCHAR)), '')"
    name_column = projection.get("process_name")
    name_expr = (
        f"nullif(trim(cast({_quoted(name_column[0])} AS VARCHAR)), '')"
        if name_column else "NULL::VARCHAR"
    )
    from_sql, path_params = _scan_from(paths)
    sql = (
        f"SELECT coalesce({host_expr}, '(unknown)') AS Hostname, "
        f"coalesce({name_expr}, '(unknown)') AS ProcessName, count(*) AS MatchingRows "
        f"FROM {from_sql}{where} GROUP BY 1, 2 ORDER BY 1, 2 LIMIT ?"
    )
    rows = _run_bounded(con, sql, [*path_params, *params, MAX_SUMMARY_GROUPS + 1])
    if len(rows) > MAX_SUMMARY_GROUPS:
        raise ValueError(
            f"Summary exceeds the {MAX_SUMMARY_GROUPS:,}-group limit; narrow the hosts or filters. "
            "No partial summary was shown"
        )
    return tuple({"Hostname": row[0], "ProcessName": row[1], "MatchingRows": row[2]} for row in rows)


def query_details(
    con, paths, projection, group, *, hosts=(), pid="", process_name="", args="", username="", username_exact=False
):
    clauses, params = _where_clauses(
        projection, hosts=hosts, pid=pid, process_name=process_name, args=args,
        username=username, username_exact=username_exact,
    )
    host_expr = f"nullif(trim(cast({_quoted(projection['host'])} AS VARCHAR)), '')"
    name_column = projection.get("process_name")
    name_expr = (
        f"nullif(trim(cast({_quoted(name_column[0])} AS VARCHAR)), '')"
        if name_column else "NULL::VARCHAR"
    )
    clauses.extend((
        f"coalesce({host_expr}, '(unknown)') IS NOT DISTINCT FROM ?",
        f"coalesce({name_expr}, '(unknown)') IS NOT DISTINCT FROM ?",
    ))
    params.extend((group["Hostname"], group["ProcessName"]))
    where = " WHERE " + " AND ".join(clauses)
    from_sql, path_params = _scan_from(paths)
    time_expr = projection["time_expression"]
    sql = (
        f"SELECT *, {time_expr} AS \"Event time (UTC)\" FROM {from_sql}{where} "
        f"ORDER BY {time_expr} DESC NULLS LAST LIMIT ?"
    )
    rows = _run_bounded(con, sql, [*path_params, *params, MAX_DETAIL_ROWS + 1])
    if len(rows) > MAX_DETAIL_ROWS:
        raise ValueError(
            f"This group has more than {MAX_DETAIL_ROWS:,} matching raw rows. "
            "No partial details were shown; narrow the filters or partition window"
        )
    names = [item[0] for item in con.description]
    return tuple(dict(zip(names, row)) for row in rows)


def query_details_for_groups(
    con, paths, projection, groups, *, hosts=(), pid="", process_name="", args="", username="", username_exact=False
):
    """Return bounded raw details for selected summary groups, without partial over-cap results."""
    if not groups:
        return ()
    if len(groups) > MAX_DETAIL_GROUPS:
        raise ValueError(
            f"Select no more than {MAX_DETAIL_GROUPS} summary groups at a time; no details were loaded"
        )
    clauses, params = _where_clauses(
        projection, hosts=hosts, pid=pid, process_name=process_name, args=args,
        username=username, username_exact=username_exact,
    )
    host_expr = f"coalesce(nullif(trim(cast({_quoted(projection['host'])} AS VARCHAR)), ''), '(unknown)')"
    name_column = projection.get("process_name")
    name_expr = (
        f"coalesce(nullif(trim(cast({_quoted(name_column[0])} AS VARCHAR)), ''), '(unknown)')"
        if name_column else "'(unknown)'"
    )
    group_clauses = []
    for group in groups:
        group_clauses.append(f"({host_expr} IS NOT DISTINCT FROM ? AND {name_expr} IS NOT DISTINCT FROM ?)")
        params.extend((group["Hostname"], group["ProcessName"]))
    clauses.append("(" + " OR ".join(group_clauses) + ")")
    where = " WHERE " + " AND ".join(clauses)
    from_sql, path_params = _scan_from(paths)
    time_expr = projection["time_expression"]
    sql = (
        f"SELECT *, {time_expr} AS \"Event time (UTC)\" FROM {from_sql}{where} "
        f"ORDER BY {time_expr} DESC NULLS LAST LIMIT ?"
    )
    rows = _run_bounded(con, sql, [*path_params, *params, MAX_DETAIL_ROWS + 1])
    if len(rows) > MAX_DETAIL_ROWS:
        raise ValueError(
            f"Selected groups exceed the {MAX_DETAIL_ROWS:,}-row detail limit. "
            "No partial details were shown; select fewer groups or narrow the filters"
        )
    names = [item[0] for item in con.description]
    return tuple(dict(zip(names, row)) for row in rows)


def transpose_process_details(frame):
    """Rotate loaded fields into rows and show one column per process identity."""
    import pandas as pd

    identity_fields = tuple(field for field in ("Hostname", "PID", "ProcessName") if field in frame.columns)
    if not identity_fields:
        raise ValueError("The loaded details do not contain fields that identify a process")

    def is_missing(value):
        if value is None:
            return True
        try:
            return bool(pd.isna(value))
        except (TypeError, ValueError):
            return False

    def display(value):
        return "(unknown)" if is_missing(value) or str(value).strip() == "" else str(value)

    identities = tuple(
        frame[list(identity_fields)].drop_duplicates().itertuples(index=False, name=None)
    )
    if len(identities) > MAX_TRANSPOSED_PROCESSES:
        raise ValueError(
            f"Transposed comparison supports at most {MAX_TRANSPOSED_PROCESSES} distinct processes; "
            "use raw rows or narrow the filters"
        )

    columns = {}
    for identity in identities:
        parts = tuple(display(value) for value in identity)
        label = " · ".join(parts)
        if label in columns:
            duplicate_number = 2
            while f"{label} ({duplicate_number})" in columns:
                duplicate_number += 1
            label = f"{label} ({duplicate_number})"
        mask = pd.Series(True, index=frame.index)
        for field, value in zip(identity_fields, identity):
            mask &= frame[field].isna() if is_missing(value) else frame[field].eq(value)
        process_rows = frame.loc[mask]
        values_by_field = {}
        for field in frame.columns:
            values = tuple(dict.fromkeys(display(value) for value in process_rows[field] if not is_missing(value)))
            if len(values) > MAX_TRANSPOSED_VALUES_PER_FIELD:
                remainder = len(values) - MAX_TRANSPOSED_VALUES_PER_FIELD
                values = (*values[:MAX_TRANSPOSED_VALUES_PER_FIELD], f"… ({remainder:,} more)")
            values_by_field[field] = " | ".join(values) if values else "(empty)"
        values_by_field["Raw event count"] = str(len(process_rows))
        columns[label] = values_by_field

    result = pd.DataFrame(columns, dtype="string")
    result.index.name = "Field"
    return result.reset_index()


def _timeline_bucket_seconds(start, end):
    duration_seconds = max(1, (end - start).total_seconds())
    return next(
        (seconds for seconds in TIMELINE_BUCKET_SECONDS
         if (duration_seconds + seconds - 1) // seconds + 1 <= MAX_TIMELINE_POINTS),
        TIMELINE_BUCKET_SECONDS[-1],
    )


def summarize_process_snapshot(con, paths, projection, start, end):
    """Aggregate small dashboard metrics and a bounded timeline from local Parquet."""
    from_sql, path_params = _scan_from(paths)
    host_expr = f"nullif(trim(cast({_quoted(projection['host'])} AS VARCHAR)), '')"
    name_column = projection.get("process_name")
    name_expr = (
        f"nullif(trim(cast({_quoted(name_column[0])} AS VARCHAR)), '')"
        if name_column else "NULL::VARCHAR"
    )
    pid_column = projection.get("pid")
    pid_expr = f"nullif(trim(cast({_quoted(pid_column[0])} AS VARCHAR)), '')" if pid_column else "NULL::VARCHAR"
    identity_present = " OR ".join(
        expression != "NULL::VARCHAR" and f"{expression} IS NOT NULL"
        for expression in (pid_expr, name_expr)
    ) or "FALSE"
    identity_expr = (
        f"CASE WHEN ({identity_present}) THEN struct_pack(hostname := coalesce({host_expr}, '(unknown)'), "
        f"pid := {pid_expr}, process_name := {name_expr}) ELSE NULL END"
    )
    time_expr = projection["time_expression"]
    activity_column = projection.get("activity")
    activity_expr = (
        f"nullif(trim(cast({_quoted(activity_column[0])} AS VARCHAR)), '')"
        if activity_column else "NULL::VARCHAR"
    )
    metrics_sql = (
        f"SELECT count(*), count(DISTINCT nullif(trim(cast({_quoted(projection['host'])} AS VARCHAR)), '')), "
        f"count(DISTINCT {identity_expr}), min({time_expr}), max({time_expr}), "
        f"count(DISTINCT {activity_expr}) FROM {from_sql}"
    )
    rows = _run_bounded(con, metrics_sql, path_params)
    row_count, host_count, process_count, first_event, last_event, activity_type_count = rows[0]

    bucket_seconds = _timeline_bucket_seconds(start, end)
    bucket_expr = (
        f"make_timestamp(CAST(floor(epoch({time_expr}) / {bucket_seconds}) "
        f"* {bucket_seconds} * 1000000 AS BIGINT))"
    )
    timeline_sql = (
        f"SELECT {bucket_expr} AS event_bucket, count(*) AS raw_rows FROM {from_sql} "
        f"GROUP BY 1 ORDER BY 1 LIMIT {MAX_TIMELINE_POINTS + 1}"
    )
    timeline_rows = _run_bounded(con, timeline_sql, path_params)
    if len(timeline_rows) > MAX_TIMELINE_POINTS:
        raise ValueError("Local snapshot timeline exceeds its bounded point limit; no partial dashboard was shown")
    start_utc = start.astimezone(UTC).replace(tzinfo=None)
    end_utc = end.astimezone(UTC).replace(tzinfo=None)
    epoch = dt.datetime(1970, 1, 1)
    aligned_start = epoch + dt.timedelta(
        seconds=(int((start_utc - epoch).total_seconds()) // bucket_seconds) * bucket_seconds
    )
    bucket_counts = {row[0]: int(row[1]) for row in timeline_rows}
    timeline = []
    current_bucket = aligned_start
    while current_bucket < end_utc:
        timeline.append({
            "Event time (UTC)": current_bucket,
            "Raw rows": bucket_counts.get(current_bucket, 0),
        })
        current_bucket += dt.timedelta(seconds=bucket_seconds)
        if len(timeline) > MAX_TIMELINE_POINTS:
            raise ValueError("Local snapshot timeline exceeds its bounded point limit; no partial dashboard was shown")
    activity_counts = ()
    if activity_column:
        activity_sql = (
            f"SELECT coalesce({activity_expr}, '(unknown)') AS activity_type, count(*) AS raw_rows "
            f"FROM {from_sql} GROUP BY 1 ORDER BY 2 DESC, 1 LIMIT 9"
        )
        activity_rows = _run_bounded(con, activity_sql, path_params)
        activity_counts = tuple(
            {"Activity type": row[0], "Raw rows": int(row[1])} for row in activity_rows
        )
        remaining = int(row_count) - sum(item["Raw rows"] for item in activity_counts)
        if remaining > 0:
            activity_counts += ({"Activity type": "Other activity types", "Raw rows": remaining},)
    return {
        "row_count": int(row_count),
        "host_count": int(host_count),
        "process_count": int(process_count) if pid_column or name_column else None,
        "first_event": first_event,
        "last_event": last_event,
        "activity_type_count": int(activity_type_count),
        "activity_counts": activity_counts,
        "bucket_seconds": bucket_seconds,
        "timeline": tuple(timeline),
    }


def create_process_snapshot(
    con, paths, projection, destination, start, end, *, hosts=(),
    timeout_seconds=DEFAULT_SNAPSHOT_TIMEOUT_SECONDS,
):
    """Materialize exact UTC-window and optional host matches to one local Parquet file."""
    if (not isinstance(timeout_seconds, int) or isinstance(timeout_seconds, bool)
            or not MIN_SNAPSHOT_TIMEOUT_SECONDS <= timeout_seconds <= MAX_SNAPSHOT_TIMEOUT_SECONDS):
        raise ValueError(
            f"Snapshot materialization timeout must be between {MIN_SNAPSHOT_TIMEOUT_SECONDS} "
            f"and {MAX_SNAPSHOT_TIMEOUT_SECONDS} seconds"
        )
    if not paths:
        raise ValueError("No raw process Parquet files were found in the selected UTC partitions")
    if start.tzinfo is None or end.tzinfo is None or end <= start:
        raise ValueError("Snapshot bounds must be an increasing UTC-aware interval")
    start_utc = start.astimezone(UTC).replace(tzinfo=None)
    end_utc = end.astimezone(UTC).replace(tzinfo=None)
    host_ref = _quoted(projection["host"])
    time_expr = projection["time_expression"]
    clauses = [f"{time_expr} >= CAST(? AS TIMESTAMP)", f"{time_expr} < CAST(? AS TIMESTAMP)"]
    params = [list(paths), start_utc, end_utc]
    host_patterns = _host_glob_regexes(hosts)
    if host_patterns:
        clauses.append(
            "(" + " OR ".join(
                f"regexp_full_match(coalesce(trim(cast({host_ref} AS VARCHAR)), ''), ?, 'i')"
                for _ in host_patterns
            ) + ")"
        )
        params.extend(host_patterns)
    destination = os.path.abspath(os.fspath(destination))
    if not destination.lower().endswith(".parquet"):
        raise ValueError("Local snapshot destination must be a Parquet file")
    target = "'" + destination.replace("'", "''") + "'"
    sql = (
        f"COPY (WITH bounded AS (SELECT * FROM read_parquet(?, union_by_name=true, hive_partitioning=false) "
        f"WHERE {' AND '.join(clauses)} LIMIT {MAX_SNAPSHOT_ROWS + 1}) "
        f"SELECT * FROM bounded) TO {target} (FORMAT PARQUET, COMPRESSION ZSTD)"
    )
    try:
        result = _run_bounded(con, sql, params, limit=timeout_seconds)
        row = result[0] if result else (0,)
        copied_rows = int(row[0])
        if copied_rows > MAX_SNAPSHOT_ROWS:
            try:
                os.remove(destination)
            except OSError:
                pass
            raise ValueError(
                f"Snapshot exceeds the {MAX_SNAPSHOT_ROWS:,}-row limit; narrow the time interval or hosts. "
                "No partial snapshot was retained"
            )
        return copied_rows
    except ValueError:
        try:
            os.remove(destination)
        except OSError:
            pass
        raise
    except Exception:
        try:
            os.remove(destination)
        except OSError:
            pass
        raise ValueError("Filtered raw process data could not be materialized to the local snapshot") from None


def remove_process_snapshot(snapshot):
    """Remove only an app-created telemetry snapshot directory."""
    if not isinstance(snapshot, dict):
        return
    directory = snapshot.get("directory")
    if not isinstance(directory, str) or not os.path.basename(directory).startswith("wintap-telemetry-"):
        return
    if os.path.islink(directory):
        return
    root = os.path.realpath(tempfile.gettempdir())
    resolved = os.path.realpath(directory)
    if os.path.dirname(resolved) != root or not os.path.basename(resolved).startswith("wintap-telemetry-"):
        return
    shutil.rmtree(resolved, ignore_errors=True)


def discover_process_files(con, settings, start, end):
    """Use exact latest-hour partition prefixes and the standard file cap."""
    hours = partition_count(start, end)
    if hours == 0:
        raise ValueError("Select at least one UTC hour partition")
    if hours > MAX_PARTITION_HOURS:
        raise ValueError(
            f"Partition discovery exceeds the {MAX_PARTITION_HOURS:,}-hour resource limit; "
            "narrow the partition window. No partial results were shown"
        )
    discovered = discover_files(
        con, settings, start, end, max_files=MAX_S3_FILES, event_types=("raw_process",)
    )
    return discovered.get("raw_process", ())

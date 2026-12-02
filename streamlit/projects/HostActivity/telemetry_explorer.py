"""Bounded raw_process point queries for the Telemetry Explorer view."""
from __future__ import annotations

import datetime as dt
import re
import threading

import queries
from s3_source import MAX_S3_FILES, discover_files, partition_count


DEFAULT_PARTITIONS = 2
MAX_SUMMARY_GROUPS = 20_000
MAX_DETAIL_ROWS = 2_000
MAX_PARTITION_HOURS = 10_000
QUERY_TIMEOUT_SECONDS = 120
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


def _where_clauses(projection, *, hosts=(), pid="", process_name="", args="", username=""):
    clauses = []
    params = []
    host_column = _quoted(projection["host"])
    if hosts:
        clauses.append(f"nullif(trim(cast({host_column} AS VARCHAR)), '') IN ({', '.join('?' for _ in hosts)})")
        params.extend(hosts)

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


def query_summary(con, paths, projection, *, hosts=(), pid="", process_name="", args="", username=""):
    clauses, params = _where_clauses(
        projection, hosts=hosts, pid=pid, process_name=process_name, args=args, username=username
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


def query_details(con, paths, projection, group, *, hosts=(), pid="", process_name="", args="", username=""):
    clauses, params = _where_clauses(
        projection, hosts=hosts, pid=pid, process_name=process_name, args=args, username=username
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

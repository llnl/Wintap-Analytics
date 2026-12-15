"""Standalone metadata-first host activity dashboard; launch with Streamlit."""
from __future__ import annotations

import datetime as dt
import tempfile
import time
from dataclasses import replace
from pathlib import Path

import altair as alt
import pandas as pd
import streamlit as st
import telemetry_explorer

from file_metadata import aggregate_file_metadata
from host_inventory import (
    _sampled_hours,
    discover_host_inventory_files,
    format_host_event_time,
    host_os_label,
    full_outer_join_hosts,
    load_ec2_instances,
    load_latest_hosts,
    MAX_HOST_INVENTORY_FILES,
    MAX_HOST_INVENTORY_ROOTS,
    open_ec2_client,
    summarize_runtime_receipt,
)
from partition_status import discover_partition_status
from queries import EVENT_LABELS, aggregate_family, inspect_family
from s3_source import (
    RAW_EVENT_TYPES,
    discover_files,
    discover_object_metadata,
    load_settings,
    open_connection,
    open_metadata_client,
    partition_count,
)
from status_views import LIVE_WARNING, render as render_status_view
from telemetry_explorer import (
    MAX_DETAIL_ROWS,
    MAX_DETAIL_GROUPS,
    DEFAULT_SNAPSHOT_TIMEOUT_SECONDS,
    MAX_SNAPSHOT_TIMEOUT_SECONDS,
    MAX_USERNAME_OPTIONS,
    MIN_SNAPSHOT_TIMEOUT_SECONDS,
    configure_connection,
    create_process_snapshot,
    distinct_process_usernames,
    discover_process_files,
    inspect_process_schema,
    query_details_for_groups,
    query_summary,
    remove_process_snapshot,
    summarize_process_snapshot,
    transpose_process_details,
)


UTC = dt.timezone.utc


def _start_telemetry_duckdb_ui(snapshot_path):
    return telemetry_explorer.start_duckdb_ui(snapshot_path)


def _stop_telemetry_duckdb_ui():
    connection = st.session_state.pop("telemetry_duckdb_ui_connection", None)
    if connection is not None:
        telemetry_explorer.stop_duckdb_ui(connection)
    st.session_state.pop("telemetry_duckdb_ui_snapshot_path", None)
    st.session_state.pop("telemetry_duckdb_ui_url", None)


def _reset_telemetry_username_filter():
    st.session_state["telemetry_username"] = "All usernames"


def _ensure_snapshot_username_options(snapshot):
    """Backfill dropdown options for snapshots created before username options were cached."""
    if not snapshot or "username_options" in snapshot or not snapshot.get("path"):
        return snapshot
    con = None
    try:
        import duckdb

        con = duckdb.connect(database=":memory:")
        configure_connection(con)
        paths = (snapshot["path"],)
        projection = inspect_process_schema(con, paths)
        options, truncated = distinct_process_usernames(con, paths, projection)
        updated = {
            **snapshot,
            "username_options": options,
            "username_options_truncated": truncated,
        }
        st.session_state["telemetry_local_snapshot"] = updated
        if st.session_state.get("telemetry_username", "All usernames") not in {
            "All usernames", *options
        }:
            st.session_state["telemetry_username"] = "All usernames"
        return updated
    except Exception:
        updated = {
            **snapshot,
            "username_options": (),
            "username_options_truncated": False,
            "username_options_error": "Username options could not be loaded from the local snapshot.",
        }
        st.session_state["telemetry_local_snapshot"] = updated
        return updated
    finally:
        if con is not None:
            con.close()


def _iso(value):
    return value.isoformat() if hasattr(value, "isoformat") else value


def _window_bounds(range_mode, *, now=None, start_day=None, start_hour=None, end_day=None, end_hour=None):
    if range_mode == "Last 12 hours":
        end = now or dt.datetime.now(UTC)
        return end - dt.timedelta(hours=12), end
    if range_mode != "Custom dayPK/hourPK range":
        raise ValueError("Select a supported time range")
    if start_day is None or start_hour is None or end_day is None or end_hour is None:
        raise ValueError("Select both the first and last UTC dayPK/hourPK partitions")
    start = dt.datetime.combine(start_day, dt.time(int(start_hour), tzinfo=UTC))
    last_hour = dt.datetime.combine(end_day, dt.time(int(end_hour), tzinfo=UTC))
    if last_hour < start:
        raise ValueError("The last dayPK/hourPK partition must not be before the first")
    # The selected end partition is inclusive; all processing uses [start, end).
    try:
        return start, last_hour + dt.timedelta(hours=1)
    except OverflowError:
        raise ValueError("The selected last partition is outside the supported UTC date range") from None


def _render_environment_info(settings):
    st.subheader("Activity source environment")
    if settings is None:
        st.info("Source settings are unavailable or invalid.")
        return
    region_name = settings.region_env_name
    if region_name == "(unset)":
        region_name = "AWS_DEFAULT_REGION / AWS_REGION"
    lines = [
        f"- `{settings.dataset_env_name}`: `{settings.dataset_root}`",
        f"- `AWS_PROFILE`: `{settings.profile or '(default credential chain)'}`",
        f"- `{region_name}`: `{settings.region or '(unset)'}`",
        f"- `AWS_ENDPOINT_URL`: `{settings.endpoint_url or '(AWS default endpoint)'}`",
        f"- `DUCKDB_USE_SSL`: `{str(settings.use_ssl).lower()}`",
        "- Credential values: hidden",
    ]
    st.info("\n".join(lines))


def _render_partition_chart(cells, event_types, days):
    event_labels = [EVENT_LABELS.get(event, event) for event in event_types]
    rows = pd.DataFrame([
        {
            "Event type": EVENT_LABELS.get(cell.event_type, cell.event_type),
            "event_type": cell.event_type,
            "Day": cell.day.isoformat(),
            "Compaction": cell.compaction_ratio,
            "Compacted hours": cell.compacted_hours,
            "Raw hours": cell.raw_hours,
            "Overlap hours": cell.overlap_hours,
            "Observed hours": cell.observed_hours,
        }
        for cell in cells
    ])
    chart = (
        alt.Chart(rows)
        .transform_filter("datum['Observed hours'] > 0")
        .mark_rect(stroke="#ffffff", strokeWidth=1)
        .encode(
            x=alt.X(
                "Day:N",
                title="UTC day",
                sort=[day.isoformat() for day in days],
                scale=alt.Scale(domain=[day.isoformat() for day in days]),
            ),
            y=alt.Y(
                "Event type:N",
                title="Event type",
                scale=alt.Scale(domain=event_labels),
            ),
            color=alt.Color(
                "Compaction:Q",
                title="Compacted / 24 hours",
                scale=alt.Scale(domain=[0, 1], range=["#d73027", "#1a9850"]),
                legend=alt.Legend(format=".0%"),
            ),
            tooltip=[
                alt.Tooltip("Event type:N"),
                alt.Tooltip("Day:N"),
                alt.Tooltip("Compaction:Q", format=".1%"),
                alt.Tooltip("Compacted hours:Q"),
                alt.Tooltip("Raw hours:Q"),
                alt.Tooltip("Overlap hours:Q"),
                alt.Tooltip("Observed hours:Q"),
            ],
        )
        .properties(height=max(180, len(event_types) * 28), width=max(720, len(days) * 22))
    )
    st.altair_chart(chart, width="stretch")


def _render_partition_view(settings):
    st.subheader("Partition compaction overview")
    st.warning(
        "Live diagnostic — S3 presence can change during compaction. This is an availability overview, "
        "not migration or completeness evidence."
    )
    now = dt.datetime.now(UTC)
    default_end = now.date() - dt.timedelta(days=1)
    default_start = default_end - dt.timedelta(days=41)
    with st.sidebar:
        st.subheader("Partition overview")
        start_day = st.date_input("First UTC day", value=default_start, key="partition_start_day")
        end_day = st.date_input("Last UTC day", value=default_end, key="partition_end_day")
        if end_day < start_day:
            st.error("The last UTC day must not be before the first")
            return
        start = dt.datetime.combine(start_day, dt.time.min, tzinfo=UTC)
        end = dt.datetime.combine(end_day + dt.timedelta(days=1), dt.time.min, tzinfo=UTC)
        range_key = f"{start.isoformat()}/{end.isoformat()}"
        refresh = st.button("Refresh partition overview", type="primary", width="stretch")

    if refresh:
        refresh_started = time.perf_counter()
        status = st.status("Refreshing partition overview", expanded=True)
        client = None
        try:
            status.write("Listing event families under raw_sensor/ and compacted/…")
            client = open_metadata_client(settings)
            cells = discover_partition_status(client, settings, start, end)
            event_types = tuple(dict.fromkeys(cell.event_type for cell in cells))
            st.session_state["partition_snapshot"] = {
                "settings_fingerprint": settings.fingerprint,
                "range_key": range_key,
                "start": start.isoformat(),
                "end": end.isoformat(),
                "event_types": event_types,
                "cells": cells,
                "elapsed_seconds": time.perf_counter() - refresh_started,
                "error": None,
            }
            status.update(label="Partition overview ready", state="complete")
        except Exception:
            st.session_state.pop("partition_snapshot", None)
            status.update(label="Partition overview failed", state="error")
            st.error("S3 partition survey failed; check read/list access and narrow the date range if needed.")
        finally:
            if client is not None:
                client.close()

    snapshot = st.session_state.get("partition_snapshot")
    if snapshot is None:
        st.info("Select a UTC day range and click **Refresh partition overview**.")
        return
    if snapshot.get("settings_fingerprint") != settings.fingerprint or snapshot.get("range_key") != range_key:
        st.info("The selected source or date range changed. Refresh the partition overview.")
        return
    cells = snapshot["cells"]
    event_types = snapshot["event_types"]
    days = tuple(start.date() + dt.timedelta(days=offset) for offset in range((end.date() - start.date()).days))
    st.caption(
        f"UTC days: {start:%Y-%m-%d} – {(end - dt.timedelta(days=1)):%Y-%m-%d} · "
        f"{len(event_types)} event types · refreshed in {snapshot['elapsed_seconds']:.1f}s"
    )
    if not event_types:
        st.info("No event-type partitions were found in either raw_sensor/ or compacted/ for this range.")
        return
    _render_partition_chart(cells, event_types, days)
    st.caption(
        "Color is compacted hours / 24. Raw-only hours count as 0%; compacted/raw overlap counts as compacted "
        "and is shown in the tooltip. Blank cells have no raw or compacted hour present."
    )


def _render_host_inventory(settings):
    st.subheader("Latest host inventory")
    st.caption(
        "A quick point-in-time-ish version overview from raw_host. For the selected UTC range, "
        "the refresh reads the first and last N hourPK partitions (overlap is de-duplicated), "
        "then keeps one latest record per hostname. It is sampled, not a complete range inventory."
    )
    st.warning(
        "Wintap version is the value currently reported in raw_host, not a verified build or source-tag identity. "
        "The sensor assembly version is frozen across the 7.0 line; see the sensor-versioning TODO."
    )
    if settings is None:
        st.info("Configure the raw_sensor dataset and AWS access before refreshing host inventory.")
        return
    with st.sidebar:
        st.subheader("Host inventory range")
        range_mode = st.radio(
            "Time range",
            ("Last 12 hours", "Custom dayPK/hourPK range"),
            key="host_inventory_range_mode",
        )
        now = dt.datetime.now(UTC)
        range_values = {}
        if range_mode == "Custom dayPK/hourPK range":
            hour_options = tuple(f"{hour:02d}" for hour in range(24))
            default_end_hour = now.replace(minute=0, second=0, microsecond=0)
            default_start_hour = default_end_hour - dt.timedelta(hours=11)
            range_values["start_day"] = st.date_input(
                "First dayPK (UTC)", value=default_start_hour.date(),
                min_value=dt.date.min, max_value=dt.date.max,
                key="host_inventory_start_day",
            )
            range_values["start_hour"] = st.selectbox(
                "First hourPK (UTC)", hour_options, index=default_start_hour.hour,
                key="host_inventory_start_hour",
            )
            range_values["end_day"] = st.date_input(
                "Last dayPK (UTC)", value=default_end_hour.date(),
                min_value=dt.date.min, max_value=dt.date.max,
                key="host_inventory_end_day",
            )
            range_values["end_hour"] = st.selectbox(
                "Last hourPK (UTC)", hour_options, index=default_end_hour.hour,
                key="host_inventory_end_hour",
            )
        sample_hours = st.number_input(
            "Hour partitions per edge", min_value=1, max_value=10, value=5, step=1,
            key="host_inventory_sample_hours",
            help="Sample this many hourPK partitions from the start and end of the selected range.",
        )
        range_error = None
        try:
            start, end = _window_bounds(range_mode, now=now, **range_values)
            if end - start > dt.timedelta(days=366):
                raise ValueError("Host inventory ranges are limited to 366 days")
            range_key = (
                f"{range_mode}/{sample_hours}"
                if range_mode == "Last 12 hours"
                else f"{range_mode}/{start.isoformat()}/{end.isoformat()}/{sample_hours}"
            )
            sampled_hours = _sampled_hours(start, end, int(sample_hours))
        except (TypeError, ValueError) as exc:
            start = end = None
            range_key = None
            sampled_hours = ()
            range_error = str(exc)
        if range_error:
            st.error(range_error)
        else:
            st.caption(
                f"Samples {len(sampled_hours)} of {int((end - start).total_seconds() // 3600)} UTC hour partitions; "
                "first and last edges, with overlap removed."
            )
    refresh = st.button(
        "Refresh host inventory", type="primary", width="stretch",
        key="refresh_host_inventory", disabled=range_error is not None,
    )
    if refresh:
        status = st.status("Refreshing host inventory", expanded=True)
        con = None
        client = None
        ec2_client = None
        owned_connections = []
        try:
            status.write("Listing EC2 instances across their configured and tagged data prefixes…")
            ec2_client = open_ec2_client(settings)
            instances = load_ec2_instances(ec2_client, settings)
            ec2_client.close()
            ec2_client = None
            roots = tuple(dict.fromkeys((
                settings.raw_sensor_root.rstrip("/"),
                *(instance["RawSensorRoot"] for instance in instances),
            )))
            if len(roots) > MAX_HOST_INVENTORY_ROOTS:
                raise ValueError(
                    f"EC2 inventory refers to more than {MAX_HOST_INVENTORY_ROOTS} distinct sensor data prefixes; "
                    "no partial inventory was shown."
                )
            client = open_metadata_client(settings)
            paths_by_root = {}
            for root in roots:
                source_settings = replace(settings, raw_sensor_root=root)
                status.write(f"Listing raw_host files in {len(sampled_hours)} sampled hourPK partitions…")
                paths_by_root[root] = discover_host_inventory_files(
                    client, source_settings, start, end,
                    sample_hours=int(sample_hours),
                    max_files=max(1, MAX_HOST_INVENTORY_FILES - sum(len(p) for p in paths_by_root.values())),
                )
                if sum(len(paths) for paths in paths_by_root.values()) > MAX_HOST_INVENTORY_FILES:
                    raise ValueError("Host inventory file limit exceeded across all data prefixes; no partial results were shown.")
            client.close()
            client = None
            total_files = sum(len(paths) for paths in paths_by_root.values())
            raw_hosts_by_root = {}
            for root, paths in paths_by_root.items():
                if not paths:
                    raw_hosts_by_root[root] = ()
                    continue
                status.write(f"Selecting latest host rows from {len(paths):,} files under a configured data prefix…")
                source_settings = replace(settings, raw_sensor_root=root)
                source_connection = open_connection(source_settings)
                owned_connections.append(source_connection)
                try:
                    raw_hosts_by_root[root] = load_latest_hosts(source_connection, paths)
                finally:
                    source_connection.close()
            hosts_by_name_and_root = {}
            for root, raw_hosts in raw_hosts_by_root.items():
                for host in raw_hosts:
                    safe_host = {
                        key: value for key, value in host.items()
                        if key != "RuntimeCapabilitiesJson"
                    } | {
                        "RuntimeCapabilitiesSummary": summarize_runtime_receipt(host.get("RuntimeCapabilitiesJson")),
                        "SensorDataSource": "EC2 prefix override" if root != settings.raw_sensor_root.rstrip("/") else "Configured dataset",
                        "SensorDataRoot": root,
                    }
                    key = (str(host.get("Hostname") or "").strip().casefold(), root)
                    current = hosts_by_name_and_root.get(key)
                    if current is None or (host.get("EventTime") or 0, host.get("ReceiveTime") or 0) > (
                        current.get("EventTime") or 0, current.get("ReceiveTime") or 0
                    ):
                        hosts_by_name_and_root[key] = safe_host
            hosts = tuple(hosts_by_name_and_root.values())
            joined_rows = full_outer_join_hosts(instances, hosts)
            st.session_state["host_inventory_snapshot"] = {
                "settings_fingerprint": settings.fingerprint,
                "range_key": range_key,
                "start": start.isoformat(),
                "end": end.isoformat(),
                "sampled_hours": tuple(hour.isoformat() for hour in sampled_hours),
                "sample_hours": int(sample_hours),
                "source_files": total_files,
                "hosts": hosts,
                "instances": instances,
                "joined_rows": joined_rows,
                "data_roots": roots,
                "elapsed_seconds": 0,
                "error": None,
            }
            status.update(label="Host inventory ready", state="complete", expanded=False)
        except (RuntimeError, ValueError) as exc:
            st.session_state.pop("host_inventory_snapshot", None)
            status.update(label="Host inventory unavailable", state="error", expanded=False)
            st.error(str(exc))
        except Exception:
            st.session_state.pop("host_inventory_snapshot", None)
            status.update(label="Host inventory unavailable", state="error", expanded=False)
            st.error("Host inventory refresh failed; no partial results were shown.")
        finally:
            if ec2_client is not None:
                try:
                    ec2_client.close()
                except Exception:
                    st.warning("EC2 inventory client did not close cleanly.")
            if client is not None:
                try:
                    client.close()
                except Exception:
                    st.warning("S3 inventory listing client did not close cleanly.")
            for source_connection in owned_connections:
                try:
                    source_connection.close()
                except Exception:
                    st.warning("Host inventory was read, but DuckDB did not close cleanly.")

            if con is not None:
                try:
                    con.close()
                except Exception:
                    st.warning("Host inventory was read, but DuckDB did not close cleanly.")

    snapshot = st.session_state.get("host_inventory_snapshot")
    if snapshot is None:
        st.info("Click **Refresh host inventory** to load the latest raw_host record for each host.")
        return
    if snapshot.get("settings_fingerprint") != settings.fingerprint:
        st.info("The source configuration changed. Refresh host inventory before viewing this snapshot.")
        return
    if snapshot.get("range_key") != range_key:
        st.info("The selected time range or sample size changed. Refresh host inventory before viewing this snapshot.")
        return

    hosts = snapshot["hosts"]
    sampled_labels = ", ".join(
        dt.datetime.fromisoformat(value).strftime("%Y-%m-%d %H:00Z")
        for value in snapshot["sampled_hours"]
    )
    st.caption(
        f"{len(hosts):,} hosts · {snapshot['source_files']:,} sampled raw_host files · "
        f"{len(snapshot['sampled_hours'])} hourPKs: {sampled_labels}"
    )
    if not hosts:
        st.info("No sensor host records were found in the configured or EC2-tagged raw_host sources.")
    else:
        grouped = {}
        for host in hosts:
            key = (
                host_os_label(host.get("OS"), host["RuntimeCapabilitiesSummary"]),
                host.get("OSVersion") or "(unknown)",
                host.get("WintapVersion") or "(unknown)",
                host.get("ETLVersion") or "(unknown)",
            )
            grouped[key] = grouped.get(key, 0) + 1
        overview = pd.DataFrame([
            {
                "OS": os_name,
                "OS version": os_version,
                "Reported Wintap version": sensor_version,
                "ETL version": etl_version,
                "Hosts": count,
            }
            for (os_name, os_version, sensor_version, etl_version), count in sorted(grouped.items())
        ])
        st.dataframe(
            overview,
            hide_index=True,
            alt="Latest sampled host counts grouped by operating system and reported Wintap and ETL versions",
        )

    joined = pd.DataFrame(snapshot.get("joined_rows", ()))
    st.subheader("EC2 instances and sensor-reported hosts")
    st.caption(
        "Full outer join: EC2-only rows are possible instrumentation/reporting gaps, "
        "sensor-only rows may be stale or outside EC2 scope, and ambiguous rows need name validation. "
        "A sensor prefix override is a relative prefix within the configured bucket; raw_sensor/ is appended."
    )
    st.dataframe(
        joined,
        hide_index=True,
        alt="All EC2 instances and sampled sensor hosts, including unmatched and ambiguous rows",
    )

    if not hosts:
        return
    host_options = {}
    for index, host in enumerate(hosts):
        hostname = str(host.get("Hostname") or "(unknown)")
        source = str(host.get("SensorDataSource") or "Configured dataset")
        prefix = str(host.get("SensorDataRoot") or "")
        label = f"{hostname} · {source}"
        if sum(
            str(other.get("Hostname") or "(unknown)") == hostname
            and str(other.get("SensorDataSource") or "Configured dataset") == source
            for other in hosts
        ) > 1:
            label += f" · {prefix.rsplit('/', 1)[0].rsplit('/', 1)[-1] or index}"
        while label in host_options:
            label += f" · {index}"
        host_options[label] = host
    selected_label = st.selectbox(
        "Host details", tuple(host_options), key="host_inventory_detail"
    )
    selected = host_options.get(selected_label)
    if selected is None:
        return
    selected_name = str(selected.get("Hostname") or "(unknown)")
    selected_os = host_os_label(selected.get("OS"), selected["RuntimeCapabilitiesSummary"])
    st.text(
        f"Host: {selected_name} · OS: {selected_os} "
        f"{selected.get('OSVersion') or ''} · Reported Wintap: {selected.get('WintapVersion') or '(unknown)'} · "
        f"ETL: {selected.get('ETLVersion') or '(unknown)'}"
    )
    st.text(
        f"Architecture: {selected.get('Arch') or '(unknown)'} · "
        f"Processors: {selected.get('ProcessorCount') if selected.get('ProcessorCount') is not None else '(unknown)'} · "
        f"Latest host event: {format_host_event_time(selected.get('EventTime'))}"
    )
    receipt = selected["RuntimeCapabilitiesSummary"]
    st.markdown("**Startup capability summary**")
    if not receipt["available"]:
        st.caption(receipt["reason"])
    else:
        st.caption(
            f"{receipt.get('platform') or 'platform unknown'} / {receipt.get('architecture') or 'architecture unknown'} · "
            f"schema {receipt.get('schema_version') or 'unknown'} · "
            f"{receipt.get('instrumentation') or 'instrumentation unknown'} · "
            f"{receipt.get('phase') or 'phase unknown'}"
        )
        counts = receipt["sensor_status_counts"]
        if counts:
            status_text = " · ".join(f"{status}: {count}" for status, count in sorted(counts.items()))
            st.write("Sensor startup statuses — " + status_text)
        if receipt["sensors"]:
            st.text("; ".join(receipt["sensors"]))
            if receipt["sensors_truncated"]:
                st.caption(f"Showing the first {len(receipt['sensors'])} sensors only.")


def _render_telemetry_explorer(settings):
    st.subheader("Telemetry Explorer")
    st.caption(
        "First snapshot raw_process observations for an exact UTC interval and selected hosts; "
        "then run repeated queries against that local Parquet snapshot. Discovery uses whole hourPK partitions."
    )
    if settings is None:
        st.info("Configure the raw_sensor dataset and AWS access before creating a telemetry snapshot.")
        return

    control_snapshot = _ensure_snapshot_username_options(
        st.session_state.get("telemetry_local_snapshot")
    ) or {}
    username_options = tuple(control_snapshot.get("username_options", ()))
    username_options_truncated = bool(control_snapshot.get("username_options_truncated", False))

    now = dt.datetime.now(UTC)
    default_end = now.replace(tzinfo=None, second=0, microsecond=0)
    default_start = (now - dt.timedelta(minutes=30)).replace(tzinfo=None, second=0, microsecond=0)
    with st.sidebar:
        st.subheader("1. Create local snapshot")
        snapshot_start_value = st.datetime_input(
            "Snapshot start (UTC)", value=default_start, key="telemetry_snapshot_start", step=60
        )
        snapshot_end_value = st.datetime_input(
            "Snapshot end (UTC)", value=default_end, key="telemetry_snapshot_end", step=60
        )
        host_options = tuple(sorted(
            set(st.session_state.get("telemetry_host_options", ()))
            | set(st.query_params.get_all("telemetry_hosts"))
        ))
        selected_hosts = st.multiselect(
            "Hostnames",
            host_options,
            key="telemetry_hosts",
            accept_new_options=True,
            bind="query-params",
            persist_state="session",
            help=(
                "Choose discovered hosts or type a hostname substring; matches are case-insensitive "
                "and use implicit wildcards on both sides. Leaving this empty snapshots all hosts."
            ),
        )
        snapshot_timeout = st.slider(
            "Snapshot build timeout (seconds)",
            min_value=MIN_SNAPSHOT_TIMEOUT_SECONDS,
            max_value=MAX_SNAPSHOT_TIMEOUT_SECONDS,
            value=DEFAULT_SNAPSHOT_TIMEOUT_SECONDS,
            step=30,
            key="telemetry_snapshot_timeout",
            help="Maximum time for DuckDB to filter source Parquet and write the local snapshot.",
        )
        if not selected_hosts:
            st.warning("No hosts selected: the local snapshot will include every host in the chosen UTC interval.")
        snapshot_button = st.button(
            "Create / refresh local snapshot", type="primary", width="stretch",
            key="telemetry_snapshot", on_click=_reset_telemetry_username_filter,
        )
        clear_button = st.button(
            "Clear local snapshot", width="stretch", key="telemetry_clear_snapshot",
            on_click=_reset_telemetry_username_filter,
        )
        st.caption("This step lists and reads S3 once. Exact UTC bounds select rows; discovery uses intersecting whole hourPK partitions.")
        st.subheader("2. Query local snapshot")
        pid_filter = st.text_input("PID", key="telemetry_pid", placeholder="Exact PID or glob pattern")
        process_filter = st.text_input("Process name", key="telemetry_process_name", placeholder="Supports * and ?")
        args_filter = st.text_input("Args / command line", key="telemetry_args", placeholder="Supports * and ?")
        user_options = ("All usernames", *username_options)
        selected_username = st.selectbox(
            "User name",
            user_options,
            key="telemetry_username",
            help="Choose one username from the current local snapshot, or leave the filter at All usernames.",
            disabled=not username_options,
        )
        if username_options_truncated:
            st.caption(f"Username list is limited to the first {MAX_USERNAME_OPTIONS:,} distinct values.")
        if control_snapshot.get("username_options_error"):
            st.caption(control_snapshot["username_options_error"])
        search = st.button("Search local snapshot", width="stretch", key="telemetry_search")
        st.caption("Filter edits and local searches do not access S3.")

    if clear_button:
        _stop_telemetry_duckdb_ui()
        remove_process_snapshot(st.session_state.pop("telemetry_local_snapshot", None))
        st.session_state.pop("telemetry_explorer_snapshot", None)
        st.session_state.pop("telemetry_detail_snapshot", None)
        st.session_state.pop("telemetry_snapshot_error", None)

    if snapshot_start_value is None or snapshot_end_value is None:
        st.error("Set both snapshot interval boundaries.")
        return
    start = snapshot_start_value.replace(tzinfo=UTC)
    end = snapshot_end_value.replace(tzinfo=UTC)
    if end <= start:
        st.error("Snapshot end must be after snapshot start.")
        return
    range_key = f"{start.isoformat()}/{end.isoformat()}"
    filters = {
        "hosts": tuple(str(value) for value in selected_hosts),
        "pid": pid_filter.strip(),
        "process_name": process_filter.strip(),
        "args": args_filter.strip(),
        "username": "" if selected_username == "All usernames" else selected_username,
        "username_exact": selected_username != "All usernames",
    }
    query_key = (
        settings.fingerprint,
        range_key,
        filters["hosts"],
        filters["pid"],
        filters["process_name"],
        filters["args"],
        filters["username"],
        filters["username_exact"],
    )

    if snapshot_button:
        st.session_state.pop("telemetry_snapshot_error", None)
        new_snapshot = None
        temp_dir = None
        con = None
        started = time.perf_counter()
        discovery_seconds = 0.0
        materialization_seconds = 0.0
        status = st.status("Creating local raw_process snapshot", expanded=True)
        try:
            status.write("Listing raw_process files in the intersecting UTC hourPK partitions…")
            con = open_connection(settings)
            configure_connection(con)
            discovery_started = time.perf_counter()
            paths = discover_process_files(con, settings, start, end)
            discovery_seconds = time.perf_counter() - discovery_started
            row_count = 0
            snapshot_bytes = 0
            local_path = ""
            if paths:
                status.write(f"Inspecting schemas for {len(paths):,} raw_process objects…")
                projection = inspect_process_schema(con, paths)
                temp_dir = tempfile.mkdtemp(prefix="wintap-telemetry-")
                local_path = str(Path(temp_dir) / "raw_process_snapshot.parquet")
                status.write("Filtering to the exact UTC interval and hostname matches, then writing local Parquet…")
                materialize_started = time.perf_counter()
                row_count = create_process_snapshot(
                    con, paths, projection, local_path, start, end,
                    hosts=filters["hosts"], timeout_seconds=snapshot_timeout,
                )
                materialization_seconds = time.perf_counter() - materialize_started
                snapshot_bytes = Path(local_path).stat().st_size
                dashboard_started = time.perf_counter()
                snapshot_con = None
                try:
                    import duckdb

                    snapshot_con = duckdb.connect(database=":memory:")
                    configure_connection(snapshot_con)
                    local_projection = inspect_process_schema(snapshot_con, (local_path,))
                    dashboard = summarize_process_snapshot(
                        snapshot_con, (local_path,), local_projection, start, end
                    )
                    username_options, username_options_truncated = distinct_process_usernames(
                        snapshot_con, (local_path,), local_projection
                    )
                finally:
                    if snapshot_con is not None:
                        snapshot_con.close()
                dashboard_seconds = time.perf_counter() - dashboard_started
            else:
                dashboard = {
                    "row_count": 0,
                    "host_count": 0,
                    "process_count": 0,
                    "first_event": None,
                    "last_event": None,
                    "activity_type_count": 0,
                    "activity_counts": (),
                    "bucket_seconds": None,
                    "timeline": (),
                }
                username_options = ()
                username_options_truncated = False
                dashboard_seconds = 0.0
            new_snapshot = {
                "directory": temp_dir or "",
                "path": local_path,
                "settings_fingerprint": settings.fingerprint,
                "snapshot_key": (settings.fingerprint, range_key, filters["hosts"]),
                "start": start.isoformat(),
                "end": end.isoformat(),
                "hosts": filters["hosts"],
                "source_file_count": len(paths),
                "row_count": row_count,
                "dashboard": dashboard,
                "username_options": username_options,
                "username_options_truncated": username_options_truncated,
                "dashboard_seconds": dashboard_seconds,
                "snapshot_bytes": snapshot_bytes,
                "discovery_seconds": discovery_seconds,
                "materialization_seconds": materialization_seconds,
                "elapsed_seconds": 0,
            }
            status.update(label="Local snapshot created", state="complete", expanded=False)
        except (RuntimeError, ValueError) as exc:
            st.session_state["telemetry_snapshot_error"] = str(exc)
            status.update(label="Local snapshot unavailable", state="error", expanded=False)
        except Exception:
            st.session_state["telemetry_snapshot_error"] = "Snapshot failed unexpectedly; no partial copy was retained. Check local app logs."
            status.update(label="Local snapshot unavailable", state="error", expanded=False)
        finally:
            if con is not None:
                try:
                    con.close()
                except Exception:
                    close_warning = "Snapshot completed, but the S3 DuckDB connection did not close cleanly."
                else:
                    close_warning = None
            else:
                close_warning = None
        if new_snapshot is None and temp_dir:
            remove_process_snapshot({"directory": temp_dir})
        if new_snapshot is not None:
            new_snapshot["elapsed_seconds"] = round(time.perf_counter() - started, 1)
            _stop_telemetry_duckdb_ui()
            remove_process_snapshot(st.session_state.get("telemetry_local_snapshot"))
            st.session_state["telemetry_local_snapshot"] = new_snapshot
            st.session_state.pop("telemetry_snapshot_error", None)
            st.session_state.pop("telemetry_explorer_snapshot", None)
            st.session_state.pop("telemetry_detail_snapshot", None)
            if close_warning:
                st.warning(close_warning)
            st.rerun()

    snapshot = st.session_state.get("telemetry_local_snapshot")
    if snapshot is None:
        error = st.session_state.get("telemetry_snapshot_error")
        if error:
            st.error(error)
        st.info("Choose an exact UTC interval and optional hosts, then create a local snapshot before querying.")
        return
    refresh_error = st.session_state.get("telemetry_snapshot_error")
    if refresh_error:
        st.warning(f"Snapshot refresh failed; the previous local snapshot was retained: {refresh_error}")
    current_snapshot_key = (settings.fingerprint, range_key, filters["hosts"])
    if snapshot.get("snapshot_key") != current_snapshot_key:
        st.warning("The source, interval, or hosts differ from the existing local snapshot. Refresh the snapshot to apply these choices.")
        return
    if snapshot["row_count"] == 0:
        st.info(f"Snapshot complete: {snapshot['source_file_count']:,} source objects, no rows in the exact interval/host selection.")
        return
    st.caption(
        f"Local snapshot: {snapshot['row_count']:,} rows from {snapshot['source_file_count']:,} S3 objects · "
        f"UTC {start:%Y-%m-%d %H:%M} – {end:%Y-%m-%d %H:%M} · "
        f"listed in {snapshot['discovery_seconds']:.1f}s · copied in {snapshot['materialization_seconds']:.1f}s · "
        f"total {snapshot['elapsed_seconds']:.1f}s · {snapshot['snapshot_bytes'] / (1024 * 1024):,.2f} MiB local Parquet"
    )
    ui_connection = st.session_state.get("telemetry_duckdb_ui_connection")
    ui_snapshot_path = st.session_state.get("telemetry_duckdb_ui_snapshot_path")
    if ui_connection is not None and ui_snapshot_path != snapshot["path"]:
        _stop_telemetry_duckdb_ui()
        ui_connection = None
    if ui_connection is None:
        if st.button(
            "Launch DuckDB UI",
            key="telemetry_launch_duckdb_ui",
            icon=":material/open_in_new:",
            help="Opens DuckDB's local browser UI with this snapshot available as raw_process_snapshot.",
        ):
            try:
                ui_connection, ui_url = _start_telemetry_duckdb_ui(snapshot["path"])
            except Exception as exc:
                st.error(f"DuckDB UI could not start: {exc}")
            else:
                st.session_state["telemetry_duckdb_ui_connection"] = ui_connection
                st.session_state["telemetry_duckdb_ui_snapshot_path"] = snapshot["path"]
                st.session_state["telemetry_duckdb_ui_url"] = ui_url
                st.success("DuckDB UI started for the local snapshot. It stays available while this app session remains open.")
                if ui_url:
                    st.link_button("Open DuckDB UI", ui_url, icon=":material/open_in_new:")
    else:
        ui_url = st.session_state.get("telemetry_duckdb_ui_url")
        if ui_url:
            st.link_button("Open DuckDB UI", ui_url, icon=":material/open_in_new:")
        else:
            st.caption("DuckDB UI is running for this local snapshot in the browser opened at launch.")
        if st.button("Stop DuckDB UI", key="telemetry_stop_duckdb_ui", icon=":material/stop:"):
            _stop_telemetry_duckdb_ui()
            st.success("DuckDB UI stopped.")
    st.caption("The UI extension may need to be downloaded on first launch. The UI runs locally and is bound to localhost.")
    dashboard = snapshot["dashboard"]
    with st.container(border=True):
        st.subheader("Snapshot overview")
        metric_row = st.container(horizontal=True)
        with metric_row:
            st.metric("Hosts", f"{dashboard['host_count']:,}", border=True)
            process_value = "Unavailable" if dashboard["process_count"] is None else f"{dashboard['process_count']:,}"
            st.metric(
                "Process identities",
                process_value,
                border=True,
                help="Distinct (hostname, PID, process name) combinations available in this snapshot; not a process-launch or lifetime count.",
            )
            st.metric("Raw events", f"{dashboard['row_count']:,}", border=True)
            st.metric("Activity types", f"{dashboard['activity_type_count']:,}", border=True)
        if dashboard["first_event"] is None:
            st.caption("No event timestamps are present in this snapshot.")
        else:
            first_event = dashboard["first_event"].strftime("%Y-%m-%d %H:%M:%S UTC")
            last_event = dashboard["last_event"].strftime("%Y-%m-%d %H:%M:%S UTC")
            st.caption(f"Observed event-time span: {first_event} – {last_event}")
        chart_column, activity_column = st.columns(2)
        with chart_column:
            st.markdown("**Raw events over time**")
            if dashboard["timeline"]:
                timeline_frame = pd.DataFrame(dashboard["timeline"])
                bucket_minutes = dashboard["bucket_seconds"] // 60
                st.line_chart(
                    timeline_frame,
                    x="Event time (UTC)",
                    y="Raw rows",
                    x_label="Event time (UTC)",
                    y_label="Raw events",
                    alt="Raw process event volume by UTC time bucket",
                )
                st.caption(f"{bucket_minutes:,}-minute buckets; dashboard aggregates computed in {snapshot['dashboard_seconds']:.3f}s from local Parquet.")
            else:
                st.caption("No events to plot.")
        with activity_column:
            st.markdown("**Rows by activity type**")
            if dashboard["activity_counts"]:
                st.dataframe(
                    pd.DataFrame(dashboard["activity_counts"]),
                    hide_index=True,
                    alt="Raw process rows grouped by activity type",
                )
            else:
                st.caption("This snapshot schema has no activity-type field.")

    if search:
        con = None
        query_started = time.perf_counter()
        try:
            import duckdb

            con = duckdb.connect(database=":memory:")
            configure_connection(con)
            local_paths = (snapshot["path"],)
            projection = inspect_process_schema(con, local_paths)
            summary = query_summary(con, local_paths, projection, **filters)
            discovered_hosts = {row["Hostname"] for row in summary if row["Hostname"] != "(unknown)"}
            st.session_state["telemetry_host_options"] = tuple(sorted(
                set(st.session_state.get("telemetry_host_options", ())) | discovered_hosts
            ))
            st.session_state["telemetry_explorer_snapshot"] = {
                "snapshot_key": current_snapshot_key,
                "query_key": query_key,
                "path": snapshot["path"],
                "projection": projection,
                "summary": summary,
                "elapsed_seconds": round(time.perf_counter() - query_started, 3),
            }
            st.session_state["telemetry_summary_table"] = {"selection": {"rows": []}}
            st.session_state.pop("telemetry_detail_snapshot", None)
            st.session_state.pop("telemetry_query_error", None)
        except (RuntimeError, ValueError) as exc:
            st.session_state["telemetry_query_error"] = str(exc)
            st.session_state.pop("telemetry_explorer_snapshot", None)
        except Exception:
            st.session_state["telemetry_query_error"] = "Local snapshot query failed; no partial results were shown. Check local app logs."
            st.session_state.pop("telemetry_explorer_snapshot", None)
        finally:
            if con is not None:
                con.close()

    query_snapshot = st.session_state.get("telemetry_explorer_snapshot")
    if (query_snapshot is None or query_snapshot.get("snapshot_key") != current_snapshot_key
            or query_snapshot.get("query_key") != query_key):
        error = st.session_state.get("telemetry_query_error")
        if error:
            st.error(error)
        st.info("Click **Search local snapshot** to apply the current process filters; this does not access S3.")
        return
    if not query_snapshot["summary"]:
        st.info(f"No raw_process rows matched the selected hosts and filters in this local snapshot; local query took {query_snapshot['elapsed_seconds']:.3f}s.")
        return

    st.caption(f"Local summary query completed in {query_snapshot['elapsed_seconds']:.3f}s.")
    summary_frame = pd.DataFrame(query_snapshot["summary"])
    selection = st.dataframe(
        summary_frame,
        hide_index=True,
        alt="Select process summary groups by row to load their matching raw events",
        on_select="rerun",
        selection_mode="multi-row",
        key="telemetry_summary_table",
    )
    selected_rows = tuple(selection.selection.rows)
    selected_groups = tuple(
        query_snapshot["summary"][index]
        for index in selected_rows
        if 0 <= index < len(query_snapshot["summary"])
    )
    if len(selected_groups) > MAX_DETAIL_GROUPS:
        st.warning(f"Selected {len(selected_groups)} groups; reduce the selection to {MAX_DETAIL_GROUPS} or fewer before loading details.")
    st.caption(
        f"Select summary rows to load details. At most {MAX_DETAIL_GROUPS} groups and "
        f"{MAX_DETAIL_ROWS:,} total raw events can be loaded at once."
    )
    st.caption(
        f"Summary groups: {len(query_snapshot['summary']):,} (limit {20_000:,}). Counts are physical matching raw rows. "
        "Use the table's row-selection gutter to choose groups."
    )
    if st.button(
        f"Load details for {len(selected_groups)} selected group(s)",
        key="telemetry_load_details",
        disabled=not selected_groups or len(selected_groups) > MAX_DETAIL_GROUPS,
    ):
        con = None
        detail_started = time.perf_counter()
        try:
            import duckdb

            con = duckdb.connect(database=":memory:")
            configure_connection(con)
            detail_rows = query_details_for_groups(
                con, (snapshot["path"],), query_snapshot["projection"], selected_groups, **filters
            )
            st.session_state["telemetry_detail_snapshot"] = {
                "query_key": query_key,
                "snapshot_key": current_snapshot_key,
                "groups": selected_groups,
                "rows": detail_rows,
                "error": None,
                "elapsed_seconds": round(time.perf_counter() - detail_started, 3),
            }
        except (RuntimeError, ValueError) as exc:
            st.session_state["telemetry_detail_snapshot"] = {
                "query_key": query_key, "snapshot_key": current_snapshot_key,
                "groups": selected_groups, "rows": (), "error": str(exc),
                "elapsed_seconds": round(time.perf_counter() - detail_started, 3),
            }
        except Exception:
            st.session_state["telemetry_detail_snapshot"] = {
                "query_key": query_key,
                "snapshot_key": current_snapshot_key,
                "groups": selected_groups,
                "rows": (),
                "error": "Detail query failed unexpectedly; no partial results were shown. Check local app logs.",
                "elapsed_seconds": round(time.perf_counter() - detail_started, 3),
            }
        finally:
            if con is not None:
                con.close()

    detail = st.session_state.get("telemetry_detail_snapshot")
    if (detail is None or detail.get("query_key") != query_key
            or detail.get("snapshot_key") != current_snapshot_key
            or detail.get("groups") != selected_groups):
        st.info("Select one or more summary rows and click **Load details** to inspect matching local events.")
        return
    if detail.get("error"):
        st.error(f"{detail['error']} (local detail query: {detail.get('elapsed_seconds', 0):.3f}s)")
    elif detail["rows"]:
        detail_frame = pd.DataFrame(detail["rows"])
        st.caption(
            f"Loaded {len(detail['rows']):,} local detail rows for {len(detail['groups']):,} selected groups "
            f"in {detail['elapsed_seconds']:.3f}s."
        )
        detail_view = st.segmented_control(
            "Detail display",
            options=("Raw rows", "Transposed comparison"),
            default="Raw rows",
            key="telemetry_detail_view",
        )
        if detail_view == "Raw rows":
            st.dataframe(
                detail_frame,
                hide_index=True,
                alt="Matching raw process rows with command-line arguments visible",
            )
        else:
            st.caption(
                "Each column is one distinct hostname/PID/process identity and each row is a field. "
                "Repeated event values are combined; raw rows remain available for event-level detail. "
                "This view supports up to six processes."
            )
            try:
                comparison_frame = transpose_process_details(detail_frame)
            except ValueError as exc:
                st.warning(str(exc))
            else:
                st.dataframe(
                    comparison_frame,
                    hide_index=True,
                    alt="Transposed process details with fields as rows and one column per process identity",
                )
    else:
        st.info("No raw rows remain for this summary group.")


def _refresh(query_mode, event_type, start, end, range_mode, range_key):
    try:
        settings = load_settings()
    except ValueError as exc:
        st.session_state.pop("host_activity_snapshot", None)
        st.error(str(exc))
        return

    refresh_started = time.perf_counter()
    if event_type == "__all__":
        status_label = "all-family file metadata"
    else:
        status_label = EVENT_LABELS.get(event_type, event_type)
    status = st.status(f"Refreshing {status_label}", expanded=True)
    con = None
    metadata_client = None
    snapshot = {
        "settings_fingerprint": settings.fingerprint,
        "query_mode": query_mode,
        "event_type": event_type,
        "range_mode": range_mode,
        "range_key": range_key,
        "start": start.isoformat(),
        "end": end.isoformat(),
        "refreshed": end.isoformat(),
        "partition_count": partition_count(start, end),
        "results": {},
        "skipped": {},
        "file_count": 0,
        "error": None,
    }
    try:
        if query_mode == "File metadata":
            event_types = RAW_EVENT_TYPES if event_type == "__all__" else (event_type,)
            status.write("Listing S3 object metadata under the selected collect-time day/hour partitions…")
            metadata_client = open_metadata_client(settings)
            objects = discover_object_metadata(
                metadata_client, settings, start, end, event_types=event_types
            )
            snapshot["file_count"] = len(objects)
            status.write(f"Aggregating {len(objects):,} object names and sizes; Parquet contents are not read…")
            result = aggregate_file_metadata(objects, start, end)
            snapshot["metadata"] = {
                "listed_files": result.listed_files,
                "files_in_window": result.files_in_window,
                "total_size_bytes": result.total_size_bytes,
                "unparsed_files": result.unparsed_files,
                "unparsed_size_bytes": result.unparsed_size_bytes,
                "outside_window_files": result.outside_window_files,
                "outside_window_size_bytes": result.outside_window_size_bytes,
                "bucket_minutes": result.bucket_minutes,
                "host_count": result.host_count,
                "host_summary": [
                    {
                        "hostname": host["hostname"],
                        "file_count": host["file_count"],
                        "size_bytes": host["size_bytes"],
                        "latest_collect": _iso(host["latest_collect"]),
                    }
                    for host in result.host_summary
                ],
                "points": [
                    {
                        "bucket_utc": _iso(point["bucket_utc"]),
                        "hostname": point["hostname"],
                        "file_count": point["file_count"],
                        "size_bytes": point["size_bytes"],
                    }
                    for point in result.points
                ],
            }
        else:
            status.write("Listing objects only under the selected event's overlapping day/hour partitions…")
            con = open_connection(settings)
            discovered = discover_files(con, settings, start, end, event_types=(event_type,))
            snapshot["file_count"] = sum(len(paths) for paths in discovered.values())
            for event_type, paths in discovered.items():
                try:
                    status.write(f"Inspecting schemas for {len(paths):,} selected-family Parquet objects…")
                    projection = inspect_family(con, event_type, paths)
                    snapshot["timestamp_sources"] = [
                        {"column": column, "encoding": encoding}
                        for column, _column_type, _expression, encoding in projection.time_projections
                    ]
                    if event_type == "raw_process_file":
                        status.write("Exactly aggregating process-file rows into bounded host/time groups…")
                    else:
                        status.write("Filtering exact event timestamps and aggregating rows…")
                    result = aggregate_family(con, projection, paths, start, end)
                except ValueError as exc:
                    snapshot["skipped"][event_type] = str(exc)
                    continue
                snapshot["results"][event_type] = {
                    "rows": result.rows,
                    "rows_without_hostname": result.rows_without_hostname,
                    "bucket_minutes": result.bucket_minutes,
                    "host_count": result.host_count,
                    "process_activity_available": getattr(result, "process_activity_available", False),
                    "process_activity_points": [
                        {
                            "bucket_utc": _iso(point["bucket_utc"]),
                            "hostname": point["hostname"],
                            "username": point["username"],
                            "process_type_count": point["process_type_count"],
                        }
                        for point in getattr(result, "process_activity_points", ())
                    ],
                    "points": [
                        {
                            "bucket_utc": _iso(point["bucket_utc"]),
                            "hostname": point["hostname"],
                            "raw_rows": point["raw_rows"],
                        }
                        for point in result.points
                    ],
                }
    except (RuntimeError, ValueError) as exc:
        # Source helper errors are intentionally sanitized; don't show raw driver
        # messages that can contain endpoints, signed URLs, or object names.
        snapshot["error"] = str(exc)
    except Exception:
        snapshot["error"] = "Refresh failed unexpectedly; no chart was produced. Check local app logs."
    finally:
        if con is not None:
            try:
                con.close()
            except Exception:
                if not snapshot["error"]:
                    snapshot["error"] = "Refresh finished, but the DuckDB connection could not be closed cleanly."
        if metadata_client is not None:
            try:
                metadata_client.close()
            except Exception:
                if not snapshot["error"]:
                    snapshot["error"] = "Refresh finished, but the S3 metadata client could not be closed cleanly."
        snapshot["elapsed_seconds"] = round(time.perf_counter() - refresh_started, 1)
        if snapshot.get("error"):
            status.update(
                label=f"Refresh failed after {snapshot['elapsed_seconds']:.1f}s",
                state="error",
                expanded=False,
            )
        else:
            status.update(
                label=f"Refresh finished in {snapshot['elapsed_seconds']:.1f}s",
                state="complete",
                expanded=False,
            )
        st.session_state["host_activity_snapshot"] = snapshot


def _chart(result, selected_hosts, normalized, log_scale):
    from queries import chart_points

    points = chart_points(result, selected_hosts, normalized)
    if not points:
        st.info("No host-attributed rows are available for this selection.")
        return
    frame = pd.DataFrame(points)
    frame["bucket_utc"] = pd.to_datetime(frame["bucket_utc"], utc=True)
    value_column = "value" if normalized else "raw_rows"
    title = "Relative to each host's peak" if normalized else "Raw Parquet rows"
    chart = (
        alt.Chart(frame)
        .mark_line(point=False)
        .encode(
            x=alt.X("bucket_utc:T", title="Time (UTC)"),
            y=alt.Y(
                f"{value_column}:Q",
                title=title,
                scale=alt.Scale(type="symlog" if log_scale and not normalized else "linear", zero=True),
            ),
            color=alt.Color("hostname:N", title="Hostname"),
            tooltip=[
                alt.Tooltip("bucket_utc:T", title="UTC", format="%Y-%m-%d %H:%M"),
                alt.Tooltip("hostname:N", title="Host"),
                alt.Tooltip(
                    f"{value_column}:Q",
                    title="Peak ratio" if normalized else "Rows",
                    format=".2f" if normalized else ",",
                ),
            ],
        )
        .properties(height=420)
    )
    st.altair_chart(chart, width="stretch")


def _process_activity_chart(points, selected_hosts):
    """Render the aggregate, heuristic user-by-time process-diversity heatmap."""
    points = [point for point in points if point["hostname"] in selected_hosts]
    if not points:
        st.info("No qualifying process-name diversity is available for this selection.")
        return
    frame = pd.DataFrame(points)
    frame["bucket_utc"] = pd.to_datetime(frame["bucket_utc"], utc=True)
    chart = (
        alt.Chart(frame)
        .mark_rect()
        .encode(
            x=alt.X("bucket_utc:T", title="Time (UTC)", timeUnit="utcyearmonthdatehoursminutes"),
            y=alt.Y("username:N", title="User"),
            color=alt.Color(
                "process_type_count:Q",
                title="Process types",
                scale=alt.Scale(zero=True),
            ),
            tooltip=[
                alt.Tooltip("bucket_utc:T", title="UTC", format="%Y-%m-%d %H:%M"),
                alt.Tooltip("hostname:N", title="Host"),
                alt.Tooltip("username:N", title="User"),
                alt.Tooltip("process_type_count:Q", title="Process types", format=",.0f"),
            ],
        )
        .properties(height=420)
    )
    st.altair_chart(chart, width="stretch")


def _metadata_chart(points, selected_hosts, metric):
    points = [point for point in points if point["hostname"] in selected_hosts]
    if not points:
        st.info("No host-attributed file metadata is available for this selection.")
        return
    frame = pd.DataFrame(points)
    frame["bucket_utc"] = pd.to_datetime(frame["bucket_utc"], utc=True)
    if metric == "File size (MiB)":
        frame["metric_value"] = frame["size_bytes"] / (1024 * 1024)
        title = "Object size (MiB)"
        value_format = ",.2f"
    else:
        frame["metric_value"] = frame["file_count"]
        title = "Files"
        value_format = ",.0f"
    chart = (
        alt.Chart(frame)
        .mark_line(point=False)
        .encode(
            x=alt.X("bucket_utc:T", title="Filename collect time (UTC)"),
            y=alt.Y("metric_value:Q", title=title, scale=alt.Scale(zero=True)),
            color=alt.Color("hostname:N", title="Hostname"),
            tooltip=[
                alt.Tooltip("bucket_utc:T", title="UTC", format="%Y-%m-%d %H:%M"),
                alt.Tooltip("hostname:N", title="Host"),
                alt.Tooltip("metric_value:Q", title=title, format=value_format),
            ],
        )
        .properties(height=420)
    )
    st.altair_chart(chart, width="stretch")


def _render_file_metadata(metadata, host_selector):
    cols = st.columns(4)
    cols[0].metric("Files in collect-time window", f"{metadata['files_in_window']:,}")
    cols[1].metric("Total object size", f"{metadata['total_size_bytes'] / (1024 * 1024):,.1f} MiB")
    cols[2].metric("Hosts seen", f"{metadata['host_count']:,}")
    cols[3].metric("Unparsed filenames", f"{metadata['unparsed_files']:,}")

    if metadata["unparsed_files"]:
        st.warning(
            f"{metadata['unparsed_files']:,} listed objects ({metadata['unparsed_size_bytes']:,} bytes) "
            "did not match a supported hostname+event_type+timestamp.parquet filename and are excluded "
            "from the time series."
        )
    if metadata["outside_window_files"]:
        st.caption(
            f"{metadata['outside_window_files']:,} well-formed listed objects had collect times outside "
            "the exact filename collect-time window and are excluded from these totals."
        )

    summary = metadata["host_summary"]
    points = metadata["points"]
    if not points:
        st.info("No parseable, host-attributed file metadata fell in this exact collect-time interval.")
        return

    host_names = [host["hostname"] for host in summary]
    selected_hosts = host_selector.multiselect("Hosts", host_names, default=host_names)
    st.caption(
        f"Filename capture timestamp is the collect-time basis; pidstat uses Unix seconds, other "
        f"families use Win32 FILETIME; S3 LastModified/upload time is ignored. "
        f"Bucket width: {metadata['bucket_minutes']} minutes. Missing buckets for observed hosts are plotted as zero; this is not a completeness assertion. "
        "S3 object sizes are reported in MiB (1 MiB = 1,048,576 bytes)."
    )
    visible_summary = [host for host in summary if host["hostname"] in selected_hosts]
    summary_frame = pd.DataFrame([
        {
            "Hostname": host["hostname"],
            "Files": host["file_count"],
            "Total size (MiB)": host["size_bytes"] / (1024 * 1024),
            "Latest collect time (UTC)": host["latest_collect"],
        }
        for host in visible_summary
    ])
    st.dataframe(summary_frame, hide_index=True, alt="Host file counts, object sizes, and latest collect times")
    if not selected_hosts:
        st.info("Select one or more hosts to display a time series.")
    else:
        st.subheader("File count by collect time")
        _metadata_chart(points, selected_hosts, "File count")
        st.subheader("S3 object size by collect time (MiB)")
        _metadata_chart(points, selected_hosts, "File size (MiB)")


def main():
    st.set_page_config(page_title="Recent Host Activity", page_icon="📈", layout="wide")
    st.title("Recent Host Activity")
    st.caption("S3 bronze raw_sensor • read-only • metadata mode lists object keys and sizes; it does not read Parquet contents")

    with st.sidebar:
        view = st.selectbox(
            "View",
            ("Activity", "Host inventory", "Telemetry Explorer", "Status", "Runs", "Partitions"),
            key="host_activity_view",
        )
    if view != "Activity":
        try:
            settings = load_settings()
        except ValueError:
            settings = None
        with st.sidebar:
            _render_environment_info(settings)
        if view == "Host inventory":
            _render_host_inventory(settings)
        elif view == "Telemetry Explorer":
            _render_telemetry_explorer(settings)
        elif view == "Partitions" and settings is not None:
            _render_partition_view(settings)
        else:
            render_status_view(view, st)
        return
    st.warning(LIVE_WARNING)
    st.caption("Existing raw-only viewer; managed live jobs, compacted/entity reads and coordinated refresh are not yet implemented or qualified.")

    try:
        settings = load_settings()
        fingerprint = settings.fingerprint
    except ValueError as exc:
        settings = None
        fingerprint = None
        st.error(str(exc))

    with st.sidebar:
        st.subheader("Source")
        st.caption("Uses DBT dataset/AWS variables and the standard AWS credential chain.")
        query_mode = st.radio("Query mode", ("File metadata", "Raw Parquet rows"), index=0)
        range_mode = st.radio("Time range", ("Last 12 hours", "Custom dayPK/hourPK range"), index=0)
        range_values = {}
        now = dt.datetime.now(UTC)
        if range_mode == "Custom dayPK/hourPK range":
            hour_options = tuple(f"{hour:02d}" for hour in range(24))
            default_end_hour = now.replace(minute=0, second=0, microsecond=0)
            default_start_hour = default_end_hour - dt.timedelta(hours=11)
            range_values["start_day"] = st.date_input(
                "First dayPK (UTC)",
                value=default_start_hour.date(),
                min_value=dt.date.min,
                max_value=dt.date.max,
                key="custom_start_day",
            )
            range_values["start_hour"] = st.selectbox(
                "First hourPK (UTC)", hour_options, index=default_start_hour.hour, key="custom_start_hour"
            )
            range_values["end_day"] = st.date_input(
                "Last dayPK (UTC)",
                value=default_end_hour.date(),
                min_value=dt.date.min,
                max_value=dt.date.max,
                key="custom_end_day",
            )
            range_values["end_hour"] = st.selectbox(
                "Last hourPK (UTC)", hour_options, index=default_end_hour.hour, key="custom_end_hour"
            )
        range_error = None
        try:
            start, end = _window_bounds(range_mode, now=now, **range_values)
            range_key = (
                "last_12_hours"
                if range_mode == "Last 12 hours"
                else f"{start.isoformat()}/{end.isoformat()}"
            )
        except (TypeError, ValueError) as exc:
            start = end = None
            range_key = None
            range_error = str(exc)
        if range_error:
            st.error(range_error)
        elif range_mode == "Custom dayPK/hourPK range":
            if end - start > dt.timedelta(hours=24):
                st.warning("Ranges over 24 hours may take longer and can hit existing query limits.")
            st.caption("The selected first and last UTC dayPK/hourPK partitions are both included.")
        family_names = {label: event for event, label in EVENT_LABELS.items()}
        family_labels = sorted(family_names)
        if query_mode == "File metadata":
            family_options = ["All event families", *family_labels]
            selected_label = st.selectbox("Event family", family_options, index=0)
            selected_event = "__all__" if selected_label == "All event families" else family_names[selected_label]
            st.caption("File metadata is grouped by host across the selected family set.")
        else:
            default_label = EVENT_LABELS.get("raw_process", family_labels[0])
            default_index = family_labels.index(default_label)
            selected_label = st.selectbox("Event family", family_labels, index=default_index)
            selected_event = family_names[selected_label]
        refresh_label = "Refresh last 12 hours" if range_mode == "Last 12 hours" else "Refresh selected range"
        refresh = st.button(
            refresh_label,
            type="primary",
            width="stretch",
            disabled=range_error is not None,
        )
        st.caption("Changing query/family/range selection does not access S3; click Refresh to load a new snapshot.")
        st.divider()
        host_selector = st.empty()
        if query_mode == "Raw Parquet rows":
            normalized = st.checkbox("Normalize each host to its own peak", value=False)
            log_scale = st.checkbox(
                "Symmetric logarithmic absolute scale",
                value=False,
                disabled=normalized,
                help="Zero-compatible scale keeps zero-filled gap buckets visible.",
            )
        else:
            normalized = False
            log_scale = False
        _render_environment_info(settings)

    if refresh:
        _refresh(query_mode, selected_event, start, end, range_mode, range_key)

    snapshot = st.session_state.get("host_activity_snapshot")
    if snapshot is None:
        if selected_event == "__all__":
            selection_text = "all event families"
        else:
            selection_text = EVENT_LABELS[selected_event]
        st.info(f"Select **{refresh_label}** to load **{selection_text}** in **{query_mode}** mode.")
        return
    if fingerprint is None or snapshot["settings_fingerprint"] != fingerprint:
        st.warning("The source configuration changed since this snapshot. Refresh before viewing its results.")
        return
    if (
        snapshot.get("query_mode") != query_mode
        or snapshot.get("event_type") != selected_event
        or snapshot.get("range_key") != range_key
    ):
        st.info(f"This snapshot does not match the selected query/family/range. Click **{refresh_label}** to load it.")
        return
    if snapshot.get("error"):
        st.error(snapshot["error"])
        return

    start = dt.datetime.fromisoformat(snapshot["start"])
    end = dt.datetime.fromisoformat(snapshot["end"])
    window_label = "Filename collect-time" if query_mode == "File metadata" else "Event-time"
    objects_label = "S3 objects listed" if query_mode == "File metadata" else "Parquet objects"
    st.caption(
        f"{window_label} window: {start:%Y-%m-%d %H:%M:%S UTC} – {end:%Y-%m-%d %H:%M:%S UTC}  •  "
        f"Refreshed: {dt.datetime.fromisoformat(snapshot['refreshed']):%Y-%m-%d %H:%M:%S UTC}  •  "
        f"{objects_label}: {snapshot['file_count']:,}  •  "
        f"Refresh: {snapshot.get('elapsed_seconds', 0):.1f}s"
    )
    if query_mode == "File metadata":
        st.caption(
            f"S3 metadata listing: {snapshot['partition_count']} overlapping UTC day/hour partitions; "
            "the family-specific filename capture time is then filtered to the exact selected interval."
        )
        if snapshot["file_count"] == 0:
            st.info("No Parquet objects were found for the selected family set in the relevant day/hour partitions.")
            return
        _render_file_metadata(snapshot["metadata"], host_selector)
        st.caption("Object presence/size is an availability signal, not a completeness or collector-health assertion.")
        return

    st.caption(
        f"Coarse S3 scan: {snapshot['partition_count']} overlapping UTC day/hour partitions; "
        "event timestamps are then filtered to the exact selected interval."
    )
    timestamp_sources = snapshot.get("timestamp_sources", ())
    if timestamp_sources:
        source_text = " → ".join(
            f"{source['column']} ({source['encoding']})" for source in timestamp_sources
        )
        st.caption(f"Timestamp basis (priority order): {source_text}")
    if selected_event == "raw_process_file":
        st.caption(
            "Process-file rows are counted exactly in DuckDB (not sampled), with a 120-second query limit, "
            "1 GB memory/temp limits, and a 20,000 intermediate host/time-group limit."
        )
    if snapshot["file_count"] == 0:
        st.info("No Parquet objects were found for the selected family in the relevant day/hour partitions.")
        return

    results = snapshot["results"]
    skipped = snapshot["skipped"]
    if skipped:
        with st.expander("Family processing details", expanded=not results):
            for event_type, reason in sorted(skipped.items()):
                st.write(f"**{EVENT_LABELS.get(event_type, event_type)}** (`{event_type}`): {reason}")
    if not results:
        st.warning("No chart was produced for the selected family. See its processing details above.")
        return

    event_type = selected_event
    family = results.get(event_type)
    if family is None:
        st.warning("No chart was produced for the selected family. See its processing details above.")
        return
    activity_points = family.get("process_activity_points", ())
    if not family["points"] and not activity_points:
        if family["rows"] > 2_000_000:
            if family.get("process_activity_available"):
                st.info(
                    f"The raw-row chart exceeds its 2,000,000-row budget ({family['rows']:,} rows). "
                    "No qualifying user heatmap cells were returned within the aggregate heatmap budget."
                )
            else:
                st.info(
                    f"The raw-row chart exceeds its 2,000,000-row budget ({family['rows']:,} rows); "
                    "no aggregate process heatmap is available for this schema."
                )
        elif family["rows_without_hostname"]:
            st.info(
                f"No host-attributed series is available. {family['rows_without_hostname']:,} "
                "in-window rows had a missing or blank hostname."
            )
        else:
            st.info(
                "No rows with a usable event timestamp fell in this exact interval. "
                "This is not a zero-activity or completeness assertion."
            )
        return
    host_names = sorted({point["hostname"] for point in family["points"]} | {
        point["hostname"] for point in activity_points
    })
    selected_hosts = host_selector.multiselect("Hosts", host_names, default=host_names)
    process_metric = "Raw Parquet rows"
    if event_type == "raw_process" and family.get("process_activity_available"):
        process_metric = st.radio(
            "Process metric",
            ("Raw Parquet rows", "Experimental: likely user activity"),
            horizontal=True,
            help=(
                "Best-effort process-name diversity proxy. It is not interactive-session detection "
                "and excludes a small documented system/collector denylist."
            ),
        )
    if process_metric == "Experimental: likely user activity":
        if len(selected_hosts) != 1:
            st.info("Select exactly one host to display the user activity heatmap.")
            return
        st.caption(
            "Heuristic only: distinct process names from Start events in fixed 15-minute UTC buckets. "
            "Usernames are shown because identifying active users is the purpose of this view; command lines, "
            "paths, and individual process details are not shown."
        )
        _process_activity_chart(family.get("process_activity_points", ()), selected_hosts)
        st.caption("Y-axis: normalized username; color: distinct qualifying process names per 15-minute UTC bucket.")
        return
    if not family["points"]:
        if family["rows"] > 2_000_000:
            st.info(
                f"The raw-row chart exceeds its 2,000,000-row budget ({family['rows']:,} rows). "
                "Select the experimental user activity heatmap for the aggregate SQL result."
            )
        elif family["rows_without_hostname"]:
            st.info(
                f"No host-attributed series is available. {family['rows_without_hostname']:,} "
                "in-window rows had a missing or blank hostname."
            )
        else:
            st.info(
                "No rows with a usable event timestamp fell in this exact interval. "
                "This is not a zero-activity or completeness assertion."
            )
        return
    st.caption("Missing time buckets for hosts with returned data are plotted as zero. This helps show gaps but does not prove complete collection.")
    if normalized:
        st.caption("Relative values are each host's raw-row count divided by its own maximum; volume comparisons are intentionally removed.")
    else:
        st.caption("Y-axis: raw Parquet rows per time bucket.")
        if log_scale:
            st.caption("The symmetric logarithmic scale is zero-compatible, so zero-filled gaps remain visible.")
    st.caption(
        f"Bucket width: {family['bucket_minutes']} minutes  •  "
        f"Hostnames: {family['host_count']:,}  •  "
        f"Host-attributed raw rows: {family['rows']:,}  •  "
        f"Rows with missing/blank hostname: {family['rows_without_hostname']:,} (not charted)"
    )

    if not selected_hosts:
        st.info("Select one or more hosts to display a time series.")
    else:
        from queries import FamilyResult

        result = FamilyResult(
            event_type=event_type,
            rows=family["rows"],
            rows_without_hostname=family["rows_without_hostname"],
            bucket_minutes=family["bucket_minutes"],
            host_count=family["host_count"],
            points=tuple(
                {
                    "bucket_utc": dt.datetime.fromisoformat(point["bucket_utc"]),
                    "hostname": point["hostname"],
                    "raw_rows": point["raw_rows"],
                }
                for point in family["points"]
            ),
            process_activity_available=family.get("process_activity_available", False),
            process_activity_points=tuple(
                {
                    "bucket_utc": dt.datetime.fromisoformat(point["bucket_utc"]),
                    "hostname": point["hostname"],
                    "username": point["username"],
                    "process_type_count": point["process_type_count"],
                }
                for point in family.get("process_activity_points", ())
            ),
        )
        _chart(result, selected_hosts, normalized, log_scale)

    st.caption("Hosts with no usable timestamp in this interval cannot be plotted. A zero-filled bucket means no qualifying rows were returned for that observed host and bucket; it is not a collector-health or completeness assertion.")


if __name__ == "__main__":
    main()

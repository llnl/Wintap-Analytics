"""Latest-per-host raw_host inventory query and concise receipt summaries."""
from __future__ import annotations

import datetime as dt
import json
import re
from concurrent.futures import ThreadPoolExecutor, as_completed
from urllib.parse import urlsplit


MAX_HOST_INVENTORY_FILES = 10_000
MAX_EC2_INSTANCES = 10_000
MAX_HOST_INVENTORY_ROOTS = 20
MAX_HOST_RECEIPT_CHARS = 256_000
MAX_DISPLAYED_SENSORS = 12
INVENTORY_COLUMNS = (
    "Hostname",
    "EventTime",
    "ReceiveTime",
    "OS",
    "OSVersion",
    "Arch",
    "WintapVersion",
    "ETLVersion",
    "ProcessorCount",
    "RuntimeCapabilitiesJson",
)
UTC = dt.timezone.utc
EC2_DATA_PREFIX_TAG = "WintapDataPrefix"


def _identifier(value: str) -> str:
    return '"' + value.replace('"', '""') + '"'


def _sampled_hours(start, end, sample_hours):
    """Select first and last N UTC hour partitions intersecting [start, end)."""
    if start.tzinfo is None or end.tzinfo is None:
        raise ValueError("Host inventory range bounds must include a timezone")
    if end <= start:
        raise ValueError("Host inventory range end must be after its start")
    if not isinstance(sample_hours, int) or isinstance(sample_hours, bool) or not 1 <= sample_hours <= 10:
        raise ValueError("Host inventory edge sample must be between 1 and 10 hours")
    first = start.astimezone(UTC).replace(minute=0, second=0, microsecond=0)
    last = (end.astimezone(UTC) - dt.timedelta(microseconds=1)).replace(
        minute=0, second=0, microsecond=0
    )
    count = int((last - first).total_seconds() // 3600) + 1
    offsets = set(range(min(sample_hours, count)))
    offsets.update(range(max(0, count - sample_hours), count))
    return tuple(first + dt.timedelta(hours=offset) for offset in sorted(offsets))


def discover_host_inventory_files(
    client, settings, start, end, sample_hours: int = 5,
    max_files: int = MAX_HOST_INVENTORY_FILES,
):
    """List raw_host files in the first and last N hours intersecting the range."""
    if not isinstance(max_files, int) or isinstance(max_files, bool) or not 1 <= max_files <= MAX_HOST_INVENTORY_FILES:
        raise ValueError(f"Host inventory file limit must be between 1 and {MAX_HOST_INVENTORY_FILES:,}")
    hours = _sampled_hours(start, end, sample_hours)
    parsed = urlsplit(settings.raw_sensor_root)
    bucket, root = parsed.netloc, parsed.path.strip("/")
    if not bucket or not root:
        raise ValueError("Configured raw_host inventory root is invalid")
    base = root + "/raw_host/"

    def list_hour(hour):
        day = hour.strftime("%Y%m%d")
        hour_name = hour.strftime("%H")
        prefix = f"{base}dayPK={day}/hourPK={hour_name}/"
        paths = []
        token = None
        while True:
            request = {"Bucket": bucket, "Prefix": prefix, "MaxKeys": 1000}
            if token:
                request["ContinuationToken"] = token
            page = client.list_objects_v2(**request)
            for item in page.get("Contents", ()):
                key = item.get("Key") if isinstance(item, dict) else None
                if not isinstance(key, str) or not key.startswith(prefix):
                    raise RuntimeError("Host inventory listing returned an object outside its selected hour")
                if key.lower().endswith(".parquet"):
                    paths.append("s3://" + bucket + "/" + key)
                    if len(paths) > max_files:
                        raise ValueError("Host inventory file limit exceeded; narrow the range or sample")
            if not page.get("IsTruncated", False):
                return paths
            token = page.get("NextContinuationToken")
            if not token:
                raise RuntimeError("Host inventory listing returned incomplete object pagination")

    try:
        paths = []
        with ThreadPoolExecutor(max_workers=8) as executor:
            futures = [executor.submit(list_hour, hour) for hour in hours]
            for future in as_completed(futures):
                paths.extend(future.result())
                if len(paths) > max_files:
                    raise ValueError("Host inventory file limit exceeded; narrow the range or sample")
        return tuple(sorted(set(paths)))
    except ValueError:
        raise
    except RuntimeError:
        raise
    except Exception:
        raise RuntimeError("Host inventory listing failed; check S3 access and source settings; details suppressed") from None


def raw_sensor_root_for_prefix(settings, data_prefix=None):
    """Resolve a configured or EC2-tagged dataset prefix within the configured bucket."""
    parsed = urlsplit(settings.raw_sensor_root)
    bucket = parsed.netloc
    if not bucket or parsed.scheme != "s3":
        raise ValueError("Configured raw_host inventory root is invalid")
    if data_prefix is None or not str(data_prefix).strip():
        return settings.raw_sensor_root.rstrip("/")
    prefix = str(data_prefix).strip()
    # A trailing slash is harmless and common in console-entered tag values.
    prefix = prefix.rstrip("/")
    parts = prefix.split("/")
    if (
        prefix.startswith("/")
        or ":" in prefix
        or any(char in prefix for char in "*?[]\\")
        or any(part in {"", ".", ".."} for part in parts)
        or any(re.fullmatch(r"[A-Za-z0-9._=-]+", part) is None for part in parts)
        or parts[-1].casefold() == "raw_sensor"
    ):
        raise ValueError(
            "An EC2 WintapDataPrefix tag is invalid; use the relative dataset prefix within the configured bucket, without raw_sensor/"
        )
    return f"s3://{bucket}/{prefix}/raw_sensor"


def open_ec2_client(settings):
    """Create a read-only-use EC2 API client through the configured AWS profile."""
    try:
        import boto3

        session = boto3.Session(profile_name=settings.profile or None)
        return session.client("ec2", region_name=settings.region or None)
    except Exception:
        raise RuntimeError("EC2 inventory client setup failed; check the AWS profile and region; details suppressed") from None


def load_ec2_instances(client, settings):
    """Read all EC2 states and return only fields needed for inventory joining."""
    try:
        instances = []
        region = getattr(getattr(client, "meta", None), "region_name", None) or settings.region or "(SDK default region)"
        paginator = client.get_paginator("describe_instances")
        for page in paginator.paginate():
            for reservation in page.get("Reservations", ()):
                for instance in reservation.get("Instances", ()):
                    tags = {
                        str(tag.get("Key", "")).strip(): str(tag.get("Value", "")).strip()
                        for tag in instance.get("Tags", ())
                        if isinstance(tag, dict)
                    }
                    data_prefix = tags.get(EC2_DATA_PREFIX_TAG) or None
                    raw_sensor_root = raw_sensor_root_for_prefix(settings, data_prefix)
                    instances.append({
                        "InstanceId": instance.get("InstanceId"),
                        "Name": tags.get("Name") or None,
                        "State": (instance.get("State") or {}).get("Name") or "unknown",
                        "Region": region,
                        "PrivateDnsName": instance.get("PrivateDnsName") or None,
                        "PublicDnsName": instance.get("PublicDnsName") or None,
                        "DataSource": "EC2 prefix override" if data_prefix else "Configured dataset",
                        "DataPrefix": data_prefix or "",
                        "RawSensorRoot": raw_sensor_root,
                        "HasDataPrefixOverride": bool(data_prefix),
                    })
                    if len(instances) > MAX_EC2_INSTANCES:
                        raise ValueError("EC2 instance limit exceeded; narrow the AWS account or region")
        return tuple(instances)
    except ValueError:
        raise
    except Exception:
        raise RuntimeError("EC2 inventory listing failed; check EC2 read access and region; details suppressed") from None


def _normalized_hostname(value):
    if not isinstance(value, str):
        return ""
    return value.strip().rstrip(".").casefold()


def _short_hostname(value):
    return _normalized_hostname(value).split(".", 1)[0]


def full_outer_join_hosts(instances, hosts):
    """Join EC2 and sensor populations, preserving unmatched and ambiguous rows."""
    instances = tuple(instances)
    hosts = tuple(hosts)
    ec2_aliases = []
    for index, instance in enumerate(instances):
        aliases = {
            _normalized_hostname(instance.get(field))
            for field in ("Name", "PrivateDnsName", "PublicDnsName")
        }
        ec2_aliases.append({alias for alias in aliases if alias})

    edges = {}
    for host_index, host in enumerate(hosts):
        hostname = _normalized_hostname(host.get("Hostname"))
        if not hostname:
            continue
        host_root = host.get("SensorDataRoot")
        eligible = {
            index for index, instance in enumerate(instances)
            if not host_root or instance.get("RawSensorRoot") == host_root
        }
        exact = {index for index in eligible if hostname in ec2_aliases[index]}
        if exact:
            candidates, match_type = exact, "Exact"
        else:
            short = _short_hostname(hostname)
            candidates = {
                index for index in eligible for aliases in (ec2_aliases[index],)
                if short and any(_short_hostname(alias) == short for alias in aliases)
            }
            match_type = "Short hostname" if candidates else ""
        for instance_index in candidates:
            edges[(instance_index, host_index)] = match_type

    ec2_degree = {}
    host_degree = {}
    for instance_index, host_index in edges:
        ec2_degree[instance_index] = ec2_degree.get(instance_index, 0) + 1
        host_degree[host_index] = host_degree.get(host_index, 0) + 1

    rows = []
    matched_instances = set()
    matched_hosts = set()
    for (instance_index, host_index), match_type in sorted(edges.items()):
        instance, host = instances[instance_index], hosts[host_index]
        ambiguous = ec2_degree[instance_index] > 1 or host_degree[host_index] > 1
        matched_instances.add(instance_index)
        matched_hosts.add(host_index)
        rows.append(_joined_host_row(
            instance if not ambiguous else instance,
            host,
            "Ambiguous" if ambiguous else "Matched",
            match_type,
        ))
    for index, instance in enumerate(instances):
        if index not in matched_instances:
            rows.append(_joined_host_row(instance, None, "EC2 only", ""))
    for index, host in enumerate(hosts):
        if index not in matched_hosts:
            rows.append(_joined_host_row(None, host, "Sensor only", ""))
    return tuple(sorted(rows, key=lambda row: (
        row["Status"], row["Hostname"].casefold(), row["Instance ID"], row["Sensor Name"].casefold()
    )))


def _joined_host_row(instance, host, status, match_type):
    instance = instance or {}
    host = host or {}
    ec2_name = instance.get("Name") or ""
    sensor_name = host.get("Hostname") or ""
    hostname = sensor_name or ec2_name or instance.get("PrivateDnsName") or instance.get("InstanceId") or "(unknown)"
    return {
        "Status": status,
        "Sensor event UTC": format_host_event_time(host.get("EventTime")) if host else "",
        "EC2 state": instance.get("State") or "",
        "Hostname": hostname,
        "EC2 Name": ec2_name if _normalized_hostname(ec2_name) != _normalized_hostname(hostname) else "",
        "Sensor Name": sensor_name if _normalized_hostname(sensor_name) != _normalized_hostname(hostname) else "",
        "OS": host.get("OS") or "",
        "OS version": host.get("OSVersion") or "",
        "Reported Wintap version": host.get("WintapVersion") or "",
        "ETL version": host.get("ETLVersion") or "",
        "Sensor data source": host.get("SensorDataSource") or "",
        "Sensor prefix source": instance.get("DataSource") or "",
        "Sensor data prefix": instance.get("DataPrefix") or "",
        "Match": match_type,
        "AWS region": instance.get("Region") or "",
        "Instance ID": instance.get("InstanceId") or "",
    }


def load_latest_hosts(con, paths):
    """Return one latest row per hostname, projecting only concise inventory fields."""
    paths = tuple(paths)
    if not paths:
        return ()
    try:
        schema = con.execute(
            "DESCRIBE SELECT * FROM read_parquet(?, union_by_name=true, hive_partitioning=false)",
            [list(paths)],
        ).fetchall()
    except Exception:
        raise ValueError("raw_host schema could not be inspected") from None
    columns = {}
    for row in schema:
        key = str(row[0]).casefold()
        if key in columns:
            raise ValueError("raw_host schema contains case-colliding column names")
        columns[key] = str(row[0])
    hostname = columns.get("hostname")
    event_time = columns.get("eventtime")
    if not hostname or not event_time:
        raise ValueError("raw_host requires Hostname and EventTime columns")
    receive_time = columns.get("receivetime")
    selected = [name for name in INVENTORY_COLUMNS if name.casefold() in columns]
    selected = [columns[name.casefold()] for name in selected]
    select_exprs = ", ".join(_identifier(name) for name in selected)
    ordering = _identifier(event_time) + " DESC NULLS LAST"
    if receive_time:
        ordering += ", " + _identifier(receive_time) + " DESC NULLS LAST"
    sql = (
        "WITH ranked AS (SELECT " + select_exprs + ", "
        "row_number() OVER (PARTITION BY nullif(trim(cast(" + _identifier(hostname) +
        " AS VARCHAR)), '') ORDER BY " + ordering + ") AS _host_rank "
        "FROM read_parquet(?, union_by_name=true, hive_partitioning=false)) "
        "SELECT " + select_exprs + " FROM ranked WHERE _host_rank=1 "
        "AND nullif(trim(cast(" + _identifier(hostname) + " AS VARCHAR)), '') IS NOT NULL "
        "ORDER BY " + _identifier(hostname)
    )
    try:
        result = con.execute(sql, [list(paths)])
        names = [description[0] for description in result.description]
        rows = result.fetchall()
    except Exception:
        raise ValueError("Latest raw_host records could not be aggregated") from None
    return tuple(dict(zip(names, row)) for row in rows)


def summarize_runtime_receipt(value):
    """Extract a deliberately small, display-safe subset of startup capability JSON."""
    if not isinstance(value, str) or not value.strip():
        return {"available": False, "reason": "No runtime capability receipt"}
    if len(value) > MAX_HOST_RECEIPT_CHARS:
        return {"available": False, "reason": "Receipt exceeds the display size limit"}
    try:
        receipt = json.loads(value)
    except (TypeError, ValueError):
        return {"available": False, "reason": "Receipt is not valid JSON"}
    if not isinstance(receipt, dict):
        return {"available": False, "reason": "Receipt has an unsupported shape"}

    sensors = receipt.get("sensors")
    sensor_lines = []
    status_counts = {}

    def display_value(item):
        text = str(item) if item is not None else "unknown"
        return text[:80] + ("…" if len(text) > 80 else "")

    if isinstance(sensors, dict):
        for name, sensor in sorted(sensors.items(), key=lambda item: str(item[0]))[:MAX_DISPLAYED_SENSORS]:
            if not isinstance(sensor, dict):
                continue
            status = display_value(sensor.get("status") or "unknown")
            status_counts[status] = status_counts.get(status, 0) + 1
            tier = sensor.get("tier")
            suffix = f" / {display_value(tier)}" if isinstance(tier, str) and tier else ""
            sensor_lines.append(f"{display_value(name)}: {status}{suffix}")
    return {
        "available": True,
        "schema_version": display_value(receipt.get("schemaVersion")),
        "platform": display_value(receipt.get("platform")),
        "architecture": display_value(receipt.get("architecture")),
        "application_version": display_value(receipt.get("applicationVersion")),
        "instrumentation": display_value(receipt.get("instrumentation")),
        "phase": display_value(receipt.get("phase")),
        "sensor_status_counts": status_counts,
        "sensors": tuple(sensor_lines),
        "sensors_truncated": isinstance(sensors, dict) and len(sensors) > MAX_DISPLAYED_SENSORS,
    }


def format_host_event_time(value):
    """Format HOST EventTime as UTC; Wintap serializes it as Unix seconds."""
    if value is None:
        return "(unknown)"
    if isinstance(value, dt.datetime):
        timestamp = value.replace(tzinfo=UTC) if value.tzinfo is None else value.astimezone(UTC)
    else:
        try:
            timestamp = dt.datetime.fromtimestamp(int(value), tz=UTC)
        except (TypeError, ValueError, OverflowError):
            return "(unknown)"
    return timestamp.isoformat(timespec="seconds").replace("+00:00", "Z")


def host_os_label(value, receipt_summary):
    """Prefer the receipt platform when legacy OS metadata is blank or a placeholder."""
    if isinstance(value, str) and value.strip() and value.strip().casefold() not in {"na", "n/a", "unknown"}:
        return value.strip()
    platform = receipt_summary.get("platform") if isinstance(receipt_summary, dict) else None
    if isinstance(platform, str) and platform.casefold() in {"linux", "windows", "macos"}:
        return platform.title()
    return "(unknown)"

"""Create bounded Linux operations or fetch their reports via Caldera v2.

Run against a dedicated agent group. Authentication comes only from the environment.
This does not install agents, start sensors, or execute an existing adversary profile.
"""
import argparse
import json
import os
from pathlib import Path
import shlex
import urllib.request
import uuid


def request(server, path, body=None, method=None):
    headers = {"KEY": os.environ["CALDERA_API_KEY"]}
    data = None
    if body is not None:
        headers["Content-Type"] = "application/json"
        data = json.dumps(body).encode()
    req = urllib.request.Request(server.rstrip("/") + "/api/v2/" + path,
                                 data=data, headers=headers, method=method)
    with urllib.request.urlopen(req, timeout=30) as response:
        return json.load(response)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["start", "fetch"])
    parser.add_argument("--server", required=True)
    parser.add_argument("--group", default="analytics-validation")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    manifest_path = args.output / "manifest.json"
    if args.action == "start":
        if manifest_path.exists():
            parser.error("Output already contains a manifest; use a fresh directory")
        agents = [a for a in request(args.server, "agents")
                  if a.get("group") == args.group and a.get("trusted")]
        if len(agents) != 1 or agents[0].get("platform") != "linux":
            parser.error("Require exactly one trusted Linux agent in the dedicated group")
        paw = agents[0]["paw"]
        request(args.server, "agents/" + paw,
                {"sleep_min": 2, "sleep_max": 3}, "PATCH")
        marker = "analytics-" + uuid.uuid4().hex
        # All filesystem effects are confined to a unique directory under HOME.
        scripts = [
            ("Discovery", [
                ("Identity and OS", "set -eu; id; uname -a; printf 'DISCOVERY_OK\\n'"),
                ("Process discovery", "set -eu; ps -eo pid,ppid,comm | head -n 20; printf 'PROCESS_LIST_OK\\n'"),
            ]),
            ("File and network validation", [
                ("File lifecycle", f"set -eu; d=\"$HOME/{marker}\"; mkdir \"$d\"; "
                 f"printf '%s\\n' '{marker}' > \"$d/payload.txt\"; "
                 "cat \"$d/payload.txt\"; sha256sum \"$d/payload.txt\"; "
                 "mv \"$d/payload.txt\" \"$d/renamed.txt\"; "
                 "rm \"$d/renamed.txt\"; rmdir \"$d\"; printf 'FILE_OK\\n'"),
                ("HTTP connection", "set -eu; curl --fail --silent --show-error --max-time 15 "
                 + shlex.quote(args.server.rstrip("/") + "/?validation=" + marker)
                 + " -o /dev/null; printf 'HTTP_OK\\n'"),
                ("Child lifecycle", "set -eu; sh -c 'echo CHILD_OK'; printf 'CHILD_PARENT_OK\\n'"),
            ]),
        ]
        manifest = {"marker": marker, "paw": paw, "group": args.group, "operations": []}
        # Persist each operation as soon as created so partial failures remain recoverable.
        for title, commands in scripts:
            ordering = []
            for name, command in commands:
                ability = request(args.server, "abilities", {
                    "name": "Analytics validation: " + name,
                    "description": "Bounded authorized telemetry validation",
                    "tactic": "discovery", "technique_id": "T1059.004",
                    "technique_name": "Unix Shell", "repeatable": False,
                    "executors": [{"name": "sh", "platform": "linux",
                                   "command": command,
                                   "timeout": 30}],
                })
                ordering.append(ability["ability_id"])
            adversary = request(args.server, "adversaries", {
                "name": "Analytics validation: " + title,
                "description": "No persistence, credential access or lateral movement",
                "atomic_ordering": ordering,
            })
            operation = request(args.server, "operations", {
                "name": title + " " + marker, "group": args.group,
                "adversary": {"adversary_id": adversary["adversary_id"]},
                "planner": {"id": "aaa7c857-37a0-4c4a-85f7-4e9f7f30e31a"},
                "autonomous": 1, "auto_close": True, "state": "running", "jitter": "1/2",
            })
            manifest["operations"].append({"id": operation["id"], "name": operation["name"],
                                            "abilities": ordering})
            manifest_path.write_text(json.dumps(manifest, indent=2))
            print("Created", operation["id"], title)
    else:
        manifest = json.loads(manifest_path.read_text())
        for item in manifest["operations"]:
            operation = request(args.server, "operations/" + item["id"])
            report = request(args.server, "operations/" + item["id"] + "/report",
                             {"enable_agent_output": True})
            (args.output / (item["id"] + ".json")).write_text(json.dumps(report, indent=2))
            (args.output / (item["id"] + ".operation.json")).write_text(json.dumps(operation, indent=2))
            print(item["id"], "state", operation.get("state"), "report fetched")
            from caldera_report_common import iter_operation_steps
            steps = list(iter_operation_steps(report))
            expected = (["DISCOVERY_OK", "PROCESS_LIST_OK"] if item["name"].startswith("Discovery")
                        else ["FILE_OK", "HTTP_OK", "CHILD_PARENT_OK"])
            if operation.get("state") != "finished" or len(steps) != len(expected):
                raise RuntimeError("Operation incomplete; report saved. Fetch again after completion.")
            for step, marker in zip(steps, expected):
                output = step.get("output") or {}
                if (step.get("status") != 0 or str(output.get("exit_code")) != "0"
                        or marker not in output.get("stdout", "")):
                    raise RuntimeError(f"Link validation failed: {step.get('link_id')} ({marker})")
            print("Verified", len(steps), "successful links, exit codes and output markers")


if __name__ == "__main__":
    main()

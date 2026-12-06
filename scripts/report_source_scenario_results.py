"""Create a readable task report from hash-verified source scenario streams."""
import argparse
from collections import Counter
import json
from pathlib import Path

from run_source_scenario import digest


def cell(value):
    return str(value).replace("|", "\\|").replace("\n", " ")


def report(root):
    summary_path = root / "summary.json"
    summary = json.loads(summary_path.read_text())
    if summary.get("status") != "passed" or summary.get("do_not_consume") is not False:
        raise ValueError("Completed source replay required")
    lines = [
        "# Archive source results", "",
        "Saved outputs from the source-to-model archive replay.",
        "Each source retains its own identity, clock and research domain.", "",
        f"Source receipt SHA-256 `{digest(summary_path)}`", "",
    ]
    total = 0
    for source in summary["sources"]:
        groups = {}
        for filename, expected in source["streams"].items():
            path = (root / source["id"] / filename).resolve()
            if not path.is_relative_to(root.resolve()) or digest(path) != expected:
                raise ValueError("Stream path or SHA-256 mismatch")
            for line in path.read_text().splitlines():
                row = json.loads(line)
                key = (row["task"], row["prediction"]["horizon"], row["prediction"]["horizon_unit"])
                group = groups.setdefault(key, {"rows": 0, "available": 0, "reviews": 0,
                    "notifications": 0, "reasons": Counter(), "advice": Counter(),
                    "models": set(), "domains": set(), "clocks": set()})
                group["rows"] += 1
                group["available"] += row["status"] == "available"
                group["reviews"] += row["decision"]["review"]
                group["notifications"] += row["decision"]["notification"]
                if row["unavailable_reason"]:
                    group["reasons"][row["unavailable_reason"]] += 1
                group["advice"][row["decision"]["recommendation"]] += 1
                group["models"].add(str(row["model"]["name"]))
                group["domains"].add(row["identity"]["evidence_domain"])
                group["clocks"].add(row["timing"]["time_basis"])
                total += 1
        lines += [f"## {source['id']}", ""]
        for (task, horizon, unit), group in sorted(groups.items()):
            lines += [f"### {task}", "",
                f"Horizon {horizon} {unit}. Clock {', '.join(sorted(group['clocks']))}.",
                f"Models {', '.join(sorted(group['models']))}.",
                f"Evidence domain {', '.join(sorted(group['domains']))}.", "",
                "| Results | Available | Unavailable | Review flags | Notifications |",
                "|---|---|---|---|---|",
                f"| {group['rows']} | {group['available']} | {group['rows']-group['available']} | {group['reviews']} | {group['notifications']} |", "",
                "| Unavailable reason | Count |", "|---|---|"]
            lines += [f"| {cell(reason)} | {count} |" for reason, count in sorted(group["reasons"].items())]
            if not group["reasons"]:
                lines += ["| None observed | 0 |"]
            lines += ["", "| Original recommendation | Count |", "|---|---|"]
            lines += [f"| {cell(advice)} | {count} |" for advice, count in sorted(group["advice"].items())]
            lines += [""]
    lines += [f"Total verified result records {total}.", "",
        "NASA laboratory SOH and Charging session-risk companion workflows have separate reports.",
        "Independent physical-EV validation remains open.", ""]
    return "\n".join(lines)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("replay_dir", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    content = report(args.replay_dir)
    with args.output.open("x", encoding="utf-8") as stream:
        stream.write(content)

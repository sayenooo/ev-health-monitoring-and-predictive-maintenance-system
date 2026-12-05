"""Embed a verified archive snapshot into the offline dashboard."""
import argparse
from collections import Counter
from html import escape
import json
from pathlib import Path
from run_source_scenario import digest

START = "<!-- verified-source-summary:start -->"
END = "<!-- verified-source-summary:end -->"


def section(root):
    receipt = root / "summary.json"
    summary = json.loads(receipt.read_text())
    if summary.get("status") != "passed" or summary.get("do_not_consume") is not False:
        raise ValueError("Completed replay required")
    totals = Counter()
    lines = []
    for source in summary["sources"]:
        counts = Counter()
        tasks, reasons = set(), Counter()
        for name, expected in source["streams"].items():
            path = (root / source["id"] / name).resolve()
            if not path.is_relative_to(root.resolve()) or digest(path) != expected:
                raise ValueError("Stream integrity mismatch")
            for line in path.read_text().splitlines():
                row = json.loads(line)
                counts["records"] += 1
                counts[row["status"]] += 1
                counts["reviews"] += row["decision"]["review"]
                counts["notifications"] += row["decision"]["notification"]
                tasks.add(row["task"])
                if row["unavailable_reason"]:
                    reasons[row["unavailable_reason"]] += 1
        totals.update(counts)
        detail = "; ".join(f"{key} ({value})" for key, value in sorted(reasons.items())) or "None observed"
        lines.append("<tr><th scope='row'>"+escape(source["id"])+"</th>"+
            "".join(f"<td>{counts[key]}</td>" for key in ("records","available","unavailable","reviews","notifications"))+
            "<td>"+escape(", ".join(sorted(tasks)))+"</td><td>"+escape(detail)+"</td></tr>")
    return "\n".join([START, '<section id="verified-source-summary"><h2>Verified archive replay</h2>',
        '<p>Saved source-to-model results across 18 source streams. NASA SOH and Charging session-risk companion results have separate reports.</p>',
        '<div class="stats">'+''.join(f'<div class="stat"><strong>{totals[k]:,}</strong>{label}</div>' for k,label in
          [('records','Result records'),('available','Available'),('unavailable','Unavailable'),('reviews','Review flags'),('notifications','Original notifications')])+'</div>',
        '<div class="scroll"><table><caption>Results by source and task</caption><thead><tr><th>Source</th><th>Records</th><th>Available</th><th>Unavailable</th><th>Reviews</th><th>Notifications</th><th>Tasks</th><th>Unavailable reasons</th></tr></thead><tbody>',
        *lines, '</tbody></table></div>',
        '<p><a href="../../reports/g5_source_scenario_20261204/source_results.md">Models, clocks, horizons and original recommendations</a></p>',
        '<details><summary>Verification provenance</summary><p class="source-link">Receipt SHA-256 '+digest(receipt)+'</p><p>Stream hashes checked when this snapshot was generated. This offline page displays the saved summary.</p></details></section>', END])


if __name__ == "__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("replay",type=Path)
    parser.add_argument("dashboard",type=Path)
    args=parser.parse_args()
    block=section(args.replay)
    html=args.dashboard.read_text()
    if START in html:
        before, tail=html.split(START,1)
        _, after=tail.split(END,1)
        html=before+block+after
    else:
        html=html.replace('<h2>Explore research evidence</h2>',block+'\n<h2>Explore research evidence</h2>',1)
    args.dashboard.write_text(html,encoding="utf-8")

"""Opt-in durable journals for the two pinned regular-grid archive sessions."""
import argparse
from collections import Counter
from datetime import datetime
import json
import math
from pathlib import Path

from audit_bmw_episode_journal import REFERENCE, digest
from healthcar.durable_episode_journal import append_batch
from healthcar.episode_journal import _canonical, replay_episode_journal

THERMAL_TASKS = {
    ("coolant_inlet_temperature_monitoring", 0),
    *(("coolant_inlet_temperature_forecast", h) for h in (30, 60, 120)),
}
CHARGING_TASKS = {
    ("charging_current_response_monitoring", 0),
    ("charging_current_response_expectation", .1),
}
CONFIG = {
    "thermal": ("thermal_new_input_results.jsonl", THERMAL_TASKS, 10,
                "CUP2", "TUM_UDS_CUP2_00305", "source_timestamp_timezone_unspecified"),
    "charging": ("charging_current_results.jsonl", CHARGING_TASKS, .1 + 1e-9,
                 "OSF94gkc_trial_cf63023d81cb5eab", None,
                 "seconds_since_individual_recording_start"),
}


def group_rows(rows, name, source_id):
    _, tasks, _, asset, fixed_source, basis = CONFIG[name]
    if fixed_source is not None and source_id != fixed_source:
        raise ValueError("unexpected source ID")
    if name == "charging" and (not isinstance(source_id, str)
            or not source_id.startswith("OSF94gkc:") or len(source_id) != 73
            or any(c not in "0123456789abcdef" for c in source_id[9:])):
        raise ValueError("invalid Charging source digest identity")
    groups = {k: [] for k in tasks}
    for row in rows:
        ident, timing, pred = row["identity"], row["timing"], row["prediction"]
        key = (row["task"], pred["horizon"])
        if (key not in groups or ident["component"] != name or ident["asset_id"] != asset
                or ident["source_id"] != source_id or timing["time_basis"] != basis
                or pred["horizon_unit"] != "seconds" or row["physical_failure_probability"] is not None):
            raise ValueError("source/task/clock mismatch")
        t = timing["as_of"]
        if name == "thermal":
            dt = datetime.fromisoformat(t)
            if dt.tzinfo is not None or dt.microsecond or dt.second % 10:
                raise ValueError("not a 10-second source grid")
        elif (type(t) not in (int, float) or not math.isfinite(t) or t < 0
              or abs(t * 10 - round(t * 10)) > 1e-7):
            raise ValueError("not a 100ms source grid")
        groups[key].append(row)
    # A valid completed snapshot has one row for each task/horizon, even
    # when a result is unavailable. Never manufacture a missing row.
    clocks = [[r["timing"]["as_of"] for r in g] for g in groups.values()]
    if not clocks[0] or any(c != clocks[0] for c in clocks):
        raise ValueError("snapshot clocks or task inventory differ")
    return groups


def audit(replay_dir, output_dir, reference=REFERENCE):
    root, out = Path(replay_dir).resolve(), Path(output_dir).resolve()
    if root == out or root in out.parents or out in root.parents:
        raise ValueError("separate output directory required")
    raw_receipt = (root / "summary.json").read_bytes()
    receipt = json.loads(raw_receipt)
    if (receipt.get("schema_version") != "healthcar.source_scenario_result.v1"
            or receipt.get("status") != "passed" or receipt.get("do_not_consume") is not False):
        raise ValueError("passed source scenario required")
    ref_raw = Path(reference).read_bytes()
    refs = json.loads(ref_raw)["streams"]
    by_id = {}
    for source in receipt["sources"]:
        if source["id"] in by_id:
            raise ValueError("duplicate source ID")
        by_id[source["id"]] = source
    selected = {}
    for name, (filename, _, gap, _, fixed_source, _) in CONFIG.items():
        source = by_id[name]
        adapter_receipt = source["receipt"]
        if (source["adapter"] != name or set(source["streams"]) != {filename}
                or adapter_receipt.get("status") != "passed"
                or adapter_receipt.get("result_jsonl_sha256") != refs[name]):
            raise ValueError("unexpected adapter receipt or inventory")
        if name == "thermal" and (adapter_receipt.get("asset_id"), adapter_receipt.get("session_id")) != ("CUP2", "CUP2_00305"):
            raise ValueError("unexpected Thermal session")
        if name == "charging" and adapter_receipt.get("trial_id") != "cf63023d81cb5eab":
            raise ValueError("unexpected Charging trial")
        path = (root / name / filename).resolve()
        if not path.is_relative_to(root):
            raise ValueError("unsafe input path")
        raw = path.read_bytes()
        if digest(raw) != refs[name] or source["streams"][filename] != refs[name]:
            raise ValueError("pinned stream hash mismatch")
        rows = [json.loads(line) for line in raw.splitlines()]
        if adapter_receipt.get("normalized_results") != len(rows):
            raise ValueError("adapter count mismatch")
        groups = group_rows(rows, name, fixed_source or adapter_receipt.get("source_id"))
        if adapter_receipt.get("completed_snapshots") != len(next(iter(groups.values()))):
            raise ValueError("snapshot count mismatch")
        for (task, horizon), group in groups.items():
            selected[(name, task, horizon)] = (gap, group)
    out.mkdir(exist_ok=False)
    results = []
    for (name, task, horizon), (gap, rows) in sorted(selected.items()):
        policy = dict(max_gap=gap, clear_after=2)
        _, expected = replay_episode_journal(rows, **policy)
        if len(expected) != len(rows):
            raise ValueError("archive contains duplicate inputs")
        db = out / f"{name}-{task}-{horizon}.sqlite"
        cut = max(1, len(rows)//2)
        prefix = append_batch(db, rows[:cut], **policy)
        if cut < len(rows):
            try:
                append_batch(db, [rows[cut], rows[0]], **policy)
            except ValueError:
                pass
            else:
                raise ValueError("invalid batch accepted")
            if append_batch(db, [], **policy) != prefix:
                raise ValueError("rollback changed committed prefix")
        recovered = append_batch(db, rows[cut:], **policy)
        if recovered != expected or append_batch(db, [rows[-1]], **policy) != expected:
            raise ValueError("recovery or retry mismatch")
        for raw, event in zip(rows, recovered, strict=True):
            if (event["original_review"] != raw["decision"]["review"]
                    or event["original_notification"] != raw["decision"]["notification"]
                    or event["recommendation"] != raw["decision"]["recommendation"]
                    or event["unavailable_reason"] != raw["unavailable_reason"]):
                raise ValueError("original decision changed")
        results.append(dict(component=name, task=task, horizon=horizon,
                            records=len(rows), input_stream_sha256=refs[name],
                            journal_sha256=digest(_canonical(recovered).encode()),
                            transitions=dict(Counter(x["transition"] for x in recovered)),
                            original_reviews=sum(x["original_review"] for x in recovered),
                            original_notifications=sum(x["original_notification"] for x in recovered),
                            rollback_exercised=cut < len(rows), max_gap_seconds=gap))
    summary = dict(status="passed", scope="pinned Thermal and Charging A sessions only; uncalibrated review grouping",
                   source_receipt_sha256=digest(raw_receipt), reference_sha256=digest(ref_raw),
                   groups=results, records=sum(g["records"] for g in results),
                   full_g6_acceptance=False, independent_ev_validation=False)
    tmp = out / "summary.json.partial"
    tmp.write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    tmp.replace(out / "summary.json")
    return summary


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("replay_dir", type=Path)
    parser.add_argument("output_dir", type=Path)
    args = parser.parse_args()
    print(json.dumps(audit(args.replay_dir, args.output_dir), indent=2))

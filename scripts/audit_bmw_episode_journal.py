"""Audit durable episode replay for pinned, completed-window BMW trip streams.

Reads only the accepted source scenario output; publishes a separate receipt.
Never changes the original stream bytes or existing warning replay contract.
"""
import argparse
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path

from healthcar.durable_episode_journal import append_batch
from healthcar.episode_journal import replay_episode_journal, _canonical

ROOT = Path(__file__).resolve().parents[1]
TRIPS = ("TripA01", "TripA03", "TripA04", "TripA13", "TripA14", "TripA17", "TripA18", "TripA24")
FILENAME = "battery_new_input_results.jsonl"
REFERENCE = ROOT / "reports/g5_source_scenario_20261204/clean_checkout_replay.json"


def digest(data):
    return sha256(data).hexdigest()


def verify_trip(rows, trip):
    if not rows:
        raise ValueError("empty trip")
    for row in rows:
        if (row["identity"]["source_id"] != "BMW_PRIMARY_" + trip
                or row["identity"]["component"] != "battery"
                or row["task"] != "voltage_monitoring"
                or row["prediction"]["horizon"] != 0
                or row["timing"]["time_basis"] != "trip_elapsed_seconds"):
            raise ValueError("unexpected BMW task or trip identity")
        t = row["timing"]["as_of"]
        if type(t) not in (int, float) or t < 0 or t % 10 != 0:
            raise ValueError("not a completed 10-second clock")


def audit(replay_dir, output_dir, reference=REFERENCE):
    root, out = Path(replay_dir).resolve(), Path(output_dir).resolve()
    if root == out or root in out.parents or out in root.parents:
        raise ValueError("separate output directory required")
    raw_receipt = (root / "summary.json").read_bytes()
    receipt = json.loads(raw_receipt)
    if (receipt.get("schema_version") != "healthcar.source_scenario_result.v1"
            or receipt.get("status") != "passed" or receipt.get("do_not_consume") is not False):
        raise ValueError("passed source scenario required")
    raw_ref = Path(reference).read_bytes()
    refs = json.loads(raw_ref)["streams"]
    by_id = {}
    for source in receipt["sources"]:
        if source["id"] in by_id:
            raise ValueError("duplicate source ID")
        by_id[source["id"]] = source
    # Preflight all selected inputs before any output allocation.
    selected = {}
    for trip in TRIPS:
        source = by_id[trip]
        if source["adapter"] != "battery_electrical" or set(source["streams"]) != {FILENAME}:
            raise ValueError("unexpected BMW stream inventory")
        path = (root / trip / FILENAME).resolve()
        if not path.is_relative_to(root):
            raise ValueError("unsafe input path")
        raw = path.read_bytes()
        if digest(raw) != refs[trip] or source["streams"][FILENAME] != refs[trip]:
            raise ValueError("BMW pinned hash mismatch")
        rows = [json.loads(line) for line in raw.splitlines()]
        verify_trip(rows, trip)
        selected[trip] = rows
    out.mkdir(exist_ok=False)
    entries = []
    for trip, rows in selected.items():
        policy = {"max_gap": 10, "clear_after": 2}
        _, expected = replay_episode_journal(rows, **policy)
        if len(expected) != len(rows):
            raise ValueError("archive contains duplicate inputs")
        db = out / (trip + ".sqlite")
        cut = max(1, len(rows)//2)
        prefix = append_batch(db, rows[:cut], **policy)
        # A failed batch after a valid next row must roll back completely.
        if cut < len(rows):
            try:
                append_batch(db, [rows[cut], rows[0]], **policy)
            except ValueError:
                pass
            else:
                raise ValueError("invalid batch was not rejected")
            if append_batch(db, [], **policy) != prefix:
                raise ValueError("rollback changed committed prefix")
        recovered = append_batch(db, rows[cut:], **policy)
        if recovered != expected or append_batch(db, [rows[-1]], **policy) != expected:
            raise ValueError("recovered journal or retry mismatch")
        for row, event in zip(rows, recovered, strict=True):
            if (event["original_review"] != row["decision"]["review"]
                    or event["original_notification"] != row["decision"]["notification"]
                    or event["recommendation"] != row["decision"]["recommendation"]
                    or event["unavailable_reason"] != row["unavailable_reason"]):
                raise ValueError("original decision changed")
        entries.append({"trip": trip, "records": len(rows), "input_sha256": refs[trip],
                        "journal_sha256": digest(_canonical(recovered).encode()),
                        "transitions": dict(Counter(x["transition"] for x in recovered)),
                        "original_reviews": sum(x["original_review"] for x in recovered),
                        "original_notifications": sum(x["original_notification"] for x in recovered),
                        "rollback_exercised": cut < len(rows)})
    report = {"status": "passed", "scope": "BMW eight pinned trip streams only; research grouping",
              "source_receipt_sha256": digest(raw_receipt), "reference_sha256": digest(raw_ref),
              "policy": {"max_gap_seconds": 10, "clear_after": 2},
              "trips": entries, "records": sum(x["records"] for x in entries),
              "full_g6_acceptance": False, "independent_ev_validation": False}
    tmp = out / "summary.json.partial"
    tmp.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    tmp.replace(out / "summary.json")
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("replay_dir", type=Path)
    parser.add_argument("output_dir", type=Path)
    args = parser.parse_args()
    print(json.dumps(audit(args.replay_dir, args.output_dir), indent=2))

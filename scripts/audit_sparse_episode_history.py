"""Audit durable sparse Motor/Inverter histories on pinned scenario outputs."""
import argparse
from collections import Counter
import json
from pathlib import Path

from audit_bmw_episode_journal import REFERENCE, digest
from healthcar.durable_sparse_journal import append_sparse_batch
from healthcar.episode_journal import _canonical
from healthcar.warning_replay import WarningTracker

BEARINGS = ("Bearing1_1", "Bearing1_2", "Bearing2_1", "Bearing2_2", "Bearing3_1", "Bearing3_2")
CONFIG = {
    **{b: ("motor_persistence", "pronostia_new_input_results.jsonl", "result_jsonl_sha256",
           "motor", "PRONOSTIA_" + b, {"future_vibration_indicator": (300, "test_elapsed_seconds")})
       for b in BEARINGS},
    "motor": ("motor", "motor_new_input_results.jsonl", "runtime_jsonl_sha256",
              "motor", "PADERBORN_K001", {"bearing_condition_monitoring": (0, "source_measurement_datetime")}),
    "inverter": ("inverter", "inverter_new_input_results.jsonl", "result_jsonl_sha256",
                 "inverter", "NASA_IGBT_Device2", {"conditional_vce_monitoring": (0, "session_elapsed_seconds"),
                 "future_vce_indicator": (60, "session_elapsed_seconds")}),
}


def verify_rows(rows, name):
    _, _, _, component, asset, tasks = CONFIG[name]
    if not rows:
        raise ValueError("empty sparse history")
    counts = Counter()
    for row in rows:
        ident, timing, pred = row["identity"], row["timing"], row["prediction"]
        if (ident["component"] != component or ident["asset_id"] != asset
                or not isinstance(ident["source_id"], str) or not ident["source_id"].strip()
                or row["task"] not in tasks
                or (pred["horizon"], timing["time_basis"]) != tasks[row["task"]]
                or pred["horizon_unit"] != "seconds"
                or row["physical_failure_probability"] is not None):
            raise ValueError("unexpected sparse source/task identity")
        counts[row["task"]] += 1
    if set(counts) != set(tasks) or name == "inverter" and len(set(counts.values())) != 1:
        raise ValueError("unexpected task inventory")


def audit(replay_dir, output_dir, reference=REFERENCE):
    root, out = Path(replay_dir).resolve(), Path(output_dir).resolve()
    if root == out or root in out.parents or out in root.parents:
        raise ValueError("separate output directory required")
    receipt_bytes = (root/"summary.json").read_bytes()
    receipt = json.loads(receipt_bytes)
    if (receipt.get("schema_version") != "healthcar.source_scenario_result.v1"
            or receipt.get("status") != "passed" or receipt.get("do_not_consume") is not False):
        raise ValueError("passed source scenario required")
    ref_bytes = Path(reference).read_bytes()
    refs = json.loads(ref_bytes)["streams"]
    sources = {}
    for s in receipt["sources"]:
        if s["id"] in sources:
            raise ValueError("duplicate source ID")
        sources[s["id"]] = s
    selected = {}
    for name, (adapter, filename, hash_key, _, _, _) in CONFIG.items():
        source = sources[name]
        r = source["receipt"]
        if (source["adapter"] != adapter or set(source["streams"]) != {filename}
                or r.get("status") != "passed" or r.get(hash_key) != refs[name]):
            raise ValueError("unexpected sparse source receipt")
        if name in BEARINGS and (r.get("bearing_id") != name or r.get("forecast_policy") != "persistence"):
            raise ValueError("unexpected PRONOSTIA bearing/policy")
        if name == "motor" and r.get("bearing_id") != "K001":
            raise ValueError("unexpected Paderborn bearing")
        if name == "inverter" and (r.get("device_id"),r.get("session_id")) != ("Device2","Device2  1"):
            raise ValueError("unexpected IGBT session")
        path = (root/name/filename).resolve()
        if not path.is_relative_to(root):
            raise ValueError("unsafe input path")
        raw = path.read_bytes()
        if digest(raw) != refs[name] or source["streams"][filename] != refs[name]:
            raise ValueError("pinned stream hash mismatch")
        rows = [json.loads(line) for line in raw.splitlines()]
        if len(rows) != r.get("results" if name == "inverter" else "records"):
            raise ValueError("source count mismatch")
        verify_rows(rows, name)
        selected[name] = rows
    out.mkdir(exist_ok=False)
    results = []
    for name, rows in selected.items():
        tracker = WarningTracker("sparse")
        expected = [tracker.accept(row) for row in rows]
        db = out/(name+".sqlite")
        cut = max(1,len(rows)//2)
        prefix = append_sparse_batch(db, rows[:cut])
        if cut < len(rows) and cut >= 2:
            try:
                append_sparse_batch(db, [rows[cut],rows[0]])
            except ValueError:
                pass
            else:
                raise ValueError("invalid batch accepted")
            if append_sparse_batch(db, []) != prefix:
                raise ValueError("failed batch changed prefix")
        recovered = append_sparse_batch(db, rows[cut:])
        if recovered != expected or append_sparse_batch(db,[rows[-1]]) != expected:
            raise ValueError("recovery/retry mismatch")
        for raw,event in zip(rows,recovered,strict=True):
            if (event["episode"] is not None or event["open"] is not None
                    or event["original_review"] != raw["decision"]["review"]
                    or event["original_notification"] != raw["decision"]["notification"]
                    or event["recommendation"] != raw["decision"]["recommendation"]
                    or event["unavailable_reason"] != raw["unavailable_reason"]):
                raise ValueError("sparse decision changed")
        results.append(dict(source=name,records=len(rows),input_sha256=refs[name],
                            journal_sha256=digest(_canonical(recovered).encode()),
                            transitions=dict(Counter(e["transition"] for e in recovered)),
                            original_reviews=sum(e["original_review"] for e in recovered),
                            original_notifications=sum(e["original_notification"] for e in recovered),
                            rollback_exercised=cut < len(rows) and cut >= 2))
    summary=dict(status="passed",scope="pinned Motor and Inverter sparse observations only; no episodes inferred",
                 source_receipt_sha256=digest(receipt_bytes),reference_sha256=digest(ref_bytes),
                 sources=results,records=sum(x["records"] for x in results),
                 full_g6_acceptance=False,independent_ev_validation=False)
    tmp=out/"summary.json.partial"
    tmp.write_text(json.dumps(summary,indent=2,sort_keys=True)+"\n",encoding="utf-8")
    tmp.replace(out/"summary.json")
    return summary


if __name__ == "__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("replay_dir",type=Path)
    p.add_argument("output_dir",type=Path)
    a=p.parse_args()
    print(json.dumps(audit(a.replay_dir,a.output_dir),indent=2))

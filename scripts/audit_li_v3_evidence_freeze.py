"""Read-only audit of retained exploratory Li V3 receipts; never admits a cohort."""
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
NAMES = ("snapshot_detection", "threshold_drift", "hybrid_detector", "robust_calibration")
SCRIPTS = ("snapshot_detection", "threshold_drift", "hybrid_detector", "robust_calibration",
           "cell_localization", "cell_features", "snapshot_overlap")

def main():
    reports = {}
    digests = {}
    for name in NAMES:
        p = f"reports/p01_li_v3_{name}_20261212.json"
        raw = (ROOT/p).read_bytes()
        digests[p] = hashlib.sha256(raw).hexdigest()
        reports[name] = json.loads(raw)
    for name in SCRIPTS:
        p = f"scripts/audit_li_v3_{name}.py"
        digests[p] = hashlib.sha256((ROOT/p).read_bytes()).hexdigest()
    snap, drift, hybrid, robust = (reports[n] for n in NAMES)
    assert len({j["source_sha256"] for j in reports.values()}) == 1
    for j in reports.values():
        assert j["snapshot_count"] == 3407
        assert j["independent_vehicle_validation"] is False
        assert j["model_promoted"] is False
    assert drift["prior_confusion_parity"] is True
    assert hybrid["prior_threshold_confusion_parity_checks"] == 40
    assert robust["baseline_parity_blocks"] == 5
    parity = 0
    for i, f in enumerate(snap["folds"]):
        for name, m in f["features"].items():
            h = hybrid["folds"][i]["methods"][name]
            assert all(h[k] == m[k] for k in ("threshold","tp","fp","tn","fn"))
            parity += 1
        h = hybrid["folds"][i]["methods"]["hybrid_max"]
        v = robust["folds"][i]["methods"]["pooled_1_10"]
        assert all(h[k] == v[k] for k in ("threshold","tp","fp","tn","fn","roc_auc"))
    assert parity == 40
    out = {}
    for name, row in robust["summary"].items():
        folds = [f["methods"][name] for f in robust["folds"]]
        for k in ("tp","fp","tn","fn"):
            assert row[k] == sum(f[k] for f in folds)
        assert row["tp"] + row["fn"] == 2236 and row["fp"] + row["tn"] == 1171
        assert row["recall"] == row["tp"]/2236 and row["fpr"] == row["fp"]/1171
        passed = sum(f["recall"]>=.7 and f["fpr"]<=.1 and f["roc_auc"]>=.75 for f in folds)
        assert passed == row["blocks_meeting_all_three"]
        assert row["max_block_fpr"] == max(f["fpr"] for f in folds)
        assert row["min_block_recall"] == min(f["recall"] for f in folds)
        out[name] = {"recall":row["recall"],"fpr":row["fpr"],
                     "mean_within_block_auc":row["mean_within_block_auc"],"blocks_pass":passed}
    assert len(out)==6 and all(v["blocks_pass"]<5 for v in out.values())
    print(json.dumps({"source_sha256":snap["source_sha256"],"file_sha256":digests,
        "baseline_parity":parity,"hybrid_parity":5,"policy_summary":out,
        "scope":"immutable exploratory evidence snapshot, not frozen external scoring",
        "independent_vehicle_validation":False,"scientific_acceptance":False,
        "model_promoted":False,"p01":"PARTIAL","p02":"NOT_ACCEPTED"},sort_keys=True,allow_nan=False))

if __name__ == "__main__":
    main()

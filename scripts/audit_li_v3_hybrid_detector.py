"""Exploratory fixed hybrid scores on previously exposed Li V3 snapshots."""
import json
from pathlib import Path
import numpy as np
from sklearn.metrics import roc_auc_score, average_precision_score
from audit_li_v3_snapshot_detection import load, FEATURES, SHA, N, threshold, counts, check

STATIC = ("mean_abs_peer_residual_mv", "p95_abs_peer_residual_mv")
DYNAMIC = ("residual_sd_mv", "abs_residual_change_mv")

def scale_from_normal(normal):
    normal = np.asarray(normal, dtype=float)
    if normal.ndim != 2 or not len(normal) or not np.isfinite(normal).all():
        raise ValueError("invalid calibration features")
    median, q90 = np.quantile(normal, [.5, .9], axis=0)
    scale = q90 - median
    if (scale <= 0).any():
        raise ValueError("degenerate median-to-q90 scale; no adaptive fallback")
    return median, scale

def fusion(values, median, scale):
    z = (values - median) / scale
    static = z[:, :2].max(axis=1)
    dynamic = z[:, 2:].max(axis=1)
    return {"static_max": static, "dynamic_max": dynamic,
            "hybrid_max": np.maximum(static, dynamic),
            "hybrid_equal_mean": (static + dynamic) / 2}

def evaluate(s, y, labels, normal, test):
    t = threshold(s[normal])
    pred = s[test] > t
    yt = y[test]
    c = counts(yt, pred)
    cal_fp = int((s[normal] > t).sum())
    assert cal_fp <= len(normal)//10
    c.update(threshold=t, calibration_false_positives=cal_fp,
             calibration_normal_count=len(normal), calibration_fpr=cal_fp/len(normal),
             roc_auc=float(roc_auc_score(yt, s[test])),
             average_precision=float(average_precision_score(yt, s[test])),
             code_present={})
    for k in (1, 2, 3, 4):
        mask = (labels[test] == k).any(axis=1)
        c["code_present"][str(k)] = {"count": int(mask.sum()),
             "detected": int((pred & mask).sum()),
             "recall": float(pred[mask].mean()) if mask.any() else None}
    return c

def guards():
    check()
    a = np.arange(40, dtype=float).reshape(10, 4)
    med, scale = scale_from_normal(a)
    s = fusion(a, med, scale)
    assert np.array_equal(s["hybrid_max"], np.maximum(s["static_max"], s["dynamic_max"]))
    changed = a.copy()
    changed[-1] += 1e6
    m1, d1 = scale_from_normal(a[:-1])
    m2, d2 = scale_from_normal(changed[:-1])
    assert np.array_equal(m1, m2) and np.array_equal(d1, d2)
    try:
        scale_from_normal(np.ones((10, 4)))
    except ValueError:
        pass
    else:
        raise AssertionError("degenerate calibration accepted")

def main():
    guards()
    x, labels, _ = load()
    y = (labels != 0).any(axis=1)
    assert len(y) == N and y.sum() == 2236 and (~y).sum() == 1171
    scores = x.max(axis=1)
    assert np.isfinite(scores).all()
    cols = [FEATURES.index(k) for k in STATIC + DYNAMIC]
    prior = json.loads((Path(__file__).resolve().parents[1] /
        "reports/p01_li_v3_snapshot_detection_20261212.json").read_text())
    blocks = np.array_split(np.arange(N), 5)
    folds = []
    for i, test in enumerate(blocks):
        cal = np.concatenate([b for j, b in enumerate(blocks) if j != i])
        normal = cal[~y[cal]]
        assert not np.intersect1d(cal, test).size
        assert np.unique(y[test]).size == 2
        med, scale = scale_from_normal(scores[normal][:, cols])
        methods = {k: scores[:, j] for j, k in enumerate(FEATURES)}
        methods.update(fusion(scores[:, cols], med, scale))
        rows = {k: evaluate(s, y, labels, normal, test) for k, s in methods.items()}
        for k in FEATURES:
            old = prior["folds"][i]["features"][k]
            assert all(rows[k][key] == old[key] for key in ("threshold", "tp", "fp", "tn", "fn"))
        folds.append({"block": i+1, "test_count": len(test), "calibration_count": len(cal),
                      "normal_median": dict(zip(STATIC+DYNAMIC, map(float, med))),
                      "normal_q90_minus_median": dict(zip(STATIC+DYNAMIC, map(float, scale))),
                      "methods": rows})
    summary = {}
    for k in folds[0]["methods"]:
        rows = [f["methods"][k] for f in folds]
        a = {key: sum(row[key] for row in rows) for key in ("tp","fp","tn","fn")}
        assert a["tp"]+a["fn"] == 2236 and a["fp"]+a["tn"] == 1171
        a.update(recall=a["tp"]/2236, fpr=a["fp"]/1171,
                 precision=a["tp"]/(a["tp"]+a["fp"]) if a["tp"]+a["fp"] else None,
                 mean_within_block_auc=float(np.mean([r["roc_auc"] for r in rows])),
                 mean_within_block_ap=float(np.mean([r["average_precision"] for r in rows])),
                 max_block_fpr=max(r["fpr"] for r in rows),
                 min_block_recall=min(r["recall"] for r in rows),
                 blocks_meeting_recall_fpr=sum(r["recall"]>=.7 and r["fpr"]<=.1 for r in rows),
                 blocks_meeting_all_three=sum(r["recall"]>=.7 and r["fpr"]<=.1 and r["roc_auc"]>=.75 for r in rows))
        a["code_present"] = {}
        for code in ("1","2","3","4"):
            n = sum(r["code_present"][code]["count"] for r in rows)
            d = sum(r["code_present"][code]["detected"] for r in rows)
            a["code_present"][code] = {"count": n, "detected": d, "recall": d/n if n else None}
        summary[k] = a
    print(json.dumps({"source_sha256": SHA, "snapshot_count": N, "folds": folds,
        "summary": summary, "prior_threshold_confusion_parity_checks": 40,
        "scope": "exploratory retrospective fixed fusion; previously exposed release-order blocks",
        "synthetic_guards_passed": True, "test_threshold_retuned": False,
        "calibration_test_snapshot_overlap": False, "independent_vehicle_validation": False,
        "physical_vehicle_identity_verified": False, "fault_onset_verified": False,
        "model_promoted": False, "raw_data_published": False},
        sort_keys=True, allow_nan=False), flush=True)

if __name__ == "__main__":
    main()

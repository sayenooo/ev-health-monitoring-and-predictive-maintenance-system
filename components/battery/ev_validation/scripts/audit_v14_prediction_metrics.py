"""Re-execute frozen v14 and independently score its in-memory outer predictions.

Only aggregate evidence is exported. No vehicle identifiers, raw data, or scores
are persisted. Original v14 implementation and protocol remain unchanged.
"""
import argparse
import hashlib
import json
import math
from pathlib import Path

import numpy as np
import strict_calibration_v14 as v14

EXPECTED = {
    "brand1": (198, 155, 13, 11, 19, 0.8353174603174605, 0.6197770719404684),
    "brand2": (49, 31, 2, 6, 10, 0.7736742424242424, 0.6881286661005865),
    "brand3": (100, 83, 8, 3, 6, 0.945054945054945, 0.4992360580595875),
}
CHOICES = {
    "brand1": ["logistic", "logistic", "et", "logistic", "et"],
    "brand2": ["et", "logistic", "logistic", "et", "logistic"],
    "brand3": ["et"] * 5,
}


def independent(y, scores, predictions):
    y, scores, predictions = map(np.asarray, (y, scores, predictions))
    if not (y.shape == scores.shape == predictions.shape and y.ndim == 1):
        raise ValueError("shape mismatch")
    if set(y) != {0, 1} or not set(predictions) <= {0, 1} or not np.isfinite(scores).all():
        raise ValueError("invalid scores or labels")
    pos, neg = scores[y == 1], scores[y == 0]
    comparisons = pos[:, None] - neg[None, :]
    auc = float(((comparisons > 0).sum() + .5 * (comparisons == 0).sum()) / comparisons.size)
    # AP uses grouped tied scores, accumulating recall increments at each threshold.
    tp_seen = fp_seen = 0
    ap = 0.
    for s in sorted(set(scores), reverse=True):
        mask = scores == s
        added_pos = int(np.sum(mask & (y == 1)))
        tp_seen += added_pos
        fp_seen += int(np.sum(mask & (y == 0)))
        ap += added_pos / len(pos) * tp_seen / (tp_seen + fp_seen)
    tn, fp, fn, tp = [int(np.sum((y == a) & (predictions == b)))
                      for a, b in ((0, 0), (0, 1), (1, 0), (1, 1))]
    return dict(evs=len(y), TN=tn, FP=fp, FN=fn, TP=tp, auc=auc,
                AP=ap, recall=tp/(tp+fn), fpr=fp/(fp+tn),
                prevalence=len(pos)/len(y))


def close(a, b):
    if not math.isclose(a, b, rel_tol=1e-12, abs_tol=1e-12):
        raise ValueError(f"metric mismatch {a} != {b}")


def run(output):
    original = v14.metrics
    rows = []

    def checked(y, score, predicted):
        result = original(y, score, predicted)
        recalculated = independent(y, score, predicted)
        for k, value in recalculated.items():
            close(value, result[k])
        rows.append(recalculated)
        return result

    protocol = json.loads(v14.PROTOCOL.read_text())
    if protocol["promotion_allowed"] or protocol["fresh_independent_cohort"]:
        raise ValueError("unexpected protocol")
    v14.metrics = checked
    try:
        result = v14.evaluate(protocol, list(v14.build_plan(protocol, v14.load_roles(protocol))))
    finally:
        v14.metrics = original
    if len(rows) != 3 or sum(r["evs"] for r in rows) != 347:
        raise ValueError("outer evaluation inventory")
    for row, original_result in zip(rows, result["results"]):
        brand = original_result["brand"]
        row["brand"] = brand
        for key, expected in zip(("evs", "TN", "FP", "FN", "TP", "auc", "AP"), EXPECTED[brand]):
            close(row[key], expected)
        if original_result["numeric_gates_met"]:
            raise ValueError("historical gate changed")
        choices = [x["method"] for x in result["choices"] if x["brand"] == brand]
        if choices != ["old__" + x for x in CHOICES[brand]]:
            raise ValueError("historical model choices changed")
    receipt = dict(status="PASS_SCOPED", scope="new retrospective replay; independent arithmetic on in-memory outer scores; not historical row-byte attestation",
                   original_receipt_sha256="69ee6c5afceca3d2d9a6a98e1ba00f5aa12137ac1f63433cc7c36e226434e922",
                   original_code_sha256=hashlib.sha256(Path(v14.__file__).read_bytes()).hexdigest(),
                   protocol_sha256=hashlib.sha256(v14.PROTOCOL.read_bytes()).hexdigest(),
                   outer_rows=347, outer_folds=result["outer_folds"], inner_fits=result["inner_fits"],
                   final_fits=result["final_fits"], results=rows, all_historical_choices_match=True,
                   independent_field_validation=False, promotion_allowed=False, individual_scores_persisted=False)
    with output.open("x", encoding="utf8") as f:
        json.dump(receipt, f, indent=2, allow_nan=False)
        f.write("\n")
    print(json.dumps(receipt, indent=2, allow_nan=False))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--output", type=Path, required=True)
    run(p.parse_args().output)

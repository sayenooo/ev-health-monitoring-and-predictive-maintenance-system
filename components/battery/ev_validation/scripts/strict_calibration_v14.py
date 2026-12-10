"""Retrospective old-feature study with calibration isolated before selection.

No production model, no new blind cohort, no raw-response reconstruction.
"""
import argparse
import hashlib
import json
import math
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.model_selection import StratifiedKFold
from sklearn.ensemble import ExtraTreesClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from develop_profiles_v7 import cut, metrics
from develop_profiles_v9 import rank_candidates

ROOT = Path(__file__).resolve().parents[1]
PROTOCOL = ROOT / "protocols/strict_calibration_v14.json"
METHODS = ("old__logistic", "old__et")
BRANDS = ("brand1", "brand2", "brand3")


def require(ok, message):
    if not ok:
        raise ValueError(message)


def keys(frame):
    require(frame.car.is_unique, "duplicate vehicle")
    return set(frame.car)


def partition(frames, expected):
    seen = set()
    for frame in frames:
        ids = keys(frame)
        require(ids and not seen & ids, "empty or overlapping role")
        seen.update(ids)
    require(seen == expected, "role inventory mismatch")


def load_roles(protocol):
    raw = (ROOT / protocol["outer_roles"]).read_bytes()
    blob = hashlib.sha1(f"blob {len(raw)}\0".encode() + raw).hexdigest()
    require(blob == protocol["outer_roles_git_blob"], "historical role bytes changed")
    roles = pd.read_csv(ROOT / protocol["outer_roles"])
    return roles[roles.inner == -1].copy()


def inner_roles(development, splits, seed):
    """The caller must first remove final calibration and outer test vehicles."""
    development = development.sort_values("car").reset_index(drop=True)
    require(development.label.value_counts().min() >= splits, "insufficient inner classes")
    universe = keys(development)
    covered = []
    for inner, (i, j) in enumerate(StratifiedKFold(splits, shuffle=True, random_state=seed).split(development, development.label)):
        pool, val = development.iloc[i], development.iloc[j]
        normals = pool.loc[pool.label == 0, "car"].to_numpy().copy()
        np.random.default_rng(seed + 100 + inner).shuffle(normals)
        count = max(9, math.ceil(.35 * len(normals)))
        require(len(normals) - count >= 4, "insufficient fit normals after calibration")
        cal = pool[pool.car.isin(normals[:count])]
        fit = pool[~pool.car.isin(normals[:count])]
        partition((fit, cal, val), universe)
        require(fit.label.nunique() == val.label.nunique() == 2 and cal.label.eq(0).all() and len(cal) >= 9, "inner role labels")
        covered.extend(val.car.tolist())
        yield inner, fit, cal, val
    require(len(covered) == len(universe) and set(covered) == universe, "inner validation coverage")


def build_plan(protocol, outer):
    for brand in BRANDS:
        cohort = set(outer[outer.source == brand].car)
        covered = []
        for fold in range(5):
            group = outer[(outer.source == brand) & (outer.fold == fold)]
            development, final_cal, test = (group[group.role == role][["car", "label"]].copy()
                                           for role in ("fit", "calibration", "outer_development"))
            partition((development, final_cal, test), cohort)
            require(final_cal.label.eq(0).all() and len(final_cal) >= 9, "final calibration")
            seed = protocol["seed"] + 1000 * BRANDS.index(brand) + 10 * fold
            inner = list(inner_roles(development, protocol["inner_folds"][brand], seed))
            forbidden = keys(final_cal) | keys(test)
            require(all(not forbidden & keys(x) for _, *parts in inner for x in parts), "final calibration/test leakage")
            covered.extend(test.car.tolist())
            yield brand, fold, development, final_cal, test, inner
        require(len(covered) == len(cohort) and set(covered) == cohort, "outer coverage")


def estimator(name):
    if name == "old__logistic":
        return make_pipeline(StandardScaler(), LogisticRegression(C=.1, class_weight="balanced", max_iter=5000, random_state=20261105))
    if name == "old__et":
        return ExtraTreesClassifier(n_estimators=300, min_samples_leaf=2, max_features=.5, class_weight="balanced", random_state=20261105, n_jobs=1)
    raise ValueError("unregistered method")


def evaluate(protocol, plan):
    for name, pin in protocol["hashes"].items():
        require(hashlib.sha256((ROOT / name).read_bytes()).hexdigest() == pin, "processed source changed: " + name)
    names = json.loads((ROOT / "data/processed/vehicle_feature_names.json").read_text())
    require(not set(names) & {"car", "label", "source", "timestamp", "mileage", "snippets_sampled", "snippets_available"}, "forbidden feature")
    frames = {b: pd.read_csv(ROOT / f"data/processed/{b}_vehicle_features.csv").set_index("car", verify_integrity=True) for b in BRANDS}
    choices, results, inner_fits = [], [], 0
    for brand, fold, dev, cal, test, inner in plan:
        data = frames[brand]
        require(set(data.index) == keys(dev) | keys(cal) | keys(test), "feature inventory")
        for part in (dev, cal, test):
            require(np.array_equal(data.loc[part.car, "label"].to_numpy(), part.label.to_numpy()), "label mismatch")
        require(np.isfinite(data[names].to_numpy(float)).all(), "nonfinite features")

        def x(part):
            return data.loc[part.car, names].to_numpy(float)

        inner_rows = []
        for i, fit, ic, val in inner:
            for method in METHODS:
                model = estimator(method).fit(x(fit), fit.label)
                cs = model.predict_proba(x(ic))[:, 1]
                vs = model.predict_proba(x(val))[:, 1]
                threshold = cut(cs)
                require(np.isfinite(threshold), "undefined calibration threshold")
                inner_fits += 1
                inner_rows.extend(dict(inner=i, method=method, car=int(c), label=int(y), score=float(s), predicted_anomaly=int(s > threshold))
                                  for c, y, s in zip(val.car, val.label, vs))
        rank = rank_candidates(pd.DataFrame(inner_rows))
        winner = rank.iloc[0].method
        # Only this point accesses the reserved calibration feature matrix.
        model = estimator(winner).fit(x(dev), dev.label)
        cs = model.predict_proba(x(cal))[:, 1]
        ts = model.predict_proba(x(test))[:, 1]
        threshold = cut(cs)
        require(np.isfinite(threshold), "undefined final threshold")
        choices.append(dict(brand=brand, fold=fold, method=winner, final_calibration=len(cal), inner_folds=len(inner),
                            inner_selection=rank.to_dict("records")))
        results.extend(dict(brand=brand, car=int(c), label=int(y),
                            score=float(1 - (1 + np.sum(cs >= s)) / (len(cs) + 1)),
                            predicted_anomaly=int(s > threshold)) for c, y, s in zip(test.car, test.label, ts))
    scores = []
    for brand, q in pd.DataFrame(results).groupby("brand"):
        require(q.car.is_unique and q.label.nunique() == 2, "outer result inventory")
        m = metrics(q.label, q.score, q.predicted_anomaly)
        scores.append(dict(brand=brand, **m, numeric_gates_met=bool(m["auc"] >= .75 and m["recall"] >= .7 and m["fpr"] <= .1 and m["AP"] > m["prevalence"])))
    require(len(results) == 347 and inner_fits == 120 and len(choices) == 15, "execution inventory")
    return dict(status="DEVELOPMENT_ONLY", independent_final_test=False, promotion_allowed=False,
                outer_calibration_selection_overlap=0, outer_folds=len(choices), inner_fits=inner_fits,
                final_fits=len(choices), results=scores, choices=choices,
                scope="two original-feature candidates only; all source IDs previously disclosed")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--output", type=Path, required=True)
    a = p.parse_args()
    protocol = json.loads(PROTOCOL.read_text())
    require(protocol["promotion_allowed"] is False and protocol["fresh_independent_cohort"] is False, "research only")
    plan = list(build_plan(protocol, load_roles(protocol)))
    result = evaluate(protocol, plan)
    with a.output.open("x", encoding="utf8") as f:
        json.dump(result, f, indent=2, allow_nan=False)
        f.write("\n")
    print(json.dumps({k: v for k, v in result.items() if k != "choices"}, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()

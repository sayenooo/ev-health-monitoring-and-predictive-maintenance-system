"""Rebuild the BMW electrical Ridge baseline using the frozen trip splits."""
import argparse
from io import BytesIO
import json
from pathlib import Path
from zipfile import ZipFile

import numpy as np
import pandas as pd

from run_bmw_new_input import BMW, ROOT, require, sha256_file
from run_battery import ALL, COLS, estimate, fit_model, gitblob, models


def verify(archive):
    registry = json.loads((ROOT / "components/research_packages.json").read_text())
    archive_hash = sha256_file(archive)
    require(archive_hash == registry["packages"]["battery"]["sha256"],
            "BMW archive SHA-256 mismatch")
    with ZipFile(archive) as package:
        def read(path):
            return package.read("HealthCar_Battery/" + path)

        roles = json.loads(read("results/monitoring_roles.json"))
        comparison = pd.read_csv(BytesIO(read("results/monitoring_model_comparison.csv")))
        windows = {}
        for trip, (source_hash, count) in BMW.items():
            raw = read(f"data/raw/{trip}.csv")
            require(gitblob(raw) == source_hash, "BMW source blob changed")
            frame = pd.read_csv(BytesIO(raw), sep=";", encoding="latin1")
            require(len(frame) == count, "BMW row count changed")
            frame = frame.rename(columns=COLS)
            grouped = frame.groupby(np.floor((frame.source_time_s + 1e-6) / 10))
            complete = grouped[ALL].mean().loc[grouped.size() == 100].iloc[1:].copy()
            complete["regime"] = np.select(
                [complete.speed_kmh < 2, complete.speed_kmh < 60],
                ["stationary", "urban"], default="fast")
            windows[trip] = complete

    folds = []
    for role in roles:
        trips = role["refit_trips"]
        calibration, heldout = role["calibration_trip"], role["heldout_trip"]
        require(len(set(trips + [calibration, heldout])) == len(trips) + 2,
                "BMW fold roles overlap")
        model = fit_model("electrical_ridge", models()["electrical_ridge"],
                          pd.concat([windows[trip] for trip in trips]))
        reference = comparison[(comparison.test_trip == heldout)
                               & (comparison.model == "electrical_ridge")].iloc[0]
        cal, test = windows[calibration], windows[heldout]
        cal_error = abs(cal.voltage_v.to_numpy() - estimate(model, cal))
        error = abs(test.voltage_v.to_numpy() - estimate(model, test))
        thresholds = {"global": float(np.quantile(cal_error, .975))}
        for regime in ("stationary", "urban", "fast"):
            subset = cal_error[cal.regime.to_numpy() == regime]
            thresholds[regime] = (float(np.quantile(subset, .975)) if len(subset) >= 12
                                  else thresholds["global"])
        require(np.isclose(error.mean(), reference.test_mae_v, rtol=0, atol=1e-10),
                "BMW electrical Ridge does not reproduce archived holdout MAE")
        bounds = np.array([thresholds[regime] for regime in test.regime])
        ridge = model["model"].named_steps["ridge"]
        scaler = model["model"].named_steps["standardscaler"]
        folds.append({
            "heldout_trip": heldout, "refit_trips": trips, "calibration_trip": calibration,
            "test_rows": len(error), "mae_v": float(error.mean()),
            "rmse_v": float(np.sqrt(np.mean(error ** 2))),
            "coverage": float(np.mean(error <= bounds)),
            "mean_interval_width_v": float(np.mean(2 * bounds)),
            "thresholds_v": thresholds, "features": ["current_a", "soc_pct"],
            "coefficients": ridge.coef_.tolist(), "intercept": float(ridge.intercept_),
            "feature_means": scaler.mean_.tolist(), "feature_scales": scaler.scale_.tolist(),
        })
    require(len(folds) == len(BMW) and len({r["heldout_trip"] for r in folds}) == len(BMW),
            "BMW holdout coverage incomplete")
    return {
        "scope": "BMW research baseline rebuilt from original windows using archived roles",
        "archive_sha256": archive_hash, "folds": folds,
        "scored_windows": sum(r["test_rows"] for r in folds),
        "weighted_mae_v": float(np.average([r["mae_v"] for r in folds],
                                            weights=[r["test_rows"] for r in folds])),
        "runtime_switched": False,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    args = parser.parse_args()
    print(json.dumps(verify(args.archive), indent=2, allow_nan=False))

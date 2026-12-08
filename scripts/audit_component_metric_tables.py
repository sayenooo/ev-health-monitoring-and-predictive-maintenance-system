"""Audit retained component metric tables, never fit models or approve field use."""
import argparse
import csv
import hashlib
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def audit(root=ROOT):
    root = Path(root)
    hashes = {}

    def read(path):
        data = (root / path).read_bytes()
        hashes[path] = hashlib.sha256(data).hexdigest()
        return data.decode("utf-8")

    def rows(path):
        return list(csv.DictReader(read(path).splitlines()))

    def obj(path):
        return json.loads(read(path))

    def num(row, key):
        value = float(row[key])
        if not math.isfinite(value) or value < 0:
            raise ValueError(f"invalid metric {key}")
        return value

    def check(actual, expected, name):
        if not math.isclose(actual, expected, rel_tol=1e-10, abs_tol=1e-10):
            raise ValueError(f"metric mismatch: {name}: {actual} != {expected}")

    def weighted(group, metric, weight):
        weights = [num(r, weight) for r in group]
        if not weights or min(weights) <= 0:
            raise ValueError("empty or nonpositive metric denominator")
        return sum(w * num(r, metric) for w, r in zip(weights, group)) / sum(weights)

    battery = "components/battery/results/"
    motor = "components/motor/results/models/"
    trips = rows(battery + "monitoring_by_trip.csv")
    bmw = obj(battery + "monitoring_summary.json")
    if len(trips) != 8 or len({r["test_trip"] for r in trips}) != 8:
        raise ValueError("unexpected BMW trip cohort")
    n = sum(num(r, "test_n") for r in trips)
    check(n, bmw["scored_windows"], "BMW windows")
    check(weighted(trips, "mae_v", "test_n"), bmw["mae_v"], "BMW MAE")
    check(weighted(trips, "empirical_interval_coverage", "test_n"),
          bmw["empirical_interval_coverage"], "BMW coverage")
    check(weighted(trips, "mean_interval_width_v", "test_n"),
          bmw["mean_interval_width_v"], "BMW width")
    rmse = math.sqrt(sum(num(r, "test_n") * num(r, "rmse_v") ** 2
                         for r in trips) / n)
    held = rows(battery + "nasa_unseen_cells/heldout_cell_metrics.csv")
    summaries = rows(battery + "nasa_unseen_cells/summary_by_horizon.csv")
    if len(held) != 12 or sorted(int(r["horizon"]) for r in summaries) != [1, 5, 10]:
        raise ValueError("unexpected NASA cell/horizon cohort")
    nasa = []
    for row in summaries:
        group = [r for r in held if r["horizon"] == row["horizon"]]
        if len(group) != 4 or len({r["heldout_cell"] for r in group}) != 4:
            raise ValueError("unexpected NASA cell count")
        check(sum(num(r, "test_n") for r in group), num(row, "test_samples"), "NASA count")
        for source, dest in [("test_model_mae_pp", "pooled_model_mae_pp"),
                             ("test_persistence_mae_pp", "pooled_persistence_mae_pp"),
                             ("test_mean_drift_mae_pp", "pooled_drift_mae_pp"),
                             ("model_interval_coverage", "pooled_model_coverage")]:
            check(weighted(group, source, "test_n"), num(row, dest), dest)
        check(sum(num(r, "model_interval_width_pp") for r in group) / 4,
              num(row, "mean_model_width_pp"), "NASA width")
        nasa.append({"horizon_cycles": int(row["horizon"]),
                     "pooled_mae_pp": num(row, "pooled_model_mae_pp"),
                     "pooled_coverage": num(row, "pooled_model_coverage"),
                     "mean_cell_width_pp": num(row, "mean_model_width_pp")})

    regimes = rows(motor + "A_by_regime.csv")
    decision = obj(motor + "decision_summary.json")
    execution = obj(motor + "motor_execution_summary.json")
    motor_a = []
    for branch in ("currents", "vibration", "fusion"):
        group = [r for r in regimes if r["branch"] == branch]
        overall = [r for r in group if r["condition"] == "ALL"]
        parts = [r for r in group if r["condition"] != "ALL"]
        if len(overall) != 1 or len(parts) != 4 or len({r["condition"] for r in parts}) != 4:
            raise ValueError("unexpected Motor A group count")
        overall = overall[0]
        saved = next(r for r in decision["A_selected_pooled_by_branch"] if r["branch"] == branch)
        for key in ("n", "macro_f1", "damage_recall", "notifications"):
            check(num(overall, key), saved[key], f"Motor {branch} {key}")
        for key in ("n", "notifications"):
            check(sum(num(r, key) for r in parts), num(overall, key), f"Motor {branch} {key} totals")
        motor_a.append({"branch": branch, "macro_f1": num(overall, "macro_f1"),
                        "damage_recall": num(overall, "damage_recall"),
                        "notifications": int(overall["notifications"])})
    comparison = rows(motor + "B_model_comparison.csv")
    out = {}
    for flag in ("selected", "best_tuning_baseline"):
        group = [r for r in comparison if r[flag] == "True"]
        if len(group) != 6 or len({r["test_bearing"] for r in group}) != 6:
            raise ValueError("unexpected Motor B cohort")
        out[flag] = {metric: sum(num(r, metric) for r in group) / 6
                     for metric in ("test_mae_log", "test_rmse_log")}
    check(out["selected"]["test_mae_log"], decision["B_mean_bearing_selected_mae_log"], "Motor B selected MAE")
    check(out["best_tuning_baseline"]["test_mae_log"], decision["B_mean_bearing_baseline_mae_log"], "Motor B baseline MAE")
    check(execution["B"]["mean_bearing_coverage"], decision["B_mean_bearing_interval_coverage"], "Motor B coverage")
    return {"scope": "retained_metric_table_consistency_only",
            "independent_ev_acceptance": False,
            "model_training_performed": False,
            "bmw": {"scored_windows": int(n), "pooled_rmse_v": rmse,
                    "coverage": bmw["empirical_interval_coverage"],
                    "width_v": bmw["mean_interval_width_v"]},
            "nasa": nasa, "motor_a": motor_a,
            "motor_b": {**out, "coverage": execution["B"]["mean_bearing_coverage"],
                        "width_log": execution["B"]["mean_interval_width_log"]},
            "source_sha256": hashes}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=ROOT)
    args = parser.parse_args()
    print(json.dumps(audit(args.root), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()

"""Fixed conditional-prevalence benchmark, not a telemetry-based prefix model.

Only aggregate parameters and metrics are exported. The completed-session
release cannot establish prospective activity or report latency. Duration and
end codes are used exclusively for retrospective eligibility and targets.
"""
import argparse
import hashlib
import json
from pathlib import Path
from zipfile import ZipFile

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
PROTOCOL = ROOT / "components/charging/landmark_baseline_protocol.json"
FLAGS = ("is_full_charge", "is_user_stop", "is_nonsystem_fault",
         "is_system_issue", "is_EV_fault", "is_other_fault")


def prepare(frame):
    d = frame.copy()
    if not d[list(FLAGS)].isin([0, 1]).all().all() or not d[list(FLAGS)].sum(axis=1).eq(1).all():
        raise ValueError("end flags must be one-hot binary")
    for name in ("Start Time", "End Time"):
        d[name] = pd.to_datetime(d[name].astype(str).str.replace("\t", "", regex=False).str.strip(), errors="raise")
    if d[["Start Time", "End Time"]].isna().any().any():
        raise ValueError("missing source clock")
    d["duration_s"] = (d["End Time"] - d["Start Time"]).dt.total_seconds()
    d = d.loc[d.duration_s.gt(0)].copy()
    d["technical"] = d[list(FLAGS[2:5])].max(axis=1).eq(1)
    return d


def fit_baseline(prepared, protocol):
    boundary = pd.Timestamp(protocol["train_end_exclusive"])
    # Conservative completed-record purge. No test/selection/calibration input.
    tr = prepared.loc[prepared["Start Time"].lt(boundary) & prepared["End Time"].lt(boundary)]
    if tr.empty:
        raise ValueError("no completed training records before boundary")
    horizon = protocol["horizon_from_start_minutes"] * 60
    params = {}
    for minute in (0, *protocol["landmarks_minutes"]):
        at_risk = tr.loc[tr.duration_s.gt(minute * 60)]
        if at_risk.empty:
            raise ValueError("empty landmark training cohort")
        positives = int((at_risk.technical & at_risk.duration_s.le(horizon)).sum())
        params[str(minute)] = {"n": len(at_risk), "positives": positives,
                               "probability": positives / len(at_risk)}
    return params


def forecast(parameters, minute, active_confirmed):
    """Research-only conditional risk; no end/duration/outcome is accepted.

    Caller must establish activity independently at issue, not infer it from a
    subsequently completed record. Parameters describe released completed
    sessions only; this function does not authorize product deployment.
    """
    if type(minute) is not int or minute not in (5, 10, 15):
        raise ValueError("unsupported landmark")
    return {"status": "research_only" if active_confirmed is True else "insufficient_data",
            "probability": parameters[str(minute)]["probability"] if active_confirmed is True else None,
            "remaining_horizon_s": (30 - minute) * 60,
            "telemetry_based": False, "deployment_authorized": False}


def evaluate(frame, protocol):
    d = prepare(frame)
    params = fit_baseline(d, protocol)
    horizon = pd.Timedelta(minutes=protocol["horizon_from_start_minutes"])
    test = d.loc[d["Start Time"].ge(pd.Timestamp(protocol["test_start_inclusive"]))
                 & d["Start Time"].lt(pd.Timestamp(protocol["test_end_exclusive"]))
                 & (d["Start Time"] + horizon).le(d["End Time"].max())]
    rows = []
    for minute in protocol["landmarks_minutes"]:
        cohort = test.loc[test.duration_s.gt(minute * 60)]
        y = (cohort.technical & cohort.duration_s.le(horizon.total_seconds())).astype(int)
        p = params[str(minute)]["probability"]
        p0 = params["0"]["probability"]
        brier = float(((y - p) ** 2).mean()) if len(y) else None
        comparator = float(((y - p0) ** 2).mean()) if len(y) else None
        rows.append({"landmark_min": minute, "test_n": len(y), "test_positives": int(y.sum()),
                     "excluded_ended_sessions": len(test) - len(y),
                     "probability": p, "session_start_probability": p0,
                     "brier": brier, "session_start_brier_same_population": comparator,
                     "relative_brier_gain": 1 - brier / comparator if comparator else None,
                     "roc_auc": 0.5 if y.nunique() == 2 else None,
                     "average_precision": float(y.mean()) if y.sum() else None})
    return {"valid_source_rows": len(d), "parameters": params, "test": rows,
            "scope": "retrospective completed-session conditional prevalence; previously exposed release",
            "actual_prefix_coverage_verified": False, "report_clocks_verified": False,
            "independent_network": False, "scientific_acceptance": False,
            "model_promoted": False, "deployment_authorized": False}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    protocol = json.loads(PROTOCOL.read_text())
    digest = hashlib.sha256(args.archive.read_bytes()).hexdigest()
    if digest != protocol["source_sha256"] or args.archive.stat().st_size != 14901412:
        raise ValueError("source archive identity mismatch")
    with ZipFile(args.archive) as z:
        if z.testzip() is not None:
            raise ValueError("archive CRC failure")
        with z.open("Dataset/Charging_Data.csv") as f:
            frame = pd.read_csv(f, encoding="gb18030")
    if len(frame) != 441077:
        raise ValueError("unexpected original row count")
    result = evaluate(frame, protocol)
    result.update(source_sha256=digest, protocol_sha256=hashlib.sha256(PROTOCOL.read_bytes()).hexdigest(),
                  script_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest())
    args.output.write_text(json.dumps(result, indent=2, allow_nan=False) + "\n")
    print(json.dumps(result, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()

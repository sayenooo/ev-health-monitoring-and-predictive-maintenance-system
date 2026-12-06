"""Summarize the separate verified G5 research workflows in one report."""
import argparse
import csv
import json
from pathlib import Path

from run_source_scenario import digest

ROOT = Path(__file__).resolve().parents[1]
NASA_INPUT = ROOT / "results/iteration15/REAL_NASA_UNSEEN_CELL/heldout_cell_predictions.csv"


def report(source, charging, soh):
    scenario, session, protocol = (
        json.loads(path.read_text(encoding="utf-8"))
        for path in (source, charging, soh / "protocol.json")
    )
    if (scenario.get("schema_version") != "healthcar.source_scenario_result.v1"
            or scenario.get("status") != "passed"
            or scenario.get("do_not_consume") is not False):
        raise ValueError("A completed source scenario receipt is required")
    if (session.get("scope") != "focused_charging_original_source_replay_only"
            or session.get("status") != "passed"
            or session.get("charging_session_risk_verified") is not True
            or session.get("original_reference_immutable") is not True):
        raise ValueError("A completed frozen Charging receipt is required")
    if Path(protocol["source_predictions"]).resolve() != NASA_INPUT.resolve():
        raise ValueError("Battery SOH must use the registered NASA research input")
    policy_path = soh / "policy_summary.csv"
    with policy_path.open(encoding="utf-8", newline="") as stream:
        policies = list(csv.DictReader(stream))
    if not policies:
        raise ValueError("Battery SOH policy summary is empty")
    return {
        "schema_version": "healthcar.g5_workflow_report.v1",
        "source_scenario": {
            "receipt_sha256": digest(source),
            "sources": [{"id": row["id"], "adapter": row["adapter"],
                         "streams": row["streams"]} for row in scenario["sources"]],
        },
        "charging_session_risk": {
            "scope": "Frozen historical technical termination replay",
            "receipt_sha256": digest(charging),
            "archive_sha256": session["charging_package_sha256"],
            "reference_gate": session["reference_gate"],
        },
        "battery_lab_soh": {
            "scope": "Delayed-feedback laboratory SOH using saved held-out forecasts",
            "input_sha256": digest(NASA_INPUT),
            "policy_summary_sha256": digest(policy_path),
            "forecast_rows": protocol["n_original_predictions"],
            "evaluation_rows": protocol["n_prequential_rows"],
            "policy_summary": policies,
        },
        "full_g5_acceptance": False,
        "independent_ev_validation": False,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source-summary", type=Path, required=True)
    parser.add_argument("--charging-summary", type=Path, required=True)
    parser.add_argument("--soh-dir", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    value = report(args.source_summary, args.charging_summary, args.soh_dir)
    with args.output.open("x", encoding="utf-8") as stream:
        stream.write(json.dumps(value, indent=2, allow_nan=False) + "\n")


if __name__ == "__main__":
    main()

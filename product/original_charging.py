"""Separate original Charging A/B evidence; no deployed trained models."""
import json,math
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
ARCHIVE="9907a93b1be4d515933a3dfa29d66b723b0e67f87a8913b1bd91d998f7ab4160"
CURRENT=ROOT/"reports/g5_source_scenario_20261204/charging_current_heldout_metrics.json"
REPLAY=ROOT/"reports/f07_local_original_source_evidence_20261210/charging_ab_separate_recheck.json"
PROTOCOL=ROOT/"components/charging/session_risk_protocol.json"
class ChargingUnavailable(RuntimeError):pass
def require(ok):
    if not ok:raise ValueError("Evidence mismatch")
def metadata():
    try:
        a=json.loads(CURRENT.read_text());b=json.loads(REPLAY.read_text());p=json.loads(PROTOCOL.read_text())
        require(a["archive_sha256"]==b["archive_sha256"]==ARCHIVE and a["status"]=="archive_metrics_reproduced" and b["status"]=="passed")
        require(a["full_g6_acceptance"] is False and b["full_g5_acceptance"] is False and b["full_g6_acceptance"] is False and b["independent_ev_validation"] is False)
        x=a["heldout_metrics"];ca=b["charging_a"];cb=b["charging_b"]
        require(x["n"]==ca["monitoring_available"]==200727 and x["trials"]==ca["trials"]==238 and cb["posts"]==92 and cb["records"]==155841)
        require(ca["runtime_records"]==404488 and cb["records"]+ca["runtime_records"]==b["combined"]["records"]==560329 and b["combined"]["historical_digest_matches"] is True)
        require(ca["max_prediction_delta"]==cb["max_probability_delta"]==0 and p["horizon_minutes"]==30)
        require(a["usefulness_gate_passed"] is False and all(math.isfinite(x[k]) for k in ("macro_trial_mae_a","persistence_macro_trial_mae_a","relative_improvement","coverage","mean_interval_width_a")))
        # Rounded metrics from the original archived research report, not a new calculation.
        models=[{"model":"Train prevalence","ap":.115,"auc":.500,"brier":.10145},{"model":"History 30d","ap":.302,"auc":.756,"brier":.09096},{"model":"Logistic","ap":.440,"auc":.806,"brier":.08138},{"model":"HistGradientBoosting","ap":.456,"auc":.804,"brier":.08010}]
        require(cb["notifications"]==14785)
        return {"source_archive_sha256":ARCHIVE,"original_inference_available":False,"trained_model_inference":False,"field_validated":False,"full_g5_acceptance":False,"full_g6_acceptance":False,"physical_failure_probability":None,
          "current":{"task":"controlled current expectation","horizon_s":.1,"trials":238,"metrics":x,"usefulness_gate_passed":False,"runtime_records":ca["runtime_records"]},
          "session":{"task":p["target"],"horizon_minutes":30,"test_sessions":155841,"known_post_ids":92,"models":models,"selected_model":"HistGradientBoosting","notifications":14785,"true_positives":7548,"false_positives":7237,"false_negatives":10306,"precision_pct":51.05,"recall_pct":42.28,"reported_brier_improvement_pct":11.94,"scope":"Chronological July–December 2021 test on previously observed post identifiers; completed-session selection and reported_at=end assumption."},
          "retrospective_transfer":{"heldout_post_ids":19,"test_sessions":35372,"logistic_brier":.07425124,"history_brier":.08002927,"auc":.77103714,"delayed_30min_brier":.08054693,"delayed_30min_auc":.70392282,"scope":"Post-hoc identifier holdout on previously exposed network, warm history; hypothetical delay, not independent validation."},
          "historical_replay":{"records":560329,"current_records":404488,"session_records":155841,"max_current_prediction_delta":0,"max_session_probability_delta":0,"historical_digest_matches":True,"scope":b["scope"]},
          "sources":{"current":"reports/g5_source_scenario_20261204/charging_current_heldout_metrics.json","session":"components/charging/evidence/research_report_ru.md (rounded)","transfer":"reports/charging_station_transfer_20261208/README.md","replay":"reports/f07_local_original_source_evidence_20261210/charging_ab_separate_recheck.json"},
          "qualification":"Archived evidence only; original fitted models unavailable on public server. Reported technical termination is not physical vehicle/charger failure. No new inference or production validation."}
    except (OSError,ValueError,KeyError,TypeError) as e:raise ChargingUnavailable("Charging evidence unavailable") from e

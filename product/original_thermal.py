"""Public aggregate evidence only. Original source/models stay in the approved private archive."""
import json,math
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
METRICS=ROOT/"reports/g5_source_scenario_20261204/thermal_calibration_intervals.json"
PACKAGE="6da89f202900fcab9d2d624ae4fcb34155a7d3c1ea70ad189a22c1a0d254e8b4"
COUNTS={10:51709,30:46704,60:40227,120:30568}
# Rounded equal-vehicle MAE, explicitly sourced to the archived research report.
MAE={10:(.286,.292,2.1),30:(.366,.442,17.2),60:(.454,.614,25.9),120:(.602,.914,34.1)}
class ThermalUnavailable(RuntimeError):pass
def metadata():
    try:
        raw=json.loads(METRICS.read_text())
        if raw["archive_sha256"]!=PACKAGE or raw["status"]!="passed" or raw["full_g6_acceptance"] is not False:raise ValueError("Evidence identity")
        rows=raw["heldout_intervals"]
        if len(rows)!=4 or {r["horizon_s"]:r["rows"] for r in rows}!=COUNTS:raise ValueError("Evidence inventory")
        horizons=[]
        for r in sorted(rows,key=lambda r:r["horizon_s"]):
            h=r["horizon_s"];a,b,i=MAE[h]
            if not math.isfinite(r["coverage"]) or not 0<=r["coverage"]<=1 or not math.isfinite(r["mean_width_c"]) or r["mean_width_c"]<0:raise ValueError("Interval")
            horizons.append(dict(horizon_s=h,rows=r["rows"],macro_vehicle_mae_c=a,persistence_macro_vehicle_mae_c=b,reported_improvement_pct=i,pooled_empirical_coverage=r["coverage"],pooled_mean_width_c=r["mean_width_c"]))
        return {"study":"TUM CUPRA Born inverter inlet coolant temperature","source_archive_sha256":PACKAGE,"horizons":horizons,"source_vehicles":4,"archived_frozen_models":16,"archive_predictions":sum(COUNTS.values()),"original_inference_available":False,"trained_model_inference":False,"field_validated":False,"full_g6_acceptance":False,"mae_source":"components/thermal/evidence/research_report_ru.md (rounded)","interval_source":"reports/g5_source_scenario_20261204/thermal_calibration_intervals.json","qualification":"Archived evidence only; original models and source snapshots not provisioned on public server. Historical target-eligible sample counts, not issuance coverage. Not an overheating or pump fault diagnosis. Source CC BY-NC 4.0."}
    except (OSError,ValueError,KeyError,TypeError) as e:raise ThermalUnavailable("Thermal archived evidence unavailable") from e

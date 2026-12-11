"""Check preservation of baseline decisions and pinned historical evidence."""
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = "plans/baseline_disposition_20261211.json"
REFERENCES = {
    "motor_b": "persistence_log1p_rms_300s",
    "inverter_a": "conditional_vce_ridge",
    "inverter_b": "persistence_vce_60s",
    "thermal_a": "persistence_coolant_temperature_10s",
    "charging_a": "persistence_current_0.1s",
}


def verify(root=ROOT):
    d = json.loads((root / MANIFEST).read_text())
    if d["minimum_relative_gain"] != .05:
        raise ValueError("usefulness gate changed")
    for key in ("post_test_retuning_allowed", "historical_outputs_rewritten",
                "runtime_switch_authorized", "scientific_acceptance"):
        if d[key] is not False:
            raise ValueError("unauthorized decision change: " + key)
    decisions = d["decisions"]
    if len(decisions) != len(REFERENCES) or {x["task"]: x["reference"] for x in decisions} != REFERENCES:
        raise ValueError("baseline task/reference inventory changed")
    for entry in decisions:
        if entry["decision"] != "RETAIN_BASELINE" or entry["complex_model_promotion"] is not False:
            raise ValueError("baseline disposition changed")
    pins = d["frozen_evidence_sha256"]
    if not pins:
        raise ValueError("missing frozen evidence")
    for name, expected in pins.items():
        path = (root / name).resolve()
        if not path.is_relative_to(root.resolve()):
            raise ValueError("evidence outside repository")
        if hashlib.sha256(path.read_bytes()).hexdigest() != expected:
            raise ValueError("frozen evidence changed: " + name)
    return {"decisions_verified": len(decisions), "evidence_hashes_verified": len(pins),
            "scientific_acceptance": False, "metrics_recomputed": False}


if __name__ == "__main__":
    print(json.dumps(verify(), indent=2))

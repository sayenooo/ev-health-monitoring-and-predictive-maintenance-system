"""Metadata-only SCUT compatibility screen; no telemetry, outcomes, or scoring."""
import argparse
import json

MAPPING = {
    "volt": "hv_voltage", "current": "hv_current", "soc": "bcell_soc",
    "max_single_volt": "bcell_maxVoltage", "min_single_volt": "bcell_minVoltage",
    "max_temp": "bcell_maxTemp", "min_temp": "bcell_minTemp", "timestamp": "Time",
}
CLAIMS = (
    "pack_voltage_semantics", "current_sign_and_scale", "soc_percent_semantics",
    "cell_extrema_semantics", "temperature_extrema_semantics", "acquisition_clock",
    "receipt_clock", "exact_10s_support", "window_sampling_protocol",
    "permission_review", "physical_nonoverlap", "profile_mapping",
)

def screen(claims, passenger_aliases):
    if not isinstance(claims, dict) or set(claims) != set(CLAIMS):
        raise ValueError("exact claim inventory required")
    if any(type(value) is not bool for value in claims.values()):
        raise ValueError("claims must be explicit booleans")
    if type(passenger_aliases) is not int or passenger_aliases < 0:
        raise ValueError("invalid alias count")
    missing = [key for key in CLAIMS if not claims[key]]
    if passenger_aliases < 13:
        missing.append("published_alias_count_below_necessary_overall_floor")
    return {
        "status": "METADATA_BLOCKED" if missing else "CLAIMS_ONLY_REVIEW_REQUIRED",
        "mapping": MAPPING, "conceptual_mappings": len(MAPPING),
        "unconfirmed": missing, "passenger_aliases": passenger_aliases,
        "claims_are_not_verified_facts": True, "model_scored": False,
        "eligible_cohort_admitted": False, "scientific_acceptance": False,
    }

def self_test():
    no = dict.fromkeys(CLAIMS, False)
    yes = dict.fromkeys(CLAIMS, True)
    checks = []
    def check(condition):
        assert condition
        checks.append(True)
    result = screen(no, 7)
    check(len(result["unconfirmed"]) == len(CLAIMS) + 1)
    check(result["conceptual_mappings"] == 8)
    check(screen(yes, 7)["status"] == "METADATA_BLOCKED")
    check(screen(yes, 13)["status"] == "CLAIMS_ONLY_REVIEW_REQUIRED")
    for claim in CLAIMS:
        check(screen({**yes, claim: False}, 13)["status"] == "METADATA_BLOCKED")
    for bad in ({}, {**yes, "receipt_clock": "yes"}, {**yes, "extra": True}):
        try:
            screen(bad, 13)
        except ValueError:
            checks.append(True)
        else:
            raise AssertionError("invalid inventory accepted")
    check(not any(result[k] for k in ("model_scored", "eligible_cohort_admitted", "scientific_acceptance")))
    return {"status": "SYNTHETIC_GUARDS_PASS", "checks": len(checks),
            "scut_metadata_screen": result, "raw_data_read": False}

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--self-test", action="store_true", required=True)
    parser.parse_args()
    print(json.dumps(self_test(), sort_keys=True))

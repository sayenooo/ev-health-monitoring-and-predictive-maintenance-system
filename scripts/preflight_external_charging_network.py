"""Metadata-only admission for a new Charging B network; never certifies field acceptance."""
import argparse
import json
import re
from pathlib import Path

REQUIREMENTS = (
    "research_use_authorized", "raw_release_digest_verified",
    "network_and_post_identity_verified", "no_development_overlap_verified",
    "session_start_end_clock_verified", "outcome_report_clock_verified",
    "complete_normal_and_failed_sessions_verified",
    "technical_end_code_mapping_reviewed", "censoring_and_coverage_reviewed",
    "original_feature_contract_compatible", "frozen_model_and_threshold_verified",
    "holdout_outcomes_sealed_before_freeze",
)
KNOWN = {
    "jiaxing_figshare_28182251": "DEVELOPMENT_RELEASE",
    "acn_data": "COMPATIBLE_TECHNICAL_CODES_NOT_ESTABLISHED",
}
SOURCES = frozenset((*KNOWN, "caltrans_30_30", "tennessee_chargepoint",
                     "doe_calstart", "other_reviewed_network"))


def strict_pairs(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("duplicate key")
        result[key] = value
    return result


def reject_constant(value):
    raise ValueError("nonfinite JSON constant")


def evaluate(claim):
    if not isinstance(claim, dict) or set(claim) != {"source", "release_sha256", "checks"}:
        raise ValueError("invalid claim schema")
    source = claim["source"]
    if not isinstance(source, str) or source not in SOURCES:
        raise ValueError("unknown source")
    digest = claim["release_sha256"]
    if digest is not None and (not isinstance(digest, str) or
                               not re.fullmatch(r"[0-9a-f]{64}", digest)):
        raise ValueError("invalid release digest")
    checks = claim["checks"]
    if not isinstance(checks, dict) or set(checks) != set(REQUIREMENTS):
        raise ValueError("invalid check inventory")
    if any(type(v) is not bool for v in checks.values()):
        raise ValueError("checks require explicit booleans")
    blockers = [k for k in REQUIREMENTS if not checks[k]]
    if digest is None:
        blockers.append("RELEASE_DIGEST_MISSING")
    if source in KNOWN:
        blockers.append(KNOWN[source])
    return {
        "schema_version": "healthcar.charging_external_admission.v1",
        "source": source,
        "status": "BLOCKED" if blockers else "REQUIRES_INDEPENDENT_REVIEW",
        "blockers": blockers,
        "claim_sheet_only": True,
        "source_bytes_verified_by_tool": False,
        "holdout_scored": False,
        "independent_network_acceptance": False,
        "independent_physical_ev_validation": False,
        "model_promotion": False,
    }


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--claims", required=True, type=Path)
    a = p.parse_args(argv)
    try:
        if a.claims.stat().st_size > 65536:
            raise ValueError("claim too large")
        claim = json.loads(a.claims.read_text(encoding="utf-8"),
                           object_pairs_hook=strict_pairs, parse_constant=reject_constant)
        result = evaluate(claim)
    except (OSError, ValueError, TypeError):
        print(json.dumps({"status": "INVALID_CLAIMS", "independent_network_acceptance": False}))
        return 2
    print(json.dumps(result, indent=2, allow_nan=False))
    return 1 if result["status"] == "BLOCKED" else 0


if __name__ == "__main__":
    raise SystemExit(main())

"""Verify separately precommitted evidence before reading outcome bytes.
This is local integrity checking, not independently authenticated review.
"""
import argparse
import csv
import json
from pathlib import Path

from bind_battery_a_blind_handoff import verify
from evaluate_frozen_battery_a import read_frozen_plan, evaluate_frozen
from evaluate_external_predictions import need, digest, sha, read_csv, PRED_COLUMNS

def evaluate_committed(*, receipt, plan, inventory, predictions,
                       expected_receipt_sha256, expected_approval_sha256,
                       expected_inventory_sha256, load_outcomes):
    # Expected digests must come from a separately controlled reviewer record.
    need(digest(expected_approval_sha256) and digest(expected_inventory_sha256),
         "reviewer digests required")
    bound = verify(receipt, plan, inventory, predictions, expected_receipt_sha256)
    need(bound["approval_sha256"] == expected_approval_sha256, "approval digest mismatch")
    need(bound["inventory_sha256"] == expected_inventory_sha256, "approved inventory digest mismatch")
    p = read_frozen_plan(plan)
    need(p["review_sha256"] == expected_approval_sha256, "plan review digest mismatch")
    rows = read_csv(predictions, PRED_COLUMNS)
    need({row[0] for row in rows.values()} == set(p["profiles"]), "profile inventory mismatch")
    # This is the first call capable of reading outcome bytes.
    outcomes = load_outcomes()
    report = evaluate_frozen(plan, predictions, outcomes,
        expected_plan_sha256=bound["plan_sha256"],
        expected_predictions_sha256=bound["predictions_sha256"])
    return dict(report, commitment_receipt_sha256=sha(receipt),
                approved_inventory_sha256=expected_inventory_sha256,
                approval_sha256=expected_approval_sha256,
                pre_outcome_byte_integrity_checked=True,
                approval_authenticated=False,
                chronological_freeze_verified=False)

def main():
    p = argparse.ArgumentParser(description=__doc__)
    for key in ("receipt","plan","inventory","predictions","outcomes"):
        p.add_argument("--"+key,type=Path,required=True)
    for key in ("receipt","approval","inventory"):
        p.add_argument("--expected-"+key+"-sha256",required=True)
    a=p.parse_args()
    try:
        paths=[getattr(a,k).resolve() for k in ("receipt","plan","inventory","predictions","outcomes")]
        need(len(set(paths))==5, "aliased paths")
        # Hard links must not provide an alternate outcome path.
        identities=[(p.stat().st_dev,p.stat().st_ino) for p in paths]
        need(len(set(identities))==5, "aliased file identities")
        report=evaluate_committed(receipt=paths[0].read_bytes(),plan=paths[1].read_bytes(),
            inventory=paths[2].read_bytes(),predictions=paths[3].read_bytes(),
            expected_receipt_sha256=a.expected_receipt_sha256,
            expected_approval_sha256=a.expected_approval_sha256,
            expected_inventory_sha256=a.expected_inventory_sha256,
            load_outcomes=paths[4].read_bytes)
    except (OSError,ValueError,TypeError,csv.Error,OverflowError):
        print(json.dumps({"status":"BLOCKED_INVALID_INPUT","independent_scientific_acceptance":False,"model_promotion":False}))
        return 2
    print(json.dumps(report,indent=2,allow_nan=False))
    return 0 if report["all_declared_profiles_combined_gate"] else 1

if __name__=="__main__":
    raise SystemExit(main())

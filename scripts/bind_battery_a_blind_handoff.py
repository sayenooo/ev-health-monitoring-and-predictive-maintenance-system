"""Commit and verify a blinded prediction inventory without reading outcomes.

Local file-byte integrity only; no authentication, timestamping, or scoring.
"""
import argparse
import csv
import hashlib
import io
import json
import math
import re
from pathlib import Path

SCHEMA = "healthcar.battery_a_blind_handoff.v1"
PROFILES = {"brand1", "brand2", "brand3"}
HEADER = ["unit_id", "group_id", "score", "baseline_score"]
INVENTORY = ["unit_id", "group_id"]
DIGEST = re.compile(r"[0-9a-f]{64}")
ID = re.compile(r"[A-Za-z0-9_.:-]{1,128}")

def require(ok, message):
    if not ok:
        raise ValueError(message)

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

def read(raw, columns):
    reader = csv.reader(io.StringIO(raw.decode("utf-8"), newline=""), strict=True)
    require(next(reader, None) == columns, "header mismatch")
    rows = {}
    for row in reader:
        require(len(row) == len(columns), "field count")
        uid, group = row[:2]
        require(ID.fullmatch(uid) and uid not in rows and group in PROFILES, "invalid or duplicate unit/profile")
        if columns == HEADER:
            for value in row[2:]:
                if value:
                    s = float(value)
                    require(math.isfinite(s) and 0 <= s <= 1, "invalid probability")
        rows[uid] = row[1:]
    require(bool(rows), "empty inventory")
    return rows

def bind(plan, inventory, predictions, approval_sha256):
    require(isinstance(approval_sha256, str) and DIGEST.fullmatch(approval_sha256), "approval digest")
    require(bool(plan), "empty plan")
    inv = read(inventory, INVENTORY)
    pred = read(predictions, HEADER)
    require(set(inv) == set(pred), "prediction inventory mismatch")
    require(all(inv[k][0] == pred[k][0] for k in inv), "profile assignment changed")
    return {
        "schema": SCHEMA, "plan_sha256": sha(plan), "inventory_sha256": sha(inventory),
        "predictions_sha256": sha(predictions), "approval_sha256": approval_sha256,
        "units": len(inv), "abstentions": sum(not r[1] for r in pred.values()),
        "outcomes_read": False, "approval_authenticated": False,
        "chronological_freeze_verified": False, "source_independence_verified": False,
        "model_provenance_verified": False, "scientific_acceptance": False,
    }

def verify(receipt, plan, inventory, predictions, expected_receipt_sha256):
    require(isinstance(expected_receipt_sha256,str) and DIGEST.fullmatch(expected_receipt_sha256)
            and sha(receipt)==expected_receipt_sha256, "receipt digest mismatch")
    actual = json.loads(receipt)
    require(isinstance(actual,dict) and actual.get("schema")==SCHEMA, "receipt schema")
    expected = bind(plan, inventory, predictions, actual.get("approval_sha256"))
    require(actual == expected, "receipt or input mismatch")
    return expected

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("mode", choices=["commit","verify"])
    for key in ("plan","inventory","predictions","receipt"):
        p.add_argument("--"+key,type=Path,required=True)
    p.add_argument("--approval-sha256")
    p.add_argument("--expected-receipt-sha256")
    args=p.parse_args()
    try:
        paths=[getattr(args,k).resolve() for k in ("plan","inventory","predictions","receipt")]
        require(len(set(paths))==4,"input/output aliases")
        plan,inv,pred=[path.read_bytes() for path in paths[:3]]
        if args.mode=="commit":
            require(args.expected_receipt_sha256 is None,"unexpected verify argument")
            result=bind(plan,inv,pred,args.approval_sha256)
            raw=(json.dumps(result,sort_keys=True,indent=2)+"\n").encode()
            with paths[3].open("xb") as stream:
                stream.write(raw)
            print(json.dumps({"status":"BYTE_COMMITMENT_CREATED","receipt_sha256":sha(raw)}))
        else:
            require(args.approval_sha256 is None,"unexpected commit argument")
            verify(paths[3].read_bytes(),plan,inv,pred,args.expected_receipt_sha256)
            print(json.dumps({"status":"BYTE_COMMITMENT_MATCH","scientific_acceptance":False}))
    except (OSError,ValueError,TypeError,UnicodeError,csv.Error,OverflowError):
        print(json.dumps({"status":"BLOCKED","scientific_acceptance":False}))
        return 2
    return 0

if __name__=="__main__":
    raise SystemExit(main())

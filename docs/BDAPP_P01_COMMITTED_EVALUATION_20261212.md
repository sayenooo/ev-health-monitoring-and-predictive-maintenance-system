# P0.2 — committed Battery A evaluation entrypoint

Combines #294 and #295, whose general CI and replay-continuity checks passed and were merged. No independent data or real scores obtained. The independent reviewer must preserve the approved inventory, approval document and receipt digests in a separately controlled, timestamped record. The CLI does not create this record, authenticate the reviewer, prove the order of events or enforce access controls on the custodian.

Before opening outcome bytes, the new entrypoint checks receipt, plan, issued scores and inventory byte commitments; checks the externally supplied approval and inventory hashes; verifies that the plan references the same approval; validates frozen model/threshold/score-kind semantics and matches the declared profile inventory. It then calls the existing strict profile evaluator. Tests use an outcome loader that fails if called on invalid evidence. No pooled ranking metric or changed thresholds.

```bash
python scripts/evaluate_committed_battery_a.py --receipt /private/receipt.json --plan /private/plan.json --inventory /private/inventory.csv --predictions /private/raw_scores.csv --outcomes /private/outcomes.csv --expected-receipt-sha256 REVIEWER_DIGEST --expected-approval-sha256 REVIEWER_APPROVAL_DIGEST --expected-inventory-sha256 APPROVED_INVENTORY_DIGEST
python -m pytest -q tests/test_committed_battery_a.py tests/test_frozen_battery_a_evaluation.py tests/test_battery_a_blind_handoff.py
```

The old evaluator remains available for separately reviewed uses. A path alias check is not a security sandbox or proof that a human did not read outcomes. Inputs must be private, access-controlled and not concurrently modified. The program checks byte identity, not semantic authenticity of calibration, preprocessing, scores or outcomes. Exit 0 is a scoped numeric/sample/feasibility result, not admission or scientific acceptance. P0.1 PARTIAL / P0.2 NOT_ACCEPTED.

# P0.2 — blind external evaluation handoff

Owner-dependent preparation only. No independent cohort admitted, no real predictions issued and no model promotion.

## Roles and sequence

1. Data custodian privately checks physical EV/pack overlap, adjudication, clocks, compatible measured channels and controls. Reviewer authenticates actual evidence and records approval before any independent scores. No private IDs on GitHub.
2. Independent evaluator and model operator freeze one decision per eligible EV, input mapping, window sampling, model, calibration, baseline, profile, threshold and horizon. Use the existing admission and frozen-profile evaluation protocols; a byte commitment cannot replace them.
3. Custodian keeps outcomes sealed, provides the predeclared pseudonymous inventory (CSV unit_id,group_id) and only causally available telemetry. No outcome, event-time hints, or outcome-dependent grouping to the model operator.
4. Operator issues raw positive-class probability (not tail-calibrated scores) using the exact frozen model and preserves abstentions as empty fields. Predictions CSV unit_id,group_id,score,baseline_score. No new inference implementation or authorization is supplied by this document.
5. Independent evaluator records exact plan, inventory, approval, prediction and receipt digests in a separately controlled timestamped record before opening outcomes. This tool only binds bytes and checks inventory equality, profile consistency and score ranges. It does not validate plan semantics, authenticate approval, timestamp anything or authenticate predictions.
6. After unsealing, verify the precommitted receipt and use the separate frozen-profile evaluator with its exact plan/prediction hashes. Report each profile separately, strict decision > threshold, unknowns and abstentions retained. Keep Brand2 infeasibility and historical class minima. Independent reviewer decides scientific disposition, not the CLI.

```bash
python scripts/bind_battery_a_blind_handoff.py commit --plan /private/plan.json --inventory /private/inventory.csv --predictions /private/predictions.csv --approval-sha256 APPROVED_DIGEST --receipt /private/receipt.json
python scripts/bind_battery_a_blind_handoff.py verify --plan /private/plan.json --inventory /private/inventory.csv --predictions /private/predictions.csv --receipt /private/receipt.json --expected-receipt-sha256 PRECOMMITTED_DIGEST
python -m pytest -q tests/test_battery_a_blind_handoff.py
```

Receipt contains hashes and aggregate counts only, but is still private by default. No automatic transfer or label-reading argument exists. Digests are not proof of chronological ordering or independence. The generic F14 evaluator is not equivalent to the frozen strict profile rules; use the separate #294 evaluator after its review/CI. Stop if any required evidence is missing. P0.1 PARTIAL / P0.2 NOT_ACCEPTED.

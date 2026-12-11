# Battery A frozen-profile evaluation handoff — 12 December 2026

Existing [F14](BDAPP_F14_EXTERNAL_SCORE_EVALUATION_20261210.md) uses a common threshold with >=, whereas the [11 December frozen candidate receipt](../reports/battery_a_frozen_candidate_20261211/freeze_receipt.json) specifies profile-specific raw positive-class probability with strict >. Applying the generic evaluator directly to the frozen probabilities can change decisions at equality and across profiles. F14 v1 remains unchanged for its original purposes, including Charging B.

New `scripts/evaluate_frozen_battery_a.py` accepts pre-issued raw positive-class probabilities, one row per physical EV. Same CSV headers as F14. New precommitted plan schema healthcar.battery_a_frozen_evaluation.v1: target adjudicated_dated_physical_fault_per_ev, positive horizon_seconds, score_kind raw_positive_class_probability, source_sha256, review_sha256, preprocessing_sha256, profiles object mapping predeclared compatible profile names to threshold, model_sha256, calibration_sha256, baseline_sha256. Exact frozen model and threshold pins enforced; other digests are claims, not authenticated. Do not use calibrated tail scores as raw probabilities. Plan and predictions digests must be independently recorded before outcomes are unsealed.

| Profile | Strict threshold | Inner selection |
|---|---:|---|
| brand1 | 0.3888445620674673 | feasible |
| brand2 | 0.5725607390083641 | infeasible |
| brand3 | 0.5160063531497074 | feasible |

Reuse F14 metrics with the binary64 successor threshold to preserve strict comparison exactly. Report profile-specific rankings and gates only, no pooled AUC. Equality is not an alert; abstentions and unknown outcomes prevent numeric pass. Historical per-profile minimum remains 3 faults/10 controls. Brand2 cannot meet the combined gate even on a perfect synthetic fixture. No arbitrary assignment of new vehicles to profiles. Exit 0 means combined numeric/sample/feasibility gates for declared profiles only, not independent acceptance; 1 blocked; 2 invalid. No change to frozen candidates, original development results, or RC4.

```bash
python -m pytest -q tests/test_frozen_battery_a_evaluation.py
python scripts/evaluate_frozen_battery_a.py --plan /private/plan.json --predictions /private/raw_scores.csv --outcomes /private/outcomes.csv --expected-plan-sha256 PRECOMMITTED_HASH --expected-predictions-sha256 PRECOMMITTED_HASH
```

Cao and Delaware/GM access requests are already sent; no targeted inbox response found at this observation. No real owner data, new predictions or independent evaluation performed. P0.1 PARTIAL / P0.2 NOT_ACCEPTED.

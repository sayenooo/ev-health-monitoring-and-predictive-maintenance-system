# F14 — frozen external-score evaluation scaffold

10 December 2026. F12 was merged (#103). Two data-access requests were sent; neither an eligible new source nor a new independent score is established by this increment.

## Run boundary

This utility evaluates already-issued scores, not raw telemetry. It does not implement source-specific feature mapping, model inference, identity adjudication, label timing validation or admission. First complete F12, obtain independent review, freeze the model/baseline/calibration/threshold and adjudicated outcome protocol. A separate evaluator must record plan and issued-prediction SHA-256 digests **before** opening outcomes. SHA-256 binds bytes; the script cannot prove chronology or authenticate the reviewer. Do not derive the expected hashes after viewing test outcomes.

Inputs are private local files, UTF-8:

- Plan JSON: schema_version healthcar.external_evaluation.v1, task battery_a or charging_b, target adjudicated_dated_physical_fault_per_ev or technical_termination_within_30min respectively, horizon_seconds (1800 for Charging B), threshold, expected_groups (all predeclared profile IDs or station IDs), model_sha256, baseline_sha256, preprocessing_sha256, calibration_sha256, source_sha256, review_sha256. Digests must correspond to actual frozen evidence; placeholders are invalid scientific evidence.
- Issued predictions CSV header: unit_id,group_id,score,baseline_score. Exactly one row per physical EV for Battery A or per eligible session for Charging B; empty score means abstention. Group IDs must be pseudonymous.
- Outcome CSV header: unit_id,label. Same unit inventory, label 0,1 or unknown. Unknown is never recoded to normal; no posthoc dropping of unavailable predictions.

```bash
python scripts/evaluate_external_predictions.py \
  --plan /private/frozen_plan.json \
  --predictions /private/issued_predictions.csv \
  --outcomes /private/adjudicated_outcomes.csv \
  --expected-plan-sha256 PRECOMMITTED_PLAN_HASH \
  --expected-predictions-sha256 PRECOMMITTED_PREDICTION_HASH
python -m pytest -q tests/test_external_predictions.py
```

Battery gates: AUC >= .75, recall >= .70, FPR <= .10, AP above prevalence, separately for every predeclared profile. Abstentions on positives count as missed detections. Ranking metrics are conditional on available labeled scores; any missing outcome/score prevents numeric pass. Charging gates: paired Brier skill >= .05 versus frozen baseline, requires complete paired scores and outcomes and both classes. Also reports ranking metrics, per-group results, alert fraction, explicit unknown labels, abstentions and confusion counts. Precision/FPR use labeled outcomes; alert fraction includes all issued alerts. No confidence intervals or station-cluster bootstrap in this increment; these remain necessary for scientific interpretation.

Exit 0 = numerical pass only, 1 = numeric failure or incomplete evidence, 2 = invalid inputs. All independent acceptance and promotion flags remain false, even on perfect fixtures. This script is not a claim of verified model artifacts, source independence, real EV performance or field deployment. Actual F14 execution remains blocked on authorized data and upstream inference/label review. Do not publish raw private CSVs, receipts or group mappings.

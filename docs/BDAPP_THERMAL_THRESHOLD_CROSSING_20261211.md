# Thermal — exploratory reference-level crossing protocol

11 December 2026. Frozen before this experiment, but the four vehicles were previously disclosed in HealthCar; this is retrospective development, not independent scientific acceptance.

## Physical threshold

The TUM source identifies inverter-inlet coolant temperature, not a manufacturer-calibrated overheating threshold. The public source [repository](https://github.com/TUMFTM/electric-vehicle-uds-dataset) and [preprocessing documentation](https://github.com/TUMFTM/electric-vehicle-uds-dataset/tree/main/preprocessing/01_histogram_creation) identify the measured channel. No applicable OEM numerical threshold for the exact channel and vehicle/firmware was established in this metadata screen. Request the documented threshold, operating mode, duration/hysteresis, firmware and validated cooling-fault outcomes. Do not equate a generic temperature, validity range or another vehicle's limit with this one.

## Fixed exploratory experiment

- Verify all four original source hashes and exact frozen 10s grid hash before analysis.
- Four vehicle-grouped outer folds, two fit vehicles, one calibration vehicle, one held-out vehicle, same vehicle assignment as original Thermal. Reference temperature is the empirical 95th percentile of all valid grid temperatures on fit vehicles alone; different folds may have different reference levels.
- Primary horizon 120 s. At-risk origin has all eight causal features and coolant temperature strictly below reference. Outcome is at least one sampled value at or above reference in the next twelve 10s samples. No interpolation or between-sample event claim. Require complete uninterrupted future temperature span even for positive cases; report unknown future separately and do not call it negative. No test future values are predictor inputs.
- Fixed comparisons: fit prevalence, deterministic linear extrapolation flag (not calibrated probability), logistic temperature+slope, logistic full context (C=1, standardization on fit only). Report all, no winner selected from test. Calibration-only alert threshold maximizes F1 under <=10% origin-alert budget, tie toward higher threshold; may yield no alerts. Test alert fraction may exceed budget. This is a per-origin flag analysis, not an episode policy.
- Metrics Brier, AP, ROC-AUC, confusion counts, recall/FPR, origin coverage per fold; undefined discrimination metrics reported null. Report results per vehicle, no pooled independent-observation confidence claim. Use 5% relative Brier improvement vs best probabilistic comparator descriptively, not as scientific acceptance.
- Original temperature models, limits and acceptance flags unchanged. No vehicle safety recommendations, validated overheating diagnosis, RUL or deployed inference.

Run: `python -m pytest -q tests/test_thermal_crossing_experiment.py`; `python scripts/thermal_crossing_experiment.py --output <new-file>`. Hosted execution completed; see the result below.

## Executed result — 11 December 2026

[Actual JSON receipt](../components/thermal/evidence/reference_crossing_20261211.json) · [Run 48717618377](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/actions/runs/48717618377). Five synthetic tests and the hosted experiment succeeded. Frozen grid SHA-256 matched.

| Test vehicle | Fit-derived reference °C | At-risk origins | Evaluable | Unknown future | Positive evaluable origins |
|---|---:|---:|---:|---:|---:|
| CUP2 | 30.26 | 14,364 | 7,629 | 6,735 | 0 |
| CUP3 | 30.09 | 3,906 | 2,193 | 1,713 | 0 |
| CUP4 | 30.26 | 20,705 | 11,819 | 8,886 | 0 |
| CUP5 | 30.52 | 15,416 | 8,927 | 6,489 | 0 |

Total: 54,391 at-risk origins, 30,568 evaluable, 23,823 unknown future (43.8%), zero evaluable positives. Origins are correlated, not independent events. Three folds lack both fit classes and are not fitted. The remaining CUP3 fold has only two positive fit origins, no calibration positives and no test positives. Recall, AP and ROC-AUC are undefined; its very small Brier scores are not evidence of predictive usefulness. Fit prevalence beats both logistic candidates on this all-negative test subset. No model is promoted. No retrospective threshold tuning to manufacture positive events. Need compatible fully observed threshold-crossing outcomes and actual manufacturer guidance; unknown future remains unknown. Status: experiment executed, physical threshold and scientific gate OPEN.

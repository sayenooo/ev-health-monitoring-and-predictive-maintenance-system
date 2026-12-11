# Exploratory CORA cross-frequency classifier protocol — 11 December 2026

Secondary same-bench feasibility, designed after observing descriptive CORA feature results, NOT a fresh confirmatory test or independent physical-motor validation. Fixed source receipts: reports/p05_cora_repeat_features_20261211.json, reports/p05_cora_speed_robustness_20261211.json, 79 original signals. Join only on publisher setpoint/state/repeat identity, require exact 40 Vx records and 39 C1 records, with only missing 60/H/1 current. Complete-case primary comparisons use identical 39 records; vibration-only sensitivity uses all 40. Repeat identity is a grouping key, not a feature; no assertion of synchronized clocks.

Four leave-one-frequency-setpoint-out folds (5, 15, 50, 60); all records of held-out setpoint excluded from fit and scaling. No random window split, tuning, test-set recalibration, or post-test model selection. Each fit uses training-only population z-scores (constant SD=1), binary logistic regression with mean log loss + 0.05 times sum of squared weights, unpenalized intercept, deterministic zero initialization, 2,000 full-batch gradient iterations at step 0.1, fixed strict score >0.5 decision (ties healthy). Baseline is training positive prevalence with same decision rule. Compare majority, Vx crest alone, Vx three features, six-feature fusion, fusion plus frequency, fusion plus frequency and all six raw feature-frequency interactions. Sensitivity compares majority/crest/vibration on all 40 Vx records. Report all four folds, confusion counts, macro-F1, balanced accuracy, within-fold AUC and unweighted mean across folds. No threshold or model promotion even if one candidate wins. Frequency setpoint is not mechanical RPM. All results remain repeated same-rig observations, not independently sampled motors. No time vectors, field outcomes or cross-source unit/calibration compatibility established. P0.5 WAITING_ACCESS unchanged.

The script uses dependency-free JavaScript so the identical numerical implementation can run both in a local JS runtime and hosted Node CI. No existing Python model replaced.

## Executed and reproduced result

[Hosted run 48806433716](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/actions/runs/48806433716), job 150057946483, exact revision `4704b65202f2b853c66a42e5589531756a0e862f`: PASS. [Full aggregate receipt including fold predictions and input SHA-256](../reports/p05_cora_grouped_classifier_20261211.json). Research CI 48806433633 PASS; PR #226 merged. Complete-case macro-F1 agrees with the previous numerical run to 1e-12. Audit confirms each held-out frequency is absent from training and every cohort row has exactly one prediction per model variant. 36 model-fold evaluations = 28 logistic fits + eight prevalence baseline folds.

| Cohort | Variant | Mean fold macro-F1 | Mean fold balanced accuracy | Mean fold AUC |
|---|---|---:|---:|---:|
| complete_case | majority | 0.326923 | 0.500000 | 0.500000 |
| complete_case | crest | 0.515568 | 0.600000 | 0.765000 |
| complete_case | vibration | 0.584499 | 0.675000 | 0.697500 |
| complete_case | fusion | 0.670833 | 0.718750 | 0.685000 |
| complete_case | fusion_frequency | 0.645076 | 0.693750 | 0.685000 |
| complete_case | fusion_frequency_interactions | 0.632576 | 0.681250 | 0.647500 |
| vibration_all | majority | 0.333333 | 0.500000 | 0.500000 |
| vibration_all | crest | 0.521978 | 0.600000 | 0.780000 |
| vibration_all | vibration | 0.590909 | 0.675000 | 0.710000 |

Fusion has the highest observed mean macro-F1 among complete-case variants (0.670833), but its F5 balanced accuracy is 0.5 and F60 is 0.575. Crest-only has the highest mean within-fold AUC (0.765). Frequency and interaction additions did not improve mean macro-F1 versus fusion. On all 40 vibration-only repeats, crest-only and three-feature vibration mean macro-F1 are 0.521978 and 0.590909. No candidate selected or promoted. These comparisons are exploratory and use a single laboratory rig with four setpoints, not independent physical objects; the feature definitions and experiment were designed after inspecting descriptive results on this cohort. No external EV score, no claim of generalization across motors, no change to existing Motor A/B or P0.5 acceptance. Further same-rig tuning is not a substitute for physical traction data. Preserve negative results and prioritize missing external evidence.

# Motor A duplicate sensitivity — 11 December 2026

[Executed receipt](paderborn_duplicate_sensitivity_20261211.json) · [Hosted run 48715624622](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/actions/runs/48715624622).

Three exact within-bearing KA04 waveform duplicate groups were identified in the prior raw audit; four excess copies removed deterministically by lexicographic source-member order. Historical cohort 952, sensitivity cohort 948. Both variants use the original three physical-bearing folds, candidate list, tuning and calibration procedure and the identical 948 held-out record keys per branch.

| Branch | Original matched macro F1 | Deduplicated macro F1 | Delta | Changed predictions |
|---|---:|---:|---:|---:|
| Currents | 0.630972 | 0.629799 | -0.001173 | 1 |
| Vibration | 0.747879 | 0.766187 | +0.018308 | 18 |
| Fusion | 0.619038 | 0.619038 | 0 | 0 |

Vibration damage recall increased from 0.79375 to 0.83125; currents and fusion recall unchanged. These are exploratory sensitivity results, not a new model-selection criterion or independent external evaluation. The original model artifacts and historical result remain unchanged. Cross-bearing duplicates not checked by this experiment; EV transfer and prospective fault validation remain open.

## Follow-up cross-bearing scan

[Executed receipt](paderborn_cross_bearing_duplicates_20261211.json) · [Hosted run 48715906275](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/actions/runs/48715906275). All 952 retained windows across 12 SHA-pinned archives were fingerprinted; 948 unique fingerprints, exactly three within-KA04 duplicate groups and zero cross-bearing exact duplicates. Approximate or single-channel similarity was not tested. This follow-up does not change the sensitivity result.

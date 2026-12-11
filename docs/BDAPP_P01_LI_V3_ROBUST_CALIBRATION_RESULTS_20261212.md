# Executed robust calibration sensitivity — Li V3 Hybrid MAX

[Run 48829023251](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/actions/runs/48829023251), job 150138036643, tested head 3a0f7735315d725595fdc95b66f5e6b93b8dfb47, PR #276. Calibration workflow, research integrity and defense replay continuity PASS. All five prior Hybrid MAX threshold/confusion/AUC rows reproduced. 3407 previously exposed snapshots, 30 policy/block rows. [Full receipt](../reports/p01_li_v3_robust_calibration_20261212.json).

| Policy | Pooled recall | Pooled FPR | Mean within-block AUC | Minimum block recall | Maximum block FPR | Blocks all targets | Code 3 detected |
|---|---:|---:|---:|---:|---:|---:|---:|
| pooled_1_10 | 88.0590% | 10.8454% | 0.952567 | 77.8920% | 22.9437% | 2/5 | 447/503 |
| pooled_1_20 | 72.5850% | 5.0384% | 0.952567 | 55.7841% | 8.1081% | 3/5 | 349/503 |
| pooled_3_40 | 82.9606% | 8.3689% | 0.952567 | 71.7224% | 14.2857% | 4/5 | 418/503 |
| worst_training_block_1_10 | 82.6923% | 7.8565% | 0.952567 | 74.2931% | 12.1212% | 4/5 | 415/503 |
| worst_training_block_1_20 | 46.0197% | 2.3057% | 0.952567 | 33.6232% | 4.0541% | 0/5 | 194/503 |
| worst_training_block_3_40 | 73.9267% | 5.1238% | 0.952567 | 62.7249% | 8.1081% | 3/5 | 351/503 |

Worst-training-block 10% gives 1849 TP, 92 FP, 1079 TN, 387 FN, relative to pooled 10% 1969 TP, 127 FP, 1044 TN, 267 FN. It reduces false positives by 35 at the cost of 120 detections. Compared with original mean residual 1773 TP and 115 FP it has 76 more TP and 23 fewer FP on the same exposed snapshots. Pooled 7.5% and worst-training-block 10% each meet all three numerical criteria in four of five blocks; neither meets FPR in block 4. Neither is a deployment selection. All five nonbaseline policies retained including failures. No threshold fitting on the held-out block; the grid was motivated by already observed results, so no independent confirmation. Mean within-block AUC is unchanged as scoring is unchanged. No policy meets all three numerical targets in all five blocks.

## Worst-training-block 10% block details

| Block | Recall | FPR | ROC-AUC |
|---|---:|---:|---:|
| 1 | 78.2772% | 8.1081% | 0.929168 |
| 2 | 74.2931% | 4.7782% | 0.970406 |
| 3 | 85.3282% | 9.2025% | 0.957440 |
| 4 | 90.8889% | 12.1212% | 0.951212 |
| 5 | 84.3478% | 6.8452% | 0.954611 |

Further tuning on these exposed blocks cannot establish independent validation. Freeze exploratory evidence; prioritize obtaining an independent vehicle-disjoint longitudinal cohort with verifiable fault outcomes and timestamps. No model or threshold policy promoted. P0.1 PARTIAL / P0.2 NOT_ACCEPTED.

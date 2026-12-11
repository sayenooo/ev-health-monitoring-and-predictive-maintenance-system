# Executed hybrid detector results — Li V3

Run [48827990340](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/actions/runs/48827990340), job 150134370531, tested head ef806f02168a6c612c517ae2bd675eb75b6fcd36, PR #273. Hybrid workflow, research integrity and defense replay continuity all PASS. 40 historical threshold/confusion parity checks passed; 3407 snapshots; no retuning. Full JSON: [receipt](../reports/p01_li_v3_hybrid_detector_20261212.json).

| Method | Pooled recall | Pooled FPR | Mean within-block AUC | Worst block FPR | Blocks all targets | Code 3 detected |
|---|---:|---:|---:|---:|---:|---:|
| abs_residual_change_mv | 41.3685% | 9.2229% | 0.691550 | 22.0779% | 0/5 | 458/503 |
| dynamic_max | 41.1002% | 10.5038% | 0.680567 | 17.3160% | 0/5 | 461/503 |
| fraction_unique_peer_extreme | 0.0000% | 0.0000% | 0.615331 | 0.0000% | 0/5 | 0/503 |
| hybrid_equal_mean | 79.2934% | 10.5892% | 0.925740 | 18.1818% | 1/5 | 378/503 |
| hybrid_max | 88.0590% | 10.8454% | 0.952567 | 22.9437% | 2/5 | 447/503 |
| max_abs_residual_step_mv | 26.6100% | 10.0769% | 0.636842 | 17.1779% | 0/5 | 285/503 |
| mean_abs_peer_residual_mv | 79.2934% | 9.8207% | 0.880360 | 14.2857% | 2/5 | 140/503 |
| p95_abs_peer_residual_mv | 76.5653% | 9.7353% | 0.890392 | 22.0859% | 1/5 | 160/503 |
| residual_sd_mv | 41.1896% | 10.9308% | 0.678347 | 21.2121% | 0/5 | 471/503 |
| signed_mean_peer_residual_mv | 6.1270% | 11.9556% | 0.362326 | 30.3571% | 0/5 | 88/503 |
| static_max | 80.0537% | 10.4184% | 0.894474 | 22.0859% | 1/5 | 177/503 |
| voltage_range_mv | 10.8229% | 9.6499% | 0.542558 | 14.1892% | 0/5 | 120/503 |

Hybrid MAX detects 1969/2236 positives vs 1773/2236 for mean residual; 196 additional detections and 12 additional false positives (127 vs 115). FN drops 463 to 267. Code-3-present recall 447/503 vs 140/503. Mean within-block AUC 0.952567. Pooled FPR 10.8454% exceeds 10%; worst block FPR 22.9437%, only 2/5 blocks meet all targets. All five recalls exceed 70%, but this is not acceptance. Hybrid MEAN also exceeds pooled FPR. No fusion promoted. Retain all results, including failures. Previously exposed arbitrary release-order blocks are not independent vehicles; no pre-event clock or field cohort established. P0.1 PARTIAL / P0.2 NOT_ACCEPTED.

## Hybrid MAX per-block

| Block | Recall | FPR | ROC-AUC |
|---|---:|---:|---:|
| 1 | 85.3933% | 11.4865% | 0.929168 |
| 2 | 77.8920% | 4.7782% | 0.970406 |
| 3 | 90.7336% | 10.4294% | 0.957440 |
| 4 | 96.2222% | 22.9437% | 0.951212 |
| 5 | 88.9855% | 7.7381% | 0.954611 |

Potential follow-up: separately preregister a conservative calibration policy fitted without held-out data, with a fixed budget chosen independently of observed test outcomes where possible. Any follow-up using these same exposed data remains exploratory, not independent evidence.

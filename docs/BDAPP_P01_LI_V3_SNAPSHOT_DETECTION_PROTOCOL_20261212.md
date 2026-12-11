# Li V3 snapshot-level anomaly detection — secondary threshold-transfer protocol

Use previously exposed 3407 paired snapshots, any nonzero cell code as binary released snapshot target (2236 positive, 1171 all-zero). No claim of physical fault timing or manufacturer diagnosis. Fixed eight features from prior census, reduce each independently by maximum across 14 cells; retain original larger-is-higher direction, including signed residual. No feature choice, model fitting, fusion or post-test tuning. Reuse pinned archive loader. Partition lexicographically sorted paired filename stems into five contiguous near-equal blocks (arbitrary release order, NOT time or physical identity). Hold each block out once; calibrate using only all-zero snapshots in other four blocks. Choose order-statistic cutoff at index n-1-floor(n/10) of sorted normal scores, alert strictly greater; empirical calibration FPR <=10%, ties conservative. No random split, no calibration/test snapshot overlap; however common vehicles may cross blocks and all source labels previously exposed. Report all eight methods, five block counts and thresholds, ROC-AUC/AP only for two-class blocks, pooled descriptive confusion/recall/FPR/precision and unweighted mean within-block AUC/AP. Compare numeric targets as descriptive only, not original Battery A admission. No false claim of independent validation, pre-event features or production promotion. P0.1 PARTIAL / P0.2 NOT_ACCEPTED. This tests threshold stability on released snapshots, not a prospective vehicle model.

## Executed results

[Run 48821708513](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/actions/runs/48821708513), job 150112034415, source revision 078129f7dffa63a0f25ec75b35ecc54c87768c41; research CI 48821708146 PASS. #266 merged at 5cf52268328de9c784a87de491b0be7007755ca2. [Full receipt](../reports/p01_li_v3_snapshot_detection_20261212.json). All 3407 snapshots evaluated once, 2236 nonzero and 1171 all-zero; five two-class blocks, synthetic guards passed and no calibration/test snapshot overlap. All 40 calibration false-positive fractions <=10%.

| Score | Pooled recall | Pooled FPR | Mean within-block AUC | Blocks meeting recall/FPR |
|---|---:|---:|---:|---:|
| abs_residual_change_mv | 41.3685% | 9.2229% | 0.691550 | 0/5 |
| fraction_unique_peer_extreme | 0.0000% | 0.0000% | 0.615331 | 0/5 |
| max_abs_residual_step_mv | 26.6100% | 10.0769% | 0.636842 | 0/5 |
| mean_abs_peer_residual_mv | 79.2934% | 9.8207% | 0.880360 | 2/5 |
| p95_abs_peer_residual_mv | 76.5653% | 9.7353% | 0.890392 | 1/5 |
| residual_sd_mv | 41.1896% | 10.9308% | 0.678347 | 0/5 |
| signed_mean_peer_residual_mv | 6.1270% | 11.9556% | 0.362326 | 0/5 |
| voltage_range_mv | 10.8229% | 9.6499% | 0.542558 | 0/5 |

Mean absolute residual pooled TP/FP/TN/FN = 1773/115/1056/463, precision 93.9089%, accuracy 83.0349%. P95 TP/FP/TN/FN = 1712/114/1057/524. Both meet pooled descriptive recall/FPR and mean AUC numbers, but only 2/5 and 1/5 blocks respectively meet both recall/FPR numbers. Mean score per-block FPR reaches 14.2857%, P95 reaches 22.0859%. All results retained, no post-test threshold selection, no independent vehicle validation, no pre-event timing, no physical IDs, no field cohort admission. Previously exposed snapshot labels and arbitrary filename-order blocks are not the original Battery A estimand. No model trained or promoted. P0.1 PARTIAL, P0.2 NOT_ACCEPTED.

# Li V3 threshold stability and distribution shift — secondary protocol

Follow the already executed five release-order blocks and eight fixed scores from #266/#268. Reuse exact source pins and normal-only calibration rule with strict greater-than comparisons. Require exact per-fold threshold and confusion parity against retained actual results. No new calibration budget, score selection, feature transform or test-driven threshold modification. For each score/block report calibration-normal and held-out all-zero and nonzero-score quantiles (min, q25, median, q75, q90, q95, max), normal-score empirical KS distance, Wasserstein distance in score units, calibration-IQR normalized Wasserstein if nonzero, threshold ties, held-out minus calibration FPR, and recall by presence of each numeric code. Code strata may overlap; not physical fault categories and no inference of mechanism. Distances descriptive only, no p-values, independent samples or distributional inference assumed. All eight scores retained. Five blocks are arbitrary lexicographic filename order, not chronological or physical vehicle groups. Previously exposed data, no prospective test, no original Battery A acceptance, no promotion. P0.1 PARTIAL / P0.2 NOT_ACCEPTED.

## Executed results

[Run 48822706519](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/actions/runs/48822706519), job 150115598383, source f05c2817648396a47d3c8e94339e1630b392d80d; research integrity 48822706433 and replay continuity 48822706362 PASS. #269 merged at 3f16a14232cebbd4be4c465fbc1fd540ff1378ae. [Full receipt](../reports/p01_li_v3_threshold_drift_20261212.json). All 3407 snapshots, all 40 thresholds and confusion matrices reproduced exactly; no retuning.

| Score | Threshold range | Maximum normal KS | Maximum test FPR | Minimum test recall |
|---|---:|---:|---:|---:|
| abs_residual_change_mv | 13.0000–14.0000 | 0.3611 | 22.0779% | 25.9640% |
| fraction_unique_peer_extreme | 1.0000–1.0000 | 0.3576 | 0.0000% | 0.0000% |
| max_abs_residual_step_mv | 17.0000–19.0000 | 0.3141 | 17.1779% | 11.3111% |
| mean_abs_peer_residual_mv | 20.9800–21.8800 | 0.2824 | 14.2857% | 67.7778% |
| p95_abs_peer_residual_mv | 25.0000–26.0000 | 0.3013 | 22.0859% | 66.3768% |
| residual_sd_mv | 7.3115–7.7805 | 0.4881 | 21.2121% | 24.1645% |
| signed_mean_peer_residual_mv | 13.4200–17.7600 | 0.2395 | 30.3571% | 0.0000% |
| voltage_range_mv | 93.0000–95.0000 | 0.2621 | 14.1892% | 8.2262% |

Mean absolute residual FPR exceeds 10% in blocks 3/4/5; held-out all-zero q90 22.868/22.46/21.43 mV exceeds corresponding calibration thresholds 21.10/20.98/21.04 mV. P95 maximum held-out FPR 22.0859%. Mean residual code-3-present snapshot recall varies from 0 to 53.9063%, P95 13.8614 to 55.4688%; code presence strata can overlap and a detected snapshot need not localize the target code. No inferred physical causes or diagnostic mapping. All eight scores retained; no threshold modification, score selection or production promotion. These are arbitrary release-order blocks, not chronological or vehicle-disjoint partitions. P0.1 PARTIAL / P0.2 NOT_ACCEPTED.

# Li V3 conditional cell localization — secondary protocol

Actual [README line 6 run 48819691992](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/actions/runs/48819691992), job 150104876598, exact source 7d9bf962912f98695288d1e18254842e583ebe7f; research CI 48819691691 PASS; #260 merged at 974c97eccb402a76e578db5e0804399cb0db513c. Exact source/README hashes match. Public description confirms 99 in-service EVs, four named fault categories, three operating contexts, raw data restricted, 3408 stated segments versus 3407 actual pairs. Line 6 does not explicitly map integers to classes. Follow-up inspect bounded public label/class declaration lines throughout the same README; do not infer mapping from order.

Freeze secondary descriptive rankings after earlier feature census: use all eight previously computed features with original larger-is-higher direction, no feature choice, fitting or threshold calibration. Evaluate top 1/2/3 within each of the 2236 nonzero-label snapshots and separately within snapshots containing each numeric code 1–4, against the relevant code mask, other codes count as non-target. Report expected hit-at-k, precision-at-k and recall-at-k, equal weight per eligible snapshot. Uniform random tie breaking analytically (expected selected positives and hypergeometric probability of no hit); uniform random baseline on same snapshots. All 1171 all-zero snapshots excluded from conditional localization and counted separately: a forced ranking is not a fault detector and cannot establish false alarm rate. Full 50 rows used; no pre-event/causal or independent vehicle claim. Previously exposed labels, no model selection, no raw telemetry/individual results published. Synthetic tie and permutation guards. P0.1 PARTIAL, P0.2 NOT_ACCEPTED.

## Executed result

[Run 48820288257](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/actions/runs/48820288257), job 150106959451, source 03d3f34c0691bb6e2fd61a8d7e6e31690de09270; research CI 48820287798 PASS. [Aggregate receipt](../reports/p01_li_v3_cell_localization_20261212.json). All 3407 snapshots, 2236 nonzero-label snapshots (2896 nonzero cell records), 1171 all-zero snapshots excluded from conditional ranking; synthetic tie and permutation guards passed. README bounded declaration lines 6 and 10 do not explicitly map numeric codes. No code mapping inferred.

| Feature | Expected Hit@1 | Expected Hit@2 | Expected Hit@3 |
|---|---:|---:|---:|
| abs_residual_change_mv | 64.1771% | 67.9472% | 70.3731% |
| fraction_unique_peer_extreme | 75.2013% | 93.8730% | 98.3192% |
| max_abs_residual_step_mv | 63.1319% | 68.0342% | 71.6777% |
| mean_abs_peer_residual_mv | 89.7138% | 95.8408% | 97.8533% |
| p95_abs_peer_residual_mv | 93.4258% | 97.8086% | 99.2919% |
| residual_sd_mv | 64.2665% | 71.5564% | 74.9329% |
| signed_mean_peer_residual_mv | 2.1467% | 2.3256% | 2.5939% |
| voltage_range_mv | 59.6869% | 64.2048% | 66.8943% |
| uniform_random | 9.2512% | 18.1397% | 26.6760% |

P95 absolute residual conditional mean recall@1/2/3 79.8636/96.3216/99.0757%; precision@1/2/3 93.4258/61.5944/42.7350%. Uniform random top1 hit 9.2512%. All eight features and all four code-specific outcomes retained. Results are descriptive on already exposed positive snapshots, not independent vehicle detection; ranking forces selection, no false-alarm inference, no pre-fault evidence, no policy selection or model promotion. P0.1 PARTIAL and P0.2 NOT_ACCEPTED.

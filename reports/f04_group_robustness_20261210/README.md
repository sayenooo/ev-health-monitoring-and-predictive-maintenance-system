# F04 — group-level uncertainty and outcome availability audit (10 December 2026)

Base: `34badb4fb22e4c477693223cfd3c38cd856f4d99`. Executed descriptive calculations over committed frozen evidence, not new training or a new raw-archive replay. No runtime, model-selection policy, thresholds or global acceptance flags changed.

## 1. Paired group sensitivity

For each named held-out group, take the published selected and reference MAE in the same units. Give each group equal weight (not the original pooled row metric). Delta = reference MAE minus selected MAE; positive favors selected. Leave-one-group-out (LOGO) sensitivity recomputes the arithmetic mean of paired deltas after omitting each group in turn. Range is min/max over all omissions, **not a confidence interval**. A tie uses absolute difference <= 1e-10. This is retrospective and overlapping training folds may induce dependence.

| Comparison | Groups | Selected mean | Reference mean | Selected wins | Mean delta | LOGO delta range |
|---|---:|---:|---:|---:|---:|---:|
| BMW A, trip-balanced V | 8 | 1.3620 | 1.2471 | 5/8 (1 ties) | -0.1148 | -0.2175 to 0.1085 |
| Motor B, bearing-balanced log1p RMS | 6 | 0.0473 | 0.0407 | 0/6 (3 ties) | -0.0066 | -0.0080 to -0.0042 |
| NASA +1 cycles, cell-balanced pp vs persistence | 4 | 0.4777 | 0.5779 | 4/4 (0 ties) | 0.1002 | 0.0825 to 0.1210 |
| NASA +1 cycles, cell-balanced pp vs drift | 4 | 0.4777 | 0.4777 | 0/4 (4 ties) | 0.0000 | 0.0000 to 0.0000 |
| NASA +5 cycles, cell-balanced pp vs persistence | 4 | 1.2715 | 1.5799 | 4/4 (0 ties) | 0.3084 | 0.2573 to 0.4054 |
| NASA +5 cycles, cell-balanced pp vs drift | 4 | 1.2715 | 1.1626 | 1/4 (2 ties) | -0.1090 | -0.1799 to 0.0346 |
| NASA +10 cycles, cell-balanced pp vs persistence | 4 | 1.6681 | 2.3126 | 4/4 (0 ties) | 0.6445 | 0.5707 to 0.7362 |
| NASA +10 cycles, cell-balanced pp vs drift | 4 | 1.6681 | 1.5926 | 1/4 (2 ties) | -0.0755 | -0.1484 to 0.0477 |
| INL capacity, VIN-balanced Ah | 4 | 2.3037 | 4.2000 | 3/4 (0 ties) | 1.8963 | 1.3404 to 3.0456 |

BMW trip groups need not represent distinct vehicles. NASA cells are laboratory devices; Motor bearings are not EV traction motors. INL four VINs with one recorded query each remain below eight-VIN target. The original pooled and macro metrics remain unchanged. No post-test model promotion follows from this sensitivity analysis.

## 2. Nominal 90% interval coverage: group heterogeneity

Equal-group mean, minimum/maximum observed group coverage, and leave-one-group-out range of equal-group means. These are descriptive; the 90% threshold is nominal predictive coverage, not a confidence level for the audit.

| Task | Groups | Mean coverage | Group range | LOGO mean range | Groups at nominal 90% |
|---|---:|---:|---:|---:|---:|
| NASA +1 cycles | 4 | 87.46% | 76.54% to 95.68% | 84.71% to 91.09% | 2/4 |
| NASA +5 cycles | 4 | 80.07% | 46.20% to 98.73% | 73.85% to 91.36% | 2/4 |
| NASA +10 cycles | 4 | 80.12% | 43.79% to 99.35% | 73.71% to 92.22% | 2/4 |
| Inverter A | 4 | 80.90% | 66.32% to 97.45% | 75.38% to 85.76% | 1/4 |
| Inverter B | 4 | 89.69% | 79.82% to 93.53% | 88.42% to 92.98% | 3/4 |
| Motor B persistence | 6 | 84.10% | 77.74% to 94.13% | 82.09% to 85.37% | 2/6 |

INL observed coverage is 4/4. Even under an ideal independent, identically distributed Bernoulli assumption, the two-sided exact 95% lower bound for 4 successes out of 4 is 39.76%; with retrospective selection and heterogeneous vehicles this is only an illustrative sample-size calculation, not a validated population interval. No window-level binomial intervals: temporal observations and shared fitted models violate the requisite independence. Motor A vibration F1 varies across three folds (0.626 to 0.876); these are fold metrics, not independent bearing-level observations. Bearing-balanced pooled F1 cannot be reconstructed by simply averaging folds.

## 3. Thermal B: evaluability is not issuance

F02 reconstructed 54,394 complete issue-time feature origins across four CUPRA vehicles. Every origin is counted once per horizon as a potential evaluation candidate; future same-session target availability is a separate condition. Counts below are conditional on the complete-origin inventory, not total runtime issuance or all raw rows.

| Horizon | Evaluable outcomes | Not evaluable | Evaluable fraction | Predictive interval coverage among evaluable |
|---|---:|---:|---:|---:|
| +10 s | 51709 | 2685 | 95.06% | 89.29% |
| +30 s | 46704 | 7690 | 85.86% | 89.12% |
| +60 s | 40227 | 14167 | 73.95% | 89.34% |
| +120 s | 30568 | 23826 | 56.20% | 91.88% |

Total: 169208 / 217576 complete-origin/horizon pairs (77.77%); 48368 not evaluable. The four vehicle clocks and full-span rule were reconstructed by F02, not rerun here. Missing future outcomes may be informative; the observed MAE and coverage cannot be extrapolated to missing outcomes. Per-vehicle paired forecast errors are required for a vehicle-balanced uncertainty analysis; the committed aggregate interval table alone cannot supply them. A separate runtime issuance receipt is needed to quantify actual issuance. Temperature prediction does not establish overheating diagnosis.

## 4. NC2023 v14: conditional count reconstruction, not fresh evidence

F02 exposure registry reports 30/16/9 positive vehicles by brand, all historically exposed. The supplied v14 aggregate recall values (63.33%, 62.50%, 66.67%) imply the following integer counts **if** each original positive appears once in the corresponding aggregate. These are reconstructed, not independently read from the v14 artifact in this increment. Wilson 95% intervals use z=1.95996398454 and are illustrative descriptive intervals without correction for repeated development exposure.

| Profile | Implied TP/positive | Recall | Wilson interval | Point recall >=70% |
|---|---:|---:|---:|---|
| Brand 1 | 19/30 | 63.33% | 45.51%–78.13% | FAIL |
| Brand 2 | 10/16 | 62.50% | 38.64%–81.52% | FAIL |
| Brand 3 | 6/9 | 66.67% | 35.42%–87.94% | FAIL |

Reported FPR below 10% cannot compensate for failed recall. Confirm exact counts and FPR against the [v14 CI artifact](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/actions/runs/48498270802/artifacts/16378890800) before updating the official results. No profile promoted; no new untouched cohort established.

## 5. Remaining robustness limits

- Charging A: 238 controlled trials, 200727 rows; trial-macro gain 1.54% remains below 5%. Aggregate coverage 95.31% does not give per-trial variation. Request paired per-trial errors and physical device mapping, not iid row bootstrap.
- Charging B: chronological sessions on 92 known posts are clustered and serially dependent; 19-post warm-history retrospective transfer is a separate result. Need per-post paired scores with temporal block analysis and independent network. Start-of-session technical termination code is not an in-session forecast or a physical fault.
- Motor A: need bearing-level confusion masses and regimes to recompute group-resampled macro F1; do not bootstrap 952 correlated recordings as independent EVs.
- Thermal: evaluate missing-outcome strata by vehicle, horizon, session boundary and covariate history when source data are available. Do not impute unknown outcomes as healthy.
- Inverter: four laboratory devices; retain device-level warning-budget exceedances. A rate of notifications is not a field false-positive rate.
- Future independent evaluation: pre-register asset-level inclusion and grouping, keep fitting/selection/final calibration/test separate, preserve unavailable outcomes, report per-group scores and paired deltas. For sufficiently many independent groups, pre-specify group bootstrap (or suitable temporal blocks within stations), and report number of groups, resampling unit, seed, and interval method. Small-group descriptive ranges above must not be called statistically significant.

## 6. Reproducibility

Inputs were fetched at the pinned base revision. Git blob SHA (not archive SHA-256) identifies each exact input:
- [reports/g5_source_scenario_20261204/baseline_folds.json](../../reports/g5_source_scenario_20261204/baseline_folds.json) — `c8bf998a198663434659d51a327884630719c5b5`
- [reports/g5_source_scenario_20261204/nasa_soh_heldout_metrics.json](../../reports/g5_source_scenario_20261204/nasa_soh_heldout_metrics.json) — `d2e61a86164222d9cafff0352b08792d7610d713`
- [reports/g5_source_scenario_20261204/inverter_heldout_metrics.json](../../reports/g5_source_scenario_20261204/inverter_heldout_metrics.json) — `f33525d24d6c0dda611252bc8be8503e154d98a3`
- [reports/g5_source_scenario_20261204/motor_persistence_all_bearings.json](../../reports/g5_source_scenario_20261204/motor_persistence_all_bearings.json) — `5371552ea0d46505c2a33cce1bd1bbc4d5f669c6`
- [reports/g5_source_scenario_20261204/motor_monitoring_heldout_metrics.json](../../reports/g5_source_scenario_20261204/motor_monitoring_heldout_metrics.json) — `f0b00b586f32e46c712e54389d7049770fe67b93`
- [reports/g5_source_scenario_20261204/thermal_calibration_intervals.json](../../reports/g5_source_scenario_20261204/thermal_calibration_intervals.json) — `45031f15ee6ea6b57545d4b1a018fcd187ce80bd`
- [reports/g5_source_scenario_20261204/charging_current_heldout_metrics.json](../../reports/g5_source_scenario_20261204/charging_current_heldout_metrics.json) — `eb7319c883340db67084a3ea94bf02ca4a8ce437`
- [components/battery/ev_validation/reference/capacity/historical_forecasts.csv](../../components/battery/ev_validation/reference/capacity/historical_forecasts.csv) — `b19cfd2b15be2e75729a010e834a0841e119bd35`
- [reports/f02_thermal_nc2023_20261210/README.md](../../reports/f02_thermal_nc2023_20261210/README.md) — `b2c3be6c9b95080ae647de1ebae010f40b335c96`

To repeat: parse JSON fold arrays; for NASA group by horizon, compare model.mae_pp with persistence.mae_pp and mean_drift_mae_pp; for BMW and Motor B use baseline_folds selected_test_mae versus electrical_ridge_test_mae or baseline_test_mae respectively; for INL take abs(prediction_ah - observed_ah) and abs(persistence_ah - observed_ah) from CSV. Compute arithmetic means and omit each group once for sensitivity. For coverage use NASA model.coverage, Inverter coverage, Motor persistence coverage. For Thermal divide each heldout_intervals.rows by F02 complete-origin count 54394. For Wilson use (p+z²/(2n) ± z sqrt(p(1-p)/n+z²/(4n²)))/(1+z²/n). No iid row-based inferential claims.

**F04 status: PARTIAL — committed-evidence sensitivity and missing-outcome audit executed.** Remaining: independently inspect v14 counts, obtain per-group paired data where only aggregate evidence exists, and validate on fresh appropriate physical units. Scientific full-plan acceptance remains open.

# P0.6 — CORA IGBT held-out-DUT exploratory forecast protocol

Secondary analysis after observing the strong persistence baseline. This is not a fresh confirmatory dataset. Use unchanged current-conditioned 60 s Vce median, complete bins, Ic >=20, minimum 50 qualifying samples, and exact adjacent eligible history/target from PR #229. Exact same 7,566 origins (DUT1 2995, DUT2 2486, DUT3 2085), pinned publisher originals. No extrapolation over gaps. All three leave-one-DUT-out folds; each DUT held out entirely from fit, weighting and standardization. DUT2 is modified and reported separately. Physical identity independent of publisher labels is not adjudicated.

Predict next-bin median at +60 s. Inputs are current median and difference from preceding bin; train target is next minus current median. Fixed ridge objective weighted MSE + 0.01 times squared standardized-feature coefficients, unpenalized intercept; each training DUT contributes equal total weight, scaler statistics from training only. Compare persistence, full two-bin trend, fixed quarter-trend and ridge delta on identical origins. Report per-DUT MAE/RMSE and equal-DUT mean MAE and relative improvement against persistence. No tuning, model selection, promotion or claimed calibration. Synthetic tests and actual future-bin perturbation check ensure causal features; prior PR #229 raw-prefix audit remains separate.

No gate-qualified on-state equivalence, sensor calibration, verified failure endpoint, RUL, whole-EV data, or independent field acceptance. This is a separate exploratory indicator, not original NASA Inverter B. Negative and positive results retained equally; P0.6 WAITING_ACCESS unchanged. No original model replacement or raw records published.

## Executed results

[Run 48810722517](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/actions/runs/48810722517), job 150073059532, exact revision 6c5e95a40bef143dc21d010760caf66bcd7d459e; research integrity run 48810722338 also successful. PR #233 merged at 2476ba65850ee863db96697b2e4fa720c472fa15. All three publisher originals reverified, 7,566 origins reconciled, each test DUT excluded from training and standardization, all three future-bin feature perturbation checks passed. [Aggregate receipt](../reports/p06_cora_igbt_heldout_dut_20261211.json).

| Held-out DUT | Origins | Persistence MAE (V) | Ridge MAE (V) | Persistence RMSE (V) | Ridge RMSE (V) |
|---|---:|---:|---:|---:|---:|
| DUT1 | 2995 | 0.001133561 | 0.001368121 | 0.004646119 | 0.004408468 |
| DUT2 | 2486 | 0.000581828 | 0.000846187 | 0.003311422 | 0.003232126 |
| DUT3 | 2085 | 0.001857555 | 0.002225643 | 0.005967130 | 0.005816346 |

Equal-device mean MAE: persistence 0.001190981 V, quarter trend 0.001487792 V, ridge delta 0.001479984 V, full trend 0.002381294 V. Ridge MAE relative improvement -24.2659%; fails the original useful-improvement reference of +5% (not a compatible original target). Ridge reduces RMSE in every fold, but worsens MAE in every fold. Preserve both metrics, all variants and no promotion. DUT2 modified device reported separately. No new target equivalence, independent identity adjudication, whole-EV data, failure endpoints or scientific acceptance. P0.6 remains WAITING_ACCESS.

# P0.6 — CORA held-out metric aggregation sensitivity, 12 December 2026

Recomputed from the two retained, pinned aggregate receipts. Source pins, test-origin counts, declared held-out roles, baseline metrics and modified-device flags are reconciled. No raw replay, model fit, new thresholds or new independent observations. Pooled MAE is weighted by origin count; pooled RMSE is the square root of weighted squared fold RMSE.

| Scope | Origins | Persistence MAE mV | Ridge MAE mV | Persistence RMSE mV | Ridge RMSE mV |
|---|---:|---:|---:|---:|---:|
| All three test DUTs | 7566 | 1.151790 | 1.432938 | 4.686179 | 4.521985 |
| DUT1/DUT3 test folds only | 5080 | 1.430712 | 1.720076 | 5.228841 | 5.034172 |

Ridge worsens pooled MAE by 24.41% overall and 20.23% in the two unmodified test-device folds. Pooled RMSE decreases by 3.50% and 3.72%, respectively. The original equal-DUT MAE criterion remains primary; no metric switching. Excluding DUT2 from the test summary **does not remove DUT2 from the training sets of the remaining folds**. This is not a clean unmodified-only training experiment. Three laboratory devices do not establish generalization across whole traction inverters. No independent physical identity attestation.

Source follow-up: [new Scientific Data article](https://doi.org/10.1038/s41597-026-09034-w) indexed description names the CORA accelerated Si IGBT dataset and references automotive qualification criteria. Full text could not be retrieved in this review. Do not count it as a separate physical cohort or apply its endpoint thresholds without establishing target equivalence. [Field-stressed modules SAE 2015-01-0421](https://doi.org/10.4271/2015-01-0421) reports post-service inspections, not an accessible labeled longitudinal signal corpus in the screened abstract. [Mendeley vhb4xptmhw/1](https://doi.org/10.17632/vhb4xptmhw.1) is numerical simulation, not measured EV aging. No new access or dataset acquired.

Six tests registered, CI pending. P0.6 remains WAITING_ACCESS, historical results unchanged, RC4 unchanged.

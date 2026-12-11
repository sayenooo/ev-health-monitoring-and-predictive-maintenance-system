# P0.5 — condition-aware current imbalance (12 December 2026 KST)

Executed locally using the verified aggregate input from artifact 16551337515, SHA-256 0ee31d17d924ba28fd7ad87d05ac055f90af073fb942067fff214791ea218960. Input JSON SHA-256 17b53f1bcad6a53444a6807e8d75ff9e5c94231d996e8a9a2d886d4f1f8e34f1. NumPy 2.3.5, scikit-learn 1.8.0. Script SHA-256 c77a4820303228c27e322f2d33fd4a0dbdbd05e2a0674df1c894823ede323bf9; full local output SHA-256 b023e813f3d9c2193f70d5a38099e33ea8da5739cb8a70a1e82ce209fa61312a. Prior local classifier rerun reproduced the reported summary. New hosted repeat registered, not yet confirmed.

All 36 exposed bins from six records of one motor. Hold out each load, use 24 training bins including 12 normal bins and 12 test bins. Compare raw subsystem-2 imbalance; absolute phase RMS range (imbalance times mean RMS); speed-specific subtraction of mean normal reference; linear normal reference against load at each speed; and absolute range with the same load/speed reference. Threshold strictly above second-largest training normal score, allowing at most one alert among 12 training normal bins. All variants retained. No held-out outcome used in fitting, but design follows exposed exploratory results. The training cap is not an independent calibration guarantee.

| Method | TN/FP/FN/TP | Recall | FPR | Mean within-fold AUC | Mean macro-F1 | Folds meeting all illustrative targets |
|---|---|---:|---:|---:|---:|---:|
| Raw imbalance | 14/4/5/13 | 72.22% | 22.22% | 0.990741 | 0.728968 | 0/3 |
| Absolute range | 14/4/1/17 | 94.44% | 22.22% | 1.000000 | 0.847028 | 2/3 |
| Speed residual | 12/6/2/16 | 88.89% | 33.33% | 1.000000 | 0.721834 | 2/3 |
| Load-speed residual | 6/12/0/18 | 100% | 66.67% | 0.981481 | 0.555556 | 1/3 |
| Absolute load-speed residual | 12/6/0/18 | 100% | 33.33% | 1.000000 | 0.777778 | 2/3 |

Absolute range per held-out load 0/20/35 Nm: TN/FP/FN/TP 6/0/1/5, 6/0/0/6, 2/4/0/6. All 15 training threshold caps satisfied. The two-point linear references interpolate both training normal points exactly per speed, making residual thresholds effectively zero (order 1e-17 to 1e-16). Their apparent calibration is degenerate; negative transfer and floating-point sensitivity are retained, not fixed by tuning on the test set. No method meets all pooled illustrative numerical targets. AUC 1.0 reflects within-fold ranking of six normal and six fault bins, not validated operational detection. No independent motor, no selected model/threshold, no scientific acceptance. P0.5 WAITING_ACCESS. Need replicated motor-disjoint normal reference and calibration cohorts rather than additional threshold tuning on these exposed bins.


## Hosted reproduction receipt

[Run 48838010375](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/actions/runs/48838010375): Hosted reproduction completed SUCCESS; all five method summaries match the local report. This does not establish independent motor validation.

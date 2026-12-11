# P1.5 — prediction-level metric verification, 11 December 2026

Status: PASS_SCOPED for the executed checks, not new model training or independent field validation. All five original archive SHA-256 digests verified against the registry. Executed a separate local Python audit reading original CSV members and the actual retained Charging B runtime outputs from the 11 December continuous replay. Total 236,691 evaluated prediction rows, including repeated tasks/policies rather than independent assets. The local detailed JSON receipt SHA-256 is `6e13dddb86594a0cede78cd393846eb413784b07c3887d9b2fab284441a5279c`; the exact local receipt and audit script are delivered separately, not uploaded by this text commit.

| Source | Rows | Result |
|---|---:|---|
| BMW original monitoring replay | 547 available, 8 unavailable | MAE 1.4195573638895589 V; pooled RMSE 1.87216952615717 V |
| NASA original held-out forecasts | 1,784 | All three horizon pooled MAE and coverage values match archived summaries |
| CALCE original prequential replay | 67,200 | Computed MAE, RMSE, coverage and width for each of 12 horizon/policy groups; no independent publisher identity or chronology claim |
| Motor A held-out replay | 2,856 | Recomputed three bearing-balanced confusion matrices; all three macro F1 values match |
| Motor B held-out forecasts | 7,315 | Mean-bearing MAE 0.04732460404294574, RMSE 0.09030032102633413, coverage 0.8182272414138659, width 0.15467327751027302; pooled MAE 0.04402761967352191, RMSE 0.08521429609648211, coverage 0.8269309637730691 |
| Inverter A/B held-out predictions | 1,148 | Mean-device MAE 0.12401626768535526/0.12337996617076759 V matches; pooled RMSE 0.16562271312745042/0.22417019218968204 V |
| Charging B | 155,841 | All eight archived calibrated HGB metrics and four confusion counts matched |

## NASA row-level results

| Horizon | n | MAE pp | Pooled RMSE pp | Coverage | Pooled width pp |
|---|---:|---:|---:|---:|---:|
| 1 | 612 | 0.46869483973519555 | 0.9577200205523204 | 0.8774509803921569 | 2.023278590096579 |
| 5 | 596 | 1.2591575680568048 | 1.6618078855729264 | 0.802013422818792 | 5.177567247677124 |
| 10 | 576 | 1.6464475144868393 | 2.094386359992676 | 0.8020833333333334 | 6.692800601772123 |

Pooled widths are not mean-cell widths. NASA selected procedure beats persistence in MAE, ties drift at +1 and loses to drift at +5/+10.

## Charging B independent outcome join

Read the original nested Dataset.zip and reconstruct valid sessions from start/end and six mutually exclusive end flags. Original rows 441,077; 441,072 valid positive-duration rows. Target: original technical-code flags 2–4 and duration <=1,800 s. Joined 155,841 unique runtime row IDs to valid raw rows; post IDs matched. Rehashed all 92 runtime files against their receipt and verified the combined B digest `171c77190ea82b93a5d2e49e28190b39a8d99ea5da132c7de9b520b271f9fcc1`. Independent metric computation from probability and label rows, not model refit. Calibrated HGB comparison against original test_metrics.csv passed at rtol/atol 1e-10.

| Metric | Recomputed |
|---|---:|
| n | 155841 |
| positives | 17854 |
| prevalence | 0.11456548661777068 |
| AP | 0.45572695580017597 |
| ROC-AUC | 0.8040864429241592 |
| Brier | 0.08010043940764393 |
| Logloss | 0.2805432907469425 |
| ECE10 | 0.007904755827656729 |
| TP / FP / FN / TN | 7548 / 7237 / 10306 / 130750 |

No independent charging network claim. ECE uses the original ten equal-width bins. End-code latency assumptions and original known-post temporal test remain unchanged.

Remaining: full Thermal and Charging A prediction Parquet, Battery NC2023 v14 individual scores and INL individual query data, other unverified metrics, PPTX alignment and final CI. CALCE policy values computed, not independently compared with every stored aggregate in this increment. No model, threshold, original data or acceptance flag changed. P1.5 remains PARTIAL.

# M03 — Research metrics audit
8 December 2026. Base main 19367635d05226744b4c3ae54d168995f7d2567b. Reconciles Master Plan section 7 and component subplan section 6 with original component reports and committed Motor comparison CSVs. No model fitting, threshold changes, raw-archive replay, or new field evaluation.

Status vocabulary: reported = observed in a retained source report; recalculated = arithmetic from committed metric rows, not new predictions; unverified = not extracted/checked in this audit; unsupported = target or labels absent. No missing metric is assigned zero. A failed useful-improvement gate is a valid research outcome, not evidence of useful ML.

## Ten-task audit

| Task | Primary metric and baseline | Decision | Uncertainty, group errors, warning metrics and outstanding evidence |
|---|---|---|---|
| Battery A | BMW selected 1.420 V vs electrical Ridge 1.143 V, persistence 1.999 V, median 4.448 V; 547 scored windows, eight trips | Negative selected-vs-best-reference result; Ridge runs in December scenario. NC2023 v11 gates pass brand1 only. | Original BMW study: 36 review windows, 23 episodes, six notices in 1.519 evaluated hours (~3.95/h); not false alarms. BMW RMSE and per-mode interval/width unverified here; physical labels absent. NC2023 development metrics below. |
| Battery B | NASA 1/5/10-cycle selected MAE 0.469/1.259/1.646 pp; +1 exact 0.4687 vs persistence 0.5660, equal to drift; drift better at +5/+10. INL 2.304 vs 4.200 Ah | NASA not universal ML gain; INL scoped pass, damped calendar trend | NASA/CALCE horizon-specific RMSE, interval widths and coverage still require extraction from saved tables. Four INL VINs: 4/4 inside nominal 90% interval, maximum width 15.264 pp, mean 13.357 pp. Not fleet coverage or live SOH. |
| Motor A | Paderborn bearing-balanced macro F1 vibration/current/fusion 0.748/0.631/0.619 | Laboratory classification; no EV-domain acceptance | Committed fold comparison contains test damage recall; regime results referenced in original report. Verify grouped confusion matrix and prospective episode metrics; no real EV fault labels. |
| Motor B | PRONOSTIA +300s log1p RMS selected MAE 0.04732460 vs tuning-selected simple baseline 0.04068955 | Negative: selected procedure error ~16.31% higher; December scenario uses persistence | Mean per-bearing RMSE recalculated 0.09030032 vs 0.08345732 baseline; nominal 90% coverage 81.8%; width not extracted; no RUL target. |
| Inverter A | Current Vce 0.1240 vs 0.1265 V (~1.9% improvement) | Below 5% gate | Nominal 90% coverage 80.9%; mean width 0.4678 V. 16 notices; Device5 7.80/h exceeds 6/h tuning budget. RMSE retained per original report but numeric values not extracted here. |
| Inverter B | +60s nominal (48–72s actual) persistence 0.1234 V vs 0.1234 baseline; selected ML comparison 0.1401 V | Persistence selected in all folds; no useful ML gain | Coverage 89.7%, mean width 0.8750 V; Device3 coverage 79.8%; unchanged/changed controller settings pooled MAE 0.0317/0.3005 V. No failure event/RUL labels. |
| Thermal A | 10s expectation 0.286 vs 0.292 °C; 2.1% | Below 5% gate | Coverage 89.3%; full original research reports 206 residual notifications across its replay, not physical FPR. RMSE/width and rate per evaluated hour unverified. |
| Thermal B | 30/60/120s MAE 0.366/0.454/0.602 °C vs 0.442/0.614/0.914 | Reported 17.2/25.9/34.1% improvements; all pass 5% | Nominal 90% coverage 89.1/89.3/91.9%; width/RMSE unverified. Four held-out same-family EVs; no validated overheating threshold or cooling defect labels. |
| Charging A | Controlled current MAE 0.1083 vs 0.1100 A; reported 1.54% | Below 5% gate | Code produces coverage, width, regime metrics and calibration episode budget; numeric results not retrieved here. No confirmed physical failure labels. |
| Charging B | HistGradientBoosting Brier 0.08010 vs history baseline 0.09096 (11.94% lower) | Pass 5% Brier improvement in temporal test on known stations | AP 0.456, ROC AUC 0.804, ECE10 0.0079; 14,785 notices (9.49%), TP 7,548 / FP 7,237 / FN 10,306; precision 51.05%, recall 42.28%; median 1.5 min before registered end, not fault onset. 30-min history-delay sensitivity recall 22.0%. No new-station or EV physical fault validation. |

## Battery A development gates
Original v11 report: 347 previously exposed EVs; six candidates, inner-only selection, predefined QC. Gates AUC >=0.75, recall >=70%, FPR <=10%, AP > prevalence per claimed profile.

| Profile | TP/positive | FP/negative | Recall | FPR | AUC | AP | Development gate |
|---|---|---|---|---|---|---|---|
| brand1 | 21/30 | 13/168 | 70.00% | 7.74% | 0.873 | 0.573 | pass |
| brand2 | 9/16 | 2/33 | 56.25% | 6.06% | 0.775 | 0.669 | fail recall |
| brand3 | 6/9 | 7/91 | 66.67% | 7.69% | 0.943 | 0.473 | fail recall |

v12 primary recall 60/50/55.56%; v13 brand2 62.50% and brand3 77.78%, with brand1 not evaluated. Separate development drafts #38/#39; no model promotion based on outer results. v13 brand2 standalone 75% is post-hoc, not selected. At least 12/16 brand2 positives needed at this sample size. Independent compatible EVs and dated outcomes remain necessary.

INL four-VIN capacity test passed aggregate criterion, but Mercedes error 5.252 Ah vs 3.700 persistence; three other VINs improved. Forecast range tested 216–406 days; originally planned eight new VINs not attained. OOF empirical interval not a guaranteed conformal interval. NASA/CALCE laboratory cells, INL pack capacity, BMW voltage and NC2023 anomaly labels are separate targets.

## Motor CSV arithmetic audit
[A rows](../components/motor/results/models/A_model_comparison.csv) and [B rows](../components/motor/results/models/B_model_comparison.csv) fetched from main. Means computed from numeric test fields only after filtering the saved selected/best_tuning_baseline flags. No selection based on test values.

A: arithmetic mean of three fold F1s (not the bearing-balanced pooled F1 in the report) for vibration 0.73338452 vs 0.55239982 baseline; currents 0.60950855 vs 0.60950855; fusion 0.55040699 vs 0.55040699. Different aggregation must not overwrite the published 0.748/0.631/0.619. Selected vibration fold damage recalls 1.000/0.75625/0.625; current 1.000/0.37975/0.95593; fusion 0.99351/0/0.55625. These are fold-specific test metrics, not event recall.

B: equal mean of six per-bearing metrics:
| Bearing | Selected MAE | Baseline MAE | Selected RMSE | Baseline RMSE |
|---|---:|---:|---:|---:|
| Bearing1_1 | 0.038741 | 0.038741 | 0.077875 | 0.077875 |
| Bearing1_2 | 0.064333 | 0.048009 | 0.108594 | 0.101427 |
| Bearing2_1 | 0.045429 | 0.045429 | 0.086437 | 0.086437 |
| Bearing2_2 | 0.055209 | 0.036440 | 0.098827 | 0.061930 |
| Bearing3_1 | 0.043680 | 0.043680 | 0.100991 | 0.100991 |
| Bearing3_2 | 0.036555 | 0.031838 | 0.069077 | 0.072084 |
| Mean | 0.047325 | 0.040690 | 0.090300 | 0.083457 |

RMSE is mean of per-bearing RMSE, not pooled RMSE. Original procedure selected three persistence, one Ridge and two Random Forest folds; calling its result purely ML would be inaccurate. Best tuning-selected ML mean MAE 0.04830878; baseline lower.

## Metric completion decisions
- Available primary comparisons: 10/10 executed research tasks; no single fleet accuracy. Positive scoped results and negative comparisons are distinct.
- INL, Inverter and Thermal uncertainty results above are directly reported. Motor B RMSE is recalculated; full row-level interval/coverage recomputation not performed.
- Charging B has calibration, event-code precision/recall, counts, budget and lead time; physical onset and fault attribution unavailable. Other residual/condition tasks cannot establish physical fault false-alarm rates without suitable labels.
- NASA/CALCE summary paths attempted returned 404; original battery README supplies horizon MAEs but not complete uncertainty tables. Large archives remain external. Retrieve actual tables before computing additional metrics, do not replace with assumptions.
- M03 remains a documented metric audit with explicit gaps. M04/M05 must retain gates, recover applicable missing metric tables and use suitable independent data. Negative comparisons alone do not require tuning on the existing held-out tests.

## Source records
[Battery initial](../components/battery/README_EVIDENCE.md), [BMW report](../components/battery/README_RU.md), [INL report](../components/battery/evidence/research_report_ru.md), [v11](../components/battery/ev_validation/reports/experiments/20261105_feature_augmentation_v11/REPORT.md), [Motor](../components/motor/README_RU.md), [Inverter report](../components/inverter/evidence/research_report_ru.md), [Thermal report](../components/thermal/evidence/research_report_ru.md), [Charging report](../components/charging/evidence/research_report_ru.md), [Charging A metric implementation](../components/charging/scripts/run_monitoring.py). Reported rounded values are retained rather than pretending to reproduce unrounded source aggregates.

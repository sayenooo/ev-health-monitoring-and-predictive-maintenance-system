# P0.8 auxiliary Autosun measured-prefix study — protocol, 11 December 2026

This is a distinct retrospective binary-label classification question, not the original prospective Charging B technical-termination target. The provider label mixes engineer-reported battery faults and temperature-triggered disconnection; exact incident and receipt times are unavailable. A prefix may already contain consequences of the labeled condition. No assertion of lead time, future event prediction, true prevalence, or independent physical network.

Use publisher-pinned full workbook and README, verify SHA-256/CRC, reproduce 1,556,000 rows, 31,449 source transactions and 24,914 strict clean-clock constant-label transactions. Prespecified strict eligibility at 5/10/15 minutes matches prior audit: 20,455/19,470/18,481 prefixes (1,164/859/699 positives). No exact-duplicate collapse in this primary study. Retrospective eligibility requires observation through landmark and full-session clean clocks; this can create selection bias. Do not treat source sample clock as actual receipt. No future sample, session duration/total energy, label, owner code, transaction ID, or end-of-session variable as model input.

On identical eligible rows at each landmark compare training prevalence, fixed standardized logistic regression (C=1, lbfgs, max_iter=1000) on the first available four-signal snapshot, and fixed logistic regression on the four-signal prefix first/last/mean/population SD/delta (20 features), source-native values. Three minimum points and <=120 s start/gap/staleness, no imputation. Five owner-code-disjoint folds, assigned by deterministic SHA-256 sort and round robin; train-only scaling and fit, fixed 0.5 threshold, no tuning. Owner codes are not verified physical station/network IDs. Report every fold, source counts, Brier, within-fold AUC/AP (undefined if only one class), confusion, recall/FPR, weighted Brier and relative Brier skill versus prevalence and first snapshot. No cross-fold pooling of ranks. No test-driven feature/model choice. All outcomes retained. Synthetic future perturbation, stale/gap and insufficient-sample guards executed before download.

The question is whether measured prefix summaries carry additional information about the released retrospective label relative to the first snapshot. Even positive results do not close P0.8 or P0.9, do not validate the original target, and do not replace existing Charging B models. No raw data, identifiers or row-level predictions published. This experiment is auxiliary; any genuinely compatible event-labeled dataset remains the priority.

## Executed result

[Run 48808866410](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/actions/runs/48808866410), job 150066555710, exact source head `0ebf7c017478ba66db37627d2e4fb3acfa237be8`: PASS. [Complete aggregate receipt](../reports/p08_autosun_measured_prefix_label_20261211.json). Source row, strict session and landmark counts exactly match prior census. 25 source owner codes in strict cohort; all five test folds have both labels at each landmark. Thirty logistic fits and 15 prevalence baseline fold evaluations. Test row and positive counts reconcile to each eligible cohort; no raw rows or per-session scores retained.

| Landmark | Variant | Weighted Brier | Mean within-fold ROC-AUC | Mean within-fold AP | Recall at .5 | FPR at .5 |
|---|---|---:|---:|---:|---:|---:|
| 5 | prevalence | 0.054936 | 0.500000 | 0.063526 | 0.000% | 0.000% |
| 5 | first_snapshot | 0.042683 | 0.802476 | 0.471637 | 26.375% | 0.295% |
| 5 | measured_prefix | 0.040961 | 0.829546 | 0.521431 | 28.179% | 0.192% |
| 10 | prevalence | 0.042891 | 0.500000 | 0.049519 | 0.000% | 0.000% |
| 10 | first_snapshot | 0.032114 | 0.812661 | 0.483259 | 28.638% | 0.134% |
| 10 | measured_prefix | 0.029088 | 0.833796 | 0.545441 | 35.623% | 0.038% |
| 15 | prevalence | 0.036903 | 0.500000 | 0.042592 | 0.000% | 0.000% |
| 15 | first_snapshot | 0.026806 | 0.821222 | 0.504391 | 30.758% | 0.107% |
| 15 | measured_prefix | 0.023249 | 0.841256 | 0.572487 | 40.629% | 0.022% |

Measured prefix improves weighted Brier versus first snapshot by 4.034%, 9.423%, 13.269% at 5/10/15 minutes respectively; relative to prevalence by 25.438%, 32.182%, 36.998%. The 5-minute incremental improvement falls below 5%. Recall at fixed 0.5 remains below 70% at every landmark. Different eligible populations prevent interpreting across-landmark metric changes as a paired temporal improvement. Provider owner codes are not verified physical IDs; source label combines conditions without event onset, and measured prefix may contain consequences of a fault. Full-session retrospective eligibility and source selection can bias results. No prospective technical termination, receipt clocks, independent network evidence or model promotion. P0.8/P0.9 remain PARTIAL. Research CI 48808866227 PASS, PR #230 merged at 8893f2e.

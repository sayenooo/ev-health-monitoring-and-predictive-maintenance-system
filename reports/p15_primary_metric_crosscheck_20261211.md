# P1.5 — primary metric crosscheck, 11 December 2026

Scope: retained component report comparison and selected metric-table arithmetic, not raw prediction rescoring, model fitting, or field acceptance. All ten headline task rows were checked against the cited original component evidence; the original historical results are preserved. Source Git blob IDs identify the exact retrieved versions.

| Task | Checked result | Interpretation |
|---|---|---|
| Battery A | BMW MAE 1.4195573639 vs electrical Ridge 1.1426990397 V; v11 recall 70/56.25/66.67%; v14 63.33/62.50/66.67% | Historical v11 separate from v14 development; all v14 recall gates fail; no promotion |
| Battery B | NASA +1 pooled MAE 0.4686948397 vs persistence 0.5659637627 pp, equal to drift; INL 2.304 vs 4.200 Ah | Different domains; INL scoped four-VIN result |
| Motor A | Bearing-balanced macro F1 vibration 0.7478788593, current 0.6309721693, fusion 0.6190383788 | Laboratory condition classification, not EV failure |
| Motor B | Mean of six selected bearing MAEs 0.0473246040 vs baseline 0.0406895469; mean RMSE 0.0903003210 vs 0.0834573216 | Worse than baseline; not RUL |
| Inverter A | Vce MAE 0.1240 vs 0.1265 V; coverage 80.9% | Below 5% usefulness gate |
| Inverter B | Vce MAE 0.1234 vs 0.1234 V; coverage 89.7% | Persistence; no ML gain |
| Thermal A | 10 s MAE 0.286 vs 0.292 C; coverage 89.3% | Below 5% gate |
| Thermal B | +30/+60/+120 s MAE 0.366/0.454/0.602 vs 0.442/0.614/0.914 C; original reported gains 17.2/25.9/34.1% | Conditional on evaluable outcomes; no confirmed cooling-fault prediction |
| Charging A | 0.1083 vs 0.1100 A | Below 5% gate |
| Charging B | Brier 0.08010 vs 0.09096; 11.94% reduction from rounded values; precision 51.1%, recall 42.3% | Technical end code on known posts; not physical component failure |

## Independently recalculated from retained tables

NASA weighted by test sample count, four held-out cell rows per horizon:

| Horizon | n | Model MAE (pp) | Persistence | Drift | Coverage |
|---|---:|---:|---:|---:|---:|
| 1 | 612 | 0.4686948397 | 0.5659637627 | 0.4686948397 | 0.8774509804 |
| 5 | 596 | 1.2591575681 | 1.5615128769 | 1.1435900019 | 0.8020134228 |
| 10 | 576 | 1.6464475145 | 2.2872252846 | 1.5662516042 | 0.8020833333 |

Motor B used only saved selected and best_tuning_baseline flags; six rows each, equal bearing weights, no reselection. Motor A values are read from the ALL rows of the saved regime table, not recomputed from confusion matrices. Battery v14 recall/FPR recomputed from documented TP/FN/FP/TN: 19/11/13/155, 10/6/2/31, 6/3/8/83. Exact recall 63.3333/62.5/66.6667%; FPR 7.7381/6.0606/8.7912%. AUC/AP are retained reported values, not recomputed. Charging B rounded-score relative reduction 11.9393139842%. Rounded Thermal relative differences need not exactly reproduce percentages computed from unrounded source results.

## Source identities

| Source | Git blob |
|---|---|
| [BMW summary](../components/battery/results/monitoring_summary.json) | fb7ebe766d0c5fc2e2a58e18f63cc338effe30b0 |
| [BMW report](../components/battery/README_RU.md) | f53f717a610d038a6b425f45b4beec23327fd475 |
| [INL report](../components/battery/evidence/research_report_ru.md) | b7c1b8b035819a4ecb3e5065ef84c590ffabfa3c |
| [NASA cell metrics](../components/battery/results/nasa_unseen_cells/heldout_cell_metrics.csv) | ffadf191a723e3775109b1c2a405dde90feedc9a |
| [NASA horizon summary](../components/battery/results/nasa_unseen_cells/summary_by_horizon.csv) | 97024a4f50ee3648de94cdbe608e19893b9971db |
| [Battery v11](../components/battery/ev_validation/reports/experiments/20261105_feature_augmentation_v11/REPORT.md) | 7dda463c743726559a1a1e8c9376b110e8aa30d5 |
| [Battery v14 documented artifact](f07_local_original_source_evidence_20261210/README.md) | 936a49e05254f95d93f13f486da6c8404e8d835d |
| [Motor report](../components/motor/README_RU.md) | b88e8dfa220486aaf76ca26f0330dfd0ca411585 |
| [Motor A regimes](../components/motor/results/models/A_by_regime.csv) | 15765a54abd52754fb2cc0db33dff31e6bd710ae |
| [Motor B comparison](../components/motor/results/models/B_model_comparison.csv) | 83915758eacc9257dfee68872f82fc6a7a9962e9 |
| [Inverter report](../components/inverter/evidence/research_report_ru.md) | 607221df233e07f2ff35d418d70165a5e80875f3 |
| [Thermal report](../components/thermal/evidence/research_report_ru.md) | 02d597540571dcc9608fa197adc14bc7cf4b141f |
| [Charging report](../components/charging/evidence/research_report_ru.md) | 62a78b473c48ea69c5d273d1a611e91d59d93490 |

Result: 10/10 headline comparisons reconciled at retained-report scope. Not an exhaustive all-metric recomputation; raw prediction-level scoring and independent cohort acceptance remain open. PPTX binary has not been audited in this increment. No original model, data, threshold, or scientific acceptance flag changed.

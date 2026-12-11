# CORA/Paderborn bridge and exploratory CORA classifiers — 11 December 2026

Actual hosted runs: [bridge 48806389741](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/actions/runs/48806389741), job 150057788410, revision ae0311bff3c5566a44e6a491d2d8b4659cada1a6; [classifier 48806433716](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/actions/runs/48806433716), job 150057946483, revision 4704b65202f2b853c66a42e5589531756a0e862f. Both experimental and research integrity checks passed; #225/#226 merged. Aggregate receipts preserve actual outputs.

Bridge: 952 retained Paderborn records, 12 bearings (six per state), four regimes, and 40 CORA Vx signals (five repeats per state at each of four setpoints). Bearing-balanced Paderborn crest factor and Pearson kurtosis both decrease in all four regimes. CORA crest factor increases in all four; kurtosis increases in three, decreases in one. No regime pairing, cross-source calibrated units or matched windows, no direct transfer score. Feature-direction reversal is descriptive and does not prove a universal source effect.

Classifier: secondary exploratory same-bench leave-one-frequency-out evaluation, after earlier feature exploration. Four held-out setpoints, train-only scaling and fixed logistic configuration. Mean across folds:

| Cohort | Model | Macro-F1 | Balanced accuracy | AUC |
|---|---|---:|---:|---:|
| complete_case | majority | 0.3269 | 0.5000 | 0.5000 |
| complete_case | crest | 0.5156 | 0.6000 | 0.7650 |
| complete_case | vibration | 0.5845 | 0.6750 | 0.6975 |
| complete_case | fusion | 0.6708 | 0.7188 | 0.6850 |
| complete_case | fusion_frequency | 0.6451 | 0.6938 | 0.6850 |
| complete_case | fusion_frequency_interactions | 0.6326 | 0.6813 | 0.6475 |
| vibration_all | majority | 0.3333 | 0.5000 | 0.5000 |
| vibration_all | crest | 0.5220 | 0.6000 | 0.7800 |
| vibration_all | vibration | 0.5909 | 0.6750 | 0.7100 |

Complete-case fusion has largest mean F1 among these variants (0.6708); fold F1 at 5/15/50/60: 0.3333/0.8000/1.0000/0.5500. Vibration-only all-record sensitivity includes 40 repeats; no missing current imputation. Crest-only has higher mean AUC than fusion on complete cases; neither result establishes a selected or promoted model. All folds and predictions are retained. These are repeats on one bench, not independent physical motors; no confirmed in-service EV, new acceptance or Motor B longitudinal forecast.

[Bridge aggregate](../reports/p05_cora_paderborn_bridge_20261211.json) · [Classifier aggregate](../reports/p05_cora_grouped_classifier_20261211.json). P0.5 remains WAITING_ACCESS; original Motor A/B and acceptance thresholds unchanged.

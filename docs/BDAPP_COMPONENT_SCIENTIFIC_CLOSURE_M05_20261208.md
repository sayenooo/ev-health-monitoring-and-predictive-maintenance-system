# M05 — Component scientific closure: retained evidence and remaining gates
8 December 2026; reviewed main dfb2c153b9a819d7ce7bcb232258089700b54582. M04 PR #48 passed research CI (47965901976) and merged. This increment closes specific metric-evidence gaps, not independent physical-EV acceptance. All earlier negative comparisons are preserved.

## Recovered Battery uncertainty tables (follow-up to M03)

The M03 attempts to read summary.json returned 404 because the actual retained outputs are CSV. The directory listing and exact tables were read at the reviewed main SHA.

| Source / horizon | Pooled selected MAE | Pooled persistence MAE | Pooled drift MAE | Selected pooled coverage | Mean cell interval width |
|---|---:|---:|---:|---:|---:|
| NASA +1 cycle, 612 forecasts | 0.468695 pp | 0.565964 pp | 0.468695 pp | 87.75% | 1.99685 pp |
| NASA +5 cycles, 596 forecasts | 1.259158 pp | 1.561513 pp | 1.143590 pp | 80.20% | 5.11973 pp |
| NASA +10 cycles, 576 forecasts | 1.646448 pp | 2.287225 pp | 1.566252 pp | 80.21% | 6.62179 pp |

[Summary](../components/battery/results/nasa_unseen_cells/summary_by_horizon.csv) and [held-out cell table](../components/battery/results/nasa_unseen_cells/heldout_cell_metrics.csv). Recomputed weighted MAE and coverage, and equal-cell width from four held-out cells for each horizon. Coverage is below nominal 90% on all horizons. Cell B0006 is particularly weak: 46.20% at +5 and 43.79% at +10. Do not substitute a better outer-test procedure; retain original tuning-selected comparison. RMSE is not present in these tables.

[CALCE external policy table](../components/battery/results/calce_external/external_policy_summary.csv): six laboratory cells, source-fixed pooled coverage 91.08/91.90/91.80% and widths 2.516/6.353/8.610 pp at +1/+5/+10. Bias-and-radius coverage 93.14/93.34/93.25% but widths 8.162/11.681/13.283 pp. These are separate lab external checks, not field pack validation; do not treat increased width as unqualified improvement.

[NASA threshold comparisons](../components/battery/results/nasa_thresholds/threshold_comparison.csv): at 80% SOH, +10 cycles, selected policy TP29/FP5/FN11/TN292, precision 85.29%, recall 72.5%; at +5 cycles selected recall 40%. Counts concern forecast origins rather than independent failure events. Threshold crossings are laboratory capacity indicators, not a diagnosed physical EV defect. No new policy selection.

BMW: [trip metrics](../components/battery/results/monitoring_by_trip.csv), [summary](../components/battery/results/monitoring_summary.json), [regimes](../components/battery/results/monitoring_by_regime.csv). Recomputed pooled RMSE 1.872170 V from trip RMSE and window counts; 547 windows, coverage 93.42%, width 5.79243 V. TripA18 coverage 77.01% with 4 of 6 notices; fast/urban/stationary MAE 1.9453/1.0756/1.6727 V. Six notices over 1.51944 hours (3.9488/h) are notification burden, not fault FPR. M04 independent fault validation remains open.

## Motor A — condition classification

[Regime table](../components/motor/results/models/A_by_regime.csv), [decision summary](../components/motor/results/models/decision_summary.json), [vibration matrix](../components/motor/results/models/A_vibration_bearing_balanced_confusion.csv), [current matrix](../components/motor/results/models/A_currents_bearing_balanced_confusion.csv), [fusion matrix](../components/motor/results/models/A_fusion_bearing_balanced_confusion.csv).

| Branch | Bearing-balanced macro F1 | Damage recall | Notifications (952 examples per branch) |
|---|---:|---:|---:|
| Currents | 0.630972 | 77.86% | 141 |
| Vibration | 0.747879 | 79.38% | 102 |
| Fusion | 0.619038 | 51.66% | 80 |

Vibration regime macro F1 spans 0.69147–0.83307. Current spans 0.60124–0.67714; fusion 0.58042–0.65210. Confusion matrices are weighted by physical bearing (fractional masses), not integer record counts. Notifications are laboratory decisions; without timed physical-EV faults they do not establish road-event warning burden or lead time.

Motor B [execution summary](../components/motor/results/models/motor_execution_summary.json): 7,315 forecast rows, mean bearing MAE 0.04732460 versus baseline 0.04068955, mean bearing interval coverage 81.82%, mean interval width 0.160761 in log1p RMS units. M03 mean bearing RMSE 0.09030032 versus 0.08345732. The selected procedure loses; runtime retains persistence. No justified traction-motor RUL target.

## Other component scientific decisions

| Task | Closed research scope | Remaining scientific criterion |
|---|---|---|
| Inverter A | Current Vce conditional estimate on four IGBT devices, held-device MAE, interval width/coverage, regime and notice counts; 1.9% gain below 5% | Full inverter measurement and labels; extract numeric RMSE from original package; device5 exceeds notice budget |
| Inverter B | Future Vce 48–72s actual horizon; persistence selected; coverage 89.7%, width 0.8750 V; regime errors retained | Measured whole-unit degradation or time-to-event; independent unit holdout and calibration |
| Thermal A | 10s conditional expectation, 2.1% gain below 5%, 89.3% coverage | Cooling-fault labels, actuator/flow signals, original RMSE/width tables |
| Thermal B | 30/60/120s temperature MAE gain 17.2/25.9/34.1%; coverage 89.1/89.3/91.9% | Cross-family EVs, threshold crossing with verified threshold, original RMSE/width tables |
| Charging A | Controlled current response 1.54% gain below 5% | Original numeric uncertainty, regime and episode tables; verified field labels and EV/EVSE boundary |
| Charging B | Brier improvement 11.94%, calibrated technical-code target, chronological held-out period; 14,785 notices, precision 51.05%, recall 42.28%, median 1.5 min to recorded session end | Unseen stations, physical EV identity, actual defect onset and measured reporting delay; no live validation |

Sources: [Inverter original report](../components/inverter/evidence/research_report_ru.md), [Thermal original report](../components/thermal/evidence/research_report_ru.md), [Charging original report](../components/charging/evidence/research_report_ru.md). Their component directories contain scripts and source manifests, not the full original numeric output directories. M05 does not infer missing values from code. External original packages are still needed to recover remaining numbers and re-run original scoring. No physical-fault labels were invented.

## Reproducible table-level verification
New standard-library script [audit_component_metric_tables.py](../scripts/audit_component_metric_tables.py) reads eight tracked metric files, checks grouped counts and aggregate consistency, recalculates BMW pooled RMSE, NASA weighted MAE/coverage and cell-mean width, Motor regime totals and selected/baseline RMSE/MAE, emits source SHA-256 digests. Digests describe the inputs read; they do not independently authenticate original archives. Tests check the committed inputs and rejection of a changed BMW aggregate. Run:

```bash
python scripts/audit_component_metric_tables.py
python -m pytest -q tests/test_component_metric_tables.py
```

New script/tests are pending CI at authoring; JavaScript arithmetic readback of BMW RMSE and NASA aggregates already reproduced the values reported above. No inference, training, archive replay, threshold change or independent EV validation performed.

## Disposition
M05 metric recovery and scientific boundary reconciliation completed for the retained tables; complete scientific closure remains blocked by the source and label gaps above. G5/G6 engineering acceptance is still PASS_SCOPED for the declared Linux archive scenario. No global flags changed. Continue M06 on the original canonical receipt and scenario evidence without claiming broader scientific readiness.

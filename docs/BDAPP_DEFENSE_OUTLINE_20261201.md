# HealthCar BDAPP — proposed defense presentation (English)

Research prototype, updated 6 December 2026 after PR #43/#44 were merged into main. The existing 10-slide structure is retained as a proposed outline. Course presentation duration and rubric remain unconfirmed.

| Slide | Core message | Evidence / visual |
|---|---|---|
| 1. HealthCar | EV health monitoring and predictive maintenance | Five domains; BDAPP project |
| 2. Research problem | Different components, sensors and clocks require task-specific validation | Five domains × A/B |
| 3. Data and evaluation | Source-separated physical groups; no fictitious single vehicle | Dataset/domain table |
| 4. System architecture | Source-to-model archive execution and evidence dashboard | Original archives → source adapters → 18 isolated streams → companion workflows → consolidated report; hash-checked source summary → dashboard |
| 5. Monitoring results | Retain both useful and negative outcomes | BMW MAE 1.420 vs 1.143 V; Paderborn macro F1 0.748/0.631/0.619; inverter/thermal/charging A below 5% improvement |
| 6. Predictive results | Forecast specific measurable targets | Thermal MAE reductions 17.2/25.9/34.1%; INL 2.304 vs 4.200 Ah; Charging Brier 0.08010 vs 0.09096; Motor negative |
| 7. Battery development | Model selection cannot use final test as a tuning set | v13 brand2 recall 62.50%, brand3 77.78%; known development EVs only |
| 8. Demonstration | Inspect verified archive totals, unavailable states and original recommendations | 18 source streams; 10,957 records; 10,729 available; 228 unavailable; 80 review flags; 4 notifications |
| 9. System verification | Full recovery reproduces the declared source and companion results | NASA/Charging fault tests; 430.12 s clean recovery; 931 local pytest passes; successful post-merge Python 3.11/3.12 CI; Chromium archive summary and mobile 390/320 checks |
| 10. Conclusion | G5/G6 engineering complete for the declared Linux research scenario | Independent compatible EV fault validation, broader coverage and field warning calibration remain open |

## Proposed three-minute demonstration

The duration below is a rehearsal allocation. Confirm the course limit before final slide export.

1. Open the [offline dashboard](../demo/bdapp/index.html). Spend about 40 seconds on the verified archive section. Point out the 18 separate source streams, 10,957 records and 228 unavailable results.
2. Spend about 40 seconds on the task table. Explain one unavailable reason and follow the source report link to its model, clock, horizon and original recommendation.
3. Spend about 40 seconds comparing the BMW baseline result and Thermal forecasts using the component filters. Keep their units and evaluation domains explicit.
4. Spend about 40 seconds on the warning demonstration. Explain that its contiguous grouping rule is illustrative. Distinguish the four original archive notifications from demonstrated episode transitions.
5. Use the final 20 seconds to show the full recovery and browser evidence links.

## Speaker notes for updated engineering slides

**Slide 4.** “The system runs the declared archive inputs through component-specific adapters. Every source retains its own identity and clock. NASA battery-cell forecasting and charging-session risk are evaluated through their own companion workflows. The consolidated report records the results, and the dashboard displays a verified summary.”

**Slide 8.** “This section summarizes 10,957 results from 18 source streams. There are 228 unavailable results, with their reasons shown explicitly. The 80 review flags and four notifications are the original recorded decisions. The table lets us inspect the individual sources and tasks.”

**Slide 9.** “We tested failures at different stages, including corrupt NASA input and a missing Charging archive. The failed runs stopped before publishing a final report. A complete clean recovery took about seven minutes and ten seconds and reproduced the earlier results. Hosted tests passed on both Python versions, and Chromium checks covered desktop and mobile viewport layouts.”

**Slide 10.** “We completed the engineering checklist for the declared Linux research scenario. The scientific results remain task-specific. Independent evaluation on compatible EV fault data and calibration of field warnings are the next research steps.”

Evidence is available in the [updated research report](BDAPP_FINAL_RESEARCH_REPORT_20261201.md), [G5/G6 acceptance review](../reports/g5_source_scenario_20261204/acceptance_review.md), [full recovery](../reports/g5_source_scenario_20261204/full_companion_fault_recovery.json) and [browser acceptance](../reports/g5_source_scenario_20261204/archive_dashboard_browser.json).

The existing PowerPoint deck requires synchronization with this outline before submission. Course rubric, final presentation duration and authorship/title-page details remain to be confirmed.

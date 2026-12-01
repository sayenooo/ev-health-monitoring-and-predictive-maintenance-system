# HealthCar BDAPP — proposed defense presentation (English)

Research prototype, RC1. Suggested 10-slide narrative; adjust to the course presentation time and rubric before submission.

| Slide | Core message | Evidence / visual |
|---|---|---|
| 1. HealthCar | EV health monitoring and predictive maintenance | Five domains; BDAPP project |
| 2. Research problem | Different components, sensors and clocks require task-specific validation | Five domains × A/B |
| 3. Data and evaluation | Source-separated physical groups; no fictitious single vehicle | Dataset/domain table |
| 4. System architecture | Validated saved-result replay to auditable dashboard | Source → adapter → replay → warning → verified export → dashboard |
| 5. Monitoring results | Retain both useful and negative outcomes | BMW MAE 1.420 vs 1.143 V; Paderborn macro F1 0.748/0.631/0.619; inverter/thermal/charging A below 5% improvement |
| 6. Predictive results | Forecast specific measurable targets | Thermal MAE reductions 17.2/25.9/34.1%; INL 2.304 vs 4.200 Ah; Charging Brier 0.08010 vs 0.09096; Motor negative |
| 7. Battery development | Model selection cannot use final test as a tuning set | v13 brand2 recall 62.50%, brand3 77.78%; known development EVs only |
| 8. Demonstration | Filter, inspect original samples and synthetic warning lifecycle | 15 original records, 11 available, 4 unavailable, 2 review flags; no actual episodes inferred |
| 9. System verification | Reproducible and browser-tested within a bounded scope | 868 pytest passes per Python version on a3991a6; 91 logic checks; five Chromium groups; 50k synthetic records in 2.0912 s |
| 10. Conclusion | Working offline research prototype, not physical fault certification | G5 reattestation, independent EV validation, full inference and field warning calibration open |

## Demo (three minutes)

Use the [offline dashboard](../demo/bdapp/index.html) and [demo guide](../demo/bdapp/README.md). Show the negative BMW/Motor comparisons as well as thermal results. Show NASA origin and forecast as distinct values, then unavailable data. Run the explicitly synthetic warning example; finish with the verified Python report. Do not describe a saved replay as real-time sensor inference.

Primary sources: [academic report draft](BDAPP_FINAL_RESEARCH_REPORT_20261201.md), [Master Plan closure](BDAPP_MASTER_PLAN_CLOSURE_20261201.md), [RC1 evidence](BDAPP_RELEASE_CANDIDATE_20261201.md), [component milestones](COMPONENT_MILESTONES.md). The final submitted presentation must be checked against the actual rubric and include confirmed authorship details.

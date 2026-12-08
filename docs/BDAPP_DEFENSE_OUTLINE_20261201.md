# HealthCar BDAPP — final defense candidate (English)

8 December 2026. Ten slides, updated after M07 report and M08 dashboard were merged. Presentation is a candidate, not instructor-approved. Suggested demo duration 90 seconds; confirm total course duration and rubric. The locally generated PowerPoint is delivered separately; the existing tracked RC1 binary is retained as a historical file, not the new presentation.

| Slide | Core message | Evidence / visual |
|---|---|---|
| 1. HealthCar | Five domains, ten research tasks, 18 archive streams | EV health monitoring and predictive maintenance; research prototype |
| 2. Research objectives | Five domains × A/B | Present-condition estimates versus defined future indicators; no universal health score |
| 3. Data and evaluation | Physical group or chronological splits | BMW/NASA/CALCE/INL/NC2023, Paderborn/PRONOSTIA, laboratory IGBT, four CUPRA Born, charging sessions |
| 4. Architecture | Original archives → source adapters → isolated streams → common result → report/dashboard | NASA and Charging companion workflows separately; no single vehicle |
| 5. Monitoring | BMW 1.420 vs electrical Ridge 1.143 V; Motor F1 vibration 0.748/current 0.631/fusion 0.619 | Inverter 0.1240 vs 0.1265 V; Thermal 0.286 vs 0.292 °C; Charging 0.1083 vs 0.1100 A, all below 5% usefulness criterion |
| 6. Prediction | Thermal +30/60/120 s MAE 0.366/0.454/0.602 vs 0.442/0.614/0.914 °C | INL 2.304 vs 4.200 Ah (four VINs); Charging Brier 0.08010 vs 0.09096; Motor, Inverter, NASA baseline findings |
| 7. Battery development | Brand2 primary 62.50% recall; Brand3 77.78%; 70% target | 10/16 and 7/9 positive vehicles; no promotion of post-hoc Brand2 75%; no external test |
| 8. Demonstration | 18 streams, 10,957 results, 228 unavailable, 80 review flags and four original notices | Offline dashboard, 90-second guided route; synthetic lifecycle labeled |
| 9. Reproducibility | 18 matching streams, 433.47 s combined offline replay, 430.12 s clean recovery | Fail-closed publication; matching companion hashes; historical Chromium, mobile 390/320 px, and CI |
| 10. Conclusion | G5/G6 engineering PASS_SCOPED | Independent EV validation, Brand2, wider sessions, field calibration and legacy _009 reattestation remain open |

## Suggested 90-second demo

See [M08 demo guide](../demo/bdapp/README.md). Download the raw HTML and open locally before presenting.

- 0–15 s: Overview and key findings. Different metrics; do not combine them.
- 15–30 s: Archive evidence and companion counts; source identities remain separate.
- 30–50 s: Components → Thermal → Prediction. Three horizon errors and baseline.
- 50–65 s: Reset filters, model output explorer, BMW unavailable warmup then actual estimate.
- 65–80 s: Warnings; step through synthetic lifecycle. Not a physical incident.
- 80–90 s: Limitations and scoped engineering acceptance.

## English speaker notes

**Slide 1.** Hello everyone. Today I will present HealthCar, an EV health monitoring and predictive maintenance research prototype. We study five component domains using ten monitoring and prediction tasks. Our objective is to compare task-specific models with credible baselines and integrate their evidence without pretending unrelated datasets describe a single vehicle.

**Slide 2.** EV subsystems behave differently and operate on different time scales. For each domain, branch A estimates a current condition or expected response, while branch B forecasts a specific future indicator or event. We intentionally avoid a single vehicle health score, because the evidence does not establish one common physical asset or one validated fault target.

**Slide 3.** The evaluation unit depends on the source. Battery uses whole trips, laboratory cells and reference-capacity vehicle identifiers; motor and inverter use physical held-out laboratory groups. Thermal uses four CUPRA Born vehicles, and Charging B uses chronological test sessions from stations seen during training. The NC2023 vehicles are already-exposed development subjects. This prevents us from calling repeat analysis an independent external test.

**Slide 4.** The architecture begins with pinned research packages. Component-specific adapters preserve asset identity, measurement clocks, quality and target semantics. Frozen models or supported baselines produce isolated streams using a common output contract. NASA SOH and charging-session risk have separate companion workflows. A consolidated report and offline dashboard expose provenance and original review decisions. Missing data is represented explicitly rather than converted to zero risk.

**Slide 5.** For monitoring, the BMW voltage candidate loses to electrical Ridge, so the integrated replay uses the stronger baseline. Vibration features achieve the best Paderborn macro F1, about 0.748. Inverter, thermal and controlled charging monitoring show small improvements, but they do not reach the predefined five-percent useful-improvement gate. These negative comparisons are part of the research, not results to hide.

**Slide 6.** Prediction is where some of the strongest results appear. Thermal forecast error decreases by 17.2, 25.9 and 34.1 percent at thirty, sixty and one hundred twenty seconds. INL capacity prediction reduces MAE from 4.2 to 2.304 ampere-hours on four VINs. Charging B reduces Brier score by 11.94 percent for recorded technical termination codes, not physical failure. Motor and inverter retain simple baselines; NASA matches drift at one cycle and loses to drift at longer horizons.

**Slide 7.** The latest battery transient-feature study reaches 62.5 percent recall for Brand 2 and 77.78 percent for Brand 3. Brand 2 fails the fixed 70 percent requirement. A different candidate reaches 75 percent retrospectively, but selecting it after observing outer results would be test-set tuning. Therefore we retain the primary result and require a compatible independent EV cohort before claiming external fault validation.

**Slide 8.** Now I will open the offline dashboard. First I will show the archive totals: eighteen streams, 10,957 results and 228 unavailable entries. Then I will select Thermal Prediction to compare the three horizons. In the model-output explorer I will show a warmup example and the next available BMW estimate. Finally, I will demonstrate the synthetic warning lifecycle. That last sequence illustrates engineering behavior; it is not a real vehicle failure. The separate NASA and Charging companion counts are not pooled into the archive total.

**Slide 9.** The declared Linux archive scenario has matching results across all eighteen streams. A combined offline run took about seven minutes and thirteen seconds, and a complete recovery took about seven minutes and ten seconds. We injected corrupted NASA input, a missing Charging archive, invalid input and timeouts. The system blocked the final report and clean recovery reproduced the expected hashes. Research and browser CI also passed on the recorded revisions. This is evidence of offline engineering reproducibility, not live vehicle latency.

**Slide 10.** To conclude, HealthCar contributes a transparent five-domain research workflow, ten executed experiments, a common result contract, deterministic replay and an offline evidence dashboard. G5 and G6 engineering acceptance are complete for the declared Linux archive scenario, not globally. Our next scientific step is independent compatible EV fault validation and field warning calibration. Thank you for your attention.

## Evidence and submission boundaries

[Final report](BDAPP_FINAL_RESEARCH_REPORT_20261201.md) · [G5/G6 acceptance](../reports/g5_source_scenario_20261204/acceptance_review.md) · [M06 receipt review](BDAPP_FINAL_SYSTEM_ACCEPTANCE_M06_20261208.md) · [M08 browser CI](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/actions/runs/47968777038) · [M08 research CI](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/actions/runs/47968777099).

The newly authored deck uses a neutral light/blue visual system, 16:9, ten slides, editable thermal chart and matching speaker notes. All ten slides were rendered and a local overflow check passed. The old repository PPTX cannot be edited using the available UTF-8 connector; it is explicitly historical, and the new binary is delivered in chat. No new model training or full scientific acceptance is claimed.

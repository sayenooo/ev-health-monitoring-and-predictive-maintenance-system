# HealthCar BDAPP defense · 10 minutes

**Zhansaya Kenzhalieva · Individual project**

[PowerPoint](HealthCar_BDAPP_RC1_Defense.pptx) · [Academic report](BDAPP_FINAL_RESEARCH_REPORT_20261201.md) · [Offline dashboard](../demo/bdapp/index.html)

Attend and present in the assigned session. Video recording is prohibited. The demonstration is a live walkthrough of the local dashboard.

| Time | Slide |
|---|---|
| 00:00–00:25 | 1. HealthCar |
| 00:25–01:15 | 2. One vehicle, five different prediction problems |
| 01:15–02:10 | 3. Detect present deviations and forecast specific targets |
| 02:10–03:10 | 4. PRISMA 2020 guides review reporting |
| 03:10–04:10 | 5. Each result keeps its source and clock |
| 04:10–05:20 | 6. Every candidate faces a baseline |
| 05:20–06:30 | 7. Thermal forecasting beat persistence at all horizons |
| 06:30–07:35 | 8. From a verified run to one inspectable result |
| 07:35–08:30 | 9. What I built and what I decided |
| 08:30–09:25 | 10. What the evidence supports |
| 09:25–10:00 | 11. A reproducible prototype with measurable next steps |

## English speaker script

### 1. HealthCar · 00:00–00:25

Good afternoon. I’m Zhansaya Kenzhalieva, and HealthCar is my individual BDAPP project. I worked on a practical question: what can available sensor data tell us about the condition of an EV component, and what can it reliably predict? I’ll explain how I designed the experiments, show the results, and demonstrate how the prototype presents evidence.

### 2. One vehicle, five different prediction problems · 00:25–01:15

An EV gives us several kinds of information. A battery has a voltage and capacity history. A motor can show changes in vibration. A power transistor is observed through electrical measurements, and charging stations give us event logs. These signals arrive at different rates and describe different physical objects. They also rarely come with confirmed failure labels. If a reading deviates from an expected value, it may reflect load, measurement quality, or a change in condition. This is why I defined a measurable target for each task and kept the context attached to every result. The system needs to show what was observed and how far the evidence supports the interpretation.

### 3. Detect present deviations and forecast specific targets · 01:15–02:10

I defined two tasks per domain. Monitoring asks whether the current observation is unusual for its operating context. Prediction asks what value or event is expected at a defined future time. For example, Battery A compares observed voltage with expected voltage, while Battery B forecasts state of health from laboratory cycling. Thermal B forecasts coolant temperature over the next thirty, sixty, or one hundred and twenty seconds. My expected contribution was a consistent evaluation workflow across all five components: compare models with baselines, preserve the original source and units, then bring the results into a common interface. This gives us ten research branches without collapsing their outputs into a single score.

### 4. PRISMA 2020 guides review reporting · 02:10–03:10

I used the project’s documented sources to map three evidence settings. Public laboratory benchmarks, such as NASA battery aging, Paderborn bearing data and NASA IGBT aging, let us study measured signals under controlled conditions. TUM road data gives us operating behavior on real vehicles. A charging transaction dataset gives us session histories and reported end codes. I used three practical questions to compare sources: what is the physical unit, which target is actually observed, and can I hold out complete objects or time periods? PRISMA provides the reporting framework for identification, screening, eligibility and inclusion. This project has a targeted source survey. A full systematic review would need database queries, dated searches, deduplication and screening counts with exclusion reasons. Those records are missing from the project evidence.

### 5. Each result keeps its source and clock · 03:10–04:10

The pipeline starts with pinned archives and source-specific adapters. Each adapter checks units and timestamps, orders records within the original asset, and builds features from the information available at the time. An adapter then calls the frozen model for its task. The common output records the source, target, unit, horizon and availability. That contract allows the pipeline to validate and export everything consistently. NASA state of health and charging risk run as separate companion workflows. The dashboard displays the resulting evidence. I kept the source boundaries because a NASA cell and a road vehicle have different identities and clocks. The implementation also represents unavailable predictions explicitly. A first-window warm-up therefore appears as a missing estimate with a reason.

### 6. Every candidate faces a baseline · 04:10–05:20

The model depends on the target. For BMW voltage I compared contextual models against an electrical Ridge baseline. For motor condition I evaluated sensor branches using laboratory data, with logistic regression and random forests among the candidates. Thermal forecasts compare a random forest with persistence, meaning the last observed value. Charging B uses histogram gradient boosting against a history-based probability baseline. I used group-based holdouts for assets such as bearings, cells and IGBTs, and chronological splitting for future charging sessions. Model choice uses tuning scores. Calibration has a separate role, and final scores come from the held-out split. For continuous targets I report mean absolute error in the original units. For classification and risk I report metrics appropriate to the task, such as macro F1 and Brier score. Later, I checked time boundaries, including whether tuning origins could precede the last available NASA fitting label.

### 7. Thermal forecasting beat persistence at all horizons · 05:20–06:30

Thermal forecasting produced the clearest improvement. On the four CUPRA Born vehicles, errors were lower than persistence by seventeen point two percent at thirty seconds, twenty-five point nine percent at sixty, and thirty-four point one percent at one hundred and twenty. This checks coolant temperature forecasting on those sources. Charging reduced the Brier score from zero point zero nine zero nine six to zero point zero eight zero one zero for the probability of a technical end code at session start. INL reference-capacity prediction improved from four point two to two point three zero four ampere-hours of error on four vehicle IDs. Other tasks show where simple baselines are useful. Persistence beat the Motor B candidate, and BMW electrical Ridge beat the more complex voltage candidate. Taken together, these results guided which models to retain and where more evidence is needed.

### 8. From a verified run to one inspectable result · 06:30–07:35

I’ll open the offline dashboard. In Verified archive replay, you can see eighteen streams and ten thousand nine hundred and fifty-seven results. Two hundred and twenty-eight are unavailable and have explicit reasons. Next I’ll show Thermal Prediction and compare the three horizons with their baseline. In the model-output examples, the first BMW window is unavailable during warm-up. The next output shows an estimate with its original clock and model version. Back on the slide, the uninterrupted archive run took just under ninety-seven seconds. All eighteen source hashes matched, both NASA tables matched, and the Charging companion matched five hundred and sixty thousand three hundred and twenty-nine outputs. That timing describes the declared offline workload.

### 9. What I built and what I decided · 07:35–08:30

This is my individual BDAPP project. My work covered defining the targets and baselines, designing the separate evaluation groups, and integrating the results into one archive replay and dashboard. Two decisions show how I approached validity. I kept a persistence forecast when the Motor B candidate failed to improve on it. For Battery v14 I reserved final calibration before selection. On previously studied vehicles, all three profiles stayed below ten percent false positive rate, but recall still ranged from sixty-two point five to sixty-six point seven percent against a seventy percent gate. I kept that result as development evidence and left independent battery acceptance open.

### 10. What the evidence supports · 08:30–09:25

Three questions are important for interpreting the project. Can it predict a real EV failure today? The evidence supports specific measured targets in the evaluated sources. Confirmed field outcomes are needed before making a fault prediction claim. How did I control leakage? I preserved physical groups and chronological boundaries, worked with features available at the issue time, and checked calibration separately. One audit caught an inner NASA timing issue. Fixing it kept the selected models and held-out results unchanged. Why include cases where a learned model loses? A baseline is a meaningful engineering option. Reporting that outcome prevents the more complex model from being treated as an automatic improvement. These are rehearsal questions for the defense.

### 11. A reproducible prototype with measurable next steps · 09:25–10:00

HealthCar brings ten executed research branches into one auditable prototype. Thermal temperature forecasts and session-start charging risk showed useful improvements in their evaluated settings. The offline archive run reproduced the declared results. My next priority is independent vehicle data with dated service or fault outcomes, followed by field warning calibration and new tests for transfer. I would also complete the systematic survey with a reproducible search and screening record. Thank you.

## Live dashboard cues

Download the standalone HTML beforehand and open it locally. Use slide 8 if the browser switch fails.

| Time | Action |
|---|---|
| 06:30–06:47 | Go to **Verified archive replay**. Show the count and a missing-data reason. |
| 06:47–07:03 | Filter **Thermal → Prediction**. Point to the 120-second comparison. |
| 07:03–07:21 | Clear filters and show the first two BMW model outputs. Compare warm-up with an available estimate. |
| 07:21–07:35 | Return to slide 8. State the archive run time and hash checks. |

## Instructor feedback and survey evidence

Slide 10 contains rehearsal questions. When the exact midterm feedback is available, map each question to the relevant experiment, design decision or limitation.

[PRISMA 2020](https://www.prisma-statement.org/prisma-2020) provides a reporting framework. This presentation gives a targeted survey of the project’s documented sources. A completed systematic review requires dated queries, databases, deduplication, screening counts and full-text exclusion reasons.

[Project sources](BDAPP_FINAL_RESEARCH_REPORT_20261201.md#primary-dataset-references-as-recorded-in-project-source-passports-and-component-reports) · [Archive replay](../reports/g5_uninterrupted_pinned_runtime_20261209/README.md) · [v14 CI receipt](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/actions/runs/48498270802/artifacts/16378890800)

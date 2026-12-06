# HealthCar: EV Health Monitoring and Predictive Maintenance System
**Big Data Analysis & Prediction Project — research report draft, updated 6 December 2026**

## Abstract

Electric vehicle (EV) monitoring involves heterogeneous measurements, different physical components, and prediction targets with different time scales. HealthCar investigates five domains — battery, motor, inverter, thermal management and charging — through ten research branches: component monitoring (A) and predictive maintenance (B). Source-specific models are compared with baselines, and available outputs are normalized into a common result contract without treating unrelated laboratory devices, vehicles and charging stations as one vehicle. Promising results include a 34.1% reduction in 120-second coolant-temperature forecast MAE and improved reference-capacity prediction on four INL vehicle identifiers. Several other learned approaches did not meet their improvement criteria. The engineering prototype supports offline source-separated replay, explicit missing-data states, traceable review decisions and a browser-based evidence dashboard. The current release candidate passes hosted research checks and headless Chromium acceptance. The work establishes a reproducible, bounded research prototype rather than independently validated physical EV fault diagnosis.

## 1. Introduction and research objectives

The problem is not merely to estimate a health score but to determine which component-specific quantities can be estimated or forecast from available evidence and what decisions those estimates justify. The project studies (1) current-condition monitoring, (2) future indicators or defined event probabilities, (3) comparison with simple or established baselines and (4) reproducible integration of results across separate sources. It follows Master Plan v2.0 dated 19 October 2026. Its research scope explicitly separates completed experiments, useful predictive performance, engineering acceptance and independent physical-EV validation.

The five domains each have an A/B research branch. Charging A has two technical result types (current monitoring and future current expectation); thus the normalized contract covers eleven supported result types rather than eleven separate scientific goals.

## 2. Data and evaluation design

| Domain | Evidence sources and evaluation scope | Main limitation |
|---|---|---|
| Battery | BMW i3: eight road trips, 547 scored ten-second windows; NASA/CALCE laboratory cells; INL four VINs; NC2023 347 exposed development EVs | Different asset types and target definitions; no independent compatible diagnosed EV cohort |
| Motor | Paderborn 12 held-out laboratory bearings, 952 examples; PRONOSTIA six bearings | Laboratory bearings are not validated EV traction motors |
| Inverter | Four accelerated-stress laboratory IGBT devices | Device-level evidence is not whole EV inverter validation |
| Thermal | Four CUPRA Born vehicles, TUM temperature data | Verified cooling-fault labels and pump/fan inputs unavailable |
| Charging | Controlled current-response measurements; 155,841 temporally held-out sessions from 92 previously seen stations | No independently held-out stations or physical EV identity in the session evaluation |

Evaluation units and splits are source-specific: whole-trip, held-out physical group/device, or chronological test sessions as applicable. Model selection and baseline comparison are interpreted within the original protocol, not through a single combined accuracy. The released NC2023 profiles are development data; later experiments on the same vehicles do not constitute a new external test set. No missing measurements or synthetic fault labels are presented as observed field evidence. Data provenance and original preprocessing details are retained in each component's report. The five original data/model packages are external to this repository.

## 3. Methodology

Each task has an explicit source identity, physical asset, clock basis, target, horizon, unit, data-quality state and prediction semantics. The task-aware adapter validates these properties and preserves the original estimate, measured value, interval, model version and review/notification flags. A future indicator is distinguished from a present measurement or an event probability. A probability of a reported technical charging-session termination is not interpreted as physical component failure.

Regression studies are assessed with task-appropriate error measures and simple reference procedures. Classification uses the documented class targets and metrics; event-probability estimation uses the Brier score and warning precision/recall. Empirical interval coverage is reported where evaluated. RMSE, interval widths, episode-level lead time and real fault false-alarm burden have not been uniformly verified across all applicable tasks. These missing quantities are limitations, not zero values. For a candidate that does not outperform its reference procedure, the negative comparison remains part of the scientific record.

## 4. Component results

| Branch | Evaluation result | Interpretation |
|---|---|---|
| Battery A | BMW voltage MAE 1.420 V vs electrical Ridge 1.143 V; NC2023 v11 recall/FPR: 70.00/7.74%, 56.25/6.06%, 66.67/7.69% | BMW candidate loses to reference; only first v11 profile meets all primary gates |
| Battery B | NASA one-recorded-cycle SOH MAE 0.4687 percentage points vs persistence 0.5660 (equal to drift); INL reference capacity MAE 2.304 Ah vs persistence 4.200 Ah | Capacity forecasting within specific domains, not live pack SOH or failure date |
| Motor A | Held-out macro F1: vibration 0.748, current 0.631, runtime fusion 0.619 | Laboratory condition classification |
| Motor B | +300 s log1p RMS MAE 0.04732 vs reference 0.04069; nominal 90% interval coverage 81.8% | Negative candidate comparison; not RUL |
| Inverter A | Vce MAE 0.1240 vs 0.1265 V; coverage 80.9% | Improvement below 5% criterion |
| Inverter B | +60 s Vce MAE 0.1234 V, persistence selected in every fold | Laboratory forecast, not physical failure |
| Thermal A | 10 s MAE 0.286 vs 0.292 degrees C | Improvement below 5% criterion |
| Thermal B | MAE reductions 17.2%, 25.9%, 34.1% at +30/+60/+120 s | Useful temperature forecasting; cooling fault diagnosis not established |
| Charging A | Current MAE 0.1083 vs 0.1100 A | Improvement below 5% criterion |
| Charging B | Brier 0.08010 vs 0.09096; precision 51.1%, recall 42.3% | Forecast of technical termination code; not physical failure |

The INL reference-capacity study spans tested horizons of 216–406 days. The Charging B Brier improvement is 11.94% as recorded in the component milestone report; all 92 test stations were seen in training. These outcomes cannot be combined into a vehicle-level accuracy because their targets, units and source domains differ.

### 4.1 Battery follow-up experiments

The v11 profile-specific models were fitted and replayed on 347 known development vehicles. The subsequent v12 pooled experiment (160 fits) achieved primary recall 60.00%, 50.00% and 55.56%; it did not justify model promotion. The v13 transient-feature experiment (240 fits, 149 previously exposed vehicles, 222,460 QC-clean snippets) yielded the following primary results:

| Profile | Recall | FPR | ROC-AUC | Average precision |
|---|---:|---:|---:|---:|
| Brand 2 | 62.50% | 6.06% | 0.7595 | 0.6814 |
| Brand 3 | 77.78% | 6.59% | 0.9505 | 0.5163 |

The brand2 recall target of 70% remains unmet by the preregistered primary selection. Brand3 meets its numerical development gates. Brand1 was not evaluated in v13. A post-hoc standalone brand2 transient-logistic result is not promoted on the basis of outer evaluation outcomes. These experiments are documented in separate draft PRs #37–39; they are not a replacement model integrated into RC1.

## 5. System implementation

The BDAPP prototype implements an offline processing path:

Saved source result streams → task-aware adapter → source-separated sequential Python replay → optional warning sidecar → independently recomputed report export → HTML research dashboard.

The integrated archive entry point additionally executes frozen source adapters on 18 declared inputs, followed by NASA SOH and Charging session-risk companion workflows. It publishes a consolidated report. A task report generator checks stream hashes and the dashboard embeds the source summary. Each source stream has its own physical identity and clock. The adapter explicitly rejects incompatible tasks, unknown identities and invalid results. Unavailable inputs never become zero risk or proof of health.

The replay supports a sparse mode that preserves original flags without inferring episodes. An illustrative contiguous mode groups reviews, suspends episodes when observations are unavailable and closes after two consecutive available non-review records. This chosen demonstration parameter is not a calibrated physical hysteresis or duration threshold. It is not used to derive episodes from sparse archived records.

The Python exporter recomputes a completed sparse replay and compares the summary and normalized/warning files before publishing a report. The browser displays the bundled report without requiring a backend or network. Optional local imports receive structural checks only. The dashboard offers component/module filters, baseline comparisons, original evidence examples, the explicitly synthetic warning demonstration and the verified report.

## 6. System evaluation and reproducibility

### 6.1 Original archived example playback

Ten versioned source streams contain 15 archived representative records spanning five domains and eleven supported task types. Two sparse replay runs produced byte-identical warning outputs; normalized outputs matched ordinary replay. The independent export recomputed and compared the completed outputs. The report records 11 available, four unavailable, two review flags and zero notification flags. No episodes were inferred from these sparse data.

### 6.2 Synthetic load and recovery

Synthetic saved-result inputs were generated with valid task clocks and controlled decision flags. These are engineering stress inputs, not scientific fault evidence.

| Workload | Replay time | Records/s | Verified export |
|---:|---:|---:|---:|
| 5,000 | 0.2631 s | 19,003 | 0.2710 s |
| 50,000 | 2.0912 s | 23,910 | 2.2649 s |

Measurements are observed local Linux/Python 3.13.5 times including file IO; the measured path does not execute ML models. The 50,000-record workload produced 94,284,387 bytes of output. The two workload runs had equal summaries; the exporter separately recomputed and byte-compared the first run. Recovery tests cover injected report-write and summary-publication failures and repair of a corrupted final stream followed by a fresh-directory replay. Automatic checkpoint resume and power-loss durability are not established.

### 6.3 Hosted verification

On pinned engineering commit a3991a6b6e8253f196050c34a330df00c9608c6d, research integrity CI and browser CI completed successfully. The Python 3.11 and 3.12 pytest jobs each reported 868 passed, with 5 and 1159 warnings respectively. The earlier 36 targeted Python checks are a subset of engineering evidence and are not added to the hosted total. Five source-only component kits were exported in Python 3.12 CI; this is not proof that their full original model/data packages were executed.

The browser workflow ran 91 logic checks plus five real headless Chromium acceptance groups: offline desktop startup/report, every component and module filter with keyboard focus and sample navigation, synthetic warning reset, actual file import/rejection/restore, and mobile viewport widths 390 and 320 px without page errors or external requests. Screenshots were generated in CI. The workflow does not constitute physical phone or Safari testing. CI is tied to the pinned source snapshot and does not automatically attest later commits.

### 6.4 Integrated archive verification completed in December

The declared Linux scenario produced 10,957 normalized records across 18 sources, including 10,729 available results, 228 unavailable results, 80 review flags and four original notifications. The companion workflows evaluated 7,136 NASA policy rows from 1,784 frozen forecasts and reproduced 560,329 Charging runtime records. These counts retain their distinct processing units and source domains.

Complete clean recovery took 430.12 seconds. Corrupt NASA input stopped the workflow after all 18 source executions. A separate missing Charging archive test stopped publication after successful source and NASA execution. Recovery matched the prior consolidated results after excluding run-specific receipt hashes. NASA and Charging stream hashes were rechecked.

The illustrative warning grouping opened 58 episodes, closed 55 and suspended open episodes on 25 unavailable observations. NASA future-label perturbations preserved earlier forecasts at the three tested cutoffs.

PR #43/#44 are merged into main. Post-merge research checks passed on fa0160a5c91d6ba697cd31583c826eb803580b61. Hosted Chromium acceptance verified the archive summary, controls, imports and mobile widths 390/320 without page errors or external requests. G5/G6 engineering acceptance is complete for the declared Linux scenario.

The [acceptance review](../reports/g5_source_scenario_20261204/acceptance_review.md) links the full recovery, timing, warning, causal-availability and browser evidence. [Source results](../reports/g5_source_scenario_20261204/source_results.md) document models, horizons, clocks, unavailable reasons and original recommendations.

## 7. Discussion and limitations

The positive results support further task-specific investigation of EV telemetry and maintenance indicators, while the negative comparisons establish where candidate modeling does not improve a baseline. Neither outcome proves a general physical fault predictor. Source-separated evidence prevents an artificial single-vehicle history and protects interpretation of event probabilities and uncertainty.

Master Plan G1–G4 include ten executed research branches. Data completeness and independent scientific acceptance remain open. G5/G6 engineering acceptance covers the declared Linux archive scenario documented in Section 6.4. Broader source coverage, compatible independent EV fault outcomes, field-calibrated warning policy, Windows process-tree cleanup and physical deployment retain their recorded limitations. The November transcript remains historical evidence; the December runs have their own preserved summaries and hashes.

## 8. Conclusion

HealthCar establishes a five-domain research workflow and a reproducible offline evidence prototype for health monitoring and predictive maintenance. Its principal contributions are a transparent record of model-versus-baseline outcomes, source-separated validation, a task-aware common output representation, deterministic playback and auditable warning reports, and an offline interactive research dashboard with automated browser checks. The next scientific step is independent evaluation using compatible physical EV evidence with confirmed fault outcomes; the integrated source-to-model path now has scoped engineering acceptance, reproducibility and fault-recovery evidence. These remaining requirements must not be replaced by synthetic engineering test counts.

## 9. Reproducibility and primary project evidence

- [Master Plan v2.0 closure ledger](BDAPP_MASTER_PLAN_CLOSURE_20261201.md)
- [Component milestones](COMPONENT_MILESTONES.md) and [task contract](COMPONENT_RESULT_API.md)
- [Battery](../components/battery/README.md), [Motor](../components/motor/README.md), [Inverter](../components/inverter/README.md), [Thermal](../components/thermal/README.md), [Charging](../components/charging/README.md)
- Battery development PRs [#37](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/pull/37), [#38](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/pull/38), [#39](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/pull/39)
- [Python warning replay](BDAPP_PYTHON_WARNING_REPLAY_20261201.md), [report verification](BDAPP_REPORT_INTEGRATION_PERFORMANCE_20261201.md), [load and recovery](BDAPP_LOAD_RECOVERY_20261201.md)
- [RC1 verification ledger](BDAPP_RELEASE_CANDIDATE_20261201.md), [Research CI](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/actions/runs/46554497883), [Browser CI](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/actions/runs/46554497713)
- [Offline dashboard](../demo/bdapp/index.html), [demo guide](../demo/bdapp/README.md)

**Submission note:** This is an English academic report draft grounded in the project evidence above, not a submitted or instructor-approved final report. Course rubric, citation format, authorship/title-page details and primary dataset publication citations should be checked before submission. No new model training or independent scientific claims were introduced in writing this report.

# HealthCar: EV Health Monitoring and Predictive Maintenance System
**Big Data Analysis & Prediction Project — final academic report candidate, revised 11 December 2026**

## Abstract

Electric vehicle (EV) monitoring involves heterogeneous measurements, distinct physical assets and prediction targets with different time scales. HealthCar investigates five domains — battery, motor, inverter, thermal management and charging — in ten monitoring and predictive-maintenance research studies. Source-specific models are compared with baselines and normalized into a common result contract without merging unrelated assets into a fictitious vehicle. Thermal forecasting reduced 120-second coolant-temperature MAE by 34.1% among evaluable outcomes; INL reference-capacity forecasting achieved MAE 2.304 Ah versus 4.200 Ah persistence on four VINs. Other candidates failed prespecified usefulness or calibration gates, including all three Battery A v14 development recall profiles. A five-archive continuous Linux execution reproduced 18 source stream hashes, 10,957 source results, separate NASA and Charging companion outputs, and 22 SQLite histories with rollback checks. Subsequent primary-source audits reconstructed 636 NASA mirror discharge records and 5,662 CALCE capacity records, with unresolved official NASA archive identity and CALCE chronology. A public HTTP research product integrates source-labeled descriptive monitoring, historical inference, reports and maintenance review workflows; combined research, product and Chromium CI passed before and after integration into main. The evidence establishes a reproducible research prototype, not independent physical-EV fault validation or production certification.

**Release scope:** no new scientific model is promoted by this revision. Original archive runs, local parity receipts, hosted CI and public smoke are distinct evidence types. The latest six-plan reconciliation is [available here](BDAPP_MASTER_PLAN_RECONCILIATION_20261211.md).

## 1. Introduction and research objectives

The problem is not merely to estimate a health score but to determine which component-specific quantities can be estimated or forecast from available evidence and what decisions those estimates justify. The project studies (1) current-condition monitoring, (2) future indicators or defined event probabilities, (3) comparison with simple or established baselines and (4) reproducible integration of results across separate sources. It follows Master Plan v2.0 dated 19 October 2026. Its research scope explicitly separates completed experiments, useful predictive performance, engineering acceptance and independent physical-EV validation.

The five domains each have an A/B research branch. Charging A has two technical result types (current monitoring and future current expectation); thus the normalized contract covers eleven supported result types rather than eleven separate scientific goals.

### 1.1 Retrospective literature evidence map (10 December 2026)

A targeted PRISMA-style rapid evidence review was conducted after the experiments to contextualize the research. Nine component-related queries in two web-search batches yielded a captured pool of 40 URLs. After consolidating 15 duplicate or linked manifestations, 25 unique evidence records were screened from their titles and available abstracts/metadata; eight were excluded by scope or source type and 17 retained for descriptive mapping (Battery 5, Motor 3, Inverter 3, Thermal 4, Charging 2). Some full HTML pages and authoritative catalogue records were accessible; other records could only be screened from indexed descriptions. This was not a comprehensive database search, independently screened full-text systematic review, formal risk-of-bias assessment or meta-analysis. [Search log](../reports/f08_prisma_literature_20261210/SEARCH_LOG.md) · [Screening ledger](../reports/f08_prisma_literature_20261210/screening.csv) · [Evidence synthesis](../reports/f08_prisma_literature_20261210/README.md).

The selected sources illustrate distinct measurement settings and outcomes: real-EV battery anomaly detection (Zhang et al., 2023, [DOI](https://doi.org/10.1038/s41467-023-41226-5)); laboratory cycle-life learning (Severson et al., 2019, [DOI](https://doi.org/10.1038/s41560-019-0356-8)); Paderborn and PRONOSTIA bearing benchmarks; NASA accelerated IGBT data; real driving thermal telemetry (Sukkam et al., 2024, [DOI](https://doi.org/10.3390/info15090553)); controlled charging electrical response and technical session termination records (Zhang et al., 2025, [DOI](https://doi.org/10.1038/s41597-025-04982-1)). Their tasks and populations cannot be pooled as a single failure-probability endpoint. HealthCar's contribution is a traceable, source-separated engineering framework with task-specific baselines, unavailable states, and verified offline execution across five component domains. This is a bounded contribution statement, not proof of absence of prior integrated systems. PRISMA 2020 reporting guidance: [Page et al., 2021](https://doi.org/10.1136/bmj.n71).

## 2. Data and evaluation design

| Domain | Evidence sources and evaluation scope | Main limitation |
|---|---|---|
| Battery | BMW i3: eight road trips, 547 scored ten-second windows; NASA/CALCE laboratory cells; INL four VINs; NC2023 347 exposed development EVs | Different asset types and target definitions; no independent compatible diagnosed EV cohort |
| Motor | Paderborn 12 held-out laboratory bearings, 952 examples; PRONOSTIA six bearings | Laboratory bearings are not validated EV traction motors |
| Inverter | Four accelerated-stress laboratory IGBT devices | Device-level evidence is not whole EV inverter validation |
| Thermal | Four CUPRA Born vehicles, TUM temperature data | Verified cooling-fault labels and pump/fan inputs unavailable |
| Charging | Controlled current-response measurements; 155,841 temporally held-out sessions from 92 previously seen stations | Original test uses known posts; retrospective 19-post holdout is separate; no independent network or physical EV identity |

Evaluation units and splits are source-specific: whole-trip, held-out physical group/device, or chronological test sessions as applicable. Model selection and baseline comparison are interpreted within the original protocol, not through a single combined accuracy. The released NC2023 profiles are development data; later experiments on the same vehicles do not constitute a new external test set. No missing measurements or synthetic fault labels are presented as observed field evidence. Data provenance and original preprocessing details are retained in each component's report. The five original data/model packages are external to this repository.

## 3. Methodology

### 3.1 Research protocol

The ten tasks are defined independently before combining their outputs. Baseline families include persistence, mean drift, median, electrical Ridge and historical charging-station risk. Candidate families include linear/logistic regression, Random Forest, ExtraTrees, support-vector classification and histogram gradient boosting, depending on the source and protocol. No claim is made that every family was used in each task.

For group-based evaluation, the held-out physical unit is excluded from fitting and tuning according to the original source protocol. For Charging B, chronological train, selection, calibration and test partitions are used; past completed-session history is available only strictly after its recorded end, under an explicit reporting-latency assumption. NC2023 uses nested development selection and normal-only calibration, retaining all previously exposed vehicles as development evidence. A selected model is not replaced by a convenient test-set winner. The runtime may use a simpler baseline as a separately documented engineering choice.

### 3.2 Metrics and evaluation units

For measured target y and estimate ŷ, MAE = mean(|y − ŷ|) and RMSE = sqrt(mean((y − ŷ)²)). Relative error reduction = 100 × (baseline error − selected error) / baseline error. Negative reduction is a deterioration. The Brier score = mean((p − y)²) for binary event probabilities p. Precision = TP/(TP+FP), recall = TP/(TP+FN), FPR = FP/(FP+TN). Undefined quantities are not replaced with zero. Average precision and ROC-AUC summarize ranking, not a fixed warning threshold.

Interval coverage is the observed proportion of targets between interval limits; interval width is upper minus lower. A nominal 90% band is not guaranteed to achieve 90% coverage on new physical assets. Group-balanced and pooled estimates are distinguished throughout: averaging per-object RMSE is not pooled RMSE, and bearing-balanced confusion masses are not counts of independent vehicles. For the v13 development counts we use descriptive 95% Wilson intervals without correction for repeated development exposure.

### 3.3 Common result and decision contract

Each task has an explicit source identity, physical asset, clock basis, target, horizon, unit, data-quality state and prediction semantics. The task-aware adapter validates these properties and preserves the original estimate, measured value, interval, model version and review/notification flags. A future indicator is distinguished from a present measurement or an event probability. A probability of a reported technical charging-session termination is not interpreted as physical component failure.

Regression studies are assessed with task-appropriate error measures and simple reference procedures. Classification uses the documented class targets and metrics; event-probability estimation uses the Brier score and warning precision/recall. Empirical interval coverage is reported where evaluated. RMSE, interval widths, episode-level lead time and real fault false-alarm burden have not been uniformly verified across all applicable tasks. These missing quantities are limitations, not zero values. For a candidate that does not outperform its reference procedure, the negative comparison remains part of the scientific record.

## 4. Component results

[11 December primary metric crosscheck](../reports/p15_primary_metric_crosscheck_20261211.md): all ten headline task comparisons reconciled with retained component reports, with selected NASA, Motor B and v14 arithmetic independently recalculated. This is not a new prediction-level evaluation.

| Branch | Evaluation result | Interpretation |
|---|---|---|
| Battery A | BMW voltage MAE 1.420 V vs electrical Ridge 1.143 V; historical NC2023 v11 recall 70.00/56.25/66.67%; latest v14 development recall 63.33/62.50/66.67% | BMW candidate loses to reference; all v14 profiles fail the 70% recall gate; no independent EV cohort or model promotion |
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

### 4.2 Extended uncertainty and error analysis

The original BMW selected procedure has pooled RMSE 1.8722 V, coverage 93.42% and width 5.7924 V over 547 scored windows; its six notices in 1.51944 scored hours are not a physical-fault FPR. The separate integrated electrical Ridge baseline reproduced 1.142699 V MAE across all eight trips. The two procedures' uncertainty metrics must not be interchanged.

| Laboratory NASA horizon | Pooled selected MAE (pp) | Persistence MAE (pp) | Drift MAE (pp) | Pooled coverage | Mean cell interval width (pp) |
|---|---:|---:|---:|---:|---:|
| +1 cycle | 0.468695 | 0.565964 | 0.468695 | 87.75% | 1.99685 |
| +5 cycles | 1.259158 | 1.561513 | 1.143590 | 80.20% | 5.11973 |
| +10 cycles | 1.646448 | 2.287225 | 1.566252 | 80.21% | 6.62179 |

All NASA coverages fall below nominal 90%. The source-fixed CALCE external laboratory policy reaches 91.08%, 91.90% and 91.80% on the three horizons, with respective widths 2.516, 6.353 and 8.610 pp. Adaptive bias-and-radius bands achieve 93.14%, 93.34% and 93.25% with wider intervals (8.162, 11.681, 13.283 pp). These comparisons are laboratory evidence, not pack SOH validation. INL four-VIN reference-capacity intervals covered 4/4 observed outcomes, mean width 13.357 pp and maximum 15.264 pp; one of four VINs worsened relative to persistence. The small test group cannot establish population coverage.

![Figure 1. NASA laboratory SOH mean absolute error by cycle horizon](figures/bdapp_nasa_mae.svg)

Motor A bearing-balanced damage recall is 77.86% (currents), 79.38% (vibration) and 51.66% (fusion); the corresponding macro F1 values are 0.631, 0.748 and 0.619. Motor B mean per-bearing RMSE is 0.0903003 versus baseline 0.0834573; the selected procedure's coverage is 81.82% and mean width 0.160761 log1p RMS. The separate retrospective persistence calibration reports 84.10% coverage, still below nominal. Runtime uses persistence.

Inverter A/B equal-device coverage is 80.90%/89.69%, and mean interval width 0.4678/0.8750 V. Device5 monitoring exceeded the six-notice-per-hour tuning budget (7.80/h). The archived per-device RMSE table is available in [inverter held-out metrics](../reports/g5_source_scenario_20261204/inverter_heldout_metrics.json).

| Thermal horizon | Selected MAE (°C) | Persistence MAE (°C) | Coverage | Mean interval width (°C) |
|---|---:|---:|---:|---:|
| 10 s (A) | 0.286 | 0.292 | 89.29% | 1.2776 |
| 30 s (B) | 0.366 | 0.442 | 89.12% | 1.5295 |
| 60 s (B) | 0.454 | 0.614 | 89.34% | 1.9149 |
| 120 s (B) | 0.602 | 0.914 | 91.88% | 2.8104 |

![Figure 2. Thermal temperature forecast MAE by horizon](figures/bdapp_thermal_mae.svg)

Thermal calibration episode rates are below the two-per-hour calibration budget in the four held-out-asset folds; this does not establish test or field false-alarm rates. Charging A has 200,727 scored rows across 238 trials, pooled coverage 95.31%, mean interval width 0.37925 A and trial-macro improvement 1.54%, below the 5% gate. All four calibration episode rates are under one per evaluated minute. These findings come from previously reproduced [Thermal intervals](../reports/g5_source_scenario_20261204/thermal_calibration_intervals.json) and [Charging current metrics](../reports/g5_source_scenario_20261204/charging_current_heldout_metrics.json), not a new run for this report.

Charging B additionally achieves AP 0.456, AUC 0.804 and ECE10 0.0079. On 155,841 future sessions it yields TP 7,548, FP 7,237, FN 10,306 and TN 130,750; 14,785 warnings (9.49%) and median 1.5-minute lead time before recorded termination among true positives. A 30-minute delayed-history sensitivity reduces recall to 22.0%. The target is a technical termination code, not independently dated physical failure onset.

### 4.3 Battery external validation and scientific gates

The v13 primary Brand2 recall is 10/16 = 62.50% (descriptive Wilson 95% interval 38.64–81.52%), versus Brand3 7/9 = 77.78% (45.26–93.68%). Brand2 remains below the fixed 70% recall gate; the post-hoc 12/16 candidate is a hypothesis, not a promoted result. Per-profile AUC ≥0.75, FPR ≤10% and AP above prevalence remain unchanged.

The external cohort admission gate checks declared provenance, physical EV and pack identity, source clocks, overlap, measurement mapping, license, and independently evidenced outcomes. It cannot certify an external test automatically. Prior review found 49 matching EVBattery/NC2023 Brand2 identities; Cao lacks a verified compatible eight-channel/clock contract, Changan public sample contains one EV, and Xie is a different swappable-pack domain. Additional metadata candidates have not been admitted. No independent new EV was scored in the M04–M07 increments.

### 4.4 Retrospective robustness and transfer studies (8 December)

The following extensions used the pinned original research packages and previously exposed source cohorts. No newly trained candidate was promoted to the existing runtime. The outcomes are diagnostic comparisons, not prospective independent validation.

| Study | Observed result | Decision |
|---|---|---|
| [NASA drift calibration](../reports/battery_drift_calibration_20261208/README.md) | Fixed-to-rolling coverage at +1/+5/+10 cycles: 87.75→90.36%, 86.91→88.93%, 86.63→87.33%; 24 causal perturbation checks | Nominal coverage met only at +1 pooled; retain original runtime |
| [CALCE transfer](../reports/battery_calce_transfer_20261208/README.md) | 16,800 forecasts; rolling coverage 90.05/88.34/86.27%, below fixed 91.08/91.90/91.80%; wider intervals on every horizon | Negative transfer; retain source-fixed policy |
| [Motor regime holdout](../reports/motor_all_regime_warning_burden_20261208/README.md) | 952 laboratory recordings; joint bearing/regime F1 for vibration/current/fusion 0.647/0.565/0.558; healthy-label notification burden increased | Operating-context generalization gap remains |
| [Motor causal smoothing](../reports/motor_causal_smoothing_20261208/README.md) | 7,315 scored origins; tuning-selected MAE 0.03962 vs persistence 0.04069 (2.64% improvement); worse RMSE and coverage | Below 5% gate; retain persistence |
| [Inverter contextual intervals](../reports/inverter_context_calibration_20261208/README.md) | A coverage 80.90→80.55%; B width 0.8750→0.8076 V at unchanged 89.69% mean coverage; Device3 B coverage 79.82% | No promotion; monitoring notification budget still exceeded on some devices |
| [Thermal rolling intervals](../reports/thermal_retained_calibration_20261208/README.md) | 168,958 matched records, 250 unmatched forecasts excluded; 930 causal perturbation checks; pooled coverage worsens at +60/+120 s | Fixed intervals retained; no validated overheating threshold |
| [Charging category holdout](../reports/charging_category_holdout_20261208/README.md) | 200,727 windows from 238 released CSVs, persistence selected in all 39 partitions; coverage 97.17% | Negative candidate comparison; no field defect inference |
| [Charging post holdout](../reports/charging_station_transfer_20261208/README.md) | 35,372 sessions on 19 excluded model post IDs; logistic Brier 0.07425 vs history 0.08003 (7.22% improvement), recall 23.35%; hypothetical 30-min outcome delay reduces recall to 15.17% | Warm-history retrospective transfer only; retain original HGB |

The new Motor classification metrics are bearing-balanced, the smoothing errors are mean per-bearing metrics, and the Thermal comparison uses pooled matched rows rather than the full archived forecast inventory. The NASA drift-specific intervals differ from the original tuning-selected forecast intervals in Section 4.2. The Charging post-ID holdout excludes these identifiers from fitting, selection and calibration, but uses their past completed-session history and the previously studied release. It is not cold-start validation or an untouched charging network. The RF candidate was not retrained in the additional Charging A experiment; HGB was not retrained in the post holdout.

### 4.5 Strict acceptance and robustness update (10 December)

The NASA issuance-boundary purge removed 104 inner tuning rows across the +5/+10-cycle source-cell partitions and 39 CALCE-source tuning rows; all 12 NASA fold model choices, three CALCE choices and corresponding outer metrics were unchanged. Thermal primary-source reconstruction matched the 90,579 grid rows and 169,208 evaluable origin/horizon keys across four vehicles, not all numerical target labels. Of 217,576 complete-origin/horizon pairs, 48,368 were not evaluable; at +120 seconds only 56.20% had the required future outcome. The temperature forecast metrics are conditional on observed outcomes, not a guarantee for missing cases.

The historical selection audit reproduced 67/67 choices from tuning/validation tables, without choosing on test results. The new NC2023 v14 protocol separates final normal-only calibration from inner selection. Direct inspection of hosted artifact 16402373862 confirms zero final-calibration/selection overlap, 15 outer folds, 120 inner fits and 15 final fits for two original-feature candidates. All 347 original vehicles are exposed development data, not an independent validation cohort; no model was promoted.

| NC2023 profile | EVs | TP / FN | FP / TN | Recall | FPR | ROC-AUC | AP |
|---|---:|---:|---:|---:|---:|---:|---:|
| Brand 1 | 198 | 19 / 11 | 13 / 155 | 63.33% | 7.74% | 0.8353 | 0.6198 |
| Brand 2 | 49 | 10 / 6 | 2 / 31 | 62.50% | 6.06% | 0.7737 | 0.6881 |
| Brand 3 | 100 | 6 / 3 | 8 / 83 | 66.67% | 8.79% | 0.9451 | 0.4992 |

All three fail the prespecified 70% recall criterion, despite meeting the AUC and FPR point-estimate criteria. Artifact recall intervals are wide (43.86–80.07%, 35.43–84.80%, 29.93–92.51%). See [actual source and v14 evidence](../reports/f07_local_original_source_evidence_20261210/README.md).

The F04 group sensitivity analysis uses equal-group MAE rather than pooled row MAE. NASA selected procedures beat persistence on all four cells at each horizon, but tie drift at +1 and have higher cell-balanced mean error at +5 and +10. INL improved three of four VINs; Motor B selected procedure improved none of six bearings (three ties). NASA +10-cycle coverage ranges from 43.79% to 99.35% across the four cells. Leave-one-group-out ranges are descriptive sensitivity, not confidence intervals or evidence of population significance.

Sources: [F01/F02](BDAPP_F01_F02_ML_ACCEPTANCE_20261210.md), [Thermal and NC2023 audit](../reports/f02_thermal_nc2023_20261210/README.md), [selection audit](../reports/f03_selection_calibration_20261210/README.md), [F04](../reports/f04_group_robustness_20261210/README.md).

### 4.6 Primary-source provenance and external-cohort follow-up (11 December)

The official NASA publisher-linked ZIP was not retrieved. Four revision-pinned mirror MAT files matched all 636 historical discharge records in sequence and capacity to six decimal places; maximum absolute difference 4.9984e-7 Ah. This establishes mirror field parity, not publisher-byte identity or integration from raw current. CALCE six official-linked archives yielded 152 workbooks and 1,767,528 input rows. All 5,662 historical cycle keys and capacities matched within 1e-9 Ah (maximum discrepancy 2.22e-16 Ah). Four cells passed the preregistered scoped guard; CS2-35 and CS2-38 failed the chronology guard. Exact parsed Channel-table comparison identified two duplicated content groups (11,535 excess rows, 100 capacity records). Original data and model decisions were retained.

| Fixed CALCE drift policy | Original MAE (pp) | Deduplicated sensitivity MAE (pp) | Original / sensitivity coverage |
|---|---:|---:|---:|
| +1 cycle | 1.174862 | 1.171174 | 91.0771% / 91.1690% |
| +5 cycles | 1.655209 | 1.633407 | 91.8958% / 92.1483% |
| +10 cycles | 1.975455 | 1.933020 | 91.7983% / 92.2515% |

The sensitivity subset has 5,562 records. All matched origin/target forecasts are unchanged: pooled changes reflect cohort composition, not improved model predictions. No refitting or recalibration on CALCE. Full physical chronology remains unverified. [Primary capacity audit and log receipts](../reports/battery_primary_capacity_audit_20261211/README.md).

EVBattery dataset1 overlap screening retained 14 suspect pairs against NC2023; targeted recheck found at least one matching released session in 12 and at least three in nine. A curator reference recovered 49/49 pairs with at least one session; cyclic negative reference controls yielded 0/49. This is not VIN confirmation or exhaustive independence screening. All 14 remain suspect; dataset2 has one published positive and unresolved physical independence; dataset3 is excluded for known overlap. No EVBattery cohort has been admitted or scored. The shared-channel NC2023 ablation (0/12 numeric passes) and conditional-response study (0/6) are development-only negative evidence. No new model is promoted. SCANIA is a separate truck-component benchmark candidate, not a substitute for physical Battery A validation. [Targeted overlap recheck](../reports/evbattery_targeted_recheck_20261211/README.md) · [Conditional response](../reports/nc2023_shared_conditional_response_20261211/README.md).

## 5. System implementation

The BDAPP prototype implements an offline processing path:

Saved source result streams → task-aware adapter → source-separated sequential Python replay → optional warning sidecar → independently recomputed report export → HTML research dashboard.

The integrated archive entry point additionally executes frozen source adapters on 18 declared inputs, followed by NASA SOH and Charging session-risk companion workflows. It publishes a consolidated report. A task report generator checks stream hashes and the dashboard embeds the source summary. Each source stream has its own physical identity and clock. The adapter explicitly rejects incompatible tasks, unknown identities and invalid results. Unavailable inputs never become zero risk or proof of health.

The opt-in v2 saved-result contract separates Thermal monitoring assessments of a previous forecast from current input-quality events at the same source timestamp. It preserves v1 compatibility, rejects true duplicate or reversed role/time pairs, and carries the role through warning and report processing. The replay supports a sparse mode that preserves original flags without inferring episodes. An illustrative contiguous mode groups reviews, suspends episodes when observations are unavailable and closes after two consecutive available non-review records. This chosen demonstration parameter is not a calibrated physical hysteresis or duration threshold. It is not used to derive episodes from sparse archived records.

The Python exporter recomputes a completed sparse replay and compares the summary and normalized/warning files before publishing a report. The browser displays the bundled report without requiring a backend or network. Optional local imports receive structural checks only. The dashboard offers component/module filters, baseline comparisons, original evidence examples, the explicitly synthetic warning demonstration and the verified report.

### 5.1 Public research product (v3.9.0)

The web product is a separate HTTP research workspace from the full offline archive execution. Python WSGI/Gunicorn serves the dashboard, conceptual EV cockpit, five-component Model Center, historical inference, Alerts, Maintenance, Reports, Fleet and temporary telemetry. Browser-local garage state stores explicitly saved report summaries and review tasks, not raw CSV or a synchronized cloud account. Uploaded CSV analysis calculates descriptive statistics, user-configured limit breaches and a labeled unvalidated local trend; it is not trained-model fault inference. The UI keeps illustrative data, user measurements, historical laboratory inference and archived metrics separate. Review tasks are workflow records, not certified maintenance decisions.

Model Center exposes two historical inference groups (selected NASA Battery and PRONOSTIA Motor folds) and three archive-only groups on the unprovisioned public configuration. Inverter inference requires a verified private bundle; Thermal and Charging fitted models are not publicly provisioned. Local numeric-model receipts reproduce 7,629 CUP2 +120 s predictions (maximum discrepancy 7.11e-15 °C on prepared archived features) and 155,841 Charging B probabilities (maximum discrepancy 2.22e-16, zero policy mismatches under reported_at=end). These are archived numerical parity results, not independent field tests or public server inference. The separate private loopback tools and hosting gate preserve data/model rights restrictions.

[Public application](https://healthcar-telemetry.onrender.com/) · [Product architecture and reproduction](../product/RELEASE_CANDIDATE_20261211.md) · [Thermal receipt](../product/THERMAL_FULL_HELDOUT_20261211.json) · [Charging receipt](../product/CHARGING_FULL_HELDOUT_20261211.json) · [Hosting review](../product/MODEL_HOSTING_REVIEW.json).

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

One offline combined workload took 433.474596 seconds on Linux/Python 3.12.16 with nine logical CPUs on AMD EPYC 9V74 and two numerical-library threads. Reconstructed stage wall times were 72.083023 s source processing, 0.671998 s NASA, 360.682867 s Charging and 0.036708 s report generation. The reported output hashes match recovery receipts; per-run receipt hashes differ because they include run-specific metadata. These are offline workload timings, not live vehicle inference latency.

![Figure 3. Combined workflow wall-clock time](figures/bdapp_workflow_timing.svg)

The [acceptance review](../reports/g5_source_scenario_20261204/acceptance_review.md) links the full recovery, timing, warning, causal-availability and browser evidence. [Source results](../reports/g5_source_scenario_20261204/source_results.md) document models, horizons, clocks, unavailable reasons and original recommendations.

### 6.5 Traceability to the Master Plan

| Gate | Research deliverable | Status |
|---|---|---|
| G1 | Ten A/B task definitions | Defined |
| G2 | Source passports, quality and provenance audits | Documented; independent field sources open |
| G3 | Task-aware adapters and result contract | Implemented within declared scope |
| G4 | Ten executed experiments and retained baseline comparisons | Executed; scientific quality gates task-specific |
| G5 | Source-separated archive-to-report integration | PASS_SCOPED, Linux scenario |
| G6 | Reproducibility, error recovery, timing and tested browser | PASS_SCOPED, Linux scenario |

The November Windows _009 console transcript reports two matching source-separated runs; original persisted output files have not been independently reattested. It is not the same evidence as the December 18-stream Linux scenario. M06's receipt consistency checker initially failed CI on two older receipt schemas without a status field. The parser was corrected to check explicit failure and recovery flags, and the revised research CI passed (run 47967631442); PR #50 was merged. This check concerns retained receipt consistency, not independent reattestation of original output bytes. See [M06 acceptance review](BDAPP_FINAL_SYSTEM_ACCEPTANCE_M06_20261208.md).

### 6.6 Final archive replay and acceptance update (9 December)

Two independent engineering paths were executed: the v2 adapter and sparse warning digest audit on 776,301 retained events, and actual inference from prepared source measurements/features with separate companion workflows. The former processed all five original archives twice in opposite component order; all six normalized and warning digests matched. The latter executed all 18 source streams and the frozen NASA and Charging workflows in a single invocation on 9 December.

| Stage | Outputs and checks | Wall time |
|---|---|---:|
| Source adapters | 18/18 historical hashes; 10,957 records, including 228 unavailable and four notifications | 33.8353 s |
| NASA SOH | 1,784 frozen forecasts, 7,136 adaptation rows; both historical CSV hashes | 0.2348 s |
| Charging A | 238 trials, 202,244 supported input snapshots, 404,488 normalized results; 401,693 available reference matches | 28.7893 s |
| Charging B | 92 posts, 441,072 history rows checked; 155,841 normalized results; 276 single-vs-batch comparisons in the full runtime verifier | 30.1173 s |
| Whole invocation | Five original ZIP hashes unchanged; 560,329 Charging outputs match historical concatenated SHA-256 | 96.8257 s |

The complete Charging digest is `0211a3fe390df350a1ef592b8f5e67e115c8a7cd0bed38d719f6305b9adeca8b`. The full Charging run preserves 15,020 original notifications. The v2 Thermal replay separately preserved all 205,393 records and 206 original notifications, distinguishing 133 legitimate same-time pairs. Sparse processing preserves original flags rather than inferring fault episodes.

The uninterrupted invocation uses Python 3.13.5 on Linux, up to three source processes and four Charging workers, one numerical-library thread per child. Exact pinned Parquet table decoders use Thrift/Snappy because PyArrow was unavailable. Charging A's offline checked batch forest adapter validates each feature vector in order while the actual runtime updates state sequentially. The test does not re-extract all raw oscillograms, refit NASA, or repeat every candidate metric in the original focused verifier. The 96.83-second and historical 433.47-second times are different execution paths/environments and are not a controlled speedup comparison or vehicle latency measurement.

Missing/corrupt ZIPs, wrong reference inventory and an existing output directory were rejected without a success receipt. The earlier interrupted December attempt and separate checkpoint recovery remain documented; no second uninterrupted current-revision run or new full stage-failure recovery is claimed. The historical 6 December complete stage-failure recovery remains separate evidence. PR #72 research CI run 48254658625 and post-merge run 48257200286 succeeded at their respective revisions.

Evidence: [role-aware replay](../reports/g5_role_aware_replay_20261208/README.md), [all retained exports](../reports/g5_all_role_exports_20261208/README.md), [full Charging runtime](../reports/charging_full_runtime_20261209/README.md), [uninterrupted replay](../reports/g5_uninterrupted_pinned_runtime_20261209/README.md), [research-scope closure](BDAPP_RESEARCH_SCOPE_CLOSURE_20261208_RU.md). This closes the current bounded continuous replay engineering gate; global G5/G6 and independent physical-EV flags remain false.

### 6.7 Opt-in episode journal (10 December)

A separate single-stream, gap-aware episode journal preserves original review and notification flags, rejects conflicting or out-of-order records and model-version changes, treats unavailable observations as unresolved, and supports deterministic reconstruction from retained canonical inputs. It does not replace the historical warning playback or dispatch notifications. New tests and existing research CI passed on the PR revision (Python 3.11 and 3.12; Battery checkpoint also passed). Subsequent merged PRs #85–#88 implement transactional SQLite storage and unified audit for 22 expected histories; #89 adds the local browser receipt viewer. The 10 December original-source local harness reverified all five original ZIP hashes and regenerated 18/18 pinned stream hashes over two invocations. It used the exact four committed journal modules to verify 22/22 histories and rollback checks, with no altered original flags. This is direct source-backed module evidence, not execution of the committed full unified CLI. Field-calibrated episode performance and end-to-end current-revision runner recovery remain open.

| Component | Records | Unavailable | Review flags | Original notifications | SQLite histories |
|---|---:|---:|---:|---:|---:|
| Battery | 555 | 8 | 20 | 4 | 8 |
| Motor | 7552 | 35 | 1 | 0 | 7 |
| Inverter | 196 | 4 | 7 | 0 | 1 |
| Thermal | 1624 | 170 | 44 | 0 | 4 |
| Charging A | 1030 | 11 | 8 | 0 | 2 |
| Total | 10957 | 228 | 80 | 4 | 22 |

Fourteen regular-grid histories produced 50 review openings and 49 review closures under the uncalibrated grouping policy; eight sparse histories do not infer episodes. Local journal processing took 3.5902 seconds, excluding inference. The initial local checks were separate; a subsequent continuous F07 invocation on 10 December completed all archive, companion, bridge and journal stages. The historical 96.83-second combined replay is separate. [Actual local evidence](../reports/f07_local_original_source_evidence_20261210/README.md) · [Unified audit](../reports/f05_unified_journal_20261210/README.md) · [Reproduction guide](BDAPP_FINAL_RUN_GUIDE_20261210.md).

### 6.8 Product and merged-repository acceptance (11 December)

| Verification | Observed result | Scope |
|---|---|---|
| Product regression CI | 97 Python passed, 32 skipped; 101/101 Node passed | Earlier product revision; private model tests excluded from public CI |
| Research CI | 1,172 passed on each of Python 3.11 and 3.12 | Earlier combined revision; same suite, not 2,344 unique tests |
| Extended Chromium | PASS | 13 routes, three widths, report comparison, exact navigation, task history and temporary local HTTP streams |
| Public smoke | PASS, v3.9.0, 13 routes | Analysis, historical models, replay; optional public live probe not run |
| PR #158 and post-merge CI | Product, Research, Chromium SUCCESS | Combined repository at merge commit bf2d7465a2961398e5be50726ad1f1f4dea1d13f; merge tree matched tested tree |

[Product regression](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/actions/runs/48712826079) · [Public smoke](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/actions/runs/48712843885) · [Combined PR](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/pull/158) · [Post-merge Product](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/actions/runs/48714956938) · [Post-merge Research](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/actions/runs/48714956982) · [Post-merge Chromium](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/actions/runs/48714956926).

The website is hosted separately on Render; merge to main does not by itself establish a new public deployment. These are software checks using scoped historical or synthetic inputs, not evidence of physical vehicle performance, independent EV acceptance, or production security certification.

## 7. Discussion and limitations

The positive results support further task-specific investigation of EV telemetry and maintenance indicators, while the negative comparisons establish where candidate modeling does not improve a baseline. Neither outcome proves a general physical fault predictor. Source-separated evidence prevents an artificial single-vehicle history and protects interpretation of event probabilities and uncertainty.

Master Plan G1–G4 include ten executed research branches. Data completeness and independent scientific acceptance remain open. G5/G6 engineering acceptance covers the declared Linux archive scenario documented in Sections 6.4 and 6.6; all ten studies and component C1–C6 deliverables are reconciled within research scope. Broader source coverage, compatible independent EV fault outcomes, field-calibrated warning policy, Windows process-tree cleanup and physical deployment retain their recorded limitations. The November transcript remains historical evidence; the December runs have their own preserved summaries and hashes.

## 8. Conclusion

HealthCar establishes a five-domain research workflow and a reproducible offline evidence prototype for health monitoring and predictive maintenance. Its principal contributions are a transparent record of model-versus-baseline outcomes, source-separated validation, a task-aware common output representation, deterministic playback and auditable warning reports, and an offline interactive research dashboard with automated browser checks. The next scientific step is independent evaluation using compatible physical EV evidence with confirmed fault outcomes; the integrated source-to-model path now has scoped engineering acceptance, reproducibility and fault-recovery evidence. These remaining requirements must not be replaced by synthetic engineering test counts.

## 9. Reproducibility and primary project evidence

Reproduce the table audit with `python scripts/audit_component_metric_tables.py`. The separate `scripts/preflight_external_ev_cohort.py` tool validates manual admission claims only. For the full declared Linux archive workflow, obtain the original SHA-pinned packages listed in `components/research_packages.json` and run `python scripts/replay_g5_research_workflows.py --packages-dir <original-archives> --output-dir <fresh-directory>` in the documented environment. The original third-party archives are not bundled. Do not run against unknown or altered source archives. The alternative verified uninterrupted replay is `python scripts/verify_combined_pinned_runtime.py --packages-dir <original-archives> --output-dir <fresh-directory> --reference reports/g5_source_scenario_20261204/clean_checkout_replay.json --workers 4` on the documented Linux Thrift/Snappy environment. Tables and figures are derived from versioned experimental reports; revising this academic report does not itself execute models. Section 6.6 records the new executed replay separately from historical evidence.

### Project evidence index

- [M01 Master Plan](BDAPP_MASTER_PLAN_STATUS_20261208.md), [M03 metrics](BDAPP_RESEARCH_METRICS_AUDIT_20261208.md), [M04 battery](BDAPP_BATTERY_VALIDATION_M04_20261208.md), [M05 scientific evidence](BDAPP_COMPONENT_SCIENTIFIC_CLOSURE_M05_20261208.md).
- [Archived Inverter metrics](../reports/g5_source_scenario_20261204/inverter_heldout_metrics.json), [Thermal intervals](../reports/g5_source_scenario_20261204/thermal_calibration_intervals.json), [Charging A](../reports/g5_source_scenario_20261204/charging_current_heldout_metrics.json), [combined timing](../reports/g5_source_scenario_20261204/combined_workflow_timing.json).

- [Master Plan v2.0 closure ledger](BDAPP_MASTER_PLAN_CLOSURE_20261201.md)
- [Component milestones](COMPONENT_MILESTONES.md) and [task contract](COMPONENT_RESULT_API.md)
- [Battery](../components/battery/README.md), [Motor](../components/motor/README.md), [Inverter](../components/inverter/README.md), [Thermal](../components/thermal/README.md), [Charging](../components/charging/README.md)
- Battery development PRs [#37](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/pull/37), [#38](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/pull/38), [#39](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/pull/39)
- [Python warning replay](BDAPP_PYTHON_WARNING_REPLAY_20261201.md), [report verification](BDAPP_REPORT_INTEGRATION_PERFORMANCE_20261201.md), [load and recovery](BDAPP_LOAD_RECOVERY_20261201.md)
- [RC1 verification ledger](BDAPP_RELEASE_CANDIDATE_20261201.md), [Research CI](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/actions/runs/46554497883), [Browser CI](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/actions/runs/46554497713)
- [Offline dashboard](../demo/bdapp/index.html), [demo guide](../demo/bdapp/README.md)

### Primary dataset references (as recorded in project source passports and component reports)

1. Saha, B. and Goebel, K. (2007). NASA battery data set, NASA Prognostics Center of Excellence. [NASA PCoE data](https://www.nasa.gov/intelligent-systems-division/discovery-and-systems-health/pcoe/pcoe-data-set-repository/). CALCE battery research data: [University of Maryland CALCE](https://calce.umd.edu/battery-data).
2. Zhang et al. Realistic fault detection of Li-ion battery via dynamical deep learning approach. NC2023 data DOI [10.6084/m9.figshare.23659323.v1](https://doi.org/10.6084/m9.figshare.23659323.v1).
3. Lessmeier, Kimotho, Zimmer and Sextro (2016). Condition monitoring of bearing damage in electromechanical drive systems using motor current signals. [Paderborn Bearing DataCenter](https://mb.uni-paderborn.de/kat/forschung/bearing-datacenter). Nectoux et al. (2012), PRONOSTIA / IEEE PHM 2012 Challenge; exact mirror commit retained in Motor report.
4. NASA IGBT Accelerated Aging. [NASA dataset](https://data.nasa.gov/dataset/insulated-gate-bipolar-transistor-igbt-accelerated-aging); original protocol and archive SHA in Inverter report.
5. TUMFTM electric vehicle UDS dataset. [Source repository](https://github.com/TUMFTM/electric-vehicle-uds-dataset); original commit 6bac2936e280b2d7f45607e5cb624a18b41b3faa.
6. Li et al. (2026), controlled charging response, [OSF 94gkc](https://osf.io/94gkc/). Zhang et al. (2025), A high-resolution electric vehicle charging transaction dataset with multidimensional features in China. DOI [10.1038/s41597-025-04982-1](https://doi.org/10.1038/s41597-025-04982-1), data DOI [10.6084/m9.figshare.28182251.v3](https://doi.org/10.6084/m9.figshare.28182251.v3).
7. BMW i3 source mirror and INL vehicle capacity reports: original retrieval provenance and exact report identities are retained in Battery source manifests and the INL evidence report. Do not invent bibliographic details where the project source does not supply them.

**Submission note:** This is the English final academic report candidate, grounded in versioned project evidence, not an instructor-approved submission. Course rubric, authorship/title-page details and citation-style formatting remain to be confirmed. The cited source records do not establish new training or independent physical-EV acceptance.


## 10 December — continuous F07 execution update

The committed final runner completed in one uninterrupted invocation on all five SHA-verified original archives (exit 0). All 18 source stream hashes, both NASA policy CSV hashes, 560,329 Charging A/B outputs and 22 SQLite histories passed. All 22 rollback checks passed. The archived computational workflow took 105.83 s; approximately 109.93 s from output directory creation to the final receipt, including the bridge and journal audit. [Continuous F07 evidence](../reports/f07_continuous_final_run_20261210/README.md). This supersedes earlier statements that continuous execution or the positive source bridge run remains open; full G5/G6 scientific acceptance and independent EV validation remain open; the subsequent scoped early-interruption and fresh-restart check is documented below. Earlier separate-run evidence is historical.


## 10 December — controlled interruption and recovery

The actual F07 process group was interrupted with SIGKILL during source replay after the first verified stream (exit -9). No final or workflow receipt was published, no non-zombie process in the group remained, and reusing the incomplete directory was rejected (exit 1). A fresh invocation of the unchanged CLI on the original five ZIPs completed in 105.18 seconds (exit 0), with identical source/companion evidence and 22/22 matching per-journal digests. [Recovery evidence](../reports/f07_interruption_recovery_20261210/README.md). PASS_SCOPED for this early-interruption and fresh-restart scenario; not an in-place resume, exhaustive stage-failure test, or power-loss test. Full scientific G5/G6 and independent field EV validation remain false.


## F16 — academic release reconciliation (10 December 2026)

Ten A/B studies executed; the declared Linux archive scenario has PASS_SCOPED engineering evidence. F07: five original ZIPs, 18/18 streams, 10,957 source results, 7,136 NASA policy rows, 560,329 Charging runtime results and 22/22 journal histories and rollback checks. Earlier continuous computational replay (11 December, tested d7b62c8): 138.59 s for the computational workflow; bridge and journal audit also passed, but total wall-clock time was not instrumented. Historical 10 December: 105.83 s computation, approximately 109.93 s including bridge and journal audit; early interruption and clean restart: 105.18 s, matching 22 journal digests. These are archived, source-separated runs, not live vehicle latency.

Battery A v14 development recall: 63.33/62.50/66.67%, below the 70% gate in all profiles. Charging B retrospective 19-post holdout: 35,372 test sessions, Brier 0.07425124 vs 0.08002927 history baseline (7.22% skill), AUC 0.77103714; not an independent network, cold start or physical fault label.

F11–F15 merged: retained-tree verification (#102), external admission (#103), frozen-score evaluation (#105) and descriptive uncertainty (#106). F13 outreach requests sent for AITO and Caltrans; no eligible independent data or new scores established. The new utilities cannot prove source independence or scientific acceptance. Legacy _009 retained-tree reattestation remains unexecuted. No full G5/G6 or deployment acceptance is claimed.

See the [F16 release matrix](BDAPP_F16_ACADEMIC_RELEASE_20261210.md) and [F15 review](BDAPP_F15_SCIENTIFIC_REVIEW_20261210.md). The existing PowerPoint binary and confirmed course-specific midterm feedback remain separate delivery work.


## 11 December — final delivery status

The research work and integrated web product are documented in the [current Master Plan reconciliation](BDAPP_MASTER_PLAN_RECONCILIATION_20261211.md). The updated academic report preserves all original comparisons, including negative outcomes, and keeps the new provenance audits and software acceptance separate. Final PowerPoint, confirmed midterm questions and accurate student contribution statement remain delivery tasks. No unsupported authorship or new model training claim is introduced. Full scientific G5/G6, independent physical EV validation, model hosting approval and instructor acceptance remain open.


## 11. Subsequent source audits and engineering evidence — 11 December 2026

These are separate follow-up results, not replacements for Section 4 frozen model comparisons. See the [primary-source evidence matrix](BDAPP_PRIMARY_SOURCE_AUDIT_MATRIX_20261211.md) and [27-task decision ledger](BDAPP_P0_P3_STATUS_20261211.md).

| Domain | New verified evidence | Remaining limitation |
|---|---|---|
| Motor A | 12 Paderborn archives, 960 MAT files, 952 retained, all 18 feature columns reproduced; 3 exact waveform duplicate groups within KA04, no cross-bearing exact groups. Matched duplicate sensitivity vibration macro F1 0.747879 to 0.766187. | Exploratory sensitivity only; no original model replacement or EV traction validation. |
| Motor B | 7,534 PRONOSTIA CSVs, 19,287,040 signal rows, 7,532 retained, feature parity; no exact waveform duplicates. | Mirror origin verified, not publisher-byte or physical EV attestation. |
| Inverter | Official NASA inner ZIP and historical cohort/task-card bytes match; independent CORA v1.1 lab dataset inventory: three MAT files and README match publisher sizes and MD5, 300,885,818 bytes. | CORA signal/clock QC pending; different stress regime and modified DUT2; no whole-inverter field validation or model transfer. |
| Thermal | 12,979,804 raw rows, 90,579 snapshots, 1,683 recording segments, 169,208 eligible targets; exact historical grid hash. Exploratory 120-second crossing: 30,568 evaluable origins, 23,823 unknown outcomes, zero positive test origins. | ROC-AUC and recall undefined; no validated manufacturer threshold, fault model or retrospective threshold tuning. |
| Charging A | 313 CSVs, 4,061,379 raw rows, 237,582 grid snapshots independently aligned; exact historical grid SHA. | No physical EV/EVSE identity or field fault validation. |
| Charging B | 441,077 raw / 441,072 valid sessions; exact historical prepared Parquet SHA on recheck and all ten independently reconstructed history fields. First mismatching digest retained, cause unknown. | Same historical network, reporting-time assumption; causal prefix feature prototype only, not trained or validated in-session prediction. |

Sources: [Motor A duplicate study](../components/motor/results/PADERBORN_DUPLICATE_SENSITIVITY_20261211.md), [CORA inventory run](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/actions/runs/48719127804), [Thermal crossing](BDAPP_THERMAL_THRESHOLD_CROSSING_20261211.md), [Charging B recheck](../components/charging/evidence/raw_preparation_B_recheck_20261211.json), [prefix protocol](BDAPP_CHARGING_PREFIX_PROTOCOL_20261211.md), [external source screen](BDAPP_MOTOR_INVERTER_EXTERNAL_SOURCE_SCREEN_20261211.md). CORA dataset citation: Perez-Farre et al., 2026, [data DOI 10.34810/DATA3204](https://doi.org/10.34810/DATA3204), [article DOI 10.1038/s41597-026-09034-w](https://doi.org/10.1038/s41597-026-09034-w). Three academic access inquiries sent with student authorization; no new independent data admission established.

Engineering: [final-stage failure matrix](BDAPP_FINAL_STAGE_FAILURE_MATRIX_20261211.md) includes seven controlled failures and four configuration tests; 1,211 tests passed separately on Python 3.11 and 3.12 at the cited revision. Two additional actual child-process interruption tests with synthetic canonical events passed in the merged warning-recovery CI ([run 48719899776](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/actions/runs/48719899776)). SQLite precommit rollback, postcommit persistence and latest-event retry are scoped evidence, not power-loss or external alert delivery acceptance. The [clean-revision attestation wrapper](../scripts/run_final_revision_attested.py) is merged, but a new five-original-archive execution on the final revision remains open. The 10 December actual-source F07 receipt remains historical. No raw third-party data, private messages or fitted models published by these follow-ups.

No manufacturer thresholds, full scientific acceptance, model hosting approval or independent EV deployment claimed. At that historical checkpoint, PRISMA full-text eligibility, actual instructor feedback, verified personal contribution and final PPTX remained separate delivery tasks. Final PPTX publication has since completed through #196; other limits and final rehearsal remain open.


### 11.1 External Battery source decisions

The [P0.1 decision matrix](P01_EXTERNAL_COHORT_DECISION_20261211.md) consolidates the additional executed source audits. Cao: 514 folders across seven ZIP central directories; 473 labels match folders (61 fault-coded, 412 normal-coded), with 41 unlabeled GIS folders. The separate 349,937,270-byte figure supplement passed CRC, and 48 workbook sheets received a bounded schema scan; full telemetry, dated outcome linkage and cross-release physical identity remain unresolved. TUM: 305,568,300-byte original archive, 29/29 publisher SHA-512 member checks, one documented defective VW ID.3 recording of 69,408 rows with 108 cell-voltage and 19 pack-temperature channels; no independently dated repair or adjudicated control cohort. Li V3: publisher MD5 verified, all 6,814 paired CSV members streamed; 3,407 voltage snapshots (50 x 14), 2,236 snapshots with nonzero cell labels, 2,896 nonzero cell-snapshot labels. No physical IDs, calendar time, current, SOC or temperature in released Li CSVs; the reported 99 vehicles refer to withheld raw data. None is admitted as an independent Battery A cohort. No external model scores or new model promotion; frozen v14 recall 63.33/62.50/66.67% remains below 70% in each profile. Original source access requests and the [data-owner attestation template](P01_DATA_OWNER_ATTESTATION_TEMPLATE.md) address remaining gaps. Temporary acquisition receipts are not permanent storage of original datasets.


## 11 December — latest scoped evidence reconciliation

[Current evidence snapshot](../reports/current_evidence_snapshot_20261211.json) consolidates nine retained receipts: 50 isolated estimator fit calls across five domains (including two Platt calibrator fits); Autosun 31,449 transactions and 31,448 in the duplicate sensitivity arm; Korean 72,856 rows; SFU 34,944 public session rows. The new charging sources do not provide an admitted compatible technical-termination cohort. These are receipt-level provenance and source-feasibility results, not new held-out scores, full historical fit attestation or independent field acceptance. Frozen research metrics remain unchanged. No new presentation binary exported by this text edit.


## 11 December — earlier continuous computational replay (P1.2)

[Continuous replay evidence](../reports/p12_continuous_replay_20261211/README.md): PASS_SCOPED on source revision `d7b62c8`; five verified original ZIPs, 18/18 source streams (10,957 records, 228 unavailable, 80 review flags and four original notifications), NASA 1,784 archived forecasts and 7,136 policy rows (two output hashes), Charging A 238 trials and 404,488 records, Charging B 92 posts and 155,841 records (560,329 combined; exact historical digest), and 22 SQLite journals. Computational workflow: 138.59 s, excluding uninstrumented bridge/journal wall-clock duration. The final receipt was emitted in one uninterrupted invocation. Independent numeric exit code and separate revision-bound wrapper execution were not captured. Earlier timing results remain historical, not controlled performance comparisons. Full G5/G6 and independent field validation remain false; no new model training or physical fault claims. The presentation binary has not been updated by this documentation increment.


## 11 December — extended retained-metric arithmetic (P1.5)

[Machine-readable audit and 11 source Git blobs](../reports/p15_extended_metric_arithmetic_20261211.json). BMW eight-trip weighted MAE 1.419557 V, pooled RMSE 1.872170 V, coverage 93.4186%, mean width 5.792430 V and six notices per 1.51944 evaluated hours (3.94881/h). These are residual notices, not physical fault false alarms. INL relative capacity MAE improvement 45.1494% on four VIN queries. Motor A bearing-balanced confusion masses independently reproduce vibration/current/fusion macro F1 0.747879/0.630972/0.619038, damage recall 79.375/77.856/51.659% and healthy-class FPR 29.696/50.208/26.982%; these are weighted laboratory classification measures, not event-level alert FPR. Motor B persistence mean-bearing RMSE 0.083457 and recalibrated coverage 84.10%, distinct from original selected-policy 81.8% coverage.

Inverter A/B pooled RMSE 0.165623/0.224170 V; mean-device RMSE 0.173518/0.228417 V. Mean-device coverage 80.899/89.693% differs from pooled 84.566/90.304%; preserve original group weighting. Thermal interval hit counts reconstructed from retained coverage and row totals: 46,171/51,709, 41,621/46,704, 35,938/40,227 and 28,085/30,568 at 10/30/60/120 s. Maximum Thermal calibration burden 1.4233 episodes/evaluated hour versus budget 2. Charging A retained coverage 95.3086%, mean interval width 0.379247 A, macro-trial relative gain 1.53609%; maximum calibration burden 0.811329 episodes/evaluated minute versus budget 1. Charging B known-post temporal test: documented TP 7,548, FP 7,237, FN 10,306 and inferred TN 130,750 from 155,841 records, yielding precision 51.0517%, recall 42.2762%, FPR 5.2447%. The calibration alert fraction 8.7999% and test alert fraction 9.4872% are not FPR. The event is recorded technical termination, not physical fault. CALCE online interval widths are 3.244/1.839/1.543 times source-fixed widths at +1/+5/+10 cycles in the retained earlier policy comparison; do not conflate this policy with the later rolling-transfer study.

This increment recalculates aggregates from retained group metrics and documented counts. It does not independently rescore raw predictions, reconstruct Brier/AUC/ECE from probability rows, verify all interval endpoints, change thresholds, or close scientific acceptance.

## 11 December — consolidated literature review

[Two-pool PRISMA-style rapid evidence map](../reports/f08_prisma_literature_20261210/CONSOLIDATED_REVIEW_20261211.md): 40 initial captured records, 25 screened, 17 descriptively retained; separate capped Crossref search 75 captured, 73 unique DOIs, 21 candidates for retrieval, seven accessible texts with selected sections inspected, six scoped retentions, one empirical-scope exclusion and 14 unresolved decisions. Bibliographic crosswalk gives a working 98-record inventory; 23 descriptive retentions include 15 accessible article texts inspected in part. No claim of 23 full-text included studies or independent cohorts. Prior integrated EV monitoring exists; the contribution is the specific task-aware, baseline-aware, reproducible HealthCar integration, not first-ever integrated monitoring. Full systematic review, formal risk-of-bias assessment and field scientific validation remain open.


## 11 December — consolidated evidence integration

[Revision-attested offline replay](../reports/p12_cb3429b_attested_full_20261211.md): exit 0, 106.50 s, five archives, 18 streams, 560329 Charging results, 22 journals; tested cb3429b, not post-#192 current code. [Charging research increment](../docs/BDAPP_CHARGING_RESEARCH_INCREMENT_20261211.md): exploratory temporal results and synthetic engineering checks; no accepted measured-prefix model or independent network. [INL/v14 reconstruction](../reports/p15_inl_individual_reconstruction_20261211.md) and [selected Thermal/Charging audit](../reports/p15_thermal_charging_selected_audit_20261211.md) corroborate retained metrics; overlapping observations must not be summed. [Public and browser evidence](../reports/p27_defense_product_acceptance_20261211.json): public 13 routes and 10 additional checks passed, separate isolated Chromium workflow passed; public live not run, deployed commit not independently confirmed. [Local PPTX literature update](../docs/BDAPP_DEFENSE_LITERATURE_SYNC_20261211.md) documents the local binary, not repository publication. No scientific promotion or full acceptance.


## Earlier verified defense evidence — post-UTC-fix replay (slide snapshot)

[Latest post-UTC-fix revision-attested replay](../reports/p12_8fb6d4a_attested_full_20261211.md): exact clean revision `8fb6d4a`, exit 0, 164.24 s end-to-end (156.75 s computational workflow), five original archive hashes unchanged, 18/18 source streams, 10,957 source records, NASA 7,136 policy rows and 2/2 output hashes, 560,329 Charging A+B records, 22/22 journals with independent SQLite integrity and canonical event hash checks. Subsequent fcb12cc Research CI and P1.5 evidence consistency passed, but are not a new full archive replay. Earlier timings remain historical and not controlled speed comparisons. Full G5/G6 and independent field validation remain false. [Latest local PowerPoint alignment](../reports/p15_final_defense_alignment_20261211.json): 10 slides, 600-second allocation, render and overflow PASS; expanded rapid evidence map (115 captured occurrences, 98 working records, 23 descriptive retentions, 15 article texts inspected in part, 14 unresolved); exact updated binary subsequently published through #196; actual rehearsal and final instructor approval open.


## 12 December — auxiliary research evidence and defense reconciliation

The [later research addendum](BDAPP_DEFENSE_RESEARCH_ADDENDUM_20261212.md) accompanies, rather than replaces, the frozen 11 December deck. The original ten task comparisons and source-specific evaluation protocols above are unchanged. The following investigations are supplementary, not independent scientific acceptance.

- Battery: [Purdue supplement mapping](../reports/p01_purdue_supplement_mapping_20261212.json) identifies previously investigated EVBattery and Tsinghua/Zhang corpora, not a new independent source. [Owner census](BDAPP_P01_BATTERY_OWNER_FEASIBILITY_20261212.md) passed 14 synthetic checks without inspecting owner data; v14 recall remains below 70% for each profile.
- Motor and inverter: [CORA motor bridge](BDAPP_P05_CORA_BRIDGE_CLASSIFIER_RESULTS_20261211.md) fusion macro-F1 0.6708 on 39 complete same-bench records; [CORA held-out DUT](BDAPP_P06_CORA_HELDOUT_DUT_PROTOCOL_20261211.md) ridge MAE 24.27% worse than persistence across 7,566 forecast origins. Neither establishes independent traction-system validation.
- Thermal: [McMaster forecast](BDAPP_P07_MCMASTER_FORECAST_RESULTS_20261212.md) equal-run ridge MAE 0.647830/0.615833 C for endpoint/peak at 120 s. [Warning replay](../reports/p07_mcmaster_warning_policy_20261212.json) union detects 33/36 positive windows, with 30 false-positive windows among 3,369 negative windows (91.667% recall, 0.890% FPR). All policies detect the same three attributable sampled crossings; one run has FPR 19.565%. This is a same-pack retrospective experiment, not physical failure detection, OEM inverter-inlet threshold evidence, or independent testing. The original TUM complete test spans contain zero positive reference-crossing origins.
- Charging: [Autosun prefix-label experiment](BDAPP_P08_AUTOSUN_MEASURED_PREFIX_LABEL_PROTOCOL_20261211.md) and [threshold transfer](../reports/p08_autosun_threshold_transfer_20261212.json) evaluate a released retrospective binary label, not original future technical termination. At 5/10/15 min, pooled recall 55.842/57.974/60.086%, FPR 10.222/10.069/10.083%; none satisfies both numeric goals. No verified event/receipt clocks or independent network.

No model or warning policy promoted. P0 ledger remains six PARTIAL, two WAITING_ACCESS, one NOT_ACCEPTED, one DONE_REVIEW. Full G5/G6, independent field acceptance and production certification remain false. Rehearsal, actual midterm questions, contribution confirmation and instructor review remain open.

## Current defense submission references

[Final published PowerPoint](HealthCar_BDAPP_Defense_Final_20261211.pptx), [submission guide](BDAPP_SUBMISSION_GUIDE.md), [exact-checkout replay 92.58 s end-to-end](../reports/plan_audit_replay_20261211/README.md), [subsequent source-kit replay 102.44 s computational workflow](../reports/defense_source_kit_replay_20261211/README.md). These are revision- and timing-scope-specific; no controlled speed comparison, no independent validation. Additional [Battery freeze](../reports/battery_a_frozen_candidate_20261211/README.md), [Cao comparability](BDAPP_CAO_NC2023_COMPARABILITY_20261211.md), and [CORA signal QC](../components/inverter/evidence/CORA_RAW_INVENTORY_20261211.md) do not change original model outcomes or acceptance flags.

## 12 December — later Battery evidence and public defense check

The [five-component evidence crosswalk](BDAPP_FIVE_COMPONENT_DEFENSE_STATUS_20261212.md) reconciles the original ten studies and subsequent auxiliary evidence. In the [Li V3 calibration experiment](BDAPP_P01_LI_V3_ROBUST_CALIBRATION_RESULTS_20261212.md), worst-training-block calibration at a 10% budget produced pooled snapshot recall 82.69%, FPR 7.86%, and mean within-block ROC-AUC 0.9526; four of five blocks met numerical goals. Block 4 FPR was 12.12%; no policy met all goals in every block. The 3,407 released voltage snapshots are previously exposed, with unverified physical vehicle identity and chronology. These metrics are not original Battery A results or independent failure prediction. Original v14 recall remains below its target. [Evidence freeze](BDAPP_P01_LI_V3_EVIDENCE_FREEZE_20261212.md).

The frozen [RC4 academic submission](BDAPP_RC4_SUBMISSION_INDEX_20261212.md) is unchanged; this report is a later main-branch addendum. Public v3.9.0 [HTTP recheck](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/actions/runs/48833687731) passed 13 routes and available historical inference/replay. The [public Chromium recheck](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/actions/runs/48833687669) passed six guided steps at 1440 and 390 px, with zero page errors and observed startup 0.445/0.444 s. The [prior timeout](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/actions/runs/48833141877) is retained, root cause unconfirmed. These checks do not establish latency guarantees, independent field validation, live sessions, cloud accounts, populated alert ordering or private model hosting. No new training, full archive replay or model promotion.

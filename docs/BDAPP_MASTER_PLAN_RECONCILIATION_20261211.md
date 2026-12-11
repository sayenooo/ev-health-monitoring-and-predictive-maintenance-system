# BDAPP — Master Plan and five-subplan reconciliation, 11 December 2026

This is a documentation crosswalk using the existing six-plan audit of 8 December, F06/F16 and the ten-task capability registry, supplemented with the 11 December evidence. It is not a fresh direct reading of all six original PDFs, a new archive run, or a change to scientific acceptance. Original requirements and frozen decisions remain unchanged.

## Master Plan

| Gate | Research disposition | Full target / evidence |
|---|---|---|
| G1 | COMPLETE_RESEARCH | Five domains, ten A/B task cards |
| G2 | PARTIAL | Five archive hashes and passports; new Battery provenance evidence below; independent outcomes and channels remain missing |
| G3 | PASS_SCOPED | Common result contract, source-specific clocks, isolated histories and unavailable states |
| G4 | 10/10 EXECUTED | Not all utility, calibration or transfer gates passed |
| G5 | PASS_SCOPED | Five-archive F07 continuous execution, 18/18 hashes, 10,957 outputs, separate 7,136 NASA and 560,329 Charging results |
| G6 | PASS_SCOPED | 22/22 histories and rollback; controlled early interruption and clean restart; separate product CI and public smoke. Full field acceptance and legacy _009 reattestation open |

Source: [six-plan crosswalk](BDAPP_RESEARCH_SCOPE_CLOSURE_20261208_RU.md), [F06](BDAPP_F06_FINAL_ACCEPTANCE_20261210.md), [F16](BDAPP_F16_ACADEMIC_RELEASE_20261210.md), [registry](../plans/capability_registry.csv). Continuous F07 105.83 s computation / approximately 109.93 s with journal; not live latency.

## Five subplans — A and B

| Subplan | A: monitoring | B: predictive maintenance | Next scientific gate |
|---|---|---|---|
| Battery | BMW voltage Ridge 1.143 V vs candidate 1.420 V; v14 NC2023 recall 63.33/62.50/66.67%, all below 70% | NASA laboratory SOH; separate INL capacity MAE 2.304 vs 4.200 Ah on 4 VINs | Independent compatible physical EVs, dated events, 8-VIN capacity target and frozen procedure; primary-source qualifications below |
| Motor | Paderborn vibration F1 0.748; joint bearing/regime 0.647 | +300 s smoothing 2.64% gain below 5%; persistence retained | Independent traction motors, longitudinal target and warning calibration |
| Inverter | 1.9% gain below 5%; held-out budget exceeded | Persistence MAE 0.1234 V | Independent whole-inverter evidence, calibrated limits, degradation attribution |
| Thermal | 2.1% gain below 5%; four CUPRA Born | +30/60/120 s MAE gains 17.2/25.9/34.1%; +120 s evaluability 56.20% | Independent EV families, measured actuator/flow and documented failure/threshold-crossing outcomes |
| Charging | 1.54% gain below 5%; negative category holdout | Brier 0.08010 vs 0.09096; retrospective 19-post holdout 7.22% skill | New independent network, true report-time and physical EV/EVSE outcomes; session-start code is not physical fault |

All ten research branches executed; C1–C6 research work previously reconciled, C5 engineering scoped. No full subplan acceptance or aggregate EV health score inferred. Refer to original protocols rather than selecting a model retrospectively.

## New evidence on 11 December

- [Battery primary provenance](../reports/battery_primary_capacity_audit_20261211/README.md): 636 NASA discharge records matched revision-pinned mirror MAT fields at six decimals; official publisher ZIP unavailable. CALCE six official-linked archives: 5,662/5,662 numeric key matches, 152 workbooks, 1,767,528 input rows; four cells passed scoped guard, two had chronology ties. Two exact parsed-content duplicate groups account for 100 historical extraction records. Separate 5,562-record sensitivity subset retained original data and frozen policy; changes attributable to composition, not a stronger model. Full physical chronology and independent EV pack evidence remain open.
- [EVBattery targeted overlap](../reports/evbattery_targeted_recheck_20261211/README.md): 14 dataset1 suspect pairs, 12 with >=1 matched released session, 9 with >=3. All remain suspect; physical identity and dates unresolved. Dataset2 has one published positive and unknown independence. Dataset3 known overlap excluded. No source admitted.
- [NC2023 conditional response](../reports/nc2023_shared_conditional_response_20261211/README.md): 0/6 numeric passes, following 0/12 ablation passes. No promotion; stop repeated sweeps on disclosed cohorts.
- [Thermal receipt](../product/THERMAL_FULL_HELDOUT_20261211.json): 7,629 CUP2 +120 s archived-feature recomputations, maximum discrepancy 7.11e-15 °C. [Charging receipt](../product/CHARGING_FULL_HELDOUT_20261211.json): 155,841 historical B probabilities, maximum discrepancy 2.22e-16, zero policy mismatches with reported_at=end assumption. These are recorded local receipts, not new execution here or field calibration.
- [Hosting gate](../product/MODEL_HOSTING_REVIEW.json): private Thermal/Charging fitted models not approved for redistribution or hosted inference. Public archive-only metadata stays distinct.

## Product acceptance

[PR #158](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/pull/158) merged at `bf2d7465a2961398e5be50726ad1f1f4dea1d13f`; merge tree matches the tested combined tree. Product, Research and Chromium PR checks [48714503019](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/actions/runs/48714503019), [48714503092](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/actions/runs/48714503092), [48714502930](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/actions/runs/48714502930) passed. Public smoke [48712843885](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/actions/runs/48712843885) passed v3.9, 13 routes; public live probe not run. Earlier product Python 97 passed /32 skipped and Node 101/101; research 1,172 passed on each Python 3.11/3.12 at earlier integration revision. Do not add repeated suites as unique tests. Post-merge Product CI passed at observation; post-merge Research and Chromium still running. Public site remains on the separate Render product deployment; do not imply it deploys main automatically.

## Remaining priorities before defense (17 December)

1. Confirm post-merge checks and final academic document/slide consistency.
2. Replace historical PowerPoint and align all numbers to the specific study, horizon and split. Use the 600-second outline and verified product demo; avoid ambiguous universal accuracy.
3. Confirm actual midterm feedback and personal contribution with the student; only organization of work has been explicitly supplied as an individual contribution in the conversation. Do not invent roles or claim AI-generated work was independently implemented by the student.
4. Reattest legacy _009 retained trees only if accessible; preserve missing evidence as OPEN.
5. Obtain independent data and adjudication for scientific targets, or report blocked gates honestly. No new scoring of suspect cohorts or unsupported source substitution.
6. Maintain model hosting restrictions, source attributions, and separation of simulated, historical laboratory and field data.

Academic research prototype suitable for defense preparation; full G5/G6, independent EV validation, production approval and instructor acceptance remain open. PRISMA-style rapid evidence map (40 captured / 25 screened / 17 retained) is not an exhaustive systematic review. No new training or experimental execution in this document.

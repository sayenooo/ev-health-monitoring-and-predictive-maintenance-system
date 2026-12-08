# HealthCar BDAPP — M01 Master Plan status audit

> Historical review. For the later 8 December research-scope closure, completed follow-up experiments and remaining field/engineering gates, see [current closure](BDAPP_RESEARCH_SCOPE_CLOSURE_20261208_RU.md). No global acceptance flags are changed.
Date: 8 December 2026. Reviewed main: `9b25cf1d0551179f06269a3ebf72ba7893570355` (6 December). Scope: documentation reconciliation, not new model execution, threshold selection, or scientific acceptance.

## Decision
All five domains and ten A/B studies have executed research. G5/G6 engineering acceptance is complete **only for the declared Linux archive research scenario**, as recorded in the [6 December acceptance review](../reports/g5_source_scenario_20261204/acceptance_review.md). Global full-acceptance and independent physical-EV validation flags remain false. Master Plan v2.0 permits a bounded research prototype with open capabilities; do not substitute a percentage or claim universal vehicle diagnosis.

## Master Plan gates

| Gate | Status at reviewed revision | Evidence | Remaining criterion |
|---|---|---|---|
| G1 — tasks | Research definition established | [Ten tasks](../plans/capability_registry.csv), [task cards](BDAPP_PLAN_AUDIT_20261202_RU.md) | Confirm course-specific rubric; keep task-level criteria |
| G2 — data | Source audits documented, scoped original-archive execution demonstrated | [Five passports](BDAPP_PLAN_AUDIT_20261202_RU.md), [package registry](../components/research_packages.json), [combined replay](../reports/g5_source_scenario_20261204/combined_workflows_replay.json) | Independent compatible field cohorts, missing signals and dated outcomes; historical _009 reattestation separate |
| G3 — infrastructure | Implemented for declared scenario | [Result contract](COMPONENT_RESULT_API.md), [acceptance review](../reports/g5_source_scenario_20261204/acceptance_review.md) | Broader source contracts and field warning policy |
| G4 — experiments | 10/10 executed; useful improvement is task-specific | [Research report](BDAPP_FINAL_RESEARCH_REPORT_20261201.md), [task registry](../plans/capability_registry.csv) | M03 metric completeness, group errors, intervals and applicable alert metrics; M04/M05 independent science |
| G5 — integration | PASS_SCOPED, Linux archive prototype | [PR #44](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/pull/44), [combined replay](../reports/g5_source_scenario_20261204/combined_workflows_replay.json) | Broader source coverage; original five-package canonical _009 receipt is not reattested by this scenario |
| G6 — system verification | PASS_SCOPED, Linux archive prototype | [Acceptance review](../reports/g5_source_scenario_20261204/acceptance_review.md), [recovery](../reports/g5_source_scenario_20261204/full_companion_fault_recovery.json), [timing](../reports/g5_source_scenario_20261204/combined_workflow_timing.json) | Field warning calibration, independent physical-EV validation, broader sessions; Windows process-tree and physical-phone limitations |

## Ten task decisions

| Task | Executed research result | Integrated scenario path | Scientific boundary |
|---|---|---|---|
| Battery A | BMW candidate MAE 1.420 vs Ridge 1.143 V; v11 recall 70/56.25/66.67%; v13 brand2 62.50%, brand3 77.78% | BMW voltage runtime, electrical Ridge | NC2023 known development EVs; v11–v13 draft, no promotion; independent fault outcomes and brand2 recall open |
| Battery B | NASA +1 cycle MAE 0.4687 vs persistence 0.5660 pp (equal to drift); INL 2.304 vs 4.200 Ah | NASA SOH companion | CALCE and INL separate; not live pack SOH or failure date |
| Motor A | Paderborn macro F1 vibration/current/fusion 0.748/0.631/0.619 | Bearing condition | Laboratory, not traction-motor transfer |
| Motor B | PRONOSTIA +300s MAE 0.04732 vs 0.04069, coverage 81.8% | Persistence vibration forecast | Negative ML comparison; not RUL |
| Inverter A | Vce MAE 0.1240 vs 0.1265 V, below 5% gate | Conditional Vce, Ridge | Four laboratory IGBT devices, not complete inverter |
| Inverter B | Persistence selected, MAE 0.1234 V | +60s Vce persistence | Not field failure risk |
| Thermal A | 0.286 vs 0.292 °C, below 5% gate | Coolant inlet monitoring | No cooling-fault labels or verified pump/fan diagnosis |
| Thermal B | MAE improvement 17.2/25.9/34.1% at 30/60/120s | Random forest delta temperature forecast | Four CUPRA Born; no validated overheating threshold or cooling failure |
| Charging A | 0.1083 vs 0.1100 A, below 5% gate | Current monitoring and +0.1s expectation | Controlled disturbances, not field fault diagnosis |
| Charging B | Brier 0.08010 vs 0.09096; precision/recall 51.1/42.3% | Frozen session-risk companion | 155,841 test sessions, 92 known stations; not physical failure probability |

All ten rows retain executed_research in the [registry](../plans/capability_registry.csv). Runtime support does not certify each scientific criterion. For C1–C6 in each subplan: C1/C2 are documented in the prior audit; C3/C4 experiments exist with the boundaries above; C5 is accepted only in the declared scenario; C6 reports exist but metric completeness and final academic review remain open. Retain the original plan PDFs and historical ledgers.

## Verified engineering evidence (recorded, not rerun in M01)

- [Source results](../reports/g5_source_scenario_20261204/source_results.md): 18 streams, 10,957 records; defense outline reports 10,729 available, 228 unavailable, 80 review flags and 4 original notifications.
- [Combined replay](../reports/g5_source_scenario_20261204/combined_workflows_replay.json): 7,136 NASA policy/evaluation rows and 560,329 Charging runtime rows, separate from the 10,957 source results. Repeated output identity documented; receipt metadata can differ.
- [Timing](../reports/g5_source_scenario_20261204/combined_workflow_timing.json): 433.474596 s, Linux/Python 3.12.16/AMD EPYC 9V74; not live vehicle latency.
- [Recovery](../reports/g5_source_scenario_20261204/full_companion_fault_recovery.json): 430.119786 s; output hashes reproduced; failures stop final publication. Prior local 931 tests passed (transient log expired); 91 dashboard logic checks.
- [Post-merge research CI](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/actions/runs/47629148353) passed on fa0160a5c91d6ba697cd31583c826eb803580b61. Browser and research checks on c2275933f184294c973a99e8396a906a071f5bd0 are recorded in acceptance review. These runs do not certify this documentation change.

## Remaining delivery work

M02: classify 20 open PRs at audit time, distinguishing superseded engineering patches, research-only evidence and actual blockers. Do not merge all stacked drafts or promote models using outer outcomes.
M03: audit applicable RMSE, interval width/coverage, per-group errors, event metrics and warning burden; missing labels mean unsupported, not zero.
M04/M05: independent physical-EV research and task-specific scientific closure; keep existing gates, preserve negative results and select baselines according to frozen protocols.
M06: reconcile legacy _009 separately and remaining scope limits; do not imply the original canonical 12-step replay has been newly reattested.
M07–M09: finalize academic report, dashboard walkthrough and synchronize the existing PowerPoint with the updated [outline](BDAPP_DEFENSE_OUTLINE_20261201.md); confirm course rubric/duration.

M01 changes documentation only. No source archives, frozen outputs, weights, thresholds, test code or acceptance flags are changed. Historical 1/2 December files are retained as dated evidence. No fresh training, archive replay or independent field evaluation was performed for this audit.

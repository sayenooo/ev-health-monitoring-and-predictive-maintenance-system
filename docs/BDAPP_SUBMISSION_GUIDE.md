# HealthCar submission guide

Submission date is 17 December 2026. The confirmed deliverables are the GitHub repository, a demonstration website, and an English ten-minute presentation containing the website link. AI assistance is permitted.

## Review order

| Material | Location |
|---|---|
| Research report | [English report](BDAPP_FINAL_RESEARCH_REPORT_20261201.md) |
| Original governing plan | [Master Plan v2.0](../plans/00_master_plan.pdf) |
| Five component subplans | [Battery](../plans/01_battery_subplan.pdf), [Motor](../plans/02_motor_subplan.pdf), [Inverter](../plans/03_inverter_subplan.pdf), [Thermal](../plans/04_thermal_subplan.pdf), [Charging](../plans/05_charging_subplan.pdf) |
| Ten-task traceability | [Capability registry](../plans/capability_registry.csv), [strict ML audit](BDAPP_F01_F02_ML_ACCEPTANCE_20261210.md) |
| Executable demo application | [Product code and local setup](../product/README.md), [demo walkthrough](../product/DEFENSE_DEMO.md) |
| Offline evidence dashboard | [Dashboard](../demo/bdapp/index.html), [guide](../demo/bdapp/README.md) |
| Reproduction | [Final run guide](BDAPP_FINAL_RUN_GUIDE_20261210.md) |
| Verification evidence | [11 December logs and receipts](../reports/verification_20261211/README.md) |
| Data acquisition and open work | [Current status](BDAPP_RECHECK_AND_ACQUISITION_20261211.md) |
| Presentation | [Defense outline](BDAPP_DEFENSE_OUTLINE_20261201.md), [historical PPTX requiring final reconciliation](HealthCar_BDAPP_RC1_Defense.pptx) |

## Research interpretation

Ten A/B studies were executed. The declared Linux archive scenario has scoped engineering acceptance. Full scientific G5/G6 and independent physical-EV validation remain open.

- Battery A v14 recall is 63.33%, 62.50%, 66.67%, below the 70% requirement in all three exposed development profiles.
- Battery B has a positive INL reference-capacity result on four VINs. NASA equals drift at +1 cycle and has higher error at +5/+10 cycles. Battery B acceptance remains partial.
- Motor A has positive matching mean-fold F1 comparisons for vibration and fusion. Its pooled F1 uses a different aggregation. Traction-motor transfer remains open.
- Motor B and Inverter B retain persistence. Inverter A, Thermal A and Charging A fall below their improvement criteria.
- Thermal B passes its MAE comparison at 30/60/120 seconds. Coverage and future-outcome availability remain explicit limitations.
- Charging B passes the Brier comparison for session-start technical termination risk. Independent-network and within-session prediction remain open.

## Confirmed personal contribution

The student confirmed responsibility for organizing the project work. Suggested defense wording follows.

> My contribution was organizing the project work.

Additional claims about data preparation, coding, model development or evaluation require the student's confirmation. AI assistance is permitted by the assignment.

## Remaining submission items

- Confirm the final public website URL and verify its deployed revision.
- Reconcile and publish the final PowerPoint with the agreed slide order and website link.
- Add the actual questions and feedback from the midterm defense.
- Finalize personal-contribution wording using confirmed activities.
- Confirm whether questions are included in the ten-minute slot and the exact upload deadline.

The original plans govern research requirements. Archived checkpoints retain the results and counts of their own revisions.

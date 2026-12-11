# HealthCar — remaining work P0–P3 (11 December 2026)

Current decision ledger, supplementing the [Master Plan crosswalk](BDAPP_MASTER_PLAN_RECONCILIATION_20261211.md), [primary-source matrix](BDAPP_PRIMARY_SOURCE_AUDIT_MATRIX_20261211.md) and original six plans. Historical reports and frozen metrics remain unchanged. PASS_SCOPED means a bounded research/engineering outcome, not scientific field acceptance. These 27 remaining tasks are not a percentage of total project completion.

## P0 — scientific acceptance

| ID | Task | Status | Evidence / blocker |
|---|---|---|---|
| P0.1 | Independent Battery fault dataset | PARTIAL | [Acquisition receipts](../reports/p01_alternative_source_acquisition_20261211.json): Xie, CALCE and RWTH physical archives acquired; auxiliary non-field-EV sources. [TUM verified receipt](../reports/p01_tum_field_defect_acquisition_20261211.json): 305568300 bytes, 29/29 SHA-512 members verified, 69408 rows of one documented defective VW ID.3, 108 cell-voltage and 19 pack-temperature channels. Cohort independence and independently dated repair outcomes not established; one positive insufficient, controls not adjudicated. Author and industry requests sent; no access confirmed. No independent passenger-EV cohort admitted. [Cao original remote inventory](../reports/p01_cao_remote_inventory_20261211.json): 7/7 ZIP central directories, 514 complete folders, 393 unique QAS folder IDs. [Primary aggregate label audit](../reports/p01_cao_label_coverage_20261211.json) SUCCESS run 48727643148: 473/473 exact folder-label matches (61 fault-coded, 412 normal-coded), 41 GIS unlabeled, no missing/orphan labels in DTI/QAS. Telemetry sample acquisition not executed in successful label-only run; no full Cao archives retained or verified. Individual fault dates and physical identity unresolved. AVILOO automatic ticket acknowledgement received, no substantive access decision. [Cao article supplement](../reports/p01_cao_fault_case_source_20261211.json) acquired 349937270 bytes, CRC PASS, six workbooks. [48-sheet bounded schema scan](../reports/p01_cao_fault_case_schema_20261211.json) SUCCESS; no explicit identity or calendar-date hints in inspected rows. Targeted small-table run 48729247627 failed on network download; no additional evidence. Identity/date linkage not verified. [Li V3 original acquisition](../reports/p01_li_v3_acquisition_20261211.json) SUCCESS: 20779637 bytes, publisher MD5 verified, 3407/3407 paired snapshot and label filenames. No physical vehicle IDs or full Battery A input contract verified; auxiliary only.  No raw data retained in repository. No independent cohort admitted. [Li V3 full paired CSV audit](../reports/p01_li_v3_schema_20261211.json) SUCCESS, run 48731037688: 3407 snapshots of shape 50x14, 170350 rows, 2384900 finite voltage measurements, 47698 cell-snapshot labels, 2896 nonzero labels in 2236 snapshots. All 6814 selected CSV members streamed. No physical IDs, calendar time, current, temperature or SOC in released CSV. Publisher README mentions 99 vehicles and 3408 segments, but actual files number 3407. No independent physical-vehicle count or onset established; no model scoring, no raw retention. Excluded from original Battery A field acceptance; auxiliary voltage-only study possible under separately declared protocol. |
| P0.2 | Battery A recall >=70%, FPR <=10%, AUC >=.75 | NOT_ACCEPTED | v14 recall 63.33/62.50/66.67%; all 347 EVs exposed, no promotion. |
| P0.3 | Primary NASA/CALCE extraction | PARTIAL | Computational reconstruction PASS_SCOPED: CALCE 5662/5662 historical capacities, 6/6 retained timelines; NASA 636/636 MAT capacity parity, 4/4 hashes corroborated, 636/636 independent discharge-throughput estimates within 20 ppm (max 11.431 ppm; MAE 0.001114 mAh). [Final computation receipts](../reports/battery_primary_capacity_audit_20261211/README.md). Direct original ZIP remains HTTP 403; exact publisher algorithm not officially attested. Publisher archive/checksum/algorithm request sent 11 Dec 2026; awaiting response, no approval established. |
| P0.4 | Physical object independence and feature provenance | PARTIAL | [P0.4 crosswalk](BDAPP_P04_OBJECT_FEATURE_PROVENANCE_20261211.md); new Motor retained split and exhaustive causal feature audit [run 48723486195](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/actions/runs/48723486195) completed PASS_SCOPED: 9 folds, zero declared role overlap, 2856 A predictions and 7315 B predictions reconciled; 131670 B feature values independently matched. Existing raw parity and Charging B history checks retained; physical identity and external outcome gaps remain. Inverter original-package audit PASS_SCOPED: 4 declared folds, 1148 heldout predictions, 6888 B feature values and 3110 controller values reconciled; actual fitted membership and whole-EV identity not attested. |
| P0.5 | Independent traction motor data | WAITING_ACCESS | [External source screen](BDAPP_MOTOR_INVERTER_EXTERNAL_SOURCE_SCREEN_20261211.md); three academic requests sent for Motor/AI-Hub/Inverter, no access approval established. |
| P0.6 | Longitudinal whole EV inverter data | WAITING_ACCESS | Official NASA module archive verified; CORA v1.1 all four downloaded payload checks passed in run 48719127804; raw inventory PR #170 final CI pending. Neither is a whole field EV inverter. |
| P0.7 | Temperature thresholds and crossing | PARTIAL | [Thermal experiment](BDAPP_THERMAL_THRESHOLD_CROSSING_20261211.md), 30568 complete future spans, zero positive test origins. OEM threshold and scientific acceptance open. |
| P0.8 | Charging B prefix prediction | PARTIAL | [Causal prefix features](BDAPP_CHARGING_PREFIX_PROTOCOL_20261211.md) merged; new separate landmark target constructor and focused feature/target CI [48734171565](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/actions/runs/48734171565) SUCCESS on synthetic inputs. [Jiaxing landmark feasibility](../reports/p08_jiaxing_landmark_feasibility_20261211.json) SUCCESS: 12488/8827/6270 technical endings after landmarks 5/10/15 min by start+30. Retrospective eligibility only. No trained model or compatible labeled series. |
| P0.9 | Independent charging network | PARTIAL | Retrospective 19-post holdout, 7.22% Brier skill, same release; independent network not admitted. |
| P0.10 | Baseline decision review | DONE_REVIEW | [67/67 historical selection decisions](../reports/f03_selection_calibration_20261210/README.md); negative utility retained. [Prospective conservative baseline dispositions and scientific closure plan](BDAPP_P0_SCIENTIFIC_ACCEPTANCE_20261211.md); no archived model switches or test-driven promotion. |

## P1 — engineering acceptance

| ID | Task | Status | Evidence / blocker |
|---|---|---|---|
| P1.1 | Legacy _009 retained run reattestation | BLOCKED | [F11](BDAPP_F11_REMAINING_GATES_20261210.md) verifier exists, original saved trees not available. |
| P1.2 | Full archive replay at final revision | PARTIAL | [10 Dec F07](../reports/f07_continuous_final_run_20261210/README.md) actual five-ZIP pass; revision-bound wrapper PR #171 merged after all three CI jobs passed; no new run on final revision. |
| P1.3 | Failures across pipeline stages | PASS_SCOPED | [11 controlled final-runner tests](BDAPP_FINAL_STAGE_FAILURE_MATRIX_20261211.md) merged; early actual-source SIGKILL previously tested; exhaustive original-source/power-loss scenarios open. |
| P1.4 | Warning lifecycle completeness | PASS_SCOPED | 22/22 source-backed histories and rollback on 10 Dec; two actual SQLite process-interruption tests passed CI 48719899776 and PR #172 merged; no calibrated episode fault detection or delivery. |
| P1.5 | Documentation consistency | PARTIAL | README, academic report and defense outline synchronized to latest P0.1 completed evidence and blockers; stale source-run states corrected. Final PPTX alignment and independent final-revision checks remain open. |

## P2 — defense

| ID | Task | Status | Evidence / blocker |
|---|---|---|---|
| P2.1 | PRISMA eligibility | PARTIAL | [Rapid map](../reports/f08_prisma_literature_20261210/README.md) 40 captured/25 unique/17 retained; full-text eligibility and exhaustive review open. |
| P2.2 | Actual midterm questions | OPEN | Student feedback needed; do not invent. |
| P2.3 | Final academic report | PARTIAL | [Report candidate](BDAPP_FINAL_RESEARCH_REPORT_20261201.md) 11 Dec source and engineering evidence added in this increment; final review and submission formatting open. |
| P2.4 | Replace historical PowerPoint | PARTIAL | [New 10-slide candidate](BDAPP_DEFENSE_CANDIDATE_20261211.md) built locally, all slides rendered, overflow test PASS, exact SHA-256 recorded. Historical binary remains; new binary repository publication and final approval open. |
| P2.5 | README, metrics, report, slides consistency | PARTIAL | Current ledger, README, report and outline synchronized for latest P0.1 source results. New local PPTX candidate aligns with current evidence; repository binary replacement and independent complete metrics consistency verification remain open. |
| P2.6 | Individual contribution | PARTIAL | Organization of work confirmed by student; detailed contribution verification open. |
| P2.7 | Demo and public version | PARTIAL | v3.9 public smoke 13 routes passed at tested deployment, final defense rehearsal/current deployment verification open. |

## P3 — product

| ID | Task | Status | Evidence / blocker |
|---|---|---|---|
| P3.1 | Original Inverter/Thermal/Charging models | PARTIAL | Local verification and gated bundle support; [hosting review](../product/MODEL_HOSTING_REVIEW.json) not approved for Thermal/Charging. |
| P3.2 | Public v3 release | PASS_SCOPED | [v3.9 release](../product/RELEASE_CANDIDATE_20261211.md) live and smoke passed at tested revision; production certification not implied. |
| P3.3 | Cloud auth and account isolation | OPEN | Public smoke cloud disabled; no verified cloud account acceptance. |
| P3.4 | Real vehicle telemetry | PARTIAL | Temporary HTTP ingest available, no authenticated physical vehicle adapter. |
| P3.5 | Independent field testing | OPEN | No compatible independent field acceptance. |

## Warning lifecycle engineering extension

Two controlled child-process tests use synthetic canonical records and the actual transactional SQLite implementation. One child terminates via os._exit after inserting an uncommitted event; another terminates after commit. Check integrity, preserved prefix, deterministic recovery, gap/unavailable semantics, closure/reopening, original notification counts, and idempotent latest retry. CI 48719899776 passed on Python 3.11/3.12 and Battery checkpoint; PR #172 merged. Not a source-backed crash test, power-loss test, or external notification-delivery test.

Do not upload private archives or correspondence. Full G5/G6, independent field acceptance and model hosting permission flags remain unchanged.

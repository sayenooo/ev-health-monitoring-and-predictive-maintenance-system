# HealthCar — direct six-plan reconciliation and continuation, 11 December 2026

Scope: original planning v2.0 PDFs read from the student's library and matched to GitHub Git blobs, current main and retained evidence inspected. This is a direct plan/implementation reconciliation and a completed Charging clock fix, not a claim of complete research or new training. Snapshot before fix: ffb3f3104c47a8a8df2a8936e3b35a59cc575549. Fix merged via PR #192 at 4909fa5697ee6e4f9eaff02181267f17a1ffe44b; merge tree 037b5b56b2354f78e10a7321f3ab2be08957cc20 matches tested 5b74a0b1. The interrupted session reported a subsequent full replay, but its exact local receipt is not recovered here. Prior replay evidence remains revision-specific.

## 1. Original requirements (6/6 exact Git blobs)

| Plan | Git blob | SHA-256 |
|---|---|---|
| [Master](../plans/00_master_plan.pdf) | 951adc01034fc9e96c171dee67e2ccd385ff1567 | c90276580ff9cc5eef6cb0400d769dae36c8ff4dd85c02102855972bd04e24aa |
| [Battery](../plans/01_battery_subplan.pdf) | 22a38f2dc53175fcb804355817e70d9583d88597 | 9dd54d6b9ac5b8a36ab00d32f54346dc1b2c041c032b6db0a8a5e7797e0d403c |
| [Motor](../plans/02_motor_subplan.pdf) | 1ae49509649e0c408bbb9e381d16418caa1db7df | d0b5180e010e04ef266f4ee706877ffc5cbb568f4c4bba5199844ef0ee0e34c7 |
| [Inverter](../plans/03_inverter_subplan.pdf) | 7dc49edfcb184f9d70fd0b06e5dca1ec762cb75e | b1347b766a7c7e69300c4269fae41238699e55a496d58ff794d40d2708544a39 |
| [Thermal](../plans/04_thermal_subplan.pdf) | e06b9b5b4f11f1fc92db229c0f9c6f8c371671df | 1af856c9242e3b3713eeef85753556946455c223e5ec5f390b7b544f5a72fcb8 |
| [Charging](../plans/05_charging_subplan.pdf) | 0a7cf452e6c1261c5344041c8c8bd95425a480e7 | 62722ebba35117b30a358333710b9307bd0e39d5115dba08b76e416dd6634872 |

Git blob SHA-1 computed independently from local bytes including Git blob header and matched to main tree. Master plan §7–9 requires separate target, unit, clock, source, uncertainty, test and baseline; permits reporting blocked functions. The overall percentage must not substitute for task status. Charging subplan §5 explicitly requires a fixed moment inside the session, not just start. No gate is relaxed.

## 2. G1–G6

| Gate | Research status | Full target and remaining work |
|---|---|---|
| G1 | COMPLETE_RESEARCH | Ten task cards, five domains. No generic physical failure score. |
| G2 | PARTIAL | Source passports, checksums and retained primary audits; no compatible independent fault cohort, physical identity and chronology gaps. |
| G3 | PASS_SCOPED | Shared result contract, source-specific clocks, QC/unavailable states. UTC landmark fix merged; authenticated real vehicle telemetry not qualified. |
| G4 | 10/10 EXECUTED | All ten research branches evaluated, including negative comparisons. Full target-specific utility/calibration/transfer remains incomplete. |
| G5 | PASS_SCOPED at prior tested revision | Five original archives, 18 source hashes, 10,957 source outputs, 7,136 NASA and 560,329 Charging results. Earlier continuous run on d7b62c8; separate revision-attested cb3429b report exists in PR #190. Fresh post-clock-fix receipt subsequently completed at 8fb6d4a; see latest update below. |
| G6 | PASS_SCOPED at prior tested revision | 22 histories, separate rollback/failure checks, software CI and public smoke at recorded revisions. Legacy _009, full original-source interruption/power loss, field and production acceptance open. |

## 3. Five subplans and ten task outcomes

| Task | Verified retained result | Disposition and missing original target |
|---|---|---|
| Battery A | BMW candidate MAE 1.420 vs 1.143 V Ridge; v14 recall 63.33/62.50/66.67% | BMW conditional voltage only; all v14 recall gates fail; independent dated EV fault cohort missing |
| Battery B | NASA +1 0.4687 pp vs persistence 0.5660, equal drift; +5/+10 drift better; INL 2.304 vs 4.200 Ah, four VINs | Scoped laboratory/reference capacity; primary chronology and eight-VIN target open |
| Motor A | Bearing-balanced vibration F1 0.748, joint bearing/regime 0.647 | Laboratory classification; independent traction motor and episode metrics open |
| Motor B | +300 s MAE 0.04732 vs 0.04069; separate smoothing gain 2.64% | Baseline retained; longitudinal traction motor target and calibrated warnings open |
| Inverter A | Vce MAE 0.1240 vs 0.1265 V, 80.9% coverage | Below 5%; Device5 warning budget exceeded; whole EV inverter data open |
| Inverter B | +60 s Vce 0.1234 V, persistence in all folds | Lab indicator, no physical failure/RUL validation |
| Thermal A | 10 s 0.2863 vs 0.2924 C | Below 5%; verified actuator/fault labels absent |
| Thermal B | +30/60/120 s reductions 17.2/25.9/34.1%, +120 evaluability 56.20% | Scoped useful temperature forecast, no validated threshold-crossing event cohort |
| Charging A | 0.108326 vs 0.110016 A, 1.536% gain | Below 5%; controlled current response not ordinary field failure |
| Charging B | Original start Brier .08010044 vs .09096, AUC .804086; 19-post same-release skill 7.22% | Start risk only; inside-session landmark baseline AUC .5; prefix features and target implemented, no trained measured-prefix risk or independent network |

Sources: [component crosswalk](BDAPP_MASTER_PLAN_RECONCILIATION_20261211.md), [10-task metrics](../reports/p15_primary_metric_crosscheck_20261211.md), [prediction-level](../reports/p15_prediction_level_audit_20261211.md), [Thermal/Charging A](../reports/p15_thermal_charging_a_prediction_audit_20261211.md), [v14](../reports/p15_v14_prediction_replay_20261211.json), [INL](../reports/p15_inl_prediction_reconstruction_20261211.json).

## 4. C1–C6 across all five components

C1 complete for the research scope (two cards each); C2 partial (source-specific data audits and precise gaps, not all intended field targets); C3 executed on retained monitoring tasks (scope and negative results above); C4 executed on retained forecasting tasks, but specifically Charging inside-session measured-prefix model remains unfulfilled and physical failure/RUL targets remain unsupported; C5 scoped archive integration for each component; C6 component reports and instructions exist, final publication/review remain partial. This is not 30 fully accepted work packages.

## 5. 27 remaining tasks

Snapshot from current P0–P3 ledger: 15 PARTIAL, 4 PASS_SCOPED, 1 DONE_REVIEW, 1 NOT_ACCEPTED, 2 WAITING_ACCESS, 1 BLOCKED, 3 OPEN. These counts concern remaining-task categories, not an overall completion percentage.

| ID | Status | Required next evidence |
|---|---|---|
| P0.1 | PARTIAL | compatible independent EV fault cohort, date, physical nonoverlap |
| P0.2 | NOT_ACCEPTED | frozen external evaluation at original recall/FPR/AUC gates |
| P0.3 | PARTIAL | NASA publisher identity/algorithm and CALCE physical chronology |
| P0.4 | PARTIAL | authenticated physical IDs and historical fitted membership |
| P0.5–6 | WAITING_ACCESS | independent traction motor and whole inverter records |
| P0.7 | PARTIAL | OEM applicable threshold plus positive crossing outcomes |
| P0.8 | PARTIAL | compatible linked measured/received prefix and technical target, fit and test; UTC fix merged |
| P0.9 | PARTIAL | independent charging network and end-code mapping |
| P0.10 | DONE_REVIEW | retain reviewed baseline decisions; no test-driven promotion |
| P1.1 | BLOCKED | original legacy _009 trees |
| P1.2 | PASS_SCOPED (post-fix tested revision) | exact 8fb6d4a attestation completed; re-run if runtime code changes |
| P1.3–4 | PASS_SCOPED | broader actual-source failures and external delivery, not merely synthetic checks |
| P1.5 | PARTIAL | repository binary publication, complete final consistency/CI |
| P2.1 | PARTIAL | full-text eligibility/review; PR #191 separate, not merged |
| P2.2 | OPEN | actual instructor midterm questions |
| P2.3–6 | PARTIAL | submission report/PPTX, instructor review, confirmed individual contribution |
| P2.7 | PARTIAL | current public deployment smoke and actual rehearsal |
| P3.1 | PARTIAL | approved model hosting/use rights |
| P3.2 | PASS_SCOPED | public research demo at previously tested deployment |
| P3.3 | OPEN | cloud auth and isolation verification |
| P3.4 | PARTIAL | authenticated physical vehicle adapter |
| P3.5 | OPEN | independent field testing |

## 6. Completed continuation: Charging elapsed clock

PR [#192](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/pull/192) merged. Two functions normalize aware timestamps to UTC. Same physical instant cannot acquire different eligibility, lookahead or elapsed horizon when represented in a DST zone. Eight new regression cases cover spring/fall clocks, 5/10/15-minute landmarks, repeated hour future readings and delayed completion reports. No model or frozen prediction changed. [Push CI](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/actions/runs/48760478188) SUCCESS: Python 3.11 and 3.12 each 1,271 passed, Battery checkpoint success. [PR CI](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/actions/runs/48761170064) SUCCESS; merge tree equals tested tree. Post-merge CI not yet completed at inspection. Test totals for the two versions are not unique-test totals.

## 7. Work order

First preserve exact replay receipt for the merged revision, check post-merge CI, reconcile only nonoverlapping evidence in PRs #186/#187/#189/#190; they must not overwrite the latest ledger or duplicate metrics. PR #191 follows literature recovery; original 40/25/17 flow remains distinct. Next publish exact updated defense binary, then final CI and public demo recheck. In parallel, owner-authorized source requests remain unresolved; do not use incompatible data or adjust thresholds to claim closure. Prior 106.495585-s revision-attested cb3429b run reported in [PR #190 evidence](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/blob/171aca35884a8b0ce55d1696874cc300d3a41254/reports/p12_cb3429b_attested_full_20261211.md) is not an attestation of the new merged revision. No full G5/G6, independent field validation or production certification.


## Subsequent verified continuation

[Latest post-UTC-fix revision-attested replay](../reports/p12_8fb6d4a_attested_full_20261211.md): exact clean revision `8fb6d4a`, exit 0, 164.24 s end-to-end (156.75 s computational workflow), five original archive hashes unchanged, 18/18 source streams, 10,957 source records, NASA 7,136 policy rows and 2/2 output hashes, 560,329 Charging A+B records, 22/22 journals with independent SQLite integrity and canonical event hash checks. Subsequent fcb12cc Research CI and P1.5 evidence consistency passed, but are not a new full archive replay. Earlier timings remain historical and not controlled speed comparisons. Full G5/G6 and independent field validation remain false. [Latest local PowerPoint alignment](../reports/p15_final_defense_alignment_20261211.json): 10 slides, 600-second allocation, render and overflow PASS; expanded rapid evidence map (115 captured occurrences, 98 working records, 23 descriptive retentions, 15 article texts inspected in part, 14 unresolved); updated binary not published in repository, actual rehearsal and final instructor approval open.


## Recovered detailed audit and current-main verification

[Detailed Russian C1–C6/G1–G6 audit](BDAPP_DIRECT_PLAN_AUDIT_20261211_RU.md) and [exact local/current-revision receipts](../reports/plan_audit_replay_20261211/README.md) supplement this report. The earlier local receipt mentioned as unrecovered above has now been recovered; its tested local tree matches published `5b74a0b`. A later dependency-loss failure after environment restart is retained as a failure, not silently counted as a pass. The new report identifies each run separately. Latest Charging, literature and defense evidence already in main is preserved. No scientific gate is upgraded.

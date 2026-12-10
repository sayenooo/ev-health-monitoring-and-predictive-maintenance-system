# F16 — Academic release reconciliation

10 December 2026. Reviewed main `24b76368bbe515900429227c83f77ce37a28b9ae` after F15 merge. This is a source-separated academic release candidate, not a new experimental execution or instructor-approved final submission.

| Deliverable / gate | Current decision | Evidence |
|---|---|---|
| G1–G4 | Research scope completed; 10/10 studies executed, negative results retained | [F06](BDAPP_F06_FINAL_ACCEPTANCE_20261210.md), [registry](../plans/capability_registry.csv) |
| G5/G6 | PASS_SCOPED for documented Linux archive scenario | [Continuous F07](../reports/f07_continuous_final_run_20261210/README.md), [restart](../reports/f07_interruption_recovery_20261210/README.md) |
| Battery A | NOT_ACCEPTED; all three v14 recall gates fail | [F07 evidence](../reports/f07_local_original_source_evidence_20261210/README.md) |
| Charging B | Retrospective holdout exceeds 5% Brier improvement; no independent network acceptance | [19-post holdout](../reports/charging_station_transfer_20261208/README.md) |
| F11 | Merged; saved-tree verifier implemented; actual legacy _009 trees not reattested | [#102](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/pull/102), [F11](BDAPP_F11_REMAINING_GATES_20261210.md) |
| F12 | Merged; source admission checks only | [#103](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/pull/103), [F12](BDAPP_F12_EXTERNAL_VALIDATION_PROTOCOL_20261210.md) |
| F13 | Outreach requests sent; awaiting authorized compatible data | [Issue #104](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/issues/104) |
| F14 | Merged; evaluation of already-issued scores, not source-specific inference | [#105](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/pull/105), [F14](BDAPP_F14_EXTERNAL_SCORE_EVALUATION_20261210.md) |
| F15 | Merged; descriptive uncertainty, not scientific acceptance | [#106](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/pull/106), [F15](BDAPP_F15_SCIENTIFIC_REVIEW_20261210.md) |
| Academic report | Markdown candidate updated | [Report](BDAPP_FINAL_RESEARCH_REPORT_20261201.md) |
| Defense outline | Updated 600-second plan | [Outline](BDAPP_DEFENSE_OUTLINE_20261201.md) |
| PowerPoint file | Historical binary not updated; replace separately | [Historical deck](HealthCar_BDAPP_RC1_Defense.pptx) |
| Offline dashboard | Source updated with external-validation evidence and browser assertions; exact revision checks pending | [Dashboard](../demo/bdapp/index.html), [guide](../demo/bdapp/README.md) |
| Literature review | PRISMA-style rapid map, not complete systematic review | [F08](../reports/f08_prisma_literature_20261210/README.md) |
| Actual midterm feedback | Not supplied; cannot attest question coverage | [Outline](BDAPP_DEFENSE_OUTLINE_20261201.md) |

## Defense claim boundary

Ten A/B studies executed; the declared Linux archive scenario has PASS_SCOPED engineering evidence. F07: five original ZIPs, 18/18 streams, 10,957 source results, 7,136 NASA policy rows, 560,329 Charging runtime results and 22/22 journal histories and rollback checks. Continuous computational workflow: 105.83 s; approximately 109.93 s including bridge and journal audit. Early interruption and clean restart: 105.18 s, matching 22 journal digests. These are archived, source-separated runs, not live vehicle latency.

Battery A v14 development recall: 63.33/62.50/66.67%, below the 70% gate in all profiles. Charging B retrospective 19-post holdout: 35,372 test sessions, Brier 0.07425124 vs 0.08002927 history baseline (7.22% skill), AUC 0.77103714; not an independent network, cold start or physical fault label.

F11–F15 merged: retained-tree verification (#102), external admission (#103), frozen-score evaluation (#105) and descriptive uncertainty (#106). F13 outreach requests sent for AITO and Caltrans; no eligible independent data or new scores established. The new utilities cannot prove source independence or scientific acceptance. Legacy _009 retained-tree reattestation remains unexecuted. No full G5/G6 or deployment acceptance is claimed.


No private original data or correspondence is published in this increment. No new source runs, field inference, training, independent scores, model promotion or deployment performed. The original six plans and scientific thresholds remain unchanged. Hosted browser and research CI must pass before merging these edits. A separately hosted public demo, PowerPoint export and actual instructor feedback are not verified or updated by this PR.

## Local checks

```bash
python -m pytest -q
node demo/bdapp/run_checks.mjs
python demo/bdapp/browser_acceptance.py --artifacts /tmp/f16-browser
```

The browser check is for the offline repository dashboard. It is not physical-phone acceptance, hosting verification or a new vehicle validation.

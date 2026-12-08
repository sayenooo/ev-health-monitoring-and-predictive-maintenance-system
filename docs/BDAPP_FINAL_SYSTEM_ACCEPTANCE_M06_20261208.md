# M06 — Final system acceptance review
8 December 2026. Review base main dfb2c153b9a819d7ce7bcb232258089700b54582. This is a read-only review of committed acceptance evidence, not a new archive execution. Original G5/G6 global flags and independent EV validation remain false.

## Engineering acceptance scope

The 6 December [acceptance review](../reports/g5_source_scenario_20261204/acceptance_review.md) closes the declared Linux archive research prototype scenario. Eight BMW trips, six PRONOSTIA bearings, and four separate Motor/Inverter/Thermal/Charging streams comprise 18 source streams. NASA SOH and Charging session-risk are separately bound companion workflows. They are not one vehicle or a simultaneous road trajectory.

| Criterion | Retained evidence | Disposition |
|---|---|---|
| Source identity and repeated execution | [Clean checkout](../reports/g5_source_scenario_20261204/clean_checkout_replay.json): 5 pinned archives, 18 matching streams | PASS_SCOPED |
| Combined companion workflow | [Combined replay](../reports/g5_source_scenario_20261204/combined_workflows_replay.json): 155,841 Charging reference rows, 560,329 runtime rows, 7,136 NASA policy rows | PASS_SCOPED |
| Availability and warnings | [Lifecycle](../reports/g5_source_scenario_20261204/archive_warning_lifecycle.json): 10,957 records, 10,729 available, 228 unavailable, 80 original reviews, four original notices; reversed traversal matches | PASS_SCOPED; illustrative episode policy is not field diagnosis |
| Bad inputs and causal ordering | [Missing/duplicate](../reports/g5_source_scenario_20261204/duplicate_missing_recovery.json), [delayed](../reports/g5_source_scenario_20261204/expanded_scenario_delayed_observation.json), [integrity](../reports/g5_source_scenario_20261204/expanded_scenario_recovery.json) | PASS_SCOPED; invalid cases stop publication, recovery matches 18 streams |
| Timeouts and failure propagation | [Timeout](../reports/g5_source_scenario_20261204/expanded_scenario_timeout.json), [orchestration tests](../reports/g5_source_scenario_20261204/combined_failure_propagation.json) | PASS_SCOPED; Linux process cleanup, not Windows |
| Real companion failure/recovery | [Full companion recovery](../reports/g5_source_scenario_20261204/full_companion_fault_recovery.json): 18 streams completed before corrupt NASA rejection; missing Charging archive after NASA 7,136 rows; no final report; clean recovery 430.12 s, output hashes match | PASS_SCOPED |
| Timing | [Combined timing](../reports/g5_source_scenario_20261204/combined_workflow_timing.json): 433.474596 s on Linux Python 3.12.16, AMD EPYC 9V74, nine logical CPUs, two library threads | PASS_SCOPED; offline workload timing reconstructed from logs, not vehicle latency |
| User-facing dashboard | [Browser acceptance](../reports/g5_source_scenario_20261204/archive_dashboard_browser.json): 91 logic checks, desktop, 390/320 px mobile viewports, no page errors/external requests | PASS_SCOPED; physical phone not tested |
| Hosted regression | [Post-merge research CI](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/actions/runs/47629148353) on fa0160a5; [browser](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/actions/runs/47529046746) on c2275933 | Historical tested revisions only; later PRs require their own CI |

NASA policy rows, Charging runtime rows and source records are different evidence populations. They must not be pooled into a single sample count or accuracy. The prior 931-test observation in the recovery receipt has an expired transient log and is not a fresh CI claim.

## Legacy canonical Windows replay _009

The 14 November uploaded console transcript was rediscovered in the user's file library. It reports two completed source-separated original-archive replays, status matched, scoped_g6_reproducibility=true, independent_physical_ev_fault_validation=false. It points to local two_run_summary.json. No persisted output directory or actual summary file was found in the accessible search. A console transcript is not the output bytes, and it does not independently reattest the exact source checkout or stream hashes. PR #32 remains separate from the accepted December Linux workflow; no wholesale merge of old Windows branch. No original canonical 12-step replay is newly certified in M06.

## Automated retained-receipt consistency audit

New script scripts/audit_retained_g5_acceptance.py reads eleven retained JSON files and validates the expected stream inventory, counts, scope flags, output-hash correspondence across receipts, warning accounting, failure publication guards, recovery stages and timing arithmetic. SHA-256 digests describe the receipt files actually read; they do not authenticate absent archive output bytes. Tests exercise current receipts and five negative controls. Run from repository root:

```bash
python scripts/audit_retained_g5_acceptance.py
python -m pytest -q tests/test_retained_g5_acceptance.py
```

New test execution pending CI at authoring. No models, datasets, thresholds, runner code or existing acceptance receipts changed.

## Remaining limitations and delivery decision

G5/G6 engineering PASS_SCOPED remains justified for the declared Linux archive scenario. Broader session coverage, actual physical EV faults and calibration, independent battery validation, full original legacy receipt reattestation, Windows process-tree cleanup and physical phone testing are not certified. Global full acceptance remains false. M06 records this boundary, without claiming full academic completion. M07 final report must cite original metrics and this scope; M08 demo and M09 presentation must not show unrelated sources as one physical car.

# HealthCar research prototype acceptance

Status on 5 December 2026. Full G5 and G6 remain open. This ledger applies sections 7–9 of the Master Plan to the evidence on PR #44.

| Criterion | Demonstrated | Outstanding |
|---|---|---|
| Ten A/B research tasks | All ten registry entries have evidence links and recorded gaps. Baseline choices were compared against the models exercised by the scenario. | The [protocol threshold trace](protocol_threshold_trace.md) now links the reproduced component metrics and calibration checks. Negative model comparisons, shortfalls in interval coverage, the four-VIN limit of INL and independent EV validation remain recorded limitations. |
| Reproducible common replay | Two runs with 18 source entries matched. Electrical Ridge was exercised on the eight BMW holdout trips and persistence on the six PRONOSTIA holdout bearings. | Inverter, Thermal and Charging Current now have two matching runs on one complete archived session each, totaling 2850 output records per run. The first 180 records matched their earlier prefix runs byte for byte. Wider session coverage remains open. |
| Battery A | 547 raw-window-verified holdout predictions and 1.142699 V MAE. | Independent physical-EV fault acceptance needs separate outcome data. |
| Motor B | 7315 scored forecasts, mean bearing MAE 0.040690 in log1p(RMS), and 84.10% observed interval coverage at 90% nominal. | The observed coverage is below nominal. Laboratory vibration forecasting has its own scope. |
| Remaining workflows | The G5 report links the common source run, frozen Charging session-risk replay and evaluation of saved NASA laboratory SOH forecasts. | A [single entry point](../../scripts/replay_g5_research_workflows.py) now runs the source scenario, NASA SOH and Charging verification successively and publishes one summary. The [verified combined run](combined_workflows_replay.json) reproduces the archived outputs. Independent physical EV validation remains open. |
| G6 recovery and availability | On prepared original-source inputs, malformed input and a subprocess timeout blocked aggregate success. A fresh rerun matched all six outputs. BMW checks exercised missing voltage, duplicate time and out-of-order time. On the three complete sessions, a Charging CSV hash mismatch blocked the aggregate after Inverter and Thermal completed. A clean repeat reproduced the summary and all three output hashes. | Full-scenario fault characterization, delayed observation checks beyond the exercised paths, and runtime measurements across the supported workload. |

Evidence: [baseline audit](baseline_audit.md), [Battery A](bmw_electrical_all_trips.json), [Motor B](motor_persistence_all_bearings.json), [workflow report](workflows.json), [robustness](robustness.json), [timeout and recovery](timeout_recovery.json), [three complete sessions](full_inverter_thermal_charging_sessions.json) and [full-session recovery](full_session_recovery.json).

Acceptance for each function remains bounded by its source domain and held-out evaluation. The research prototype does not acquire validation on new physical EVs from archive replay.

## Expanded scenario checks

The 18-source archive run now has [a clean checkout replay](clean_checkout_replay.json), [a wall-clock measurement](archive_workload_timing.json), [a final-source integrity failure](expanded_scenario_recovery.json), [delayed Charging input rejection](expanded_scenario_delayed_observation.json) and [a final-source process timeout](expanded_scenario_timeout.json). Each recovery reproduced all 18 streams. The injected failures exercise the covered paths and original research inputs. Full G6 remains open.

The [combined G5 workflow timing](combined_workflow_timing.json) covers the G6 offline workload measurement for one Linux run. The end-to-end replay took 433.47 seconds for the 18 archive streams, 7,136 NASA SOH policy rows, 560,329 Charging runtime records and report publication. Source streams and the NASA and Charging output hashes matched the earlier run. Two run-receipt hashes differed because they include run-specific metadata. The measurement is for offline processing.

The [archive warning lifecycle audit](archive_warning_lifecycle.json) verified 10,957 results across 18 streams from all five components. Sparse playback preserved the 80 original review flags and four original notifications without inferring episodes. The illustrative contiguous policy opened 58 episodes, closed 55 and suspended open episodes on 25 unavailable observations. Reversing source traversal preserved all events. This verifies the archive-backed playback rule. Full system robustness and physical EV validation remain open.

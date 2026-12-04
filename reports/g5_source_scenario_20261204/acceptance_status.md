# HealthCar research prototype acceptance

Status on 4 December 2026. Full G5 and G6 remain open. This ledger applies sections 7–9 of the Master Plan to the evidence on PR #44.

| Criterion | Demonstrated | Outstanding |
|---|---|---|
| Ten A/B research tasks | All ten registry entries have evidence links and recorded gaps. Baseline choices were compared against the models exercised by the scenario. | Finish per-task metric and threshold traceability wherever the reports lack a criterion or matching evaluation. |
| Reproducible common replay | Two runs with 18 source entries matched. Electrical Ridge was exercised on the eight BMW holdout trips and persistence on the six PRONOSTIA holdout bearings. | Expand the verified input scope of the remaining adapters where only source fragments were exercised. |
| Battery A | 547 raw-window-verified holdout predictions and 1.142699 V MAE. | Independent physical-EV fault acceptance needs separate outcome data. |
| Motor B | 7315 scored forecasts, mean bearing MAE 0.040690 in log1p(RMS), and 84.10% observed interval coverage at 90% nominal. | The observed coverage is below nominal. Laboratory vibration forecasting has its own scope. |
| Remaining workflows | The G5 report links the common source run, frozen Charging session-risk replay and evaluation of saved NASA laboratory SOH forecasts. | The two companion workflows still run separately. |
| G6 recovery and availability | On prepared original-source inputs, malformed input and a subprocess timeout blocked aggregate success. A fresh rerun matched all six outputs. BMW checks exercised missing voltage, duplicate time and out-of-order time. | Full-scenario fault characterization, delayed observation checks beyond the exercised paths, and runtime measurements across the supported workload. |

Evidence: [baseline audit](baseline_audit.md), [Battery A](bmw_electrical_all_trips.json), [Motor B](motor_persistence_all_bearings.json), [workflow report](workflows.json), [robustness](robustness.json), [timeout and recovery](timeout_recovery.json).

Acceptance for each function remains bounded by its source domain and held-out evaluation. The research prototype does not acquire validation on new physical EVs from archive replay.

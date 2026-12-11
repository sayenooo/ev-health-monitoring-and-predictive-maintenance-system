# Charging B research increment — evidence and decision ledger (11 December 2026)

This increment supplements the frozen original session-start reports. It does not change the original models, target, test results, or scientific acceptance flags.

## Retrospective exploratory comparisons

All three later comparisons reuse the same source (Jiaxing Figshare v3), date boundaries 2021-03-14 and 2021-08-07, and 24 purged boundary sessions. The later history and LightGBM comparisons reuse an already exposed holdout. No within-session measurements enter these models. History uses an assumed 24h reporting delay, not a verified receipt clock.

Five-minute landmark, 104970 test rows, 3634 candidate recorded technical endings:

| Model | ROC-AUC | Recall | FPR |
|---|---:|---:|---:|
| Calendar LR | 0.4921 | 10.98% | 10.20% |
| History LR | 0.7288 | 32.97% | 11.47% |
| Expanded LightGBM | 0.7076 | 27.60% | 9.57% |

Full receipts: [calendar](../reports/autosun_charging_source_audit_20261211/jiaxing_start_clock_baseline_receipt.json), [history](../reports/autosun_charging_source_audit_20261211/jiaxing_post_history_receipt.json), [LightGBM](../reports/autosun_charging_source_audit_20261211/jiaxing_lightgbm_receipt.json). History LR has the highest descriptive AUC, but misses all three discrimination/alert goals (AUC >=0.75, recall >=70%, FPR <=10%). Expanded LightGBM meets FPR but misses recall/AUC and worsens Brier versus constant prior. No model promoted. These numbers are not an equal-FPR comparison and not independent network evidence.

## Source and engineering results

- Autosun: [exact-clock collapse](../reports/autosun_charging_source_audit_20261211/exact_clock_collapse_receipt.json) establishes sample-clock candidate counts only. Binary labels, physical identity, exact technical stop and receipt clock remain unresolved.
- Bolite: [aggregate audit](../reports/autosun_charging_source_audit_20261211/bolite_aggregate_receipt.json) of 720 sessions, no compatible verified endpoint or receipt clock.
- [Jiaxing source and experiments](../reports/autosun_charging_source_audit_20261211/alternative_charging_sources.md): transaction outcome inventory, no released linked measured prefix.
- [OCPP candidate screen](../reports/autosun_charging_source_audit_20261211/ocpp_candidate_screen.md) and [field sources](../reports/autosun_charging_source_audit_20261211/everest_and_field_source_screen.md): Hivemind permission pending; inspected EVerest OCPP logs lack required start/meter/stop calls.
- [OCPP regression receipt](../reports/autosun_charging_source_audit_20261211/ocpp_emergency_stop_regression_receipt.json): 16 lifecycle, 22 admission, 15 integration checks (53 synthetic checks). Earlier three-channel prototype is not the complete Charging B feature contract.
- [Owner-side feasibility](BDAPP_CHARGING_OWNER_FEASIBILITY_20261211.md), [eight synthetic guards](../reports/autosun_charging_source_audit_20261211/owner_feasibility_synthetic_receipt.json): canonical current, voltage, power and SOC feature contract; aggregate-only local census, no model scoring. No owner execution received.
- Four charging-specific inquiries remain unsent drafts at the last verified mailbox check; Caltrans initial request sent 10 December. No new access established.

## Decisions

P0.8 PARTIAL: canonical features/target and synthetic integration exist; no validated measured-prefix model. P0.9 PARTIAL: same-release station holdout and exploratory temporal models do not establish independent field network. Do not tune repeatedly on the exposed Jiaxing holdout; prioritize fresh adjudicated data and verified clocks. P1.5/P2.5 remain PARTIAL until final presentation binary, cross-document consistency and revision-bound replay are verified.

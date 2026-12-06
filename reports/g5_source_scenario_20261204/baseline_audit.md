# A/B baseline and runtime audit

Runtime model names below were read from available normalized records in the first real six-adapter replay. Held-out metrics come from the component studies, whose domains and populations differ. The small replay verifies which artifact executes. It does not provide a new held-out comparison.

| Task | Held-out evidence | Executed path and disposition |
|---|---|---|
| Battery A | BMW voltage MAE 1.420 V vs electrical Ridge 1.143 V, eight trips and 547 scored windows. NC2023 fault profiles are a separate experiment. | Replay uses context_ridge. Record electrical Ridge as the stronger reported comparator. Any switch needs a frozen electrical artifact and a documented selection protocol. |
| Battery B | Laboratory NASA/CALCE SOH and separate INL capacity MAE 2.304 vs 4.200 Ah persistence, four VINs. | Separate NASA workflow re-evaluates saved held-out forecasts under delayed feedback. Keep NASA, CALCE and INL evidence separate. |
| Motor A | Bearing-held-out macro F1 vibration/current/fusion 0.748/0.631/0.619. | Paderborn fragment uses logistic. The vibration result leads the comparison. Scope is laboratory bearing condition. |
| Motor B | At +300 s, selected procedure MAE 0.04732 vs tuning-selected simple baseline 0.04069, six test bearings. Nominal 90% coverage was 81.8%. | The exercised PRONOSTIA fold emits persistence, already a simple baseline. Do not attribute the aggregate study advantage to this one fold or claim an ML improvement. Audit all fold choices before changing the artifacts. |
| Inverter A | Vce MAE 0.1240 vs reference 0.1265 V, coverage 80.9%, gain below 5%. | Device2 fragment uses ridge. Keep below-gate status. |
| Inverter B | Persistence selected across the held-out folds, MAE 0.1234 V. | Device2 fragment uses persistence, consistent with the study. |
| Thermal A | 10 s MAE 0.286 vs 0.292 °C, gain below 5%. | CUP2 fragment uses random_forest_delta. Keep below-gate status. |
| Thermal B | 30/60/120 s MAE gains 17.2%/25.9%/34.1% on the four-vehicle study. | CUP2 fragment uses random_forest_delta. Keep the forecast claim within its evaluated domain. |
| Charging A | MAE 0.1083 vs 0.1100 A, gain below 5%. | Current replay uses random_forest_delta. Keep below-gate status. |
| Charging B | Brier 0.08010 vs 0.09096 for 30-day station history, 155841 chronological test sessions, all test stations seen in training. | Separate frozen session replay. Keep the technical-termination claim and the known-station boundary. |

Primary repository evidence is in [Component milestones](../../docs/COMPONENT_MILESTONES.md), [capability registry](../../plans/capability_registry.csv), [source replay](verification.json) and [workflow report](workflows.json).

This review checks the selection claims against the exercised artifacts. It leaves open missing per-task metric fields, fold-level reconciliation, independent physical-EV transfer and complete G6 acceptance.

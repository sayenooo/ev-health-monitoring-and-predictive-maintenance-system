# P1.5 — Thermal and Charging A selected-model metric reconciliation

**PASS_SCOPED** on the original pinned archives and the cb3429b revision-attested Charging A output. All five archive SHA-256 values reverified. The actual local audit script and detailed receipt have SHA-256 b902d674f54bedbd59b1e3e5dd319951e5d72967a36ba9b63519271315b4a968 and 59aae28d271265bc674200868cb7898f353a506781c39556fd0f64570122db2d respectively. [Transcribed aggregate](p15_thermal_charging_selected_summary_20261211.json) is committed; exact detailed JSON and executed script are delivered locally, not claimed committed.

Thermal: join 169208 original event forecasts to the pinned decoded 90579-row temperature grid by asset, issue and target timestamps; require unique keys, finite values, exact horizon and same session. Recompute selected pooled and macro-session MAE, persistence comparator, coverage and width for 16 asset/horizon groups; pooled/macro-vehicle results and improvement at all four horizons. The initial audit used a generic +1e-12 coverage tolerance, which disagreed at CUP5/10. Corrected to the original Thermal definitions: exact absolute residual <= original calibration q90 for per-asset rows; inclusive exported bounds for horizon summaries. The original archives and metrics were not changed. All final comparisons passed.

| Horizon | Selected macro-vehicle MAE (C) | Persistence (C) | Relative improvement |
|---|---:|---:|---:|
| 10 s | 0.2863202331 | 0.2924090964 | 2.0823% |
| 30 s | 0.3661143693 | 0.4421197760 | 17.1911% |
| 60 s | 0.4544863620 | 0.6136667660 | 25.9392% |
| 120 s | 0.6023387009 | 0.9144895222 | 34.1339% |

Charging A: rehash all 238 trial outputs against the actual replay receipt, exact ordered 404488-row combined digest. Join 200727 available monitoring results to original SHA-pinned current grid at issue and target ticks. Verify observations, fixed 0.1s horizon, unique trial/target keys and frozen selection identities. All four fold selected-model and persistence metrics matched. Macro-trial MAE 0.10832630635714177 vs 0.11001625487848489 A; improvement 1.5360898471%; coverage 0.9530855340836061, interval width 0.37924744797564036 A. Charging coverage uses original numerical tolerance 1e-12.

369935 additional prediction rows; together with [previous 236691-row audit](p15_prediction_level_audit_20261211.md), 606626 evaluated rows (repeated tasks and policies, not independent physical assets). This check does not read full prediction Parquet or verify every nonselected model, does not fit models, and does not establish independent field validation. Remaining: full alternative-model Parquet metrics, v14/INL individual scores if accessible, PPTX and cross-artifact review, final CI. No new scientific acceptance or promotion. Thermal and Charging A do not pass the 5% gate at 10s and 0.1s respectively. Longer thermal forecasts are temperature prediction, not cooling-fault prediction. P1.5 remains PARTIAL.

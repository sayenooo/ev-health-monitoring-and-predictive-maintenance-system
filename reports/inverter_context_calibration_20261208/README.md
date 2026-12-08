# Inverter C2–C4 — context-dependent calibration, 8 December 2026

## Reproduction
Original ZIP SHA-256 5ce8d955989ac46a08ed3b327e4fbb63740da5de5a9176647bb3b35293787343 verified. Extracted a separate working copy. Original train_inverter_models.py and verify_inverter_execution.py executed successfully with Python 3.13.5, NumPy 2.3.5, pandas 2.2.3, scikit-learn 1.8.0, single BLAS/OMP threads. This run reported 109 verification checks passed and 14 preparation checks retained (not rerun here); the historical report recorded 111 execution checks. Reproduced 622 A estimates, 526 scored B forecasts, 574 issued B forecasts and 1244 common-contract events, including 48 B warmups. 16 original A notifications. Raw MAT files are not included; reproduction begins with retained audited feature tables.

## Additional experiment
Same four original fit/tuning/calibration/test device roles and original tuning-selected point models. Before this exploratory run fixed the context rule: compare current controller configuration with previous same-session observation if gap in (0,60] seconds. Otherwise unknown. Separate 90% higher empirical residual quantile for changed/stable only if at least 20 calibration observations; use original pooled radius otherwise. No future controller setting used. Refit on original fit+tuning, calibrate on independent device, compare 1148 original test estimates/bounds to archive within 1e-8 V. Original warning rule and episode parameters unchanged. All 622 original A notification flags matched. Four future configuration perturbation prefix checks and three local unit tests passed.

| Task | Policy | n | Mean device MAE V | Mean device RMSE V | Mean device coverage | Mean device width V |
|---|---|---:|---:|---:|---:|---:|
| A | fixed | 622 | 0.124016 | 0.173518 | 80.8990% | 0.467814 |
| A | context | 622 | 0.124016 | 0.173518 | 80.5538% | 0.456185 |
| B | fixed | 526 | 0.123380 | 0.228417 | 89.6927% | 0.875000 |
| B | context | 526 | 0.123380 | 0.228417 | 89.6927% | 0.807626 |

Equal device averages, not pooled RMSE. B width falls 7.70%, aggregate coverage unchanged, but Device3 remains 79.82%; all B changed groups fall below 20 observations and use pooled fallback. A coverage deteriorates; Device5 remains 66.32%. A notices increase 16 to 17; Device3 exceeds 6/h budget with 6.26/h in context policy (original 5.22/h); Device5 remains 7.80/h. No true fault outcomes: notices/hour are research notification burden, not false alarms/hour. No point-model changes; retain original policies and persistence baseline for B. Context B narrowing is an exploratory hypothesis, not an independently validated replacement.

## Reproduce
```bash
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python scripts/evaluate_inverter_context.py "<original Inverter ZIP>" --output inverter_context_results.json
python -m pytest -q tests/test_inverter_context.py
```
Output includes 16 task/device/policy rows, context-specific results and eight notification summaries. Three local tests passed. Repository CI pending at authoring. First local attempt required creating temporary results/models before importing original trainer; corrected and complete rerun succeeded. No raw-waveform re-extraction, new independent IGBT/EV cohort, fault/RUL labels or calibrated field monitoring. C2–C4 full scientific scope remains open; original lab scope retained. Next: independent device/EV data and causal multi-context model comparison; proceed to Thermal while source access is blocked. PR #58 CI 47983585609 passed and merged at c88c6a2bcb855466d533e0589b316248196c902e.

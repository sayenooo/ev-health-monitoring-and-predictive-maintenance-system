# P0.10 — retain baseline; no test-driven replacement

Decision date: 11 December 2026. This is an explicit no-promotion decision after
review of disclosed results, not a new prospective model selection experiment.
Historical fold choices, predictions, calibrations and metrics remain intact.
The 5% usefulness requirement is not relaxed. No model is refitted or retuned.

| Task | Retained reference | Evidence | Decision |
|---|---|---|---|
| Motor B | Persistence of the last observed log1p vibration RMS, +300 s | Historical MAE 0.04732 versus 0.04069 baseline; separate smoothing experiment gains only 2.64% | RETAIN_BASELINE; no complex-model promotion |
| Inverter A | Conditional Vce Ridge reference | Historical selected-policy MAE 0.1240 versus 0.1265 V, about 1.9% gain | RETAIN_BASELINE; retain archived selected-policy replay as historical evidence |
| Inverter B | Persistence of observed Vce, +60 s | Persistence selected in all four folds; MAE 0.1234 V | RETAIN_BASELINE; no claimed ML improvement |
| Thermal A | Persistence of inverter-inlet coolant temperature, +10 s | Historical aggregate gain about 2.1%, below 5% | RETAIN_BASELINE; historical RF/persistence fold mixture is not rewritten |
| Charging A | Persistence of observed current, +0.1 s | Historical aggregate gain 1.54%, below 5% | RETAIN_BASELINE; historical RF/persistence fold mixture is not rewritten |

The retained references are research comparators, not newly validated product
models. This decision does not switch the frozen Thermal/Charging runtime bundles
or reuse their mixed-policy uncertainty intervals for a new all-persistence
runtime. Such a deployment would need its own matched replay and calibration.
No baseline is asserted to have achieved physical EV fault acceptance.

Authoritative selection trace: [67/67 historical decisions](../reports/f03_selection_calibration_20261210/README.md).
The companion [machine-readable disposition](../plans/baseline_disposition_20261211.json)
pins the original code/protocols and supporting reports with SHA-256. Run
`python scripts/verify_baseline_disposition.py` to check that the frozen evidence
has not been modified. Hash verification proves preservation, not recomputation
of original-archive metrics. Changes to these pins require a new explicit review;
do not refresh them merely to pass a failing check.

Future replacement requires a separately frozen protocol and compatible unseen
data, development-only model/threshold selection, and the original usefulness
gate. These exposed test sets must never become a tuning set for a claim of
independent validation. P0.10 is DONE_REVIEW; the other P0 scientific gates remain
open independently of this disposition.

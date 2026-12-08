# Battery Subplan C2–C4 — archive reproduction and drift calibration
8 December 2026. Research continuation against Master Plan v2.0 and Battery Subplan §§4–6. No new physical EV validation; no model promotion.

## Original package reproduction
All five original package SHA-256 digests matched components/research_packages.json. Battery package e585f9e9d31e4a35cb74b8d8c8ffb2b6e45f7e5d51641a552067d39b5743c3a6 was extracted into a working copy and python scripts/run_battery.py executed successfully with Python 3.13.5, NumPy 2.3.5, pandas 2.2.3, scikit-learn 1.8.0, two numerical-library threads.
- 55,843 BMW raw CSV rows, 555 complete windows, 547 scored; selected MAE 1.419557 V vs electrical Ridge 1.142699 V.
- 636 NASA secondary capacity rows; 1,848 lab replay rows and 2,403 total common-contract events.
- 43 checks passed. NASA reference mean-cell MAE values reproduced exactly; CALCE reference tolerance 0.0001 passed (max source MAE difference 0.0000618013 pp).
- Primary NASA MAT and CALCE XLSX files are not included. Reproduction is of secondary capacity extractions, not fresh primary-file extraction.

## New retrospective experiment
Compare the existing drift-from-origin point baseline (not a newly trained model) with two calibration strategies: original-style fixed 90% empirical residual rank on the original disjoint calibration cell, and a fixed exploratory rolling radius using the last 30 matured residuals when at least 30 are available, otherwise retaining the source radius. At time t a residual may enter only when its target cycle <= t. The 30-outcome rule was authored for this exploratory comparison; no claim of prospectively registered independent evaluation. All four NASA cells have been exposed in prior experiments. Original held-out, fitting and calibration roles preserved, no model selection or threshold tuning against this comparison. Forecast origin, target and drift forecasts verified against original archived predictions (absolute tolerance 1e-9 pp). Perturbing capacity only after each of two cutoffs per fold left earlier point predictions and radii unchanged (24/24 checks).

| Horizon | n | Drift MAE pp | Drift pooled RMSE pp | Fixed coverage | Rolling coverage | Fixed width pp | Rolling width pp |
|---|---:|---:|---:|---:|---:|---:|---:|
| +1 | 612 | 0.468695 | 0.957720 | 87.7451% | 90.3595% | 2.023279 | 2.318308 |
| +5 | 596 | 1.143590 | 1.685616 | 86.9128% | 88.9262% | 5.543216 | 5.544243 |
| +10 | 576 | 1.566252 | 2.122039 | 86.6319% | 87.3264% | 7.012100 | 6.864554 |

All widths are pooled across forecast origins. Fixed drift coverage is not the same as coverage of the original tuning-selected model at +5/+10. Pooled rolling coverage meets nominal 90% at +1 only. The minimum cell coverage for rolling is 87.6543%, 82.9114%, 78.4314% respectively. The corresponding fixed minima are 76.5432%, 70.2532%, 67.9739%; the weakest cell is B0006 in all three cases. At +1 the improvement costs wider intervals. At +10 interval width decreases, but coverage is still inadequate. Neither procedure establishes a guaranteed 90% interval or field EV validity. No global acceptance flags modified.

## Reproduce
```bash
python scripts/audit_drift_calibration.py "<original battery ZIP>" --output drift_calibration_results.json
python -m pytest -q tests/test_audit_drift_calibration.py
```
The code verifies the archive digest before reading data. It emits all 24 cell/horizon/policy rows and 6 pooled summaries. Three local unit tests passed using the same functions (the repository version uses importlib for its path). Full project CI for this PR is pending at authoring.

## Open work
C2: primary NASA/CALCE source extraction and compatibility of a genuinely independent vehicle dataset. C3: Brand2 primary recall remains 62.5% below the unchanged 70% criterion; no threshold or alternative model promoted after outer outcomes. C4: confirm interval calibration on independent lab cells, and find independently measured vehicle pack capacities/fault dates for field targets; no evidence of independent EV failure prediction was created in this experiment. C5/C6 must be revisited only once supported capabilities are selected. Keep the prior research-scope integration accepted separately. Presentation work is deferred.

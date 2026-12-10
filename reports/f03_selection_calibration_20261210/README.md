# F03 — model selection trace and isolated-calibration development protocol
10 December 2026; audited main 60435bab79ff3f5e51781cd8acfd8a16a6a6f7d6 after PR #77 merged, research CI 48446688947 passed.

## Executed archive decision replay
All five original ZIP SHA-256 pins checked. Read actual historical candidate tables and recomputed 64 fold/task choices plus 3 CALCE source-horizon choices using only tuning/validation scores and the historical selection rules. All 67 matched. Executed script Git blob 80799dd5b47c8f31c17a1bf9826e6922920d64ee; no refit or test-driven promotion. NASA table here is historical; the separate F02 purge experiment found identical model choices, not a claim that historical tuning scores are identical.

| Task | Historical selection | Disposition |
|---|---|---|
| BMW voltage | Context Ridge 5, Electrical Ridge 1, RF 2 | Frozen voltage replay uses Electrical Ridge as a separately evaluated baseline. Not the original selection winner in 7/8 folds. Do not claim it is prospectively superior. Numeric usefulness and burden gates missing. |
| NASA/CALCE SOH | NASA drift 8, Ridge 4; CALCE drift 3 | Preserve historical selected-policy and baseline scores. No promotion by disclosed test MAE. |
| Motor A | Logistic 7, RF 1, majority 1 across 9 sensor/fold groups | Only vibration fold 2 complex candidate exceeds simple baseline by +0.1024 tuning F1. Fusion runtime is a fixed sensor contract, not proven best feature view. |
| Motor B | Persistence 3, Ridge 1, RF 2 | The three complex choices gain only 0.169%, 0.910%, 0.910% on tuning. Historical selection minimized tuning MAE without a minimum gain rule. A prospective 5% replacement gate would retain persistence in all six; this is a decision-rule trace, not a new test. Existing separately evaluated persistence runtime retained. |
| Inverter A | Ridge 3, RF 1 | RF fold 3 gains 13.007% on tuning; average held-out gain 1.9% below usefulness criterion. Keep historical evidence; no replacement based on test. |
| Inverter B | Persistence 4 | Retain baseline. |
| Thermal A | RF 2, persistence 2 | RF validation gains 5.389%, 6.308%; other folds 3.480%, 4.714% retain persistence. All satisfy original validation selection rule; held-out aggregate gain below 5% does not justify retroactive switching. |
| Thermal B | RF 12 | All twelve validation gains exceed 5%; held-out horizons meet MAE comparison. Scope is coolant-temperature forecast, not overheating risk. |
| Charging A | Persistence 3, RF 1 | RF fold 2 validation gain 6.629%; all original validation decisions correct; held-out aggregate gain 1.54%. |
| Charging B | HGB | Validation Brier 0.0690326 vs strongest baseline 0.0812459, gain 15.033%; preserve session-start target, not within-session prefix forecast. |

Reproduce: `python scripts/audit_tuning_selection.py "<original archive directory>" --output acceptance.json`. The archive script was executed locally, and source blob read back matches executed bytes. The new strict calibration evaluation below is separate.

## NC2023: fixed calibration-isolated protocol v14
Prior F02 showed all 417 outer calibration fold-member instances in v7/v8/v11 had also participated in inner validation. For this **retrospective development-only** experiment, freeze the existing outer test and final normal-only calibration members before inner selection, then restrict every inner fit/calibration/validation split to the remaining development group. Across the 15 actual outer folds:
- Brand1: 87 development normals, 24 positives, 47–48 final calibration normals; 3 inner folds feasible.
- Brand2: 16–17 development normals, 12–13 positives, 10 final calibration normals. Original 3-fold rule cannot meet minimum 9 inner calibration normals and 4 fit normals. Fix 6 inner folds for all five outer folds, chosen solely by available class counts. Validation must contain both labels; no fallback to weaker sample requirements.
- Brand3: 46–47 development normals, 7–8 positives, 26 final calibration normals; 3 inner folds feasible.

Checked actual manifests and class-count feasibility before creating the protocol. Freeze seed 20261210, two original old-feature estimators (v11 old logistic/ET), v9 ranking procedure, same normal-only 90th order statistic and strict > alert threshold. Fit feature scaler only on fit data. SHA-256 pins on existing processed feature tables and Git blob of role manifest. No source or test-based hyperparameter search. All 347 IDs are exposed from historical work: this is separation for the new experiment, not genuinely untouched calibration/test across the research program. Raw conditional-response caches not established for this increment; do not call it a full six-candidate v11 rerun. The original v11 remains unchanged.

New script: `python scripts/strict_calibration_v14.py --output <fresh-path>` from components/battery/ev_validation. Expected (not yet executed/attested) 15 outer folds, 60 inner folds, 120 inner fits and 15 final fits. CI runs the actual new experiment and stores aggregate-only summary (no per-vehicle predictions/model binaries). New tests check actual role inventory, overlap rejection, insufficient normal count. Hosted execution and tests pending. No claims about new scores until receipt is inspected.

## Status
F03 PARTIAL. Historical choices verified; corrected calibration protocol implemented, execution pending. Need inspect actual v14 results and, if raw conditional-response source can be lawfully restored, separately freeze the full six-candidate comparison. F04 should examine uncertainty with small independent groups and missing future outcomes, and F05 should implement scientifically grounded episode lifecycle. No change to existing models, thresholds, runtime digests or global acceptance flags.

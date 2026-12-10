# F03 reserved-calibration protocol — 10 December 2026

Base 60435bab79ff3f5e51781cd8acfd8a16a6a6f7d6 (PR #77 merged; CI 48446688947 passed). New **development-only** protocol, recorded before executing its new scores. Historical outer fold and final calibration membership are fixed to the exact v11 roles CSV blob 664da45e0e1b787b2b9841d6c14686dcc2ad7dd1. All 347 identifiers have already been exposed; this is not prospective independent validation.

## Feasibility actually computed from full v11 CSV

| Brand | Outer folds | Development normal counts | Reserved calibration normals | Minimum inner training normals before inner calibration | Minimum normal fit after original inner calibration |
|---|---:|---|---|---|---|
| 1 | 5 | 87 | 47–48 | 58 | 37 |
| 2 | 5 | 16–17 | 10 | 10–11 | 1–2 |
| 3 | 5 | 46–47 | 26 | 30–31 | 19–20 |

The original roles() requires at least nine normal calibration objects and four normal fit objects. Brand2 cannot sustain this design in all three inner folds. No reduction of the minimum sample sizes, no merging of test or calibration into selection. Brand2 uses a fixed standardized logistic C=.1 baseline without inner model choice, not a claimed winning model. This asymmetric experiment is not a direct like-for-like comparison of representation families across profiles.

## Locked experiment

* 324 already retained old features only, original feature table SHA-256 verified against the v11 freeze. Raw conditional-response features are intentionally excluded; this is not a rerun of the six-candidate v11 study. Raw preprocessing provenance still open.
* Reserve original final normal calibration and outer test first. Brand1/3: stratified three-fold selection on remaining development only, with separate internal normal calibration according to existing roles(), same two old-feature candidate families and hyperparameters from v11, existing v9 rank_candidates rule. Brand2: fixed logistic, no inner selection. Fit final model on reserved development; calibrate with original finite-sample 90% normal order statistic and strict >. Outer results never affect choice.
* Report per-profile AUC, AP, recall, FPR, exact binomial intervals and confusion counts using existing metric helper. Numeric gates AUC≥.75, recall≥.70, FPR≤.10, AP>prevalence unchanged. No new outer-driven tuning, candidate expansion or model promotion.
* This run is scheduled as an explicit battery-checkpoint CI step on already committed feature tables. It logs aggregate metrics and fold sizes only, not per-EV predictions. It must pass the membership and hash gates. No completed model scores are claimed at protocol authoring.

## F03 model-disposition audit

The existing threshold trace distinguishes training/selection rules from observed outer metrics. A failed held-out usefulness gate is **not permission to choose the outer-test winner**. Keep all historical frozen artifacts and scoped runtime behavior; proposed alternatives require a separately locked development procedure and future confirmation.

| Task | Current historical runtime/evidence | F03 decision |
|---|---|---|
| Battery A | Electrical Ridge 1.142699 V vs historical tuning-selected 1.419557 V; separate NC2023 development classifiers | Keep electrical comparator as explicitly retrospective runtime, not independent winner; no NC2023 promotion. |
| Battery B | NASA selected procedure and drift comparators; CALCE source-only drift at all horizons; separate INL half-local | Keep historical choices; NASA inner issuance purge unchanged decisions. No selecting drift retrospectively by external NASA scores. |
| Motor A | Fusion-only current runtime; vibration/currents/fusion separately trained; mean-fold SVM/RF vs majority/RMS/logistic gain +.07765/−.06865/+.06572 respectively | Logistic is grouped as a protocol baseline even though it is ML. Do not infer chosen fusion model beats baseline (selected fusion fold names logistic, majority, logistic). Add explicit sensor-specific inference branches later; do not automatically choose highest held-out F1. |
| Motor B | Persistence comparator 0.04069 vs selected 0.04732 | Keep labeled comparator runtime; exploratory smoothing gain 2.64% insufficient. |
| Inverter A | Device-specific Ridge/RF, 1.9% test MAE gain below 5% | Preserve selected procedures for replay, not proven usefulness. Future selection-only baseline rule; no test-driven change. |
| Inverter B | Persistence chosen all folds | Retain; ML candidate worse. |
| Thermal A | 10 s selected expectation; 2.1% held-out gain below 5%; original validation selection gate already applied | Retain historical result, do not overwrite based on test. |
| Thermal B | 30/60/120 s forecasts; gains 17.2/25.9/34.1% | Retain temperature forecasts only. |
| Charging A | Three persistence folds, one RF; macro-trial gain 1.54% below 5%; validation gate already applied | Retain historical result; category holdout not permission to replace selected fold post-test. |
| Charging B | Frozen start-risk HGB, Brier 0.08010 vs history 0.09096 | Retain start-risk baseline only, not in-session prefix capability. |

Sources: [threshold trace](../g5_source_scenario_20261204/protocol_threshold_trace.md) (from repository root use reports/g5_source_scenario_20261204/protocol_threshold_trace.md), actual v11/v7/v9 selection code, role and exposure audit, frozen metrics. F03 remains partial until actual corrected experiment completes and selection/feature contracts are reviewed. No global flags or frozen model versions changed.

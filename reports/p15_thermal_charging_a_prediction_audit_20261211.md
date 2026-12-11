# P1.5 — Thermal and Charging A prediction-level audit, 11 December 2026

PASS_SCOPED. Executed a local Python audit of original prediction Parquet members, after SHA-256 verification of the original archives and member bytes. PyArrow was unavailable; adapted the existing repository Thrift/Snappy column decoder to the exact pinned prediction schemas, including PLAIN boolean selection flags. No general Parquet compatibility claim. All 80 candidate groups and their saved selection flags matched original test tables; 280 numerical comparisons passed at rtol/atol 1e-10. 1,479,740 candidate prediction rows, 369,935 selected rows; repeated candidates/horizons are not independent assets.

| Domain | Candidate rows | Selected rows | Groups | Numeric checks |
|---|---:|---:|---:|---:|
| Thermal | 676832 | 169208 | 64 | 224 |
| Charging A | 802908 | 200727 | 16 | 56 |

Thermal original equal-device MAE comparison, with pooled RMSE and coverage explicitly separated:

| Horizon (s) | Selected MAE C | Persistence MAE C | Relative reduction | Pooled RMSE C | Pooled coverage |
|---|---:|---:|---:|---:|---:|
| 10 | 0.28632023305030674 | 0.29240909641716095 | 0.020823098328540457 | 0.41117734486447644 | 0.8929006555918699 |
| 30 | 0.3661143692706387 | 0.44211977603346275 | 0.17191134819780474 | 0.4902529739982327 | 0.8911656389174375 |
| 60 | 0.45448636202357473 | 0.6136667659902098 | 0.2593922512811693 | 0.5992416690278564 | 0.8933800681134562 |
| 120 | 0.602338700896939 | 0.9144895222225328 | 0.3413388712939619 | 0.7898619383249792 | 0.9187712640669982 |

Charging A: macro-trial MAE 0.10832630635714177 A vs persistence 0.11001625487848489 A; relative gain 0.015360898470955009 (below 5%). Pooled MAE 0.09538727734907985 A, RMSE 0.329565476685168 A, mean interval width 0.3792474479756405 A. Original coverage rule abs(error) <= (upper-lower)/2 + 1e-12 A reproduces 0.9530855340836061. Strict endpoint comparison produces 0.9502807295480927; initial strict check failed against original fold coverage. The original archive scripts run_monitoring.py and verify_monitoring.py explicitly use the tolerance. Re-execution with the documented rule passed all 56 comparisons; both results are retained, not a threshold change.

## Evidence hashes

| Item | SHA-256 |
|---|---|
| Thermal archive | 6da89f202900fcab9d2d624ae4fcb34155a7d3c1ea70ad189a22c1a0d254e8b4 |
| Thermal predictions.parquet | 3462d14ce5f646242e4f6bc2de412f5005fbdb2d9db5d74550c6da2ef27426a0 |
| Thermal test_metrics.csv | 467f4627ceabc8ee71c25e335d2e3c4597ae2de0092c5f99e43acd96b534522a |
| Charging archive | 9907a93b1be4d515933a3dfa29d66b723b0e67f87a8913b1bd91d998f7ab4160 |
| Charging monitoring predictions.parquet | d36aea56b2c280a37b28a9890a28f2119bac67404700e48ebcaba60c985c62ba |
| Charging monitoring test_metrics.csv | 19ae55c439048b95ef23018c431d9bd9303f8f37c78137492d748123362e0863 |
| Local detailed JSON receipt | de33809edf43f384ab0bac79c2bd90f90aa5fab3979d2a16a36832dd94f07ebc |
| Executed local audit script | 43f5053d930829b6b31f31de6c9d26d94b630eba04f0eb31e56d9ef188f40f4d |

The detailed receipt and script were generated locally and delivered separately, not committed by this report. All five original archive hashes were also rechecked before this audit. No new training, raw sensor truth reconstruction, notification-rate recomputation, independent EV field validation or scientific acceptance. Original model choices and thresholds unchanged. P1.5 remains PARTIAL: v14/INL individual predictions, remaining CALCE historical aggregate comparisons, PPTX alignment and final CI.

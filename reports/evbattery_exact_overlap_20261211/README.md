# EVBattery — executed exact signal reuse screening (11 December 2026)

## Provenance

[Hosted run 48706937981](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/actions/runs/48706937981), execution revision `82120281f5438d6b899b858f343a6275f53f6554`, job 149720374269 completed successfully. Corrected member selection, pinned five original Figshare archives, synthetic test step, both candidate screens and artifact publication succeeded. The earlier run 48706536817 failed its source inventory guard and remains documented.

Artifact 16483657682, `evbattery-exact-overlap-aggregate.zip`, 963 bytes. Downloaded original ZIP and independently computed SHA-256 `9b2394125f65ecb19a03d451b08c727c3f036a9737bfca7c844468905251dae4`, equal to GitHub's artifact digest. Opened both JSON files in Python. The JSON receipts here transcribe the actual aggregate outputs (no raw data or IDs).

## Actual results

| Candidate | Released IDs | Snippets | IDs with exact reuse | IDs without exact reuse |
|---|---:|---:|---:|---:|
| EVBattery dataset1 | 217 | 629121 | 0 | 217 |
| EVBattery dataset2 | 198 | 472829 | 0 | 198 |
| Archive-ID sum | 415 | 1101950 | 0 | 415 |

141049600 nominal snippet rows (128 rows each); overlapping windows are not independent records. For each candidate, all 347 NC2023 released IDs and 700582 windows were scanned: brand1 198/476739, brand2 49/194245, brand3 100/29598. All six source-pair comparisons reported zero exact vehicle-ID reuse pairs, zero candidate IDs with exact reuse, and zero matching window-pair occurrences.

## Decision

Exact six-channel float64 fingerprint screening PASS (scoped). It excluded transformed time and ambiguous voltage channel. It does not demonstrate that all 415 archive IDs are distinct physical EVs, that there is no tolerance/shifted/perturbed overlap, or that candidate1 and candidate2 do not overlap each other. Dataset3 remains excluded because of the documented overlap with NC2023 brand2. All candidate physical identity, clock, adjudicated dated fault outcome, model freeze, and scientific acceptance gates remain open. Individual outcome values were not used. No model fit, prediction, score or new external metric.

Next: register and execute a tolerance/shifted-content screen and candidate-vs-candidate reuse screen, independently establish physical cohort identity and dated outcomes; retain original acceptance requirements. Separate retrospective health-label research from dated physical-fault validation. New receipt validator is an additional engineering check, not a scientific admission rule.

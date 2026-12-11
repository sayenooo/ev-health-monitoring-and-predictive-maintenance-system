# P0.5 CORA repeat-level feature feasibility protocol — 11 December 2026

Predeclared follow-up to the four original-signal receipt, not a new independent field cohort. Fixed publisher dataset 10.34810/data2500 v3.0. Exactly H and BD, F50 transient, repetitions 1–5, Vx and C1, 20 file IDs pinned from the verified publisher inventory. The first repetition was previously checked for format/finite values; no signal feature values or repeat separation used to select thresholds. All 20 must match original publisher MD5, exact scalar shape (Vx 90,000; C1 120,000), finite values, and no exact duplicate payloads. Expected 2,100,000 scalar values. No fallback to other files. No time vectors in this bounded experiment; no cross-source calibrated unit claim.

Compute per complete signal centered RMS, Pearson kurtosis (population fourth standardized moment), crest factor, matching the three time-domain definitions in the existing Paderborn ingestion script. Do not compute spectral-band features without verified clocks. Summarize each channel and feature within each condition (mean, sample SD, coefficient of variation, min/max), damaged/healthy mean ratio, fraction of all 25 cross-condition ordered pairs in which BD exceeds H (ties half), and whether ranges are disjoint. No statistical independence assumed, no inferential p-values, no supervised model fitting, no held-out accuracy claim. Even perfectly separated repeats may be same-rig operating effects; these are ten condition/repeat combinations, not ten distinct motors. No Paderborn model transfer, no imputation of missing force/torque or mechanical RPM, no EV diagnosis or RUL acceptance. The outcome is descriptive laboratory feature feasibility only.

All outputs aggregate per signal; no waveform publication. P0.5 WAITING_ACCESS unchanged pending physical traction motor identities and outcomes.

## Executed results

[Run 48803689630](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/actions/runs/48803689630), job 150048169781, exact head `337e1b8b9408a073560c7d13f301fc0a1d88c86a`: PASS. [Aggregate receipt](../reports/p05_cora_repeat_features_20261211.json). All 20 original MD5 checks passed, 20 distinct SHA-256 hashes, 29,552,538 downloaded bytes, 2,100,000 finite values. Includes the four earlier audited signals; not additive to that sample count.

| Channel | Feature | Healthy mean | BD mean | Relative change | Disjoint observed ranges |
|---|---|---:|---:|---:|---|
| Vx | centered_rms | 0.367273 | 0.332683 | -9.418% | yes |
| Vx | pearson_kurtosis | 3.544419 | 3.880249 | 9.475% | yes |
| Vx | crest_factor | 4.362042 | 5.620007 | 28.839% | yes |
| C1 | centered_rms | 1.428714 | 1.404129 | -1.721% | yes |
| C1 | pearson_kurtosis | 1.513873 | 1.516783 | 0.192% | no |
| C1 | crest_factor | 1.902312 | 1.969045 | 3.508% | no |

Four of six feature/channel comparisons have disjoint observed ranges. BD RMS decreases for both channels; Vx kurtosis and crest factor increase. C1 kurtosis and crest-factor ranges overlap. All six outcomes reported; no threshold selected. Cross-condition pair direction is a descriptive statistic on repeated runs, not held-out AUC, accuracy, or evidence of independent physical motors. No calibrated cross-source units, time vectors, torque or force verified. No trained model or changed Motor A/B claims. P0.5 remains WAITING_ACCESS. Research CI 48803689486 passed, and PR #220 merged at 2613ff8.

# P0.8 — measured-prefix threshold transfer burden (12 December 2026)

Recomputed aggregate differences from two pinned retained Autosun receipts; no raw acquisition, new training or threshold choice. The 5/10/15-minute cohorts are different retrospective observed-through-landmark subsets; do not add their counts as distinct sessions or treat changes over landmarks as paired lead-time effects.

| Landmark | Net TP vs fixed .5 | Net FP vs fixed .5 | Net FP / net TP | Net TP vs first snapshot (calibrated) | Net FP vs first snapshot (calibrated) |
|---|---:|---:|---:|---:|---:|
| 5 min | 332 | 1928 | 5.81 | 94 | -8 |
| 10 min | 196 | 1862 | 9.50 | 61 | -32 |
| 15 min | 140 | 1788 | 12.77 | 50 | -13 |

These are **net differences in aggregate confusion counts**, not verified per-session transitions or operational cost estimates. At each landmark measured prefix has more label-positive detections and fewer false-positive counts than the first-snapshot model under their respective calibration-derived thresholds. Compared with its own fixed .5 cutoff, the additional label-positive detections come with substantially increased false positives. Both numeric goals remain unmet in every pooled landmark. Fold 4 contains 550/1164, 393/859, 310/699 positives and accounts for 315/514, 219/361, 179/279 missed positives respectively. Fold 2 FPR is 13.80%, 12.76%, 12.88%; calibration caps do not guarantee test caps.

Previous separate 4-train-fold experiment Brier skill relative to first snapshot is 4.03%, 9.42%, 13.27%; do not attribute these scores to the 3-train-fold threshold-transfer fits. Source owner codes are not independently verified physical posts. No event time, actual receipt clock or compatible technical-termination label, so this is not prospective Charging B acceptance. Six tests registered; CI pending. P0.8/P0.9 PARTIAL. RC4 unchanged.

# P0.7 McMaster auxiliary warning-policy replay — protocol (12 December 2026 KST)

Reproduce prior 14 run/six family holdout and fixed ridge peak fit, source hashes, exact reference and per-run peak MAE/crossing confusion. All source/test outcomes previously exposed. No tuning, no independent claim. Numerical forecast remains unchanged ridge. Compare four deterministic alert policies: linear trend alone, ridge alone, union (either predicts crossing), intersection (both predict crossing). Evaluate only current pack maximum below fold-specific train reference. Report counts, recall, FPR, precision per run and pooled descriptively. No threshold shifts or winner selection.

Count distinct observed upward crossing samples attributable to positive prediction origins: assign each at-risk positive origin to the first future sampled temperature at or above reference within complete 120 s horizon. Require preceding sample below reference, one-second adjacency. Count sample index within each run once. For each alert policy, count those attributable samples with at least one preceding true alert, and report earliest available lead time within the evaluated origins. This is not a census of all physical events, and not a fault diagnosis; overlapping windows may refer to the same crossing, multiple threshold oscillations may refer to the same physical condition. No event false-alert rate inferred from window FPR. Do not treat empirical fold thresholds as manufacturer safety limits. No raw telemetry or per-origin predictions published. All policy results retained; no production promotion; P0.7 PARTIAL.

Prior source: [forecast results](BDAPP_P07_MCMASTER_FORECAST_RESULTS_20261212.md). 

## Executed replay

[Run 48815047063](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/actions/runs/48815047063), job 150088368071, exact head `c9b3947b9cf4d278ae516cd1ce5be19eed84b124`: PASS. Research CI 48815046840 PASS; #243 merged at 51936c8. [Full aggregate receipt](../reports/p07_mcmaster_warning_policy_20261212.json). Prior per-run peak MAE and crossing confusion reproduced. All 14 runs / 3,632 origins; 3,405 at-risk origins and 36 positive windows. Per-run counts reconciled with aggregate; three attributable first sampled upward crossings total.

| Policy | TP | FP | FN | TN | Recall | FPR | Precision | Detected crossings | Earliest lead (s) |
|---|---:|---:|---:|---:|---:|---:|---:|---|---|
| trend | 30 | 30 | 6 | 3339 | 83.333% | 0.890% | 50.000% | 3/3 | 95, 112, 119 |
| ridge | 19 | 2 | 17 | 3367 | 52.778% | 0.059% | 90.476% | 3/3 | 42, 45, 89 |
| either | 33 | 30 | 3 | 3339 | 91.667% | 0.890% | 52.381% | 3/3 | 95, 112, 119 |
| both | 16 | 2 | 20 | 3367 | 44.444% | 0.059% | 88.889% | 3/3 | 42, 45, 89 |

Union adds three positive windows without additional false-positive windows relative to trend, but no additional distinct attributable crossing or earlier warning. Every policy detects the same three crossings. Union/trend run-specific FPR reaches 19.565% in US06_25C (9/46 negatives), despite pooled 0.890%; do not conceal heterogeneity with pooled rates. Three crossing samples are not independent physical faults. Lead times are retrospective sample-clock lead, not verified receipt or operational alert delivery times. Numerical ridge peak forecast remains unchanged. No selection, no production promotion, no safety claim. The original CUPRA inlet threshold, fault event labels and independent physical EV validation remain absent. P0.7 PARTIAL. Avoid further tuning on exposed same-pack cohort.

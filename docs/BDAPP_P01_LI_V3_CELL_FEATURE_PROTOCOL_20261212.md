# P0.1 Li V3 descriptive cell-voltage feature census — protocol

Prespecify eight features before computing them on exact publisher RAR MD5/SHA-256; all 3407 paired snapshots (50 rows x 14 channels). Each column compared to the median of the other 13 columns at the same row; absolute residual mean/p95, signed mean, residual population SD, maximum absolute adjacent residual difference, absolute first-to-last residual change, voltage range, fraction of rows where the cell is strictly outside the other cells' extrema. No clock verified, so differences are per sample, not rates per second; full 50-row snapshot is descriptive, not pre-fault causal prediction. Codes 0–4 are publisher labels, no independent diagnosis semantics adjudicated. Report quartiles and medians by released code; within each mixed snapshot compare feature values of nonzero (and each individual nonzero code separately) vs zero cells via fraction of pairwise greater values plus half ties, then mean and median with equal weight per snapshot. Direction fixed as larger; signed residual may be lower for some codes. No classifier, fitting, split, thresholds, performance claim, selection, confidence intervals or independent identity inference. No raw rows, snapshot IDs or per-cell outputs. Prior exact overlap census is not proof of independent vehicles. P0.1 PARTIAL, P0.2 NOT_ACCEPTED unchanged.

## Executed results

[Run 48817893338](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/actions/runs/48817893338), job 150098461633, source revision cca33779c2bc8bbba5a1e2590bb601506b97a6cf; research integrity 48817893171 PASS. PR #253 merged at eca5ad90f9cea42d7edd3577368fec0137a32344. [Full aggregate receipt](../reports/p01_li_v3_cell_features_20261212.json). All 3,407 paired snapshots and 47,698 cell-snapshot records (381,584 features), synthetic guards passed.

| Fixed feature | Mean concordance in 2,236 mixed-label snapshots |
|---|---:|
| mean_abs_peer_residual_mv | 0.985443 |
| p95_abs_peer_residual_mv | 0.992217 |
| signed_mean_peer_residual_mv | 0.070264 |
| residual_sd_mv | 0.820831 |
| max_abs_residual_step_mv | 0.774300 |
| abs_residual_change_mv | 0.762890 |
| voltage_range_mv | 0.696287 |
| fraction_unique_peer_extreme | 0.905124 |

| Released label | Cell-snapshot count | Median mean absolute residual (mV) | Median residual SD (mV) |
|---|---:|---:|---:|
| 0 | 44802 | 2.90 | 1.0247 |
| 1 | 1659 | 28.68 | 1.2806 |
| 2 | 426 | 21.75 | 9.4843 |
| 3 | 503 | 9.90 | 9.7605 |
| 4 | 308 | 140.18 | 2.2494 |

Absolute P95 residual is highly concordant within observed snapshots; signed residual generally lower in nonzero cells (direction fixed in protocol). Categories 2 and 3 have larger temporal residual variation, while 1 and 4 show negative mean offsets. No classification performance or physical mechanism inferred. Label construction could itself use voltage deviations; no independent label adjudication, identity, calendar clocks or pre-event evidence. All eight features and all code-level quartiles/concordance retained. Do not optimize or promote based on these exposed descriptive results. P0.1 PARTIAL, P0.2 NOT_ACCEPTED.

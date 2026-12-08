# Battery C2/C4 — CALCE transfer of the frozen rolling interval policy
8 December 2026. PR #54 research CI 47977807088 passed and merged at c2743a6e8ce58bace266f0967ad58265c0fd59d5. This follow-up uses its fixed 30 matured-outcome rule and rank 28, without changing parameters on CALCE outcomes. No model promotion or independent physical-EV validation.

## Executed laboratory transfer
The original Battery ZIP SHA-256 matched the pinned registry. Read the original 5,662 secondary CALCE capacity measurements (six CS2 cells), frozen NASA B0018 calibration radii, issued forecasts and source-fixed summary. Recomputed every target and drift prediction from the uncleaned discharge-capacity column and first observed reference, using the original recorded-measurement horizon rather than assuming continuous physical cycle IDs. Verified original predictions and interval bounds to 1e-8 pp; reproduced fixed-policy counts, MAE, coverage and widths. For each of 18 cell/horizon groups, perturb capacities only after each of two issuance cutoffs; earlier forecasts and bands unchanged (36/36). Three local unit tests passed (rank, matured outcomes, invalid input). Original CALCE cells were already studied; this is retrospective transfer across laboratory sources, not a new untouched cohort.

| Horizon | n | MAE pp | RMSE pp | Fixed coverage | Rolling coverage | Fixed width pp | Rolling width pp |
|---|---:|---:|---:|---:|---:|---:|---:|
| +1 | 5626 | 1.174862 | 5.094073 | 91.0771% | 90.0462% | 2.516262 | 7.586376 |
| +5 | 5602 | 1.655209 | 5.300701 | 91.8958% | 88.3434% | 6.352890 | 9.767786 |
| +10 | 5572 | 1.975455 | 5.514106 | 91.7983% | 86.2706% | 8.610104 | 10.489616 |

16,800 forecasts, 36 cell/horizon/policy rows; pooled by forecast origin. Point forecasts identical across interval policies. Rolling coverage is worse and widths are larger at all horizons; at +5/+10 nominal 90% is missed. Worst cell coverage fixed 89.04/89.95/89.20%, rolling 89.73/86.01/83.82%. Retain original source-fixed interval baseline for this comparison; do not tune rolling window on these exposed results. No claim that the fixed policy guarantees coverage on unseen cells. Source is third-party derived capacity, not primary CALCE XLSX.

## C2 source search update (metadata screen only)
- Wang & Fan, Batteries 2026, DOI 10.3390/batteries12110441: 88 vehicle records, underlying telemetry and direct identifiers confidential according to data availability statement. Not admitted. https://www.mdpi.com/2313-0105/12/11/441
- Scientific Reports segmented regression study, DOI 10.1038/s41598-024-82960-0: data available on reasonable request. Not downloaded or admitted. https://www.nature.com/articles/s41598-024-82960-0
- New energy vehicle fault identification study, PMC13058150: data available on reasonable request. Not downloaded or admitted. https://pmc.ncbi.nlm.nih.gov/articles/PMC13058150/
- TUM pack-capacity measurement source (DOI 10.1038/s44406-025-00010-8, mediaTUM 1765567) is a capacity candidate, already related to earlier TUM/Bilfinger overlap audit; no evidence of compatible dated fault labels or new independent VINs. https://github.com/TUMFTM/nature_soh
- Prior M04 admission decisions and Brand2 10/16 primary recall unchanged. No new Brand2 scoring or training. Actual private source access and identity overlap verification remain blockers.

## Reproduction
```bash
python scripts/evaluate_calce_rolling.py "<original battery ZIP>" --output calce_rolling_results.json
python -m pytest -q tests/test_calce_rolling.py
```
The script emits per-cell metrics and pooled summaries; full repository CI is pending at authoring. Next: obtain independently identified compatible EV cohorts and primary measured capacity or dated fault outcomes; proceed with other component research while acquisition remains blocked. Do not mark C2/C3/C4 fully closed.

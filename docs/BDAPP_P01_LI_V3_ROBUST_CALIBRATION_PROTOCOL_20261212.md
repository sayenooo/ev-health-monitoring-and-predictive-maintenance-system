# Li V3 Hybrid MAX — robust calibration sensitivity protocol

Follow the retained #273 experiment, which found 88.0590% pooled recall, 10.8454% pooled FPR and 0.952567 mean within-block AUC, with maximum block FPR 22.9437%. The hypothesis is that a conservative calibration rule may reduce transfer failures. This is a follow-up on already exposed data, not a blinded or confirmatory test.

Keep the same pinned archive, four features, normal-only scale fit, fixed Hybrid MAX formula and five lexicographic release-order blocks. For each held-out block, use only all-zero snapshots in the other four blocks. Compare the complete fixed 2x3 grid:

- Pooled threshold: exact order statistic of pooled calibration normals.
- Worst-training-block threshold: maximum of the four separate calibration-block cutoffs on the common pooled-calibrated score scale. This controls the empirical FPR in each training block, not a probabilistic guarantee for future blocks.
- Budget sensitivity: 10%, 7.5%, 5%, represented as exact fractions. These are fixed before running the new grid, but motivated by the previously observed FPR exceedance. The 10% pooled policy must exactly reproduce all five Hybrid MAX threshold/confusion/AUC rows.

For sorted normal scores of size n and rational budget a/b, cutoff index n-1-floor(n*a/b); alert strictly above cutoff. No fallback, target-block fitting, adaptive selection, changed score, test tuning, or claim of optimal threshold. All six results must be retained, including failures. Report calibration group counts, per-block confusion, pooled recall/FPR, AUC/AP, worst-block FPR, minimum recall, blocks satisfying all three numerical goals, and code-present recall/counts (overlapping strata). ROC-AUC is unchanged because the score is unchanged; any change in thresholded recall/FPR is an operating point tradeoff. No statistical independence assumption.

P0.1 PARTIAL / P0.2 NOT_ACCEPTED; physical vehicle identity, onset timing and independent field cohort remain unverified. No policy promoted. Raw data not published. Execution receipt pending.

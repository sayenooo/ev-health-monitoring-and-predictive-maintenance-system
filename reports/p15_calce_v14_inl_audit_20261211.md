# P1.5 — CALCE, Battery v14 and INL audit, 11 December 2026

Executed independent local CALCE prediction arithmetic from SHA-256-verified original Battery ZIP e585f9e9d31e4a35cb74b8d8c8ffb2b6e45f7e5d51641a552067d39b5743c3a6. 67,200 policy rows (16,800 distinct issued keys, four policies per key), no duplicate policy keys. Compared absolute errors, interval hits, widths and joined target values on every row. All 12 policy aggregates, 72 cell-policy aggregates, per-cell persistence metrics and three pooled horizon rows matched full precision historical tables at rtol/atol 1e-10. Total strict numeric assertions including v14: 269,487. Maximum CALCE full-precision aggregate discrepancy 3.56e-15. The rounded reference/calce_pooled.csv is separately retained; one value exceeds ordinary four-decimal rounding tolerance: +1 source MAE 1.1748 vs 1.1748618013386345 (delta 0.0000618013386344). No source replacement or relaxed full-precision gate.

| Horizon | n | source MAE pp | online MAE pp | persistence MAE pp |
|---|---:|---:|---:|---:|
| 1 | 5626 | 1.1748618013386345 | 1.166833857130892 | 1.1796904122111946 |
| 5 | 5602 | 1.655208961322159 | 1.6666947309175566 | 1.682129933953141 |
| 10 | 5572 | 1.9754552201016997 | 2.0031295816158337 | 2.069202278468482 |

## Battery v14

Retrieved CI artifact 16402373862, CRC passed; sole member strict-calibration-v14.json SHA-256 69ee6c5afceca3d2d9a6a98e1ba00f5aa12137ac1f63433cc7c36e226434e922 exactly matches prior recorded digest. All three profiles' counts, recall, FPR, prevalence and exact binomial Clopper-Pearson 95% intervals independently recalculated. Precision derived 59.375%, 83.3333%, 42.8571%. All 24 scalar comparisons passed exactly. All 347 vehicles remain exposed development data; no profile meets recall >=0.70. Artifact contains aggregates and selections only, no individual scores; AUC/AP cannot be independently recomputed from this artifact. Inspected strict_calibration_v14.py: evaluate constructs individual results in memory but returns aggregate scores and choices. No new training or individual scores generated in this increment.

## INL

Retrieved original component research report, Git blob b7c1b8b035819a4ecb3e5065ef84c590ffabfa3c. Its four rounded per-VIN absolute errors (Ah) are 0.882, 0.046, 3.036, 5.252; corresponding persistence 4.100, 2.400, 6.600, 3.700. Arithmetic means 2.304 and 4.200 Ah, 45.142857% reduction using rounded values; three of four improve. Full precision retained earlier aggregate 2.3037271601994913 vs 4.1999999999999975 Ah (45.149353%). No individual actual/predicted capacity values recovered in this increment, so not an independent prediction-level INL check. Four VINs rather than original eight.

Local detailed CALCE/v14 JSON receipt SHA-256: 8d44e2a8192c5caac62b9f6e8e4c4b090144ced7015f3ca40f184d3a42b0d773. Executed script SHA-256: 47550c839dd5e8a90e5d3f417893c70f7c8bae5698512f67d227276fa36a1f7b. Local files delivered separately; this commit contains aggregate text only. CALCE prediction table comparison PASS_SCOPED; historical primary chronology/identity limitations unchanged. v14 and INL individual predictions remain open; PPTX and final CI remain open. No scientific acceptance, model refit, or threshold changes.

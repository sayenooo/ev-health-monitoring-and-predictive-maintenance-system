# P0.3 — cross-receipt reconciliation (12 December 2026)

Reconciled the five retained aggregate receipts at the exact Git blob identities recorded in `scripts/reconcile_p03_receipts.py`. Independently recomputed the cross-receipt per-cell inventory and weighted mean from the stored aggregate values in this review. No raw acquisition or re-execution of original extraction.

| Diagnostic | Reconciled value |
|---|---:|
| CALCE historical capacity reconstruction | 5662/5662 |
| Original workbooks and parsed rows | 152 / 1767528 |
| Retained non-overlapping per-cell timelines | 150 workbooks / 1755993 rows |
| Repeated parsed rows excluded from sensitivity timeline only | 11535 |
| CALCE counter discrepancy <=1 mAh | 5661/5662 |
| CALCE counter discrepancy <=10 mAh | 5662/5662 |
| Weighted mean absolute counter discrepancy | 0.000008747950241358572 Ah |
| NASA artifact unique discharge keys within 20 ppm | 636/636 |
| NASA reconstructed MAE | 0.0000011138270115698138 Ah |

Six archive pins agree across reconstruction, counter and chronology receipts; each per-cell row/workbook/cycle count also agrees with the trace screen. The CALCE counter is not independently attested as a separate instrument. NASA's official linked archive remains unverified; new source search found references to the same S3 URL and other extracted mirrors, not an independently authenticated publisher ZIP. The randomized NASA dataset is a different experiment and does not replace FY08Q4. Earlier NASA original-address request is marked sent but nondelivery was documented; replacement support inquiry remains a draft. No duplicate email sent.

The verifier checks receipt byte identity (Git blob, permitting checkout CRLF normalization), aggregate consistency and conservative scope flags. Seven regression cases added; CI pending. This is not a fresh source-backed replay, validation of physical identity, or official algorithm attestation. Preserve historical rows and the two localized CALCE exceptions. P0.3 remains PARTIAL; P0.4 remains PARTIAL. No RC4 changes.

```bash
python scripts/reconcile_p03_receipts.py
python -m pytest -q tests/test_reconcile_p03_receipts.py
```

# P0.7 — warning lead sensitivity and false-alert concentration (12 December 2026)

Recomputed descriptive results from three pinned retained McMaster receipts; no new raw replay or model fit. 14 runs, six filename families, 3405 at-risk decisions, 36 overlapping positive windows, three sampled reference upcrossings. Empirical reference levels are not OEM thresholds.

| Policy | Observed crossings with lead >=30s | >=60s | >=90s | >=120s |
|---|---:|---:|---:|---:|
| Trend | 3 | 3 | 3 | 0 |
| Ridge | 3 | 1 | 0 | 0 |
| Both | 3 | 1 | 0 | 0 |
| Either | 3 | 3 | 3 | 0 |

These are counts among three exposed events, not independent field sensitivity or a newly selected lead-time requirement. Ridge has two false-positive decision windows, both in HWFET; trend has 30, of which 19 in HWFET, nine in US06 and two in HWCUST. HWFET has 648 negative decisions, so 19/648 = 2.93% trend and 2/648 = 0.31% ridge. These are window counts, not independent alert episodes or driving-hour rates.

The new verifier reconciles source pins, per-run counts, forecast/episode parity and the union/intersection identity for the combined rules. Six regression cases registered; CI pending. No new OEM guidance, independently adjudicated failure, physical identity or threshold policy selection. P0.7 PARTIAL; RC4 unchanged.

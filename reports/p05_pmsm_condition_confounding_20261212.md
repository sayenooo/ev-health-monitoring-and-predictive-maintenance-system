# P0.5 — condition confounding in retained PMSM evidence

12 December 2026. Descriptive post-hoc analysis on the already exposed, single physical motor receipt (Git blob 901f145e821fde5521c6ffef72d76db37d28dd02). No new raw download, training, threshold selection or field validation. Recomputed 36 condition rows, 18 matched healthy/fault pairs across three loads and six speed bins.

| Feature (higher = positive direction, not a selected classifier) | Positive matched differences /18 | Pooled pair concordance | Within 0/20/35 Nm concordance |
|---|---:|---:|---|
| imbalance_sub1 | 17 | .5864 | .6667/.5833/.6389 |
| imbalance_sub2 | 18 | .9352 | 1/1/.9722 |
| phase_sum_rms_sub1 | 0 | .0185 | 0/0/0 |
| phase_sum_rms_sub2 | 5 | .3179 | .8611/0/0 |
| rms_sub1 | 18 | .6667 | 1/1/1 |
| rms_sub2 | 18 | .6667 | 1/1/1 |
| subsystem_rms_difference | 17 | .7593 | .6944/1/1 |

Concordance = fraction of positive/negative row comparisons ordered in the stated direction, with half credit for ties. It is descriptively equivalent to empirical AUC on the same exposed rows, not held-out performance. All 18 matched RMS differences are positive, yet across loads the pooled concordance is only .667. Load is a material confounder. Phase-sum direction differs by subsystem and load; do not flip directions or select a production feature on these exposed observations. No uncertainty intervals treating bins as independent motors. This calculation adds interpretation to existing load-heldout and condition-aware experiments rather than a new score or model promotion.

P0.5 remains WAITING_ACCESS. Industrial 1000-PMSM EOL source requires qualified access; even EOL is not in-service longitudinal degradation. Future independent asset-grouped evaluation should preserve measured speed/load context and verified physical identities. Two tests registered, CI pending.

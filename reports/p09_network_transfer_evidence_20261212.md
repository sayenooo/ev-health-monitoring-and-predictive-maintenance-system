# P0.9 — independent charging network evidence follow-up, 12 December 2026

## New source screen

- [Wang et al., Scientific Data, 21 July 2026](https://doi.org/10.1038/s41597-026-07918-5), [Figshare v2](https://doi.org/10.6084/m9.figshare.31952289.v2): Beijing, 8.544 million completed charging transactions, January and July 2025, 8,533 stations reported in primary methods. Secondary articles report 8,553; do not reconcile these numbers without raw inspection. Released transaction and station tables document time, energy, tariffs, infrastructure and anonymized station linkage. No compatible technical stop codes, event-report clocks, live activity or measured prefixes established in inspected descriptions. Completion-only selection raises ascertainment concerns. Figshare API retrieval failed; no payload or schema census. Not admitted; useful only as a potential infrastructure context source or owner-collaboration lead.
- [Luo et al., Sustainability, 1 July 2026](https://doi.org/10.3390/su18136677): two-vendor OCPP commissioning, 13 researcher-scheduled sessions on one Tesla Model Y; 10s DC / 60s AC meter cadence. Data availability offers vehicle telemetry CSVs on request, not confirmed linked charger failure outcomes. Engineering bridge only; not an operational fault cohort.
- [Plug-in-time fault classification, World Electric Vehicle Journal 2026](https://doi.org/10.3390/wevj17090482): explicitly uses Jiaxing Figshare v3; broader abnormal-end target includes other fault category. Neither three-district transfer nor new model publication establishes a new independent network.
- [Early fault screening](https://www.sciencedirect.com/science/article/pii/S2213138826007794): indexed description explicitly uses already exposed Autosun v3; not a separate network. Full text not inspected.

## Retained same-release model comparison

Recomputed matching aggregate role denominators and metric arithmetic from two pinned Jiaxing history and LightGBM receipts. Both use assumed 24h availability lag, not observed receipt time. No paired session identities or predictions inspected. All six boosting variants have worse test Brier than calendar-history logistic at the corresponding landmark; this is a descriptive comparison, not a new model selection. The latter itself does not establish original target mapping or independent network utility. No more optimization on the exposed cohort.

Existing 19-post heldout experiment is warm-history within the same release. Hypothetical 30-minute delayed history changed recall 23.35% to 15.17% and Brier 0.07425124 to 0.08054693. This motivates actual receipt-clock verification but does not estimate observed provider latency.

Added verifier and six regression cases; CI pending. P0.9 remains PARTIAL. No new data obtained, no model trained, no independent acceptance, no RC4 changes. Existing owner outreach should be prioritized over repeated same-corpus tuning.

# Li V3 exploratory evidence freeze — 12 December 2026 KST

Freeze the completed secondary snapshot study at main revision bbb39b02ae371e43c97413e62abf2cddd92b1369. This is an evidence freeze, not a deployment candidate or an external model freeze. Do not keep tuning on exposed blocks to declare acceptance.

- #268: eight individual scores, 3407 snapshots.
- #271: 40 exact historical threshold/confusion parity checks, distribution shift.
- #273: fixed hybrid score, 12 total methods, executed receipt.
- #276: six calibration policies, five folds, all retained.
- #278: supplementary source exclusions.

Worst-training-block 10% reports pooled recall 82.6923%, FPR 7.8565%, mean within-block AUC 0.952567, all targets in 4/5 blocks. Block 4 FPR 12.1212%; no tested policy passes all five blocks. No policy selected for deployment. The earlier original Battery A v14 validation and its gates are not superseded by this different voltage-only snapshot estimand.

Run `python scripts/audit_li_v3_evidence_freeze.py` from the repository. The read-only utility hashes retained source scripts and reports, checks cross-receipt baseline parity and recalculates calibration confusion totals and block gates. No source downloads, model inference, threshold fitting or raw labels. A successful audit proves retained arithmetic consistency, not physical identity, provenance authenticity or independent performance. CI receipt pending.

## Independent handoff

Issue #175 remains the controlling blocker. Prioritize owner-side feasibility for Cao QAS and Delaware/GM, or another genuinely independent eligible cohort. Use the existing owner feasibility census and F12/F14 protocols; do not send raw identifiers or publish private correspondence. Require permission, measured channel compatibility, EV/pack non-overlap, event-relative clocks, dated adjudication, control follow-up and independent review. Freeze actual compatible model/preprocessing/calibration before opening external outcomes. The Li V3 snapshot score cannot silently replace the original Battery A model. P0.1 PARTIAL; P0.2 NOT_ACCEPTED. No production promotion.

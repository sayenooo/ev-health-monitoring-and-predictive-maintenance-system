# Autosun auxiliary alert-threshold transfer protocol — 12 December 2026 KST

Follow-up to executed run 48808866410. The same owner-code groups and source-label cohort were already exposed in the preceding experiment. This is exploratory threshold-transfer evaluation, not a fresh independent test. No change to original Charging B or scientific acceptance.

Re-use exact publisher SHA-256 pins, strict 24,914 clean-clock cohort, and fixed 5/10/15-minute eligibility/feature definitions. Confirm counts 20,455/19,470/18,481 and positives 1,164/859/699. Retain the same SHA-256 owner-code fold assignment. Five rotations: test fold i, threshold-calibration fold (i+1) mod 5, train other three folds. Require disjoint owner sets and both classes per role, one held-out test evaluation per record and variant. Fit both first-snapshot and 20-feature prefix LR using training-only standardization, C=1 and fixed solver. No tuning. 

For each model/rotation, choose the smallest floating threshold strictly above the first excluded negative calibration score when allowing floor(0.1*n_negative) alerts among calibration negatives. With >= threshold alerts, this maximizes attainable calibration recall subject to empirical FPR <=10%; ties conservatively excluded when required. If score 1 is tied, threshold can exceed 1, meaning no alerts. Report calibration recall and whether both numerical goals are met, then apply frozen threshold to test. Report test confusion, recall, FPR, precision, alert rate, fold-level and pooled operating points, fixed 0.5 comparison from the same fit, mean within-fold test AUC. Calibration FPR cap is empirical, not a guarantee on test. No probability calibration or test-threshold tuning. All outcomes retained even if goals fail. No threshold/model promotion. 

This auxiliary task uses the retrospective mixed provider label, no adjudicated future event time or receipt clock, and no verified station/vehicle IDs. Full-session eligibility and provider sampling can bias results. Even successful numeric goals do not close P0.8/P0.9. Prioritize owner-authorized compatible event/telemetry data over repeated tuning on the exposed cohort.

## Executed result

[Run 48811048990](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/actions/runs/48811048990), job 150074198370, revision `e5f69026140ebf0bb410a6378fad81e1331a230e`: PASS. [Full aggregate receipt](../reports/p08_autosun_threshold_transfer_20261212.json). All 30 logistic fits completed; every calibration empirical FPR cap met, role counts and held-out coverage reconciled. Research CI 48811048746 PASS; PR #234 merged at 89c883d.

| Landmark | Model | Fixed .5 recall | Fixed .5 FPR | Transfer recall | Transfer FPR | Transfer precision | Both-goal folds | Mean within-fold AUC |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| 5 | first_snapshot | 25.687% | 0.352% | 47.766% | 10.264% | 21.924% | 0/5 | 0.803999 |
| 5 | measured_prefix | 27.320% | 0.228% | 55.842% | 10.222% | 24.790% | 1/5 | 0.829753 |
| 10 | first_snapshot | 25.378% | 0.220% | 50.873% | 10.241% | 18.651% | 1/5 | 0.812484 |
| 10 | measured_prefix | 35.157% | 0.064% | 57.974% | 10.069% | 20.995% | 2/5 | 0.834031 |
| 15 | first_snapshot | 27.039% | 0.146% | 52.933% | 10.156% | 17.004% | 1/5 | 0.820975 |
| 15 | measured_prefix | 40.057% | 0.028% | 60.086% | 10.083% | 18.979% | 2/5 | 0.840580 |

At 15 minutes, prefix detects 420/699 rather than 280/699 at 0.5, but false positives increase from 5 to 1793. All three pooled prefix operating points fail both recall >=70% and FPR <=10% despite empirical calibration caps; 5/15 test folds across landmarks meet both numerical goals, not independent events or networks. Do not tune the exposed test folds again to force a pass. No threshold or model promotion. Different landmark cohorts and mixed retrospective label prevent prospective lead-time interpretation. This is threshold selection, not probability calibration; actual receipt clock, event time, physical network independence and compatible original target remain unverified. P0.8/P0.9 PARTIAL.

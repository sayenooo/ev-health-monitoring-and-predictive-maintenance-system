# M04 — Battery validation admission and development evidence
8 December 2026. Current-main base 8b97ff47eae7dd52ed0a421bb2b3bd074fe820c0. M03 PR #47 passed CI (47960435605) and merged. This increment ports the source eligibility gate from #10 (3813d79) with stricter JSON parsing and source-domain exclusions. No new model fitting or independent EV scoring.

## Existing development findings
[v11 report](../components/battery/ev_validation/reports/experiments/20261105_feature_augmentation_v11/REPORT.md) and [v13 report at exact draft SHA](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/blob/243d5a98c0eda0fa018fd2712a5b3e8594a3499d/reports/battery_v13_transients_20261121/README.md) were reread. Brand2 primary v13 detects 10/16 (62.50%), below 70%; two additional detected positive vehicles at the same denominator would be needed to reach 12/16. Brand3 primary v13 detects 7/9 (77.78%) with 6/91 FPR. Brand1 not evaluated in v13. Brand2 transient logistic 12/16 is post-hoc, not selected; no promotion. All four persistent misses reported by v13 remain; exposed subjects cannot become new independent tests.

Descriptive 95% Wilson score intervals calculated from the stored vehicle counts (no correction for reuse of development subjects, model-selection uncertainty or sampling bias; not external confidence guarantees):

| Procedure | TP / positives | Recall interval | FP / negatives | FPR interval |
|---|---|---|---|---|
| v11 brand2 | 9/16 | 33.18–76.90% | 2/33 | 1.68–19.61% |
| v13 brand2 primary | 10/16 | 38.64–81.52% | 2/33 | 1.68–19.61% |
| v13 brand2 post-hoc | 12/16 | 50.50–89.82% | 3/33 | 3.14–23.57% |
| v13 brand3 primary | 7/9 | 45.26–93.68% | 6/91 | 3.06–13.65% |

Original gates unchanged: AUC >=0.75, recall >=70%, FPR <=10%, AP above prevalence, per claimed profile. Keep abstentions in evaluation denominators. No threshold adjustment based on outer outcomes.

## Current source admission

Prior [exact cohort feasibility audit](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/blob/1115c47717451b3b42ccd0bed65a09fd81f1c30d/docs/BATTERY_EXTERNAL_COHORT_FEASIBILITY_20261114.md) records the v11 128x8 channel contract and 324 original features plus 12 response features. Source identities and independent dated outcomes must be demonstrated; no substitution of incompatible variables.

| Source | Decision | Reason |
|---|---|---|
| Cao DTI/QAS/GIS | Block direct frozen-model transfer | Missing faithful raw channel/clock contract; DTI already inspected, GIS labels unverified |
| EVBattery | Block whole release / dataset3 | 49 confirmed reported cross-release matches to NC2023 brand2; remaining cohorts not independently cleared |
| Changan public sample | Block independent multi-EV claim | One EV sample; primary access and outcome/reference evidence unresolved |
| Xie | Block direct passenger-EV claim | Swappable pack pilot, sparse observations, incompatible domain |
| Li et al., 2026, DeFault | New metadata-only candidate, not admitted | Paper reports 99 in-service EVs and sparse voltage snapshots; publisher processed-data record 23980122 could not be opened in this review. Full eight-channel input, independent identities, dated outcomes and controls not established. May motivate separate voltage-only research, not v11/v13 scoring. |
| Translab-SCUT operational data | New metadata-only candidate, not admitted | README documents seven passenger EVs and three buses, one month per vehicle released, pack voltage/current/SOC, cell extrema and timestamps. Dated fault labels/reference capacity and cohort independence not established; pack voltage must not silently replace an incompatible voltage definition. |
| Veeramsetty et al., Mendeley v2 | Reject for physical-EV validation | Publisher explicitly says data generated using MATLAB battery modelling. v3 not accessed. |

New public metadata references (accessed 8 Dec): [Li paper](https://www.sciencedirect.com/science/article/pii/S2405829726007701), [Li processed record](https://zenodo.org/records/23980122), [curator listing](https://astrolabe-analytics.github.io/public-battery-field-data/dashboard/), [SCUT source README](https://github.com/Translab-SCUT/Electric-vehicle-operation-data/blob/main/README.md), [MATLAB-generated Mendeley v2](https://data.mendeley.com/datasets/t42ynjk936/2). These are metadata screens, not source-byte verification, license approval, model inputs or independent ground truth.

## Implemented admission safeguards
Ported [preflight](../scripts/preflight_external_ev_cohort.py), [tests](../tests/test_external_ev_preflight.py), [example](../examples/g6/cao_dti_metadata_claims.json) and [instructions](G6_EXTERNAL_COHORT_PREFLIGHT.md) from #10. Added hard exclusion of Xie pilot/all for direct passenger-EV claim and duplicate-key/nonfinite JSON rejection. Complete self-report can only request independent review, never automatic external acceptance. No private VINs are permitted in claim sheet. No source archive or model changes.

## Next acceptance conditions
Obtain a truly compatible independent cohort with documented physical EV/pack identities, license, clocks, all measured channels and dated adjudicated outcomes/comparable controls. Freeze candidate, preprocessing, threshold and abstention policy before external outcomes. For voltage-only alternative, register a new task and protocol before evaluation and report separately. For capacity, use independently measured capacity, not BMS SOH proxy. Existing Brand2 deficit and full independent acceptance remain OPEN; no external EV was scored here.

M04 engineering admission increment is ready for review; scientific validation is blocked on independent eligible data and cannot be closed by this PR. Test execution for this exact increment is pending hosted CI; no local pytest claim.

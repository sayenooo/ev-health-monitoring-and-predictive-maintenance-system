# Defense research addendum — 12 December 2026 KST

Read alongside the frozen [10-slide deck](HealthCar_BDAPP_Defense_Final_20261211.pptx), not as a replacement for its original results. This addendum records later auxiliary investigations with exact evidence links. The published PowerPoint, historical release branches, original plans, original model choices and acceptance criteria remain unchanged. No new end-to-end replay or live deployment attestation is claimed.

| Domain | Later verified research | Boundary / remaining blocker |
|---|---|---|
| Battery | [Purdue corpus mapping](../reports/p01_purdue_supplement_mapping_20261212.json): both public corpus families already screened. [Owner feasibility](BDAPP_P01_BATTERY_OWNER_FEASIBILITY_20261212.md): 14 synthetic guards passed. | v14 recall 63.33/62.50/66.67%, below 70%; no authorized independent adjudicated passenger-EV cohort. |
| Motor | [CORA bridge](BDAPP_P05_CORA_BRIDGE_CLASSIFIER_RESULTS_20261211.md): fusion macro-F1 0.6708 over four frequency holdouts, 39 complete records. | Same laboratory bench; not independent traction motor validation. |
| Inverter | [CORA held-out DUT](BDAPP_P06_CORA_HELDOUT_DUT_PROTOCOL_20261211.md): 7,566 origins; ridge MAE 24.27% worse than persistence. | Module study; no whole-EV longitudinal validation. |
| Thermal | [McMaster forecast](BDAPP_P07_MCMASTER_FORECAST_RESULTS_20261212.md): 3,632 origins, equal-run ridge endpoint/peak MAE 0.647830/0.615833 C. [Warning replay](BDAPP_P07_MCMASTER_WARNING_POLICY_PROTOCOL_20261212.md): OR window recall 91.667%, pooled FPR 0.890%, local US06 25C FPR 19.565%. [Episode audit](BDAPP_P07_MCMASTER_EPISODE_RESULTS_20261212.md): 3/3 attributable reference crossings with trend and ridge, median lead 112/45 s. | Same exposed battery pack, only three observed crossings. These are not manufacturer inverter-inlet thresholds or verified vehicle fault events. Original TUM study has zero positive complete test origins. |
| Charging | [Autosun prefix](BDAPP_P08_AUTOSUN_MEASURED_PREFIX_LABEL_PROTOCOL_20261211.md): 5/10/15 min mean within-fold AUC 0.829546/0.833796/0.841256. [Threshold transfer](BDAPP_P08_AUTOSUN_THRESHOLD_TRANSFER_PROTOCOL_20261212.md): pooled recall 55.842/57.974/60.086%, FPR 10.222/10.069/10.083%. | Retrospective released binary label, not original future technical termination target. No independent network or verified receipt clocks; all operating points miss both goals. |

## Suggested short Q&A (not actual instructor questions)

**Why not promote the McMaster hybrid alert?** The window metric looks encouraging, but the windows represent just three sampled reference crossings from one previously examined pack; a particular run exceeds the false-positive criterion. We cannot claim field sensitivity or an OEM safety threshold.

**Why not use Purdue as independent Battery A evidence?** Its supplement identifies the already screened EVBattery and Tsinghua/Zhang public corpora. An unseen-vehicle split in a different paper does not establish independence from our exposed development data. We need independently adjudicated dates and physical identities.

**Is there a measured-prefix charging model now?** Yes, an auxiliary retrospective Autosun label classifier, but not a validated model for our original future technical termination target. We retain the distinction and do not change the original acceptance.

**What remains before submission?** Rehearse the original 600-second deck, confirm real midterm questions and actual individual contributions with the student, verify instructor submission format, and keep the latest auxiliary work as Q&A material rather than silently altering frozen scores.

P0 ledger: 6 PARTIAL, 2 WAITING_ACCESS, 1 NOT_ACCEPTED, 1 DONE_REVIEW. No full scientific/field or production acceptance.


## Subsequent Li V3 battery research — evidence freeze

This supplement is on moving main only. The RC3 slide deck, pinned report and rehearsal materials are not modified. The following is a different, auxiliary voltage-only snapshot detection task on 3,407 previously exposed released snapshots (2,236 nonzero-coded, 1,171 all-zero). The five blocks follow arbitrary release order, not verified physical EV identity or chronological separation.

| Operating point | Pooled recall | Pooled FPR | Mean within-block AUC | All numerical goals by block |
|---|---:|---:|---:|---:|
| Mean absolute residual | 79.29% | 9.82% | 0.8804 | 2/5 |
| Hybrid MAX, pooled 10% | 88.06% | 10.85% | 0.9526 | 2/5 |
| Hybrid MAX, worst-training-block 10% | 82.69% | 7.86% | 0.9526 | 4/5 |

Sources: [snapshot detection](BDAPP_P01_LI_V3_SNAPSHOT_DETECTION_PROTOCOL_20261212.md), [distribution shift](BDAPP_P01_LI_V3_THRESHOLD_DRIFT_PROTOCOL_20261212.md), [hybrid results](BDAPP_P01_LI_V3_HYBRID_DETECTOR_RESULTS_20261212.md), [calibration results](BDAPP_P01_LI_V3_ROBUST_CALIBRATION_RESULTS_20261212.md), [evidence freeze](BDAPP_P01_LI_V3_EVIDENCE_FREEZE_20261212.md). The [audit run](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/actions/runs/48830571767) verified 11 file digests and 40+5 parity checks. All six calibration policies retained; no policy passed every block or was selected for deployment. Worst-training-block 10% still had FPR 12.12% in block 4. No independent vehicle identity, fault onset or prospective early warning established.

### Additional defense Q&A (practice, not actual instructor questions)

**What changed in your battery research?** We combined static voltage deviations and dynamic residual changes using fixed fusion rules, then compared calibration strategies. Relative to the mean residual baseline, the worst-training-block 10% policy detected 76 more positive snapshots and produced 23 fewer false alerts on the same exposed data.

**What does ROC-AUC 0.9526 mean?** It is the unweighted mean of five within-block ranking AUCs for the auxiliary score, not a vehicle-level independent test AUC. Changing decision cutoffs alone does not change this ranking metric.

**Did you satisfy Battery A acceptance?** No. The auxiliary study meets pooled numerical targets but fails the FPR limit in one block. The original Battery A v14 recall remains 63.33/62.50/66.67%. We have no approved independent physical passenger-EV cohort with compatible measured features, dated adjudicated outcomes and verified non-overlap.

**Why not keep tuning the fourth block?** The released outcomes have already been examined. Additional selection on these same blocks cannot establish generalization. The exploratory evidence is frozen; independent admission and pre-outcome model freeze must precede a new scientific test.

**What is the data acquisition plan?** The [SCUT screen](BDAPP_P01_SCUT_MEASURED_FLEET_SCREEN_20261212.md) and [CH-BatteryGen/Guangzhou screen](BDAPP_P01_CH_BATTERYGEN_GUANGZHOU_SCREEN_20261212.md) identify auxiliary or owner-dependent candidates. Three additional requests (Purdue, Central South University, SCUT) have been sent; no permission or eligible cohort confirmed. See [issue #175](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/issues/175). P0.1 PARTIAL / P0.2 NOT_ACCEPTED.

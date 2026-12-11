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

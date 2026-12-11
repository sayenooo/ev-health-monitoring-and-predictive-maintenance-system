# P0 — scientific acceptance and prospective decision freeze

11 December 2026. Scope: original ten P0 scientific tasks, not product design or presentation. Do not weaken thresholds, substitute domains, tune on exposed test results or mark a gate PASS without evidence. Version code, protocols, aggregate execution receipts and decisions in this repository; do not publish private data, correspondence or restricted fitted artifacts.

| Gate | Current disposition | Required evidence for closure |
|---|---|---|
| P0.1 | PARTIAL | Obtain lawful access to independent physical passenger-EV/pack cohort with compatible chronological BMS, dated adjudicated faults and normal controls with follow-up. Verify nonoverlap. [Evidence and exclusions](P01_EXTERNAL_COHORT_DECISION_20261211.md). |
| P0.2 | NOT_ACCEPTED | Frozen evaluation on admitted cohort: recall >=70%, FPR <=10%, ROC-AUC >=0.75 and AP above prevalence per claimed profile; preserve abstentions, thresholds and denominators. v14 exposed development recall 63.33/62.50/66.67%. No further sweeps on exposed NC2023 to claim independent acceptance. |
| P0.3 | PARTIAL | Primary NASA/CALCE extraction and exact algorithm provenance; computational reconstruction already verified, NASA original publisher ZIP or direct publisher attestation outstanding. |
| P0.4 | PARTIAL | Physical asset crosswalk and causal feature provenance, including actual fitted membership, transformations, sampling and receipt clocks; source file identity alone insufficient. |
| P0.5 | WAITING_ACCESS | Independent traction-motor field records, physical identity and dated adjudicated outcomes; laboratory bearings are not traction motors. |
| P0.6 | WAITING_ACCESS | Longitudinal whole-EV-inverter records, asset identity, real stress/context and dated outcomes; IGBT device experiments are auxiliary. |
| P0.7 | PARTIAL | Manufacturer documentation tied to actual vehicle, measured channel and operating conditions; freeze threshold before new evaluation, include positive crossing and normal/competing events, missingness and lead time. |
| P0.8 | PARTIAL | Real measured prefixes and outcome reports from same sessions; train and evaluate fixed landmark protocol on admissible data. Target remains start+30 min technical termination; no use of final duration as a feature. |
| P0.9 | PARTIAL | Separate charging network with stable physical post/session identifiers, target mapping, documented receipt clocks and compatible inputs; independent evaluation without test-based fitting. |
| P0.10 | DONE_REVIEW | 67/67 historical selection decisions reproduced; retain negative comparisons and freeze conservative reference policy for future work. |

## P0.10 — prospective reference policy (no post-test retuning)

The [executed F03 selection trace](../reports/f03_selection_calibration_20261210/README.md) reproduced 67 historical decisions. Historical tuning winners and archived predictions remain unchanged. The following is an explicit **prospective research disposition**, not a retroactive claim that test-selected baselines were original winners. For a new cohort, freeze the exact comparator, feature contract, training and calibration procedure before outcomes; no complex candidate is promoted without meeting the original usefulness and task-specific gates. Existing archive replay models remain pinned. No deployment switch or new performance claim is made by this document.

| Branch | Historical evidence | Conservative future disposition |
|---|---|---|
| Motor B | +300 s log1p RMS: smoothing 0.03962 vs persistence 0.04069 MAE, 2.64% gain; earlier complex 0.04732 vs 0.04069 | Retain persistence (already separately evaluated runtime). |
| Inverter A | Vce MAE 0.1240 vs 0.1265 V, about 1.9% gain; warning budget not met on some held-out devices | Retain original simple comparator as prospective reference; do not promote complex model or claim field usefulness. Historical conditional Ridge replay unchanged. |
| Inverter B | Persistence selected in all four folds; MAE 0.1234 V | Retain persistence. |
| Thermal A | 10 s MAE 0.286 vs 0.292 C, about 2.1% gain; original validation selected RF in two folds | Retain persistence as prospective reference; historical mixed selected models unchanged. |
| Charging A | MAE 0.1083 vs 0.1100 A, 1.54% gain; original validation selected RF in one fold | Retain persistence as prospective reference; historical mixed selected models unchanged. |

Source: [capability registry](../plans/capability_registry.csv), [F03](../reports/f03_selection_calibration_20261210/README.md). A failed usefulness gate is a valid negative scientific result, not permission to optimize the disclosed test set. P0.10 is complete as decision review; no change to other task statuses or full scientific acceptance.

## P0.8 — executed source feasibility

[Receipt](../reports/p08_jiaxing_landmark_feasibility_20261211.json), run 48734573471 SUCCESS, original 14,901,412-byte Figshare ZIP SHA-256 and CRC verified. 441,077 raw / 441,072 valid transactions. At 5/10/15 min respectively, 367,248/347,162/322,109 retrospectively eligible sessions, and 12,488/8,827/6,270 technical-coded terminations by minute 30. Historical test calendar counts 128,698/121,231/112,705 eligible; positives 4,350/3,163/2,348. Same previously exposed network and known end clocks, not prospective active status. No linked prefix signals or report receipt clocks established; no model fit. Counts are not disjoint across landmarks and must not be summed as unique sessions.

[Current ledger](BDAPP_P0_P3_STATUS_20261211.md). P0 scientific completion: P0.10 decision review only. No new independent cohort or scientific PASS in this increment.

## Executable baseline follow-up

[Five-task disposition](BDAPP_BASELINE_DISPOSITION_20261211.md) and
[machine-readable freeze](../plans/baseline_disposition_20261211.json) now pin eight
historical code/protocol/report files. `python scripts/verify_baseline_disposition.py`
verifies preservation; it does not recompute archived metrics or switch a runtime.

[Executed Charging landmark baseline](BDAPP_CHARGING_LANDMARK_BASELINE_20261211.md)
adds conditional training-prevalence estimates for the remaining horizon. This
supersedes “no model fit” only for that simple retrospective benchmark; a measured
prefix model, independent network and all other P0 scientific gates remain open.

On 11 December, the relevant incoming-mail search found no substantive access
response; correspondence was not published and no additional inquiry was sent.
The official NASA download endpoint again returned HTTP 403. A direct fetch of
the CUPRA November 2022 owner manual also returned HTTP 403; the official indexed
material did not establish an applicable numeric inlet threshold. These access
observations are not proof that the underlying data or threshold do not exist.

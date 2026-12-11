# HealthCar BDAPP — 10-minute defense outline (English)

Updated 11 December 2026. Based on the course requirements provided by the student. Timing is a proposed allocation; confirm whether Q&A is inside the ten minutes. Existing PPTX has not been exported or updated by this outline.

| Slide | Time (s) | Core message and evidence |
|---|---:|---|
| 1. HealthCar | 25 | Title, presenter, five EV domains, bounded research prototype |
| 2. Background and motivation | 45 | Heterogeneous sensors and targets; maintenance decisions require component-specific evidence |
| 3. Objectives and individual contribution | 45 | Ten A/B studies, baseline comparisons, common contract, reproducible pipeline; identify only the student's confirmed individual work |
| 4. Literature survey (PRISMA) | 45 | Two-pool rapid map: initial 40/25/17; Crossref 75/73/21, six scoped retentions, 14 unresolved. 23 descriptive records, 15 accessible article texts inspected in part. No exhaustive review or first-ever integrated monitoring claim. |
| 5. Methodology and architecture | 75 | Source-specific splits, models and baselines, clock-aware adapter, isolated streams, NASA/Charging companions, verified evidence dashboard |
| 6. Implementation and experimental setup | 60 | Five domains, multiple datasets; physical-group/time splits; tuning, calibration and test; 67/67 historical selection choices; exact source-preparation audit matrix |
| 7. Monitoring results | 60 | BMW 1.420 vs 1.143 V; Paderborn vibration F1 0.748, regime holdout 0.647; Inverter/Thermal/Charging A below 5% |
| 8. Predictive results and discussion | 75 | Thermal 17.2/25.9/34.1% MAE gains; INL 2.304 vs 4.200 Ah on four VINs; Charging Brier 0.08010 vs 0.09096; retrospective 19-post holdout 7.22% Brier skill; Motor negative; distinguish NASA drift |
| 9. Demonstration and system verification | 100 | Show 18 isolated streams, unavailable results and original notifications; 164.24 s end-to-end on 11 December at 8fb6d4a (156.75 s computational workflow, exit 0); 18/18 source hashes; 22/22 journal and rollback checks; separate NASA/Charging companions; scoped restart |
| 10. Conclusion and future work | 70 | Five domains, 10 executed studies, scoped Linux acceptance; independent physical EV validation, missing outcomes and warning calibration; CORA lab candidate, prefix prototype and zero-positive Thermal crossing; address actual mid-term feedback when available |
| Total | 600 | 10 minutes |

## Demonstration (within slide 9, 100 s)

1. 25 s: open [offline dashboard](../demo/bdapp/index.html), identify 10,957 archived source results and 228 unavailable.
2. 25 s: filter component and inspect source identity, task, horizon and unavailable reason.
3. 25 s: compare Thermal forecast with baseline and show original recommendation, not physical diagnosis.
4. 25 s: show F07 archived receipt (approximately 110 s end-to-end), original 80 review flags / four notifications; distinguish the synthetic demonstration from 22/22 source-backed journal checks; local viewer does not authenticate a receipt.

## Evidence and caveats for speaker

- Source-separated task metrics, not one overall EV accuracy.
- Thermal +120 s temperature prediction has 34.1% lower MAE among evaluable outcomes; only 56.20% of potential complete-origin pairs at this horizon are evaluable.
- Charging B predicts technical termination code at session start, not physical failure or an in-session forecast. Retrospective 19-post holdout: 35,372 test sessions, Brier 0.07425 vs 0.08003, AUC 0.771; same previously exposed source, not an independent network.
- F11–F15 tooling is merged and tested on documented revisions. F13 outreach sent; no new independent scores or model promotion. Cite these as prepared future-evaluation tools, not new experiments.
- NC2023 all 347 development EVs previously exposed; v14 artifact verified, recall 63.33/62.50/66.67%; all fail 70% gate; FPR 7.74/6.06/8.79%.
- The 96.83 s replay belongs to the documented 9 December environment; 10 December PR CI is separate. 10 December source-backed local harness verified 22/22 histories and rollback across 10,957 outputs. The committed full CLI subsequently passed end-to-end in approximately 110 seconds; full field validation remains open.
- PRISMA-style rapid evidence map documented: 40 captured web records, 15 consolidated, 25 screened, 8 excluded, 17 retained for descriptive mapping. Do not present as a complete systematic review or full-text inclusion count. Actual mid-term questions remain evidence-dependent. [Search log and speaker wording](../reports/f08_prisma_literature_20261210/README.md).

[Final report](BDAPP_FINAL_RESEARCH_REPORT_20261201.md) · [F06 acceptance](BDAPP_F06_FINAL_ACCEPTANCE_20261210.md) · [9 December replay](../reports/g5_uninterrupted_pinned_runtime_20261209/README.md) · [10 December actual evidence](../reports/f07_local_original_source_evidence_20261210/README.md).


## 10 December — continuous F07 execution update

The committed final runner completed in one uninterrupted invocation on all five SHA-verified original archives (exit 0). All 18 source stream hashes, both NASA policy CSV hashes, 560,329 Charging A/B outputs and 22 SQLite histories passed. All 22 rollback checks passed. The archived computational workflow took 105.83 s; approximately 109.93 s from output directory creation to the final receipt, including the bridge and journal audit. [Continuous F07 evidence](../reports/f07_continuous_final_run_20261210/README.md). This supersedes earlier statements that continuous execution or the positive source bridge run remains open; full G5/G6 scientific acceptance and independent EV validation remain open; the subsequent scoped early-interruption and fresh-restart check is documented below. Earlier separate-run evidence is historical.


## 10 December — controlled interruption and recovery

The actual F07 process group was interrupted with SIGKILL during source replay after the first verified stream (exit -9). No final or workflow receipt was published, no non-zombie process in the group remained, and reusing the incomplete directory was rejected (exit 1). A fresh invocation of the unchanged CLI on the original five ZIPs completed in 105.18 seconds (exit 0), with identical source/companion evidence and 22/22 matching per-journal digests. [Recovery evidence](../reports/f07_interruption_recovery_20261210/README.md). PASS_SCOPED for this early-interruption and fresh-restart scenario; not an in-place resume, exhaustive stage-failure test, or power-loss test. Full scientific G5/G6 and independent field EV validation remain false.


## 11 December — speaker evidence update

Use the [current 27-task ledger](BDAPP_P0_P3_STATUS_20261211.md) and [report Section 11](BDAPP_FINAL_RESEARCH_REPORT_20261201.md#11-subsequent-source-audits-and-engineering-evidence--11-december-2026). Raw source provenance and exact prepared-feature rechecks are not independent model performance. Paderborn duplicate sensitivity: vibration F1 0.747879 to 0.766187 on matched records, no promotion. Thermal crossing: 30,568 evaluable origins, no positive test events, not validated overheating prediction. Charging B exact feature recheck passed; prefix feature extraction is not a trained prefix model. CORA three lab device files verified; not whole EV inverter field acceptance. F07 historical full execution and current controlled CI are separate; 1,211 tests in each Python version at #169, not 2,422 unique tests. Seven failure scenarios plus four configuration checks and two additional process-crash tests; 11 December continuous computational archive replay PASS_SCOPED on d7b62c8; separate revision-bound wrapper run not performed. Keep original frozen result tables unchanged. No new presentation binary exported by this edit.


## 11 December — external Battery evidence for slide 10 / questions

If asked about external validation: "We checked 473 original Cao labels, one documented TUM defective vehicle recording, and 3,407 Li voltage snapshots. These are different observational units, not an independent fleet total. Physical nonoverlap, dated outcomes and compatible inputs have not yet been established, so we did not claim external validation or change the frozen model. Battery A v14 remains below the recall target on all three development profiles." See [decision matrix](P01_EXTERNAL_COHORT_DECISION_20261211.md) and [owner evidence requirements](P01_DATA_OWNER_ATTESTATION_TEMPLATE.md). This is a Q&A preparation note within the existing 600-second allocation; no new PPTX exported.


## 11 December — latest scoped evidence reconciliation

[Current evidence snapshot](../reports/current_evidence_snapshot_20261211.json) consolidates nine retained receipts: 50 isolated estimator fit calls across five domains (including two Platt calibrator fits); Autosun 31,449 transactions and 31,448 in the duplicate sensitivity arm; Korean 72,856 rows; SFU 34,944 public session rows. The new charging sources do not provide an admitted compatible technical-termination cohort. These are receipt-level provenance and source-feasibility results, not new held-out scores, full historical fit attestation or independent field acceptance. Frozen research metrics remain unchanged. No new presentation binary exported by this text edit.


## 11 December — earlier continuous computational replay (P1.2)

[Continuous replay evidence](../reports/p12_continuous_replay_20261211/README.md): PASS_SCOPED on source revision `d7b62c8`; five verified original ZIPs, 18/18 source streams (10,957 records, 228 unavailable, 80 review flags and four original notifications), NASA 1,784 archived forecasts and 7,136 policy rows (two output hashes), Charging A 238 trials and 404,488 records, Charging B 92 posts and 155,841 records (560,329 combined; exact historical digest), and 22 SQLite journals. Computational workflow: 138.59 s, excluding uninstrumented bridge/journal wall-clock duration. The final receipt was emitted in one uninterrupted invocation. Independent numeric exit code and separate revision-bound wrapper execution were not captured. Earlier timing results remain historical, not controlled performance comparisons. Full G5/G6 and independent field validation remain false; no new model training or physical fault claims. The presentation binary has not been updated by this documentation increment.


## Historical local PowerPoint checkpoint

[Updated candidate record](BDAPP_DEFENSE_CANDIDATE_20261211.md): all ten slides rendered, overflow check passed, 600 seconds allocated. 11 December replay, v14 retrospective 347-score audit and INL four-forecast reconstruction aligned in the exported local PPTX. [Exact text and speaker notes patch](../reports/p15_defense_alignment_20261211.json). This supersedes the previous local presentation's historical replay timing. Repository binary publication was open at this checkpoint; it has since completed through #196. Actual instructor questions and rehearsal remain open.

## Current slide 4 speaker wording (45 seconds)

See [consolidated review](../reports/f08_prisma_literature_20261210/CONSOLIDATED_REVIEW_20261211.md#defense-wording-45-seconds). The initial 40/25/17 flow is historical and accurate for that pool; a separate Crossref supplement is now documented. Keep the 600-second allocation; local PPTX synchronization completed in the later final export, with repository publication still open.


## 11 December — consolidated evidence integration

[Revision-attested offline replay](../reports/p12_cb3429b_attested_full_20261211.md): exit 0, 106.50 s, five archives, 18 streams, 560329 Charging results, 22 journals; tested cb3429b, not post-#192 current code. [Charging research increment](../docs/BDAPP_CHARGING_RESEARCH_INCREMENT_20261211.md): exploratory temporal results and synthetic engineering checks; no accepted measured-prefix model or independent network. [INL/v14 reconstruction](../reports/p15_inl_individual_reconstruction_20261211.md) and [selected Thermal/Charging audit](../reports/p15_thermal_charging_selected_audit_20261211.md) corroborate retained metrics; overlapping observations must not be summed. [Public and browser evidence](../reports/p27_defense_product_acceptance_20261211.json): public 13 routes and 10 additional checks passed, separate isolated Chromium workflow passed; public live not run, deployed commit not independently confirmed. [Local PPTX literature update](../docs/BDAPP_DEFENSE_LITERATURE_SYNC_20261211.md) documents the local binary, not repository publication. No scientific promotion or full acceptance.


## Historical slide evidence — post-UTC-fix replay

[Latest post-UTC-fix revision-attested replay](../reports/p12_8fb6d4a_attested_full_20261211.md): exact clean revision `8fb6d4a`, exit 0, 164.24 s end-to-end (156.75 s computational workflow), five original archive hashes unchanged, 18/18 source streams, 10,957 source records, NASA 7,136 policy rows and 2/2 output hashes, 560,329 Charging A+B records, 22/22 journals with independent SQLite integrity and canonical event hash checks. Subsequent fcb12cc Research CI and P1.5 evidence consistency passed, but are not a new full archive replay. Earlier timings remain historical and not controlled speed comparisons. Full G5/G6 and independent field validation remain false. [Latest local PowerPoint alignment](../reports/p15_final_defense_alignment_20261211.json): 10 slides, 600-second allocation, render and overflow PASS; expanded rapid evidence map (115 captured occurrences, 98 working records, 23 descriptive retentions, 15 article texts inspected in part, 14 unresolved); updated binary was pending publication at that checkpoint. The exact final deck is now published; actual rehearsal and final instructor approval remain open.


## Current defense delivery and replay wording

Use the [published 10-slide final deck](HealthCar_BDAPP_Defense_Final_20261211.pptx) (600 seconds planned) and [submission guide](BDAPP_SUBMISSION_GUIDE.md). Slide 9 deliberately retains the verified 164.24-second end-to-end run at `8fb6d4a`. If asked about later execution, distinguish the 92.58-second exact-checkout end-to-end replay at `019371a` and the [102.44-second CI source-kit computational workflow](../reports/defense_source_kit_replay_20261211/README.md) at `b4d79ec`. The latter did not attest a full Git checkout or measure wrapper time. All are offline scoped engineering checks; no direct speed comparison, live latency, or full field acceptance. The current dashboard integrates component analytics and notification navigation through #201; local browser CI passed, not a claim of fresh public deployment. Rehearse the timed presentation with the published deck.

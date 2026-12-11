# HealthCar

![Project overview — HealthCar](docs/portfolio-cover.svg)

**EV Health Monitoring and Predictive Maintenance · Big Data Analysis & Prediction Project**

HealthCar studies five component domains through **A — Health Monitoring** and **B — Predictive Maintenance**. It is a reproducible, source-separated research prototype, not a deployment-ready physical vehicle diagnostic system.


## Engineering overview

**Applied ML · Time series · Predictive maintenance · Reproducible research · Web application**

[Live research workspace](https://healthcar-telemetry.onrender.com/) · [Research report](docs/BDAPP_FINAL_RESEARCH_REPORT_20261201.md) · [Reproduction guide](docs/BDAPP_FINAL_RUN_GUIDE_20261210.md) · [Verification ledger](product/RELEASE_CANDIDATE_20261211.md)

| Research coverage | Retained replay | Public application |
| --- | --- | --- |
| 5 component domains; 10 A/B research studies | 92.58 s original-archive replay at `019371a` | v3.9.0 candidate; 13/13 public route checks at deployed revision |

```mermaid
flowchart LR
  A[Historical data archives] --> B[Source-specific preparation]
  B --> C[Health monitoring and prediction]
  C --> D[Held-out evaluation and baselines]
  D --> E[Result contracts and evidence]
  E --> F[Journal and research workspace]
```

The diagram summarizes the research workflow, not a live vehicle deployment. Source-specific model comparisons include negative results; engineering replay success does not establish clinical or physical fault-detection validity. Independent EV validation and full G5/G6 scientific acceptance remain open.

## Start here — defense submission

**Offline defense kit:** [download verified ZIP artifact](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/actions/runs/48835824842/artifacts/16549978681) · [build and offline browser receipt](reports/defense_offline_kit_receipt_20261212.md) · [defense-day runbook](docs/BDAPP_DEFENSE_DAY_RUNBOOK_20261212.md). Download locally before the defense; artifact expiry 11 March 2027 UTC.

**[RC4 academic submission index](docs/BDAPP_RC4_SUBMISSION_INDEX_20261212.md)** — pinned candidate with 1279 tests passed on each Python 3.11/3.12 lane, zero pytest warnings; verified post-merge CI. The [candidate original-archive source-kit replay](reports/defense_candidate_source_kit_replay_20261212.md) passed in 137.44 s parent wall time on the earlier exported checkout, not a complete RC4 Git checkout. The public application is a separate deployed v3.9.0 candidate.

[12 December research addendum and defense Q&A](docs/BDAPP_DEFENSE_RESEARCH_ADDENDUM_20261212.md) summarizes later auxiliary evidence without changing the frozen presentation or original acceptance gates. [Five-component evidence crosswalk](docs/BDAPP_FIVE_COMPONENT_DEFENSE_STATUS_20261212.md) separates original outcomes from later auxiliary experiments.

[Submission guide](docs/BDAPP_SUBMISSION_GUIDE.md) · [Repository audit](reports/defense_repository_audit_20261211/README.md) · [Historical research catalog](docs/BDAPP_HISTORICAL_RESEARCH_CATALOG_20261211.md) · [Final editable PowerPoint](docs/HealthCar_BDAPP_Defense_Final_20261211.pptx) · [Research report](docs/BDAPP_FINAL_RESEARCH_REPORT_20261201.md).

Latest exact-checkout original-archive replay: **92.58 s end-to-end**, on commit `019371a`, exit 0; [retained evidence](reports/plan_audit_replay_20261211/README.md). A subsequent [CI source-kit replay](reports/defense_source_kit_replay_20261211/README.md) at kit head `b4d79ec` passed in **102.44 s computational workflow time** (wrapper time unmeasured), not a full Git checkout. The published slides retain the separate 164.24 s end-to-end run at `8fb6d4a`. Historical reports remain tied to their own revisions. No field scientific acceptance.

## Current product release candidate — 11 December 2026

**HealthCar v3.9.0 · [Public web application](https://healthcar-telemetry.onrender.com/) · [Release candidate and verification ledger](product/RELEASE_CANDIDATE_20261211.md)**

The product branch exposes a real HTTP research workspace with five-component model evidence, conceptual EV cockpit, temporary telemetry sessions, local garage, saved reports, review tasks and report comparison. The final scoped regression records 59/59 checks on synthetic local workflows. Render confirmed LIVE at `8244931`; [current deployment verification](reports/defense_public_deployment_20261211.md) passed all 13 public routes, stateless analysis/ML/replay and six cockpit markers with three orderings. Exact-tree local Chromium and [actual public guided browser acceptance](reports/defense_public_browser_20261211.md) passed at desktop/mobile widths; populated alert sorting, optional public live session and actual defense rehearsal remain open. Private Thermal/Charging models are not publicly deployed. No physical fault diagnosis, independent field validation or full scientific acceptance is claimed. Older product versions below are historical checkpoints, not current acceptance.

**12 December public recheck:** [HTTP/API](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/actions/runs/48833687731) passed 13 routes; [actual public Chromium](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/actions/runs/48833687669) passed the six-step guided tour at 1440 and 390 px, observed startup 0.445/0.444 s, zero page errors. The earlier [five-second startup timeout](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/actions/runs/48833141877) remains recorded; root cause unconfirmed, no latency guarantee. Cloud, live-session and populated alert ordering were not tested. These runs are not an exact deployment-revision attestation.

## Verified final PowerPoint published — 11 December 2026

[Download the final editable deck](docs/HealthCar_BDAPP_Defense_Final_20261211.pptx). Exact previously reviewed export, 10 slides and 600 seconds planned; [byte and content verification](reports/defense_binary_publication_20261211.json). The deck retains the historical `8fb6d4a` replay snapshot; the later exact-checkout and CI source-kit replays are documented separately. Binary publication is complete; rehearsal and instructor approval remain open. Later historical sections retain their original publication status.

## Direct six-plan audit follow-up — 11 December 2026

[Detailed audit in Russian](docs/BDAPP_DIRECT_PLAN_AUDIT_20261211_RU.md) covers G1–G6, all ten A/B tasks and each component’s C1–C6 packages. [Recovered and current-revision execution evidence](reports/plan_audit_replay_20261211/README.md) preserves exact receipts, scope and remaining gates. The UTC fix is already merged through PR #192; no new model promotion or scientific acceptance.

## Start here — research prototype · reviewed 11 December 2026

**Scientific priority:** [P0.1–P0.10 acceptance and conservative baseline policy](docs/BDAPP_P0_SCIENTIFIC_ACCEPTANCE_20261211.md).

**Current work:** [P0–P3 decision ledger](docs/BDAPP_P0_P3_STATUS_20261211.md) · [Primary-source audit matrix](docs/BDAPP_PRIMARY_SOURCE_AUDIT_MATRIX_20261211.md). Historical checkpoints below retain their original scope.

| Deliverable | Link |
|---|---|
| Interactive offline dashboard | [Open source HTML](demo/bdapp/index.html) · [Download raw HTML](https://raw.githubusercontent.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/main/demo/bdapp/index.html) |
| Academic research report | [Final academic report candidate (English · 11 December)](docs/BDAPP_FINAL_RESEARCH_REPORT_20261201.md) |
| Final defense presentation | [Verified final PowerPoint — 10 slides](docs/HealthCar_BDAPP_Defense_Final_20261211.pptx) · [Publication and snapshot details](docs/BDAPP_DEFENSE_CANDIDATE_20261211.md) · [Presentation outline](docs/BDAPP_DEFENSE_OUTLINE_20261201.md) |
| Demonstration | [Demo guide](demo/bdapp/README.md) · [Local journal receipt viewer](demo/bdapp/journal.html) |
| Reproduction | [Final one-command runner](docs/BDAPP_FINAL_RUN_GUIDE_20261210.md) |
| Academic release status | [F16 delivery and acceptance matrix](docs/BDAPP_F16_ACADEMIC_RELEASE_20261210.md) |
| Current acceptance | [F06 reconciliation](docs/BDAPP_F06_FINAL_ACCEPTANCE_20261210.md) · [Unified journal audit](reports/f05_unified_journal_20261210/README.md) |
| Architecture and scientific scope | [Task-aware result contract](docs/COMPONENT_RESULT_API.md) · [Component milestones](docs/COMPONENT_MILESTONES.md) |
| Verification | [Accepted Linux scenario](reports/g5_source_scenario_20261204/acceptance_review.md) · [Source results](reports/g5_source_scenario_20261204/source_results.md) · [Historical RC1](docs/BDAPP_RELEASE_CANDIDATE_20261201.md) |
| Final release audit | [9 December release audit](docs/BDAPP_FINAL_RELEASE_AUDIT_20261209.md) · [Uninterrupted archive replay](reports/g5_uninterrupted_pinned_runtime_20261209/README.md) |
| Master Plan | [Original plan](plans/00_master_plan.pdf) · [Research-scope closure (8 December)](docs/BDAPP_RESEARCH_SCOPE_CLOSURE_20261208_RU.md) · [Earlier G1–G6 audit (M01)](docs/BDAPP_MASTER_PLAN_STATUS_20261208.md) · [Historical plan audit (RU)](docs/BDAPP_PLAN_AUDIT_20261202_RU.md) |

**Engineering status (6 December):** PR [#43](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/pull/43) and [#44](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/pull/44) merged into main. Historical 6 December engineering checks passed within the declared Linux archive research scenario (full G5/G6 remain open): 18 source streams, 10,957 verified source results, plus separate NASA SOH (7,136 policy rows) and Charging session-risk (560,329 runtime rows) companion workflows. [Acceptance review](reports/g5_source_scenario_20261204/acceptance_review.md) · [Timing](reports/g5_source_scenario_20261204/combined_workflow_timing.json) · [Recovery](reports/g5_source_scenario_20261204/full_companion_fault_recovery.json) · [Post-merge research CI](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/actions/runs/47629148353). CI evidence applies to the tested revision, not all later commits.

**Scientific boundary:** All ten A/B research studies were executed, including negative comparisons. Global full G5/G6 acceptance, legacy _009 persisted-run reattestation, independent physical-EV fault validation, broader source coverage and field-calibrated warnings remain open. Battery v11–v13 draft PRs are separate development evidence; no model promotion. The historical 50,000-record synthetic benchmark measures saved-result processing, not ML inference or live latency.

**Research follow-up (8 December):** All ten selected studies and scoped C1–C6 deliverables have been reconciled against the original six plans. New evidence includes additional component holdouts/calibration, role-aware saved replay v2, two-pass verification of 776,301 retained records, 18/18 source-inference hash matches and separate NASA/Charging companion recomputation. The 9 December uninterrupted pinned replay completed in 96.83 s: all 18 source hashes, both NASA CSV hashes and the combined 560,329 Charging runtime digest matched. The original focused verifier's additional candidate metrics and a new full stage-failure recovery remain separate limitations. PR #72 and its post-merge research CI passed. See the [closure and remaining gates](docs/BDAPP_RESEARCH_SCOPE_CLOSURE_20261208_RU.md). No global acceptance flags or model selections changed.

**10 December follow-up:** F04 robustness, F05 lifecycle, F06 acceptance reconciliation and durable SQLite storage are merged. The unified journal orchestrator covers 18 expected streams and 22 histories (14 regular-grid, 8 sparse); integration tests passed on synthetic inputs. The local journal viewer passed browser CI on PR #89. A subsequent local harness verified all five original ZIP hashes, 18/18 regenerated streams and 22/22 SQLite histories with rollback on the actual 10,957 records. [Original-source and Battery v14 evidence](reports/f07_local_original_source_evidence_20261210/README.md). All v14 profiles fail the 70% recall gate. The [final runner](docs/BDAPP_FINAL_RUN_GUIDE_20261210.md) subsequently completed on the five originals, including the unified journal audit.

**Delivery status:** Academic report and ten-minute defense outline updated. Final PowerPoint published in main through #196; a [PRISMA-style rapid evidence map](reports/f08_prisma_literature_20261210/README.md) documents an initial 40/25/17 web map and a separate 75/73/21 capped Crossref supplement; [consolidated review](reports/f08_prisma_literature_20261210/CONSOLIDATED_REVIEW_20261211.md) records 23 descriptive retentions across both pools, 15 accessible article texts inspected in part and 14 unresolved supplementary decisions; fuller systematic review and actual midterm feedback remain open. No instructor or global scientific acceptance is claimed.

**11 December — external Battery evidence:** [P0.1 source decisions and admission blockers](docs/P01_EXTERNAL_COHORT_DECISION_20261211.md). Cao: 473 matched vehicle-folder labels (61 fault-coded); TUM: one documented defective VW ID.3, 69,408 rows; Li v3: 3,407 voltage snapshots, not 3,407 vehicles. These source audits do not establish physical independence or dated pre-failure outcomes, and no independent cohort is admitted. [Owner evidence requirements](docs/P01_DATA_OWNER_ATTESTATION_TEMPLATE.md). Battery A v14 remains below recall target on all three exposed development profiles.

## F16 — academic release reconciliation (10 December 2026)

Ten A/B studies executed; the declared Linux archive scenario has PASS_SCOPED engineering evidence. F07: five original ZIPs, 18/18 streams, 10,957 source results, 7,136 NASA policy rows, 560,329 Charging runtime results and 22/22 journal histories and rollback checks. Earlier continuous computational replay (11 December, tested d7b62c8): 138.59 s for the computational workflow; bridge and journal audit also passed, but total wall-clock time was not instrumented. Historical 10 December: 105.83 s computation, approximately 109.93 s including bridge and journal audit; early interruption and clean restart: 105.18 s, matching 22 journal digests. These are archived, source-separated runs, not live vehicle latency.

Battery A v14 development recall: 63.33/62.50/66.67%, below the 70% gate in all profiles. Charging B retrospective 19-post holdout: 35,372 test sessions, Brier 0.07425124 vs 0.08002927 history baseline (7.22% skill), AUC 0.77103714; not an independent network, cold start or physical fault label.

F11–F15 merged: retained-tree verification (#102), external admission (#103), frozen-score evaluation (#105) and descriptive uncertainty (#106). F13 outreach requests sent for AITO and Caltrans; no eligible independent data or new scores established. The new utilities cannot prove source independence or scientific acceptance. Legacy _009 retained-tree reattestation remains unexecuted. No full G5/G6 or deployment acceptance is claimed.

## Historical research checkpoints

The following sections retain historical milestones and counts from November. They are not current CI or acceptance status; later research and engineering decisions are recorded above.

## Historical checkpoint — 12 November 2026

Latest: [Charging inference integration](reports/charging_runtime_20261112/README.md), 500 root tests passed and all 557,534 archived available Charging results reproduced. The [complete twelve-step offline verification](reports/full_component_check_20261113/README.md) passed on 13 November. Earlier component milestones below retain their original verification counts.

[Engineering interface/replay check](reports/integration_20261106/README.md): 111 tests passed; 776,301 saved events checked across five components; malformed Battery streaming inputs now abstain safely. This does not close final vehicle integration.

[Common component runner](docs/COMPONENT_RUNNER.md): one offline command verifies all five research components in isolated copies of the original packages. Imported code, protocols and source metadata are versioned in this repository.

[Task-aware result API](docs/COMPONENT_RESULT_API.md): 180 tests passed; eight-step offline verification passed. Separates current measurements, predictions and unavailable inputs; preserves source identity and the meaning of charging-session risk.

[Battery voltage runtime](docs/BATTERY_RUNTIME.md): 222 tests passed; all eight verification steps passed. Completed-window measurements now run through the frozen BMW model directly into the common result API, with isolated trip history and explicit invalid-input handling.

**Active work: Battery EV Validation. Status: ACTIVE; full component acceptance pending.**

Initial selected A/B research has been executed for all five components. Each result has its own source domain and limitations. Some ML candidates did not beat a baseline; those results are retained. Component replay and scoped offline integration are verified; full scientific and field acceptance remain open.

| Component | Completed research scope | Repository availability |
|---|---|---|
| [Battery](components/battery/README.md) | Road voltage; laboratory SOH; scoped EV reference-capacity; ongoing EV anomaly development | Initial code/results and [29 October validation checkpoint](components/battery/ev_validation/GITHUB_CHECKPOINT.md) |
| [Motor](components/motor/README.md) | Laboratory bearing classification and +300 s vibration forecasting | Code, compressed derived tables and held-out results; forecast ML did not beat baseline |
| [Inverter](components/inverter/README.md) | Vce monitoring/forecasting on four laboratory IGBT devices | Execution scripts + provenance; data/models in pinned package |
| [Thermal](components/thermal/README.md) | Temperature tasks on four CUPRA Born | Execution scripts + provenance; data/models in pinned package |
| [Charging](components/charging/README.md) | Controlled current response; future technical session termination code | Execution scripts + provenance; data/models in pinned package |

Use [component milestones](docs/COMPONENT_MILESTONES.md), the [10-task registry](plans/capability_registry.csv), and [next gates](plans/NEXT_RESEARCH_GATES.md).

### Historical battery development — 4–5 November

**5 November:** [feature augmentation v11 completed](components/battery/ev_validation/reports/experiments/20261105_feature_augmentation_v11/REPORT.md). Six candidates, all 347 EVs, 719 verification checks. Primary inner-selected Recall/FPR: brand1 **70.00%/7.74%**, brand2 **56.25%/6.06%**, brand3 **66.67%/7.69%**. Only brand1 meets all primary development gates. The separate combined-feature comparison meets numeric gates for brand1/brand3 but fails brand2; no posthoc substitution or full acceptance.

**4 November:** [conditional response v10 completed](components/battery/ev_validation/reports/experiments/20261104_conditional_v10/REPORT.md). Eight fixed variants, all 347 EVs, 177 independent checks. Ridge/full/q90 reaches Recall 73.33% and FPR 7.74% on brand1; brand2 and brand3 fail. No variant passes all profiles, and v10 is not accepted as a global replacement.

Previous v9 reference:

| NC2023 profile | EVs | v9 Recall | v9 FPR | Decision |
|---|---:|---:|---:|---|
| brand1 | 198 | 56.67% | 6.55% | Recall below 70% |
| brand2 | 49 | 50.00% | 3.03% | Recall below 70% |
| brand3 | 100 | 55.56% | 8.79% | Recall below 70% |

Gates: ROC-AUC ≥0.75, Recall ≥70%, FPR ≤10%, AP above anomaly prevalence **for each claimed profile**. All 347 NC2023 EVs are exposed development data. v7–v9, unsuccessful transfer and the analysis of 19 persistent misses are preserved. A new fragment from a known EV is not a new independent test vehicle.

The separate INL reference-capacity result remains **PASS_SCOPED** on four VINs: MAE 2.304 Ah vs 4.200 Ah persistence. It does not establish live pack SOH or a failure date. DTI has no model scores; channel mapping, normalization and physical-vehicle independence remain unresolved.

**Next:** the [selection audit and full-history comparison](plans/NEXT_RESEARCH_GATES.md) are complete; prioritize dated fault/service evidence with aligned telemetry and comparable controls. Obtain a compatible independent physical-EV cohort; final acceptance remains open.

## Verify saved results

Historical core, from the repository root:

```bash
python -m pip install -r requirements.txt
python scripts/run_iteration19_release_audit.py
python -m pytest -q
```

Latest battery checkpoint, in its own Python 3.12 environment:

```bash
cd components/battery/ev_validation
python -m pip install -r requirements.txt
python scripts/verify_oct29.py
python scripts/verify_error_analysis.py
python scripts/check_dti_schema.py
```

These commands verify retained evidence; they do not train a new model or create independent validation. [Checkpoint instructions](components/battery/ev_validation/GITHUB_CHECKPOINT.md) describe reproduction and intentionally omitted files.

Initial Battery and Motor commands remain in their READMEs. Battery imports six shared laboratory modules from root `src/healthcar/`; run it from this full repository. Inverter, Thermal and Charging execution code is now imported with source hashes. Run all five component checks using the [common offline runner](docs/COMPONENT_RUNNER.md); frozen data/models remain in the pinned original packages.

## Repository map

- `components/`: component entry points, evidence, current battery validation.
- `plans/`: original v2.0 PDFs and current task/gate registries.
- [Milestones](docs/COMPONENT_MILESTONES.md): supported results and open work.
- [Historical release materials](docs/archive/release20/README.md): old presentation, report and manifest.
- `src/`, `scripts/`, `notebooks/`, `results/`: retained earlier research pipelines.
- [Cleanup record](docs/REPOSITORY_CLEANUP_2026-11-01.md): changes and verification.

The [Motor laboratory runtimes](docs/MOTOR_RUNTIME.md) now compute shared results directly from completed-record features, with separate bearing histories and frozen-model replay verification.

The [Inverter runtime](docs/INVERTER_RUNTIME.md) now returns current Vce monitoring and 60-second forecasts from the original laboratory capture features, with pinned session identity and atomic handling of model failures.

The [Thermal runtime](docs/THERMAL_RUNTIME.md) now assesses temperature against the previous snapshot’s prediction and issues 30/60/120-second forecasts, with independent recording-segment history and explicit freshness checks. See the [verification evidence](reports/thermal_runtime_20261112/README.md).

The [Charging runtimes](docs/CHARGING_RUNTIME.md) now issue signed-current expectations/assessments and technical session termination-code probabilities. History includes only outcomes both ended and reported before issuance, with an explicit feed-completeness assertion.

## Evidence boundaries

Keep laboratory cells, bearings, IGBT devices, EVs and charging points as separate physical assets. Research execution, useful model improvement, EV-component acceptance and live operation are separate statuses. Unavailable functions report their limitation rather than a healthy state or zero risk.

No full-vehicle diagnosis, universal fleet generalization, validated road failure probability or live connected-car operation is claimed. Provenance and attribution remain in source manifests and component reports. Source owners retain their rights. The [Master Plan](plans/00_master_plan.pdf) covers all five components.





## 10 December — continuous F07 execution update

The committed final runner completed in one uninterrupted invocation on all five SHA-verified original archives (exit 0). All 18 source stream hashes, both NASA policy CSV hashes, 560,329 Charging A/B outputs and 22 SQLite histories passed. All 22 rollback checks passed. The archived computational workflow took 105.83 s; approximately 109.93 s from output directory creation to the final receipt, including the bridge and journal audit. [Continuous F07 evidence](reports/f07_continuous_final_run_20261210/README.md). This supersedes earlier statements that continuous execution or the positive source bridge run remains open; full G5/G6 scientific acceptance and independent EV validation remain open; the subsequent scoped early-interruption and fresh-restart check is documented below. Earlier separate-run evidence is historical.


## 10 December — controlled interruption and recovery

The actual F07 process group was interrupted with SIGKILL during source replay after the first verified stream (exit -9). No final or workflow receipt was published, no non-zombie process in the group remained, and reusing the incomplete directory was rejected (exit 1). A fresh invocation of the unchanged CLI on the original five ZIPs completed in 105.18 seconds (exit 0), with identical source/companion evidence and 22/22 matching per-journal digests. [Recovery evidence](reports/f07_interruption_recovery_20261210/README.md). PASS_SCOPED for this early-interruption and fresh-restart scenario; not an in-place resume, exhaustive stage-failure test, or power-loss test. Full scientific G5/G6 and independent field EV validation remain false.


## 11 December — latest scoped evidence reconciliation

[Current evidence snapshot](reports/current_evidence_snapshot_20261211.json) consolidates nine retained receipts: 50 isolated estimator fit calls across five domains (including two Platt calibrator fits); Autosun 31,449 transactions and 31,448 in the duplicate sensitivity arm; Korean 72,856 rows; SFU 34,944 public session rows. The new charging sources do not provide an admitted compatible technical-termination cohort. These are receipt-level provenance and source-feasibility results, not new held-out scores, full historical fit attestation or independent field acceptance. Frozen research metrics remain unchanged. No new presentation binary exported by this text edit.


## 11 December — earlier continuous computational replay (P1.2)

[Continuous replay evidence](reports/p12_continuous_replay_20261211/README.md): PASS_SCOPED on source revision `d7b62c8`; five verified original ZIPs, 18/18 source streams (10,957 records, 228 unavailable, 80 review flags and four original notifications), NASA 1,784 archived forecasts and 7,136 policy rows (two output hashes), Charging A 238 trials and 404,488 records, Charging B 92 posts and 155,841 records (560,329 combined; exact historical digest), and 22 SQLite journals. Computational workflow: 138.59 s, excluding uninstrumented bridge/journal wall-clock duration. The final receipt was emitted in one uninterrupted invocation. Independent numeric exit code and separate revision-bound wrapper execution were not captured. Earlier timing results remain historical, not controlled performance comparisons. Full G5/G6 and independent field validation remain false; no new model training or physical fault claims. The presentation binary has not been updated by this documentation increment.


**Earlier defense export checkpoint (11 December; superseded by #196):** [Verified ten-slide PowerPoint record](docs/BDAPP_DEFENSE_CANDIDATE_20261211.md) and [exact text/notes patch](reports/p15_defense_alignment_20261211.json). Local rendering and overflow checks passed; 600 seconds allocated. At this earlier checkpoint the historical repository PPTX remained unchanged. Publication is now complete through #196; final rehearsal and instructor approval remain open.


## Current six-plan audit — 11 December

[Direct Master Plan and five-subplan audit](docs/BDAPP_FULL_PLAN_AUDIT_20261211.md) verifies all six original PDF identities, reconciles G1–G6, C1–C6 and the 27 remaining tasks, and records the merged Charging B UTC clock correction ([PR #192](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/pull/192)). On merge revision `4909fa5`, [Research integrity checks](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/actions/runs/48761487982) and [Charging prefix target checks](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/actions/runs/48761487881) both completed successfully. Prior archive replay evidence is revision-specific; exact post-fix revision-bound receipt still needs recovery or a new execution. No full scientific acceptance.


## 11 December — consolidated evidence integration

[Revision-attested offline replay](reports/p12_cb3429b_attested_full_20261211.md): exit 0, 106.50 s, five archives, 18 streams, 560329 Charging results, 22 journals; tested cb3429b, not post-#192 current code. [Charging research increment](docs/BDAPP_CHARGING_RESEARCH_INCREMENT_20261211.md): exploratory temporal results and synthetic engineering checks; no accepted measured-prefix model or independent network. [INL/v14 reconstruction](reports/p15_inl_individual_reconstruction_20261211.md) and [selected Thermal/Charging audit](reports/p15_thermal_charging_selected_audit_20261211.md) corroborate retained metrics; overlapping observations must not be summed. [Public and browser evidence](reports/p27_defense_product_acceptance_20261211.json): public 13 routes and 10 additional checks passed, separate isolated Chromium workflow passed; public live not run, deployed commit not independently confirmed. [Local PPTX literature update](docs/BDAPP_DEFENSE_LITERATURE_SYNC_20261211.md) documents the local binary, not repository publication. No scientific promotion or full acceptance.


## Earlier verified defense evidence — post-UTC-fix replay (slide snapshot)

[Latest post-UTC-fix revision-attested replay](reports/p12_8fb6d4a_attested_full_20261211.md): exact clean revision `8fb6d4a`, exit 0, 164.24 s end-to-end (156.75 s computational workflow), five original archive hashes unchanged, 18/18 source streams, 10,957 source records, NASA 7,136 policy rows and 2/2 output hashes, 560,329 Charging A+B records, 22/22 journals with independent SQLite integrity and canonical event hash checks. Subsequent fcb12cc Research CI and P1.5 evidence consistency passed, but are not a new full archive replay. Earlier timings remain historical and not controlled speed comparisons. Full G5/G6 and independent field validation remain false. [Latest local PowerPoint alignment](reports/p15_final_defense_alignment_20261211.json): 10 slides, 600-second allocation, render and overflow PASS; expanded rapid evidence map (115 captured occurrences, 98 working records, 23 descriptive retentions, 15 article texts inspected in part, 14 unresolved); the exact updated binary was subsequently published via #196; actual rehearsal and final instructor approval remain open.


## Additional retained research evidence — 11 December

[Battery A research freeze](reports/battery_a_frozen_candidate_20261211/README.md), [Cao comparability](docs/BDAPP_CAO_NC2023_COMPARABILITY_20261211.md), [QAS label audit](reports/cao_qas_label_coverage_20261211/README.md), [CORA inventory and signal QC](components/inverter/evidence/CORA_RAW_INVENTORY_20261211.md), and [historical F04 group sensitivity](reports/f04_group_sensitivity_20261210/README.md). These are bounded research evidence, not independent field validation or promoted models. See the [original PR inventory](reports/defense_repository_audit_20261211/pr_inventory.csv).

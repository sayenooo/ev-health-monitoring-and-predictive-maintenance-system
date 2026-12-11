# HealthCar BDAPP — research evidence dashboard

**Defense demo · M08 with F05 receipt viewer, 10 December 2026.** [Scoped Linux acceptance](../../reports/g5_source_scenario_20261204/acceptance_review.md) · [Final academic report](../../docs/BDAPP_FINAL_RESEARCH_REPORT_20261201.md). This is an offline evidence viewer, not live vehicle diagnosis or global G5/G6 acceptance.

Open [index.html](index.html) locally in a browser (download the raw HTML from GitHub). No Python, npm, login, backend, or internet connection is needed to view the bundled results.

## F16 release status

The dashboard now includes a separate **External validation status** section: development Battery A recall, retrospective Charging B station holdout and the F11–F15 toolchain. It does not fetch external data, claim a new field experiment, or update archived model results. See [F16 release matrix](../../docs/BDAPP_F16_ACADEMIC_RELEASE_20261210.md). The PowerPoint binary is historical; use the updated outline for defense preparation.

## Suggested 90-second defense walkthrough

| Time | Action | Message |
|---|---|---|
| 0–15 s | Overview and key findings | Five domains, ten completed research tasks, separate metrics and source populations. |
| 15–30 s | Archive evidence and companion workflows | 18 source streams; 10,957 records; 228 unavailable. NASA and Charging companions are separate. |
| 30–50 s | Components → Thermal → Prediction | Show +30/+60/+120 s errors versus persistence; up to 34.1% improvement. |
| 50–65 s | All filters → Model outputs → first two BMW examples | Warmup is unavailable; next actual output has a measurement and estimate. |
| 65–80 s | Warnings | Step through explicitly synthetic lifecycle; do not imply a physical fault. |
| 80–90 s | Limitations | PASS_SCOPED for Linux; independent physical-EV validation and global acceptance remain open. |

The walkthrough is a suggested presentation duration, not measured video length. All data and original example logic are unchanged; M08 updates visual hierarchy, navigation and acceptance wording. New browser checks are required for the revised HTML. Historical verification below remains revision-specific.

## What to demonstrate

1. Filter the five components and ten A/B research branches.
2. Compare selected model errors with their own baselines. Negative results are retained.
3. Explore 15 original sparse model-output examples, including missing data, model versions, source clocks and recommendations.
4. Show the eight-step **synthetic** warning lifecycle; do not claim it represents a real vehicle episode.
5. View the bundled Python-recomputed sparse replay report (15 records, 11 available, 4 unavailable, 2 review flags, 0 notifications). A local report import checks structure only; it does not reattest the underlying streams.
6. Explain that runtime inventory counts are unavailable until a compatible local summary is selected. An unavailable result is not a healthy result.

## Verification ledger

- [44 dashboard checks](../../docs/BDAPP_G6_DASHBOARD_VERIFICATION_20261201.md).
- [57 checks: evidence explorer](../../docs/BDAPP_DASHBOARD_EVIDENCE_EXPLORER_20261201.md).
- [77 checks: warning demonstration](../../docs/BDAPP_WARNING_LIFECYCLE_20261201.md).
- [Python warning replay](../../docs/BDAPP_PYTHON_WARNING_REPLAY_20261201.md).
- [91 dashboard checks and Python report integration](../../docs/BDAPP_REPORT_INTEGRATION_PERFORMANCE_20261201.md).
- [36 targeted Python checks; 50,000 synthetic-record saved-result workload](../../docs/BDAPP_LOAD_RECOVERY_20261201.md).

The 91 dashboard logic checks were rerun against the exact committed HTML, source excerpts and bundled export during RC review. Real headless Chromium acceptance passed on commit `a3991a6`: [browser CI](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/actions/runs/46554497713) (91 logic tests plus five browser groups); [screenshots ZIP](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/actions/runs/46554497713/artifacts/15442232186). Desktop and mobile viewports, keyboard focus, actual file import, reset, offline operation and zero page errors passed. [Research CI](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/actions/runs/46554497883) reported 868 pytest passes per Python version. Physical phone testing and scientific acceptance remain separate.

Developer checks: `node demo/bdapp/run_checks.mjs`; for Chromium, install pinned Playwright 1.57.0 and its Chromium browser, then run `python demo/bdapp/browser_acceptance.py --artifacts /tmp/bdapp-browser-artifacts`. The user does not need these commands to view the bundled report.

No continuous telemetry, physical fault probability, new inference, full original archive reattestation or independent EV validation is claimed. The canonical G5 verifier and [Master Plan closure ledger](../../docs/BDAPP_MASTER_PLAN_CLOSURE_20261201.md) remain separate.

## F05 durable journal receipt viewer

Open [journal.html](journal.html) via the dashboard's Durable warning history section. It is an offline local JSON inspector for `healthcar.unified_journal_audit.v1`. The default screen describes 18 expected streams and 22 expected histories; it does not display a completed run. Imported receipts must match the pinned stream hash declarations, historical aggregate and per-component counts, stage counts, and exact expected journal inventory. This is a structural comparison only, not authentication, SQLite integrity verification or source rehashing. No source-backed unified receipt is bundled. Generate a real receipt with `PYTHONPATH=src python scripts/audit_unified_episode_journals.py <source-output>/replay <fresh-journal-output>` and select its summary.json. Synthetic browser test receipts are not archive evidence.


## F09 — research dashboard redesign

The white / sky-blue interface adds a conceptual EV schematic with six keyboard-accessible component shortcuts, synchronized with the existing component filters. Choosing a domain resets the A/B module to All, scrolls to the evidence and focuses the corresponding filter. The schematic is not a real vehicle geometry, live telemetry or asset-level diagnosis. Existing model comparisons, original examples, archive counts, synthetic warning demo and offline imports are preserved. The dashboard adds links to the actual continuous F07 replay and controlled early interruption / fresh restart, and shows v14 development results with the unmet recall gate rather than treating historical v13 as the current experiment. The historical figures remain in a disclosure panel. Browser acceptance now tests the new shortcuts and evidence. No source models, result values, thresholds, or scientific acceptance gates changed.


## F10 — interactive EV cutaway

The hero explorer now projects three-dimensional chassis, wheel and component geometry to SVG using a dependency-free orthographic camera. Rotate and tilt sliders, body-outline toggle and reset operate offline, with existing component shortcuts and research filters synchronized. The conceptual geometry is not a scan, vehicle-specific digital twin or live telemetry. Selected parts are highlighted in yellow and described using the actual task definitions; no physical health state is inferred. The renderer fits its geometry to the viewBox for supported angles and uses native keyboard-accessible controls. Browser checks cover rotation, tilt, viewport bounds, outline visibility, selection persistence and reset. Existing research results and scientific acceptance flags are unchanged.


## F11 — component analytics and original output visualization

A selected domain has its own analytics panel linked to both component and A/B filters. Inventory counts are derived from the existing verified 18-stream archive table and are explicitly component-wide, not A/B totals. NASA and full Charging companion populations remain separate. The coverage rows and NASA/Thermal horizon tables reproduce final academic report section 4.2 (with the Thermal +120 s outcome-availability limitation in section 4.5); each row retains its original evaluation scope. The 90% reference is not a field acceptance threshold. The original-output explorer plots one saved numerical estimate and its supplied empirical interval, and marks an observed value only at the assessment or origin. Categorical, missing, and interval-free results are explicitly labeled. It neither constructs a time series from unrelated assets nor fabricates predictions. Browser acceptance covers synchronized selection, exact counts, coverage, interval bounds, and missing evidence; no model, source output, threshold or scientific acceptance flag has changed.

## F12 — notification center

The dashboard distinguishes the 18-stream archive aggregate (80 original review flags, four original notifications and 228 unavailable records among 10,957) from the 15 representative original events bundled in the HTML. The latter contain two reviews, zero notifications and four unavailable estimates; the four notification-positive archive events are not fabricated or imported. Events are grouped by original excerpt stream, with original source clock, asset, task, line, data quality and recommendation. Component, original status and text search filters operate independently of the main analytics filters. Inspecting an event selects the exact saved output in the existing component and A/B explorer. A zero-result notification filter explicitly explains the scope gap. The eight-step synthetic lifecycle is separate, and the journal viewer remains a local receipt inspector. No cross-source timeline, new alert threshold, health score, fault diagnosis, or episode duration is inferred. Chromium tests cover all filters, exact counts, empty states and output navigation.


## Research analytics center — UI integration (11 December 2026)

The current dashboard integrates the previously tested Component Analytics and Notification Center branches with the newer F16 external-validation section from main. The research center exposes all ten executed A/B studies using the existing dashboard task registry and a separately labeled interpretation of each finding. Filters operate by domain, A/B task and finding; they do not imply a global pass rate. The 17 retained literature records are transcribed from the F08 evidence map with original source links, signal descriptions and transfer boundaries. Their domain counts (5/3/3/4/2) and the 40 → 25 → 17 search flow are visible, with search and screening records linked. The literature filter is independent of the study filter. The view remains offline, contains no model inference, and changes no numerical criteria, model decisions, or independent acceptance flags. It does not replace the separate server-side product. Integrated Chromium acceptance is required on the new branch.


## Defense integration follow-up — 11 December 2026

The integrated UI from #112 is ported onto the current defense main after verifying all three affected base blobs match. The displayed 17 literature records are explicitly the original map; the consolidated follow-up reports 23 descriptive retentions across both pools and 14 unresolved supplementary records. The 92 charging identities are posts, not stations. Engineering acceptance is PASS_SCOPED only. Existing archived model outputs are preserved; no new inference, replay, or independent scientific acceptance is claimed. Current integration requires fresh browser and research CI.

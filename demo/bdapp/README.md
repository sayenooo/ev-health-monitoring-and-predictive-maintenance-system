# HealthCar BDAPP — research evidence dashboard

**Defense demo · 10 December 2026.** [Scoped Linux acceptance](../../reports/g5_source_scenario_20261204/acceptance_review.md) · [Final academic report](../../docs/BDAPP_FINAL_RESEARCH_REPORT_20261201.md). This is an offline evidence viewer, not live vehicle diagnosis or global G5/G6 acceptance.

Open [index.html](index.html) locally in a browser (download the raw HTML from GitHub). No Python, npm, login, backend, or internet connection is needed to view the bundled results.

## 65-second live defense walkthrough

Use the [timed script and speaker cues](../../docs/BDAPP_DEFENSE_OUTLINE_20261201.md#live-dashboard-cues). Start at **Verified archive replay** and distinguish its 10,957 records from the 15 example outputs shown farther down the page. See the [9 December replay receipt](../../reports/g5_uninterrupted_pinned_runtime_20261209/README.md) for the 96.83-second run and its companion results.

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

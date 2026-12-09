# HealthCar BDAPP — research evidence dashboard

**Defense demo · final evidence update, 9 December 2026.** [Scoped Linux acceptance](../../reports/g5_source_scenario_20261204/acceptance_review.md) · [Final academic report](../../docs/BDAPP_FINAL_RESEARCH_REPORT_20261201.md). This is an offline evidence viewer, not live vehicle diagnosis or global G5/G6 acceptance.

Open [index.html](index.html) locally in a browser (download the raw HTML from GitHub). No Python, npm, login, backend, or internet connection is needed to view the bundled results.

## Suggested 90-second defense walkthrough

| Time | Action | Message |
|---|---|---|
| 0–15 s | Overview and key findings | Five domains, ten completed research tasks, separate metrics and source populations. |
| 15–30 s | Archive evidence and companion workflows | 18 source streams; 10,957 records; 228 unavailable. Show the 96.83 s uninterrupted run and separate NASA and full Charging A/B companion counts. |
| 30–50 s | Components → Thermal → Prediction | Show +30/+60/+120 s errors versus persistence; up to 34.1% improvement. |
| 50–65 s | All filters → Model outputs → first two BMW examples | Warmup is unavailable; next actual output has a measurement and estimate. |
| 65–80 s | Warnings | Step through explicitly synthetic lifecycle; do not imply a physical fault. |
| 80–90 s | Limitations | PASS_SCOPED for Linux; independent physical-EV validation and global acceptance remain open. |

The walkthrough is a suggested presentation duration, not measured video length. The 9 December update adds a separate final-run evidence panel backed by [the actual uninterrupted run](../../reports/g5_uninterrupted_pinned_runtime_20261209/README.md). It distinguishes 404,488 Charging A outputs and 155,841 Charging B outputs from 7,136 NASA policy rows and 10,957 source results. The previous 433.47 s timing belongs to a different execution path; do not claim a controlled speedup or live latency. Original embedded data, source snapshot and interactive JavaScript are unchanged. New Chromium checks were added and hosted verification is pending at authoring. Historical browser evidence below remains revision-specific.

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

The viewer does not execute inference; the 9 December panel reports a separately executed archive workflow. No continuous telemetry, physical fault probability, independent EV validation or new full stage-failure recovery is claimed. The canonical G5 verifier and [Master Plan closure ledger](../../docs/BDAPP_MASTER_PLAN_CLOSURE_20261201.md) remain separate.

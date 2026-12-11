# Public defense deployment verification — 11 December 2026

**PASS_SCOPED** for public HTTP/API smoke and separately local browser tests. Not production certification or physical EV validation.

- Render service: `healthcar-telemetry`; deployment `dep-dcdvvfmq1p3s738qipag`; commit [8244931](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/commit/82449317800f1d984698479f9090dc7750b098bc); LIVE 13:51:37 UTC.
- [Public smoke run 48796502836](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/actions/runs/48796502836), job 150022939418, executed 13:53:20–13:53:41 UTC, script head `5d8477b76bd1d17317489589cb7e630a3969c2aa`. Actual logged version 3.9.0, 13 routes; analysis, model, replay PASS; cloud disabled; live NOT_RUN.
- Public cockpit HTTP response SHA-256: `45235000aac3330bf4294debf6aa737093a334004c888eea57d298f901373667`. Six markers present: tour-start, tour-panel, tour-next, tour-back, tour-exit, cockpit-alert-order. Three ordering values: workflow, newest, selected_first. Existing deployed styling marker preserved.
- [Research CI](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/actions/runs/48795957397), [product CI](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/actions/runs/48795957279), [local Chromium](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/actions/runs/48795957267) on exact deployed revision all succeeded. Browser interactions exercised locally; public HTTP checks did not click browser controls.
- Public smoke is synthetic/stateless, without optional live session. Thermal/Charging private model inference and cloud account isolation remain gated. No independent EV validation, new original-archive replay, full G5/G6 or instructor approval claimed.

Public workspace: https://healthcar-telemetry.onrender.com/

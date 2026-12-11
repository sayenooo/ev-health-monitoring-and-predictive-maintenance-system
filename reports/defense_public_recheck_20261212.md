# Public defense recheck — 12 December 2026 (KST)

**PASS_SCOPED**. Actual public HTTP/API verification, 11 December 16:06:27 UTC (12 December 01:06:27 KST). [PR #264](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/pull/264) merged as `90a59e38eb17f6aa8e761b3e94a901a94af25fa3`. The test checkout was the PR merge commit `544abba46e9347ed1a83d09e10212e594a3eedf9`, not the deployed commit.

| Check | Observed result |
|---|---|
| Public HTTP routes | 13/13 |
| Version before and after | 3.9.0 / 3.9.0 |
| Synthetic stateless analysis | PASS |
| Historical model inference | PASS |
| Historical replay endpoint | PASS (not a new original-archive replay) |
| Cockpit feature markers | 6/6 |
| Alert order controls | 3 values present |
| Cloud | disabled |
| Optional live session | NOT_RUN |

Cockpit response SHA-256: `45235000aac3330bf4294debf6aa737093a334004c888eea57d298f901373667`, identical to the [earlier HTTP receipt](defense_public_deployment_20261211.md). Same version and response hash do not prove identical deployed revision.

## CI evidence
- [Public verification](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/actions/runs/48821017201), job 150109537867: success.
- [Product checks](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/actions/runs/48821017075): success.
- [Product browser acceptance](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/actions/runs/48821017235): success (local CI browser, not a fresh public browser run).
- [Research integrity](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/actions/runs/48821017187): success.

The earlier [public browser receipt](defense_public_browser_20261211.md) remains separate. No new public account/live session, populated alert sorting, private Thermal/Charging inference, original-archive replay or scientific acceptance is asserted. No product runtime or frozen deck changes in #264.

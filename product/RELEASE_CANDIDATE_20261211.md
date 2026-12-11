# HealthCar product release candidate · 11 December 2026

**Candidate:** v3.9.0 / product RC, not a production or scientific acceptance.  
**Source branch:** `feat/f18-healthcar-product`  
**Reviewed code:** `f7f55dc6e8dd72b127aa26ec68a94e2e3094cd21`  
**Render:** deployment `dep-dcdnjm0u01pc73bdddi0` confirmed LIVE at 04:20:13 UTC on 11 December. Subsequent commits require their own deployment checks.  
**Public workspace:** https://healthcar-telemetry.onrender.com/

## Start here

| Area | URL | Function |
|---|---|---|
| Dashboard | / | Import non-sensitive CSV, descriptive analysis, browser-local garage |
| Cockpit | /cockpit | Conceptual EV, component inspector, saved history, separate research |
| Models | /models | Source-specific availability and recorded evidence |
| Inference | /ml | Selected historical laboratory experiments |
| Alerts | /alerts | Review groups derived from configured user limits |
| Maintenance | /maintenance | Local workflow status, notes and up to 30 recorded status transitions |
| Reports | /reports | Saved summaries, comparison of same-source reports, JSON and print |
| Fleet | /fleet | Local vehicle inventory |
| Live | /live | Temporary unverified HTTP streams; no OBD integration |
| Replay | /replay | Archived source-separated research |

## Architecture and data boundaries

Browser UI → WSGI HTTP API (Python/Gunicorn) → bounded CSV descriptive analysis / separate historical model endpoints / temporary stream service. Saved vehicles, reports and review tasks are opt-in browser localStorage, not cloud-synchronized. Private Thermal and Charging numeric models are separate loopback research tools. Never commit weights, raw source records or credentials. No universal health score, physical failure probability or safety certification.

## Verification ledger

| Gate | Evidence | Status |
|---|---|---|
| Alert queue | 10 checks | PASS_SCOPED |
| Maintenance lifecycle | 14 checks | PASS_SCOPED |
| Saved-report comparison | 16 checks | PASS_SCOPED |
| Cross-module workflow | 19 checks | PASS_SCOPED |
| Six changed pages | Inline JavaScript parsed | PASS_SCOPED |
| Cockpit research selection | Earlier 9 mock-DOM checks | PASS_SCOPED (earlier revision) |
| Reviewed Render deploy | LIVE at cited revision | PASS_SCOPED |
| Public API response smoke | Direct access unavailable in assistant test environment | OPEN |
| Full current browser E2E | Not run for this release | OPEN |
| Model hosting approvals | See MODEL_HOSTING_REVIEW.json | OPEN |
| Physical EV validation | Not established | OPEN |

59 checks above are from the final scoped JavaScript regression and integration run, not all repository tests or live/browser checks. Test data are synthetic; storage is mocked. See the separate earlier research evidence.

## Reproduce

From the repository root on an environment with Node.js 18+ and Python:

```bash
node product/test_alert_queue_view.cjs
node product/test_maintenance_history.cjs
node product/test_report_comparison.cjs
node product/test_workflow_integration.cjs
node product/test_cockpit_research.cjs
python product/check_public_release.py
```

For local web execution:

```bash
python -m pip install -r product/requirements.txt
gunicorn --chdir product app:application --bind 127.0.0.1:8000
```

Gunicorn is for Unix-like systems; use WSL on Windows. Open http://127.0.0.1:8000/. Public smoke can also target this local base with `--base http://127.0.0.1:8000`, but a local PASS is not public deployment acceptance.

## 100-second demonstration for defense

- 0–15 s: open dashboard, explain five component domains and the research/measurement distinction.
- 15–35 s: add a non-sensitive demo vehicle alias, load explicitly illustrative sample, analyze and save a report. Explain configured limits.
- 35–55 s: open Cockpit, switch components, inspect saved history and research availability.
- 55–75 s: open Alerts, create a review task, change status in Maintenance, show recorded history.
- 75–90 s: open Reports, inspect exact report; compare two same-source saved reports if two are prepared.
- 90–100 s: open Model Center; distinguish deployed historical inference from archive-only evidence and show remaining scientific gates.

Prepare a second illustrative report before the session if comparison is needed. Do not present a simulated measurement as real vehicle telemetry. Keep an offline demo or screenshots as a fallback; free Render service availability is not guaranteed.

## Academic boundary

The original ten A/B studies and five source packages are described in the root README and academic release matrix. Battery v14 profiles remain below the 70% recall gate. Thermal CUP2 +120 s and Charging B local numeric export receipts report 7,629 and 155,841 recomputed historical rows respectively; these are recorded receipts, not a new execution in this release audit. Charging B uses reported_at=end in archive replay and concerns a technical termination code, not physical failure. Thermal/Charging public model POST routes remain intentionally unavailable. The product branch does not supersede the academic main branch. Instructor acceptance and full G5/G6 remain open.

## Release decision

Ready for a scoped research product demonstration after operator checks. Do not label the candidate fully accepted until the public smoke and browser scenarios pass at the intended deployment revision. Keep the current product branch separate from main until reviewed. No automatic merge or model publication authorized by this document.

## CI follow-up — 11 December, 04:24 UTC

The earlier product CI failed because the standalone private browser script imported optional Playwright at discovery time and the catalog test still expected v3.8.0. Both were fixed, and all five recent JavaScript test scripts were added to the existing workflow.

- [Product checks run 48712826079](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/actions/runs/48712826079) at `8a2e6a3dfb8fd1237335ac4d233f1b4fca884443`: SUCCESS. Python discovered 129 tests, 97 passed, 32 skipped; Node runner 101/101 passed (includes the recent scripts; do not add their internal assertion counts as additional independent tests). No failures or errors. Private pinned model tests are not exercised in public CI.
- [Public smoke run 48712843885](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/actions/runs/48712843885) at workflow revision `ff1db26ea0ac7053c8de9f7e72df172efb0a23bc`: SUCCESS. Actual public service v3.9.0, 13 routes, analysis, model and replay PASS, cloud disabled; optional live session NOT_RUN. This supersedes the earlier public API OPEN status for the tested deployment, not all future deployments.
- [Earlier Chromium run 48712375247](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/actions/runs/48712375247) at `f7f55dc6e8dd72b127aa26ec68a94e2e3094cd21`: SUCCESS for the existing browser scenario. [Latest Chromium rerun 48712826090](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/actions/runs/48712826090) still in progress at this observation. Explicit browser coverage of every new feature has not been demonstrated.

Field validation and private model hosting permissions remain open. No production, scientific or instructor acceptance is implied.

# HealthCar BDAPP Defense v1.0 RC1 — 11 December 2026

**Academic release candidate, PASS_SCOPED for recorded engineering checks.** The separate release branch `release/bdapp-defense-v1.0-rc1` was created at exact commit [8da1f6339a637d256c2940c530702f6584522f9e](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/tree/8da1f6339a637d256c2940c530702f6584522f9e). The earlier release branch remains unchanged. This is a named branch snapshot, not a Git tag, GitHub Release, deployed revision, or production approval.

## Pinned submission inventory

| File | Git blob SHA-1 | Bytes |
|---|---|---:|
| [docs/HealthCar_BDAPP_Defense_Final_20261211.pptx](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/blob/8da1f6339a637d256c2940c530702f6584522f9e/docs/HealthCar_BDAPP_Defense_Final_20261211.pptx) | `2b196d1c5458863662154b776b84e79e7d489ee6` | 68278 |
| [docs/BDAPP_SUBMISSION_GUIDE.md](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/blob/8da1f6339a637d256c2940c530702f6584522f9e/docs/BDAPP_SUBMISSION_GUIDE.md) | `5b82332ac6ac460f70d8aa4f31256aa4f20cb092` | 2343 |
| [docs/BDAPP_FINAL_RESEARCH_REPORT_20261201.md](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/blob/8da1f6339a637d256c2940c530702f6584522f9e/docs/BDAPP_FINAL_RESEARCH_REPORT_20261201.md) | `79d1d5aed22efe99fd056119093568fe5ac6dd26` | 69334 |
| [demo/bdapp/index.html](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/blob/8da1f6339a637d256c2940c530702f6584522f9e/demo/bdapp/index.html) | `c096878836f7b0c9a5adea49783e07fd6c8240a1` | 117836 |
| [product/cockpit.html](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/blob/8da1f6339a637d256c2940c530702f6584522f9e/product/cockpit.html) | `2f7c208d8a8bd536ff3564dceba03315452b0187` | 88504 |
| [docs/BDAPP_P0_P3_STATUS_20261211.md](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/blob/8da1f6339a637d256c2940c530702f6584522f9e/docs/BDAPP_P0_P3_STATUS_20261211.md) | `1c2a72fd5f01d322ae62f42ff1678e1a3b46d651` | 20095 |

The presentation SHA-256 and earlier rendering are recorded in [publication receipt](../reports/defense_binary_publication_20261211.json). The ten slides and 600-second planned duration are not an actual rehearsal.

## CI evidence

| Check | Revision | Result |
|---|---|---|
| Research integrity | RC1 exact push | [48794932218](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/actions/runs/48794932218): Python 3.11 and 3.12 each 1275 tests passed; 5 and 1217 warnings respectively, no failure. Battery checkpoint also passed. |
| Product checks | RC1 exact push | [48794932275](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/actions/runs/48794932275): 102 JavaScript tests passed, zero failed; workflow success. |
| Product Chromium | RC1 exact push | [48794932263](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/actions/runs/48794932263): 13 routes, three widths, isolated local server and browser storage; guided tour and current product, not deployment. |
| Research dashboard Chromium | #201 head 9de93a7 | [48792846589](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/actions/runs/48792846589) success; dashboard blob unchanged at RC1. |
| P1.5 evidence consistency | #204 merge 7219c84 | [48794859508](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/actions/runs/48794859508) success; subsequent #203 changes product HTML, browser test and product README. |

## Scope and outstanding gates

- Ten A/B research studies executed; full G5/G6 and independent EV scientific acceptance remain false. Battery v14 recall 63.33/62.50/66.67%, below 70%; no validated measured-prefix Charging B or independent network.
- The original-archive exact-checkout 92.58 s and source-kit 102.44 s runs refer to earlier revisions and different timing scopes. No new full original-archive run at RC1 claimed.
- Public endpoint has prior scoped smoke evidence, not confirmation of deployment of this commit. Cloud accounts, live physical EV adapter and restricted model hosting remain open.
- #30 Windows verification and #32 legacy _009 saved-tree reattestation remain open. Main contains a saved-receipt verifier; original _009 output trees unavailable. No unsupported acceptance.
- Rehearsal, instructor feedback and detailed student contribution verification remain separate. Organization of project work is the confirmed contribution.

Start with [submission guide](BDAPP_SUBMISSION_GUIDE.md), [decision ledger](BDAPP_P0_P3_STATUS_20261211.md) and [final report](BDAPP_FINAL_RESEARCH_REPORT_20261201.md).

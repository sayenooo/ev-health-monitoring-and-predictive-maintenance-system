# HealthCar — RC3 academic submission index

Defense: 17 December 2026; planned presentation: 10 minutes. Research prototype, not a certified vehicle diagnostic system.

Frozen academic candidate: [RC3 branch](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/tree/release/bdapp-defense-20261212-rc3), exact commit [920e08be31b297d7e569a711576c4fb32d610131](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/commit/920e08be31b297d7e569a711576c4fb32d610131). All links in the table point to this exact commit, not moving main.

| Material | Verified Git blob SHA-1 |
|---|---|
| [Final PowerPoint](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/blob/920e08be31b297d7e569a711576c4fb32d610131/docs/HealthCar_BDAPP_Defense_Final_20261211.pptx) | `2b196d1c5458863662154b776b84e79e7d489ee6` |
| [Research report](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/blob/920e08be31b297d7e569a711576c4fb32d610131/docs/BDAPP_FINAL_RESEARCH_REPORT_20261201.md) | `e54e38383e8b078b1e302fa1eb9b6434ef0c3377` |
| [English rehearsal script](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/blob/920e08be31b297d7e569a711576c4fb32d610131/docs/BDAPP_DEFENSE_REHEARSAL_SCRIPT_20261211.md) | `65efef3a23c3fc8c110c2b458ce3d1487bfd243c` |
| [Research addendum and Q&A](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/blob/920e08be31b297d7e569a711576c4fb32d610131/docs/BDAPP_DEFENSE_RESEARCH_ADDENDUM_20261212.md) | `266b2c3a2a2a5254451437386d2e4e1a1e4f858b` |
| [Public verification](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/blob/920e08be31b297d7e569a711576c4fb32d610131/reports/defense_public_recheck_20261212.md) | `7e99b3e85fce9ea765e65cb8468178f5c3400c53` |
| [Reproduction guide](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/blob/920e08be31b297d7e569a711576c4fb32d610131/docs/BDAPP_FINAL_RUN_GUIDE_20261210.md) | `daa7b0172ecd989d8d4094b9eaa5f7c03506772a` |

Public demo: https://healthcar-telemetry.onrender.com/ (external, mutable deployment). Original PPTX blob matches its publication receipt; 10 slides and 600 seconds planned, actual rehearsal not completed.

## Verification and scope

- [RC3 Research CI](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/actions/runs/48822424608): Python 3.11: 1275 passed, 5 warnings, 27.70 s; Python 3.12: 1275 passed, 1217 warnings, 20.80 s; Battery checkpoint success. Same test suite, not additive. Warning causes not yet audited.
- [PR #267 tree audit](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/actions/runs/48821809642): 772 retained entries identical, zero removed/modified, 48 additions on PR merge checkout 287b49cfee817e8b28b7f16aae7398c7290e42e8; not exact RC3 tree attestation.
- [Public smoke](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/actions/runs/48821017201): version 3.9.0 before/after, 13 routes, stateless analysis/model/replay passed. Not a new archive replay or public browser run.
- [Original-archive replay](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/blob/920e08be31b297d7e569a711576c4fb32d610131/reports/plan_audit_replay_20261211/README.md): 92.58 s at 019371a; not RC3 execution. Published slides retain 164.24 s at 8fb6d4a.

Ten research studies conducted; negative findings and unmet acceptance gates remain. No independent field validation, full G5/G6, production certification, instructor approval or formal GitHub Release. Student must confirm actual contribution, midterm questions, submission format and rehearse. This index lives in main and does not modify the pinned RC3 candidate.

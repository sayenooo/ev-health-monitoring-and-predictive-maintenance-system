# HealthCar

![HealthCar research pipeline from telemetry archives to evidence](docs/portfolio-cover.svg)

EV health monitoring and predictive maintenance. HealthCar studies five component domains through **A — health monitoring** and **B — predictive maintenance**. Its archive replay preserves the identity of each source and records model outputs, unavailable results, and warnings.

[Live demo](https://healthcar-telemetry.onrender.com/) · [RC4 research report](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/blob/255e71f1c5a6f496adb387e33d8495c25c266bb7/docs/BDAPP_FINAL_RESEARCH_REPORT_20261201.md) · [RC4 PowerPoint](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/blob/255e71f1c5a6f496adb387e33d8495c25c266bb7/docs/HealthCar_BDAPP_Defense_Final_20261211.pptx) · [Reproduce the experiments](docs/BDAPP_FINAL_RUN_GUIDE_20261210.md)

## Research results

All ten A/B studies ran. Full physical-EV validation remains open.

| Component | A · Monitoring | B · Predictive maintenance |
| --- | --- | --- |
| [Battery](components/battery/README.md) | BMW voltage modeling; v14 fault recall 62.50–66.67%, below the 70% target | NASA lab SOH forecast and a separate four-VIN INL capacity study |
| [Motor](components/motor/README.md) | Held-out Paderborn vibration macro-F1 of 0.748 | Persistence retained for the +300 s PRONOSTIA vibration forecast |
| [Inverter](components/inverter/README.md) | Lab IGBT Vce MAE improved about 1.9%, below the 5% target | Persistence selected for future Vce on the lab bench |
| [Thermal](components/thermal/README.md) | Coolant temperature monitoring on four CUPRA Born EVs | Temperature forecast reduced MAE by 17.2–34.1% at 30–120 s; threshold-event validation open |
| [Charging](components/charging/README.md) | Short-horizon current MAE improved 1.54% in controlled trials | Session-start risk improved Brier score; measured in-session prediction on an independent network remains open |

[Five-component evidence and limitations](docs/BDAPP_FIVE_COMPONENT_DEFENSE_STATUS_20261212.md) · [Motor source follow-up](docs/BDAPP_MOTOR_SOURCE_FOLLOWUP.md) · [Scientific acceptance criteria](docs/BDAPP_P0_SCIENTIFIC_ACCEPTANCE_20261211.md) · [Retained evidence snapshot](reports/current_evidence_snapshot_20261211.json)

## Verify the repository

From the repository root in Python 3.11, using a virtual environment:

```bash
python -m pip install -r requirements.txt
python scripts/run_iteration19_release_audit.py
python -m pytest -q
```

The [full replay guide](docs/BDAPP_FINAL_RUN_GUIDE_20261210.md) covers the five original ZIPs and exact dependencies. The [12 December full replay](reports/source_archive_replay_20261212.md) records five source archives, 18 streams and 22 journals for the tested Linux scenario.

## Defense and repository guide

| Find | Open |
| --- | --- |
| Academic defense | [Submission and rehearsal guide](docs/BDAPP_SUBMISSION_GUIDE.md) · [Pinned RC4](docs/BDAPP_RC4_SUBMISSION_INDEX_20261212.md) · [Guided demo](product/DEFENSE_DEMO.md) · [Frozen research Q&A](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/blob/255e71f1c5a6f496adb387e33d8495c25c266bb7/docs/BDAPP_DEFENSE_RESEARCH_ADDENDUM_20261212.md) · [Technical viva practice](docs/BDAPP_DEFENSE_TECHNICAL_VIVA_20261212.md) · [Verified offline kit](reports/defense_extracted_kit_acceptance_20261212.md) |
| Research design and implementation | [Documentation index](docs/README.md) · [Master Plan](plans/00_master_plan.pdf) · [Task registry](plans/capability_registry.csv) · [Data and sources](data/README.md) · [Result contract](docs/COMPONENT_RESULT_API.md) · [Component runner](docs/COMPONENT_RUNNER.md) |
| Web application | [Run locally](product/README.md) · [Public demo](https://healthcar-telemetry.onrender.com/) · [Latest public verification](reports/defense_final_public_readiness_20261212.md) |
| Project history | [Archive index, branch inventory and artifacts](docs/archive/README.md) |

RC4, the Linux archive replay and the public Render deployment are separately versioned. Laboratory data, road telemetry and charging sessions remain separate evidence domains.

<div align="center">

<img src="docs/portfolio/hero.svg" alt="HealthCar — EV health monitoring and predictive maintenance, five components and ten studies" width="100%"/>

**Source-aware machine learning for electric vehicle health and reliability.**

[![Python](https://img.shields.io/badge/Python-3.11%20%7C%203.12-3776AB?style=flat-square&logo=python&logoColor=white)](requirements.txt)
[![scikit-learn](https://img.shields.io/badge/scikit--learn-ML-F7931E?style=flat-square&logo=scikitlearn&logoColor=white)](requirements.txt)
[![Research CI](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/actions/workflows/research-ci.yml/badge.svg?branch=main)](.github/workflows/research-ci.yml)
[![Demo](https://img.shields.io/badge/Render-Public%20demo-46E3B7?style=flat-square&logo=render&logoColor=black)](https://healthcar-iot-cockpit.onrender.com/v3/)
[![Scope](https://img.shields.io/badge/Scope-Research%20prototype-475569?style=flat-square)](docs/BDAPP_P0_SCIENTIFIC_ACCEPTANCE_20261211.md)

[**Live cockpit**](https://healthcar-iot-cockpit.onrender.com/v3/) · [**Run ML experiments**](https://healthcar-studio.onrender.com/ml) · [Research report](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/blob/255e71f1c5a6f496adb387e33d8495c25c266bb7/docs/BDAPP_FINAL_RESEARCH_REPORT_20261201.md) · [Presentation](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/blob/255e71f1c5a6f496adb387e33d8495c25c266bb7/docs/HealthCar_BDAPP_Defense_Final_20261211.pptx) · [Offline kit](reports/defense_extracted_kit_acceptance_20261212.md) · [Reproduce](docs/BDAPP_FINAL_RUN_GUIDE_20261210.md)

</div>

## Overview

HealthCar integrates component-specific EV research into a reproducible evidence system and an interactive web cockpit. Each component has two tracks: **A — health monitoring** and **B — predictive maintenance**. The project preserves source identity, compares candidates with simple baselines, and explicitly records uncertainty and missing measurements.

| Research scope | Engineering verification | Product |
| :---: | :---: | :---: |
| **5 domains · 10 A/B studies** | **5 original archives · 18 streams · 22 journals** | **Public cockpit · ML workspace** |
| [Component evidence](docs/BDAPP_FIVE_COMPONENT_DEFENSE_STATUS_20261212.md) | [Exact-checkout replay](reports/source_archive_replay_20261212.md) | [Earlier RC4 public verification](reports/defense_final_public_readiness_20261212.md) |

## Explore HealthCar

[![Open HealthCar](https://img.shields.io/badge/OPEN%20LIVE%20COCKPIT-0F766E?style=for-the-badge&logo=render&logoColor=white)](https://healthcar-iot-cockpit.onrender.com/v3/)
[![Run ML experiments](https://img.shields.io/badge/RUN%20ML%20EXPERIMENTS-334155?style=for-the-badge&logo=python&logoColor=white)](https://healthcar-studio.onrender.com/ml)

| Public experience | Explore |
| --- | --- |
| Unified HealthCar 3.0 cockpit | [Vehicle overview](https://healthcar-iot-cockpit.onrender.com/v3/) · [Digital twin](https://healthcar-iot-cockpit.onrender.com/v3/#twin) |
| Driver & advisory workflow | [Driver mode](https://healthcar-iot-cockpit.onrender.com/v3/drive/) · [AI assistant](https://healthcar-iot-cockpit.onrender.com/v3/#assistant) |
| Trained-model experiments | [ML workspace](https://healthcar-studio.onrender.com/ml) · [Battery inference and baseline](https://healthcar-studio.onrender.com/driver) |
| Research evidence | [Model registry](https://healthcar-studio.onrender.com/models) · [Research library](https://healthcar-iot-cockpit.onrender.com/v3/#research) |

No registration or installation is required. Free hosting may need to wake up. The cockpit uses explicitly synthetic telemetry; trained-model experiments use compatible historical inputs where available. Archived-only studies are not presented as live model inference.

**One HealthCar ecosystem, two academic repositories:**

- **HealthCar — EV predictive maintenance (this repository):** BDAPP research, datasets, ten A/B studies, scientific evaluation and inference workspace.
- [HealthCar-IOT](https://github.com/sayenooo/HealthCar-IOT): IoT ingestion, agentic advisory workflows, original cockpit and recorded MQTT demonstration.

The hosted research workspace is deployed from [release/healthcar-studio-20261212](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/tree/release/healthcar-studio-20261212). The original cockpit is hosted separately from the IoT repository. The frozen academic RC4 offline dashboard below remains a separate verified evidence viewer, not a screenshot of the hosted cockpit.

<img src="docs/portfolio/desktop-overview.png" alt="Actual RC4 offline research dashboard screenshot" width="100%"/>

<table>
<tr><td width="50%"><b>Thermal analytics</b><br/><img src="docs/portfolio/thermal-analytics.png" alt="Actual thermal analytics screen"/></td><td width="50%"><b>Source-aware event history</b><br/><img src="docs/portfolio/notification-center.png" alt="Actual notification center screen"/></td></tr>
</table>

*Actual Chromium screenshots of the extracted RC4 offline viewer, not mockups or live vehicle telemetry. [Screenshot provenance](docs/portfolio/README.md).*

[Current public BDAPP walkthrough](product/DEFENSE_DEMO.md) · [Verified screenshot gallery and offline kit](reports/defense_extracted_kit_acceptance_20261212.md)

## Architecture

<img src="docs/portfolio/architecture.svg" alt="HealthCar architecture: five source archives, adapters, causal features and models, result contract and journals; separate public telemetry analysis workflow" width="100%"/>

[Result contract](docs/COMPONENT_RESULT_API.md) · [Component runner](docs/COMPONENT_RUNNER.md) · [Data provenance](data/README.md)

## ML models & research results

All ten studies were conducted. Negative results remain visible: a trained model is not automatically promoted when a baseline wins or a scientific criterion is missed.

| Domain | A · Health monitoring | B · Predictive maintenance |
| --- | --- | --- |
| [Battery](components/battery/README.md) | BMW voltage modeling; v14 recall **62.50–66.67%**, below 70% | NASA lab SOH forecasting; separate four-VIN INL capacity study |
| [Motor](components/motor/README.md) | Paderborn held-out vibration macro-F1 **0.748** | Persistence retained for +300 s PRONOSTIA forecast |
| [Inverter](components/inverter/README.md) | Lab IGBT Vce MAE gain **~1.9%**, below 5% | Persistence selected for future Vce on lab bench |
| [Thermal](components/thermal/README.md) | Coolant monitoring on four CUPRA Born EVs | MAE reduction **17.2–34.1%** at 30–120 s; threshold-event validation open |
| [Charging](components/charging/README.md) | Short-horizon current MAE gain **1.54%** in controlled trials | Session-start Brier **0.08010 vs 0.09096**; independent measured-prefix acceptance open |

<table>
<tr><td width="50%"><b>Battery · NASA capacity forecasting</b><br/><img src="docs/figures/bdapp_nasa_mae.svg" alt="NASA forecast MAE comparison"/></td><td width="50%"><b>Thermal · forecast error by horizon</b><br/><img src="docs/figures/bdapp_thermal_mae.svg" alt="Thermal forecast MAE comparison"/></td></tr>
</table>

[Detailed metrics and limitations](docs/BDAPP_FIVE_COMPONENT_DEFENSE_STATUS_20261212.md) · [Motor source follow-up](docs/BDAPP_MOTOR_SOURCE_FOLLOWUP.md) · [Scientific gates](docs/BDAPP_P0_SCIENTIFIC_ACCEPTANCE_20261211.md) · [Retained evidence snapshot](reports/current_evidence_snapshot_20261211.json)

## Engineering & reproducibility

- Source-specific adapters preserve units, timestamps, availability and provenance.
- Group/time-based evaluation, distinct calibration roles and baseline comparisons.
- Reproducible archive replay, isolated event journals and explicit unavailable states.
- Python research suite: **1,399 tests passed** on the final #325 candidate; [verification history](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/pull/325).
- Earlier release browser verification and extracted offline RC4 kit; the new public Cockpit and linked workspace are separately deployed. Physical-EV validation remains open.

### Run locally

Use Python 3.12. From the repository root:

```bash
cd product
python -c "from wsgiref.simple_server import make_server; from app import application; make_server('127.0.0.1', 8000, application).serve_forever()"
```

Open [localhost:8000/cockpit](http://127.0.0.1:8000/cockpit) and choose Guided demo. [Product guide](product/README.md).

### Verify research

From the repository root in a Python 3.11 virtual environment:

```bash
python -m pip install -r requirements.txt
python scripts/run_iteration19_release_audit.py
python -m pytest -q
```

Exact source ZIPs and dependencies are described in the [full replay guide](docs/BDAPP_FINAL_RUN_GUIDE_20261210.md). The [12 December exact-checkout replay](reports/source_archive_replay_20261212.md) is revision-specific, not a new physical test.

## Repository map

```text
components/   Battery · Motor · Inverter · Thermal · Charging
src/          Research pipeline and shared contracts
product/      Web cockpit, API and local tooling
data/         Source access and provenance
notebooks/    Exploratory research
reports/      Experimental evidence and verification receipts
docs/         Methodology, submission and engineering guides
plans/        Master plan, five subplans and task registry
scripts/      Reproduction and audit tools
tests/        Automated research checks
```

## Documentation & academic submission

| Start here | Resources |
| --- | --- |
| Academic defense | [Submission guide](docs/BDAPP_SUBMISSION_GUIDE.md) · [Pinned RC4](docs/BDAPP_RC4_SUBMISSION_INDEX_20261212.md) · [Frozen research Q&A](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/blob/255e71f1c5a6f496adb387e33d8495c25c266bb7/docs/BDAPP_DEFENSE_RESEARCH_ADDENDUM_20261212.md) · [Technical viva practice](docs/BDAPP_DEFENSE_TECHNICAL_VIVA_20261212.md) |
| Research design | [Documentation index](docs/README.md) · [Master plan](plans/00_master_plan.pdf) · [Task registry](plans/capability_registry.csv) |
| Evidence | [Current readiness](docs/BDAPP_FINAL_READINESS_SNAPSHOT_20261212.md) · [Evidence index](reports/README.md) · [Open scientific work](docs/BDAPP_P0_P3_STATUS_20261211.md) |
| Application & history | [Earlier RC4 public verification](reports/defense_final_public_readiness_20261212.md) · [Verified offline kit](reports/defense_extracted_kit_acceptance_20261212.md) · [Archive index](docs/archive/README.md) |

> **Research scope:** HealthCar is not a certified vehicle diagnostic system. Laboratory data, road telemetry and charging sessions remain separate evidence domains. Full G5/G6, independent physical-EV and production acceptance remain open. The academic RC4, research replay and public deployment are separately versioned.


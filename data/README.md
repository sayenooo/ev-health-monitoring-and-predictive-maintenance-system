# HealthCar data and replay inputs

## Choose the data for your task

| Task | Input available |
| --- | --- |
| Explore saved results | The [bundled replay examples](../examples/research_replay) contain 15 representative archived rows across 10 separate streams. Use the [offline dashboard](../demo/bdapp/index.html) or the [web workspace](../product/README.md). |
| Check historical Battery results | Git includes the [NASA capacity table](processed/nasa_capacity.csv) derived from a secondary extraction of four laboratory cells, and eight quantized BMW trip files under [derived](derived). [Historical provenance](README_data.md) describes their sources and limitations. |
| Reproduce the full five-component replay | Obtain the five exact original research ZIPs through the approved source and match the names and SHA-256 values in the [package registry](../components/research_packages.json). Use the [run guide](../docs/BDAPP_FINAL_RUN_GUIDE_20261210.md) with a fresh output directory outside the repository. |
| Run tests or try the web app | Use the [research test instructions](../README.md#verify-the-repository) or the [web quickstart](../product/README.md). Synthetic fixtures and public demonstration inputs are labeled. |

The original research ZIPs, raw platform telemetry and private model bundles stay outside Git. The package registry is the source of truth for replay input identity. A matching archive hash establishes input identity for the replay. Independent field acceptance has separate criteria.

## Source evidence by component

| Component | Research input domains | Primary evidence and open scope |
| --- | --- | --- |
| Battery | BMW road monitoring, NASA/CALCE laboratory capacity and separate INL reference capacity | [Battery report](../components/battery/README.md) · [Capacity extraction audit](../reports/battery_primary_capacity_audit_20261211/README.md). Independent dated faults and EV-pack transfer remain open. |
| Motor | Paderborn and PRONOSTIA bearing experiments | [Motor report](../components/motor/README.md) · [External source follow-up](../docs/BDAPP_MOTOR_SOURCE_FOLLOWUP.md). Independent traction motors and degradation endpoints remain open. |
| Inverter | Laboratory IGBT measurements | [Inverter report](../components/inverter/README.md). Longitudinal whole-vehicle inverter data remain open. |
| Thermal | Temperature histories from four CUPRA Born vehicles | [Thermal report](../components/thermal/README.md). Validated thresholds, crossing events and actuator fault outcomes remain open. |
| Charging | Controlled current trials and charging-session termination records | [Charging report](../components/charging/README.md) · [External-network screen](../docs/BDAPP_CHARGING_EXTERNAL_COHORT_SCREEN_20261211.md). Compatible measured session prefixes and independent-network validation remain open. |

[Primary-source preparation matrix](../docs/BDAPP_PRIMARY_SOURCE_AUDIT_MATRIX_20261211.md) · [12 December exact-checkout replay](../reports/source_archive_replay_20261212.md)

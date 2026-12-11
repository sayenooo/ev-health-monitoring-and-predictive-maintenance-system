# Motor / Inverter external source screening — 11 December 2026

Metadata screening, not independent EV validation. Existing Motor A/B and Inverter A/B targets and acceptance flags are unchanged. No new model selection or scores.

| Candidate | Primary source evidence | Decision |
|---|---|---|
| Smart ECU, Kim et al., CIKM 2025 | [GIST publication](https://scholar.gist.ac.kr/handle/local/32421), DOI 10.1145/3746252.3761522. Real vibration data across seven EV models and more than 19 drivetrains. Repository record has no associated files. | REQUEST_ACCESS; highest priority for separate Motor A external transfer. Request physical drivetrain/vehicle IDs, measurement-run IDs, raw waveform, calibration, sensor mounting, speed/load context, fault adjudication, usage rights and disjointness. No public dataset verified; not longitudinal Motor B evidence. |
| AI-Hub dataset 71347, 2022 | [Publisher catalog](https://aihub.or.kr/aihubdata/data/view.do?aihubDataSe=data&dataSetSn=71347), [terms](https://aihub.or.kr/intrcn/guid/usagepolicy.do). 550800 motor/reducer STFT PNG images, three model families IONIQ/KONA/NIRO, Current_U, Vib_Motor, Vib_TM; NORMAL/ECC10/ECC20/DEMAG/REDUC. Example metadata measure_id, measure_date, car_model, temperature and speed; no physical unit ID demonstrated. Download requires approval. | REQUEST_ACCESS; image-level data not compatible with original waveform statistics. Separate image protocol only after measurement-run grouping, physical object IDs, source processing and label origin established; request raw waveforms. Do not count images as independent EVs. |
| Bacha inverter-driven PMSM, 2024 v1 | [Zenodo 13974503](https://zenodo.org/records/13974503), [collector repository](https://github.com/bachaabdelkabir/PMSM-inverter-fault-diagnosis), CC BY 4.0. 10892 samples, 9 conditions, 10 Hz; bench MOSFET inverter and converted alternator, injected faults. | LAB_BRIDGE only; original archive metadata/bytes may be inspected. Different physical target, not longitudinal EV inverter data, and no direct NASA Vce model transfer. |
| Perez-Farre et al., Si IGBT aging | [Scientific Data, 9 Dec 2026](https://www.nature.com/articles/s41597-026-09034-w), [CORA V1](https://doi.org/10.34810/data3204). Physical module accelerated aging to failure, electrical and direct junction-temperature measurements; direct repository access not confirmed in browser. | PRIORITY LAB_LONGITUDINAL candidate; obtain publisher files and license, module IDs, time/cycle index and endpoint, compare Vce/current/temperature protocol. Not whole automotive inverter field evidence. |
| Okilly et al., Koreatech/KEPCO | [Electronics 2026](https://doi.org/10.3390/electronics15081678), two-level SVPWM inverter power-cycling test platform, module Vce and thermal trajectories, multiple modules. Data availability directs questions to corresponding author. | REQUEST_ACCESS for independent inverter-level bench bridge. Request raw trajectories, measurement clocks, physical module and inverter IDs, load, stress and failure criteria. No automotive field validation. |
| TUM UDS | [Existing source](https://github.com/TUMFTM/electric-vehicle-uds-dataset): road EV operating conditions, already used in HealthCar. | CONTEXT_ONLY, no verified independent motor/inverter outcomes. |
| SiC digital twin / FMANet | [Zenodo 21969226](https://zenodo.org/records/21969226), explicitly simulation outputs. | SYNTHETIC_ONLY; not physical validation. |
| Battery current-based traction simulations | [Mendeley v1](https://doi.org/10.17632/vhb4xptmhw.1), MATLAB/Simulink generated. | SYNTHETIC_ONLY. |
| NEVData | [Scientific Reports](https://doi.org/10.1038/s41598-026-39957-8), assembled from online records. | NOT_ADMITTED until physical source IDs, original clocks, source-level outcome provenance and rights proven. |

## Admission gate

Separate Motor A (condition), Motor B (longitudinal indicator), Inverter A (monitoring) and Inverter B (future degradation). Require a stable physical-unit grouping, raw sensor/time provenance, suitable outcome definition and normal controls, licensing, non-overlap with disclosed research, predeclared split, frozen feature/threshold/calibration, and independent evaluation. A whole drive test rig is not a production EV inverter; a module failure is not a vehicle failure. No random image/window split. Do not substitute an incompatible task or retroactively select favorable labels.

## Access requests to prepare

- Smart ECU corresponding research group: request deidentified recordings and fault/repair inspection metadata, or an author-run frozen-score evaluation if raw data cannot be shared.
- AI-Hub: dataset 71347 download approval and clarifying request for measurement-run and physical-unit grouping and waveform availability. No access credentials to be committed.
- Koreatech/KEPCO: module trajectories and inverter setup measurements, independent module identifiers and endpoint criteria.
- OEM/fleet partner: whole traction inverter longitudinal traces with hardware/firmware identity, timestamps, operating context, sensor units and documented dated service outcomes, not only injected switch failures.

No emails sent or access approvals obtained in this increment. Preserve candidate data outside GitHub and publish aggregate receipts only. Full Motor and Inverter scientific acceptance remains OPEN.

## Executed acquisition and outreach update

[Acquisition receipt](../reports/external_drive_source_screen_20261211/acquisition_receipt.json) · [Hosted run 48718137142](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/actions/runs/48718137142). Zenodo bench archive: publisher MD5 and size matched, SHA-256 recorded, 55 file members and CRC checks passed. CORA API returned version 1.1, CC BY 4.0, six unrestricted file records including DUT1/2/3 MAT (300,891,796 bytes total including auxiliary files). Publisher metadata verified; CORA payload not yet downloaded in that run.

On 11 December three academic access inquiries were sent with student authorization to the Smart ECU research team, AI-Hub and the KOREATECH research group. Sending was confirmed by the mail service, not delivery or response. No correspondence, personal identifiers, email tracking IDs or private data published here. Data approval and independent admission remain open.

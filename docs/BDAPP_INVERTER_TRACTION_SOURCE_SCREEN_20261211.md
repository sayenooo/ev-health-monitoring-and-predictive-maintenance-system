# P0.6 — longitudinal whole-traction-inverter source screening

## New candidate: PE-TSFM

[Liao et al., arXiv:2610.18138](https://arxiv.org/abs/2610.18138), submitted 13 October 2026, describes a 5 kW traction converter bench with 10 kHz measurements: modulation, DC voltage, heatsink and NTC temperatures, phase currents and line voltages. Modules aged at four discrete levels by power cycling and installed on the bench; the report describes more than 143 million timestamps, only 2.56 million annotated. The related IEEE paper [10.1109/TIE.2026.3679761](https://doi.org/10.1109/TIE.2026.3679761) has a different author list and reports 141 million unlabeled timestamps. Do not count the related descriptions as independent cohorts without owner confirmation.

Actual GitHub tree inspection of [XinyuanLiao/PE-TSFM at 98d381c01928a46a0e81f5971399844381efdc10](https://github.com/XinyuanLiao/PE-TSFM/tree/98d381c01928a46a0e81f5971399844381efdc10), nontruncated recursive response: seven blobs (LICENSE, README, image, two Python scripts, two notebooks), no data payload. Fine-tuning notebook imports load and references ../PCT/train and ../PCT/test, not present in the tree. Code availability does not establish dataset access or data licensing. No notebook executed or measurements downloaded. Request access and independently verify physical inverter/module grouping, measured feature provenance, pre/post aging clocks, raw longitudinal sequences, operational mission profile, endpoints and use rights. Bench classification at staged module ages is not longitudinal deterioration of an entire in-service EV inverter. No frozen NASA Vce forecasting model transfer without exact comparable measurements and causal time horizon.

## Other candidates

- CORA [10.34810/DATA3204](https://doi.org/10.34810/DATA3204): three physical Si IGBT modules aged to failure; separate original raw audit [PR 170](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/pull/170). Laboratory module-level longitudinal evidence only. Not whole EV.
- Bacha [Zenodo 14482932](https://zenodo.org/records/14482932), related release of already screened 13974503. Fault-injection bench; not natural longitudinal vehicle failure. Do not treat versions as independent.
- [Zenodo 20484338](https://zenodo.org/records/20484338): HIL grid-converter simulation, not experimental automotive hardware or measured aging.
- [Zenodo 21969226](https://zenodo.org/records/21969226): MATLAB/Simscape digital twin; simulation only.
- [NEV diagnosis study](https://doi.org/10.1038/s41598-025-29667-y) discusses Kaggle data; primary acquisition and physical IDs not established. No admission based on category labels alone.
- Existing KOREATECH/KEPCO raw trajectory inquiry previously sent. No duplicate request.

P0.6 OPEN. No public original dataset with longitudinal full automotive inverter identity, compatible measured variables, chronology and dated service/end-of-life outcomes verified in this screen. No external model scores or production promotion. Contact for new lead must be verified before outreach. QAS5 and Lenze acquisition still running at inspection.

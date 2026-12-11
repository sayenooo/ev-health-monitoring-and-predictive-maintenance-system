# P0.1 supplementary source screen — 12 December 2026

Decision: no independent cohort admission. Primary metadata reviewed; no raw acquisition or model scoring.

## Changan 300-EV dataset — conditional owner inquiry

[Liu et al., Nature Communications, 29 January 2025](https://doi.org/10.1038/s41467-025-56485-7) and [publisher laboratory dataset description](https://ivstskl.changan.com.cn/?p=2697) describe real fleet telemetry from 300 EVs, sampled every 10 s, approximately 850 million frames and 72 GB compressed. The source describes academic research use and CC BY-NC-SA 4.0. Actual data access, raw bytes and applicable permission not independently verified; full and sample request pages were indexed but direct browser retrieval failed. The study concerns SOH, not a dated fault-outcome cohort.

| Frozen input | Published field candidate |
|---|---|
| timestamp | terminaltime |
| volt | totalvoltage (encoding and semantics require verification) |
| current | totalcurrent |
| soc | soc |
| max_single_volt | maxvoltagebattery |
| min_single_volt | minvoltagebattery |
| max_temp | maxtemperaturevalue |
| min_temp | mintemperaturevalue |

Eight nominal field correspondences do not establish compatible units, sensor provenance, causal clocks or feature extraction. No explicit outcome/repair date or adjudicated control follow-up in the inspected field description. Physical pack/vehicle nonoverlap not established. No inference or normal-label assignment based on silence. The [sample request](https://ivstskl.changan.com.cn/?p=2799) and [full request](https://ivstskl.changan.com.cn/?p=3152) are access leads, not downloaded data. An academic inquiry to the author identified in [PubMed 39880811](https://pubmed.ncbi.nlm.nih.gov/39880811/) has been prepared as an unsent draft requesting aggregate adjudicated outcomes, identity, permission and blinded evaluation feasibility. Do not download 72 GB before confirming outcome suitability.

## Other screened leads

- [CH-BatteryGen v1](https://github.com/CH-BatteryGen/dataset-warehouse): release explicitly uses AI generation from real operating data. The reported 1000-vehicle benchmark cannot be counted as independent adjudicated physical fault cases. Auxiliary simulation only; not acquired.
- [Betterwhy field diagnostics study](https://www.sciencedirect.com/science/article/pii/S2352152X26036698): indexed article states proprietary telemetry under restricted access; no public acquisition or confirmed dated fault outcomes. Conditional collaboration lead only.
- [Cross-manufacturer diagnosis, Scientific Reports](https://doi.org/10.1038/s41598-026-83391-9): indexed abstract suggests cross-corpus testing and limited pretraining gains; full text unavailable in browser. Source cohort identity and independence not verified; do not treat publication as new data.

P0.1 PARTIAL, P0.2 NOT_ACCEPTED. Original frozen decision rules unchanged. No raw data or correspondence published. No RC4 change.

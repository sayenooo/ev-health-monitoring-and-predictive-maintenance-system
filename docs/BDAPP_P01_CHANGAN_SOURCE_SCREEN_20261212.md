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

## Follow-up: distinguish publications from new physical cohorts

- Yang et al., [Nature Communications, DOI 10.1038/s41467-025-67703-7](https://doi.org/10.1038/s41467-025-67703-7), reports 10,154 EVs, 21,175 charging sequences and 1,547,432 sampling points at 30 stations. The article's data-availability statement and [Mendeley v3](https://doi.org/10.17632/c7gg94tmvz.3) identify the already audited Autosun release; not a new corpus. The published schema supplies station voltage/current/SOC and connector temperatures, not cell-voltage or pack-temperature extrema. Binary labels mix engineer-reported faults and station temperature-triggered disconnections, without separate diagnosis date or control follow-up in the documented schema.
- [Existing acquisition receipt](../reports/autosun_v3_acquisition_20261211.json) verifies both workbook hashes against publisher SHA-256, byte lengths and ZIP CRC. [Full workbook audit](../reports/autosun_prefix_feasibility_20261211.json) counts 1,556,000 rows and 31,449 transactions (5,680 positive-coded, 25,769 negative-coded); these are transactions, not distinct physical vehicles. Article counts refer to the longer-duration subset. Raw payload not retained; no fresh download or model fit. The owner codes are not proven physical stations. Do not combine the article count with the full workbook count, identify positive sessions as independently adjudicated faults, or use this source as independent Battery A evidence. Existing P0.8/P0.9 auxiliary dispositions unchanged.
- [Xiong, Mendeley v2, 23 February 2026](https://doi.org/10.17632/b9tryr388p.2) describes a GPT-WOCSVM code/model release; the public description does not establish an independently labeled physical-vehicle cohort. No files downloaded.
- [Sudarshan et al., Scientific Reports, 10 December 2026](https://doi.org/10.1038/s41598-026-83391-9) reports target groups of 100 (9 faulty) and 49 (16 faulty). These counts match exposed NC2023 brand3 and brand2 counts in the project's v14 results, but counts alone are not identity evidence. Existing [Purdue supplement mapping](../reports/p01_purdue_supplement_mapping_20261212.json) must be respected; no new cohort claimed on the basis of the abstract. Direct full-text retrieval unavailable.

No new physical cohort admitted. Changan inquiry remains an unsent draft. Autosun charging-session inquiry also exists as a draft, so no duplicate created. Do not interpret contact preparation as permission or data access.

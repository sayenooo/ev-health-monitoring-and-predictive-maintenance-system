# P0.1 supplementary fleet source screen — 11 December 2026

Decision: **NO_ADMISSION / PARTIAL**. Two additional 2026 publications reviewed at article or article-index and author-code level. No raw data download, scoring, model fitting or independent field acceptance.

## Nature Energy: cell-to-cell inconsistency and degradation

Source: [paper, DOI 10.1038/s41560-026-02131-5](https://doi.org/10.1038/s41560-026-02131-5), [author code](https://github.com/Rico-dicp/Ev-battery-cell-to-cell-inconsistency/tree/dc1dd9226d2c01450b1afb1c8a378b7eb293c291). The indexed article reports 116 passenger EVs and 17 buses, 587.5 million rows; full article access was unavailable in the research browser. These are publisher-reported quantities, not locally counted vehicles.

Read at exact author commit `dc1dd9226d2c01450b1afb1c8a378b7eb293c291`: README.md, DATA_LINK.txt, Licence.txt, code/config.py, code/01_data_preprocessing.py and code/02_extract_research_subjects.py. The data link points to external OneDrive; browser access failed here. The README lists 40 NMC and 20 LFP Parquet parts (60 files expected; not verified). The inspected configuration maps only two NMC passenger-vehicle aliases (20 files each), both with 95 cells; these are code mappings, not verified physical objects or the full published cohort. No archive bytes, row counts, checksums or acquisition permissions verified. MIT text applies to software; no data-specific reuse permission established.

The preprocessing requires Timestamp, VehicleStatus, ChargingStatus, Speed, Mileage, TotalVoltage, TotalCurrent, SOC, cell voltage extrema and indices, temperature extrema and indices, and full cell voltage/temperature arrays. VIN is optional and sensitive columns are dropped. No dated adjudicated outcome is required by that preprocessing contract. The charging-subject code selects sessions for capacity-related analysis. Do not interpret the article's mention of fault alarms as confirmed subsequent faults, normal controls or pre-onset labels.

Potential next step: obtain authorized raw package and manifest, inspect actual schemas and per-vehicle linkage, timestamp semantics, current/voltage/temperature units and missingness, then separately seek adjudicated dated failure/repair outcomes and overlap clearance against development cohorts. Without that evidence no frozen Battery A scoring. Possible separately specified Battery B proxy study, not independent capacity ground truth by default.

## HAC-DBAT

[Wang and Fan, Batteries 2026, DOI 10.3390/batteries12110441](https://doi.org/10.3390/batteries12110441), published 22 October 2026. Methods and data-availability sections inspected. Authors report 88 distinct vehicle/pack records and a 50-record test split with seven provider-labeled fault records; underlying telemetry is confidential. Provider labels are not independently confirmed thermal-runaway events, and independent event-onset timestamps are absent. No verified overlap clearance with HealthCar development data. Do not count these records as newly acquired or infer prediction lead time from the paper's detection metrics. No access request sent by this screen.

## Admission rules unchanged

Require authorized raw inputs, physical independence, pre-outcome feature timing, confirmed dated fault and control outcomes, frozen compatible feature mapping, and independent scoring without threshold retuning. The existing v14 recall 63.33/62.50/66.67% remains below 70%. No aggregate counts pooled across candidate cohorts, no model promotion, no new G5/G6 acceptance.

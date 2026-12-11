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

## Follow-up: published subset versus article fleet

The [independent field-data catalog](https://astrolabe-analytics.github.io/public-battery-field-data/dashboard/#zhou2026) documents a manual OneDrive download of approximately 2.2 GB and reports three released vehicle identifiers, not the full 133-vehicle article cohort. At pinned catalog revision `0c17dfc1526c1cc8832127b17b0a60ac4cc41f2a`, inspected [schema ](https://github.com/Astrolabe-Analytics/public-battery-field-data/blob/0c17dfc1526c1cc8832127b17b0a60ac4cc41f2a/fielddata/loaders/zhou2026_SCHEMA.md), [partition index](https://github.com/Astrolabe-Analytics/public-battery-field-data/blob/0c17dfc1526c1cc8832127b17b0a60ac4cc41f2a/fielddata/loaders/zhou2026_partitions.csv), [facts](https://github.com/Astrolabe-Analytics/public-battery-field-data/blob/0c17dfc1526c1cc8832127b17b0a60ac4cc41f2a/reports/facts/zhou2026.json) and [raw-audit aggregate output](https://github.com/Astrolabe-Analytics/public-battery-field-data/blob/0c17dfc1526c1cc8832127b17b0a60ac4cc41f2a/scripts/checks/source_audit/li2026_xie_schaeffer_zhou2026/out/zhou2026_audit_checks.txt). Recomputed counts from the 60 index records (60 unique paths):

| Released alias | Parts | Indexed rows | Calendar extent (timezone unverified) |
|---|---:|---:|---|
| vehicle45 | 20 | 6,103,094 | 2019-05-09 to 2022-04-04 |
| vehicle69 | 20 | 5,015,309 | 2019-05-09 to 2022-04-04 |
| LFP01 | 20 | 5,118,176 | 2019-05-05 to 2023-12-12 |
| Total | 60 | 16,236,579 | Not independent observations |

The catalog attributes the first two aliases to NMC passenger cars, the third to an LFP bus. It reports no explicit fault onset field, undocumented sentinel semantics (including bus temperature 255), and cell replacements in service. Partitions overlap in calendar extent, so partition number is not a chronological holdout. These are third-party audit findings and a recomputation of its metadata, not a HealthCar raw-data replay. The raw OneDrive link is still inaccessible from the research browser; no data-specific license is established, and no raw samples or derived values were copied into HealthCar. The catalog identifies manual browser download as its supported acquisition method. Do not count the 133 article vehicles as released, infer faults from temperature sentinels, or treat cell positions as permanent identities. Battery A remains NO_ADMISSION; even if all 60 parts are acquired, dated outcomes, independent identity and permission remain separate requirements. Battery B proxy-only exploratory feasibility remains conditional.

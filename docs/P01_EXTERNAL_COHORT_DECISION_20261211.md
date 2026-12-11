# P0.1 — source disposition and external evidence required (11 December 2026)

**PARTIAL / external evidence required.** This is a consolidation of executed source audits, not an admission of any independent passenger-EV cohort.

| Source | Verified project evidence | Remaining scientific blocker | Decision |
|---|---|---|---|
| Cao, Zenodo 10656500 | [514 folders](../reports/p01_cao_remote_inventory_20261211.json), [473 exact labels, 61 fault-coded](../reports/p01_cao_label_coverage_20261211.json), [six figure workbooks acquired](../reports/p01_cao_fault_case_source_20261211.json), [48-sheet bounded scan](../reports/p01_cao_fault_case_schema_20261211.json) | Physical cross-release identity, dated event linkage, original measured clock and channel semantics, full compatible telemetry not acquired. Paper describes engineer teardown adjudication but released binary sheets do not prove individual event times. | Primary candidate; request custodian evidence. |
| TUM 2025, DOI 10.14459/2024mp1765567 | [305568300-byte archive, 29/29 SHA-512 members, one documented defective VW ID.3 with 69408 rows](../reports/p01_tum_field_defect_acquisition_20261211.json) | One known positive; controls not adjudicated, repair confirmation time and independent cohort unknown. | Case study only; request additional cases and independent confirmation. |
| Li v3, Zenodo 23980122 | [Original archive verified](../reports/p01_li_v3_acquisition_20261211.json), [all 6814 paired CSV members checked](../reports/p01_li_v3_schema_20261211.json), 3407 voltage snapshots, 2896 nonzero cell-snapshot labels | No physical IDs, timestamp, current, temperature or SOC in released CSVs. 99 EVs refers to withheld dataset, not 3407 independent EVs. | Voltage-only auxiliary; request restricted original BMS subset. |
| Xie/CALCE/RWTH | [Acquisition receipts](../reports/p01_alternative_source_acquisition_20261211.json), [laboratory archive inspection](../reports/p01_lab_source_inspection_20261211.json) | Swap packs or laboratory cells/controlled faults, not independent passenger-EV fleet. | Separate auxiliary studies only. |
| EVBattery | [Targeted overlap recheck](../reports/evbattery_targeted_recheck_20261211/README.md) | Known overlap dataset3; 14 suspect dataset1 pairs, no verified physical nonoverlap, dates or compatible voltage contract. | Blocked. No additional model sweeps. |

Do not count folders, snapshots, cells, or recording windows as independent EVs. Source acquisition receipts refer to temporary runner downloads and audits; they are not permanent raw dataset retention.

## Evidence that can change this decision

1. New data-owner permission or independently documented public source with physical EV and pack identities, cross-cohort non-overlap and adjudicated outcome records.
2. Actual access to chronological compatible BMS measurements with documented provenance and dated outcome/control follow-up; do not reconstruct missing channels as if measured.
3. Independent review using [data-owner attestation template](P01_DATA_OWNER_ATTESTATION_TEMPLATE.md). A completed attestation must be supported by source evidence, not just a filled claim sheet.
4. Only after admission, freeze the evaluator and report the original scientific acceptance thresholds under the declared protocol. No scoring in this increment.

Outreach: author and industry requests already sent; AVILOO automatic acknowledgement only at last mailbox inspection. Further TUM and Li corresponding-author inquiries prepared as drafts, not sent. Li paper https://doi.org/10.1016/j.ensm.2026.105638; author contact published by Fraunhofer https://www.digitale-energie.fraunhofer.de/de/ueber-uns/unser-team/weihan-li.html. No private correspondence included.

No repeated inventory run is necessary absent new evidence. No eligible independent cohort, no P0.1 PASS, no new model score.


## Additional source screening

- Zheng, Mendeley DOI 10.17632/r98g7g6k5t.1 (3 June 2026): maintenance records collected 2020–2023, discrete fault events and vehicle metadata. No original continuous BMS cohort established. Third-party analysis https://github.com/CuteDuct/vehicle-faults-analysis reports incompatible vehicle-ID formats across the event and fleet tables. Joining by model_id cannot establish same-vehicle outcomes; no cross-dataset join attempted. Not admitted.
- Scania CV AB / KTH, Ayman Osman Abubaker, 30 January 2025, https://kth.diva-portal.org/smash/record.jsf?pid=diva2:1950529: real battery-electric-vehicle signals and DTC-based prediction, not the previously used conventional SCANIA truck component dataset. Study reports dated DTC events with chassis/pack IDs, but explicitly treats DTC as a proxy outcome rather than root-cause confirmation. Original data access not established; heavy-vehicle domain requires separate acceptance scope and documented physical repair outcomes. Research collaboration route: https://www.scania.com/group/en/home/innovation/research/collaborations.html. No new request sent.
- Zhou et al. Nature Energy DOI 10.1038/s41560-026-02131-5: 116 cars and 17 buses; author README https://github.com/Rico-dicp/Ev-battery-cell-to-cell-inconsistency describes external links for 60 Parquet parts and analyses of cell inconsistency/aging. No individual adjudicated fault/service outcome established, source license and physical overlap unresolved. Not admitted; no raw acquisition attempted.
- Delaware dissertation https://udspace.udel.edu/items/54c70d5d-3dd7-439f-91c7-b90261d17d08 reports 380 cross-checked ISC cases among >10000 EVs. Previously contacted research group; no original data or substantive reply confirmed.

Current conversation attachments only include inverter and older GitHub artifact entries, not a newly identifiable battery cohort. Mailbox check returned AVILOO automatic acknowledgement only. TUM and Li drafts remain unsent. No new independent cohort or model score. P0.1 remains PARTIAL; prioritize owner permission and evidence instead of repeat inventories.


## Outreach status update — 11 December 2026

Both TUM and Li research inquiries are now confirmed SENT in Gmail. The TUM inquiry was already sent; no duplicate was transmitted. The Li inquiry was sent after explicit user authorization. Requests cover original pre-diagnosis BMS measurements, independent physical asset linkage and dated adjudicated outcomes, and lawful research access. Sending requests does not establish permission, data acquisition, or cohort admission. P0.1 remains PARTIAL.


## Additional on-request case cohort — Scientific Reports 2024

Kaleem et al., DOI 10.1038/s41598-024-82960-0 (30 Dec 2024), describes two real EVs (one normal, one fault case) observed between 31 July 2021 and 23 January 2023, with 96 cell voltage and 24 temperature sensors per pack, pack current/voltage and SOC. The paper explicitly makes data available from the corresponding author upon reasonable request. A draft inquiry to Heng Li (public academic address verified via PubMed PMID 39738324) requests lawful access, diagnostic evidence and dates, pre-diagnosis telemetry, and additional distinct fault/control vehicles. Draft only; no access or source identity confirmed. Two study EVs alone cannot support robust fleet-level acceptance. Mailbox inspection returned AVILOO acknowledgement only. P0.1 PARTIAL; no repeated acquisition or model scoring initiated.


## Attached archive scope check (11 December 2026)

Two available user-provided ZIP attachments were locally opened and CRC-tested, without loading serialized models. `github-actions-artifact-16490848216.zip` (SHA-256 e7c8a73f7f699868c3b7ba9b1d6e37f36f58c478887527f54b13ac1b445ab236) contains one `nasa-current-integration.json` report. Recalculation from its 636 unique cell/discharge rows across B0005/B0006/B0007/B0018 reproduced CellTwin-style MAE 1.1138270115698138e-6 Ah and 636/636 within 20 ppm; this is internal report arithmetic verification, not new raw-MAT or publisher ZIP attestation. The report itself has publisher_zip_verified=false and scientific_acceptance=false. `HealthCar_Inverter_Completed_Research_Package(2).zip` (SHA-256 5ce8d955989ac46a08ed3b327e4fbb63740da5de5a9176647bb3b35293787343) has 55 members under HealthCar_Inverter/, CRC PASS; not a passenger-EV battery fault cohort. Neither attachment changes P0.1 admission. Gmail: AVILOO automatic acknowledgement only; Heng Li inquiry remains a draft. No new run or model score. P0.1 PARTIAL / EXTERNAL DATA REQUIRED.


## Alok9303 user-supplied RUL repository

[Executed CSV and code review](P01_ALOK9303_RUL_SOURCE_REVIEW_20261211.md): 15064 rows, 14 inferred sequences, all RUL values equal last cycle index minus current cycle index. Matches published laboratory HNEI cell RUL summary characteristics; primary raw linkage not attested. No physical EV identities, dated faults or compatible BMS. Random row split and full-data feature selection/filtering do not meet frozen independent validation. NOT_ADMITTED, no model execution or raw redistribution.

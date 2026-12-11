# P0.1 — Public Battery Field Data v1.3 screening, 11 December 2026

A complete catalog-level screen, not a download or independent evaluation of all releases. [Curator repository](https://github.com/Astrolabe-Analytics/public-battery-field-data), v1.3.0 (24 Nov 2026); reviewed Table 3 faults blob `80528a102cf6229bb42f10c88ea56a4058268653`, totals blob `97233cc3fc48528a675a1044ef58d0cfdc743a9b`, and access table. Catalog totals 37 releases, 3287 battery systems, 957 faults in 840 systems do not imply independent passenger EVs or measured onset events. The curator reports that no released fault-label table contains a fault onset timestamp. Review actual original sources before admission.

| Release(s) | Count of releases | P0.1 disposition |
|---|---:|---|
| cao, evbattery, zhang2023 | 3 | Previously audited; Cao QAS priority but no physical cross-source non-overlap or dated faults verified; EVBattery suspects quarantined; NC2023 exposed. |
| li2026_evfault | 1 | 99 EVs in paper, 87 fault-bearing; original public processed record DOI 10.5281/zenodo.23980122; released snapshots have no physical grouping, clocks, full channels per curator. Block direct admission. |
| bilfinger2025 | 1 | New scoped case candidate: 12 passenger EVs, author reports second ID.3 defective cell limiting pack; not a dated fault cohort. [Article](https://doi.org/10.1038/s44406-025-00010-8), [data](https://mediatum.ub.tum.de/1765567). German test fleet context is promising but exact independence against previous TUM/BMW/NC2023 assets not established. Do not treat the other 11 as adjudicated normal controls. |
| shenzhen_charging | 1 | Station session labels mix faults and over-temperature shutdowns, no vehicle linkage, no onset. Already screened. |
| zhou2026, changan, beijing_ev, bilfinger2024, bilfinger2026, deng, ku_leuven_bev, stanford_ev, tongji_rest, tum_id3_2022, tumftm, ved | 12 | Passenger EV telemetry/aging/control/test data, no eligible adjudicated physical fault cohort established from catalog. Some prior exposure/overlap; cannot assume normal follow-up. |
| fei_bus | 1 | Bus dataset, not passenger EV cohort; zhou2026 includes buses but counted above. |
| giu_ebike, xie | 2 | Light mobility, separate physical research only. GIU one repaired parallel group, Xie swappable batteries and released cell labels, no onset. |
| aitio, schaeffer, brazil_star, cloverleaf, rwth-home, tsukuba | 6 | Stationary/distributed storage; Aitio operator repair labels on lead-acid, Schaeffer warranty returns; distinct domain. |
| cell_to_pack, li2026, m5bat-2023-04, m5bat-pbacid, pnnl_epri, ppl, rise_conbat | 7 | Grid/pack experimental storage or laboratory-emulated faults; not passenger EV cohort. |
| flashbattery-agv, rwth-android, birds_cubesat | 3 | Industrial, consumer, space; incompatible physical population. |
| Total | 37 | No catalog record directly satisfies all frozen P0.1 admission requirements. |

## Acquisition attempt

The publisher web pages for the TUM data share and Li Zenodo record were inaccessible in the current browser retrieval. A bounded hosted probe will attempt public publisher endpoints without bypassing login, read only public metadata and, if the TUM public share delivers a ZIP, verify its structure and record its digest and aggregate file count. No labels or telemetry values scored, no physical identifiers published. For TUM, a single author-reported defect may support a separate descriptive case study, not population-level acceptance. No changes to prior model gates. Continue owner requests in issue #175.

## Executed public acquisition and deeper audit

[Run 48722330695](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/actions/runs/48722330695) SUCCESS; [actual receipt](../reports/public_battery_source_probe_20261211/receipt.json). Li public Zenodo metadata confirms CC BY 4.0, RAR 20,779,637 bytes and MD5; no payload read in this run. TUM anonymous public share delivered 305,568,300-byte ZIP, own SHA-256 pinned, 30 files including 21 Feather, one defect-named recording and a publisher SHA-512 manifest. Next hosted audit verifies full TUM member SHA-512 coverage and Feather schemas/counts; Li publisher MD5 and RAR header inventory without accessing labels. Published curator notes explicitly identify cross-release TUM overlaps (5 Cupra shared with Bilfinger 2026 and two vehicles with Bilfinger 2024); defective second ID.3 is a separate author-reported case, not proven independent against all HealthCar exposure. Li published processed data omit vehicle IDs, clocks, current and temperature; headers alone cannot clear this gate. No cohort admitted.

## Payload audit and strict container mismatch

[Run 48722647232](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/actions/runs/48722647232) exited with failure: Li RAR matched publisher size and MD5, own SHA-256 recorded, 6,842 members and 3,407 paired data/label CSV indices (0–3406). No label contents accessed; no physical grouping established. TUM re-download failed the exact prior ZIP identity gate. [Actual negative/positive receipt](../reports/public_battery_source_probe_20261211/payload_audit_receipt.json). A public-share generated ZIP may vary in container metadata, but this is not yet an established cause. The recheck preserves prior outer hash mismatch as a separate field, checks the included publisher SHA-512 manifest against all members, and records the new archive and manifest hashes. Internal manifest consistency alone is not independent cross-download byte parity. No silent pass of the earlier strict check. No cohort admitted.

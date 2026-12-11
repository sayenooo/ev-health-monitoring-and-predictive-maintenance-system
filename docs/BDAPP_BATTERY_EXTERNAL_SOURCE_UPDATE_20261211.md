# Battery A — external source acquisition update (11 December 2026)

Metadata-only review against Master Plan G2/G4/G6, Battery subplan and existing M04/F12/F14. No publisher data bytes downloaded, no label files accessed, no fit, no new score, no acceptance or model promotion. Keep the original plans and numerical gates unchanged.

## Admission matrix

| Source | Evidence | Decision / next action |
|---|---|---|
| Cao DTI/QAS/GIS | [Original public record](https://zenodo.org/records/10656500), CC BY 4.0, 38.1 GB; paper reports 515 EV and 18.2M records. [Curator schema](https://github.com/Astrolabe-Analytics/public-battery-field-data/blob/main/fielddata/loaders/cao_SCHEMA.md) reports no physical timestamps, one temperature scalar, inferred channels and GIS unmapped. DTI previously inspected. | BLOCK direct frozen 128x8 transfer. Request original clock, raw measured channels including both temperature extrema, deidentified identity crosswalk, dated adjudicated outcomes and normal controls. QAS is a possible separate retrospective voltage/current/SOC research task, not evidence of independent acceptance. Do not deserialize untrusted pickles on host or in public service. |
| Li/DeFault | [Final paper](https://www.sciencedirect.com/science/article/pii/S2405829726007701), [processed release cited by authors](https://zenodo.org/records/23980122) (direct access not verified); [curator schema](https://github.com/Astrolabe-Analytics/public-battery-field-data/blob/main/fielddata/loaders/li2026_evfault_SCHEMA.md) reports 3407 snapshots, 50x14 cell voltage in mV, no EV IDs, measured time, current or temperature. Earlier [record](https://zenodo.org/records/19006180) has restricted files. | BLOCK independent EV scoring and random snapshot train/test splitting. Request snapshot-to-EV/pack groups, original clocks and channels, independently adjudicated outcomes and dates, license confirmation. Separate voltage-only development protocol possible with trustworthy vehicle groups; raw data withheld. |
| EVBattery datasets 1/2 | [Paper](https://arxiv.org/abs/2201.12358), [previous exact feasibility audit](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/blob/1115c47717451b3b42ccd0bed65a09fd81f1c30d/docs/BATTERY_EXTERNAL_COHORT_FEASIBILITY_20261114.md). Nominal 128x8 shape; known dataset3 overlap with all 49 NC2023 brand2 vehicles; remaining 415 not cleared. | PRIORITY for compatibility screening. Exclude dataset3; verify overlap of remaining candidates with all exposed NC2023 vehicles, physical channel semantics and anonymized clock transforms, then adjudication. Do not read test outcomes for model selection. |
| CH-BatteryGen | [Publisher repository](https://github.com/CH-BatteryGen/dataset-warehouse) explicitly describes AI-generated data based on real NEV data. | SYNTHETIC benchmark only; never count as independent physical EVs. |
| SCANIA Component X | [Original paper](https://www.nature.com/articles/s41597-025-04802-6), [dataset](https://researchdata.se/en/catalogue/dataset/2024-34). Anonymized truck engine component and repair records. | Separate cross-domain benchmark; verify historical exposure and independent split first. Not a Battery A dataset. |
| Public Battery Field Data | [Curator repository](https://github.com/Astrolabe-Analytics/public-battery-field-data), v1.3 describes 37 releases. | Discovery/schema audit resource, not a single homogeneous cohort. Cite original sources; verify per-source rights. |

## Execution order and gates

1. Freeze the precise deployed candidate, feature extraction, preprocessing, profile mapping, threshold, calibration and abstention policy. The existing nested development predictions alone do not constitute a single deployable frozen estimator.
2. Establish physical identity non-overlap, full measured-channel semantics and clock for `volt,current,soc,max_single_volt,min_single_volt,max_temp,min_temp,timestamp`. Do not fabricate missing inputs or timing. Prefer EVBattery 1/2 metadata screening and authorized compatible independent data.
3. Verify independently adjudicated fault timing and comparable normal controls, source rights, and independent reviewer approval; use existing F12 preflight. If voltage-only, register a distinct target and group-disjoint protocol, not a silent substitution.
4. Produce and hash predictions before opening outcomes. Use existing F14 evaluator; per predeclared profile AUC >=0.75, recall >=0.70, FPR <=0.10, AP above prevalence; retain unknowns and abstentions. Negative outcomes remain valid research evidence.
5. Update scientific registry only with verified results; no private raw data or vehicle identifiers in GitHub.

Status: OPEN_FIELD / METADATA_SCREEN_ONLY. No independent cohort admitted. The published metadata and curator audits are useful but not direct inspection of publisher files. No new request was sent.

## EVBattery acquisition increment

Primary paper v3: https://arxiv.org/abs/2201.12358. Publisher record v1: https://doi.org/10.6084/m9.figshare.23301881.v1. Third-party schema: https://github.com/Astrolabe-Analytics/public-battery-field-data/blob/main/fielddata/loaders/evbattery_SCHEMA.md (CC BY-NC-SA 4.0 listed by curator; verify publisher terms before use).

The two candidate archives contain 217 and 198 labeled EVs respectively; published anomaly counts 31 and 1. Dataset3 is excluded (known overlap). Dataset2 alone has too few positive EVs for a convincing recall estimate. Labels reflect a reported fire or lithium-plating event up to collection, not a dated incident per snippet. The public timestamps are transformed within-snippet clocks; do not interpret as physical calendar time or demonstrate lead time. `volt` denotes average cell voltage, not measured pack voltage. Overlap across the remaining 415 EVs and all exposed NC2023 development EVs is not cleared.

```powershell
python scripts/acquire_evbattery.py --output-dir ../HealthCar-private/evbattery --metadata-only
python scripts/acquire_evbattery.py --output-dir ../HealthCar-private/evbattery
python -m pytest -q tests/test_acquire_evbattery.py
```

The new script queries the pinned publisher article version, selects only archives 1/2, requires publisher byte size and MD5, computes SHA-256, and leaves all data private. It neither extracts archives nor reads labels/pickles. The receipt attests downloaded archive integrity only. If the publisher metadata schema or filename differs, stop rather than silently substituting another release. Interrupted downloads retain .partial files; inspect/delete them before retry. Existing valid completed archives can be reused prior to receipt publication.

Actual download attempt in the current execution container failed DNS resolution for api.figshare.com. The publisher web record was also inaccessible via the browsing tool. No archives were acquired and no live API validation was performed. Unit tests are synthetic and await hosted CI. No raw dataset committed. Source acquisition, overlap adjudication, compatible frozen model and independent scientific evaluation remain OPEN.

## User-supplied EVBattery archives — 11 December

Google Drive metadata returned the following aggregate file inventory. These are provider-reported hashes, not independently computed local hashes or matched publisher checksums.

| Archive | Bytes | SHA-256 reported by Drive | Disposition |
|---|---:|---|---|
| battery_dataset1.tar.gz | 812110847 | `bf56f38ef1f0c96bb184f085f261f72092d16366c5efb7264df55e68fba16be5` | Candidate; transfer rejected HTTP 413 |
| battery_dataset2.tar.gz | 418251471 | `265e3a7b6cedcd8a6c1844c20c9e69f0de7dcdee07f10816c29479791366107f` | Candidate; working-copy transfer reported success, runtime unavailable for readback |
| battery_dataset3.tar.gz | 177847087 | `0b258606d79d6392c0f8c76e74b1f544650ab7fbf29e758f078c2c6ab74630ad` | Excluded known overlapping cohort; not transferred |

No raw records or outcomes inspected, no local checksum computed, no publisher checksum comparison, no new model scores. No private Drive IDs/links or source bytes published. External acceptance remains open. Next: obtain archive 1 in bounded parts or execute the local audit; rehash both complete files before inspecting archive structure.


## P0.1 focused acquisition follow-up

Do not treat the previous P0.4 work as progress toward obtaining an independent battery fault cohort. The following sources were screened on 11 Dec:

| Candidate | Evidence | Admission decision |
|---|---|---|
| Cao DTI/QAS/GIS, DOI 10.5281/zenodo.10656500 | 515 passenger EVs, author paper https://www.nature.com/articles/s41467-025-56832-8 reports engineer failure characterization after pack disassembly. Battery Data Commons bdc_000241 is this same source, not a new cohort. | Priority author linkage and original channel/clock request; direct frozen transfer remains blocked. |
| Xie, DOI 10.5281/zenodo.18328701 | Open CC BY 4.0 RAR; real swapping-service packs; authors report lab validation on recalled packs. Third-party schema https://github.com/Astrolabe-Analytics/public-battery-field-data/blob/main/fielddata/loaders/xie_SCHEMA.md reports 271 raw device CSVs (83 fault-coded, 188 normal), labels from engineering expertise OR recalled-pack testing, not all independently confirmed. | Auxiliary physical-pack source only. No passenger EV identity, SOC/pack voltage absent per curator, dated event-to-telemetry linkage unverified. Do not count as independent EV acceptance. |
| Shenzhen charging, DOI 10.17632/c7gg94tmvz.3 | Curator schema reports 31,449 distinct sessions, 5,680 labelled faulty, mixed engineering reports and station temperature disconnects. No vehicle IDs, cell voltages or battery temperature; repeated sheets. | Session-level research only; cannot demonstrate physical EV independence or confirmed battery failure. |
| Wang/Fan HAC-DBAT, DOI 10.3390/batteries12110441 | 88 distinct vehicles/packs per authors, provider annotations, seven fault records in test; original telemetry confidential, no verified onset times. | Not open, insufficient outcome adjudication and access; not admitted. |
| Mendeley 10.17632/t42ynjk936.2 | Author explicitly describes MATLAB-modeled inputs. | Synthetic, not physical validation. |
| AI-Hub 71347 | OBD cell voltage/deviation, classification thresholds and three models; underlying confirmed repair/teardown outcomes not established. | Not admitted as confirmed battery-fault cohort. |

Existing academic requests to Cao, EVBattery, AITO and internal-short-circuit study contacts confirmed sent from the mailbox; no replies located in sender-specific search at inspection. Do not publish private messages. Local Xie archive download failed DNS resolution; hosted acquisition workflow [48724553689](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/actions/runs/48724553689) in progress at inspection. Checks publisher MD5, SHA-256 and RAR inventory only; labels are not opened and no raw files uploaded. No new independent passenger-EV cohort admitted, no new model scores. P0.1 remains PARTIAL.

## Alternative path — physical experiments and data-owner evaluation (11 Dec)

- CALCE anomaly qualification study: https://calce.umd.edu/battery-anomaly-detection-data. Two distinct pouch-cell qualification cohorts, 12 and 23 cells, 20 qualification controls and 15 ongoing-reliability samples (not 15 confirmed positives). Abnormal degradation adjudicated by qualification criteria; individual outcomes and overlap with historical CALCE CS2 are not verified yet. Official archives https://web.calce.umd.edu/batteries/data/anomaly/Dataset1.zip and Dataset2.zip. This is a separate laboratory degradation study, not independent road EV fault evidence.
- McMaster: https://battery.mcmaster.ca/research/datasets-and-algorithms/, DOI 10.5683/SP3/THZTJC. Physical PHEV pack with introduced thermal faults; one pack cannot yield independent positive and negative EV populations. Separate controlled thermal fault sensitivity only.
- Reiter et al. (2026), DOI 10.17605/OSF.IO/26BHX: real measurements on 6s3p fault emulation bench, separate from synthetic model output. Confirm hardware/episode identities, controls, sensor channels and data rights before any new protocol; induced faults are not naturally occurring field failures.
- Alternative direct route: request a deidentified cohort from an EV service/fleet owner with pre-repair BMS logs, independently verified repair/teardown outcomes, dates, matched normal controls and stable anonymized pack IDs. If confidentiality precludes sharing, offer data-owner-side execution of the frozen evaluator with aggregate receipts and third-party adjudication. This would support external evaluation, but without actual access does not satisfy literal dataset acquisition. No public release of raw VIN or customer records, no dangerous testing.
- Do not silently replace the original 128x8 field task with a reduced-channel lab study. Keep P0.1 PARTIAL until original criteria are met.

New hosted workflow [48724839284](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/actions/runs/48724839284) queued at inspection: attempts both CALCE archive downloads and OSF metadata inventory. No download success claimed yet. Earlier Xie acquisition still executing at inspection.


## Executed acquisition receipts

[Job-log receipts](../reports/p01_alternative_source_acquisition_20261211.json): Xie RAR 155,930,964 bytes, publisher MD5 verified, 271 raw device CSVs; CALCE datasets 1 and 2 downloaded, CRC passed, observed SHA-256 pinned for follow-up. OSF API lists a separate 295,179,020-byte Experimental_fault_data.zip with publisher SHA-256; actual OSF bytes not yet verified. The hosted runners retained receipts, not raw archives. Reacquisition/inspection workflow committed. Industry route: official contacts identified for Battermachine (https://www.battermachine.ai/en) and AVILOO (https://aviloo.com/en/contact); academic data access inquiries prepared, not sent at inspection. These sources do not establish that adjudicated repair outcomes are available or that cohorts are independent. P0.1 remains PARTIAL.


Follow-up run 48725226047 SUCCESS, both jobs. [Receipt](../reports/p01_lab_source_inspection_20261211.json): actual OSF experimental ZIP 295,179,020 bytes matched publisher SHA-256 and CRC; 159 files including 76 CSV and 76 MAT. No simulation output included in this acquisition. CALCE pinned ZIPs re-acquired, both CRC PASS, Dataset1 two workbooks; Dataset2 MAT Lot1 shape 23x1 and notes identify 14 qualified-lot samples and 9 subsequent-lot samples. Lot provenance alone does not establish individual confirmed failures. No model scoring or P0.1 field admission. The raw archives were retrieved on temporary hosted runners; only aggregate receipts are stored in GitHub.


## New actual passenger-EV defect case — Bilfinger et al.

Source https://mediatum.ub.tum.de/1765567 (DOI 10.14459/2024mp1765567), article https://doi.org/10.1038/s44406-025-00010-8, author code https://github.com/TUMFTM/nature_soh. The public field-data curator documents 12 physical passenger EVs in this release, including one VW ID.3 with a defective cell limiting pack performance, with a separately named 2024 recording. See https://github.com/Astrolabe-Analytics/public-battery-field-data/blob/main/fielddata/loaders/bilfinger2025_SCHEMA.md. The German source is a promising separate domain, but cross-study identity and overlap with development evidence are not verified; several recordings repeat cars or files across Bilfinger releases. The other 11 cars are not automatically certified fault-free controls. One documented positive is insufficient for a reliable Battery A recall estimate. No independent dated repair/teardown record is established. Curator reports pack U/I, BMS SOC, cell and temperature channels for the VW recordings; verify the actual file schema before any adapter or score. No mapping of elapsed time to real clock without evidence. Public download requires a session cookie, so a bounded official share retrieval and SHA-512 manifest audit was launched: [run 48725670193](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/actions/runs/48725670193). No result or admission claimed yet.

Additional academic source: Kaleem et al., Scientific Reports (2024), https://doi.org/10.1038/s41598-024-82960-0, reports real normal/faulty EV operation and cell voltage, pack current, voltage and SOC. The authors state data available upon reasonable request; physical IDs, exact sensor contract, independent fault adjudication and access not established. No request sent in this increment.

First TUM run 48725670193 (job 149782453589) completed download (~291.4 MiB) and passed ZIP parsing/CRC, then failed on manifest path resolution (`ValueError: manifest path not found`). Raw temporary files removed by runner; no per-file verification receipt. Corrected workflow uniquely resolves archive-root or manifest-relative paths and rejects duplicate manifest entries. [Retry 48725822944](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/actions/runs/48725822944) in progress at inspection. No independent physical identity or outcome admission asserted.


Industry outreach update, 11 December 2026: academic requests to Battermachine and AVILOO sent successfully. Requested deidentified physical EV/pack IDs, chronological pre-diagnosis BMS channels, dated independently confirmed diagnostic/repair outcomes and normal controls; alternative data-owner-side frozen evaluation offered. No reply, data permission, cohort admission or model score established. No private correspondence published.


## TUM acquisition — final successful verification

Run 48726022204, job 149783603850, revision 0d7d8f0701defeafa60d6cfe7e64ac1f37865334: SUCCESS. [Executed receipt](../reports/p01_tum_field_defect_acquisition_20261211.json). Downloaded 305,568,300 bytes; all 29 publisher SHA-512 member checks and ZIP CRC passed after explicitly normalizing Windows path separators. The one author-documented defective VW ID.3 recording contains 69,408 rows, 108 cell-voltage and 18 pack-temperature channels, U, I, SOC, date, time_s. This is verified file acquisition and schema presence, not measurement-unit or causal compatibility validation. One documented positive is insufficient for robust recall estimation; normal controls and cross-study physical identity not adjudicated, no independently dated repair evidence. Raw archive removed by temporary runner; no model score or cohort admission. Industry requests sent, daily response check configured, no access confirmed. P0.1 remains PARTIAL.


## Cao QAS — bounded source inventory follow-up

Cao public record https://zenodo.org/records/10656500 lists 38.1 GB across seven ZIPs (CC BY 4.0). The third-party Cao schema (https://github.com/Astrolabe-Analytics/public-battery-field-data/blob/main/fielddata/loaders/cao_SCHEMA.md) reports 393 QAS folders and 58 fault-coded vehicles / 335 controls; DTI has 3 fault-coded / 77 controls; GIS lacks labels. These are curator counts, not new HealthCar primary-source measurements. The original article reports physical fault categories, but individual fault mechanism/onset fields are not released; timestamps and measured temperature extrema are missing. A fresh bounded HTTP Range auditor (`scripts/audit_cao_remote_inventory.py`) inspects ZIP central directories with a 16 MiB per archive budget; requires exact 206 Content-Range; does not read individual outcome labels or deserialize pickles. [Run 48726666985](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/actions/runs/48726666985) queued at inspection. This does not verify complete ZIP checksum or physical vehicle identity. No new cohort admitted, no model scoring; prior TUM successful evidence retained.


## Executed Cao remote inventory and acquisition follow-up

[Receipt](../reports/p01_cao_remote_inventory_20261211.json), run 48726666985 SUCCESS: all seven publisher ZIP central directories read via bounded Range requests; 80 DTI, 41 GIS, 393 QAS folders, all complete three-file sets; 393 distinct QAS folder IDs. No original full archive checksum or physical identity verified. New [label coverage auditor](../scripts/audit_cao_label_coverage.py) independently reads the publisher's two label spreadsheets in a temporary runner, reports aggregate counts and label/folder correspondence only, and checks ZIP CRC and member hashes of the smallest complete triplet per QAS archive chosen by compressed size without reference to labels. No individual labels or telemetry disclosed, no pickle deserialization, no score, no stored raw sample. [Run 48727045296](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/actions/runs/48727045296) queued at inspection. AVILOO returned an automatic ticket acknowledgement, not data access. The missing physical identity crosswalk and dated independent fault adjudication remain external blockers. P0.1 PARTIAL.


Cao label/sample run 48727045296 FAILED at DTI label workbook: multiple worksheets, whereas initial parser required exactly one. No completed label/sample receipt. Corrected parser follows published curator first-sheet convention, inventories all worksheets without revealing cells, and retains exact label-folder coverage requirement. Retry workflow revision 3fa53a61a4a528c0ea167ad0384764da23d915e3. No new cohort acceptance or model score.


Cao follow-up: run 48727242401 failed on nonnumeric identifier format in the workbook. Run 48727481600 advanced past that issue but failed the predeclared telemetry-sample byte budget. No successful aggregate-label receipt in either run. Header handling now allows only a first-row textual header; exact binary label/folder coverage remains mandatory. Label-only and optional telemetry acquisition have been separated to avoid conflating evidence of labels with sample size limits. New revision e9ee2fd3b85008689553839b7789d81071d8dd67. Individual outcome dates and physical independence still require external evidence. AVILOO acknowledgement only; no substantive reply found on latest mailbox check.


## Completed Cao primary label coverage audit

[Executed receipt](../reports/p01_cao_label_coverage_20261211.json), run 48727643148, job 149788971735, revision e9ee2fd3b85008689553839b7789d81071d8dd67: SUCCESS. DTI 80/80 exact folder-label coverage (3 fault-coded, 77 normal-coded); QAS 393/393 (58 fault-coded, 335 normal-coded); GIS 41 unlabeled. Zero missing/orphan labels in DTI/QAS. Both workbooks have exactly one populated two-column worksheet plus two empty worksheets; each populated sheet has one header. Original label member SHA-256 recorded. Total HTTP Range bytes 216,328. Individual outcomes processed only in temporary runner for aggregate integrity; no individual labels disclosed or used for model selection. This successful run requested no telemetry samples, did not deserialize pickles, retain raw data or verify full archive MD5. No event dates, physical cross-release identities, or independently dated repair evidence established; binary author labels alone are not an independently adjudicated external acceptance cohort. P0.1 PARTIAL.


## Outcome provenance and cross-source identity review

Primary papers: Cao https://pmc.ncbi.nlm.nih.gov/articles/PMC11829048/ (Dataset analysis, Fig. 2–3) reports BMS data from Beihang cloud and retrospective fault characterization by product engineers after battery-pack disassembly. Zhang NC2023 https://pmc.ncbi.nlm.nih.gov/articles/PMC10517941/ describes Tsinghua EV platform, manufacturer aliases Dahu/Socea/Naobop and engineer-confirmed driver-reported faults. Different data platforms do not prove non-overlapping physical EVs, and aliases cannot be matched confidently. No physical identity crosswalk or dated outcome-to-record linkage established. Cao article provides a separate 333.7 MB Source Data ZIP (https://pmc.ncbi.nlm.nih.gov/articles/instance/11829048/bin/41467_2025_56832_MOESM3_ESM.zip), covering published figures including four fault-case traces. This is promising for trace provenance, not independent cohort validation. A bounded download/inventory workflow has been committed ([run 48728028077](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/actions/runs/48728028077), completed at inspection). It checks ZIP integrity and workbook shapes without interpreting model outputs as ground truth. No source-case bytes or linkage claimed until execution evidence. P0.1 remains PARTIAL.


Further outreach and source-data retry: initial supplement retrieval run 48728028077 FAILED (Springer host DNS error and PMC non-ZIP response). Europe PMC alternative run 48728161178 status in_progress at inspection; no verified supplement bytes yet. Prepared an academic inquiry to the corresponding author of the TUM paper, Philip Bilfinger (https://www.nature.com/articles/s44406-025-00010-8), requesting independent confirmation date, pre/post-diagnosis timing, additional fault/control vehicles and physical source disjointness. Draft only, not sent. Latest mailbox check: AVILOO automatic acknowledgement only, no substantive new response. P0.1 remains PARTIAL.


Cao supplementary source-data acquisition SUCCESS: [receipt](../reports/p01_cao_fault_case_source_20261211.json), run 48728161178. Europe PMC transport yielded exact requested nested archive, 349,937,270 bytes, CRC PASS, observed SHA-256 pinned, six XLSX members. Initial successful inventory did not open any workbook because all exceeded 20 MiB threshold. New bounded schema scan inspects first 20 rows and up to 256 columns per sheet of all six workbooks, records only semantic hints and counts of calendar-like cells, not raw values. This is not a full data audit, and lack of a hint cannot establish absence. Published paper Results prose and Figure 3 caption disagree on the ordering of certain fault types; do not assign figure-letter fault labels automatically. [Schema scan run 48728724799](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/actions/runs/48728724799) in_progress at inspection. No physical vehicle identity or dated repair linkage proven. P0.1 PARTIAL.


## Executed Cao workbook schema audit

Run 48728724799 SUCCESS, [receipt](../reports/p01_cao_fault_case_schema_20261211.json): all six source workbooks and 48 sheets inspected (first 20 rows and up to 256 columns per sheet), pinned source SHA-256 and CRC passed. No calendar-like cells or explicit vehicle-identity/repair-confirmation semantic hints in the bounded scan. Presence of voltage/current/temperature/SOC and fault-event text in Source_Data_Partial verified as hints only. Figure case workbooks have 110-column voltage/SOC sheets; source partial includes tables with 394–395 and 62 rows, but their role and linkage remain unknown. A follow-up scans complete small tables (<=1000 rows, <=128 columns) in Source_Data_Partial only and records aggregate column types, cardinalities and semantic cues without publishing individual outcomes or raw identifiers. [Run 48729247627](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/actions/runs/48729247627) in_progress at inspection. Neither the bounded scan nor small-table audit can establish physical nonoverlap or repair dates without independent linkage evidence. No model scoring, raw data retained, or cohort admission. P0.1 PARTIAL.


## Source audit stopping point and newly open Li V3

Cao small-table scan run 48729247627 FAILED: Europe PMC read timeout, Springer DNS failure and PMC non-ZIP response; no new workbook evidence. Prior verified six-workbook acquisition and 48-sheet bounded audit remain valid. Do not repeat the same remote download absent new evidence. Li record 18505707 v1 and 19006180 v2 restricted; publisher latest version link now resolves to OPEN v3, https://zenodo.org/records/23980122 (published 5 Nov 2026), CC BY 4.0, Data & Code.rar 20.8 MB, publisher MD5 33d92788aa81eb78b5184a106140ad02. Paper DOI 10.1016/j.ensm.2026.105638. A new bounded acquisition workflow verifies the archive bytes and inventories snapshot/label filenames without opening outcomes. Release is voltage snapshots, not a full dated BMS cohort with verified physical IDs; no P0.1 admission asserted. Other newly reviewed studies: Mendeley b9tryr388p v2 contains code/model rather than confirmed field cohort; VBFDD-Agent arXiv 2605.20742 uses NDANEV 10 EVs and record-level alarm bits, not independently confirmed repair outcomes. No new contact sent. P0.1 PARTIAL.


## Executed Li V3 source acquisition

[Li V3 original acquisition](../reports/p01_li_v3_acquisition_20261211.json) SUCCESS: 20779637 bytes, publisher MD5 verified, 3407/3407 paired snapshot and label filenames. No physical vehicle IDs or full Battery A input contract verified; auxiliary only. Full paired CSV aggregate schema scan [run 48731037688](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/actions/runs/48731037688) in_progress at inspection. No raw data retained in repository. No independent cohort admitted. Third-party schema reports voltage snapshots only; no vehicle identifiers, timestamps, current or temperatures. Actual new scan will validate paired shapes, finite cell voltages and aggregate labels without disclosing individual outcomes or scoring a model. AVILOO acknowledgement only on latest Gmail check. P0.1 PARTIAL.


## Completed Li V3 paired CSV audit

[Li V3 full paired CSV audit](../reports/p01_li_v3_schema_20261211.json) SUCCESS, run 48731037688: 3407 snapshots of shape 50x14, 170350 rows, 2384900 finite voltage measurements, 47698 cell-snapshot labels, 2896 nonzero labels in 2236 snapshots. All 6814 selected CSV members streamed. No physical IDs, calendar time, current, temperature or SOC in released CSV. Publisher README mentions 99 vehicles and 3408 segments, but actual files number 3407. No independent physical-vehicle count or onset established; no model scoring, no raw retention. Excluded from original Battery A field acceptance; auxiliary voltage-only study possible under separately declared protocol.


## Outreach status update — 11 December 2026

Both TUM and Li research inquiries are now confirmed SENT in Gmail. The TUM inquiry was already sent; no duplicate was transmitted. The Li inquiry was sent after explicit user authorization. Requests cover original pre-diagnosis BMS measurements, independent physical asset linkage and dated adjudicated outcomes, and lawful research access. Sending requests does not establish permission, data acquisition, or cohort admission. P0.1 remains PARTIAL.

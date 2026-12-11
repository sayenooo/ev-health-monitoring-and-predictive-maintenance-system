# P0.1 — Independent Battery fault cohort closure

11 December 2026. Tracking [issue #175](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/issues/175). This is the controlling admission checklist for the remaining independent-data task, not a change to Battery A model performance gates. No scores, model fits, or independent cohort approval are claimed in this increment.

## Existing EVBattery evidence

[Primary EVBattery v3 paper](https://arxiv.org/html/2201.12358v3), [release](https://doi.org/10.6084/m9.figshare.23301881.v1), [NC2023 paper](https://doi.org/10.1038/s41467-023-41226-5), [targeted overlap receipt](../reports/evbattery_targeted_recheck_20261211/README.md). Both releases share the Tsinghua/Circue research ecosystem. The primary EVBattery paper confirms that average voltage, current and temperature are perturbed/interpolated and clocks/mileage shifted/scaled; health labels are based on fire or lithium-plating reports up to collection. Published per-snippet time does not establish the fault date. An aggregate anomaly label is not a prospective event horizon.

| Partition | Released IDs | Disposition |
|---|---:|---|
| Dataset1 | 217 | Quarantine all 14 suspect pairs identified versus exposed NC2023 brand1. At most 203 remain for consideration, not verified independent. Require owner-confirmed grouping, overlap exclusion, dated outcomes and controls. |
| Dataset2 | 198 | One reported positive; cannot establish convincing recall across physical faults. Require owner linkage and additional compatible positive cases; no pooling to hide insufficiency. |
| Dataset3 | 49 | Exclude known NC2023 brand2 overlap. Not a new independent cohort. |

The targeted screen recovered all 49 curator reference pairs with >=1 matching released session on recheck; 0/49 deranged controls matched. Among 14 new suspects 12 have >=1 match and 9 >=3; keep all 14 quarantined. Unmatched is not non-overlapping. No more outcome-guided exclusions or model sweeps on these disclosed sources.

## Parallel acquisition routes

| Candidate | Primary evidence | Action |
|---|---|---|
| EVBattery / NC2023 owners | [EVBattery paper](https://arxiv.org/html/2201.12358v3), [NC2023 paper](https://pmc.ncbi.nlm.nih.gov/articles/PMC10517941/) | Priority: request signed/versioned aggregate overlap attestation, eligible release IDs retained privately by owner, channel semantics and event-relative clocks, physical pack/service outcomes and follow-up for controls. |
| Cao QAS/GIS, Beihang | [Nature Communications 2025](https://doi.org/10.1038/s41467-025-56832-8), [publisher data](https://zenodo.org/records/10656500) | 515 EVs reported; faults adjudicated by engineers following pack disassembly. Current release lacks complete original clocks/channel contract; request source owners' adjudicated outcomes, deidentified grouping and explicit non-overlap with development, especially DTI already exposed. |
| University of Delaware / GM | [Yao dissertation](https://udspace.udel.edu/handle/19716/37678), [Journal of Power Sources paper](https://www.sciencedirect.com/science/article/pii/S0378775325022086) | >10000 EVs and 380 cross-checked internal-short-circuit cases reported; proprietary access, sampling compatibility, fleet non-overlap and permitted independent evaluation unknown. Request deidentified test set or owner-run frozen evaluation. |
| Liu et al. | [Applied Sciences 2025](https://doi.org/10.3390/app15115795) | Real charging data, subsequently faulty vehicles; unavailable publicly, authors accept requests. Physical grouping and adjudication unresolved. |
| Shan et al. | [International Journal of Energy Research 2026](https://doi.org/10.1155/er/2816279) | Dated voltage inconsistency alarms, data by reasonable request; alarm vs service-confirmed failure and complete channel mapping must be verified. |
| AITO / Seres | [Batteries 2026](https://doi.org/10.3390/batteries12070245) | Prior authorized request logged, voltage-outlier labels not equivalent to diagnosed physical faults without separate evidence. |
| Shenzhen charging | [Curator discovery](https://astrolabe-analytics.github.io/public-battery-field-data/dashboard/) | Session-level labels, unavailable physical vehicle grouping in released table; not a Battery A independent physical cohort. |

## Closure evidence (owner-held private data, public aggregate receipt only)

1. Document release version/immutable input identity, license/permission, original data collection and physical EV/pack linkage. Owner retains raw IDs; do not send or publish VINs, pack serials or personal information.
2. Owner or trusted independent reviewer compares all candidate vehicles and packs against every previously exposed development source (including 347 NC2023 EVs, EVBattery shared partitions, previously inspected Cao DTI). Return overlap/unknown counts, exclusion counts and stable approved cohort manifest digest; require zero overlap and zero unresolved identities **within the admitted subset**. No demand for reidentification of anonymized users.
3. Establish compatible measured voltage/current/SOC/extrema and clock semantics, with declared unit/transformation mapping. Separately document original physical fault type, adjudication method, event/relative time, observation cutoff and normal-control follow-up. Include counts of physical positive/negative/unknown units and exclusions, not window counts. For a different channel contract, require a separate explicitly registered study; no silent substitution.
4. A qualified independent reviewer checks source evidence and freezes the approved cohort before opening held-out outcomes to developers. Existing F12 preflight is a claim-sheet validator only; cannot independently authenticate assertions. Use [preflight](G6_EXTERNAL_COHORT_PREFLIGHT.md). Archive actual approval and aggregate manifest receipt; no private correspondence in GitHub.
5. Only then mark P0.1 confirmed (data admission). P0.2 is separate: freeze compatible model, preprocessing, threshold and scoring policy before outcome access, make/hash blind predictions, evaluate AUC >=.75, recall >=.70, FPR <=.10 and AP above prevalence. Failure of model performance does not negate genuine cohort admission; conversely, passing metrics on an overlapping cohort does not prove independence.

## Minimum owner response template

- Dataset/version and source owner/reviewer role; date of review.
- Compared development releases and groups; number of physical candidate EVs/packs; excluded confirmed overlaps; excluded unknown linkage; approved unique EVs/packs; residual overlap/unknown count within approved subset.
- Evidence of fault adjudication and relative event time; confirmed normal follow-up interval; approved positive/negative/unknown count (held privately until protocol freeze where applicable).
- Signal units and whether measured or derived; time mapping, anonymization, exclusions, data access restrictions, permitted evaluation arrangement.
- Owner-signed or institutionally attributable attestation and manifest SHA-256; independent reviewer record.

Status: **BLOCKED_EXTERNAL_EVIDENCE**. No admitted independent cohort as of this review. Three new access/clarification inquiries were sent on 11 December with student authorization; no response or data access approval inferred. Do not close issue #175 until evidence exists.

## Follow-up source triage

The [Cao publisher release](https://zenodo.org/records/10656500) lists GIS and five QAS ZIPs, CC BY 4.0. A separate curator's [schema audit](https://github.com/Astrolabe-Analytics/public-battery-field-data/blob/main/fielddata/loaders/cao_SCHEMA.md) reports 393 QAS released vehicle folders, 335 normal and 58 positive binary labels in QAS_5/Labels.xls (covering all five QAS archives), 41 GIS folders without labels, no original timestamps, unresolved temperature sensor identity and model-derived blocks. Those counts are third-party evidence, not a new HealthCar outcome read. QAS is the priority over GIS; owner adjudication and complete measured contract remain required. The range-based inventory script inspects publisher central directories without reading outcomes or unpickling; does not attest full archive hashes.

Additional screened candidates: [Mendeley 10.17632/t42ynjk936.2](https://data.mendeley.com/datasets/t42ynjk936/2) explicitly simulated in MATLAB, not admitted. [Wang/Fan, Batteries 2026](https://doi.org/10.3390/batteries12110441) reports 88 distinct EV/pack records and disjoint study-specific train/test; underlying telemetry confidential, provider annotations not confirmed event onset, no proven cross-release independence. Not admitted. [Changan full dataset request](https://ivstskl.changan.com.cn/?p=3152) and [collection description](https://ivstskl.changan.com.cn/?p=2697) describe a 300-EV retired fleet. An actual form requests name, phone, email, institution, usage and agreement to terms; no submission or agreement made. Availability of dated physical-fault labels remains unverified. Existing prior single-EV sample exposure must be excluded if admitted later. Request owner confirmation rather than infer faults from retirement.

No qualifying replies located in the targeted inbox search. At this earlier observation three draft inquiries remained unsent; subsequently all three were sent with student authorization on 11 December. No data access permission or response inferred. P0.1 remains open.

### Executed publisher inventory

[Run 48721636186](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/actions/runs/48721636186) completed SUCCESS. [Actual receipt](../reports/cao_candidate_inventory_20261211/receipt.json). All six central directories were read by bounded range requests. QAS groups 81+80+80+70+82=393, each with three generic vin blocks; GIS 41 groups with three blocks each. Total 1,302 pickle members and one Labels.xls in QAS_5 only. No member content or label opened, no pickle deserialized. Publisher MD5 metadata matched pinned values; full payload checksums not verified. Released folders are not proof of distinct physical EVs or pack identities across releases. No independence or outcome adjudication claimed.

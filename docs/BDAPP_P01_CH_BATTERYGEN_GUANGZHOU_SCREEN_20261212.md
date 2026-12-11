# P0.1 supplementary source screen — CH-BatteryGen and Guangzhou (12 December 2026 KST)

No independent cohort admitted. This supplements the existing external-cohort decision, without changing any Battery A gate.

## CH-BatteryGen

Primary sources: [release documentation](https://github.com/CH-BatteryGen/dataset-warehouse), [ICLR 2026 abstract](https://proceedings.iclr.cc/paper_files/paper/2026/hash/0d781fa5f639bf2caf728a68e9678362-Abstract-Conference.html), [EVFaultNet follow-up](https://doi.org/10.3390/wevj17110578), section 4.1.

The released v1.0 is generated from real-operation data with generative techniques. Its documentation describes 1000 vehicle representations, LFP/NCM chemistries, cell voltages, pack current/voltage, SOC, temperature extrema, charge status and time; four normal/fault states. The follow-up explicitly treats labels as generated and inherited across windows rather than observed onset events. Neither the generated representations nor their labels establish a physically independent measured cohort with adjudicated failures. Academic-only use and noncommercial/share-alike license are stated together with further distribution restrictions; seek clarification before reuse or redistribution. No payload downloaded, scored, or redistributed.

Disposition: auxiliary synthetic robustness benchmark only, subject to permissions; not P0.1 evidence. Do not mix with Li V3 results or count generated IDs as physical EVs. A separate request to the source owner could ask whether authorized *original measured* data with independent repair/teardown evidence and event-relative timestamps can be made available or scored privately. No request sent by this increment.

## Guangzhou EV monitoring platform

[Li et al., Energies 2023, 16(12), 4733](https://doi.org/10.3390/en16124733), sections 3.1, 3.3 and data availability. Historical measured telemetry April–October 2022, 6,568,070 reported records and 55 features; number of distinct physical vehicles not established by this screen. The study targets low-SOC and insulation alarms. Those are proxy events, not necessarily independently adjudicated physical failures. Sampling descriptions in the paper are internally inconsistent (Hz vs seconds per reading), and interpolation uses observations on both sides of missing values; causal timing must be verified independently before any predictive use. Data availability statement supplies no access route. No download, license, raw archive, owner authorization, or overlap verification. A possible inquiry to the authors/platform should request access, actual clocks/arrival semantics, anonymized vehicle/pack grouping and service-confirmed outcome linkage, not simply alarm labels.

Disposition: owner-dependent candidate, not admitted.

## Additional candidate

[Navigation-speed informed temporal alignment fusion network](https://www.sciencedirect.com/science/article/abs/pii/S2352152X26014635): search index describes real fleet data; full page could not be retrieved. No source identity, access, outcome, or cohort claims verified. Keep as unverified lead only.

## Existing routes and next action

Cao QAS, Delaware/GM and existing owner outreach remain higher-priority because source publications describe physical adjudication or cross-checked cases. No change to their eligibility status. Repeated threshold selection on exposed Li V3 blocks cannot establish P0.2. Freeze the exploratory comparison and require independent reviewer admission, documented compatible measured channels, non-overlap, dated adjudication and controls before new scoring. P0.1 PARTIAL / P0.2 NOT_ACCEPTED. No production promotion.

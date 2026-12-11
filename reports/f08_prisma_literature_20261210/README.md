# HealthCar — PRISMA-style rapid evidence map (10 December 2026)

## Question

What measured signals, source domains, prediction targets and evaluation boundaries support component-level EV monitoring and predictive maintenance across Battery, Motor, Inverter, Thermal and Charging? This retrospective map contextualizes the implemented research; it does not establish that the literature motivated every earlier experimental choice.

## Selection flow

```mermaid
flowchart TD
 A["40 captured component-related web records"] --> B["25 unique evidence records screened"]
 A --> D["15 duplicate/linked manifestations consolidated"]
 B --> C["17 retained for descriptive evidence mapping"]
 B --> E["8 excluded by scope / source type"]
```

See [exact search log](SEARCH_LOG.md) and [all 40 decisions](screening.csv). 17 retained evidence records: Battery 5, Motor 3, Inverter 3, Thermal 4, Charging 2. These are not 17 independently validated studies or 17 full-text included papers. PRISMA 2020: [reporting statement](https://doi.org/10.1136/bmj.n71) and [explanation](https://doi.org/10.1136/bmj.n160).

## Evidence and project interpretation

| ID | Source / setting | Method, signal or outcome supported by available record | Relevance and transfer boundary |
|---|---|---|---|
| B01 | [Zhang et al. 2023, Nature Communications](https://doi.org/10.1038/s41467-023-41226-5) | Real EV battery fault dataset and dynamical deep learning | NC2023 supports development comparison; reused vehicles are not external test vehicles |
| B02 | [PINN-enhanced battery RUL and early warning](https://www.sciencedirect.com/science/article/pii/S2352152X26033128) | Physics-guided learning with laboratory life-cycle cells | Different chemistry, outcome and timescale; not fleet fault diagnosis |
| B03 | [EV battery pack unsupervised fault localization](https://www.sciencedirect.com/science/article/pii/S2590116826000378) | Frame-level anomaly detection/localization | Alternative model family; no direct comparison with HealthCar splits |
| B04 | [Severson et al. 2019, Nature Energy](https://doi.org/10.1038/s41560-019-0356-8) | Early discharge curves for laboratory cycle-life prediction | Distinguish cycle-life prediction from short-horizon SOH and vehicle failures |
| B05 | [Physics-guided multi-sensor degradation detection](https://www.mdpi.com/2313-0105/12/4/116) | Real-driving telemetry including thermal signals | Motivates sensor fusion; does not validate HealthCar thresholds |
| M01 | [Lessmeier et al. 2016, Paderborn benchmark](https://ris.uni-paderborn.de/record/9964) | Bearing condition classification from motor signals | Laboratory bearing labels, not traction motor failure labels |
| M02 | [Nectoux et al. 2012, PRONOSTIA](https://publiweb.femto-st.fr/tntnet/entries/1528/documents/author/data#page=1) | Accelerated bearing degradation platform | Vibration indicator forecasts, not an independently validated EV RUL |
| M03 | [Early warning signals for bearing failure, 2020](https://doi.org/10.3390/app10238489) | Detrended fluctuation analysis on PRONOSTIA vibration | Shared laboratory domain; sparse recordings and no direct road transfer |
| I01 | [NASA IGBT accelerated aging](https://data.nasa.gov/dataset/insulated-gate-bipolar-transistor-igbt-accelerated-aging) | Voltage/current signals under thermal overstress | Supports Vce modeling; lab devices, not road inverter systems |
| I02 | [NASA precursor identification](https://data.nasa.gov/dataset/precursor-parameter-identification-for-insulated-gate-bipolar-transistor-igbt-prognostics) | On-state Vce and switching changes as degradation precursors | Physical mechanism context; no transferable calibrated failure threshold |
| I03 | [Celaya et al. 2009, IEEE Aerospace/NASA](https://ntrs.nasa.gov/citations/20090033822) | Particle-filter prognostics from accelerated IGBT tests | Different avionics setting; demonstrates prognostic approaches, not EV acceptance |
| T01 | [TUM UDS source, 2025](https://doi.org/10.5281/zenodo.17532823) | Road EV operational telemetry and battery/coolant signals | HealthCar uses four CUPRA vehicles for thermal experiments; no cooling-failure labels implied |
| T02 | [Battery temperature anomaly early warning using TCN](https://doi.org/10.1016/j.etran.2025.100445) | Temperature prediction in naturalistic EV driving | Forecasting relevance; different targets and validation protocol |
| T03 | [Sukkam et al. 2024](https://doi.org/10.3390/info15090553) | MLP and real-world thermal health factor | Illustrates temperature/operating-context models; different outcome and test domain |
| T04 | [Vehicle-grouped multi-step LSTM temperature prediction](https://www.sciencedirect.com/science/article/pii/S0959652626001769) | Multi-step temperature prediction with vehicle grouping | Supports attention to vehicle separation; no direct MAE comparison |
| C01 | [Controlled EV charging response dataset, 2026](https://doi.org/10.1038/s41597-026-06768-5) | High-resolution current/voltage responses to power quality disturbances | Charging A controlled electrical response, not real-world failure probability |
| C02 | [Zhang et al. 2025, Scientific Data](https://doi.org/10.1038/s41597-025-04982-1) | 441,077 raw transactions at 13 stations with termination codes; post IDs are distinct from station count | Charging B predicts technical termination code; not physical fault onset or in-session telemetry |

This table synthesizes available indexed descriptions and selected HTML pages, not every article's full methodology. Detailed access limitations are in the search log. Related sources (e.g., NASA and PRONOSTIA) can overlap. No pooled metrics, causal claims or cross-paper ranking are justified.

## Research gap and contribution (bounded)

The selected records illustrate heterogeneous data and outcome definitions: laboratory degradation, actual EV telemetry, electrical measurements, and charging termination codes. This makes a single cross-component fault-probability metric inappropriate for these sources. HealthCar addresses the engineering integration problem by combining task-aware A/B pipelines, source-specific baselines and holdouts, explicit unavailable results, separated clocks and identities, and reproducible offline replay and decision history. These are demonstrated project contributions, not proof that no prior publication integrates five components. Independent EV failure validation and field warning calibration remain open. Negative results are retained rather than replaced with favorable model comparisons.

## Suggested defense wording (45 seconds)

"We conducted a targeted PRISMA-style rapid evidence review to contextualize the five component domains. Forty retrieved web records were reduced to twenty-five unique evidence records after grouping duplicate and linked sources. Eight were excluded by the defined scope; seventeen were retained for descriptive evidence mapping. The literature spans real EV battery and thermal telemetry, laboratory bearings and IGBTs, controlled charging measurements and transaction termination codes. These different outcomes cannot be combined into one validated failure probability. HealthCar therefore uses task-specific models, explicit uncertainty and unavailable states, and a common traceable result contract. This is a limited metadata and abstract-based review, not an exhaustive systematic review."

## 11 December follow-up

[Retrieval and extraction follow-up](FULL_TEXT_FOLLOWUP_20261211.md) and [17-record access ledger](full_text_followup_20261211.csv): 8 article texts accessible, selected sections inspected; 3 primary catalogues, 1 abstract-only, 5 full texts unretrieved. Original flow counts unchanged. No exhaustive systematic review claim.

## Subsequent 11 December retrieval update

[Recovery record](RECOVERY_20261211.md): 9 article texts accessed, 3 primary catalogues, 3 abstract-only, 2 indexed-description-only. Earlier access counts historical; original 40/25/17 flow unchanged. [Capped Crossref discovery run](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/actions/runs/48760419233) launched separately; screening and integration not yet established.

Crossref run 48760419233 SUCCESS: 75 captured metadata records, 73 unique DOIs, 2 duplicate occurrences within this new pool. [Actual run-log receipt](crossref_discovery_receipt_20261211.json). All eligibility decisions pending; not yet deduplicated against initial evidence map. Raw response artifact not independently verified. Do not combine the two flow denominators.

## Supplementary title screening

[Screening report](CROSSREF_SCREENING_20261211.md): 73/73 unique DOI titles/types screened, 52 excluded and 21 retained for abstract review. Six targeted follow-ups, 15 pending. Original response archive independently verified. No combined flow or new full-text inclusion count.

## Latest supplementary access and appraisal

All 21 Crossref candidates targeted: 7 accessible texts, 2 publisher abstracts, 7 secondary abstracts, 5 indexed-only. Six scoped descriptive retentions, one empirical-scope exclusion, fourteen unresolved final eligibility decisions. [Appraisal](crossref_methodological_appraisal_20261211.csv) and [extraction ledger](crossref_candidate_extraction_20261211.csv). Historical initial pool remains separate; no exhaustive review claim.

## Consolidated review (current)

[Two-pool flow and synthesis](CONSOLIDATED_REVIEW_20261211.md), [98-row register](combined_evidence_register_20261211.csv) and [bibliographic crosswalk](cross_pool_bibliographic_crosswalk_20261211.json). 23 descriptive retained records, including 15 accessed article texts examined in part; 14 supplementary final eligibility decisions unresolved. No full systematic review claim. Earlier flow/access counts are historical or pool-specific.

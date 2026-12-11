# PRISMA-style rapid evidence map — full-text retrieval follow-up (11 December 2026)

The original 10 December ledger remains frozen: 40 captured URLs, 15 grouped manifestations, 25 unique evidence records, 8 scope exclusions, 17 retained descriptive records. This follow-up targets those same 17 IDs, not a new comprehensive discovery search. Additional URLs are alternative manifestations of known items, not new unique studies or a new search denominator. [Record-level extraction](full_text_followup_20261211.csv).

## Access accounting

8 article full texts were accessible and selected substantive methods/results or data-description sections inspected (3 PDFs, 5 HTML). This is not a claim that every section or supplement was read. 3 authoritative catalogue/software records (I01/I02/T01) were checked as primary source descriptions, not journal articles. 1 abstract-only (I03). 5 article full texts not retrieved (B01/B02/B03/T02/T04). No access failure treated as evidence of scientific ineligibility. No count of 17 full-text-included studies, no formal risk-of-bias judgement, no meta-analysis.

## Actual retrieval procedure

Direct opens of original representative URLs (B01 publisher and PMC, B05 MDPI, C01 publisher, M01 institutional page, I03 NTRS, B02/B03/T02/T04 publisher or DOI). Alternative full-text retrieval for B04 MIT PDF, M01 Paderborn PDF, M02 FEMTO-ST author manuscript, M03/T03 MDPI, C02 PMC, C01 PMC. All three PDF first pages visually inspected; selected methods/data/results passages inspected. I01/I02 NASA catalogues and T01 Zenodo opened. I03 linked PDF failed. B01 publisher PDF failed, PMC access challenge, alternative Paperity truncated.

Exact targeted recovery searches: `PRONOSTIA Nectoux 2012 experimental platform bearings accelerated degradation tests pdf HAL`; `Lessmeier Paderborn benchmark 2016 bearing damage motor current signals pdf`; `"Realistic fault detection of li-ion battery via dynamical deep learning" pdf Zhang 2023`; `"High-resolution Dataset of Electric Vehicle Charging Responses Under Varied Power Quality Disturbances" full text`. Search results used only to recover known records; no new discovery result pool counted.

## Interpretation and quality limitations

- Battery: early-cycle lifetime regression and weak-label degradation warning are distinct tasks. B05 weak labels are residual-derived; synthetic ambient shifts are not independent field cohorts. B04's later secondary test strengthens its laboratory scope but does not establish whole-vehicle fault transfer.
- Motor: M01 supports comparing vibration and current and demonstrates weaker transfer from artificially generated damage to naturally degraded bearings. M02 and M03 share PRONOSTIA and cannot be counted as independent road cohorts.
- Inverter: I01/I02/I03 establish mechanism and laboratory source context; article methodology and cross-record physical device overlap are not resolved.
- Thermal: T03 defines BHF as SOH divided by battery temperature while those variables appear in the input description; target construction can create circularity and must be investigated before claiming independent predictive performance. Random row-fold evaluation is not proof of physical-vehicle separation.
- Charging: C01 controlled AC disturbance response is distinct from C02 commercial transaction termination codes. Neither retrieved article establishes a linked commercial current-session measured prefix plus compatible outcome with actual receipt clock for HealthCar.

These are descriptive transfer and potential bias observations, not a validated formal risk-of-bias tool or cross-paper ranking. No model performance or scientific acceptance flags changed.

## Reporting

PRISMA 2020 [official reporting guidance](https://www.prisma-statement.org/prisma-2020). Single AI-assisted review; no independent reviewer, no prospective registration, no comprehensive multi-database search, no full formal risk-of-bias assessment. P2.1 remains PARTIAL for an exhaustive review. Defense may accurately say: "We retained 17 descriptive evidence records from 25 unique records. In follow-up, eight article texts were accessed and selected methods/results examined; other records were catalogues, abstracts or not fully retrievable. The differing signals, targets and validation domains justify task-specific evidence rather than one fleet failure score." Do not relabel all 17 as full-text included studies.

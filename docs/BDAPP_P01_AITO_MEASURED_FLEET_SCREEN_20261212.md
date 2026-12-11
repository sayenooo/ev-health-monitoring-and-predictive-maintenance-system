# P0.1 — AITO measured fleet candidate (owner-dependent)

Screened 12 December 2026 KST. Primary article: Liu et al., Batteries 2026, 12(7), 245, published 6 July 2026, https://doi.org/10.3390/batteries12070245 . Sections 2, 4 and Data Availability inspected. All cohort counts below are author-reported, not independently verified records.

| Evidence | Primary publication reports |
|---|---|
| Population | 60 AITO M5 pure EVs, 50 voltage-outlier vehicles and 10 controls |
| Observation | 18 months, raw 1 Hz, study preprocessing resampled to five minutes |
| Events | 142 voltage-outlier events across the 50 affected vehicles; not 142 independent vehicles |
| Channels | 96 individual cell voltages, 16 temperatures, SOC, total current and voltage |
| Identity | VIN-based partition described; no released identity/pack mapping or exposed-cohort comparison |
| Availability | Article contains study contributions; corresponding author handles inquiries; no raw payload obtained |

## Original Battery A compatibility

Potentially suitable measured input channels. Original raw adapter expects seven mapped sensor values plus exact 10-second clock in 128-row snippets and a verified per-vehicle aggregation protocol. Source raw rate and article's resampled rate are different; no automatic resampling or unit assumption is admitted. Verify causal clock alignment, acquisition/receipt time, unit and SOC mapping, gap rules, observation coverage and pack continuity first.

Voltage-outlier events are not automatically equivalent to independently adjudicated Battery A faults. Verify event definition, independent repair/teardown/reference or engineer adjudication, uncertainty of onset, normal-control follow-up and physical EV/pack overlap with all exposed cohorts. Ten reported control vehicles would only reach the historical global negative floor if all were eligible; profile floors may still fail. The event-enriched sample cannot establish fleet prevalence. No score, threshold selection, admission or performance claim.

## Owner-side next step (request text, not sent)

Dear Dr. Teng Liu,

I am working on HealthCar, an academic EV battery monitoring and predictive maintenance project. Your July 2026 AITO fleet study (DOI 10.3390/batteries12070245) appears relevant to our independent validation protocol. Would your team consider an authorized research collaboration or owner-side aggregate evaluation? We do not require VINs, customer identifiers, or public release of confidential telemetry.

We would first need to establish whether de-identified physical vehicle/pack continuity, measurement and receipt clocks, independently documented fault event intervals and normal follow-up, and the relevant voltage/current/SOC/temperature channels can be verified. If transfer is not allowed, a custodian could review our local feasibility census and frozen evaluation protocol, without releasing individual records. We would not train or tune on this evaluation cohort, and would report negative or inconclusive findings.

Thank you for considering this request.

Reference: [owner feasibility](BDAPP_P01_BATTERY_OWNER_FEASIBILITY_20261212.md), [F12 admission](BDAPP_F12_EXTERNAL_VALIDATION_PROTOCOL_20261210.md), [F14 evaluation](BDAPP_F14_EXTERNAL_SCORE_EVALUATION_20261210.md).

Decision: promising measured, owner-dependent candidate; no author contacted in this PR, no access or permission verified, no raw data read. P0.1 PARTIAL / P0.2 NOT_ACCEPTED. RC4 remains unchanged.

## Outreach reconciliation — 12 December 2026 KST

The existing email correspondence was checked before attempting any new outreach. The initial request was sent on 10 December (23:43 KST), followed by a reminder on 11 December (11:07 KST). Both messages concern this DOI and the AITO fleet. No substantive inbound reply was found in the searched correspondence at this check. No new message sent by this PR; do not duplicate the existing request. The public article identifies Teng Liu as corresponding author and directs data inquiries to the author; the raw data and permission remain unconfirmed. The email recipient used earlier is not independently verified against the publisher's accessible HTML. If the existing route fails, the journal editorial office provides an official contact route at https://www.mdpi.com/journal/batteries/editorial_office. No private correspondence or email identifiers included here. P0.1 remains PARTIAL and P0.2 NOT_ACCEPTED.

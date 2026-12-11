# P0.1 — NDANEV physical thermal-runaway evidence screen

12 December 2026 KST; reviewed main 551dd6fb9ab80dc16b39faf5646fc6d16484c004. Primary publication: Sun et al. (2022), IEEE Transactions on Power Electronics 37(10), 12636–12646, [DOI 10.1109/TPEL.2022.3173038](https://doi.org/10.1109/TPEL.2022.3173038), [TU Delft institutional copy](https://pure.tudelft.nl/ws/portalfiles/portal/146468905/An_Online_Data_Driven_Fault_Diagnosis_and_Thermal_Runaway_Early_Warning_for_Electric_Vehicle_Batteries.pdf). Section II and Table I inspected, including visual verification of the original table. This is a publication-level screen, not acquisition.

The paper describes operational NDANEV telemetry from three passenger EVs: two thermal-runaway cases and one described as normal. Its own method was developed on one of the cases, then evaluated on the second case and normal example. Nominal sampling is 0.1 Hz. Cell voltage and module temperature measurements are discussed, and the broader data platform collects pack voltage/current. Vehicle 1 and 2 use 95 voltage and 34 temperature sensors; vehicle 3 uses 84 and 28. The paper describes physically damaged battery hardware after one event. No independent HealthCar outcome adjudication, control follow-up or raw telemetry access was established.

| Criterion | Assessment |
|---|---|
| Physical event evidence | Paper reports two real thermal-runaway cases; stronger than an alarm-only proxy, but source records not reviewed |
| Necessary sample floor | 2 positive / 1 described normal is below 3 / 10, even if all three were admitted |
| Clock | Nominal 10 s; parking periods are omitted in the paper. Never treat concatenated frame indices as continuous elapsed time. Actual receipt clocks unverified |
| Input contract | Voltage/temperature extrema potentially derivable from complete sensor arrays; pack V/A platform-level description only; original SOC and semantic/scale/sign mapping unconfirmed |
| Independent identity | NDANEV source; no confirmed physical non-overlap against NC2023 or other exposed sources |
| Access | Publication accessible; raw data access and evaluation permission not established |

A larger owner-held cohort with actual calendar or validated relative acquisition and receipt clocks, compatible measured inputs, independently dated physical outcomes and sufficient followed controls is needed. Request authorized custodian feasibility rather than extracting curves from the figures or constructing synthetic negative examples. No profile assignment, no model execution, no scored cohort.

Disposition: OWNER_DEPENDENT / NOT_ADMITTED. P0.1 PARTIAL, P0.2 NOT_ACCEPTED. Maintain the controlling [admission checklist](BDAPP_BATTERY_INDEPENDENT_COHORT_CLOSURE_20261211.md), [owner census](BDAPP_P01_BATTERY_OWNER_FEASIBILITY_20261212.md), and [issue #175](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/issues/175). No new letter sent in this increment.

# P0.1 — independent EV battery cohort: data-owner attestation

**Status: unfilled request template, not evidence, not a declaration of compliance.**
This request is intended to resolve the remaining P0.1 evidence gaps without publishing VINs, customer information, or restricted telemetry. The original HealthCar requirements remain unchanged.

## A. Source and permission

| Question | Data-owner response / evidence reference |
|---|---|
| Organization and release/version identifier | |
| Collection period and recording scope (passenger EV, pack replacement history) | |
| Research permission and restrictions on transfer, retention, and publication | |
| Number of distinct physical EVs and distinct physical packs | |
| Number of packs with adjudicated faults, normal controls, and uncertain outcome | |

## B. Physical independence

A trusted data custodian should compare stable physical vehicle AND pack identities against development and prior candidate cohorts using authorized private records. No raw identifiers, identifier hashes, or inferred owner identities should be published. If different custodians cannot compare records, report independence as unknown, not zero overlap.

| Comparison scope | Count checked | Known overlap | Unknown identity count | Evidence/method |
|---|---:|---:|---:|---|
| NC2023, Figshare 23659323 (347 vehicles with telemetry) | | | | |
| EVBattery, Figshare 23301881 (all partitions; prior exposure/overlap documented) | | | | |
| Cao DTI, Zenodo 10656500 (previously inspected vehicle 0 and any other exposed records) | | | | |
| Other HealthCar development/exposed vehicles, as supplied privately by research team | | | | |

Exclude or quarantine ambiguous identities before evaluation; do not use outcome labels to choose exclusions. Record whether the same physical pack changed vehicles. A distinct file or pseudonym does not prove a distinct asset.

## C. Outcome provenance and time

For each adjudicated event in the private cohort, retain a stable internal asset reference, recorded event or confirmation interval (with timezone or documented clock convention), diagnostic method, fault type, evidence reference, and whether the telemetry precedes the diagnosis. Prefer service repair records, teardown results or independent reference measurements; distinguish engineer adjudication from alarm/threshold-derived labels. Record normal control follow-up end and uncertainty/censoring. Do not treat lack of a reported fault as verified normal without a defined follow-up.

Public response may summarize the counts by evidence class and date-availability class; no individual record is needed in the public repository.

| Evidence class | Distinct physical packs | Dated confirmation available | Pre-confirmation telemetry available |
|---|---:|---:|---:|
| Independent repair/teardown/reference test | | | |
| Engineer adjudication with documented evidence | | | |
| Threshold/alarm only | | | |
| Unknown | | | |
| Normal controls with defined follow-up | | | |

## D. Input contract

Provide documented units, sensor provenance, original time convention, sampling/gaps and data transforms. Distinguish measured, BMS-estimated and model-derived values.

| Battery A input | Source field | Unit | Measured / estimated / derived / missing |
|---|---|---|---|
| volt (contract semantics must be confirmed; no assumed pack-voltage substitution) | | | |
| current | | | |
| soc | | | |
| max_single_volt | | | |
| min_single_volt | | | |
| max_temp | | | |
| min_temp | | | |
| timestamp | | | |

The original NC2023 voltage encoding, sampling and masked clocks differ across source partitions; no direct cross-source compatibility is asserted. Do not invent missing pack voltage, temperature extrema, calendar time, or preprocessing.

## E. Decision and next steps

Data-owner name/role, date, evidence reference, and independent reviewer decision: **unfilled**.

Acquisition requires lawful access to the cohort itself. If data transfer is prohibited, the owner may run a separately agreed, frozen evaluation inside its approved environment and return aggregate receipts. This alternative is not a claim that the dataset was obtained.

Before any external scoring, freeze the model, preprocessing, prediction horizon, thresholds and eligible cohort; keep individual held-out outcomes unavailable to model developers. Report uncertainty and abstentions. Original criteria unchanged: ROC-AUC >= 0.75, Recall >= 0.70, FPR <= 0.10, AP above prevalence under the predeclared profile. This template cannot certify independence, authorize scoring, or mark P0.1 PASS.

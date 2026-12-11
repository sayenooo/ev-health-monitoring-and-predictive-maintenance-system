# EVerest and field charging source screen — 2026-12-11

## EVerest real-car test logs

Pinned [EVerest/logfiles](https://github.com/EVerest/logfiles/tree/5dcb757a3235a3230fa3c5793c959fab5f605ad7). GitHub metadata: Apache-2.0; LICENSE in root. Complete recursive tree (not truncated): 263 blobs, 332685626 bytes, 19 paths containing OCPP, 47149 bytes. README describes dedicated Pionix test events with real vehicles, not representative commercial operation.

Read all nine .log blobs in /ocpp/ directories at pinned revision via GitHub file API. All in Opel/Ampera-E/2023-01-13-din_spec_70121/ocpp. Literal action-name occurrence census (not parsed message counts): StartTransaction 0, StopTransaction 0, MeterValues 0, TransactionEvent 0, Authorize 0, Heartbeat 0, StatusNotification 36, BootNotification 18. Nine logs each 1565 listed bytes; HTML mirrors and other non-log blobs not inspected. No independent byte-level checksum verification or full 263-file audit. Thus the inspected OCPP logs lack the linked start/measurement/stop sequence; no usable cohort established. No raw messages copied to HealthCar. Other test protocol logs may support auxiliary engineering analysis, not P0.8/P0.9 acceptance.

## Field data routes

- [Caltrans DCFC reliability study](https://doi.org/10.1177/03611981241244798): 54 corridor chargers at 36 locations, session-end types available to authors; linked meter values and access unconfirmed. Corresponding contact tdgamage@ucdavis.edu (published article). Academic request drafted, not sent.
- [Korean commercial network](https://doi.org/10.1038/s41597-024-02942-9): 72856 sessions, 2337 users, 2119 chargers. Original paper describes charging errors and status sent in 30-second cycles, retries and separate retransmission of alarms/history. Public release is session-level; raw alarm/measurement access not established. Corresponding author Jinho Kim (GIST); contact route to verify.
- [California Energy Commission report CEC-600-2026-034](https://www.energy.ca.gov/publications/2026/results-field-tests-californias-electric-vehicle-charging-network-conducted), updated 2026-11-16: 3571 plug-in tests, 12586 additional observed ports, Jan 2024-Feb 2026. Authors explicitly state continuous charger data not yet available. Not a source of validated within-session prediction cohort.
- [DOE Livewire charging data](https://livewire.energy.gov/ds/calstart/charging): potential vehicle/EVSE linkage; published metadata mentions daily/session aggregation. Fault outcome linkage not established. No payload accessed.

## ChargeX semantic correction

[INL ChargeX MREC](https://inl.gov/chargex/mrec/): CX008 explicitly denotes a user pressing emergency stop; CX003 and CX018 describe derating, not necessarily termination; CX019 describes cable temperature causing charging cessation. Do not automatically map OCPP EmergencyStop to technical failure; existing synthetic candidate bucket is provisional and must be revised before actual use. Vendor error codes and StopTransaction reasons are distinct; no automatic equivalence to the HealthCar endpoint. ChargeX taxonomy is not an empirical dataset.

No source admission, no real model evaluation, no P0.8/P0.9 closure. Prior Hivemind, Autosun and Jiaxing requests remain unsent drafts; a reply cannot be expected before outreach.

### Outreach status correction

Gmail search confirms the initial Caltrans academic inquiry was already sent on 10 December 2026. A new draft was created in this turn but NOT sent; do not send as a duplicate initial request. No Caltrans response was established. The initial sent request supersedes the earlier implication that Caltrans outreach had not happened.

### Outreach and stop-code clarification

Korean study corresponding contact Jinho Kim, jeikim@gist.ac.kr, confirmed from [PubMed PMID 38429291](https://pubmed.ncbi.nlm.nih.gov/38429291/). Existing Korean, Jiaxing, Autosun and Hivemind drafts located; no new messages sent. Caltrans initial inquiry already sent on 10 December; duplicate draft must not be sent. No data access confirmed. ChargeX [MREC](https://inl.gov/chargex/mrec/) describes CX008 as user-initiated emergency stop; that taxonomy does not directly establish OCPP StopTransaction semantics. Accordingly EmergencyStop now maps conservatively to ambiguous, not technical candidate, pending provider-specific evidence. Lifecycle patch c34b1e5476a4a9753429e43ee7ff79eaac084059; integration guard count updated in 21d3c8a730c0c67d5f6870b496c9be1c53285510. Regression run results pending at registration. No target labels admitted or scientific gates closed.

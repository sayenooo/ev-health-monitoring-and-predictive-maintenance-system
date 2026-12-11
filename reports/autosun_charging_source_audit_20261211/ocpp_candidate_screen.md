# Charging B — further source screen (2026-12-11)

## Hivemind OCPP candidate — permission pending

Source [pinned repository](https://github.com/HivemindTechnologies/data-engineering-challenge/tree/79fc9e657288a68211c6587748da19ec079b2df0). GitHub API repository metadata returns license null; root inventory has README and two text files, no LICENSE. README describes operational messages obtained from charging infrastructure in a consulting challenge; whether actual logs, anonymized or simulated has not been independently established. README sample contains MeterValues, transactionId, connectorId, sample timestamps, current, voltage, power and SOC, as well as StatusNotification and heartbeat requests/responses. Full payload NOT downloaded or analyzed pending academic permission; no raw rows retained.

| File | Bytes | Git blob SHA-1 |
|---|---:|---|
| ocpp-data-many-chargers.txt | 38754456 | 1da51435d7a7450609ce9bc33fd79a9312c1f122 |
| ocpp-data-many-days.txt | 27088797 | ef5db6880923c45f9b3a106ff7c2e15380926b1a |

Metadata-only size 65,843,253 bytes. These are listed blob hashes, not locally verified payload checksums. Contact per [official imprint](https://hivemindtechnologies.com/en/imprint): info@hivemindtechnologies.com. Permission/semantics request drafted, not sent.

Conditional audit protocol after permission: pin revision, download and verify each Git blob and SHA-256, parse OCPP calls/results by file and charger/message ID, map StartTransaction response transactionId to charger and connector, link explicit StopTransaction reasons/timestamps, reject ambiguous reused keys and missing lifecycle boundaries, test overlap across files rather than assuming independence. Keep source stop-code taxonomy separate from HealthCar target; unknown/missing reasons and truncated captures are not controls. Exclude future samples and use verified receipt time or documented lag; preserve conflicts; do not equate heartbeat server time with meter receipt time. Confirm physical charger and network provenance. Report counts of complete/ambiguous/censored lifecycles and technical/normal/competing events by landmark before any fit. No raw message IDs or user identifiers in outputs.

## Controlled measurement candidates — auxiliary only

- [Power-quality disturbance dataset](https://doi.org/10.1038/s41597-026-06768-5), [OSF release](https://doi.org/10.17605/OSF.IO/94GKC): measured grid and battery/charger responses to programmed disturbances, including CAN-FD signals; programmed disturbance markers are not field technical termination labels. OSF file access not established in this screen. Candidate for controlled response validation only.
- [KIT 20 ms PHIL voltage step measurements](https://doi.org/10.5281/zenodo.22965111): five vehicle models in controlled tests; not an independent field charging network.
- [KIT charging behavior dataset](https://doi.org/10.5281/zenodo.17866847): 18 measurement datasets, 16 EVs, 12 manufacturers, charging UUID linked to high-frequency measurements; published schema does not establish technical stop codes. No payload audited.

Existing academic requests to Autosun and Jiaxing are drafts, not sent; inbox search for these contacts and Bolite found no matching incoming messages in this turn. No admission, no model score, no closure. Do not replace original P0.8/P0.9 with laboratory disturbance classification or tune on exposed Jiaxing test.

## Executed synthetic lifecycle parser — 11 December 2026

Script 5d0891fddcd31d1a23c0e9bebbb19cb8999c7c6d; workflow cb1b74a0d8848bfa830fbbc9c188e7a641ab6dc3. [Run 48751048440](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/actions/runs/48751048440) SUCCESS. [Run-log aggregate receipt](ocpp_synthetic_guard_receipt.json) contains 15 passed guard scenarios. No real data accessed. Pair messages by charger and message ID inside one capture, reject conflicting message keys, ambiguous transaction reuse, missing start/stop, unacknowledged stop, inconsistent connector/measurement times, and flag malformed capture. Narrow explicit-unit unphased outlet current/voltage/power support; exact sample-clock matches collapse within prefix, conflicting samples reject. Candidate reason families are unmapped, not target labels. Capture-level quality flag must be checked before any admission; results are aggregate diagnostic counts only. Source permission, real source adapter, cross-capture overlap, receipt clock and physical independence not verified. No real cohort audited, no model fitted, no P0.8/P0.9 closure.

## Source admission guard prototype

Script bf95058fcbb167c4febc68fa382c1615139bf76c; workflow 537659f2e25cd39a3c764335eba130854e6a2ea0; [run 48751330794](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/actions/runs/48751330794), status at review: completed/success. Synthetic normalized session records exercise cross-capture exact session overlap, shared physical post/vehicle/network IDs, interval overlap and missing identity mapping. Prefix eligibility uses sample AND receipt times, rejects pre-start samples/impossible receipt clocks/conflicting available values, excludes late and future measurements, requires at least three distinct timestamps and <=120s initial/inter-sample/staleness gaps. Nine required evidence references are structural review inputs, not authentication; even all-clear synthetic fixtures cannot authorize actual source use. Capture is not automatically a network or a split; owner-confirmed mapping and actual evaluation split remain prerequisites. No actual Hivemind payload, no model evaluation, P0.8/P0.9 open.

## Executed synthetic end-to-end integration

[Run 48751762240](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/actions/runs/48751762240) SUCCESS; [actual run-log receipt](ocpp_synthetic_e2e_receipt.json) retains 15 integration checks and 37 rerun component checks. Internal synthetic session sink connects parsed lifecycle records to explicitly supplied identity, receipt and active-state sidecars, then cross-capture and prefix guards. Two fabricated captures, 26 lines, two complete sessions and two structural review candidates at each 5/10/15 min landmark; zero training labels. Missing evidence, receipts, late receipts, missing/mismatched activity, missing or shared identity, malformed/incomplete captures block review. All-clear structural result is not real-data permission or scientific acceptance. Synthetic fixture sidecars are not evidence of real OCPP availability; actual provider adapters and verified provenance still required. Artifact bytes not independently checked. No actual Hivemind payload accessed, P0.8/P0.9 OPEN.

# P0.1 — SCUT measured vehicle telemetry source screen

12 December 2026 KST. Source: [Translab-SCUT Electric-vehicle-operation-data](https://github.com/Translab-SCUT/Electric-vehicle-operation-data/tree/f3bc3eb9132c46fc75e3e60662515dbaf7325c98). README inspected in the public repository, current commit identified via API. Ten public ZIP names, no payload inspection or acquisition. The author README states one month of operational data per vehicle is supplied and provides a contact for the full dataset. The README table's vehicle-level data-point counts sum to 12,837,307 (7 passenger vehicle aliases: 11,002,309; 3 bus aliases: 1,834,998). These are author-reported table totals, not a count of released archive rows. Full coverage may differ from the public month subset.

| Input | README metadata |
|---|---|
| Time | Acquisition timestamp, receipt clock not established |
| hv_voltage / hv_current | V / A |
| bcell_soc | SOC, precise scale and semantics not verified |
| bcell_maxVoltage / bcell_minVoltage | Cell voltage extrema, V |
| bcell_maxTemp / bcell_minTemp | Temperature extrema, degrees C |
| Vehicle IDs | Ten released aliases, physical EV/pack continuity unverified |
| Sampling | 0.1 Hz except vehicle 7 at 0.5 Hz, author reported |

Measured channels are promising for compatibility screening with original Battery A, not the Li V3 full per-cell voltage snapshot detector. The README does not document confirmed faults, event dates, normal-control follow-up, receipt clock or independence from exposed cohorts. Absence of a fault field is not evidence that a vehicle is normal. Data reuse permission remains unverified; repository license metadata retrieval unsuccessful. No raw data read, no labels constructed, no scoring or model selection.

Decision: metadata-only, owner-dependent candidate; prioritize existing Cao/Delaware requests over this lower-evidence lead. If an authorized custodian provides original measured telemetry linked to adjudicated dated outcomes, verify the channel contract, physical non-overlap and independent review per F12 before scoring. Passenger and bus domains must remain separate. No request sent by this PR. P0.1 PARTIAL / P0.2 NOT_ACCEPTED. See #175.

# P0.5 follow-up: physical motor evidence, 11 December 2026

No independent EV admission or score.

## Industrial NEV motor EOL

[Zhang et al., 10.1088/2631-8695/aeaac5](https://doi.org/10.1088/2631-8695/aeaac5), author manuscript sections 4.1–4.1.2, 4.6 and data availability. The reported 1,000 PMSMs comprise 952 normal and 48 faulty units. Labels use repeated production-line testing and engineering confirmation, rather than independent window labels. Operating regime is no-load speed ramps, approximately 500–3000 rpm. Data are confidential; qualified researchers can contact the corresponding author. Stronger candidate for separate motor-level transfer than generic EOL conformity. Raw data, identity non-overlap, per-fault categories and compatible waveform feature contract not verified. No access request sent in this increment. Not longitudinal in-service EV RUL. PDF text examined; screenshot retrieval unavailable.

## CORA rotating electromechanical system

[Saucedo-Dorantes et al., Scientific Data 13, 873 (15 April 2026)](https://doi.org/10.1038/s41597-026-07224-0), [publisher dataset](https://doi.org/10.34810/data2500). Article reports 1,878 files and 36 experimental conditions (nine states including healthy, four speed setpoints), five transient repeats and one stationary recording per condition. Induction motor and gearbox test bench, introduced faults; vibration 3 kHz, current 4 kHz, temperature 1 kHz, distinct time vectors. Not a fleet or natural failure chronology. Repeats/windows do not imply multiple physical motors. No longitudinal RUL acceptance.

Hosted primary metadata and bounded four-file signal audit prepared. Exact planned matching conditions are healthy/bearing-defect, F50 transient, repetition 1, Vx and C1. Publisher size and checksum required before numeric inventory; missing/restricted/oversize files reported without fallback to arbitrary selections. Only aggregate receipts; no raw data retained, no training or score. Scope is laboratory bridge feasibility, not Motor A field acceptance or Motor B degradation forecasting.

P0.5 remains WAITING_ACCESS. Existing Smart ECU, AI-Hub and prior EOL requests are not duplicated.

## First hosted attempt and format correction

[Run 48800666214](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/actions/runs/48800666214), job 150037500643, exact head `692837ab8e82fc3297f6f6d98c9b8beeae8d3658`: publisher v3.0, CC BY 4.0, 2,109 file records, 48,632,069,777 declared bytes, zero restricted records. Distribution: 1,966 TAB, 31 CSV, 36 MAT, 72 JPG, four TXT. All four exact CSV stems returned zero matches; **zero payloads verified**. [Initial aggregate receipt](../reports/p05_cora_motor_metadata_initial_20261211.json). The second attempt checks normalized filename and original filename aliases for CSV/TAB, verifies publisher default-access bytes and parses TAB delimiters. Bounded candidate metadata aids diagnosis without arbitrary file substitution. No raw signal admission until a matching checksum-verified payload is obtained. No model or field acceptance.

## Second hosted attempt and representation correction

[Run 48800951860](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/actions/runs/48800951860), job 150038492003, head `6870b96ef0992e7adbfc3b35a0d210524d95b2f2`: failed at download with ValueError: bounded payload exceeded. Filename matching reached the download path, but no verified payload or complete result was emitted. Dataverse documents the [original representation parameter](https://guides.dataverse.org/en/6.11/api/dataaccess.html); the default representation can differ from the stored original. The next attempt tries original and default with a hard 10 MiB cap per request, records size and checksum comparisons, and admits signal bytes only on exact publisher checksum match. A size discrepancy is explicitly recorded, not silently ignored. This change does not change the sample selection, request the entire archive or waive the checksum. Unmatched representations remain NO_CHECKSUM_MATCH. No physical EV acceptance.

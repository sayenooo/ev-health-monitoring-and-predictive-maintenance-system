# EVBattery dataset2 — actual full archive structural audit (2026-12-11)

Source: user supplied Google Drive original archive name. The working copy was independently rehashed: 418251471 bytes, SHA-256 265e3a7b6cedcd8a6c1844c20c9e69f0de7dcdee07f10816c29479791366107f, matches Drive metadata. Publisher checksum comparison not established. Dataset1 transfer failed HTTP 413 (812110847 bytes exceeds connector limit); dataset3 excluded because of known NC2023 overlap.

Full streaming scan reached end of archive in the Python environment using a restricted legacy NumPy reader (not unrestricted pickle.load or torch.load). No archive extraction. Separate label CSV not read; embedded metadata was deserialized but label values were not accessed or used. Only car and charge_segment metadata were read; no IDs or individual records exported. Results are actual computed aggregates, not curator estimates.

| Check | Observed |
|---|---:|
| 128x8 floating-point snippets decoded | 472829 |
| Scalar time rows, including overlapping windows | 60522112 |
| Distinct released car IDs | 198 |
| Distinct (car, charge_segment) pairs | 63960 |
| All finite | 472829 |
| Exact nominal clock 0,10,...,1270 | 472829 |
| Max cell voltage >= min cell voltage throughout | 472827 |
| Max temperature >= min temperature throughout | 472829 |
| All currents <= 0 | 472829 |
| All-zero current snippets | 0 |
| Distinct exact float64 little-endian array SHA-256 values | 472813 |

Two snippets violate voltage extrema order. Sixteen excess exact duplicate arrays exist; this is not the number of duplicated physical EVs and does not establish cross-release overlap. No values corrected or dropped. All counts are before QC exclusions. Overlapping windows are not independent observations.

Channel ranges in nominal source order (per curator schema, not independently established physical semantics):

| Channel | Min | Max |
|---|---:|---:|
| volt | 3.1230769231 | 4.4087912088 |
| current | -264.2 | -0.1 |
| soc | 0 | 100 |
| max_single_volt | 3.184 | 4.216 |
| min_single_volt | 2.952 | 4.141 |
| max_temp | -3 | 53 |
| min_temp | -4 | 48 |
| timestamp | 0 | 1270 |

Publisher anonymization and overlapping windows prevent calendar-time or lead-time claims. 198 released IDs are not proof of 198 independently adjudicated physical EVs. No label metrics, model fits, external scores or physical independence claims. Dataset2 alone reportedly has one positive EV according to published metadata, not confirmed by this scan.

Reproduction candidate: `python scripts/audit_evbattery_dataset2.py /private/battery_dataset2.tar.gz`. The committed CLI is a packaging of the executed interactive scan; the exact CLI has not independently been rerun. It accepts only the specific known byte hash; restricted NumPy deserialization is not a general sandbox. Use a disposable offline environment. No source bytes or private Drive links committed.

Next: obtain dataset1 in verified parts or run a local copy; compare content fingerprints with all exposed NC2023 source records, resolve tolerance matches and source identity, verify publisher checksums and independently adjudicated fault outcomes, freeze candidate and thresholds before evaluation. All scientific acceptance flags remain false.

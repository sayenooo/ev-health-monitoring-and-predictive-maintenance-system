# EVBattery source identity and exact overlap preflight — 11 December 2026

## Executed metadata reconciliation

Read the saved original Figshare API response from `components/battery/ev_validation/data/source_audit/prior_evbattery_metadata.json` (Git blob `7ea2e37ca1100edbd24b4d04fa87df3c67f54ad1`) and independently queried current Google Drive metadata for the three supplied archives. Compared size and MD5 for all three names programmatically. All three size and MD5 comparisons passed. The saved version-1 Figshare record states CC BY 4.0; this corrects the earlier curator-based tentative licensing note. DOI: https://doi.org/10.6084/m9.figshare.23301881.v1.

| Archive | Bytes | Matching MD5 |
|---|---:|---|
| battery_dataset1.tar.gz | 812110847 | 2275beb485c85198cb6b6ff33b5c6816 |
| battery_dataset2.tar.gz | 418251471 | 726fb75958e19d1bfed35a945187deb7 |
| battery_dataset3.tar.gz | 177847087 | 78121cca0132b80efa93098e6cf3d773 |

This is a reconciliation of provider metadata and a previously saved publisher response, not a new publisher API query or local rehash of all three files. Dataset2 structural audit is recorded separately. No raw files or private Drive IDs committed.

## Exact overlap screen — implemented, not executed

Read the existing exposure registry: 347 disclosed development rows, not a fresh external cohort. Read `nc2023_full_sources_error_analysis.json` for pinned NC2023 archive names/sizes/SHA-256. Existing source reader and prior overlap algorithm were reviewed. Added `scripts/screen_evbattery_nc2023_overlap.py` to compare candidate archives 1 and 2 separately against all three NC2023 archives; dataset3 excluded due to known overlap. Fingerprint is exact little-endian float64 SHA-256 of channels 1–6, excluding voltage definition and transformed time. The script requires the selected candidate and all three exact NC2023 archives; it fails on missing or mismatched bytes or unexpected vehicle counts. It does not read separate label CSVs or use embedded label values. It outputs aggregate matches only, not IDs or raw hashes. Exact matches demonstrate shared signal content, not necessarily the same physical vehicle without adjudication; absence of matches cannot establish independence. Tolerance matching, cross-candidate overlap, independent physical identity and dated outcome evidence remain open.

```powershell
python scripts/screen_evbattery_nc2023_overlap.py --candidates-dir "D:/HealthCar-private/evbattery" --nc2023-dir "D:/HealthCar-private/nc2023" --candidate battery_dataset2.tar.gz --output "D:/HealthCar-private/dataset2_overlap.json"
python scripts/screen_evbattery_nc2023_overlap.py --candidates-dir "D:/HealthCar-private/evbattery" --nc2023-dir "D:/HealthCar-private/nc2023" --candidate battery_dataset1.tar.gz --output "D:/HealthCar-private/dataset1_overlap.json"
python -m pytest -q tests/test_screen_evbattery_nc2023_overlap.py tests/test_acquire_evbattery.py
```

Paths are examples. The existing restricted NumPy reader is not a general-purpose sandbox; use only verified archives in a disposable offline environment. Current Drive listing still has unsplit dataset1 and no NC2023 raw brand archives. Container execution returned a client error, so no new local readback, overlap scan or test run was possible this turn. Added synthetic tests; wait for hosted CI evidence before claiming they passed. No external model scores or acceptance flag changes. Also corrected acquisition utility to accept Figshare's actual download_url key, with a regression test.

Status: METADATA_MATCH_PASS; EXACT_OVERLAP_SCREEN_IMPLEMENTED_NOT_EXECUTED; INDEPENDENT_EV_VALIDATION_OPEN.

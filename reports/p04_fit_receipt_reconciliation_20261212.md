# P0.4 — unified prospective fit-receipt reconciliation, 12 December 2026

Six retained receipt Git blobs are pinned in the verifier. Counted 50 historical pilot fit calls: NASA 4, Motor 22, Inverter 8, Thermal 12, Charging A 1 and Charging B 3 (two Platt calibrator fits). Therefore 48 estimator fit calls and two calibrator fits. Baseline evaluations are not fit calls. Recounted actual receipt structure and checked declared group-list overlap for 27 full manifests in this review; all 27 have disjoint declared groups. Inverter 8 fits retain aggregate hashes only; Thermal 12 retain group counts, not memberships; Charging B three calls use temporal roles, not independent posts (155841 test rows on training-seen posts). No claim that all 50 have independently inspectable group lists.

New verifier checks pinned receipt bytes, count inventory, digest format, role counts, explicit group overlap where available, Charging B temporal boundaries and conservative scope flags. Seven regression cases, CI pending. Does not rehash unavailable source arrays or temporary serialized model artifacts, verify physical identities, retrain, or prove historical training membership. No RC4 change. P0.4 remains PARTIAL.

```bash
python scripts/reconcile_p04_fit_receipts.py
python -m pytest -q tests/test_reconcile_p04_fit_receipts.py
```

CI follow-up: the first verifier incorrectly required the early and later calibration subsets to exhaust the full calibration role. The original pilot explicitly purges early rows whose label is not available before the midpoint. The stored counts reconcile as 28,751 + 28,768 + 16 = 57,535. The final accepted calibrator is fitted on all 57,535 calibration rows. Corrected the count check to preserve the exact 16-row exclusion; no data or original receipt changed. New CI required.

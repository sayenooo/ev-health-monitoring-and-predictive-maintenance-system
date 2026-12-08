# Thermal C2–C4 — retained-export calibration study (8 December 2026)

## Evidence and execution
Original ZIP SHA-256 6da89f202900fcab9d2d624ae4fcb34155a7d3c1ea70ad189a22c1a0d254e8b4 and all 66 internal evidence hashes verified locally. Parsed all 205,393 common-contract records, including 36,185 unavailable and 169,208 valid. All 206 original notification identities match the archived episode table. Verified original model identifiers, horizons, independent vehicle roles, calibration session disjointness, original interval radii, monitoring review flags, and absence of future truth in issued forecasts. All 51,709 10-second monitoring estimates matched observations and reproduced per-vehicle MAE, coverage and interval width to 1e-10. For longer horizons, match each issued forecast to an observed monitoring record by exact asset, segment and target timestamp. There are 168,958 matched total and 250 unmatched longer-horizon forecasts; the latter were not imputed or scored. No new raw-Parquet decoding, training, inference or full original replay: PyArrow was unavailable locally, and dependency installation failed. This study reads the retained JSONL export, whose forecast inventory was selected retrospectively for target availability.

## Frozen exploratory comparison
Original point predictions and fixed calibrated intervals preserved. New session-local rule: after 30 available, matured outcomes for the same EV, source segment and horizon, use rank 28 of the last 30 absolute residuals; otherwise retain original radius. No outcomes later than issue time admitted. Missing feedback skipped; reset at source segment boundary. Four original EVs, all previously exposed. No claim of prospective independent evaluation. 930 future-observation perturbation prefix checks on segments with at least 60 records, across 4,393 segment/horizon groups. Four local unit tests passed.

| Horizon s | matched / total | Macro EV MAE C | Pooled RMSE C | Fixed coverage | Rolling coverage | Fixed width C | Rolling width C |
|---|---:|---:|---:|---:|---:|---:|---:|
| 10 | 51709 / 51709 | 0.286320 | 0.411177 | 89.2901% | 89.5647% | 1.277642 | 1.321974 |
| 30 | 46602 / 46704 | 0.366103 | 0.490241 | 89.1249% | 89.3052% | 1.529505 | 1.569508 |
| 60 | 40141 / 40227 | 0.454375 | 0.599082 | 89.3451% | 88.8219% | 1.914960 | 1.921473 |
| 120 | 30506 / 30568 | 0.602504 | 0.789842 | 91.8770% | 89.8217% | 2.810439 | 2.696657 |

Coverage and width pooled on matched rows, not equal-vehicle averages; long-horizon metrics are subset estimates, not the full archived Parquet results. Original 10 s reference reproduced. Rolling calibration does not deliver 90% pooled coverage at any horizon and degrades +60/+120. Retain the fixed policy. No point forecast or warning policy changed.

## Temperature threshold and source limitations
The original protocol explicitly excludes an overheating threshold forecast: no verified manufacturer threshold, pump/fan/flow channels, or service/failure ground truth. Value ID 1269 describes inverter inlet coolant temperature, and its published -40 to 200 C range is a signal QC range, not a safe operating threshold. Do not assign physical overheating labels from this range or use arbitrary temperature thresholds as maintenance events. Independent family/EV transfer remains open. C2–C4 remain partial for the full target scope; scoped temperature forecasting remains valid.

## Reproduce
```bash
python scripts/evaluate_thermal_retained.py "<original Thermal ZIP>" --output thermal_retained_results.json
python -m pytest -q tests/test_thermal_retained.py
```
Python 3.13.5. Script and tests verified byte-identical to the locally executed files. Full CI pending at PR creation. PR #59 CI 47984249828 passed and merged at 1c6699cc68126e42d1028f121588d3fffaea61dc. Next: Charging C2–C4, including chronological session risk and station transfer feasibility; no global G5/G6 status change.

# Motor C2/C4 — causal smoothing on PRONOSTIA, 2026-12-08

Original Motor package SHA256 d9a4a245bc387fdee7f8dbf9de8e7354742e22177b025b70e79e974dfdd44472 verified. Original independent verifier returned 72 checks (55 archived core checks and 17 re-executed independent checks); this is not 72 new tests. The new study uses retained precomputed laboratory bearing features, not raw waveform re-extraction or independent EV traction motors.

## Protocol and result
Fixed four candidates before computing this run: persistence, causal six-observation mean, causal six-observation median, and 0.1-damped extrapolation of the past 50-second slope over 300 seconds. Preserve the original six outer bearing roles; choose the candidate using tuning bearing MAE only. Calibrate the 90% residual rank separately on the original calibration bearing, clip lower interval to zero. No fitting on outer test targets, no later selection based on the outer table. Prior studies exposed all six bearings, so this is retrospective and not prospective preregistration.

7315 scored origins from 7532 precomputed observations. All original persistence fold MAE/RMSE and target values reproduced to 1e-12. 12 future-perturbation prefix checks passed. Three new local unit tests passed.

| Method | Mean bearing MAE | Mean bearing RMSE | Mean bearing coverage | Mean bearing interval width |
|---|---:|---:|---:|---:|
| persistence | 0.0406895469 | 0.0834573216 | 0.8409958105 | 0.1194737451 |
| mean6 | 0.0384641062 | 0.0835504006 | 0.8151592717 | 0.1078665415 |
| median6 | 0.0383635854 | 0.0839263740 | 0.8169284636 | 0.1091075747 |
| damped_trend | 0.0470293617 | 0.0870118386 | 0.8376489382 | 0.1380298335 |
| tuning_selected | 0.0396171981 | 0.0840011298 | 0.8193810719 | 0.1159284444 |

Tuning selected persistence in folds 1–2 and median6 in folds 3–6. Relative improvement of the selection policy versus persistence is 2.63544%, below the original 5% usefulness criterion. Fixed mean and median show 5.4693% and 5.7164% lower MAE on exposed outer results, but post-hoc promotion is not justified. Selected RMSE and interval coverage deteriorate. Retain persistence. Nominal 90% coverage remains unmet. Mean bearing metrics are not pooled per-origin metrics.

## Reproduction
```bash
python scripts/evaluate_motor_smoothing.py "<original Motor ZIP>" --output motor_smoothing_results.json
python -m pytest -q tests/test_motor_smoothing.py
```
The script emits 24 candidate/fold rows and summaries, verifies archive SHA and original reference metrics, and checks causal prefix invariance. CI pending at publication. No runtime model changes or full scientific acceptance. Remaining C2/C3/C4 gaps include independent EV traction-motor observations, physical fault outcomes and independent longitudinal validation; C5/C6 remain open for full scope.

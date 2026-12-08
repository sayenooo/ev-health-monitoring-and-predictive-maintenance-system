# Motor C3 — all-branch joint regime holdout and notification burden
8 December 2026. Continuation of PR #57, CI run 47983108099 passed and merged at d908628351d959c41d8699ff9d3472274dbf5301.

## Executed protocol
Original pinned Motor ZIP, same 12 bearing/regime partitions, 952 unique laboratory recordings, 12 bearings, 4 nominal operating regimes. Each of currents, vibration and fusion evaluated on all 952 records, with the original five candidates, tuning-only selection, refit fit+tuning and separate calibration. All three branches ran in one local experiment: 180 candidate/partition rows, 216 trainable estimator fits (including 72 vibration repeat fits), 2,856 selected-policy predictions. Excluded held-out operating regime from fit/tuning/calibration. This uses previously exposed Paderborn precomputed features, not new waveform extraction or independent traction-motor validation.

| Branch | Original F1 | Joint F1 | Joint recall | Joint FPR | Joint simple baseline F1 |
|---|---:|---:|---:|---:|---:|
| Currents | 0.630972 | 0.564961 | 0.686301 | 0.544765 | 0.564961 |
| Vibration | 0.747879 | 0.647430 | 0.754465 | 0.452083 | 0.586108 |
| Fusion | 0.619038 | 0.557716 | 0.458361 | 0.333333 | 0.557716 |

Bearing-balanced pooled classification metrics; distinct from mean fold metrics. All three deteriorate versus the original evaluation. In the 900 RPM regime, current recall is 0.941667 but FPR is 0.825; fusion recall is only 0.158333 with FPR 0. Vibration repeat matches PR #57. No selection based on these retrospective outer results.

## Notification policy
Replay the original rule without tuning: independently per bearing and condition, sort source time/member, clear history at nonpositive or >30 s gaps, require current flag plus at least two flagged records in the last three, and apply 60 s cooldown. All archived original notification flags were reproduced exactly for 2,856 branch-record pairs. Three local tests passed: gap/cooldown, bearing/condition isolation, duplicate rejection.

| Branch | Original all | Joint all | Original healthy-label | Joint healthy-label | Original damaged-label | Joint damaged-label |
|---|---:|---:|---:|---:|---:|---:|
| Currents | 141 | 137 | 59 | 70 | 82 | 67 |
| Vibration | 102 | 128 | 25 | 50 | 77 | 78 |
| Fusion | 80 | 82 | 21 | 34 | 59 | 48 |

These are integer notification counts on recordings with a static bearing label. They are not event-level precision/recall, false alarms per field operating hour, or failure lead time. Total notices need not increase for burden on healthy-labeled bearings to increase. The original rule lacks a calibrated field closure/alert budget; no claims about deployment safety. Do not retune using held-out results. No existing model or runtime policy replaced. The comparison supports retaining current scope and recording an explicit regime-transfer gap.

## Reproduce
```bash
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python scripts/evaluate_motor_all_regimes.py "<original Motor ZIP>" --output all_results.json
python -m pytest -q tests/test_motor_warning_burden.py
```
The original vibration-only script remains unchanged. Full local output contains 180 rows and 15 branch/regime summaries. Full repository CI for this revision pending. C2 independent traction-motor data and C3/C4 scientific scope still open; dated defect onset and representative exposure needed for episode metrics. Next work: Inverter C2–C4, preserving Motor as scoped laboratory research.

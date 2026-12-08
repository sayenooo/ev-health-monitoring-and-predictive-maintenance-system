# Motor C3 — joint bearing and regime holdout (vibration), 8 December 2026

## Executed experiment
Motor Subplan §6 explicitly requests holding out the operating regime as well as the physical bearing. This retrospective sensitivity experiment retains the three original outer bearing partitions and, for each of the four nominal RPM/torque/force regimes, removes that regime from **fit, tuning and calibration**. Test uses only that regime on the original test bearings. The same five original model methods and original selection/calibration functions are loaded only from the SHA-256-pinned Motor ZIP. Candidate choice uses tuning macro F1, refit uses fit+tuning, threshold uses separate calibration bearings. Test labels do not select models or thresholds. Vibration+nominal context only, not the current/fusion branches. All 12 partitions were executed, 952 unique recordings from 12 bearings, 238 recordings per regime, 60 model/fold/regime evaluations. All recordings were scored once for each selection policy, matched to prior archived predictions by source member. 72 trainable estimator fits (three estimators x two fit stages x 12 partitions); majority and RMS rules also evaluated. No primary waveform re-extraction.

| Regime | Original macro F1 | Joint holdout selected macro F1 | Joint holdout tuning-selected baseline macro F1 | Selected recall | Selected FPR |
|---|---:|---:|---:|---:|---:|
| N09_M07_F10 | 0.833066 | 0.485714 | 0.495798 | 0.333333 | 0.333333 |
| N15_M01_F10 | 0.720790 | 0.752616 | 0.654017 | 0.833333 | 0.325000 |
| N15_M07_F04 | 0.691474 | 0.580326 | 0.536849 | 0.866667 | 0.650000 |
| N15_M07_F10 | 0.746032 | 0.729485 | 0.580420 | 0.991667 | 0.500000 |
| ALL (bearing balanced) | 0.747879 | 0.647430 | 0.586108 | 0.754465 | 0.452083 |

Original overall recall/FPR 0.793750/0.296955. Joint overall bearing-weighted confusion TN=3.2875, FP=2.7125, FN=1.473212, TP=4.526788 (weights, not integer counts). Original overall F1 reproduced from retained predictions. Joint holdout selected policy beats its separately tuning-selected simple baseline by +0.061322 pooled bearing-balanced F1, but loses 0.100449 against the original protocol which trained on the test regime. Mean of 12 fold/regime F1 values is 0.581292 vs 0.490970 for its simple baseline. Aggregations are distinct. The selected procedure includes baseline candidates; do not present the gain as pure ML improvement or as the original protocol's acceptance decision.

Particularly weak generalization in 900 RPM regime; false positive rate 65% in reduced-force regime. No claim that these rates satisfy an operational alert budget. No dated fault-onset labels; static damage class is not an event-time target. Existing warning policy and model retained. Already-exposed Paderborn laboratory objects, not an independent EV traction-motor cohort. No C3 closure or global G5/G6 change.

## Reproduce
```bash
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python scripts/evaluate_motor_regime.py "<original Motor ZIP>" --output motor_regime_results.json
python -m pytest -q tests/test_motor_regime.py
```
Executed locally on Python 3.13.5 / sklearn 1.8.0 / pandas 2.2.3 / NumPy 2.3.5; three local tests passed (partition, overlap rejection, weighting). CI pending for exact repository revision. PR #56 research CI run 47982028231 passed and was merged. Next: current/fusion transfer and warning-burden analysis, then Inverter. Keep independent traction-motor source gap open.

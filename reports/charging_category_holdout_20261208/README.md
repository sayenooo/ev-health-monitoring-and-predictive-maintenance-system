# Charging A — joint condition-group and disturbance-category holdout

Executed 8 December 2026. Original ZIP SHA-256 9907a93b1be4d515933a3dfa29d66b723b0e67f87a8913b1bd91d998f7ab4160 verified. Rebuilt current/voltage snapshots and causal features directly from the 238 original released CSVs. Verified nested source hashes, frozen role manifest and each trial's SHA-256 and row count. The four original persistence per-fold macro-trial MAEs and sample counts match to 1e-12. 200,727 scored windows, 238 future-perturbation feature-prefix checks passed. Initial reference comparison exposed pandas index alignment in macro aggregation; converted predictions to arrays, corrected and reran successfully. Three local unit tests passed.

## Protocol

For each disturbance category and original test fold, exclude the entire category from training, selection and calibration; preserve original condition-group splits and original 0.1s horizon. 39 nonempty test partitions (Frequency Deviation absent from fold 3), ten categories, 82 original condition groups. Persistence, linear trend and Ridge delta (alpha=10) compared; RF not retrained in this extension. Use original tuning macro-trial MAE criterion: replace persistence only if candidate improves >=5%. Intervals use the original empirical finite-sample 90% residual rank on the distinct calibration fold. Category is used only to partition, not as a prediction feature. Exactly 39 Ridge fits, 117 candidate/partition evaluations. All 200,727 windows scored once per policy.

| Policy | Macro trial MAE A | Pooled MAE A | Pooled RMSE A | Pooled coverage | Mean width A |
|---|---:|---:|---:|---:|---:|
| Selection policy | 0.11001625487848489 | 0.09682653554330009 | 0.3351278869376689 | 97.17078419943506% | 0.4 |
| Persistence | 0.11001625487848489 | 0.09682653554330009 | 0.3351278869376689 | 97.17078419943506% | 0.4 |

Persistence selected in 39/39 partitions. Lowest partition coverage 94.4020%; lowest category-level pooled coverage Transient Overvoltage 94.7072%. Conservative intervals exceed nominal 90% on this retrospective sample; no guarantee for future vehicles. Original four-fold mixed candidate result (macro MAE 0.108326 A) uses a different protocol and RF candidate and is not a same-split ML comparison. No model promotion, no episode budget recomputation, no field failure diagnosis. Source release describes interpolation; only causal processing of released CSVs demonstrated. Physical EV/EVSE IDs and actual failure outcomes remain unavailable.

## Reproduce
```bash
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python scripts/charging_category_holdout.py "<original Charging ZIP>" --output charging_category_results.json
python -m pytest -q tests/test_charging_category_holdout.py
```
Python 3.13.5. Local script/test blob hashes verified against repository bytes. CI pending at PR creation. Prior PR #61 passed research CI 47985880987 and merged at eaf8f58e3b6dc9023dfd3cfc1e3abffc01f181f0. Keep original charging A and B runtime selection unchanged; advance scoped C5/C6 integration with explicit open scientific limitations.
# F03 completion evidence and F04 group sensitivity — 10 December 2026

Base main 34badb4fb22e4c477693223cfd3c38cd856f4d99 after PR #79 merged. Original CI run 48491650518 succeeded. Downloaded its actual strict-calibration summary artifact 16373464461, archive SHA-256 344337fb917209569dea5d98f6ee260e0efc5711de6a45f2b253b40446768ef1, inner JSON SHA-256 69ee6c5afceca3d2d9a6a98e1ba00f5aa12137ac1f63433cc7c36e226434e922. The receipt records 15 outer folds, 120 inner fits, 15 final fits, zero outer calibration/selection overlap, and 347 disclosed EVs. CI verifies the two-old-feature-candidate protocol; this is not the full six-candidate v11 experiment and not a fresh cohort.

| Brand | TP/FN/FP/TN | ROC-AUC | AP | Recall | FPR | All gates |
|---|---|---:|---:|---:|---:|---|
| 1 | 19/11/13/155 | .835317 | .619777 | .633333 | .077381 | FAIL |
| 2 | 10/6/2/31 | .773674 | .688129 | .625000 | .060606 | FAIL |
| 3 | 6/3/8/83 | .945055 | .499236 | .666667 | .087912 | FAIL |

All three fail recall >= .70. No promotion or threshold change. The final winners are logistic 3/5 and ET 2/5 for Brand1 and Brand2; ET 5/5 for Brand3. Descriptive exact-binomial recall intervals (not independent prospective performance guarantees): Brand1 .43856–.80070, Brand2 .35435–.84802, Brand3 .29930–.92515. FPR intervals .04184–.12869, .00743–.20226, .03872–.16589. These intervals do not account for shared training sets, model selection or previous cohort exposure. F03 PASS_SCOPED for historical decision trace and execution of corrected two-candidate procedure. Full six-candidate correction requires source restoration and a new freeze; future independent validation requires new physical EVs. Preserve original model outputs.

## F04 executed paired group sensitivity

Read historical tables from all five original ZIPs after matching full SHA-256. The new auditor is Git blob 7f18bbcb65af8f78df35ad66a4b52f66927b254d, identical to executed local file. Actual output JSON SHA-256 55e26f5c56a5d9a345a88556a019aa5729189543db21d7f774327d92507cb7d3. Eighteen paired comparisons; equal weight per group/fold. Leave-one-group-out means recomputing the summary after omitting one retained group's score, **not refitting or cross-validation**. These ranges are descriptive sensitivity, not confidence intervals. The original splits share training data, and some groups are not physical objects. No model changed.

| Comparison | Groups | Gain | Omit-one range | Wins/ties/losses |
|---|---:|---:|---:|---|
| Battery A selected vs electrical Ridge | 8 trips | -9.21% | -18.37 to +8.66% | 5/1/2 |
| NASA +1 vs persistence | 4 cells | +17.34% | +15.48 to +18.74% | 4/0/0 |
| NASA +5 vs persistence | 4 cells | +19.52% | +15.47 to +28.27% | 4/0/0 |
| NASA +10 vs persistence | 4 cells | +27.87% | +23.65 to +34.29% | 4/0/0 |
| NASA +1 vs mean drift | 4 cells | 0% | 0% | 0/4/0 |
| NASA +5 vs mean drift | 4 cells | -9.37% | -14.68 to +3.26% | 1/2/1 |
| NASA +10 vs mean drift | 4 cells | -4.74% | -8.76 to +3.27% | 1/2/1 |
| Motor A currents ML vs baseline | 3 folds | -0.06865 F1 | -.11889 to +.00775 | 1/0/2 |
| Motor A fusion ML vs baseline | 3 folds | +0.06572 F1 | -.12197 to +.23675 | 2/0/1 |
| Motor A vibration ML vs baseline | 3 folds | +0.07765 F1 | -.15501 to +.25469 | 1/0/2 |
| Motor B selected vs baseline | 6 bearings | -16.31% | -20.04 to -10.13% | 0/3/3 |
| Inverter A tuning-selected ML vs tuning-selected baseline | 4 devices | +21.79% | -4.01 to +30.99% | 2/0/2 |
| Inverter B tuning-selected ML vs tuning-selected baseline | 4 devices | -13.54% | -21.23 to -4.41% | 1/0/3 |
| Thermal +10 s selected vs persistence | 4 vehicles | +2.08% | +.95 to +2.79% | 2/2/0 |
| Thermal +30 s | 4 vehicles | +17.19% | +16.71 to +17.45% | 4/0/0 |
| Thermal +60 s | 4 vehicles | +25.94% | +24.56 to +26.79% | 4/0/0 |
| Thermal +120 s | 4 vehicles | +34.13% | +31.08 to +35.85% | 4/0/0 |
| Charging A selected vs persistence | 4 condition-group folds | +1.60% | 0 to +2.15% | 1/3/0 |

The Inverter A ML-only comparison is distinct from historical **selected procedure** (1.9% gain, 80.9% coverage); do not replace the latter with 21.79%. Battery A trip-average and Charging A equal-fold macro-trial averages differ from original pooled-window/global macro-trial metrics. Motor A is absolute mean-fold F1, not pooled bearing-balanced F1.

Selected NASA coverage for B0006: +1 .76543, +5 .46203, +10 .43791. Two of four cells fall below nominal .90 at each horizon. Selected Motor B worst coverage .66268 (Bearing1_2); four of six below nominal. Thermal worst coverage .87272/.86768/.86421/.86001 for +10/+30/+60/+120, respectively; three/two/three/one vehicles below nominal. Charging A worst fold .90226. These motivate conservative uncertainty wording, no claim of guaranteed future interval coverage. Thermal B direction of improvement survives every single vehicle omission, but four vehicle IDs from one family do not establish fleet generalization.

Reproduce: `python scripts/audit_group_sensitivity.py "<original ZIP directory>" --output acceptance.json`. Four local synthetic tests passed; hosted CI pending. The first local draft had a mistyped Motor SHA pin, corrected before successful execution; no source changed. F04 remains PARTIAL: need separately quantify Charging B station/temporal error concentration and forecast evaluation coverage, then evaluate actionable warning lifecycle (F05). No new independent test, no new calibration policy, no claims of full acceptance.

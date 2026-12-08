# G5/G6 — separate companion recomputations, 8 December 2026

PR #66 passed research CI 47998949001 and merged at 9e8f61ee471d8095bcf7141862c2617385368fd9. Reused source-only kits from the already tested inference revision, verified original Battery and Charging ZIP digests. Python 3.13.5; PyArrow absent.

## NASA SOH
Extracted original Battery ZIP's results/nasa_unseen_cells/heldout_cell_predictions.csv. Git blob f81e5cec140a292f8deb8a801433d2066d11f782 matches committed Iteration15 input. Executed the original evaluate_replay function with default settings. 1,784 predictions, four policies, 7,136 rows. Policy summary and prequential prediction CSV SHA-256 match the earlier combined-workflow and recovery receipts exactly. This is replay of frozen lab forecasts, not re-fitting the original model or prospective validation.

## Charging B
Read the original CSV via pinned source archives, reconstruct history with the existing independent prefix-sum verifier, and compute calendar features and original chronological role boundaries. Original frozen HistGradientBoosting and calibrator scored 155,841 sessions from 441,077 raw and 441,072 valid rows. Strict reference gate compared every generated event, including all non-probability fields and recommendations: zero roundoff rows, maximum numeric delta 0.0, original reference SHA unchanged. 14,785 notifications, Brier 0.0801004394, AP 0.4557269558, AUC 0.8040864429. No refit or test-tuned policy. A negative control changing the first probability was rejected and the frozen reference SHA remained unchanged. Portable script was executed successfully; runtime 13.10 s including ZIP extraction, CSV feature reconstruction, inference and verification. Repository readback matched executed script Git blob fee2a130e457a97699be863cd20044d10321ebcf.

```bash
python scripts/verify_charging_csv_companion.py "<original Charging ZIP>" --output-dir "<fresh external directory>"
```

The CSV path avoids the unavailable Parquet dependency; it does not execute the full focused Charging runtime (560,329 normalized rows), original full verifier's other candidate metrics, or the combined orchestration and failure-recovery stages. The 18-source rerun in PR #66 and these companions were executed separately. No fresh combined workflow receipt, global acceptance change, independent EV claim or model promotion. Hosted CI pending for this PR. See acceptance.json for the actually observed hashes and metrics.

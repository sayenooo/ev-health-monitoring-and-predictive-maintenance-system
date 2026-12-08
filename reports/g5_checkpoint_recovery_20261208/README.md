# G5/G6 checkpoint recovery — 8 December 2026

PR #67 passed research CI run 48003133038 and merged at 793cd9ad47d696ade25344221e0d57e1beade2fe.

A new local combined CSV-alternative execution attempted preparation and inference for all 18 original archive sources, NASA SOH delayed-feedback replay, then frozen Charging B CSV recomputation. Python 3.13.5, exact source-only kit, three parallel source workers and one numerical-library thread per process. The execution environment interrupted the command after the 18 sources and NASA completed and Charging B started. The interrupted output directory contains no workflows.json success receipt; no uninterrupted combined acceptance is asserted. Charging B was then rerun in a separate fresh output directory using the merged PR #67 verifier.

## Executed checkpoint verification
- Five original ZIP digests match the registry.
- All 18 source output SHA-256 values match the previously published clean-checkout stream hashes (local reference projection from the previously verified receipt).
- 10,957 normalized source events: 10,729 available, 228 unavailable, 80 reviews, four notifications. All adapter receipts passed.
- NASA input matches Git blob f81e5cec140a292f8deb8a801433d2066d11f782; both policy_summary.csv and prequential_predictions.csv match the prior SHA-256 values 67fea4eb57eb4063fe51f01bdefac9c936f9584c46aedc4dc74def8a97d03770 and 9f6435ee7573ae192aa7392612c5fefca8020516030f972aec4dbf665609634b. 1,784 initial forecasts and 7,136 policy rows.
- Charging B fresh retry: 155,841 probabilities, 14,785 notifications, maximum numeric delta 0, all strict nonprobability fields match, frozen reference unchanged; 14.72895 seconds. Brier 0.08010043940764394, AP 0.45572695580017597, AUC 0.8040864429241592. The altered-prediction negative control passed. Reference SHA-256 bca2a17b5405ba7911c61b1a573565e03dbd7b8530b82f7fc6f62edbe00535a7.
- Executed the new checkpoint verifier on actual outputs, then replaced TripA01's expected hash with zeros in a copied reference. It rejected the mismatch with nonzero exit and did not publish the requested report.

The checkpoint verifier does not execute inference itself and trusts the declared Charging strict-gate receipt for recomputation; it independently hashes the frozen reference bytes and source/NASA artifacts. Its output is a checkpoint-verification receipt, not a substitute for the original combined acceptance report. For authentic evidence use the repository reference and registry at the tested revision.

```bash
python scripts/verify_g5_checkpoint_recovery.py \
  --interrupted-run <run-with-source-and-nasa-outputs> \
  --charging-retry <fresh-csv-companion-output> \
  --registry components/research_packages.json \
  --packages-dir <original-zip-directory> \
  --reference reports/g5_source_scenario_20261204/clean_checkout_replay.json \
  --output checkpoint_acceptance.json
```

## Remaining
Original full focused Charging runtime (including the 560,329 normalized runtime records), uninterrupted current-revision combined execution, and current-revision orchestration recovery are not newly verified. The prior 6 December scoped Linux scenario acceptance remains historical evidence. Full G5/G6 and independent physical EV validation remain false. The original Master Plan v2.0 section 8 explicitly permits a research prototype with open capabilities; closure of a research experiment is distinct from proof of full target functionality. Do not replace field-validation gaps with repeated retrospective analyses.

# Charging C2/C4 — temporal and charging-post identifier holdout (8 December 2026)

## Executed source and split
Original Charging ZIP and the two nested transaction-source archives match pinned SHA-256. Rebuilt targets and causal history directly from Figshare v3 raw CSV (441,077 rows, 441,072 positive-duration valid sessions, 92 charging-post identifiers); no PyArrow dependency. Recomputed archived Brier/AP/AUC and TP/FP/FN for 155,841 original issued JSONL probabilities against the source labels, matching to 1e-12 for metrics. This is a verification of saved predictions, not an original HGB rerun. 

Fixed a retrospective holdout of ceil(20% × 92)=19 post IDs, selected by SHA-256 rank of the identifier with constant prefix, independent of outcomes. Excluded those IDs entirely from fit, selection and calibration; retained original temporal role boundaries and target availability exclusions. Test: only held-out IDs in July–December 2021. Past completed observations from a held-out post remain available as history at test issuance, so this is unseen model identifiers with warm history, not cold-start or a new network.

| Role | n | positives | post IDs |
|---|---:|---:|---:|
| Train | 143625 | 16322 | 73 |
| Selection | 32932 | 3389 | 73 |
| Calibration | 45307 | 5351 | 73 |
| Test | 35372 | 3302 | 19 |

Holdouts: 15,21,22,24,28,37,47,48,53,62,63,67,7,70,76,82,85,9,92. Compared original logistic (C=1, max_iter=400) against both original baselines; HGB was not retrained in this extension. Original selection 5% Brier gate, split Platt calibration and <=10% calibration alert policy retained. Selection Brier: prevalence 0.092434, history 0.080464, logistic 0.070810. Logistic selected before scoring the holdout. Threshold 0.336925488909992, calibration notification fraction 9.9013%.

| Test method | Brier | AP | ROC AUC |
|---|---:|---:|---:|
| Prevalence | 0.08504811 | 0.09335067 | 0.5 |
| History 30d | 0.08002927 | 0.19761045 | 0.71247786 |
| Logistic | 0.07425124 | 0.31576663 | 0.77103714 |
| Logistic, delayed 30 min history | 0.08054693 | 0.22967270 | 0.70392282 |

Logistic Brier improves 7.22% over best baseline, exceeding 5% on this split. Same selected model, calibrator and threshold applied to the 30-minute synthetic availability delay: strict end+delay<start, windows based on actual end. Delay is hypothetical, not measured reporting latency.

| Policy | Alerts | TP | FP | FN | Precision | Recall |
|---|---:|---:|---:|---:|---:|---:|
| Immediate history | 1899 | 771 | 1128 | 2531 | 40.60% | 23.35% |
| Delayed history | 1532 | 501 | 1031 | 2801 | 32.70% | 15.17% |

No production promotion. All stations previously exposed in the historical full-release research; not a prospective independent network/EV test. Outcomes are reported technical termination codes, not physical component faults. Test Brier varies from 0.02030 to 0.19849 across posts; no guarantee of station-specific utility. C3 controlled-current branch not newly trained in this increment, and physical EV identity/EVSE attribution remain unresolved.

## Reproduce
```bash
OPENBLAS_NUM_THREADS=2 OMP_NUM_THREADS=2 python scripts/station_transfer.py "<original Charging ZIP>" --output station_transfer_results.json
python -m pytest -q tests/test_station_transfer.py
```
Local Python 3.13.5, NumPy 2.3.5, pandas 2.2.3, sklearn 1.8.0. Three local unit tests passed (deterministic ID split, strict outcome availability, future perturbation). Repository test import adapted to repository layout; full CI pending. The source script is byte-identical to the executed local file if its blob SHA is 8b6e5448e435a4affcd8b0a7ec5e8e15ee0d6c06. No new global acceptance claim. Thermal PR #60 CI 47984878495 passed, merged at 7793130f9fa4490505804af6cd89022f0fc6624d.

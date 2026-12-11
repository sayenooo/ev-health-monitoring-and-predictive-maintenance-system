# McMaster reference crossing episode audit — executed results

Actual [run 48815088429](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/actions/runs/48815088429), job 150088519104, revision 2d33b33795db359ce5ef53972760e01f4c20bf48. Source experiment workflow completed successfully; research integrity assessed separately. [Protocol](BDAPP_P07_MCMASTER_EPISODE_PROTOCOL_20261212.md) and [full aggregate receipt](../reports/p07_mcmaster_crossing_episodes_20261212.json). Prior per-run window confusion exactly reproduced, synthetic guards passed, all 14 held-out runs and 3632 complete origins. 3405 at-risk decisions, 9.45833 eligible decision-exposure hours (not physical driving hours).

| Policy | Detected/evaluable upcrossings | Alert episodes | Unmatched episodes | Unmatched/exposure hour | Median lead (s) |
|---|---:|---:|---:|---:|---:|
| linear_trend | 3/3 | 12 | 8 | 0.8458 | 112 |
| persistence | 0/3 | 0 | 0 | 0.0000 | n/a |
| ridge_delta | 3/3 | 4 | 1 | 0.1057 | 45 |

All three observed sampled upcrossings evaluable; no additional unevaluable observed crossings. Exact paired lead times (trend/ridge seconds): Fanoffon 95/45; HWCUST 25C 112/42; US06 25C 119/89. Trend has 12 grouped alerts of which 8 unmatched; ridge 4 alerts of which 1 unmatched. Both detect 3/3 observed reference crossings, not an estimate of population-level sensitivity. Grouping and matching per prespecified secondary protocol; no claim about OEM overheating, independently adjudicated failures, calibrated probabilities, independent packs or vehicle runtime. No policy selection or production model promotion. P0.7 remains PARTIAL.

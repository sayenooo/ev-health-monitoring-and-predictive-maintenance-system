# P0.6 CORA causal indicator — executed results

[Actual run 48807799411](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/actions/runs/48807799411), exact head ec2d9efdba5b33295499fa14388075f4f8b134ac, three device jobs successful; research CI 48807799156 passed. PR #229 merged. [Prespecified protocol](BDAPP_P06_CORA_CAUSAL_INDICATOR_PROTOCOL_20261211.md) and [aggregate receipt](../reports/p06_cora_igbt_causal_indicator_20261211.json).

| DUT | Complete bins | Eligible/potential origins | Persistence MAE (recorded V) | Trend MAE (recorded V) | Prefix invariant |
|---|---:|---:|---:|---:|---|
| DUT1 | 2997 | 2995/2995 | 0.001133561 | 0.002272357 | yes |
| DUT2 | 2488 | 2486/2486 | 0.000581828 | 0.001160849 | yes |
| DUT3 | 2087 | 2085/2085 | 0.001857555 | 0.003710676 | yes |

All 7572 complete bins eligible; 7566 origins; 17035778 current-filtered electrical samples. Equal-device mean MAE persistence 0.001190981 V versus trend 0.002381294 V. Trend relative improvement -99.94%, negative. Persistence wins every DUT, including modified DUT2. Retain both results; no new fitted model or selection.

This is a separate current-conditioned recorded Vce indicator, not the existing NASA gate-qualified on-region target. No verified gate equivalence, endpoint semantics, independent physical identities, sensor calibration, or vehicle-level outcomes. No full scientific acceptance. P0.6 WAITING_ACCESS unchanged; original Inverter A/B metrics unchanged. No raw records published.

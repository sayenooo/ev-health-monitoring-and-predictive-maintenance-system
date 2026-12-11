# P0.1 — SCUT vs frozen Battery A input contract

Reviewed main 551dd6fb9ab80dc16b39faf5646fc6d16484c004. [Frozen candidate](../reports/battery_a_frozen_candidate_20261211/README.md), [raw feature adapter](../components/battery/ev_validation/scripts/battery_a_raw_feature_adapter.py), [original preparation](../components/battery/ev_validation/scripts/prepare_external.py), [SCUT pinned README](https://github.com/Translab-SCUT/Electric-vehicle-operation-data/tree/f3bc3eb9132c46fc75e3e60662515dbaf7325c98). No SCUT payload read and no labels, features, or scores generated from it.

| Frozen input in order | Candidate SCUT column | Owner must verify |
|---|---|---|
| volt | hv_voltage | pack-voltage reference, scaling |
| current | hv_current | current sign convention and scaling |
| soc | bcell_soc | percentage semantics, 0–100 scale |
| max_single_volt | bcell_maxVoltage | actual cell extrema, scale and sensing scope |
| min_single_volt | bcell_minVoltage | same |
| max_temp | bcell_maxTemp | sensor population, scale and extrema |
| min_temp | bcell_minTemp | same |
| timestamp | Time | acquisition seconds and separate actual receipt availability |

All seven physical signal concepts and one acquisition clock are documented (8/8 conceptual mappings, zero independently verified semantic mappings). No full cell array is needed for the frozen 324-feature model; it is needed for the distinct Li V3 detector. The original adapter requires shape (128,8), finite numeric values, exact 10-second clock differences, ordered extrema and SOC percent. 128 samples cover 1270 seconds between first and last sample. Two spreads derived from voltage and temperature extrema yield nine channels; 12 statistics per channel and three across-snippet aggregations give 324 features. Up to 256 snippets per vehicle selected by deterministic member hash; cross-group exact signals removed. Window/member construction and sampling frame must be frozen before outcomes; arbitrary sliding windows or selective exclusion are not equivalent to the source protocol.

SCUT aliases 1–6 are passenger NCM at reported 0.1 Hz; alias 7 is passenger LFP at 0.5 Hz and requires a separately reviewed sampling policy, not automatic downsampling. Aliases 8–10 are buses and excluded from the passenger-EV target. Published alias count is not verified physical identity or eligible sample count. All 7 passenger aliases together cannot meet the existing overall historical necessary floor of 3 faults + 10 controls even if every alias were unique and fully adjudicated. A larger owner dataset would be needed; no assumption of normal labels. No compatible brand1/2/3 profile has been assigned.

The new local metadata guard accepts only explicit reviewer claims for channel semantics, 10-second source support, causal availability, window protocol, permissions, physical non-overlap and profile mapping. It cannot verify the truth of claims, data or outcomes; never authorizes scoring. Unknown values block. Run synthetic checks only:

```bash
python scripts/check_battery_scut_contract.py --self-test
```

P0.1 PARTIAL, P0.2 NOT_ACCEPTED. No scientific acceptance or promotion.

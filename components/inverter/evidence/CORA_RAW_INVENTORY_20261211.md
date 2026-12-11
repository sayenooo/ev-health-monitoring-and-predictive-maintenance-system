# CORA IGBT raw inventory — 11 December 2026

[Publisher release v1.1](https://doi.org/10.34810/data3204), CC BY 4.0. [Executed run 48719127804](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/actions/runs/48719127804) and [JSON receipt](cora_raw_inventory_20261211.json). All four downloaded files match publisher byte counts and MD5, SHA-256 independently recorded. DUT1/2/3 total 300875782 bytes; with README 300885818 bytes. Each MAT is a classic MATLAB file containing one 1x1 struct named for the DUT. README 197 lines. Auxiliary MATLAB code was not downloaded or executed.

Status: raw inventory PASS_SCOPED. No nested signal values, degradation chronology, endpoint criteria or cross-device physical identity independently checked; no training or score. These are accelerated lab modules, not longitudinal whole EV inverters. Next: bounded nested-structure and README semantics audit, establish causal cycle-aligned features and predeclare separate device-disjoint evaluation before scoring. No original models replaced or physical failure probability claimed. No raw data committed.

## Executed nested signal QC

[Actual receipts](cora_signal_qc_20261211.json) · [run 48720135598](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/actions/runs/48720135598), all three jobs SUCCESS. Electrical (E_time, Ic, Vce, Pce) and thermal (T_time, Tj, Tc, Tamb, Rth_jc) vectors are aligned within each group, entirely finite, and all six clocks strictly increasing. Separate rates approximately 50 Hz / 2 Hz.

| Device | Electrical samples | Thermal samples | Duration (s) |
|---|---:|---:|---:|
| DUT1 | 8992484 | 359351 | 179859.68 |
| DUT2 | 7465220 | 298307 | 149312.4 |
| DUT3 | 6263330 | 250319 | 125273.6 |

Total 22,721,034 electrical and 907,977 thermal sample instants, 126.235 hours summed device exposure. Pce and Rth_jc are derived, not independent sensor channels. Source negative current/voltage values are retained, not silently repaired. This is structural and clock QC only; endpoint semantics and causal derivation of published Pce/Rth_jc remain unverified. No fitting or promotion.

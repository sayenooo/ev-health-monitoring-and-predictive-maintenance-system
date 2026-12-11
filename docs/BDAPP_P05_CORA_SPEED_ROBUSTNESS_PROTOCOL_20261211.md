# P0.5 CORA cross-setpoint robustness protocol — 11 December 2026

Prespecified follow-up to F50 repeat feature run 48803689630. Primary publisher DOI 10.34810/data2500 v3.0. Discover the complete H and BD transient original-filename inventory for Vx/C1 and repetitions 1–5; require exactly four numeric frequency setpoints including F50 and all 80 file identities, with no ambiguous keys or duplicate file IDs. Exclude F50 from new acquisition, execute on every other setpoint (60 files; 6,300,000 scalar values expected). No substitutions or subset selected based on feature results.

Verify original publisher MD5, strict one-column shape and finite values, distinct SHA-256 among the 60 new files; per-download limit 10 MiB, four concurrent downloads. Reuse the previously fixed centered RMS, Pearson kurtosis and crest factor definitions. Report all 18 new setpoint/channel/feature comparisons, descriptive within-state spread, BD/H mean ratio, pair-direction fraction, disjoint observed ranges, and agreement of mean-shift direction with frozen F50 result (both RMS decreased; both kurtosis and crest factor increased). No threshold selection, retraining, transfer score or inferential independence claim.

Frequency setpoints are not verified mechanical RPM. This remains repeated measurements on a laboratory bench, not independent traction motor units. No raw time-vector, torque, load, cross-source calibration or natural field failure chronology verified. No change to original Motor A/B acceptance; P0.5 remains WAITING_ACCESS for appropriate real traction motor evidence. All new outcomes, including reversals and overlapping ranges, must be retained.

## First execution and metadata-only correction

[Run 48804549354](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/actions/runs/48804549354), job 150051253234, exact head `482de81c99ced363e2beaacb7822f2b0bed6464f`, failed before acquisition: the original-filename-only matcher did not find key (60, H, C1, 1). No new feature results. Retry matches the exact prescribed stem against either original filename or publisher filename with CSV/TAB extension, rejects conflicting aliases and duplicate keys, and logs bounded nearby metadata if a key is still absent. Original-format download, checksum, scalar count and complete 80-identity inventory requirements remain unchanged. No imputation, substitution, or scientific change. If this file is genuinely absent, the complete planned comparison must remain blocked.

## Confirmed missing key and pre-feature partial protocol amendment

[Run 48804860583](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/actions/runs/48804860583), job 150052348499, head `855d622ebac98b6519885b2f14b72628dff1b85c`, failed before signal acquisition. [Metadata diagnostic receipt](../reports/p05_cora_speed_missing_key_20261211.json) records the absent H F60 transient C1 repeat 1; original/ingested aliases for repeats 2–5 and stationary C1 are present. The original complete-inventory gate remains BLOCKED. Before acquiring any new feature results, authorize a separate descriptive partial-inventory analysis only for this exact missing key (59 files, 6,180,000 expected values). Reject any other missing or conflicting identity. Compare all available observations (healthy F60 C1 n=4, BD n=5; 20 cross-condition pairs) and separately report matched-repeat sensitivity excluding BD repeat 1 (n=4 each; 16 pairs). All other comparisons remain five repeats per state, with unchanged feature formulas and frozen F50 direction. No imputation, stationary-file substitution, or model selection. A successful partial execution cannot change the original completeness flag or imply independent motor validation.

## Executed partial-inventory result

[Run 48805179270](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/actions/runs/48805179270), job 150053476333, exact head `add98cb7263a492a1d1fbfb51a1bdbea6cf7f280`: partial descriptive execution PASS, original full inventory gate remains false. [Aggregate receipt](../reports/p05_cora_speed_robustness_20261211.json). 59 new original files verified by publisher MD5; 86,753,312 bytes; 6,180,000 finite values. Across F50 and this run: 79 unique SHA-256 payloads, 8,280,000 values, 79/80 planned files. F5/F15/F60 are frequency setpoints, not verified mechanical RPM. No source waveform retained.

| Channel / feature | F5 mean change | F15 mean change | F50 mean change | F60 mean change |
|---|---:|---:|---:|---:|
| Vx / centered_rms | 3.094% | -9.367% | -9.418% | 13.131% |
| Vx / pearson_kurtosis | -1.973% | 3.595% | 9.475% | 1.925% |
| Vx / crest_factor | 4.008% | 3.069% | 28.839% | 1.680% |
| C1 / centered_rms | -0.430% | -1.139% | -1.721% | 0.116% |
| C1 / pearson_kurtosis | -0.296% | 0.282% | 0.192% | -0.234% |
| C1 / crest_factor | 0.352% | 1.678% | 3.508% | -1.035% |

11/18 new mean-shift directions agree with F50; 6/18 new observed ranges are disjoint, 10/24 including F50. Vx crest factor mean increases in all four frequency setpoints, but observed ranges overlap in three of four, so no universal fixed threshold is established. Vx RMS direction reverses at F5 and F60. F60 C1 matched-repeat sensitivity: RMS changes from +0.116% (4 H / 5 BD) to -0.188% (4 H / 4 BD); crest factor and Pearson kurtosis remain negative in mean change; all three ranges overlap in both analyses. The missing repeat affects at least the RMS directional conclusion. All results retained; no model fitting, threshold choice or independent motor-unit claims. P0.5 WAITING_ACCESS. Research CI 48805179298 passed and PR #223 merged at 3158e88.

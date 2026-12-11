# Alternative charging source screen — 11 December 2026

Target remains technical termination after a 5/10/15-minute landmark and by minute 30 with prospective prefix measurements, complete competing-end/follow-up information, and disjoint physical network evidence. No surrogate outcome or cross-dataset row linkage permitted.

## Bolite New Energy
[Public release, immutable revision](https://github.com/bltrobin/Bolite-New-Energy-EV-Charging-Session-Analysis-Dataset/tree/94dd7beed3c1228001be913db9767c1a969a4b20), README and field dictionary inspected. Publisher reports 720 sessions, 39 JSON files, June–October 2025, approximately 15 s sampling, current/voltage/power and Unix-ms arrays. CC BY-NC-SA 4.0; academic-only investigation, no redistribution or commercial use assumed. No documented technical termination category, receipt time or stable anonymous physical charger/vehicle key; network independence not verified. Session-end SOC, transition markers, averages and degradation summaries are not prospective predictors without explicit availability evidence.

Actual first-file probe at pinned revision: data/0000.json blob b208e717dc8779d83a99ccb92340dfc1b2d20ce7; 15 records, 34 fields, all 15 arrays parsed as JSON and aligned in length, 11/15 timestamp sequences strictly increasing under finite numeric guard. No other payloads audited; no IDs or raw telemetry published. Not a full dataset census. Contact from publisher README: cwblt@bolite.cc. Request linked technical stop codes and event times, receipt/latency, active state, competing outcomes, grouping, and use permission if pursuing. No request sent.

## Other sources
- [Jiaxing Scientific Data](https://doi.org/10.1038/s41597-025-04982-1): 441,077 session records, 13 stations, termination reasons and start/end timestamps. Session-level release does not establish within-session prefix telemetry. Do not join to another release or infer independence.
- [South Korean Scientific Data](https://doi.org/10.1038/s41597-024-02942-9): authors describe OCPP collection of status/errors every 30 s, but published 16-column CSV has one row per session, without error labels or raw measurement stream. A possible owner request, not an admitted public source.
- [ACN-Data](https://ev.caltech.edu/dataset): measured current time series and EVSE identifier, but documented public field list does not establish compatible technical termination reason.
- [Caltrans reliability study](https://doi.org/10.1177/03611981241244798): researchers received session records including end type and OCPP session IDs; publicly available linked within-session measurements not established.

No dataset admission, model score, source modification, cross-network validation or P0.8/P0.9 closure. Existing Autosun sensitivity run 48747052824 remains independent of this screen.

## Bolite full census protocol — registered

Pinned revision inventory: 39 JSON files, 5,482,296 bytes. Full audit script frozen at d3a9ae55a613dc3ab4de6ee8761d5b9bf6aa1445 and workflow d896c5b5861d66c4e5246d10d86edac7c3f569b8. Recompute Git blob hashes and SHA-256 for each download, verify 720 records and field schemas, parse and align four arrays, measure duplicate/reversed sample clocks and conflicting same-clock values. Compare strict and exact-match collapsed prefix coverage at 5/10/15 min using first BMS timestamp as an unverified anchor, at least three distinct samples and <=120 s gap/staleness. Full-session finite guard is retrospective; results are descriptive feasibility, not causal deployment evidence. No raw data redistribution, labels, source modifications, or model fitting. Results pending.

## Executed full Bolite census — 11 December 2026

[Run 48747770754](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/actions/runs/48747770754) SUCCESS, seven synthetic guards passed; 39/39 Git blob hashes verified at pinned revision, 5,482,296 bytes; 720/720 records with identical 34-field schema, all arrays parsed, aligned and finite, 132,546 samples. Downloaded artifact 16502476782 ZIP CRC passed and SHA-256 matched Actions metadata `df62f83b0b4b43512ff5272abe6f07c064b61360d2e8fe23478499202bec5491`. [Aggregate receipt](bolite_aggregate_receipt.json) transcribed from actual JSON; full per-file hashes retained in the run artifact (30-day retention). 569 strictly increasing sessions, 151 with repeated timestamps, 146 with conflicting values; 1,548 extra same-clock samples, 1,444 differing from first value at that clock, zero adjacent reversals. Do NOT transfer Autosun identical-duplicate assumption.

| First-BMS-relative landmark | Strict | Exact collapse |
|---|---:|---:|
| 5 min | 684 | 685 |
| 10 min | 668 | 669 |
| 15 min | 651 | 652 |

No strict candidates lost; all 720 observed spans reach each landmark, not proof of active state. First BMS timestamp is not verified start, full-session finite guard retrospective, no receipt-time or compatible technical termination outcomes, no stable physical group IDs. No model or network-independence claim. No raw telemetry distributed. P0.8/P0.9 remain OPEN.

## Jiaxing original release — registered 11 December 2026

[Scientific Data article](https://doi.org/10.1038/s41597-025-04982-1) and its cited [Figshare v3](https://doi.org/10.6084/m9.figshare.28182251.v3), article 28182251, version 3. Reported 441,077 sessions, 13 stations; protocol-derived termination categories. Methods explicitly describe operational power, voltage and current sensor measurements and 5-minute reporting capability, but public transaction summaries are not evidence of released linked prefix telemetry or actual receipt cadence. Incomplete transactions were removed; selection and follow-up must be clarified. Corresponding author Qinran Hu, qhu@seu.edu.cn; no request sent. Inventory script fcc8c8a2307617f3367c13499f5189ab49a3be7c and workflow b5c4616acbe5d4e0aef7d52e967a68abcef7c04d verify Figshare version, publisher MD5, local SHA-256, ZIP CRC and CSV headers/row widths. Publisher code is not executed. Results pending. No mapping, model or network-independence claim.

### Jiaxing acquisition attempts

Run 48748196030 failed at the Figshare download URL key; corrected in 250b0eb905884bbd8655988553502e43d8da73f9. Run 48748290702 failed with UnicodeDecodeError (UTF-8 invalid byte 0xa1), after reaching archive CSV inspection (size/MD5 and CRC guards precede member decoding). No success receipt from either run. Added bounded strict UTF-8-sig / GB18030 decoding with synthetic checks; no replacement or ignored bytes. Retry required. Academic inquiry exists as a draft, not sent. No raw data published or model score.

### Executed Jiaxing original release inventory

[Run 48748473959](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/actions/runs/48748473959) SUCCESS after strict UTF-8-sig/GB18030 decoder tests. Downloaded artifact 16501717153 independently checked ZIP CRC and SHA-256 `3bd558b6d30ddb1858555f77de06aa4a8a20f4e15e783a9bd2d2b01176bbb85d`. Both published archives match MD5 and size, local SHA-256 recorded in [aggregate receipt](jiaxing_inventory_receipt.json). Charging_Data.csv: 441,077 records, 24 columns, zero width mismatches, GB18030; price table 7 rows; weather 2,232 rows. Code.zip inspected by member names, not executed. No linked current/voltage/power time-series file among listed members; session-level end_cause and seven derived flags are available. License response null; verify explicit usage terms before redistribution. No target harmonization or prospective predictor admission. Next: count outcome categories and landmark risk sets without assuming any flag is equivalent to the original HealthCar technical target.

### Jiaxing recorded outcome landmarks — registered

Protocol frozen in 6aea43d558965c8894d8e9b378185fad4813defe; workflow 9d56bf05852036978a8553482b07d7b8a1b1efef. Reverify original Dataset.zip MD5/SHA-256 and CRC, parse 441,077 rows, count original end causes and six publisher flags, validate exclusive flags and abnormal consistency, retain other fault separately. For each landmark L=5,10,15 min, distinguish recorded ends <=L, L<end<=30, and end>30, by recorded family. Reconcile all valid-clock records, count invalid/zero durations. Do not equate recorded session end to fault onset or verified live activity. Article Table 2 (https://doi.org/10.1038/s41597-025-04982-1) documents other faults may include improper user operation; no blanket technical mapping. Completed-session selection and absent telemetry persist. Results pending, no scoring or target admission.

### Executed Jiaxing recorded outcome landmarks

[Run 48748764177](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/actions/runs/48748764177) SUCCESS; artifact 16501889912 downloaded and verified CRC and SHA-256 `9e2c79162e6f3a0e38bba65794b33999f1862d664e25b104786c3dccc7e9d191`; [aggregate JSON](jiaxing_outcome_landmark_receipt.json) transcribed from verified artifact. All 441,077 rows have parsed nonnegative durations; five zero durations. 15 recorded causes map to six mutually exclusive publisher families; 359,143 full/user stops and 81,934 abnormal ends (including 20,114 ambiguous other faults). Three-family candidate count is descriptive only, not the accepted HealthCar target.

| Landmark | Recorded end > landmark | Three candidate fault families by 30 min | Other fault by 30 min | Full/user stop by 30 min | Recorded end >30 min |
|---|---:|---:|---:|---:|---:|
| 5 | 367248 | 12488 | 1882 | 116149 | 236729 |
| 10 | 347162 | 8827 | 1208 | 100398 | 236729 |
| 15 | 322109 | 6270 | 811 | 78299 | 236729 |

All strata reconcile. No prospective activity or receipt-clock evidence; end timestamp is not physical fault onset. No linked telemetry, target harmonization, model fit, or external validation. P0.8/P0.9 remain OPEN. No source rows published.

### Jiaxing retrospective start-clock baseline — registered

Frozen script c7e089607aa6fecd612019f2c50dc2d8ed6e907b, workflow 7b1e1ad2ecec1e8fd2d089fcb5d9098585a3c69b. Reverify the pinned original archive. Use only four start-time cyclic features (time of day and weekday sine/cosine), fixed L2 logistic regression C=1, chronological 60/20/20 split by unique start dates and 30-minute boundary purge. No identifiers, total energy, prices, session duration or outcome as predictors. Fit on first block, choose a conservative threshold on calibration negatives only for empirical FPR <=10%, evaluate once on final block. Compare with training prevalence constant, report AUC/AP, Brier/log loss, recall/FPR and confusion counts. For each landmark select recorded sessions ending after L; target is recorded end in three named fault families by minute 30. Other faults are competing events for this defined endpoint; test-only sensitivity excludes those occurring in the window. This is retrospective conditional risk, not confirmed active status; no physical group disjointness or validated HealthCar target, no prefix telemetry, no promotion. Results pending.

### Executed Jiaxing retrospective start-clock baseline

[Run 48749198257](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/actions/runs/48749198257) SUCCESS; artifact 16502137474 downloaded, local ZIP CRC passed and SHA-256 matched Actions metadata `1c0f8af1435484f25cdf8b5ca60d13824880bd47961025cd77d6a0001d24d10d`. [Actual aggregate receipt](jiaxing_start_clock_baseline_receipt.json) preserved from the run's JSON log. 441,077 rows, 24 boundary purges, 218,961/95,335/126,757 session split before landmark conditioning. Date cuts 2021-03-14 and 2021-08-07. Eight synthetic guard checks passed. Calibration-only FPR <=10%; fixed threshold carried unchanged to test.

| Landmark min | Test n | Positive | AUC | Recall | FPR | Brier relative improvement vs prior |
|---|---:|---:|---:|---:|---:|---:|
| 5 | 104970 | 3634 | 0.4921 | 10.98% | 10.20% | -0.114% |
| 10 | 98787 | 2646 | 0.4941 | 11.22% | 10.28% | -0.065% |
| 15 | 91811 | 1983 | 0.4977 | 10.84% | 10.10% | -0.035% |

All test AUCs below 0.5, recall around 11%, test FPR above 10%, Brier and log loss worse than training-prevalence constant. Excluding ambiguous other-fault events in test does not materially change discrimination. Negative result retained, no tuning against this test set, no model promoted. One positive per landmark lost to the boundary purge relative to previous full census. These are descriptive results for the recorded-end surrogate and a temporal split within Jiaxing, not a test of the original P0.8/P0.9 target or an independent physical network. Calendar-only covariates are insufficient in this fixed model; no conclusion that all other models or features fail. Linked source telemetry, prospective availability, outcome mapping and independence are unresolved.

### Exploratory Jiaxing post-history baseline — registered

Script 8b40949bed524fe3b849a37e0daa327b8266dc84; workflow 1a5fc12845fa40c3e8622b37a47ad93523e761c4. Fixed original split boundaries, purged boundaries and landmark cohort parity; compare calendar logistic and calendar plus six post-history features. Use only released post key and recorded sessions ending strictly before start minus an assumed 24-hour reporting lag. Fixed Beta(1,9) smoothing, 30-day window, capped fault recency, fit-only scaling; calibration-only threshold. Prior test was already exposed, so this is exploratory reuse, not new independent confirmation. Real receipt lag, physical post identity and target compatibility remain unverified. No promotion. Results pending.

### Executed exploratory Jiaxing post-history baseline

[Run 48749595120](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/actions/runs/48749595120) SUCCESS; aggregate JSON preserved directly from the run log in [receipt](jiaxing_post_history_receipt.json). Actions lists artifact 16502564681 with SHA-256 `0ed2c5a77507192bb281b85b9b4264fdd8b7b8fe70c34d39317d1be64dfe0760`; ZIP has not been independently downloaded and verified in this step. 441,077 rows, 92 release post keys, 394 cold-start records, 440,683 with prior history, 24 boundary purges. Calendar comparator reproduces prior test exactly.

| Landmark min | Calendar AUC | History AUC | History recall | History FPR | Brier improvement vs constant prior |
|---|---:|---:|---:|---:|---:|
| 5 | 0.4921 | 0.7288 | 32.97% | 11.47% | 1.942% |
| 10 | 0.4941 | 0.7181 | 30.42% | 11.26% | 1.204% |
| 15 | 0.4977 | 0.7143 | 28.44% | 10.73% | 0.909% |

History provides exploratory discrimination gains, but all horizons miss AUC 0.75, recall 70%, and test FPR 10%; Brier improvement below 5% at each landmark. The same previously exposed test split is reused. Recorded end time plus assumed 24-hour delay is not a verified availability clock. Online replay updates history using earlier observed outcomes, including past test sessions, never current or future outcomes under that assumed clock. Physical post identity, compatible HealthCar endpoint, live activity, linked prefix telemetry, and independent network remain unverified. No model promotion or P0.8/P0.9 closure. Any next model comparison should remain explicitly exploratory on this source; obtain a fresh independent cohort before acceptance.

### Exploratory fixed LightGBM history ablation — registered

Frozen script 918713ffd84567f0f17a99cc1a9afc01aaf5452f and workflow f97a8caae4d27dc2cebcd8021639091ddb0f1253. Compare fixed LightGBM (200 trees, depth 5, 15 leaves, learning rate 0.05, minimum child count 200, L2 1) with original ten history/calendar features versus 36 total features; prior logistic results retained. Added 1/7/14/30/90-day completed-history counts, smoothed rates and capped mean duration, 30-day category rates, rate contrasts, last 3/5/10 completed-record rates and lifetime statistics. Strict end-time cutoff before start minus assumed 24h delay. Exact previously exposed temporal cohort and positive-count parity; calibration-only threshold. No new independent test, hyperparameter search, confirmed receipt clock or physical post identity. Results pending; no model promotion or scientific acceptance.

**Post-history artifact verification follow-up:** downloaded artifact 16502564681; local ZIP SHA-256 recomputed as `0ed2c5a77507192bb281b85b9b4264fdd8b7b8fe70c34d39317d1be64dfe0760`, matches Actions metadata. ZIP CRC test returned no bad member. Parsed jiaxing-history.json status and source row count, 5-minute history AUC 0.7287868094367125 match retained log receipt. Earlier note about unverified ZIP is superseded for this artifact only.

### Executed fixed LightGBM history ablation

[Run 48749950865](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/actions/runs/48749950865) SUCCESS; [aggregate receipt](jiaxing_lightgbm_receipt.json) extracted directly from the successful job's RECEIPT_JSON log and reconciled split sizes and confusion counts. Artifact 16502762462 listed with Actions SHA-256 `66ef78a9545a90767aec563436caeef8de011d3a4879c6628509b9580624a4de`; no independent archive-byte verification performed in this step.

| Landmark | Model | AUC | Recall | FPR | Brier improvement vs constant |
|---|---|---:|---:|---:|---:|
| 5 | lgbm_original_history | 0.6999 | 25.54% | 8.61% | 0.645% |
| 5 | lgbm_expanded_history | 0.7076 | 27.60% | 9.57% | -0.564% |
| 10 | lgbm_original_history | 0.6953 | 20.33% | 7.49% | 0.036% |
| 10 | lgbm_expanded_history | 0.6868 | 25.13% | 9.38% | -2.010% |
| 15 | lgbm_original_history | 0.6985 | 20.27% | 7.64% | 0.222% |
| 15 | lgbm_expanded_history | 0.6850 | 22.19% | 8.75% | -0.922% |

All six configurations satisfy test FPR <=10%, but none reaches AUC >=0.75 or recall >=70%; none reaches 5% Brier improvement. The historical LR remains descriptively stronger in AUC and recall on every horizon (at a higher FPR); expanded LightGBM has worse Brier score than the constant prior at all horizons. Thresholds differ by model, so the observed recall comparison is not an equal-FPR comparison. Same exposed test and assumed 24-hour reporting lag; no independent validation. Fixed LightGBM variants rejected for promotion. Further tuning on this holdout is not a route to acceptance. Prioritize confirmed linked data and a genuinely fresh evaluation cohort. No P0.8/P0.9 closure.

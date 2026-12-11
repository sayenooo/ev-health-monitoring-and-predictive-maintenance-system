# P0.1 — Cao QAS vs NC2023 provenance and comparability

11 December 2026. No independent cohort admitted. Prior [QAS aggregate label audit](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/pull/178) found 393/393 release-local IDs and binary 335/58 counts. This follow-up does not use individual labels.

| Evidence | Cao QAS | NC2023 |
|---|---|---|
| Primary paper | [Cao et al. 2025](https://doi.org/10.1038/s41467-025-56832-8) | [Zhang et al. 2023](https://doi.org/10.1038/s41467-023-41226-5) |
| Collection platform | Beihang BMS data center/cloud (paper reports 515 vehicles across three source groups) | Tsinghua EV data platform (347 released EVs, all exposed in HealthCar) |
| Manufacturer disclosure | DTI, QAS, GIS confidentiality aliases | Dahu, Socea, Naobop random manufacturer aliases |
| Released format | Vehicle-level vin_1/2/3 model-ready tensors; QAS vin_2 measured and model-derived blocks mixed | 128x8 charging snippets with per-source local IDs |
| Clock | Paper 30-s frame interval; release lacks original timestamps per [curator](https://github.com/Astrolabe-Analytics/public-battery-field-data/blob/main/fielddata/loaders/cao_SCHEMA.md) | Transformed snippet-local timing; physical chronology cannot be matched reliably |
| Outcome | Binary group label; author-described engineering confirmation, no released fault onset | Driver reports confirmed by engineers; source removes at/near-fault observations; all vehicles exposed in development |
| Independent identity linkage | No crosswalk or trustworthy non-overlap attestation | All 347 in exposure registry |

Distinct collection institutions are positive provenance evidence, not physical-fleet disjointness. Same manufacturers or vehicles may supply more than one data platform; aliases cannot be matched or assumed different. The public papers do not establish disjoint capture dates, vehicle/pack linkage, or a common untransformed clock. No direct equality of released identifiers is meaningful.

The prior EVBattery overlap audit is not directly portable: QAS has mixed model outputs, one temperature scalar rather than both extrema, 110 per-series-position voltage channels per curator, current sign and SOC conventions different from NC2023. Exact 128x8 hashes would produce misleading negative evidence. Do not fabricate missing extrema, convert unverified model outputs to sensors, or interpolate missing timestamps.

## Bounded next acquisition

Static serialization inspection of one smallest bounded vin_2 member from each QAS archive, using publisher range access, ZIP CRC and own member SHA-256; no pickle execution, no labels, no actual numerical matching or physical inference. Purpose is selecting a safe tensor reader (no unrestricted pickle or external code execution). Sample is size-biased and does not cover the fleet. Full-archive digests remain unverified.

## Prespecified next comparison boundary

After a safe numeric reader is validated, isolate measured voltage positions, current and SOC only. Validate units/sign, sentinel exclusion, timing assumptions, aggregation semantics, and a common comparable temporal representation. Compare label-blind signal reuse only, with known positive resampled NC2023 controls and negative controls, using fixed tolerances before reading candidate results; report skipped records and false-match risk. Even zero signal matches cannot establish physical non-overlap under anonymization, different acquisition periods and transformations. The actual source-owner attestation, dated adjudication and input contract remain separate admission requirements. No model retuning on public candidate outcomes.

P0.1 remains BLOCKED_EXTERNAL_EVIDENCE. Follow issue #175; not a claim of newly executed numerical overlap tests.

Initial run 48725431293 failed because at least one QAS archive had no member meeting the full-member read budget. The revised probe reads a 64 KiB prefix of the smallest member where needed; prefix SHA-256 and format are not full-member hash or CRC verification. No payload decoding or numerical matching yet.

## Publisher transport retry

Run 48725590392 failed while reading a ZIP64 central directory because the publisher returned HTTP 500; Python raised BadZipFile as a consequence. This is not evidence of a corrupt source archive. Revision 6f56891796f353df8451c64f6257be613484ad58 retries each archive up to three attempts and preserves per-archive network/ZIP failures in the aggregate receipt. Also corrects the ZIP prefix magic check to actual byte values. [Run 48725800018](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/actions/runs/48725800018) initiated; no result claimed until inspected. The source article confirms 30-s frames and confidential manufacturer aliases; its physical fault labels are assigned retrospectively by engineers after pack disassembly. Neither article supplies the cross-release vehicle identity attestation or dated onset needed here. A transport retry is not an overlap result.

## Executed five-archive static prefix probe

[Run 48725800018](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/actions/runs/48725800018) SUCCESS, [receipt](../reports/cao_nc2023_comparability_20261211/serialization_receipt.json). Five 64 KiB prefixes inspected; all are pickle candidates using PROTO, FRAME, STACK_GLOBAL, not complete streams. Selected full sizes 47,894,816; 47,981,216; 48,163,016; 48,175,616; 13,586,816 bytes. No full member CRC or values verified. New full static QAS5 probe reads the same smallest 13,586,816-byte member with bounded chunked ranges, checks CRC, inspects outer opcodes and embedded storage headers without executing constructors. No physical identity claim. [Cao publisher](https://www.nature.com/articles/s41467-025-56832-8) and [Zhang publisher](https://www.nature.com/articles/s41467-023-41226-5) confirm different collection studies and incompatible released representations; no proof of disjoint physical assets.

## Executed full static QAS5 tensor inspection

[Run 48726622721](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/actions/runs/48726622721) SUCCESS; [actual receipt](../reports/cao_nc2023_comparability_20261211/full_static_tensor_receipt.json). The previously sampled QAS5 member was fully read (13,586,816 bytes), ZIP member CRC verified, SHA-256 pinned. Outer protocol-4 pickle specifies contiguous shape 7548 x 225, embedded storage 1,698,300 elements, 248 bytes of legacy headers followed by 8-byte count and 13,586,400 data bytes. No constructors executed. New numeric extraction accepts only the exact pinned member hash and static storage header/dtype/length checks; maps bytes directly to a little-endian float64 array. The [numeric QC run 48726806722](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/actions/runs/48726806722) was initiated. No result claimed before inspection. Candidate channel mapping (110 voltage positions, single temperature, fractional SOC and native current) follows curator interpretation; original clock and two temperature extrema remain unavailable. No overlap test performed or model scored.

## Successful numerical storage extraction

[Run 48726806722](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/actions/runs/48726806722) SUCCESS; [actual receipt](../reports/cao_nc2023_comparability_20261211/numeric_storage_receipt.json). Exact pinned SHA-256 and CRC, DoubleStorage header and raw byte count verified; no pickle constructors executed. All 830,280 candidate cell-voltage values finite; 7,548 rows with finite current, SOC and scalar temperature. Descriptive voltage range 1.676–3.635 V; 7,546 rows meet a descriptive 2–4.5 V screen. Two flagged low-voltage rows are retained in source and are not adjudicated sensor errors or excluded outcomes. Median candidate cell spread 7 mV; range among screen-passing rows 2–1298 mV. Native current -36.8–159 A, SOC fraction .43–1, scalar temperature 6–37 in source units per candidate mapping. This is one size-selected recording, no population inference. Excluded from candidate measured features: 112 model-state/deviation columns. No original clock, temperature extrema, or independently verified sensor mapping. No comparison with NC2023 performed; no independent cohort claim.

## Five-archive numerical reader scale-out

[Run 48727323061](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/actions/runs/48727323061), revision 382e4568e16fb22c8ba15f718637d6857075679a, initiated five independent jobs. The generalized static reader accepts only the observed CPU little-endian DoubleStorage layout, checks exact tensor dimensions/strides, storage identifiers/counts and raw byte length, and never invokes pickle constructors. Each job reads one previously identified smallest vin_2 member by bounded range requests, verifies ZIP member CRC, emits own SHA-256 and aggregate channel QC, and does not open labels. QAS5 must reproduce the previous exact member hash. At this checkpoint jobs are in progress. Five size-selected samples cannot establish coverage of all 393 EV groups, representative data quality, measured-channel semantics or independent physical identity. Low-voltage rows are flagged descriptively, not silently removed from outcomes. Missing original clocks and both temperature extrema still block direct frozen Battery A transfer.

All five jobs in 48727323061 failed the storage-device metadata guard. The CPU-only tag assumption was narrower than the published tensor format (the earlier pinned sample carried a six-character location token). Revision 804153f81892e127f533fae51a338281e5cf1673 recognizes only explicit cpu or cuda:<integer> storage location tags and records the tag in aggregate output. This never allocates a device or invokes any constructor; the raw byte, dtype, shape, stride and count checks are unchanged. The failed run is retained; no numeric matrix PASS inferred.

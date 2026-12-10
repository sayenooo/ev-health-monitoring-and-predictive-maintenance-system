# F02 — group boundaries and retained feature provenance, 10 December 2026

Base main 659b8d1b1a2772032da262f0b2893ad537da4124 after PR #75 merged; both prior CI runs 48442690740 and 48442690780 succeeded. Ran two independent audit scripts against SHA-256-pinned original Motor, Inverter, Thermal and Charging ZIPs. This is an audit of existing source-derived tables and held-out membership, not new model fitting or new independent scientific validation.

| Branch | Executed check | Result |
|---|---|---|
| Motor A | All three outer folds, disjoint complete bearing roles; 952 unique retained member hashes and source IDs; consistent state labels; 2,856 held-out rows matched source identity, clock, regime and label across three sensor branches | PASS_SCOPED |
| Motor B | Six physical-bearing folds; 7,532 retained source rows and unique source-blob IDs; independently rebuilt all 7,315 origins from six consecutive past/current observations and same-bearing t+300 s measurement; all 21 non-key feature/target columns and held-out label/clock matched | PASS_SCOPED |
| Inverter A/B | Four whole-device folds; re-applied QC to 694 waveform-summary rows to reproduce 622 retained keys; 622 latest controller context lookups in same device/session; rebuilt 574 three-capture prefixes and all 526 nearest future target pairs (48–72 s); checked 1,148 held-out rows | PASS_SCOPED |
| Thermal A/B | All 16 vehicle/horizon role manifests; disjoint train/selection/test vehicle identities; separate selection/calibration sessions on selection vehicle; selected-model and candidate test counts agree (51,709 / 46,704 / 40,227 / 30,568 at 10/30/60/120 s) | PASS_MANIFEST_ONLY |
| Charging A | 238 unique trial IDs, retained source hashes and core fingerprints; 82 condition groups assigned to single folds; four complete disjoint train/selection/calibration/test trial inventories matched original assignment | PASS_MANIFEST_ONLY |
| Charging B | All 441,072 retained pinned feature-table rows: independent target30, label availability min(end,start+30min), strict historical end < start, chronological role plus label maturity and source follow-up gates | PASS_SCOPED |

Charging B reproduced 185,874 train, 41,787 selection, 57,535 calibration, 155,841 test and 35 excluded sessions. Boundary/follow-up exclusions by original period: 13/10/6/6 respectively. This assumes reported end codes available at end, as the original protocol does; does not establish real ingestion latency or an in-session prefix prediction. Historical delay sensitivity remains applicable.

The first audit stopped on a strict floating-point timestamp comparison in IGBT; inspection showed five controller timestamps differ by one float64 ULP (0.476837 microsecond) between CSV reads, no context-value difference and no future setting epochs. Only the timestamp equality check was changed to 1 microsecond absolute tolerance; the nonnegative and <=60 s causal age constraints remain strict. Another preflight detected a mistyped Charging archive pin in the audit script; corrected to the independently verified registered archive digest and reran. No source archive was changed. Numerical comparisons otherwise use absolute 1e-10 and zero relative tolerance.

Five local synthetic regression tests passed (complete roles; overlap, within-role duplicate, missing member and changed numeric feature rejection). Hosted CI pending. Both GitHub script blobs match locally executed files: group auditor f0fd2ec5a994a8eb0d28276489c740769c838774 and Charging label auditor f3572244fd546b01f91f18854a2fd6f1b4c94cc7.

## Reproduce

```bash
python scripts/audit_group_boundaries.py "<original ZIP directory>" --output group_audit.json
python scripts/audit_charging_label_boundaries.py "<original Charging ZIP>" --output charging_labels.json
python -m pytest -q tests/test_group_boundaries.py
```

Second command uses existing exact SHA-pinned Thrift/Snappy reader. Required original ZIPs are not included in GitHub. See [group receipt](acceptance.json) and [Charging receipt](charging_b_acceptance.json).

## What remains

F02 PARTIAL: Thermal raw as-of reconstruction and TTL provenance not reverified in this increment; Charging A released-file upstream interpolation provenance and physical identities not established; NC2023 physical-EV exposure and preprocessing lineage require separate review. Motor and IGBT raw waveform extraction not repeated. The previously found NASA inner tuning defect has been corrected; no new role/clock violations were found within the checks above. No threshold, model or scientific acceptance flag was changed. Do not conflate passing stored group manifests or rebuilding prepared features with proof that every raw acquisition and training path is leakage-free.

# P0.1 Li V3 auxiliary overlap census — protocol

Prior public Zenodo record 23980122 exact RAR verified; 3407 paired 50x14 voltage snapshots, 2236 with any nonzero released cell label. Physical vehicle IDs, calendar/event clocks, current, temperature and SOC absent. Before any auxiliary scoring, audit exact ordered 14-channel numeric equality for complete 50-row snapshots and every contiguous 25/10-row fragment. Hash canonical little-endian float64 matrices; unique membership per snapshot, graph connected components by exact shared digest. Report cross-snapshot shared digests, affected snapshot counts, component sizes and label-vector/binary-label disagreement counts in matching groups; disagreement for partial fragments is descriptive, not necessarily contradictory labels. No raw values, IDs or per-fragment hashes published. No assumption that zero exact overlap proves independent vehicles; no random snapshot split, model scoring, onset inference or admission to Battery A. Source already exposed, not fresh confirmatory data. Preserve P0.1 PARTIAL and P0.2 NOT_ACCEPTED.

## Executed result

[Run 48816602180](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/actions/runs/48816602180), job 150093866958, exact source d2a469478bce9adb4f4130daf4bd830419a31cbd. Research integrity 48816601988 PASS, PR #250 merged at 107f4051af4060c1add2b4e945d0c89b7aecf654. [Aggregate receipt](../reports/p01_li_v3_overlap_20261212.json). Exact pinned archive MD5/SHA-256 matched, all 6814 CSV members processed, 3407 paired snapshots, 2,384,900 numeric voltage values, synthetic guards passed.

| Fragment rows | Unique digests | Cross-snapshot shared | Components | Largest component |
|---:|---:|---:|---:|---:|
| 50 | 3407 | 0 | 3407 | 1 |
| 25 | 88582 | 0 | 3407 | 1 |
| 10 | 139687 | 0 | 3407 | 1 |

Zero cross-snapshot exact matches at all three prescribed lengths; 231,676 distinct digests across length-specific censuses, not independent vehicles. No positive overlap groups in which to evaluate label disagreement. Exact equality is narrower than near-duplicate, common vehicle, common drive or temporal overlap; no independent physical identity inferred. No random snapshot holdout or training performed. P0.1 PARTIAL, P0.2 NOT_ACCEPTED. Original model and thresholds unchanged.

# P1.2 — full uninterrupted clean Git revision-bound replay

**PASS_SCOPED**, tested commit `cb3429bdaa266bbd72d1aca92c86e6bf5dcf71f7`, tree `15132f0acbbf25a284c36e6476b7108d8f7b41a1`. Actual fresh invocation of original run_final_revision_attested.py with 4 workers, exit code 0, 106.495584725 seconds. No split outputs reused. PYTHONPATH set to checked-out src; original source unmodified. Earlier invocation without PYTHONPATH failed on import and produced no run output.

Git object export [run 48755704285](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/actions/runs/48755704285), SUCCESS, artifact 16507950106. Local archive CRC and SHA-256 verified: 61872024c78d9778ef6f4d9749c3181889f113ca44c52f20bb68faa091973909; inner tar SHA-256 8304a1a67f123f8178d8d1113b703c6b79d1877ee22875c756b17752c04bb053. Restored original shallow objects, checked out exact commit, git fsck connectivity and clean Git status before/after passed. No Git credentials exported. Five original private ZIPs matched registry before/after, independent post-run rehash passed. No raw inputs or predictions uploaded.

| Stage | Actual result | Seconds |
|---|---|---:|
| Source adapters | 18/18 matched, 10957 records, 10729 available, 228 unavailable, 80 reviews, 4 notifications | 32.813281 |
| NASA | 1784 forecasts, 7136 policy rows, both hashes matched | 0.244323 |
| Charging A | 404488 records | 30.605259 |
| Charging B | 155841 records | 34.147428 |
| Combined workflow | 560329 Charging records, historical SHA-256 matched | 101.106565 |
| Whole attested invocation | 22 journals, final receipt and revision attestation published | 106.495585 |

Combined Charging SHA-256: 0211a3fe390df350a1ef592b8f5e67e115c8a7cd0bed38d719f6305b9adeca8b.

## Independently recomputed receipt hashes

| Local actual file | SHA-256 |
|---|---|
| revision_attestation.json | cd22b4b60ba44490b12f4affeb00c895cc99ee8eabea7339bcd10aa025aa4add |
| summary.json | 034a1af6fb454d5826a95fa1c1911f76123a66f518782e73f8eb0aec2df8ce40 |
| workflow/workflows.json | 88a087d1050538be64e24d2ec63982bcc698951878a2333bc76b2e252d96aece |
| source_bridge/summary.json | e08afad86337cdc1bbb69b992d765b0a65ee1db2ffe20c9d52a4d30bb7bb6434 |
| journals/summary.json | c3940f0f43c1a27ffb309584e8817f841f9160ceb08ab43fd34d004054cc4645 |
| workflow/charging_a/acceptance.json | d4445935907042afd4f2b843ca4a746da69e05f2d426dd1a4356dc772bf3cce4 |
| workflow/charging_b/acceptance.json | b19ac80b60537501d79ea55d437e5c0985f984939d298ef8fbbfa81011b6e607 |
| execution log | ccff7c6760a3ff281c73b8ba326b31d576e52e412692a3a58b187e53e689052f |
| local aggregate evidence JSON | 70f8ace8423e615da97cb1b26e84c8b30eff0d6646e6df65ddb65843deca4d0d |

Environment Linux Python 3.13.5, NumPy 2.3.5, pandas 2.2.3, SciPy 1.17.0, scikit-learn 1.8.0, joblib 1.5.3, pyarrow absent, Thrift 0.20.0 (below declared requirements range). Original runner succeeded in this observed environment; not a clean dependency-install qualification. P1.2 computational replay and clean-revision attestation complete for tested cb3429b. Main comparison at 6699fb767eb9ca2e9db73e99c438b1a8e25697df shows 15 subsequent commits modifying documentation/reports only; no executable file changed in that comparison. Do not imply attestation of later commit itself. Full G5/G6 and independent EV validation remain false. New executable changes require fresh replay.

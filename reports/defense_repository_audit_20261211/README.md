# Defense repository audit — 11 December 2026

Initial main: `5b5dd5f94376c3cde52de6c5a071cd1c18479da0`. All 42 open PR file lists inspected against the complete 1,487-file main tree (no truncated lists). Exact matching Git blob identity, missing paths and changed existing paths recorded in [inventory CSV](pr_inventory.csv). Path presence is not semantic equivalence. Counts are per PR, so overlapping paths must not be added as unique files.

## Integration decisions

- #185, #186, #187, #189, #190, #191: all newly added files already present byte-for-byte in main; shared documentation has newer consolidated versions. Original branches remain historical.
- #180, #179, #178, #174, #170, #80: 60 non-overlapping added files imported as exact Git blobs. No existing source path overwritten by the import. The old #174 access accounting is historical, superseded by the consolidated review. The Battery frozen candidate remains development only; CORA lab evidence is not an inverter field cohort. F04 sensitivity is descriptive and does not alter baseline choices.
- #145: earlier logs and acquisition records remain at its original pinned commit. Updated submission guide replaces its obsolete navigation; raw logs not republished without content/privacy review.
- Other older PRs: preserve original commits and avoid merging stale or incompatible implementations automatically. Existing paths may have newer content; their functional equivalence is not proven by the file inventory. No deletion of source branches. No new scientific acceptance. Review historical unique work individually if needed.

## Stable defense materials

[Current submission guide](../../docs/BDAPP_SUBMISSION_GUIDE.md), [six-plan audit](../../docs/BDAPP_FULL_PLAN_AUDIT_20261211.md), [task ledger](../../docs/BDAPP_P0_P3_STATUS_20261211.md), [verified final PowerPoint](../../docs/HealthCar_BDAPP_Defense_Final_20261211.pptx), [latest exact executable replay](../plan_audit_replay_20261211/README.md) and [public/browser checks](../p27_defense_product_acceptance_20261211.json). Latest full replay 92.581 s on 019371a; slide 9 retains earlier verified 164.24 s snapshot at 8fb6d4a. New additive audit scripts and tests require integration CI; no new original-source replay claimed here. Private archives, weights and correspondence are not republished.

This is a bounded repository cleanup, not a declaration of complete field validation, production approval or instructor approval.

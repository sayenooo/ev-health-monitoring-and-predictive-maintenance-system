# HealthCar archive

## Academic snapshots and artifacts

| Material | Location |
| --- | --- |
| Current academic submission | [Pinned RC4 index](../BDAPP_RC4_SUBMISSION_INDEX_20261212.md) |
| RC4 offline kit and browser screenshots | [Actions artifacts and verification](../../reports/defense_offline_kit_receipt_20261212.md) |
| Earlier academic candidates | [RC3](../BDAPP_RC3_SUBMISSION_INDEX_20261212.md) · [RC1](../BDAPP_DEFENSE_RC1_RELEASE_20261211.md) |
| October Iteration 20 | [Archived materials](release20/README.md) · [Original full snapshot](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/tree/research-release-v20-full-20261019) |
| Earlier GitHub front page | [README before the navigation rewrite](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/blob/fc91ec341367cebbe830cf47870c80ec9fe8317b/README.md) |
| Historical research and superseded PRs | [Research catalog and immutable report links](../BDAPP_HISTORICAL_RESEARCH_CATALOG_20261211.md) |
| Retired CI definitions | [Workflow archive and current replacements](workflows/README.md) |
| Evidence and source provenance | [Data notes](../../data/README_data.md) · [Replay procedure](../BDAPP_FINAL_RUN_GUIDE_20261210.md) |

At the audit snapshot, the full Iteration 20 branch matched all 100 SHA-256 entries in its manifest. The shorter namesake is a separate, partial snapshot. All 32 unique compressed and packaged blobs found across remote branch tips passed integrity reads (25 gzip, 4 PowerPoint, 3 NumPy ZIP containers). The original five research ZIPs are externally held inputs listed in the replay guide. GitHub Actions downloads expire. The RC4 kit and screenshots are listed through 12 March 2027 KST. Its same-run verification receipt includes checksums and offline instructions.

## Branch inventory

[All 302 branch heads and their commit IDs](branch-inventory-20261212.csv) at main `fc91ec341367cebbe830cf47870c80ec9fe8317b`, captured 12 December 2026 KST. Use a recorded full commit ID to find the code or report associated with a branch.

| Disposition at capture | Branches | Meaning |
| --- | ---: | --- |
| Default branch | 1 | Current research and academic integration |
| In main history | 120 | Head is an ancestor of the audited main |
| Same changed-path content | 46 | Every path changed on that branch since its merge base matches the audited main by Git blob or absence |
| Historical divergence | 77 | One or more changed paths differ from the audited main. See the historical research catalog and branch commit for context. |
| Product history | 46 | Web application and deployment verification lineages |
| Preserved snapshots | 8 | Academic releases, original snapshots and backup |
| Open PR branches at capture | 4 | See outcomes below |

The changed-path comparison establishes content identity for checked paths. Files with different bytes may represent later updates, independent experiments or work still needed. Preserve identifiable baselines, release branches, deployment refs and archived sources when changing branch names.

## Branches with current follow-up

| PR | Disposition |
| --- | --- |
| [#296 · Battery A evaluation](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/pull/296) | Integrated into main. The validator checks committed inputs before reading outcomes. Independent data admission is still open. |
| [#286 · Motor source and bench research](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/pull/286) | The [Motor evidence note](../BDAPP_MOTOR_SOURCE_FOLLOWUP.md) links the archived results and offline reproduction on main. Acquisition workflows remain at the original commit. KAIST range access and P0.5 field validation remain open. |
| [#30 · Windows integration](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/pull/30) and [#32 · Saved-run verifier](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/pull/32) | Historical Windows branches. The receipt gate and the [read-only reattestation procedure](../BDAPP_WINDOWS_REPLAY_REATTESTATION.md) live on main. P1.1 remains blocked on the original `_009` directory. |

# Archived GitHub Actions workflows

These workflow definitions are preserved byte-for-byte. Their snapshot revisions and recorded runs remain accessible through Git history and GitHub Actions.

| Historical workflow | Current route |
| --- | --- |
| [Python 3.12 compatible full suite](python312-compatible-suite.yml) | [Research integrity checks](../../../.github/workflows/research-ci.yml) use the same NumPy 2.4.6 and pandas 2.3.3 pair and the same timedelta deprecation guard. |
| [Integrated warning-free candidate](python312-warning-free-candidate.yml) | The Python 3.12 lane also promotes SyntaxWarning to an error. The [historical RC4 index](../../BDAPP_RC4_SUBMISSION_INDEX_20261212.md) records the original candidate results. |
| [Pinned source checkout export](p12-pinned-checkout-export.yml) | The tracked-tree export was specific to `cb3429b`. See the [original checkout export and replay receipt](../../../reports/p12_pinned_main_scoped_replay_20261211.md). |
| [Pinned clean Git checkout export](p12-pinned-git-export.yml) | The Git object export was specific to the same immutable commit. A clean checkout of that commit and the [reproduction guide](../../BDAPP_FINAL_RUN_GUIDE_20261210.md) are available for future work. |

The [compatibility probe](../../../.github/workflows/python312-timedelta-compatibility.yml) stays available for comparing alternate dependency pairs.

# Defense submission freeze and replay continuity — 11 December 2026

**PASS_SCOPED (Git blob comparison only).** Compared the complete recursive trees of the source-kit replay revision [b4d79ec](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/tree/b4d79ec9be50c1897b9f54928f2a5729f6e44df7) and the defense documentation revision [5daf17e](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/tree/5daf17e8e50f7eb85c221d94e7343eca93b29d8f). Neither tree was truncated. This checks equality of retained Git blobs, not a fresh replay.

| Path prefix | Earlier blobs | Exact matches | New blobs |
|---|---:|---:|---:|
| components/ | 449 | 449 | 0 |
| src/ | 34 | 34 | 0 |
| scripts/ | 190 | 190 | 1 (maintenance-source audit) |
| tests/ | 118 | 118 | 0 |
| Total | 791 | 791 | 1 |

The following pinned files also matched exactly: requirements-integration.txt (f8771e1), pyproject.toml (107982e), scripts/run_healthcar_final.py (062ef5f), scripts/run_final_revision_attested.py (a305ff8) and components/research_packages.json (00b6511). The latter three are already included in the 791 count; no double counting. Product, demo, workflow and documentation changes are outside the comparison scope. The source-kit report records the actual five-archive replay at b4d79ec, with exit 0 and 102.44 s computational workflow; its dependency and checkout limitations still apply. No new raw archive hash, current revision execution or Windows attestation is claimed.

## Submission checklist

- [x] Published [PowerPoint](HealthCar_BDAPP_Defense_Final_20261211.pptx), report candidate and [submission guide](BDAPP_SUBMISSION_GUIDE.md).
- [x] Verified [public deployment](../reports/defense_public_deployment_20261211.md), [actual public browser](../reports/defense_public_browser_20261211.md) and scoped archive replay evidence.
- [x] Post-#215 research CI [48800598223](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/actions/runs/48800598223) and P1.5 evidence consistency [48800599464](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/actions/runs/48800599464) passed on the compared defense revision.
- [ ] Student: rehearse [English script](BDAPP_DEFENSE_REHEARSAL_SCRIPT_20261211.md), measure duration, confirm actual midterm questions and individual contribution.
- [ ] Student: verify instructor-required file format and submission method, optionally publish formal GitHub prerelease at a reviewed exact commit. Existing RC2 is an earlier branch snapshot, not a formal release.
- [ ] If original private archives are accessible: run the revision-attested wrapper in a compatible environment with a clean checkout and new output directory, retain digest-linked receipts; no original data upload. Follow [runner guide](BDAPP_FINAL_RUN_GUIDE_20261210.md).
- [ ] If original two _009 trees are available: run the existing read-only verifier, preserve original files. Windows verification remains open (#30/#32).

Full scientific acceptance is not a submission checkbox that can be marked by source equality. Battery recall, independent field cohort, manufacturer threshold applicability, measured charging-prefix validation, and physical identity remain open or not accepted according to the [decision ledger](BDAPP_P0_P3_STATUS_20261211.md). No model promotion or deployment change.

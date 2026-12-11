# RC4 extracted-kit acceptance increment — 12 December 2026

The original verified artifact [16549978681](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/actions/runs/48835824842/artifacts/16549978681) remains available according to its metadata (expiry 11 March 2027 UTC). Inner archive SHA-256 2103c82a994306d5c3555036451edc7909a4eefba4c45e05743b3e068ad00f4f. The original browser tests exercised a checkout before packaging.

New standalone verifier checks exact 17 ZIP members (15 source files plus manifest and instructions), bounded expanded bytes, manifest consistency, all eleven immutable RC4 Git blob pins independently of the archive manifest and four later-note member hashes. Later notes are self-consistency checks, not independently authenticated; use an external trusted archive SHA-256 for archive identity. Extraction only to a new directory, with exact allowlisted names. Five regression cases registered.

New workflow builds and checks the ZIP, extracts it, then runs the unmodified pinned Chromium harness against the extracted dashboard and journal viewer with network disabled. Artifact upload follows successful acceptance. CI pending: no new extracted browser pass claimed until logs confirm it. RC4, prior kit, public deployment and original runtime remain unchanged.

After obtaining the inner ZIP, a local verification command is:

```
python scripts/verify_rc4_defense_kit.py HealthCar-Defense-Kit.zip --expected-sha256 2103c82a994306d5c3555036451edc7909a4eefba4c45e05743b3e068ad00f4f --extract HealthCar-Offline
```

That digest is for the original kit only; use the new receipt for a newly packaged version. Open the extracted START-HERE.txt, deck and offline dashboard. No actual student rehearsal, field validation or new source replay.

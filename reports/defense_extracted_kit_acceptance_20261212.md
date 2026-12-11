# RC4 extracted-kit acceptance increment — 12 December 2026

The original verified artifact [16549978681](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/actions/runs/48835824842/artifacts/16549978681) remains available according to its metadata (expiry 11 March 2027 UTC). Inner archive SHA-256 2103c82a994306d5c3555036451edc7909a4eefba4c45e05743b3e068ad00f4f. The original browser tests exercised a checkout before packaging.

New standalone verifier checks exact 17 ZIP members (15 source files plus manifest and instructions), bounded expanded bytes, manifest consistency, all eleven immutable RC4 Git blob pins independently of the archive manifest and four later-note member hashes. Later notes are self-consistency checks, not independently authenticated; use an external trusted archive SHA-256 for archive identity. Extraction only to a new directory, with exact allowlisted names. Five regression cases registered.

New workflow builds and checks the ZIP, extracts it, then runs the unmodified pinned Chromium harness against the extracted dashboard and journal viewer with network disabled. Artifact upload follows successful acceptance. CI pending: no new extracted browser pass claimed until logs confirm it. RC4, prior kit, public deployment and original runtime remain unchanged.

After obtaining the inner ZIP, a local verification command is:

```
python scripts/verify_rc4_defense_kit.py HealthCar-Defense-Kit.zip --expected-sha256 2103c82a994306d5c3555036451edc7909a4eefba4c45e05743b3e068ad00f4f --extract HealthCar-Offline
```

That digest is for the original kit only; use the new receipt for a newly packaged version. Open the extracted START-HERE.txt, deck and offline dashboard. No actual student rehearsal, field validation or new source replay.


## Executed acceptance

[Actual CI run 48863096689](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/actions/runs/48863096689), job 150259034017, passed. Head 5f20c0886aa064058d70d35ab27cc27285c54835; tested merge checkout 7eed4c64c9a27057a44734f4650044cfec0619b4. PR #322 merged at aa8221582bbdbd63bd1d2055b299b09fb0819f89 after 8/8 checks. All 11 frozen pins and four later-note self-consistency checks passed, 17 exact ZIP members. The extracted files passed all 14 reported Chromium check groups; desktop and mobile 390/320, no page errors or external HTTP requests. No optional runtime inventory was supplied; the journal exercise used a synthetic structural fixture, not a real source-backed receipt.

- [New verified kit](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/actions/runs/48863096689/artifacts/16563022464): inner ZIP 154142 bytes, SHA-256 `1753d79b7e73e59eafd3f508db31b7279f439326ae7dcfbad397fa0a1502deaa`; outer artifact digest `f8207d76786f4a9abc5785372f61ae7c494521664b43bba998fb38f61326f7db`.
- [Extracted-kit screenshots](https://github.com/sayenooo/ev-health-monitoring-and-predictive-maintenance-system/actions/runs/48863096689/artifacts/16564182677): outer digest `69127983c1051ab3be30b91873024d475af2bbedd1033749ba075df18afda174`.

Artifact metadata expiry 11 March 2027 UTC. Actual browser logs and artifact metadata reviewed; this follow-up did not separately download the outer archive. Extract outer download then use the inner ZIP. Use the new inner digest, not the old kit's digest, when verifying. No RC4 changes, student rehearsal, real vehicle validation, new inference or raw replay.

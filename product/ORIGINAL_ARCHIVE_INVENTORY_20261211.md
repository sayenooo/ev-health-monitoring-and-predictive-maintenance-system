# Original archive inventory — 2026-12-11

Both original archives were recovered from prior user uploads and read locally. SHA-256 computed over the full ZIP matched the pinned research identity in both cases.

| Component | ZIP bytes | SHA-256 | ZIP entries | Joblib members | Uncompressed Joblib bytes |
|---|---:|---|---:|---:|---:|
| Thermal | 191321749 | 6da89f202900fcab9d2d624ae4fcb34155a7d3c1ea70ad189a22c1a0d254e8b4 | 67 | 16 | 140643932 |
| Charging | 154200411 | 9907a93b1be4d515933a3dfa29d66b723b0e67f87a8913b1bd91d998f7ab4160 | 96 | 6 | 24267436 |

Thermal members: results/models/CUP{2,3,4,5}_h{10,30,60,120}.joblib.
Charging members: results/monitoring/models/fold{0,1,2,3}.joblib; results/session_risk/candidate_models.joblib; results/session_risk/session_risk_model.joblib.

All 22 Joblib members were read and individually hashed without deserialization. A member count is not a count of trained estimators; some bundles may hold persistence policies or multiple candidates.

Selected next export targets:
- Thermal CUP2_h120.joblib: SHA-256 3e4cb86ad648e6a39143507177410449f60a5e49e791eebef9f1b26c322146f4, 9798089 bytes.
- Charging session_risk_model.joblib: SHA-256 e059fa5cfb79db8d3535e37a2e5dab5cf8d0cced32bf88ec901b5ec5b79504a5, 297742 bytes.

These are candidate engineering targets only, not new model selection or validation.

Archive identity: PASS (2/2). Model member inventory: PASS (22 files readable). Model export, inference parity, licensing for hosted deployment, resource benchmarks and deployed inference: NOT VERIFIED. No model artifacts or source data published in this commit. Preserve archive-only public endpoints until provisioning gates pass.

# Original model provisioning acceptance

Status: planned; no new inference or deployment acceptance.

## Model inventory
- Thermal: original TUM CUPRA Born Random Forest folds, 10/30/60/120 s, source archive SHA-256 6da89f202900fcab9d2d624ae4fcb34155a7d3c1ea70ad189a22c1a0d254e8b4.
- Charging A: original controlled-current expectation, +0.1 s.
- Charging B: original HistGradientBoosting technical session termination risk, 30 min.
- Charging source archive SHA-256 9907a93b1be4d515933a3dfa29d66b723b0e67f87a8913b1bd91d998f7ab4160.

## Acceptance checklist
- [ ] Verify original archive hashes and extract exact fitted estimator identities and feature ordering.
- [ ] Document permissions for model redistribution and hosted inference separately; keep restricted artifacts private.
- [ ] Export a safe, versioned inference representation from trusted local artifacts. Never accept uploaded executable model serialization.
- [ ] Pin model, preprocessing, feature schema and reference cohort digests.
- [ ] Verify predictions against original held-out outputs, with predeclared numeric tolerances and explicit missing-data behavior.
- [ ] Validate time ordering, source identity, units, finite inputs and feature availability.
- [ ] Benchmark memory, startup and latency against hosting limits.
- [ ] Add bounded API tests for successful inference, malformed requests and absent/corrupt bundles.
- [ ] Update model catalog readiness only after verified bundle loading.
- [ ] Verify deployed endpoint behavior and record commit, deployment and test receipts.

## Current public contract
GET /api/ml/thermal and GET /api/ml/charging expose archived evidence.
POST endpoints return 503 until verified original models are provisioned.
CSV descriptive monitoring is not trained-model inference.
Historical inference is not independent field validation.
Charging termination risk is not physical failure probability.
No universal EV health score or fault diagnosis is authorized by these experiments.

Do not change these scope flags merely to satisfy a UI demonstration.

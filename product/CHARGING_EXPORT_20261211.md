# Charging B original-model export — 2026-12-11

Local run on the pinned original archive:
- Archive SHA-256: 9907a93b1be4d515933a3dfa29d66b723b0e67f87a8913b1bd91d998f7ab4160
- Model member: HealthCar_Charging/results/session_risk/session_risk_model.joblib
- Member SHA-256: e059fa5cfb79db8d3535e37a2e5dab5cf8d0cced32bf88ec901b5ec5b79504a5
- scikit-learn 1.8.0; trusted pinned archive only.

Numeric JSON schema healthcar.charging.hgb.v1 retains 15 numerical and 3 categorical inputs, both ordinal preprocessing stages (including unknown-category routing), the original baseline logit, categorical bitsets, numerical split thresholds, missing-value directions, 120 trees / 3480 nodes, logistic calibration on raw probabilities clipped to [1e-6, 1-1e-6], and the frozen warning threshold.

Actual local run (seed 20261211):
- 1024 synthetic feature rows, including unknown categories and missing numerical features.
- Maximum absolute raw probability delta: 1.1102230246251565e-16.
- Maximum absolute calibrated probability delta: 2.7755575615628914e-16.
- Warning threshold decision parity: true for every row.
- Predeclared tolerance: 1e-9. PASS synthetic computational parity.
- Local JSON size: 122492 bytes.
- Local JSON SHA-256: 17ae1e92f5979809ab7a882be2c4ad48bcc402aedf48f98ba654288152ddb1fa.

No weights, category inventory or original records published. Synthetic inputs are not real sessions and do not test causal history assembly, scientific performance, or physical fault diagnosis. Held-out archived parity, hosted-use permissions, resource benchmarks, API integration and deployment remain open. Charging A not exported. No model catalog readiness flag changed.

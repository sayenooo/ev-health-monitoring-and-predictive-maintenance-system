# Thermal original model export — 2026-12-11

Local execution on the pinned Thermal archive SHA-256 6da89f202900fcab9d2d624ae4fcb34155a7d3c1ea70ad189a22c1a0d254e8b4 and CUP2_h120.joblib SHA-256 3e4cb86ad648e6a39143507177410449f60a5e49e791eebef9f1b26c322146f4.
Environment: NumPy 2.3.5, pandas 2.2.3, SciPy 1.17.0, scikit-learn 1.8.0, joblib 1.5.3.

Original model: RandomForestRegressor, random_forest_delta, thermal-v1, CUP2, +120 s. Features ordered temp, slope, stator, speed, ambient, aux, air_delta, motor_delta. Output = temp + average tree delta. q90 = 1.4583143173236923 C (historical calibration radius).

Exported locally to numeric JSON, schema healthcar.thermal.cup2.rf120.v1: 100 trees, 135628 nodes, 5389195 bytes. Tree traversal casts input to float32, matching sklearn inference. On 256 deterministic synthetic feature vectors (seed 20261211), max absolute difference from original sklearn predictions was 1.4210854715202004e-14 C; tolerance 1e-9. Synthetic parity PASS. No held-out parity claim: PyArrow 26.0.0 absent and offline installation failed. No original model weights or source data published.

Charging session risk original bundle also loaded successfully; selected HistGradientBoosting pipeline with logistic calibration, 15 numeric and 3 categorical features. No Charging export or parity run yet.

Next gates: archived held-out parity in full pinned environment, hosted use permission review, resource benchmark, API and deployment tests. Public readiness remains unchanged; field validation false.

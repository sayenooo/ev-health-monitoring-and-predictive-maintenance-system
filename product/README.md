# HealthCar product workspace v0.1

Real HTTP service, CSV upload and server-side analysis. This is an operational research workspace, not trained-model inference or physical diagnosis. Five optional measurement channels: battery_v (V), motor_vibration_rms (m/s²), inverter_temp_c (°C), coolant_temp_c (°C), charging_kw (kW), and required t_s (elapsed seconds). Numeric envelopes are input sanity checks, not vehicle safety limits. All thresholds are user-configured. Empty measurements remain missing. A descriptive 120-second linear extrapolation uses recent regular measurements, with persistence displayed separately; it has no field-validated confidence interval. The sample is explicitly simulated.

Run: `pip install -r product/requirements.txt` then `gunicorn --chdir product app:application --bind 0.0.0.0:8000`. Tests: `cd product && python -m unittest -v`.

API: GET /api/health, GET /api/evidence, POST /api/analyze (JSON with csv string and optional thresholds keyed by channel). No account, persistent backend database, live telemetry ingestion, or verified source-specific inference. Requests are processed in memory; do not upload identifiers or sensitive telemetry. The actual archived research results remain separate. No new scientific acceptance or deployment certification.

## v0.2 — Local garage

Users can add up to 12 vehicle aliases, select a vehicle, explicitly save up to 20 computed reports per vehicle, reopen/export or delete reports, and clear all local data. Reports contain downsampled measurements, not raw CSV. Nothing is automatically saved; data stay in browser localStorage, which is not encrypted or account-protected. Do not use on a shared device or store sensitive telemetry. Illustrative and user-uploaded sources stay labeled. Switching vehicles invalidates in-flight results. No cloud synchronization or login. Run JavaScript state tests with `node --test product/garage.test.cjs`.

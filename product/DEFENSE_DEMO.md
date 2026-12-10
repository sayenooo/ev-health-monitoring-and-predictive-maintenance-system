# HealthCar — 100-second defense demo (research release 1.0)

Preparation: use a fresh browser profile; open the public URL and /api/health, create a Demo EV alias and save the illustrative 48-row report, open the EV explorer and research replay in separate tabs. Do not clear an existing user's data. Check the model and replay APIs. Keep a local copy of the application available; run from repository root with `python -m pip install -r product/requirements.txt` and `gunicorn --chdir product app:application --bind 127.0.0.1:8000` (Linux/macOS; on Windows use `cd product` and `python -c "from wsgiref.simple_server import make_server; from app import application; make_server('127.0.0.1',8000,application).serve_forever()"`).

| Time | Screen | Narration |
|---|---|---|
| 0–20 s | Overview and saved report | HealthCar unifies five EV component measurement channels. This example is explicitly simulated; the backend performs actual computations. |
| 20–40 s | EV explorer | The generic 3D schematic links to one saved report. Selecting thermal reveals measurements and review-limit breaches, not a diagnosed fault. |
| 40–55 s | Maintenance | Create a review task from a recorded breach. Tasks are local workflow records, not certified maintenance decisions. |
| 55–80 s | Research replay | Show the archived battery result and charging technical session termination probability. Sources, clocks, model versions and scope remain separate. |
| 80–100 s | Laboratory ML | Show actual Ridge inference, held-out lab cell comparison (0.02481 vs 0.03497 Ah MAE), not an EV pack forecast. |

Optional after the timed demo: start and delete an illustrative live session. The public API accepts compatible external measurements but physical hardware and cloud auth are not connected. Never say that synthetic sample is real or that passing software tests establishes field scientific acceptance. The experimental lab model is separate from original archived research models.

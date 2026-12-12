# HealthCar web application

The v3.9.0 research workspace lets you explore five EV component domains, analyze a CSV, review saved reports and inspect archived experiments. [Open HealthCar 3.0 Cockpit](https://healthcar-iot-cockpit.onrender.com/v3/) · [BDAPP ML workspace](https://healthcar-studio.onrender.com/ml) · [Model Center](https://healthcar-studio.onrender.com/models) · [Historical verification of the earlier deployment](../reports/defense_public_recheck_20261212.md)

## Current public deployment

The companion [HealthCar-IOT](https://github.com/sayenooo/HealthCar-IOT) repository hosts the unified Cockpit with synthetic telemetry and read-only shared advisories. This repository separately hosts the research workspace at `healthcar-studio.onrender.com`, including [Driver Mode and historical Battery inference](https://healthcar-studio.onrender.com/driver). The two applications are linked, not a shared live inference pipeline. Public model execution is source-specific; unavailable and archived-only models remain explicitly distinguished. See the [current defense walkthrough](DEFENSE_DEMO.md).

## Run locally

Use Python 3.12 from the repository root. The development server uses the Python standard library and works on Windows, macOS and Linux.

```bash
cd product
python -c "from wsgiref.simple_server import make_server; from app import application; make_server('127.0.0.1', 8000, application).serve_forever()"
```

Open [Driver Mode](http://127.0.0.1:8000/driver) for the new simple vehicle interface. The [Driver Mode guide](DRIVER_MODE.md) describes its scope. Switch to the research cockpit when technical details are needed; the cockpit and shared engineering navigation provide a return link. These local routes describe the BDAPP workspace; the original HealthCar 3.0 Cockpit is separately hosted.

Open [the local guide](http://127.0.0.1:8000/guide) to load a labeled sample, or open [the local cockpit](http://127.0.0.1:8000/cockpit) and start its six-step tour. To check the local service, use a second terminal at the repository root:

```bash
python product/check_public_release.py --base http://127.0.0.1:8000
```

The Gunicorn command used for a local WSGI launch on Linux, macOS or WSL is available in the [deployment ledger](RELEASE_CANDIDATE_20261211.md#reproduce).

## What you can try

| Area | Workflow |
| --- | --- |
| Workspace and cockpit | Load the labeled sample or import a CSV with elapsed seconds in `t_s` and one or more supported measurement columns. User-configured limits drive the review flags. |
| Reports, alerts and maintenance | Save a report explicitly, review limits and track a task. The garage, saved reports and task state are stored in the current browser. |
| Models and replay | Compare source-specific metrics, run the available historical Battery and Motor examples, and inspect archived outputs. Inverter, Thermal and Charging evidence is available with the default setup. |
| Live | Start a temporary illustrative stream and explore its measurements. Physical vehicle identity and cloud accounts are outside the verified demo scope. |

## Verify changes

From the repository root, use Python 3.12 and Node.js 22:

```bash
cd product
python -m unittest -v
cd ..
node --test product/*.test.cjs product/test_*.cjs product/cloud/client.test.cjs
```

[Automated browser acceptance](../.github/workflows/healthcar-product-browser.yml) · [Scoped deployment ledger](RELEASE_CANDIDATE_20261211.md) · [Defense walkthrough](DEFENSE_DEMO.md) · [Version history](HISTORY.md)

Use representative non-sensitive inputs for demos. Independent field validation remains open.

## External temporary sender (research only)

Start an external API session on the Live page. Set the returned write key in the `HEALTHCAR_WRITE_KEY` environment variable (never commit or put it in command arguments). Use a non-sensitive CSV with increasing elapsed `t_s` and supported measurement channels; empty readings mean unavailable. From the repository root:

```bash
python product/live_sender.py --base http://127.0.0.1:8000 --session SESSION_ID --csv sample.csv
```

Use HTTPS for a remote origin. The sender prevalidates up to 600 rows, paces accepted writes at four per second, and retries only a confirmed API rate rejection (at most two retries). No redirects. On an uncertain transport failure or unexpected acknowledgment it stops, without automatically resending or advancing to another sample. Inspect the receiving session before deciding whether to resume; this is not exactly-once delivery. Never use private telemetry in the public demo. No OBD or physical identity validation is implied.

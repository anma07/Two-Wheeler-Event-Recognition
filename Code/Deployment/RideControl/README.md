# Ride recorder setup and acceptance test

This mode controls one Pi shared by the project team. The app and Pi connect outbound to the same API. Anyone with the app token can see the team's rider names, ages and reports and control the recording. Give the separate Pi token only to the agent. Enter the app token each time the app launches.

FastAPI allocates a UUID when a ride starts. PostgreSQL permits one active UUID at a time. Every two seconds the Pi polls for the active ride. The collector launches the live model, publishes its phase and handles SIGTERM. The Pi keeps recordings under `ride_state/<UUID>/run_<timestamp>/`. The agent waits for both successful collector exit and a final-report marker before uploading the Markdown. PostgreSQL commits the text and completed status in one transaction. History includes the report URL.

## Files

| File | Purpose |
| --- | --- |
| [api.py](api.py) | Provides FastAPI endpoints, initializes the PostgreSQL schema, authenticates the phone and Pi, and stores ride status and reports. |
| [agent.py](agent.py) | Polls for ride requests on the Pi, runs the collector, signals a graceful stop and uploads the final report. |
| [ride-agent.service.example](ride-agent.service.example) | Runs the agent as a systemd service on the Pi. |
| [simulator.py](simulator.py) | Stands in for the collector during a hardware-free test and writes a sample report when stopped. |
| [smoke.py](smoke.py) | Exercises the running demo through the API, from starting a ride to reading its saved report. |
| [compose.yaml](compose.yaml) | Starts the API and PostgreSQL with a persistent database volume. |
| [Dockerfile](Dockerfile) | Builds the Python API image and starts Uvicorn. |
| [requirements.txt](requirements.txt) | Lists the server's Python dependencies. |
| [.dockerignore](.dockerignore) | Limits the Docker build context to the API source and its requirements. |
| [README.md](README.md) | Covers local setup, simulation, and connecting a physical Pi. |

## 1. Start a free local demo

Use Linux or WSL with Docker Compose and Python 3. From the repository root, generate the three local secrets once. Keep this file when restarting.

```bash
(umask 077; set -C; python3 -c 'import secrets; print("\n".join(k+"="+secrets.token_hex(24) for k in ("APP_TOKEN","PI_TOKEN","DB_PASSWORD")))' > Code/Deployment/RideControl/.env)
docker compose -f Code/Deployment/RideControl/compose.yaml up -d --build
```

Compose loads the project environment from Code/Deployment/RideControl/.env. If your Compose installation uses another project directory, pass `--env-file Code/Deployment/RideControl/.env` explicitly. PostgreSQL uses the named volume `rides`. Normal stops, restarts and `docker compose down` preserve the volume. Removing the volume erases this history.

## 2. Verify the flow without hardware

In **terminal A**, run the simulated Pi against this demo API.

```bash
set -a
. Code/Deployment/RideControl/.env
set +a
export RIDE_API_URL=http://127.0.0.1:8000
python3 Code/Deployment/RideControl/agent.py --simulate
```

In **terminal B**, from the repo root, run the acceptance check. Use a fresh demo instance or one with no active ride.

```bash
set -a
. Code/Deployment/RideControl/.env
set +a
python3 Code/Deployment/RideControl/smoke.py
```

Expect a PASS with a ride UUID. The check starts a ride, checks that a competing start returns 409, waits for recording, stops it, waits for completion and opens the simulated report through history. Run it twice to create two history entries. Restart the services and reopen both reports. A simulated report confirms the control and storage path. A physical ride tests sensor capture and ML scoring.

## 3. Run the Android app

Follow the [mobile guide](../mobile/README.md) to connect the app to the simulated ride, exercise the start and stop controls, and build the APK.

## 4. Switch to the real Pi

1. Run the API and PostgreSQL on an always-on computer or server. The supplied Compose file binds the API to loopback. For a remote Pi, expose that service through an HTTPS reverse proxy reachable by the Pi and phone. For example, a Caddy site for your hostname can use `reverse_proxy 127.0.0.1:8000`. Supply the resulting HTTPS origin to both devices. A cloud account is optional.
2. Stop the simulated agent and any standalone sensor-collector service before starting the real agent. Use the Pi environment that already runs `sensor_logger.py --live-model` successfully. Set `RIDE_API_URL` and `PI_TOKEN` on the Pi, then run `python3 Code/Deployment/RideControl/agent.py` from that environment. For headless use, adapt the user, interpreter and working directory in `ride-agent.service.example`, put the two variables in `/etc/technomagic-agent.env`, then install the unit as a systemd service.
3. Start a ride in the app. Allow the GPS wait and calibration to finish. Once running, collect enough IMU data for the model (try at least a minute). Tap Stop. Wait for finalization before removing power. Compare the app's report with the local `report.md`. A ride stopped before usable data exists can finish as failed.
4. If a ride stays at starting or stopping, check agent connectivity. Requests are durable and can take effect when the Pi reconnects. If an upload fails due to connectivity, the agent retries from the local ride folder. The real collector defaults to a one-hour maximum even if the phone disconnects. Set `RIDE_MAX_SECONDS` on the Pi to change it. For a failed ride inspect `ride_state/<UUID>/collector.log` and the run's `live_model.log`.

## ML behaviour and generated data

The agent wraps `Code/DataCollector/sensor_logger.py --live-model`; it does not train or replace the models. Its Python interpreter must contain the hardware dependencies and the compatible ML environment described in [the ML guide](../../ML/README.md). Installing this directory's `requirements.txt` installs API dependencies only.

During recording the default live model is sensor-only, with approximately 30 s calibration and 6.5 s classification lag. Reports during capture are provisional. After a graceful stop the model performs a final batch pass and, where available, optional camera proximity scanning. Finalisation can take substantially longer than stopping the camera. Keep the Pi powered until completion.

Raw camera/sensor data remains in `ride_state/<UUID>/run_<timestamp>/`. This backend's upload flow stores the final Markdown report; it does not make the raw camera footage a cloud video archive. Inspect the actual final files for a physical ride before claiming an end-to-end hardware test.

## Reproducibility and alternative dashboard

The smoke test is a control/storage acceptance test using synthetic reports. It is not the ten-ride ML evaluation and does not establish sensor timing or detection performance. The saved classifier evaluation is in [the final test report](../../../ml_outputs/07_test/test_report_event_model.txt).

[Ride Atlas](../../../ride-atlas/README.md) provides an alternative account-based dashboard and [Pi bridge](../../../ride-atlas/pi/README.md). Its paired-key protocol is separate from this API's APP_TOKEN/PI_TOKEN protocol. Run one agent per Pi; use the matching client/server pair.

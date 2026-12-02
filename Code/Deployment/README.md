# Deployment

To record a ride directly on the Pi through systemd, use [sensor-collector.service.example](sensor-collector.service.example) and the instructions below. To start and stop rides from the [Ride Atlas](../../ride-atlas/README.md) dashboard, follow its [Pi bridge guide](../../ride-atlas/pi/README.md). The [RideControl guide](RideControl/README.md) covers the team API that the bridge's agent is based on. Run only one collector on a Pi at a time.

## 1. Configure the Service File

1. Copy the example service unit file:

```bash
cp Code/Deployment/sensor-collector.service.example sensor-collector.service
```

2. Open `sensor-collector.service` in a text editor:

- Replace `User=esw` with your actual Pi username (e.g., `pi` or your custom username).
- Verify the `WorkingDirectory` matches your repository location (`/home/<user>/esw-m26-46_technomagic`).
- Set your desired ride duration in `ExecStart` (e.g., `--duration 300` for 5 minutes).

---

## 2. Install and Enable the Service

Copy the unit file to systemd and reload the daemon:

```bash
# Copy to systemd directory
sudo cp sensor-collector.service /etc/systemd/system/

# Reload systemd manager configuration
sudo systemctl daemon-reload

# Enable service to start on boot (optional, only if you want it to trigger upon power-on)
sudo systemctl enable sensor-collector.service
```

---

## 3. Managing the Collection Service

- **Start Recording Manually**:

```bash
sudo systemctl start sensor-collector.service
```

- **Check Live Health & Status**:

```bash
# Check service status:
sudo systemctl status sensor-collector.service

# View live logging state:
cat current_status.json
```

- **Stop Recording Safely (Before unplugging power)**:

```bash
sudo systemctl stop sensor-collector.service
```
> [!CAUTION]
> Always allow `sensor_logger.py` to stop cleanly via `systemctl stop` or wait for the duration timeout so file buffers and video containers are flushed to disk before disconnecting the power bank.

## Choose one control path

| Mode | Guide | Control and storage |
|---|---|---|
| Standalone service | This page | Fixed-duration logger on the Pi; recordings and reports stay on the Pi |
| Ride Atlas | [dashboard](../../ride-atlas/README.md), [Pi bridge](../../ride-atlas/pi/README.md) | Start/stop from the browser with your account; the Pi uses a paired device key and uploads the final report to your account |
| RideControl | [RideControl](RideControl/README.md) | Rides started and stopped through a FastAPI + PostgreSQL service (team API token and a separate Pi token); the final report is uploaded to the service |

All paths use the same collector and ML code. Run only one of them on a Pi at a time (one agent, or the standalone service). Ride Atlas can also display a report recorded any other way: import its `report.json` (and optionally `events.csv`, `event_metrics.csv`, `report.md`) from the ride folder.

## Interpreter, finalisation and artifacts

Set `ExecStart` to the absolute path of the Pi Python interpreter containing the collector and ML dependencies. The example uses `/usr/bin/python3`; this will not see packages installed only in a virtual environment. Also update `--status-file` to the selected repository location. Enabling the service records automatically on boot; omit enable if rides should start only on request.

The supplied service passes `--live-model`. Live inference defaults to the sensor-only model, needs approximately 30 s for initial calibration, and classifies with approximately 6.5 s lag. Video records concurrently; optional scene/proximity scanning runs after recording. Finalisation can be slow, so the example allows 960 s for shutdown. Wait for collection and report generation before powering down.

```bash
sudo journalctl -u sensor-collector.service -f
```

Runs are saved under `runs/run_<timestamp>/` for standalone collection. Controlled agents use `ride_state/<ride-id>/run_<timestamp>/`. Live/final reports are in the run directory, unlike standalone `ride_report.py`, which writes to `ml_outputs/10_reports/`. Controlled workflows use finalisation markers before uploading. Check `status.json`, `collector.log` and `live_model.log` when a ride does not finish.

Hardware configuration and calibration are documented in [setup](../DataCollector/setup.md); model requirements and limitations are in [ML](../ML/README.md). A successful control simulation validates command/report transport, not real sensors or ML accuracy.

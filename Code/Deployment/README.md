# Deployment

There are two ways to run the recorder on the Pi:

| Mode | Guide | Control and storage |
|---|---|---|
| Standalone service | This page | Fixed-duration recording started by systemd; recordings and reports stay on the Pi |
| Ride Atlas | [Dashboard](../../ride-atlas/README.md), [Pi bridge](../../ride-atlas/pi/README.md) | Start and stop from the browser; the Pi uploads the final report to your account |

Both use the same collector and ML code. Run only one of them on a Pi at a time. The Ride Atlas bridge runs rides through the [capture worker](RideControl/README.md). Ride Atlas can also show a report recorded the standalone way: import its `report.json` (and optionally `events.csv`, `event_metrics.csv` and `report.md`) from the ride folder.

Wiring, calibration and the Python environment are covered in [setup](../../setup.md); the model and its limitations are in [ML](../ML/README.md).

## 1. Configure the service file

Copy the example unit file:

```bash
cp Code/Deployment/sensor-collector.service.example sensor-collector.service
```

Then edit `sensor-collector.service`:

- Replace `User=esw` with your Pi username.
- Set `WorkingDirectory` and the `--status-file` path to your repository location (`/home/<user>/esw-m26-46_technomagic`).
- Set `ExecStart` to the Python interpreter that has the collector and ML packages. The example uses `/usr/bin/python3`, which will not see packages installed only in a virtual environment.
- Set the ride length with `--duration` (for example `--duration 300` for 5 minutes).

## 2. Install and enable the service

```bash
sudo cp sensor-collector.service /etc/systemd/system/
sudo systemctl daemon-reload

# Optional: start recording automatically every time the Pi boots
sudo systemctl enable sensor-collector.service
```

## 3. Start, check and stop a recording

```bash
sudo systemctl start sensor-collector.service     # start
sudo systemctl status sensor-collector.service    # service status
cat current_status.json                           # recording phase, GPS and camera health
sudo journalctl -u sensor-collector.service -f    # live log
sudo systemctl stop sensor-collector.service      # stop early
```

> [!CAUTION]
> Always stop with `systemctl stop` or let the duration run out, then wait for the report to finish before unplugging the power bank. Otherwise the files and video may not be fully written.

## What happens during and after a ride

The service runs with `--live-model`, so the Pi classifies events during the ride using the IMU and GPS model. It needs about 30 s to calibrate at the start, and each event appears about 6.5 s after it happens. Video is recorded at the same time; the optional scan for people and vehicles runs after recording. Finishing can take several minutes, so the example allows 960 s for shutdown.

Standalone rides are saved in `runs/run_<timestamp>/`, and the live and final reports are written inside that folder. (Running `ride_report.py` on a laptop writes to `ml_outputs/10_reports/` instead.) Rides started from Ride Atlas are saved in `ride_state/<ride-id>/run_<timestamp>/`. If a ride does not finish, check `status.json` and `live_model.log` in the ride folder, and the service log (`journalctl`). Ride Atlas rides also have a `collector.log`.

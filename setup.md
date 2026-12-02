# System setup and execution guide

Run shell commands from the repository root. For a first ride, wire the sensors, configure the Pi, run the diagnostics, then record and review the ride. The systemd section covers unattended recording. The ML section includes the environment for the saved models, report generation, replay and optional retraining.

## Hardware Pinout & Wiring

| Sensor / Module | Sensor Pin | Raspberry Pi Pin | Interface / Bus | Details |
|---|---|---|---|---|
| **MPU-6500 IMU** | VCC | Pin 1 (3.3V) | 3.3V DC Power | Address `0x68` |
| | GND | Pin 9 (GND) | Ground | Common Ground |
| | SCL | Pin 5 | GPIO 3 (I2C1 SCL) | Onboard pull-ups |
| | SDA | Pin 3 | GPIO 2 (I2C1 SDA) | |
| **u-blox NEO-6M GPS** | VCC | Pin 2 or 4 (5.0V) | 5.0V Power | Powers onboard 3.3V LDO & active antenna |
| | GND | Pin 6 (GND) | Ground | Common Ground |
| | TXD | Pin 10 | GPIO 15 (UART RXD0) | NMEA telemetry stream |
| | RXD | Pin 8 | GPIO 14 (UART TXD0) | Dynamic UBX command tuning |
| **Camera Module 3** | Ribbon Cable | CSI Port | MIPI CSI-2 | 1080p @ 30 FPS H.264 |

> [!IMPORTANT]
> **NEO-6M Antenna Placement & Scooter Hardening:**
> - The ceramic patch antenna must be facing **straight UP toward the open sky** (metallic ground plane on bottom, ceramic square on top).
> - Keep the GPS antenna at least **15–20 cm away** from the Raspberry Pi CPU/USB 3.0 ports and camera ribbon cable to prevent RF desensitization.
> - Ensure the tiny gold U.FL coaxial antenna connector is firmly clicked into the module and immobilized with tape so scooter vibrations cannot wiggle it loose.

## Configure the Raspberry Pi

Enable I²C for the MPU-6500 and enable camera detection for the CSI module in the Pi boot configuration (`/boot/firmware/config.txt` on current images). Install the system tools and create the collector environment:

```bash
sudo apt update
sudo apt install -y python3-venv python3-pip python3-smbus i2c-tools rpicam-apps ffmpeg
python3 -m venv --system-site-packages venv
source venv/bin/activate
python3 -m pip install smbus2 pyserial pynmea2 numpy scipy pandas pyyaml lightgbm matplotlib
```

After rebooting or opening a new terminal, return to the repository root and run `source venv/bin/activate`. For live inference, the collector starts the model with its own Python interpreter. Install the compatible ML packages described under **ML environment** into that same Pi environment before passing `--live-model`.

### Free the UART for GPS
By default, Raspberry Pi OS runs `serial-getty` on `/dev/serial0`, which intercepts UART bytes and corrupts GPS NMEA sentences (causing fragmented sentences like `$GPRMC,105` and persistent "NO FIX").

Run the automated setup script:
```bash
sudo bash Code/Testing/setup_serial.sh
sudo reboot
```

*(Alternatively via `sudo raspi-config` -> Interface Options -> Serial Port: Login Shell: **No**, Serial Hardware: **Yes**).*

### Headless VNC setup for power-bank field collection

VNC is configured in Raspberry Pi OS; it does **not** require a change to the sensor code. Install the desktop edition of Raspberry Pi OS (VNC is not available on Raspberry Pi OS Lite), configure the Pi to join your phone hotspot or another trusted Wi-Fi network, and enable SSH during imaging as a fallback.

On current Raspberry Pi OS, enable the included WayVNC server:

```bash
sudo raspi-config
# Interface Options -> VNC -> Yes
```

Connect the laptop or phone and the Pi to the same hotspot, then use the Pi's hostname or its IP address with a VNC client. Find the IP with:

```bash
hostname -I
```

If the team specifically needs **RealVNC** rather than the built-in WayVNC server, select `Advanced Options -> Wayland -> X11` in `raspi-config`, reboot, then install `realvnc-vnc-server` as documented by RealVNC. Do not expose VNC port 5900 directly to the public internet; use only the hotspot/LAN or a VPN.

The collector now writes `status.json` inside each run directory once per second. It shows `waiting_for_gps`, `recording`, `stopping`, `complete`, or `failed`, plus GPS and camera health. This makes the state visible from VNC or over SSH without interrupting capture. A VNC window is for setup, preflight, and starting/stopping runs; do not operate a laptop or phone while riding.

---

## Sensor tests and calibration

### Verify IMU (I2C)
```bash
# Should show 0x68 active on the grid
i2cdetect -y 1

# Run 6-position accelerometer and gyroscope calibration:
python3 Code/Testing/imu_calibrate.py

# Verify calibrated accelerometer (~1.0g on Z when level) and gyroscope (~0 deg/s when static)
python3 Code/Testing/imu_calibrated.py
```

### GPS Hardware Diagnostics & Satellite Signal Monitor
Run the interactive diagnostic dashboard:
```bash
python3 Code/Testing/gps_diagnostic.py
```
This displays:
- Fix Status: `NO FIX` vs `VALID (3D Fix)`
- Satellites Tracked vs Satellites in View
- Live SNR Signal Bar Chart per Satellite (`PRN 01-32`)
- Latitude, Longitude, Altitude, Speed (km/h & knots), Heading, and HDOP precision
- System warnings if `serial-getty` is still intercepting the port.

### Standalone GPS Logger
```bash
python3 Code/Testing/gps_logger.py
```

### Verify Camera Module 3
```bash
bash Code/Testing/camera_test.sh
```

---

## Record a ride

`sensor_logger.py` logs the Camera, GPS, and MPU-6500 IMU simultaneously mapped to a single monotonic timebase (`time.monotonic_ns()`).

### Preflight Check
```bash
python3 Code/DataCollector/sensor_logger.py --preflight
```

### Record a Synchronized Run
```bash
# Record for 60 seconds (default):
python3 Code/DataCollector/sensor_logger.py --duration 60

# Record for 5 minutes with specific GPS timeout:
python3 Code/DataCollector/sensor_logger.py --duration 300 --gps-lock-timeout 90

# Allow up to three minutes for an outdoor GPS fix:
python3 Code/DataCollector/sensor_logger.py --duration 300 --gps-lock-timeout 180

# Record without waiting for GPS fix (e.g. testing indoors):
python3 Code/DataCollector/sensor_logger.py --duration 60 --gps-lock-timeout 0
```

### Power-bank workflow

1. Charge a power bank capable of a stable **5 V / 3 A minimum for Pi 4** (or **5 V / 5 A USB-C PD for Pi 5**) and use a short, good-quality USB-C cable.
2. Boot the Pi while stationary, connect over VNC/SSH, and run the preflight check.
3. Outdoors, start a bounded collection run (for example `--duration 300`) and confirm `status.json` reports `recording`.
4. Let the run finish or stop it with `Ctrl+C` / `systemctl stop`; wait for the `complete` or `stopped` status before unplugging the power bank. Never disconnect power to stop a capture because it can corrupt the video or CSV files.

### Output files inside `runs/run_<timestamp>/`

The current processor writes `synchronized_dataset_v2.csv` (one row per frame), `imu_camera_synced_v2.csv` (one row per IMU sample with the nearest camera frame and interpolated GPS), and `sync_report_v2.json` (timing method, error bound and stream statistics). Read the report for the measured run before interpreting alignment error.

Earlier datasets use these filenames and fields:

1. **`synchronized_dataset.csv`**: **Master AI-Ready Dataset**. Rows are frame-synchronized at 30 FPS, containing:
   - Video frame index (`frame_index`) and presentation timestamp (`frame_pts_ms`).
   - Monotonic nanoseconds (`timestamp_mono_ns`), elapsed seconds (`elapsed_s`), and UTC time.
   - Calibrated 3-axis accelerometer and gyroscope instantaneous readings (`ax_g`, `ay_g`, `az_g`, `gx_deg_s`, `gy_deg_s`, `gz_deg_s`) and magnitude vectors.
   - Inter-frame window statistical aggregations (`ax_window_mean`, `accel_window_p2p_g` for road bump/vibration detection).
   - Fused GPS telemetry (`gps_latitude`, `gps_longitude`, `gps_speed_kmh`, `gps_course_deg`, `gps_status`, `gps_sats_tracked`).
   - Synchronization error field (`sync_error_ms`); 4.8 ms is roughly half an IMU sample period at 104 Hz.
2. `imu_camera_synced.csv` associates the 104 Hz IMU samples with a matching camera frame (`camera_frame_idx`).

The collector also saves these files in the run directory:

- `imu.csv` contains the timestamped IMU samples.
- `camera.h264`: Hardware-encoded H.264 video stream (1080p @ 30 FPS).
- `camera.pts`: Hardware frame presentation timestamps (rpicam timecode v2).
- `gps.csv`: Raw NMEA sentence arrival log with monotonic nanosecond timestamps.
- `manifest.json`: Unified clock synchronization parameters and run metadata.
- `status.json`: Live/final run state, including collection phase, sample count, and latest GPS/camera health.

Set `RUN` to the name of the ride directory you want to process. For example:

```bash
RUN=run_20261116T175101
```

### Create a timing-correct 720p review video

Do this after a run has completed, on the Pi or on another machine with FFmpeg installed:

```bash
python3 Code/DataCollector/create_review_video.py "runs/$RUN"
```

This writes `review_720p.mkv` in that run directory. It reads, but never changes,
`camera.h264` and `camera.pts`. The review file is variable-frame-rate: every
displayed frame is assigned the timestamp recorded in `camera.pts`, rather than
an assumed 30 or 60 FPS. Matroska stores packet timestamps on its 1 ms grid, so
the result is accurate to at most 0.5 ms of the original PTS—without cumulative
drift. If the raw video and PTS files do not contain exactly the same number of
frames, the command stops instead of producing a potentially misaligned video.
To replace only an existing review output, add `--overwrite`.

### Synchronization and audits

#### Automated Synchronization Processing (on any run):
```bash
python3 Code/DataCollector/sync_processor.py "runs/$RUN"
```

#### Run Multi-Sensor Synchronization Audit:
```bash
python3 Code/Testing/verify_sync.py "runs/$RUN"
python3 Code/Testing/sync_and_camera_report.py "runs/$RUN"
```

## Run the collector as a systemd service (optional)

Use one collector at a time. Stop any agent that controls the sensors before running this standalone service. Save the following unit as `sensor-collector.service`, or copy the identical template with `cp Code/Deployment/sensor-collector.service.example sensor-collector.service`.

```ini
[Unit]
Description=TechNoMagic synchronized sensor collection
Wants=network-online.target
After=network-online.target

[Service]
Type=simple
User=esw
WorkingDirectory=/home/esw/esw-m26-46_technomagic
ExecStart=/usr/bin/python3 Code/DataCollector/sensor_logger.py --duration 300 --gps-lock-timeout 90 --status-file /home/esw/esw-m26-46_technomagic/current_status.json --live-model
KillSignal=SIGTERM
TimeoutStopSec=960
Restart=no

[Install]
WantedBy=multi-user.target
```

Edit `User`, `WorkingDirectory`, the Python executable and the absolute `--status-file` path for your Pi. Use the interpreter with both the collector and ML dependencies. Adjust `--duration` for your ride. The unit allows up to 960 seconds for shutdown and report finalisation.

```bash
sudo cp sensor-collector.service /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl start sensor-collector.service
sudo systemctl status sensor-collector.service
cat current_status.json
sudo journalctl -u sensor-collector.service -f
```

Press Ctrl+C to leave the log viewer. To finish a ride early, run `sudo systemctl stop sensor-collector.service`. Wait for the service to finish writing the report before disconnecting power. To start collection automatically at boot, run `sudo systemctl enable sensor-collector.service`.

## Selected model and results

`Code/ML/models/event_model.pkl` is **LightGBM with sensors + optical flow** (`lgbm:sensor+flow`), with a 156-sample window. `sensor_model.pkl` is the sensor-only reference and live default. `video_model.pkl` is a separate learned video-only alternative. DINOv2 and Transformers were explored but are not part of the selected classifier. YOLO is used for scene/proximity analysis, not as an input to that classifier. There is no LLM in the inference pipeline.

The final test report in `ml_outputs/07_test/test_report_event_model.txt` records ten test rides, 6,819 windows and retraining on train + validation data:

| Metric | Sensors + flow | Sensors only |
|---|---:|---:|
| Raw accuracy | 81.1% | 80.4% |
| Postprocessed accuracy | 82.1% | 81.1% |
| Postprocessed macro-F1 | 0.691 | 0.678 |
| Bumps found | 80/106 | 66/106 |
| Bump false alarms | 49 | 58 |

| Class | Precision | Recall | F1 |
|---|---:|---:|---:|
| straight | 0.87 | 0.91 | 0.89 |
| stop | 0.88 | 0.85 | 0.87 |
| left_turn | 0.57 | 0.76 | 0.65 |
| right_turn | 0.51 | 0.83 | 0.63 |
| u_turn | 0.85 | 0.44 | 0.58 |
| speed_breaker | 0.66 | 0.44 | 0.53 |

Accuracy is over windows, not the percentage of complete manoeuvres found. Macro-F1 weights classes equally. Event matching uses overlap checks and bump-centre tolerance; it is not strict one-to-one assignment. Historical reports under other output folders and old script comments are different experiments and should not be mixed with these numbers.

## ML environment

Use Python 3.12 and a dedicated environment. `Code/ML/requirements.txt` records the versions associated with the saved pickles. Installation availability is platform-dependent; the commands below are not an assertion that package installation has been freshly verified.

```bash
python3.12 -m venv venv_ml
venv_ml/bin/python -m pip install --extra-index-url https://download.pytorch.org/whl/cpu -r Code/ML/requirements.txt
```

On Windows use `venv_ml\Scripts\python`. The pinned `torch` build has a `+cpu` suffix for Linux/Windows. On macOS, make a local requirements copy with `torch==2.15.0` in place of `torch==2.15.0+cpu` and install that copy. If a recorded version is unavailable, preserve the working training environment or resolve compatibility explicitly rather than silently upgrading dependencies.

YOLO annotation and proximity scanning additionally require `ultralytics` and its dependencies; it is not in the ML requirements file. Resolve those against the pinned ML environment. The standalone video dependencies are listed in `Code/requirements.txt`.

DINOv2 weights are not included. The configured local path falls back to `facebook/dinov2-small`; extraction may need network access for the first download. Some prediction paths compute DINO caches even when the selected sensor+flow model does not use them.

### Generate a sensor-only scorecard for one ride

With the ML environment installed, set `RUN` to your ride directory name and run:

```bash
RUN=run_20261116T175101
venv_ml/bin/python Code/ML/ride_report.py "$RUN" --model sensor_model.pkl --no-proximity
cat "ml_outputs/10_reports/$RUN/report.md"
```

## Inputs and paths

Settings are in `Code/ML/config.yaml`. `paths.runs_csv` defaults to `runs/`. Raw camera video is git-ignored. If matching video folders live elsewhere:

```bash
export ESW_RUNS_VIDEO=/absolute/path/to/runs
```

A ride folder contains `imu.csv`, GPS data, `manifest.json`, `camera.pts`, optional camera metadata, and separately supplied `camera.h264`. For labelled rides, `imu_gps_labelled2.csv` takes precedence over `imu_gps_labelled.csv`. Unlabelled prediction can load `imu.csv`.

```bash
venv_ml/bin/python Code/DataCollector/sync_processor.py "runs/$RUN"
venv_ml/bin/python Code/ML/predict_ride.py "$RUN"
venv_ml/bin/python Code/ML/ride_report.py "$RUN"
```

Synchronise the actual folder containing the ride data. The ML loader discovers a camera offset from labelled sync columns or `synchronized_dataset_v2.csv`. Camera PTS plus this offset aligns video features with sensor elapsed time. Missing video/sync yields unavailable video features; LightGBM can process missing feature values. This is not an automatic switch to the separately trained sensor model.

## Pipeline stages

### 1. Inspect, synchronise and review labels

`p1_inspect_data.py` inventories data quality. `video_prelabel.py` drafts events (camera detectors for stops and speed breakers, gyro for turns) into `labels_draft.csv`, and `make_verify_video.py` renders a verify video with the true ride time burned in. A human corrects intervals into `runs/<run>/labels_verified.csv`, then `labels_from_video.py` maps their video times to per-sample sensor labels in `imu_gps_labelled2.csv`. Unlisted intervals become straight.

```bash
venv_ml/bin/python Code/ML/p1_inspect_data.py --runs runs
venv_ml/bin/python Code/ML/video_prelabel.py --drafts-only
venv_ml/bin/python Code/ML/make_verify_video.py "$RUN"
venv_ml/bin/python Code/ML/labels_from_video.py "$RUN" --check-only
venv_ml/bin/python Code/ML/labels_from_video.py "$RUN"
```

The label commands add derived files to ride folders. Only rides whose labels were checked (or the original labelled set) are kept in `runs/`; four rides with unreliable automatic labels were removed. Six vibration-affected rides are designated for training, with bump windows masked. Run inventory and quality reports are historical snapshots, not the current training-set count.

### 2. Clean signals and estimate axes

`common/data.py` sorts/deduplicates samples, removes flagged failed reads, resamples to 104 Hz, marks gaps over 0.05 s, smooths GPS speed and applies fourth-order zero-phase low-pass filters. Normal cutoffs are 15 Hz acceleration and 10 Hz gyro; vibration runs use 3 and 2 Hz.

The ML loader estimates up from low-motion gravity, gyro bias from stationary samples, and forward from correlation with GPS-derived acceleration. It projects data to forward/lateral/up acceleration and roll/pitch/yaw rate, adds speed, integrates yaw for heading, and subtracts a slow trend for bump signals. This orientation routine differs from the synchronisation processor's vehicle-axis export. Resampling GPS does not increase its approximately 1 Hz information content. Offline filtering and ride-wide calibration are not causal operations.

### 3. Extract video features

```bash
venv_ml/bin/python Code/ML/p2_video_features.py --runs "$RUN"
# Optical flow only:
venv_ml/bin/python Code/ML/p2_video_features.py --runs "$RUN" --no-dino
```

The decoder uses each frame's PTS and sensor offset. It caches Farnebäck motion at approximately 10 FPS in `06_video/<run>_flow.csv` and frozen DINOv2-small 384-dimensional embeddings at approximately 5 FPS in `<run>_dino.npz`. Motion frames are 480×270; DINO input is configured at 280×154. Existing caches are reused unless `--force` is supplied. Regenerate caches when source timing or feature code changes.

`p2_video_crosscheck.py` searches detector settings against training labels and writes comparison artifacts and detector parameter files. Running it overwrites settings. The saved `02_prelabels/video_detector_report.txt` is a historical four-test-ride experiment whose yaw settings differ from the current JSON. It does not validate the current camera rules. The current `AdaptiveSpeedBumpDetector` aliases the fixed biphasic-pitch detector; do not claim a separate local-noise adaptive implementation.

### 4. Build windows

```bash
venv_ml/bin/python Code/ML/p4_build_dataset.py
```

Windows contain 156 samples (1.5 s), spaced by 52 samples (0.5 s). Ordinary labels come from the centre, with at least 60% purity for training; a bump within ±0.4 s of the centre overrides the ordinary label. Gap windows are excluded from training/evaluation and vibration bump windows are masked.

`common/features.py` computes channel mean/std/min/max/range; jerk, high-pass vertical/pitch statistics and bump-energy shape; heading/speed context at 3, 6 and 12 s; and optical-flow motion/context statistics. DINO alternatives add scene-change features and 16-component PCA of window embedding means. Dataset outputs are `04_dataset/windows_T156.npz` and its metadata CSV.

### 5. Train and select

```bash
venv_ml/bin/python Code/ML/p5_train.py
```

This overwrites model/experiment artifacts. It compares LightGBM sensor, sensor+flow, sensor+video and video variants, plus sensor and fusion Transformers. The default performs grouped four-fold CV for LightGBM; `--cv-kinds` can include Transformer runs. PCA and normalisation are fitted on training data. Class weights compensate for imbalance; validation supports early stopping.

The recorded architecture log has 14 training and four validation rides. Selection requires a video-using model and ranks by CV macro-F1 where available. Sensor-only CV macro-F1 was 0.695, sensor+flow 0.680, sensor+video 0.662 and video-only 0.626. Thus sensor+flow is the selected video-using configuration, not the winner of every comparison. See `05_models/selected.json`, `comparison_T156.csv` and `train_arch_compare.log`.

Ride-level grouping avoids overlap leakage from random window splits. Some folders represent halves of original rides; independence by original session/rider/route requires further auditing. The U-turn ablation retains six classes; its five-class accuracy gain did not exceed the code's removal criterion.

### 6. Final test

```bash
venv_ml/bin/python Code/ML/p7_final_test.py
```

This evaluates saved models and overwrites `07_test` outputs. `--retrain` fits on train+validation; adding `--save` also overwrites model pickles. The checked-in final report records this retrained case. Treat the named test set as held out for model selection; repeated tuning against test results invalidates that interpretation. Source comments referring to four test rides predate the current ten-ride split.

### 7. Postprocess predictions

`common/events.py` smooths three-window predictions while preserving bumps, merges intervals and filters short events. Within a turn bout, heading change ≥140° promotes the bout only if the model already predicted a U-turn there; a U-turn below 90° is demoted to left/right. These sensor-heading thresholds differ from camera-only visual-rotation thresholds.

## Inference, reports and annotation

```bash
venv_ml/bin/python Code/ML/predict_ride.py "$RUN"
venv_ml/bin/python Code/ML/predict_ride.py "$RUN" --model sensor_model.pkl
venv_ml/bin/python Code/ML/predict_ride.py "$RUN" --model video_model.pkl
venv_ml/bin/python Code/ML/ride_report.py "$RUN" --no-proximity
venv_ml/bin/python Code/ML/annotate_video.py "$RUN" --start 40 --seconds 40
venv_ml/bin/python Code/ML/annotate_full_ride.py "$RUN" --start 40 --seconds 40
```

| Output | Location |
|---|---|
| Main event intervals and timeline | `ml_outputs/09_predictions/<run>/` |
| Sensor/video alternative predictions | `09_predictions_sensor/`, `09_predictions_video/` |
| Score report, JSON, event metrics and timeline | `ml_outputs/10_reports/<run>/` |
| Event annotation | `ml_outputs/demo_video/<run>_annotated.mp4` |
| Full annotation with object boxes and CSVs | `ml_outputs/demo_video/<run>/` |

`annotate_video.py` overlays model/reference/rule events and telemetry. `annotate_full_ride.py` adds YOLO boxes and IDs (default 5 FPS detection; `--no-objects` skips them). These rendered demonstrations are postprocessed artifacts, not proof of live camera inference.

## Quality score

`ride_report.py` uses predictions from the chosen model, then `common/scoring.py` measures straight-riding jerk, GPS-derived braking/starting acceleration, speed×yaw lateral g, steering-rate derivatives, and bump speed/jolt. Optional `common/proximity.py` estimates object distances from assumed real heights and boxes, and TTC from tracks and flow divergence. Scene scanning defaults to 3 FPS on laptop and 1 FPS during Pi finalisation.

Default `safety` scoring uses:

| Category | Weight |
|---|---:|
| Smoothness | 0.30 |
| Braking | 0.25 |
| Starting | 0.10 |
| Turns | 0.20 |
| Speed breakers | 0.15 |

Braking/starting use comfortable/harsh limits of 0.15/0.30 g; lateral turn acceleration uses 0.20/0.35 g. Comfortable values score 8.5, with gentler values approaching 10. Relative metrics compare against `models/quality_baseline.json` (28 rides, predicted events), using a same-vehicle baseline when sufficient data exists; their maximum is 9.5. The loader can fall back to the pooled baseline for an unknown vehicle/date.

Within a metric, event weight is `1 + ((10 - score)/2)^2`. Metric scores form category scores; category weights are renormalised when missing. Harsh measurements subtract 0.25 each (maximum 2); critical measurements subtract 1.5 each, with caps of 4 for one critical moment and 2.5 for two or more. Counts are scored measurement moments, not necessarily distinct physical incidents. Fewer than three measurable categories marks a score partial.

Turn entry speed, road texture and normalised forward clearance are information only. Absolute limits and monocular proximity estimates need independent validation. These are heuristic quality scores, not certified safety labels or supervised quality predictions.

```bash
venv_ml/bin/python Code/ML/ride_report.py --check
venv_ml/bin/python Code/ML/ride_report.py --check --scoring relative
# Replaces the baseline using all currently included labelled rides:
venv_ml/bin/python Code/ML/ride_report.py --rebuild-baseline
```

Update `quality.vehicles` for new vehicles/dates. Relative quality benchmarking uses all baseline rides and is separate from held-out event-classifier evaluation.

## Live Pi and replay

```bash
python3 Code/DataCollector/sensor_logger.py --duration 300 --live-model
venv_ml/bin/python Code/ML/stream_infer.py --replay "$RUN" --realtime
venv_ml/bin/python Code/ML/live_ride.py --simulate "runs/$RUN" --speed 10
venv_ml/bin/python Code/ML/bench_pi.py
```

`live_ride.py` defaults to sensors only, follows the growing CSV, calibrates for approximately 30 s and classifies every 0.5 s using a nominal 20 s ring buffer. Approximately 6.5 s of deliberate lag supplies centred context. Events can take longer to finish. It writes provisional reports every 60 s by default, then a final batch report and optional video scene scan after recording. The final report is saved in the ride folder as `report.md`.

`stream_infer.py --live` is an unfinished direct-driver integration stub; use the collector with `--live-model` for the implemented live workflow. Replay can use cached video features; it does not demonstrate live extraction. `bench_pi.py` measures classifier/flow/DINO stages on the machine where invoked; its streaming path uses cached video features. No end-to-end Pi throughput or zero-latency warning guarantee follows from the script alone.

## Reproduction cautions

`run_all.sh` is a historical orchestration script, not a read-only analysis command. It tunes camera settings, rebuilds datasets, retrains/overwrites models, evaluates tests, regenerates the video model and rebuilds quality baselines. Its explicit prediction ride list predates the current test split. Prefer the individual commands above with recorded configuration and input versions.

The checkout omits raw video, DINO weights and large caches. Historical camera reports, score reports and script docstrings may reflect older settings. Exact reproduction needs matching data, dependencies, cache versions and training flags. Night/rain performance, unseen-rider generalisation, monocular distance accuracy and human agreement with quality scores are not established by the saved window metrics.

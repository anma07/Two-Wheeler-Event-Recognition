# Two-wheeler driving event recognition and riding quality

Embedded Systems Workshop (ESW), Team TechNoMagic (Team 46). Faculty advisor: Dr. Deepak Gangadharan. Teaching assistant: Geethika Palla.

| Member | Roll number |
|---|---|
| Ambika S | 2025111033 |
| Ananya B | 2025101061 |
| Avani Mandlik | 2025111028 |
| Tanisha P | 2025111024 |

## What the system does

A Raspberry Pi mounted on a scooter records three sensors:

| Sensor | Measures | Target rate |
|---|---|---|
| MPU-6500 IMU | Acceleration and rotation, 3 axes each | 104 Hz |
| NEO-6M GPS | Position and speed | about 1 Hz |
| Camera Module 3 Wide | Forward video, with a timestamp for every frame | 1920×1080 at 30 FPS |

The software recognises six riding events: `straight`, `stop`, `left_turn`, `right_turn`, `u_turn` and `speed_breaker`. It then measures how each event was ridden and produces a 1–10 riding quality score with an explanation.

```text
IMU + GPS + camera → timestamped recording → synchronisation onto one clock
    → cleaned signals + 1.5 s windows with sensor and video features
    → LightGBM classifier → smoothing into event intervals
    → physical measurements per event (+ optional camera proximity analysis)
    → report.md / report.json / event_metrics.csv / timeline.png
```

The code can be run in three different ways:

| Path | Entry point | What it does |
|---|---|---|
| Main post-ride classifier | `Code/ML/predict_ride.py`, `Code/ML/ride_report.py` | Uses the saved `event_model.pkl`: LightGBM with IMU, GPS and camera optical-flow features. This is the main result of the project. |
| Live monitoring on the Pi | `Code/ML/live_ride.py` | Uses `sensor_model.pkl` (IMU + GPS only) by default. Needs about 30 s of calibration at the start and reports each event about 6.5 s after it happens. Writes a full final report after the recording ends. |
| Standalone camera analysis | `Code/main.py` | Camera only: optical-flow rules for events, pretrained YOLO object boxes with IoU tracking, and a separate camera-only 0–100 quality score. |

DINOv2 image embeddings and time-series Transformers were tested as alternatives but were not selected. DINOv2 and YOLO are **not** inputs to the selected six-class event classifier. YOLO is used for visualisation and for the optional proximity measurements in the quality score (distance and time to contact with people and vehicles ahead).

## Recorded evaluation

The checked-in [final test report](ml_outputs/07_test/test_report_event_model.txt) evaluates 6,819 overlapping windows from ten test rides that were not used for training or model selection. These numbers come from that saved run; cloning the repository does not re-run the experiment.

| Metric                                   | Sensors + optical flow (final) | Sensors only |
| ---------------------------------------- | -----------------------------: | -----------: |
| Raw window accuracy                      |                          81.1% |        80.4% |
| Accuracy after smoothing (postprocessed) |                          82.1% |        81.1% |
| Macro-F1 after smoothing                 |                          0.691 |        0.678 |


The model was chosen using the validation rides and grouped cross-validation (grouped by ride). The chosen configuration, the best one that uses the camera, was then retrained on the train + validation rides and tested once on the ten test rides. Adding the camera does not improve every class or every split. See the [ML guide](Code/ML/README.md) for per-class results, the method and the limitations.

## Videos

- [Deployment video](https://drive.google.com/file/d/1E_xx1NgVmjpQSoI2dl0k1xRQKCQMFx4y/view?usp=sharing): the system recording a ride on a scooter, with the Raspberry Pi running the event model live.
- [Presentation video](https://drive.google.com/file/d/1_8yfe8Fpu4uP05nhUdO-kW14_gRnd7y3/view?usp=sharing): the final presentation with voice-over.

## Repository map

| Directory                              | Contents                                                       |
| -------------------------------------- | -------------------------------------------------------------- |
| [Code](Code/README.md)                 | Data collection, camera analysis, ML, testing and deployment   |
| [runs](runs/)                          | Recorded rides: telemetry, timestamps, labels and run metadata |
| [ml_outputs](ml_outputs/)              | Saved evaluation results and generated reports                 |
| [ride-atlas](ride-atlas/README.md)     | Web dashboard with user accounts for viewing ride reports      |
| [Resources](Resources/README.md)       | Reference papers and third-party case designs                  |
| [Demos](Demos/README.md)               | Deployment video and how to render annotated ride videos       |
| [Presentation](Presentation/README.md) | Final presentation slides and video                            |

## Record and analyse a ride

Run all commands from the repository root. Follow [setup.md](setup.md) for wiring, Pi interfaces, sensor calibration, collector dependencies and the ML environment.

```bash
# On the Pi, in its collector/ML environment:
python3 Code/DataCollector/sensor_logger.py --preflight     # check the sensors
python3 Code/DataCollector/sensor_logger.py --duration 300 --gps-lock-timeout 180 --live-model

# On a laptop, after copying the ride folder into runs/, in the ML environment:
venv_ml/bin/python Code/DataCollector/sync_processor.py runs/run_<timestamp>
venv_ml/bin/python Code/ML/ride_report.py run_<timestamp>
# To skip the optional YOLO proximity scan (faster):
venv_ml/bin/python Code/ML/ride_report.py run_<timestamp> --no-proximity
```

Replace `<timestamp>` with the actual folder name. `ride_report.py` writes to `ml_outputs/10_reports/<run>/`. When recording with `--live-model` on the Pi, the live and final reports are written inside the ride's own folder instead. You do not need to run any training script to analyse a new ride.

## Data and timing

Raw camera videos and large regenerated feature caches are not in git (they are too large). Get the matching videos separately. If they are not inside `runs/`, set `ESW_RUNS_VIDEO` to the folder that contains them. Always keep each video with its matching `camera.pts` file and sensor data. No raw camera videos are included in this repository.

`camera.pts` stores the real timestamp of every frame, so frames dropped by the camera show up as gaps instead of shifting the video against the sensors. Newer rides use the camera's own sensor timestamps; older rides use estimated start times, and their uncertainty is recorded. Timestamps are stored in nanoseconds, but this does not mean the sensors are aligned to nanosecond or microsecond accuracy. The measured accuracy for each ride is in its `sync_report_v2.json`.

## Riding quality score and limitations

The default safety score:

- compares braking, acceleration, turning and proximity against fixed limits,
- compares jerk and speed-breaker measurements against a saved baseline of all 28 recorded rides,
- gives badly ridden events extra weight in the average,
- subtracts points for harsh and critical moments, and caps the score after a critical moment.

Road texture, turn entry speed and forward clearance are shown in the report for information but do not affect the score. If some categories cannot be measured, the score is marked as partial.

The score is a configurable engineering heuristic. It is not a safety certification, and it has not been validated against ratings from expert riders. GPS updates only about once per second, and interpolation cannot recover short changes in speed. Camera distances are estimates from a single camera using assumed object heights. Performance at night, in rain and with new riders has not been evaluated.

## Deployment and Use of AI tools

See the [deployment guide](Code/Deployment/README.md) for running the recorder as a systemd service on the Pi, and [Ride Atlas](ride-atlas/README.md) for the report dashboard. Run only one recording or control agent on a Pi at a time.

We used AI assistants (Claude, Codex and Gemini) for help writing and debugging code, including the data-collection workflow, running comparison experiments, and drafting and reviewing documentation against the source code and saved results. No conversation logs are included in this repository. The hardware was built, every ride was recorded, and every test label was checked against video by the team. Model training results and physical measurements come from our own runs, not from AI-generated text. See [Resources](Resources/README.md) for attribution of reference papers and third-party designs.

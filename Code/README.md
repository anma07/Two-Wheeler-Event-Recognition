# Implementation guide

Run commands from the repository root, not from this directory. Begin with the [project overview](../README.md), [hardware setup](DataCollector/setup.md) and [ML guide](ML/README.md).

## Modules and entry points

| Location | Responsibility |
|---|---|
| `DataCollector/sensor_logger.py` | Coordinates IMU, asynchronous GPS, camera, health/status and optional live model |
| `DataCollector/imu_driver.py`, `gps_driver.py` | Sensor access, calibration and GPS parsing |
| `DataCollector/sync_processor.py` | Common-clock camera/IMU/GPS alignment and per-run timing reports |
| `DataCollector/create_review_video.py` | Timestamp-aware review-video generation |
| `Testing/` | Hardware calibration and diagnostics, GPS analysis and synchronisation inspection |
| `src/visual_motion.py` | Farnebäck optical flow and approximate camera yaw/pitch/roll dynamics |
| `src/*_detector.py`, `event_merger.py` | Camera-only temporal event rules and interval merging |
| `src/object_detector.py`, `object_tracker.py` | Pretrained YOLO boxes and same-class greedy IoU tracking |
| `src/depth_analyzer.py` | Relative depth/proxy metrics; main pipeline explicitly uses optical-flow mode |
| `src/ride_quality_analyzer.py` | Standalone camera-only 0–100 score |
| `main.py` | Camera-only pipeline and optional annotation |
| `ML/` | Dataset building, learned classification, 1–10 scoring, reports and demos |
| `Deployment/` | Pi recording service, and the RideControl API with its Pi agent for remote start/stop |

## Camera-only analysis

Use an environment containing the packages in [requirements.txt](requirements.txt). These broad video dependencies are separate from the pinned [ML requirements](ML/requirements.txt); avoid upgrading a working model environment unintentionally.

```bash
python3 Code/main.py --video runs/run_<timestamp>/camera.h264 --pts runs/run_<timestamp>/camera.pts --max-seconds 120 --render-video --output-dir ml_outputs/camera_demo
```

Default sampling is 10 FPS for motion and 2 FPS for objects. The pipeline resizes motion frames to 480×270, estimates flow, applies stop/turn/bump rules, tracks YOLO detections, and writes `events.csv`, `events.json`, `objects.csv`, `ride_quality.csv` and optional `annotated.mp4`.

It also writes compatibility copies of events and camera-quality files into `Code/`, even with a custom output directory. Review those changes before committing. `--untuned` ignores the saved detector settings; `--legacy-bumps` selects the original class. The current `AdaptiveSpeedBumpDetector` is a compatibility subclass, not a separate adaptive noise algorithm. `--depth-overlay` is accepted but the current entry point does not save depth-overlay frames.

## Main ML workflow

```bash
venv_ml/bin/python Code/ML/predict_ride.py run_<timestamp>
venv_ml/bin/python Code/ML/ride_report.py run_<timestamp>
venv_ml/bin/python Code/ML/annotate_full_ride.py run_<timestamp> --start 40 --seconds 40
```

The main classifier uses sensor and optical-flow features. Object detection supports separate scene/proximity analysis. The main 1–10 score and the camera-only 0–100 score are different algorithms.

## Diagnostics

```bash
python3 Code/Testing/imu_calibrate.py
python3 Code/Testing/imu_calibrated.py
python3 Code/Testing/gps_diagnostic.py
python3 Code/Testing/verify_sync.py runs/run_<timestamp>
python3 Code/Testing/sync_and_camera_report.py runs/run_<timestamp>
```

Calibration and sensor diagnostics require the Pi and connected hardware. Consult script help and the hardware guide before changing device interfaces or calibration files.

## Development and reproducibility

Keep raw data unchanged, record derived outputs separately, preserve the ML dependency versions when loading pickles, and split ML evaluation by recording rather than randomly by overlapping windows. Source comments and historical outputs can describe earlier configurations; current configuration, implementation and the named final-test artifacts take precedence. No application code or physical hardware behaviour is validated merely by updating documentation.

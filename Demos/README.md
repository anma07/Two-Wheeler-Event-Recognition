# Demonstrations

The video of the system deployed on a scooter is linked in [Deployment.md](Deployment.md).

Raw ride videos and rendered clips are too large for git, so they are not in this repository. The commands below render annotated videos from a recorded ride and need its `camera.h264` and `camera.pts`. Run them from the repository root in the [ML environment](../Code/ML/README.md#environment).

## Annotated clip with object boxes

```bash
export ESW_RUNS_VIDEO=/absolute/path/to/runs
venv_ml/bin/python Code/ML/annotate_full_ride.py run_20261018T174914 --start 40 --seconds 40
```

This writes `ml_outputs/demo_video/run_20261018T174914/run_20261018T174914_40s_40.mp4`, plus CSVs of the model events, camera-rule events and detected objects. Without `--start` and `--seconds` it renders the whole ride as `run_20261018T174914_full.mp4`. Objects are detected with YOLO at 5 FPS by default; `--no-objects` skips them.

## Event banners and sensor traces only

```bash
venv_ml/bin/python Code/ML/annotate_video.py run_20261018T174914 --start 40 --seconds 40
```

This writes `ml_outputs/demo_video/run_20261018T174914_annotated.mp4`.

## Camera-only rules

```bash
python3 Code/main.py --video "$ESW_RUNS_VIDEO/run_20261018T174914/camera.h264" --pts "$ESW_RUNS_VIDEO/run_20261018T174914/camera.pts" --max-seconds 120 --render-video --output-dir ml_outputs/camera_demo
```

This writes `annotated.mp4` and event, object and quality files to the output directory, with copies in `Code/`. It uses only the camera rules, not the learned classifier.

## What the overlay shows

| Element | Meaning |
|---|---|
| MODEL | Event predicted by the classifier (sensors + optical flow by default) |
| LABEL | Hand-made reference label, where one exists; not a prediction |
| CAMERA RULES / VIDEO RULES | The separate optical-flow rule detector |
| Object boxes and IDs | YOLO detections, kept as tracks by box overlap (IoU) |
| Speed / yaw / jolt traces | Sensor readings, aligned to the video using the frame timestamps |
| BUMP alert | A speed-breaker crossing predicted by the model; it marks the crossing, not the bump ahead of time |

In the example ride, the [saved report](../ml_outputs/10_reports/run_20261018T174914/report.md) has a speed breaker at about 51 s, a U-turn at about 124–146 s and a right turn at about 225 s.

## How the camera is used

The camera records 1080p at 30 FPS, and every frame's real timestamp is saved, so dropped frames do not shift the overlays away from the footage.

For motion, about ten frames per second are resized to 480×270 and compared with Farnebäck optical flow. When the scooter moves forward, the left and right sides of the scene spread apart; in a turn, both sides shift the same way. This gives an estimate of turning (yaw), and the vertical flow gives a pitch signal that the camera rules use for speed breakers. YOLO separately detects people and vehicles.

The classifier combines the optical-flow statistics with IMU and GPS features in 1.5 s windows. All of this video processing runs after the ride; live on the Pi, the model uses the IMU and GPS only, with about 6.5 s of delay.

## Reading the results

A rendered video is an example, not a measure of accuracy. For accuracy, see the [final ten-ride test](../ml_outputs/07_test/test_report_event_model.txt): 82.1% window accuracy, and 80 of 106 speed-breaker crossings found with 49 false alarms.

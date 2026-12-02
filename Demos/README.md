# Demonstrations

Raw and generated videos are git-ignored and are not included in this checkout. This directory contains instructions rather than published demo links. Supply the matching recording and timestamps before rendering. Run commands from the repository root with the [ML environment](../Code/ML/README.md#environment).

## Generate a demonstration

```bash
export ESW_RUNS_VIDEO=/absolute/path/to/runs
venv_ml/bin/python Code/ML/annotate_full_ride.py run_20261018T174914 --start 40 --seconds 40
```

Output for the clip above: `ml_outputs/demo_video/run_20261018T174914/run_20261018T174914_40s_40.mp4`, with model-event, camera-rule and object CSVs. Omitting `--start` and `--seconds` renders the whole ride as `run_20261018T174914_full.mp4` in the same directory. Full annotation adds YOLO boxes and IDs; use `--no-objects` if object dependencies are unavailable. Its default object detection rate is 5 FPS.

For event banners and sensor traces without object boxes:

```bash
venv_ml/bin/python Code/ML/annotate_video.py run_20261018T174914 --start 40 --seconds 40
```

Output: `ml_outputs/demo_video/run_20261018T174914_annotated.mp4`.

For the separate camera-only rules and YOLO path:

```bash
python3 Code/main.py --video "$ESW_RUNS_VIDEO/run_20261018T174914/camera.h264" --pts "$ESW_RUNS_VIDEO/run_20261018T174914/camera.pts" --max-seconds 120 --render-video --output-dir ml_outputs/camera_demo
```

This writes `annotated.mp4` and event/object/quality files to the selected directory, plus compatibility copies in `Code/`. It does not run the learned sensor+flow classifier.

## Explain the display

| Element | Meaning |
|---|---|
| MODEL | Learned event prediction; default is sensors + optical flow |
| LABEL | Reference annotation, only where available; not another prediction |
| CAMERA RULES / VIDEO RULES | Separate optical-flow rule detector |
| Object boxes and IDs | Pretrained YOLO detections associated by IoU tracking |
| Speed/yaw/jolt traces | Sensor evidence aligned using camera PTS and the ride offset |
| BUMP alert | Model-predicted crossing, not advance visual localisation of a bump |

Show a straight segment, a turn, a bump with its vertical-acceleration spike, and a traffic segment. Follow with [the saved report](../ml_outputs/10_reports/run_20261018T174914/report.md). Candidate video times from that report are about 51 s (bump), 124–146 s (U-turn), and 225 s (right turn). Preview the actual footage to verify these choices.

## Two-minute camera presentation

We record forward-facing video at a target of 1080p and 30 FPS, along with actual frame timestamps. Those timestamps prevent dropped frames from shifting the sensor overlays away from the footage.

For motion analysis we sample approximately ten frames per second, resize to 480×270, and calculate dense Farnebäck optical flow. We examine road and background regions separately. Forward motion expands the scene towards opposite sides; a turn shifts both sides together. Combining left/right background flow helps estimate yaw while reducing translation effects. Vertical flow provides a pitch proxy used by camera rules for bump-crossing responses.

A separate pretrained YOLO model detects road users and vehicles, and a simple overlap tracker maintains IDs. The main classifier combines optical-flow statistics with IMU and GPS features in 1.5-second windows. The selected LightGBM model achieved a saved postprocessed test accuracy of 82.1% and macro-F1 of 0.691 on ten rides, versus 81.1% accuracy for sensors alone.

The annotated video exposes predictions, reference labels, camera rules and physical sensor traces together. The camera supplies scene context; the IMU supplies physical motion. These are post-ride annotations: live Pi inference defaults to the sensor-only model and has approximately 6.5 seconds of classification lag.

## Result interpretation

Use [the final ten-ride test](../ml_outputs/07_test/test_report_event_model.txt), not old bump counts in script comments. It records 80/106 bump events found with 49 false alarms. Detection is imperfect. A rendered video is a qualitative example, not independent validation of detection, tracking or distance accuracy. Never display a reference label as if it were a prediction.

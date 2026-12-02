# Two-wheeler driving event recognition and riding quality

Embedded Systems Workshop (ESW), Team TechNoMagic. Faculty advisor: Dr. Deepak Gangadharan. Teaching assistant: Geethika Palla.

| Member | Roll number |
|---|---|
| Ambika S | 2025111033 |
| Ananya B | 2025101061 |
| Avani Mandlik | 2025111028 |
| Tanisha P | 2025111024 |

## What the system does

A Raspberry Pi records an MPU-6500 IMU (target 104 Hz), NEO-6M GPS (approximately 1 Hz), and Camera Module 3 video (target 1920×1080 at 30 FPS). The software recognises `straight`, `stop`, `left_turn`, `right_turn`, `u_turn`, and `speed_breaker`, then measures riding dynamics and generates an explained 1–10 quality score.

```text
IMU + GPS + camera → timestamped recording → synchronisation
    → cleaned signals + windowed sensor/video features
    → LightGBM → smoothing and event intervals
    → physical measurements + optional camera proximity analysis
    → report.md / report.json / event_metrics.csv / timeline.png
```

There are three distinct execution paths:

| Path | Implementation | Behaviour |
|---|---|---|
| Main post-ride classifier | `Code/ML/predict_ride.py`, `ride_report.py` | Saved `event_model.pkl`: LightGBM with IMU, GPS and optical-flow features |
| Live Pi monitoring | `Code/ML/live_ride.py` | Defaults to `sensor_model.pkl`; 30 s initial calibration and approximately 6.5 s classification lag; final batch report after recording |
| Standalone camera analysis | `Code/main.py` | Optical-flow event rules, pretrained YOLO boxes, IoU tracking and a separate camera-only 0–100 quality score |

DINOv2 embeddings and time-series Transformers were evaluated as alternatives. DINOv2 and YOLO are not inputs to the selected six-class event classifier. YOLO supports visualisation and optional proximity-based quality measurements.

## Recorded evaluation

The checked-in [final test report](ml_outputs/07_test/test_report_event_model.txt) evaluates 6,819 overlapping windows from ten test rides. These are saved experiment results, not a claim that every checkout has rerun the experiment.

| Metric | Sensors + optical flow | Sensors only |
|---|---:|---:|
| Raw window accuracy | 81.1% | 80.4% |
| Postprocessed accuracy | 82.1% | 81.1% |
| Postprocessed macro-F1 | 0.691 | 0.678 |
| Bump events found | 80/106 | 66/106 |
| Bump false alarms | 49 | 58 |

Selection used validation and grouped cross-validation; the chosen video-using configuration was then retrained on train + validation rides for the saved final test. Fusion does not improve every class or every split. See the [ML guide](Code/ML/README.md) for class metrics, methodology and limitations.

## Repository map

| Directory | Contents |
|---|---|
| [Code](Code/README.md) | Collection, camera analysis, ML, testing and deployment |
| [runs](runs/) | Telemetry, timestamps, labels and run metadata |
| [ml_outputs](ml_outputs/) | Saved evaluation results and generated reports |
| [ride-atlas](ride-atlas/README.md) | Account-based report dashboard and Pi bridge |
| [CAD](CAD/README.md) | Enclosure designs and STL generator |
| [Resources](Resources/README.md) | Reference manuscripts and hardware design sources |
| [Demos](Demos/README.md) | How to generate and explain demonstration videos |
| [Presentation](Presentation/README.md) | Available presentation artifacts and evaluation outline |

## Record and analyse

Run commands from the repository root. First follow [setup.md](setup.md) and the [hardware guide](Code/DataCollector/setup.md) for wiring, OS interfaces, calibration and collector dependencies. For model dependencies use the separate [ML environment instructions](Code/ML/README.md#environment).

```bash
# On the configured Pi, using its collector/ML environment:
python3 Code/DataCollector/sensor_logger.py --preflight
python3 Code/DataCollector/sensor_logger.py --duration 300 --gps-lock-timeout 180 --live-model

# After copying a ride to this machine, in the ML environment:
venv_ml/bin/python Code/DataCollector/sync_processor.py runs/run_<timestamp>
venv_ml/bin/python Code/ML/ride_report.py run_<timestamp>
# Skip optional YOLO proximity scanning:
venv_ml/bin/python Code/ML/ride_report.py run_<timestamp> --no-proximity
```

Replace `<timestamp>` with an actual folder suffix. Reports are written to `ml_outputs/10_reports/<run>/`. The collector's live workflow writes its reports inside the run directory. Do not run training scripts merely to analyse a new ride.

## Data and timing

Raw camera videos and large regenerated feature caches are git-ignored; obtain matching videos separately. Set `ESW_RUNS_VIDEO` to their parent directory if they are outside `runs/`. Keep each video's matching `camera.pts` and sensor data together. No raw camera videos are included in this checkout.

Camera PTS preserves gaps caused by dropped frames. Newer runs use camera sensor metadata; older runs use estimated anchors with recorded uncertainty. Nanosecond clock representation does not imply nanosecond or microsecond synchronisation accuracy. See each run's `sync_report_v2.json`.

## Riding quality and limits

The default `safety` score combines fixed acceleration/proximity limits with comparisons against the saved 28-ride baseline, gives bad measurements extra weight, and applies harsh/critical penalties and caps. Road texture, turn entry speed and normalised forward clearance are informational in the current configuration. Missing measurements can produce a partial score.

The score is a configurable engineering heuristic, not a safety certification or a model validated against independent expert rider ratings. GPS is approximately 1 Hz; interpolation does not recover short speed transients. Camera distances are monocular estimates using assumed object heights. Weather, night-time and unseen-rider generalisation require additional evaluation.

## Deployment and AI assistance

Use the [deployment guide](Code/Deployment/README.md) for standalone systemd recording, the Flutter/RideControl stack, or Ride Atlas. Run one recording/control agent per Pi.

Repository resources disclose Codex, Claude and Gemini assistance with the collection workflow. Documentation was also reviewed with Codex against checked-in source and experiment artifacts. No public conversation archive is included. See [Resources](Resources/README.md) for attribution; model training and physical validation remain separate from AI-assisted implementation.

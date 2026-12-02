# Riding-event ML and quality pipeline

Commands below run from the repository root. This guide describes the checked-in implementation and names the saved experiment artifacts; it does not imply a fresh training or hardware run.

## Selected model and results

`models/event_model.pkl` is **LightGBM with sensors + optical flow** (`lgbm:sensor+flow`), with a 156-sample window. `sensor_model.pkl` is the sensor-only reference and live default. `video_model.pkl` is a separate learned video-only alternative. DINOv2 and Transformers were explored but are not part of the selected classifier. YOLO is used for scene/proximity analysis, not as an input to that classifier. There is no LLM in the inference pipeline.

The [final test report](../../ml_outputs/07_test/test_report_event_model.txt) records ten test rides, 6,819 windows and retraining on train + validation data:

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

## Environment

Use Python 3.12 and a dedicated environment. [requirements.txt](requirements.txt) records the versions associated with the saved pickles. Installation availability is platform-dependent; the commands below are not an assertion that package installation has been freshly verified.

```bash
python3.12 -m venv venv_ml
venv_ml/bin/python -m pip install --extra-index-url https://download.pytorch.org/whl/cpu -r Code/ML/requirements.txt
```

On Windows use `venv_ml\Scripts\python`. The pinned `torch` build has a `+cpu` suffix for Linux/Windows. On macOS, make a local requirements copy with `torch==2.15.0` in place of `torch==2.15.0+cpu` and install that copy. If a recorded version is unavailable, preserve the working training environment or resolve compatibility explicitly rather than silently upgrading dependencies.

YOLO annotation and proximity scanning additionally require `ultralytics` and its dependencies; it is not in the ML requirements file. Resolve those against the pinned ML environment. The standalone video dependencies are listed in `Code/requirements.txt`.

DINOv2 weights are not included. The configured local path falls back to `facebook/dinov2-small`; extraction may need network access for the first download. Some prediction paths compute DINO caches even when the selected sensor+flow model does not use them.

## Inputs and paths

Settings are in [config.yaml](config.yaml). `paths.runs_csv` defaults to `runs/`. Raw camera video is git-ignored. If matching video folders live elsewhere:

```bash
export ESW_RUNS_VIDEO=/absolute/path/to/runs
```

A ride folder contains `imu.csv`, GPS data, `manifest.json`, `camera.pts`, optional camera metadata, and separately supplied `camera.h264`. For labelled rides, `imu_gps_labelled2.csv` takes precedence over `imu_gps_labelled.csv`. Unlabelled prediction can load `imu.csv`.

```bash
venv_ml/bin/python Code/DataCollector/sync_processor.py runs/run_<timestamp>
venv_ml/bin/python Code/ML/predict_ride.py run_<timestamp>
venv_ml/bin/python Code/ML/ride_report.py run_<timestamp>
```

Synchronise the actual folder containing the ride data. The ML loader discovers a camera offset from labelled sync columns or `synchronized_dataset_v2.csv`. Camera PTS plus this offset aligns video features with sensor elapsed time. Missing video/sync yields unavailable video features; LightGBM can process missing feature values. This is not an automatic switch to the separately trained sensor model.

## Pipeline stages

### 1. Inspect, synchronise and review labels

`p1_inspect_data.py` inventories data quality. `video_prelabel.py` drafts events (camera detectors for stops and speed breakers, gyro for turns) into `labels_draft.csv`, and `make_verify_video.py` renders a verify video with the true ride time burned in. A human corrects intervals into `runs/<run>/labels_verified.csv`, then `labels_from_video.py` maps their video times to per-sample sensor labels in `imu_gps_labelled2.csv`. Unlisted intervals become straight.

```bash
venv_ml/bin/python Code/ML/p1_inspect_data.py --runs runs
venv_ml/bin/python Code/ML/video_prelabel.py --drafts-only
venv_ml/bin/python Code/ML/make_verify_video.py run_<timestamp>
venv_ml/bin/python Code/ML/labels_from_video.py run_<timestamp> --check-only
venv_ml/bin/python Code/ML/labels_from_video.py run_<timestamp>
```

The label commands add derived files to ride folders. Only rides whose labels were checked (or the original labelled set) are kept in `runs/`; four rides with unreliable automatic labels were removed. Six vibration-affected rides are designated for training, with bump windows masked. Run inventory and quality reports are historical snapshots, not the current training-set count.

### 2. Clean signals and estimate axes

`common/data.py` sorts/deduplicates samples, removes flagged failed reads, resamples to 104 Hz, marks gaps over 0.05 s, smooths GPS speed and applies fourth-order zero-phase low-pass filters. Normal cutoffs are 15 Hz acceleration and 10 Hz gyro; vibration runs use 3 and 2 Hz.

The ML loader estimates up from low-motion gravity, gyro bias from stationary samples, and forward from correlation with GPS-derived acceleration. It projects data to forward/lateral/up acceleration and roll/pitch/yaw rate, adds speed, integrates yaw for heading, and subtracts a slow trend for bump signals. This orientation routine differs from the synchronisation processor's vehicle-axis export. Resampling GPS does not increase its approximately 1 Hz information content. Offline filtering and ride-wide calibration are not causal operations.

### 3. Extract video features

```bash
venv_ml/bin/python Code/ML/p2_video_features.py --runs run_<timestamp>
# Optical flow only:
venv_ml/bin/python Code/ML/p2_video_features.py --runs run_<timestamp> --no-dino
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
venv_ml/bin/python Code/ML/predict_ride.py run_<timestamp>
venv_ml/bin/python Code/ML/predict_ride.py run_<timestamp> --model sensor_model.pkl
venv_ml/bin/python Code/ML/predict_ride.py run_<timestamp> --model video_model.pkl
venv_ml/bin/python Code/ML/ride_report.py run_<timestamp> --no-proximity
venv_ml/bin/python Code/ML/annotate_video.py run_<timestamp> --start 40 --seconds 40
venv_ml/bin/python Code/ML/annotate_full_ride.py run_<timestamp> --start 40 --seconds 40
```

| Output | Location |
|---|---|
| Main event intervals and timeline | `ml_outputs/09_predictions/<run>/` |
| Sensor/video alternative predictions | `09_predictions_sensor/`, `09_predictions_video/` |
| Score report, JSON, event metrics and timeline | `ml_outputs/10_reports/<run>/` |
| Event annotation | `ml_outputs/demo_video/<run>_annotated.mp4` |
| Full annotation with object boxes and CSVs | `ml_outputs/demo_video/<run>/` |

`annotate_video.py` overlays model/reference/rule events and telemetry. `annotate_full_ride.py` adds YOLO boxes and IDs (default 5 FPS detection; `--no-objects` skips them). These rendered demonstrations are postprocessed artifacts, not proof of live camera inference. See [Demos](../../Demos/README.md).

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
venv_ml/bin/python Code/ML/stream_infer.py --replay run_<timestamp> --realtime
venv_ml/bin/python Code/ML/live_ride.py --simulate runs/run_<timestamp> --speed 10
venv_ml/bin/python Code/ML/bench_pi.py
```

`live_ride.py` defaults to sensors only, follows the growing CSV, calibrates for approximately 30 s and classifies every 0.5 s using a nominal 20 s ring buffer. Approximately 6.5 s of deliberate lag supplies centred context. Events can take longer to finish. It writes provisional reports every 60 s by default, then a final batch report and optional video scene scan after recording. Controlled uploads require the final marker and complete artifacts.

`stream_infer.py --live` is an unfinished direct-driver integration stub; use the collector with `--live-model` for the implemented live workflow. Replay can use cached video features; it does not demonstrate live extraction. `bench_pi.py` measures classifier/flow/DINO stages on the machine where invoked; its streaming path uses cached video features. No end-to-end Pi throughput or zero-latency warning guarantee follows from the script alone.

## Reproduction cautions

`run_all.sh` is a historical orchestration script, not a read-only analysis command. It tunes camera settings, rebuilds datasets, retrains/overwrites models, evaluates tests, regenerates the video model and rebuilds quality baselines. Its explicit prediction ride list predates the current test split. Prefer the individual commands above with recorded configuration and input versions.

The checkout omits raw video, DINO weights and large caches. Historical camera reports, score reports and script docstrings may reflect older settings. Exact reproduction needs matching data, dependencies, cache versions and training flags. Night/rain performance, unseen-rider generalisation, monocular distance accuracy and human agreement with quality scores are not established by the saved window metrics.

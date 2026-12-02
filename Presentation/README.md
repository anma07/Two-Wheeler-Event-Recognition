# Presentation artifacts and evaluation guide

Included artifacts are [ESW_progress.pdf](ESW_progress.pdf) and [sync_telemetry_dashboard.png](sync_telemetry_dashboard.png). A final presentation named `ESW_final.pdf` is not present in this checkout. The progress slides are historical and may precede the current model, labels and scoring rules.

## Suggested evaluation structure

1. Problem: recognise two-wheeler manoeuvres and explain riding quality with complementary sensors.
2. Hardware: Raspberry Pi, MPU-6500, NEO-6M and Camera Module 3; discuss target rates and mounting/calibration.
3. Timing: shared monotonic clock, true frame PTS, metadata or estimated anchors, and measured uncertainty.
4. Pipeline: cleaning → 1.5 s windows / 0.5 s stride → feature-level sensor/flow fusion → LightGBM → event postprocessing.
5. Evidence: ten-ride saved test, confusion matrix, class metrics and sensor-only comparison.
6. Demonstration: annotated turn and bump, traffic objects, then the explained score report.
7. Limits: delayed live classification, weak rare-class performance, label/session independence, approximate camera distances and unvalidated quality thresholds.

## Numbers to use consistently

| Result | Value |
|---|---:|
| Test rides / windows | 10 / 6,819 |
| Postprocessed sensor+flow accuracy | 82.1% |
| Postprocessed sensor+flow macro-F1 | 0.691 |
| Sensor-only accuracy / macro-F1 | 81.1% / 0.678 |
| Bump events found / false alarms | 80 of 106 / 49 |

Source: [final test report](../ml_outputs/07_test/test_report_event_model.txt). Accuracy is window-level. Macro-F1 exposes imbalance and rare-class weaknesses. The recorded final model was retrained on train + validation after selection.

## Claims to distinguish

- Selected classifier: LightGBM with sensors + optical flow; DINOv2 and Transformers were alternatives.
- YOLO: pretrained object detector, not the six-class manoeuvre classifier.
- Live Pi: sensor-only by default, approximately 30 s calibration and 6.5 s classification lag; final video scene scanning is post-ride.
- Main score: heuristic 1–10 safety/comfort score; separate camera-only score is 0–100.
- Camera timing: timestamp precision is not synchronisation accuracy; use run-specific uncertainty.
- Camera bump rules: detect crossing response, not a speed breaker's position ahead.
- CAD performance: isolation/EMI reduction are design goals unless measurements establish their effect.

See [Demos](../Demos/README.md) for a two-minute camera script and rendering commands, and [ML](../Code/ML/README.md) for implementation detail. No public presentation or demo-video URL has been supplied in the repository.

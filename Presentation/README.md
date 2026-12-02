# Presentation

This folder holds the final evaluation slides: [presentation.pdf](presentation.pdf). Extra results and supporting detail are in the appendix at the end of the deck.

A video of the system deployed on a scooter is linked in [Demos/Deployment.md](../Demos/Deployment.md).

## What the final presentation covers

1. **Problem and motivation:** recognising six riding events on a scooter (straight, stop, left turn, right turn, U-turn, speed breaker) and rating how well the ride went.
2. **Hardware:** Raspberry Pi 4 with an MPU-6500 IMU (104 Hz), NEO-6M GPS (1 Hz) and Camera Module 3 Wide (1080p, 30 fps), all on one shared clock.
3. **Method:** the ride is cut into overlapping 1.5 s windows (a new one every 0.5 s). Each window gets 73 sensor and optical-flow features, LightGBM labels it, and neighbouring windows are merged into events.
4. **Results:** held-out test rides and an external dataset (numbers below).
5. **Riding score:** each event is measured against fixed or relative limits and combined into a 1–10 score.
6. **Demo:** the model running live on the Pi during a ride.

## Key results

| Result | Value |
|---|---:|
| Test set | 10 rides, 6,819 windows |
| Accuracy, sensors + optical flow (final model) | 82.1% |
| Macro-F1, final model | 0.691 |
| Accuracy / macro-F1, sensors only | 81.1% / 0.678 |
| Speed-breaker crossings found / false alarms | 80 of 106 / 49 |
| External dataset (different scooter and riders, no retraining) | 72.9% |

Accuracy is measured over 1.5 s windows. Macro-F1 averages all six events equally, so it shows the weaker rare events too. The final model was retrained on the training and validation rides before this one-time test. Full numbers: [final test report](../ml_outputs/07_test/test_report_event_model.txt).

## Notes for reading the results

- **The final classifier** is LightGBM using the sensors plus optical flow. DINOv2 image features and Transformer models were tried and not chosen.
- **YOLO** is used only to find people and vehicles ahead for the riding score. It is not the event classifier.
- **On the Pi**, the live model uses the IMU and GPS only. It needs about 30 s to calibrate, and each event appears about 6.5 s after it happens, because the model looks a few seconds ahead. Video analysis runs after the ride.
- **The riding score** is a rule-based 1–10 score built from our own limits. It has not been validated against expert ratings.

See [ML](../Code/ML/README.md) for implementation details and [Demos](../Demos/README.md) for how to render annotated videos.

## Video presentation

https://drive.google.com/file/d/1_8yfe8Fpu4uP05nhUdO-kW14_gRnd7y3/view?usp=sharing

## Canva presentation
https://canva.link/dxri2zordddttkx

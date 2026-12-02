# Recording data inspection

Generated: 2026-12-02T06:19:34.830001+00:00
Recordings inspected: **28**

## Classification summary

| Classification | Count |
|---|---:|
| USABLE | 27 |
| USABLE-SENSOR-ONLY | 0 |
| NOT USABLE | 1 |

## Per-recording results

| Recording | Classification | IMU rows | GPS valid fixes | Camera PTS frames | Labelled rows | Warnings |
|---|---|---:|---:|---:|---:|---:|
| run_20261003T172454 | USABLE | 18378 | 100.0% | 5186 | 1790 | 0 |
| run_20261003T173043 | NOT USABLE | 36416 | 99.72% | 10351 | 1790 | 1 |
| run_20261004T170013 | USABLE | 23379 | 100.0% | 6631 | 1790 | 0 |
| run_20261004T172847 | USABLE | 47242 | 100.0% | 13280 | 1790 | 0 |
| run_20261004T173822 | USABLE | 20221 | 99.49% | 5881 | 1790 | 0 |
| run_20261016T171847 | USABLE | 22177 | 100.0% | 6188 | 1790 | 1 |
| run_20261016T172550 | USABLE | 34391 | 100.0% | 9640 | 1790 | 1 |
| run_20261016T174017 | USABLE | 23585 | 100.0% | 6582 | 1790 | 1 |
| run_20261016T174457 | USABLE | 34403 | 100.0% | 9633 | 1790 | 1 |
| run_20261016T175118 | USABLE | 35650 | 100.0% | 10040 | 1790 | 1 |
| run_20261018T150500 | USABLE | 21046 | 100.0% | 5894 | 1790 | 1 |
| run_20261018T154542 | USABLE | 49363 | 100.0% | 13863 | 1790 | 1 |
| run_20261018T155402 | USABLE | 51472 | 100.0% | 14459 | 1790 | 1 |
| run_20261018T160306 | USABLE | 47979 | 100.0% | 13474 | 1790 | 1 |
| run_20261018T161137 | USABLE | 43316 | 100.0% | 12177 | 1790 | 1 |
| run_20261018T161940 | USABLE | 45040 | 100.0% | 12791 | 1790 | 1 |
| run_20261018T163617 | USABLE | 50648 | 83.14% | 14276 | 1790 | 1 |
| run_20261018T164655 | USABLE | 26623 | 100.0% | 7440 | 1790 | 1 |
| run_20261018T165110 | USABLE | 25616 | 100.0% | 7229 | 1790 | 1 |
| run_20261018T165607 | USABLE | 31029 | 100.0% | 8700 | 1790 | 1 |
| run_20261018T170104 | USABLE | 32053 | 100.0% | 9044 | 1790 | 1 |
| run_20261018T172449 | USABLE | 50537 | 79.38% | 14221 | 1790 | 1 |
| run_20261018T173551 | USABLE | 78768 | 100.0% | 22243 | 1790 | 1 |
| run_20261018T174914 | USABLE | 29310 | 100.0% | 8220 | 1790 | 1 |
| run_20261018T175356 | USABLE | 29222 | 100.0% | 8187 | 1790 | 1 |
| run_20261116T175101 | USABLE | 36320 | 100.0% | 10455 | 1790 | 1 |
| run_20261116T180118 | USABLE | 69564 | 100.0% | 20089 | 1790 | 1 |
| run_20261116T181551 | USABLE | 32993 | 100.0% | 9535 | 1790 | 1 |

## Warnings and errors

### run_20261003T173043
- WARNING: Camera video/PTS missing or invalid
- ERROR: IMU missing or failed basic quality checks

### run_20261016T171847
- WARNING: Power/thermal throttling flags recorded

### run_20261016T172550
- WARNING: Power/thermal throttling flags recorded

### run_20261016T174017
- WARNING: Power/thermal throttling flags recorded

### run_20261016T174457
- WARNING: Power/thermal throttling flags recorded

### run_20261016T175118
- WARNING: Power/thermal throttling flags recorded

### run_20261018T150500
- WARNING: Power/thermal throttling flags recorded

### run_20261018T154542
- WARNING: Power/thermal throttling flags recorded

### run_20261018T155402
- WARNING: Power/thermal throttling flags recorded

### run_20261018T160306
- WARNING: Power/thermal throttling flags recorded

### run_20261018T161137
- WARNING: Power/thermal throttling flags recorded

### run_20261018T161940
- WARNING: Power/thermal throttling flags recorded

### run_20261018T163617
- WARNING: Power/thermal throttling flags recorded

### run_20261018T164655
- WARNING: Power/thermal throttling flags recorded

### run_20261018T165110
- WARNING: Power/thermal throttling flags recorded

### run_20261018T165607
- WARNING: Power/thermal throttling flags recorded

### run_20261018T170104
- WARNING: Power/thermal throttling flags recorded

### run_20261018T172449
- WARNING: Power/thermal throttling flags recorded

### run_20261018T173551
- WARNING: Power/thermal throttling flags recorded

### run_20261018T174914
- WARNING: Power/thermal throttling flags recorded

### run_20261018T175356
- WARNING: Power/thermal throttling flags recorded

### run_20261116T175101
- WARNING: Power/thermal throttling flags recorded

### run_20261116T180118
- WARNING: Power/thermal throttling flags recorded

### run_20261116T181551
- WARNING: Power/thermal throttling flags recorded

## Interpretation

- `USABLE`: IMU, GPS and camera video/PTS passed the basic checks.
- `USABLE-SENSOR-ONLY`: IMU passed, but GPS and/or camera evidence is incomplete.
- `NOT USABLE`: IMU is absent or failed basic checks.

These are screening labels, not proof that a recording is suitable for model training. Thresholds should be reviewed against the actual dataset and project requirements.

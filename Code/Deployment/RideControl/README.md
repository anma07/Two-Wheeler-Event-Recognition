# Ride Atlas capture worker

Start the bridge from the repository root using the Pi environment that runs the collector and live model. Pair the Pi and set `ATLAS_PI_KEY` as described in the [Pi bridge guide](../../../ride-atlas/pi/README.md).

```bash
python3 ride-atlas/pi/atlas_agent.py
```

| File | Role in Ride Atlas |
|---|---|
| [agent.py](agent.py) | The bridge calls this script with `--worker <ride-uuid>`. It starts the sensor logger with `--live-model`, signals a graceful stop when requested, and writes the final report path or an error to `result.json`. |
| [simulator.py](simulator.py) | When the bridge runs with `--simulate`, the worker launches this script to exercise the same start and stop sequence with a synthetic report. |

By default each ride has a directory under `ride_state/<ride-uuid>/` at the repository root. The bridge reads the worker’s result there and handles the upload to Ride Atlas. For wiring, calibration and model dependencies, see the [root setup guide](../../../setup.md).

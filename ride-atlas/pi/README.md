# Ride Atlas Raspberry Pi bridge

This connects the existing `Code/Deployment/RideControl/agent.py` worker to Ride Atlas. It uses the existing sensor logger and live model; it does not replace them. Use the same Python environment that already runs the collector and live model. Run **only one** collector or control agent on the Pi at a time.

## First connection

1. Make sure the Pi has this repository, working sensors, the tested model environment, and internet access. On the Pi, open a terminal in the repository root.
2. Sign into Ride Atlas, choose **Connect a Pi**, and copy the private device key. Pairing again invalidates the old key; do not share or commit it.
3. On the Pi, activate the Python environment used for your working collector. Then run:

   ```sh
   read -s ATLAS_PI_KEY; export ATLAS_PI_KEY
   ```

   Paste the key into the terminal and press Enter. It will not appear on screen. Then run:

   ```sh
   python3 ride-atlas/pi/atlas_agent.py
   ```

4. Keep the agent running. Ride Atlas should show **Pi online**. Press **Start ride**, wait for recording, and press **Stop ride** when finished. Leave the Pi powered while it finalizes and uploads. The new report appears automatically in the saved-ride selector.

The agent polls every two seconds. The Pi must be online to receive Start or Stop; if the connection drops, the collector continues locally and the agent retries. The default recording limit is one hour; `RIDE_MAX_SECONDS` can override it. An unanswered start request expires after 45 seconds to prevent a delayed surprise start. Data is saved on the Pi under `ride_state/` and the agent retries the report upload after a connection failure.

To test without a Pi or sensors, use the same setup with `python3 ride-atlas/pi/atlas_agent.py --simulate`. Simulation creates a clearly labelled synthetic report, not an ML prediction. For a physical ride, do not use `--simulate`.

The report uploader requires the collector's final `report.final`, `report.md`, `report.json`, `events.csv`, and `event_metrics.csv`. A run with missing or invalid files is marked failed rather than presenting a partial report as complete. If necessary inspect the per-ride `collector.log` and `live_model.log` in `ride_state/`.

The device key is shown once and is account-specific. Anyone with it can act as that Pi and upload reports to that account. If exposed, use **Connect a Pi** again to replace it. Do not expose the Pi's ports or put the key in a URL, shell history, or source control.

## How the bridge fits the pipeline

`atlas_agent.py` adapts the existing RideControl worker to the `pi-control` Edge Function. The browser pairs/starts/stops through its account session; the Pi polls using the paired device key. The bridge launches the existing collector rather than implementing new sensor acquisition or model inference. The configured function endpoint is in `atlas_agent.py`.

The live model defaults to `sensor_model.pkl`, needs approximately 30 s initial calibration, and makes delayed decisions using centred context (approximately 6.5 s lag). After recording, final batch analysis and optional video scene scanning can take additional time. Uploaded reports use the main 1–10 quality score. Raw video is retained locally; this upload flow is not video streaming.

## Prerequisites and troubleshooting

The cloud project needs the matching deployed `pi-control` function and schema; their source files are in `../supabase-functions/`. Source presence does not confirm deployment. The Pi needs the full repository because this script reuses `Code/Deployment/RideControl/agent.py`, plus the working collector/ML environment and matching saved models. See [hardware setup](../../Code/DataCollector/setup.md) and [ML environment](../../Code/ML/README.md#environment).

- Pi stays offline: check outbound connectivity, the configured endpoint, agent logs and whether the key was replaced by a later pairing.
- Recording fails: inspect hardware preflight, calibration, serial ownership and the per-ride collector log.
- Finalising takes time: check `live_model.log`; final camera analysis is post-ride work.
- Report upload fails: keep the agent and local ride folder available for retries; check all required final artifacts.
- A simulation succeeds but hardware fails: simulation checks control and report transport, not sensors or learned predictions.

Run one agent/collector at a time. The separate Flutter/RideControl stack uses different API tokens; do not substitute those tokens for an Atlas device key.

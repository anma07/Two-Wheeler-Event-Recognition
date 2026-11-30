"""Label a ride from IMU + GPS only (no human check) - for scooter rides that have no labels yet.

    venv_ml/bin/python Code/ML/auto_label.py run_20261113T143448 run_20261116T150235
    venv_ml/bin/python Code/ML/auto_label.py run_... --force       # overwrite an existing imu_gps_labelled.csv

Rules (all on sensor time, nothing from the video):
  stop, speed_breaker     common/event_rules.py (the team's rule labeller, thresholds in config.yaml -> events):
                            stop          = GPS speed < 2 km/h for >= 1 s and the IMU is quiet
                            speed_breaker = |vertical acceleration| > 0.35 g with a pitch kick, while moving
  left/right turn, u_turn common/sensor_turns.py (bike-frame gyro; GPS course on vibration rides):
                            45-140 deg heading change within 15 s = turn, >= 140 deg within 25 s = U-turn
  straight                everything else
  Overlaps: speed_breaker > u_turn > turns > stop.

Output
  runs/<run>/imu_gps_labelled.csv   imu_camera_synced_v2.csv + 'labels' (same format as the other rides)
  runs/<run>/labels_draft.csv       the same events on VIDEO time (label,start_time,end_time,note), so the ride
                                    can be checked on video later like the others (then labels_verified.csv)
These are RULE labels: fine for training, but a test ride should be checked by a person first.
"""
from __future__ import annotations

import argparse
import csv
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common.data import load_config, load_ride, video_offset_s  # noqa: E402
from common.event_rules import detect  # noqa: E402
from common.sensor_turns import gps_turns, gyro_turns  # noqa: E402

PRIORITY = ["straight", "stop", "left_turn", "right_turn", "u_turn", "speed_breaker"]


def label_ride(cfg, run: str, force=False) -> str:
    rd = Path(cfg["paths"]["runs_csv"]) / run
    out = rd / "imu_gps_labelled.csv"
    if out.exists() and not force:
        return f"{run}: already has imu_gps_labelled.csv (use --force)"
    df = pd.read_csv(rd / "imu_camera_synced_v2.csv", low_memory=False)
    with open(rd / "imu_camera_synced_v2.csv", newline="") as f:
        rows = list(csv.DictReader(f))
    events = [(e["label"], float(e["start_s"]), float(e["end_s"]), "rules")
              for e in detect(rows, cfg) if e["label"] in ("stop", "speed_breaker")]
    ride = load_ride(cfg, run)
    if ride.vibration:
        turns, src = gps_turns(df[["elapsed_s", "gps_course_deg", "gps_speed_kmh"]]), "gps"
    else:
        turns, src = gyro_turns(ride, cfg["signal"]["fs"]), "gyro"
    events += [(lab, a, b, f"{src} {deg:+.0f} deg") for lab, a, b, deg in turns]

    t = df["elapsed_s"].to_numpy(float)
    labels = np.array(["straight"] * len(df), dtype=object)
    rank = np.zeros(len(df), int)
    for lab, a, b, _ in events:
        m = (t >= a) & (t <= b)
        r = PRIORITY.index(lab)
        upd = m & (r >= rank)
        labels[upd], rank[upd] = lab, r
    df["labels"] = labels
    df.to_csv(out, index=False)

    off = video_offset_s(cfg, run, df)
    if off is not None:
        ev = sorted(events, key=lambda e: e[1])
        rows_out, cur, end = [], 0.0, float(t[-1] - off)
        for lab, a, b, note in ev:
            a, b = a - off, b - off
            if b <= 0:
                continue
            if a - cur >= 0.2:
                rows_out.append(["straight", round(cur, 2), round(a, 2), "gap"])
            rows_out.append([lab, round(max(a, 0), 2), round(b, 2), note])
            cur = max(cur, b)
        if end - cur >= 0.2:
            rows_out.append(["straight", round(cur, 2), round(end, 2), "gap"])
        pd.DataFrame(rows_out, columns=["label", "start_time", "end_time", "note"]).to_csv(rd / "labels_draft.csv",
                                                                                         index=False)
    n = pd.Series([e[0] for e in events]).value_counts().to_dict()
    return f"{run}: {n} (turns from {src}) -> imu_gps_labelled.csv" + (" + labels_draft.csv" if off is not None else "")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("runs", nargs="+")
    ap.add_argument("--force", action="store_true")
    a = ap.parse_args()
    cfg = load_config()
    for r in a.runs:
        print(label_ride(cfg, Path(r.rstrip("/")).name, a.force), flush=True)


if __name__ == "__main__":
    main()

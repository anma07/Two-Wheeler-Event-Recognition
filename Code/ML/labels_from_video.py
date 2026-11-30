"""Step 3 of the labelling pipeline: verified video labels -> per-sample sensor labels.

    venv_ml/bin/python Code/ML/labels_from_video.py                      # every ride with labels_verified.csv
    venv_ml/bin/python Code/ML/labels_from_video.py run_20261018T164655  # only these
    venv_ml/bin/python Code/ML/labels_from_video.py --check-only         # report problems, write nothing

Input   runs/<run>/labels_verified.csv   (made by a person from labels_draft.csv while watching annotated.mp4)
            label,start_time,end_time[,...any other columns]
            label      : stop | left_turn | right_turn | u_turn | speed_breaker
                         (Ananya's names STOP/LEFT/RIGHT/U_TURN/SPEED_BUMP are accepted too)
            start/end  : seconds in the VIDEO (the time shown in annotated.mp4 / events.csv)
            everything that is not listed = straight
        runs/<run>/imu_camera_synced_v2.csv  (sensor rows + camera sync)

Output  runs/<run>/imu_gps_labelled2.csv  = the ride's imu_gps_labelled.csv (or imu_camera_synced_v2.csv if it has
        none) with the 'labels' column replaced, so the ML code reads it exactly like the original labels

Video time -> sensor time: sensor elapsed_s = video time + offset, where the offset is measured per ride
from the camera sync columns (camera_video_time_s).

Checks (printed as WARN; --strict turns them into errors):
  * unknown label, end <= start, event outside the ride
  * overlapping events (the later one in priority order wins: stop < turns < u_turn < speed_breaker)
  * left/right turn whose gyro heading change points the other way, turn < 20 deg, u_turn < 100 deg
  * stop where GPS speed stays above 5 km/h
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common.data import load_config, load_ride, video_offset_s  # noqa: E402

ALIASES = {"STOP": "stop", "LEFT": "left_turn", "RIGHT": "right_turn", "U_TURN": "u_turn",
           "SPEED_BUMP": "speed_breaker", "STRAIGHT": "straight",
           "left": "left_turn", "right": "right_turn", "uturn": "u_turn", "bump": "speed_breaker",
           "speed_bump": "speed_breaker"}
PRIORITY = ["straight", "stop", "left_turn", "right_turn", "u_turn", "speed_breaker"]   # later wins on overlap


def convert(cfg, run: str, check_only=False) -> tuple[int, list[str]]:
    rd = Path(cfg["paths"]["runs_csv"]) / run
    warn: list[str] = []
    ev = pd.read_csv(rd / "labels_verified.csv")
    ev.columns = [c.strip().lower() for c in ev.columns]
    for c in ("label", "start_time", "end_time"):
        if c not in ev:
            return 1, [f"labels_verified.csv has no '{c}' column"]
    ev["label"] = ev["label"].astype(str).str.strip().map(lambda x: ALIASES.get(x, ALIASES.get(x.upper(), x.lower())))
    bad = ev[~ev["label"].isin(PRIORITY)]
    if len(bad):
        return 1, [f"unknown label(s): {sorted(set(bad['label']))} - allowed: {PRIORITY[1:]}"]
    ev = ev[ev["label"] != "straight"].copy()
    ev["start_time"] = pd.to_numeric(ev["start_time"], errors="coerce")
    ev["end_time"] = pd.to_numeric(ev["end_time"], errors="coerce")
    if ev[["start_time", "end_time"]].isna().any().any():
        return 1, ["a start_time/end_time is empty or not a number"]

    base = rd / "imu_gps_labelled.csv" if (rd / "imu_gps_labelled.csv").exists() else rd / "imu_camera_synced_v2.csv"
    df = pd.read_csv(base, low_memory=False)
    off = video_offset_s(cfg, run, df)
    if off is None:
        return 1, ["no camera sync in this ride - cannot map video time to sensor time"]
    t = df["elapsed_s"].to_numpy(float)
    ride = load_ride(cfg, run)                    # bike-frame yaw rate (+ = left) and speed, for the checks
    yaw = np.interp(t, ride.t, ride.X[:, 5])
    spd = np.interp(t, ride.t, ride.X[:, 6])
    labels = np.array(["straight"] * len(df), dtype=object)
    rank = np.zeros(len(df), int)

    ev = ev.sort_values("start_time")
    prev_end, prev_lab = -1e9, None
    for _, e in ev.iterrows():
        a, b, lab = e.start_time + off, e.end_time + off, e.label
        tag = f"{lab} {e.start_time:.1f}-{e.end_time:.1f}s (video)"
        if b <= a:
            warn.append(f"{tag}: end is not after start"); continue
        if b < t[0] or a > t[-1]:
            warn.append(f"{tag}: outside the ride ({t[0] - off:.0f}-{t[-1] - off:.0f}s video)"); continue
        if a < prev_end and "speed_breaker" not in (lab, prev_lab):     # a bump inside a turn/stop is normal
            warn.append(f"{tag}: overlaps the previous {prev_lab} event")
        m = (t >= a) & (t <= b)
        r = PRIORITY.index(lab)
        upd = m & (r >= rank)
        labels[upd], rank[upd] = lab, r
        prev_end, prev_lab = max(prev_end, b), lab
        if m.sum() > 1:
            turn = float(np.trapezoid(yaw[m], t[m]))          # + = left
            if lab == "left_turn" and turn < -10 or lab == "right_turn" and turn > 10:
                warn.append(f"{tag}: gyro says the scooter turned {'right' if turn < 0 else 'left'} ({turn:+.0f} deg)")
            elif lab in ("left_turn", "right_turn") and abs(turn) < 20:
                warn.append(f"{tag}: gyro heading change only {turn:+.0f} deg")
            elif lab == "u_turn" and abs(turn) < 100:
                warn.append(f"{tag}: gyro heading change only {turn:+.0f} deg for a U-turn")
            if lab == "stop" and spd[m].min() > 5:
                warn.append(f"{tag}: GPS speed never below 5 km/h ({spd[m].min():.0f} km/h)")

    if not check_only:
        df["labels"] = labels
        df.to_csv(rd / "imu_gps_labelled2.csv", index=False)
    counts = pd.Series(labels).value_counts().to_dict()
    n_ev = ev["label"].value_counts().to_dict()
    print(f"{run}: offset {off:.3f}s, events {n_ev}, samples {counts.get('straight', 0)} straight"
          + ("" if check_only else " -> imu_gps_labelled2.csv"))
    return 0, warn


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("runs", nargs="*")
    ap.add_argument("--check-only", action="store_true")
    ap.add_argument("--strict", action="store_true", help="do not write a ride that has warnings")
    a = ap.parse_args()
    cfg = load_config()
    root = Path(cfg["paths"]["runs_csv"])
    runs = a.runs or sorted(p.parent.name for p in root.glob("*/labels_verified.csv"))
    if not runs:
        print("no runs/<run>/labels_verified.csv found yet")
    failed = 0
    for r in runs:
        if not (root / r / "labels_verified.csv").exists():
            print(f"{r}: no labels_verified.csv"); failed += 1; continue
        if a.strict:
            code, warn = convert(cfg, r, check_only=True)
            if code or warn:
                print(f"{r}: NOT written (--strict)")
                for w in warn:
                    print(f"   ERROR {w}" if code else f"   WARN  {w}")
                failed += 1
                continue
        code, warn = convert(cfg, r, a.check_only)
        for w in warn:
            print(f"   {'ERROR' if code else 'WARN '} {w}")
        failed += code
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()

"""Step 1 of the labelling pipeline: run Ananya's video event detection (Code/main.py) on every ride.

    venv_ml/bin/python Code/ML/video_prelabel.py                     # all rides that have a video
    venv_ml/bin/python Code/ML/video_prelabel.py run_20261018T164655  # only these
    venv_ml/bin/python Code/ML/video_prelabel.py --jobs 3 --force     # 3 at a time, redo finished rides
    venv_ml/bin/python Code/ML/video_prelabel.py --drafts-only        # only rebuild labels_draft.csv

For each ride it runs
    Code/main.py --video <video folder>/camera.h264 --pts <video folder>/camera.pts --render-video
                 --output-dir runs/<run>/video_labels
(--pts = true frame times, so the event times do not drift because of dropped frames.)

Output per ride
    runs/<run>/video_labels/events.csv, events.json, objects.csv, ride_quality.csv   <- raw detector output, never edit
    runs/<run>/labels_draft.csv          <- draft events to check, in our class names:
                                              stop, speed_breaker          from Ananya's video detectors
                                              left_turn, right_turn, u_turn from the IMU gyro (GPS heading on
                                                                            vibration rides), see common/sensor_turns.py
                                              straight                      every gap between those events
                                            COPY this to labels_verified.csv and correct it while watching verify.mp4.
    runs/<run>/annotated.mp4             <- video with event banners (*.mp4 is in .gitignore)
    runs/<run>/video_labels/prelabel.log <- main.py console output
The video is read from runs/<run>/camera.h264, or from the configured video folder if it is not there.

main.py also overwrites Code/events.csv, Code/events.json, Code/ride_quality.csv (tracked files); this script
puts the original versions back when it finishes.
"""
from __future__ import annotations

import argparse
import csv
import shutil
import subprocess
import sys
import tempfile
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pandas as pd  # noqa: E402

from common.data import load_config, load_ride, video_dir  # noqa: E402
from common.sensor_turns import gps_turns, gyro_turns  # noqa: E402

REPO = Path(__file__).resolve().parents[2]
CODE = REPO / "Code"
PY = REPO / "venv_ml" / "bin" / "python"
ROOT_FILES = ["events.csv", "events.json", "ride_quality.csv"]     # main.py also writes these in Code/
MAP = {"STOP": "stop", "LEFT": "left_turn", "RIGHT": "right_turn", "U_TURN": "u_turn",
       "SPEED_BUMP": "speed_breaker", "STRAIGHT": "straight"}
FROM_VIDEO = {"stop", "speed_breaker"}          # turns come from the sensors instead (camera sees ~1/3 of the angle)


def find_vdir(cfg, run: str) -> Path:
    """Folder with camera.h264: the repo run folder if the video was copied there, else the configured video folder."""
    for d in (Path(cfg["paths"]["runs_csv"]) / run, video_dir(cfg, run), Path(cfg["paths"]["runs_video"]) / run):
        if (d / "camera.h264").exists():
            return d
    return Path(cfg["paths"]["runs_csv"]) / run


def all_runs(cfg) -> list[str]:
    return sorted(p.name for p in Path(cfg["paths"]["runs_csv"]).iterdir()
                  if p.is_dir() and p.name.startswith("run_") and (find_vdir(cfg, p.name) / "camera.h264").exists())


def sensor_turn_events(cfg, run: str) -> tuple[list[list], str]:
    """Turns on VIDEO time from the gyro (or GPS course on vibration rides)."""
    ride = load_ride(cfg, run)
    off = ride.video_offset
    if off is None:
        return [], "no camera sync - turns not added"
    if ride.vibration:
        rd = Path(cfg["paths"]["runs_csv"]) / run
        raw = pd.read_csv(rd / "imu_camera_synced_v2.csv", usecols=["elapsed_s", "gps_course_deg", "gps_speed_kmh"],
                          low_memory=False)
        evs, src = gps_turns(raw), "gps"
    else:
        evs, src = gyro_turns(ride, cfg["signal"]["fs"]), "gyro"
    rows = [[lab, round(a - off, 2), round(b - off, 2), "", f"{src} {deg:+.0f} deg"]
            for lab, a, b, deg in evs if b - off > 0]
    return rows, f"{len(rows)} turns from {src}"


def video_end_s(cfg, run: str) -> float | None:
    p = find_vdir(cfg, run) / "camera.pts"
    if not p.exists():
        return None
    vals = [float(x) for x in p.read_text().split("\n")[1:] if x.strip()]
    if not vals or any(b < a for a, b in zip(vals, vals[1:])):
        return None                                  # corrupt timing file
    return vals[-1] / 1000.0


def add_straight(rows: list[list], end: float | None, min_s: float = 0.2) -> list[list]:
    """Fill every gap between events (and before the first / after the last) with a 'straight' row."""
    out, covered = [], 0.0
    for r in rows:
        a, b = float(r[1]), float(r[2])
        if a - covered >= min_s:
            out.append(["straight", round(covered, 2), round(a, 2), "", "gap"])
        out.append(r)
        covered = max(covered, b)
    if end is not None and end - covered >= min_s:
        out.append(["straight", round(covered, 2), round(end, 2), "", "gap"])
    return out


def write_draft(cfg, run: str) -> str:
    rd = Path(cfg["paths"]["runs_csv"]) / run
    rows = []
    for r in csv.DictReader(open(rd / "video_labels" / "events.csv")):
        lab = MAP.get(r["label"], r["label"].lower())
        if lab in FROM_VIDEO:
            rows.append([lab, float(r["start_time"]), float(r["end_time"]), r["confidence"], "video"])
    n_vid = len(rows)
    turns, msg = sensor_turn_events(cfg, run)
    rows += turns
    rows.sort(key=lambda x: float(x[1]))
    rows = add_straight(rows, video_end_s(cfg, run))
    with open(rd / "labels_draft.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["label", "start_time", "end_time", "detector_confidence", "note"])
        w.writerows(rows)
    return f"{n_vid} stops/bumps from video, {msg}"


def process(cfg, run: str, force: bool) -> str:
    rd = Path(cfg["paths"]["runs_csv"]) / run
    vd = find_vdir(cfg, run)
    out = rd / "video_labels"
    if (out / "events.csv").exists() and (rd / "annotated.mp4").exists() and not force:
        return f"{run}: video already done (use --force to redo); draft: {write_draft(cfg, run)}"
    if not (vd / "camera.pts").exists():
        return f"{run}: SKIPPED - no camera.pts"
    t0 = time.time()
    with tempfile.TemporaryDirectory() as tmp:
        cmd = [str(PY), "main.py", "--video", str(vd / "camera.h264"), "--pts", str(vd / "camera.pts"),
               "--output-dir", tmp, "--render-video"]
        out.mkdir(exist_ok=True)
        with open(out / "prelabel.log", "w") as log:
            res = subprocess.run(cmd, cwd=CODE, stdout=log, stderr=subprocess.STDOUT)
        if res.returncode != 0:
            return f"{run}: FAILED (see {out / 'prelabel.log'})"
        for f in ("events.csv", "events.json", "objects.csv", "ride_quality.csv"):
            if (Path(tmp) / f).exists():
                shutil.copyfile(Path(tmp) / f, out / f)
        shutil.move(str(Path(tmp) / "annotated.mp4"), rd / "annotated.mp4")
    msg = write_draft(cfg, run)
    return f"{run}: done in {(time.time() - t0) / 60:.1f} min; draft: {msg}"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("runs", nargs="*")
    ap.add_argument("--jobs", type=int, default=1)
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--drafts-only", action="store_true", help="only rebuild labels_draft.csv from existing outputs")
    a = ap.parse_args()
    cfg = load_config()
    runs = a.runs or all_runs(cfg)
    if a.drafts_only:
        for r in runs:
            if (Path(cfg["paths"]["runs_csv"]) / r / "video_labels" / "events.csv").exists():
                print(f"{r}: {write_draft(cfg, r)}", flush=True)
            else:
                print(f"{r}: no video_labels/events.csv yet - run without --drafts-only first")
        return
    backup = Path(tempfile.mkdtemp(prefix="code_root_backup_"))
    for f in ROOT_FILES:
        if (CODE / f).exists():
            shutil.copy2(CODE / f, backup / f)
    try:
        with ThreadPoolExecutor(a.jobs) as ex:
            for msg in ex.map(lambda r: process(cfg, r, a.force), runs):
                print(msg, flush=True)
    finally:
        for f in ROOT_FILES:
            if (backup / f).exists():
                shutil.copy2(backup / f, CODE / f)
        shutil.rmtree(backup, ignore_errors=True)


if __name__ == "__main__":
    main()

"""Make verify.mp4 for checking labels in VLC (or any player).

    venv_ml/bin/python Code/ML/make_verify_video.py                 # all rides with annotated.mp4
    venv_ml/bin/python Code/ML/make_verify_video.py run_20261003T172454 --jobs 3

Why: annotated.mp4 (from Code/main.py) stores the frames back to back at 30 fps, but the camera dropped
frames, so the player's clock runs behind the real time (a few seconds to 10+ s on long rides) and does
not match the times in events.csv / labels_draft.csv.

verify.mp4 fixes that:
  * frames are placed at their TRUE time (camera.pts); a dropped frame is filled by repeating the previous one
    -> the VLC time bar == the times in the CSVs
  * a big clock in the bottom-left corner: seconds (as in the CSV) and m:ss
  * the draft events from labels_draft.csv (incl. gyro turns, if added) shown as a bar under the clock

Output: runs/<run>/verify.mp4   (annotated.mp4 is not changed; *.mp4 is in .gitignore)
"""
from __future__ import annotations

import argparse
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import cv2
import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common.data import load_config, read_pts, video_dir  # noqa: E402

FPS = 30.0
COLORS = {"stop": (0, 0, 255), "speed_breaker": (0, 215, 255), "u_turn": (255, 0, 128),
          "left_turn": (255, 165, 0), "right_turn": (255, 165, 0)}


def vdir(cfg, run):
    """Repo run folder (annotated.mp4 + camera.pts live there); falls back to the configured video folder."""
    for d in (Path(cfg["paths"]["runs_csv"]) / run, video_dir(cfg, run), Path(cfg["paths"]["runs_video"]) / run):
        if (d / "annotated.mp4").exists():
            return d
    return Path(cfg["paths"]["runs_csv"]) / run


def make(cfg, run: str) -> str:
    vd = vdir(cfg, run)
    src = vd / "annotated.mp4"
    if not src.exists():
        return f"{run}: no annotated.mp4"
    pts = read_pts(vd / "camera.pts")
    draft = Path(cfg["paths"]["runs_csv"]) / run / "labels_draft.csv"
    ev = pd.read_csv(draft) if draft.exists() else pd.DataFrame(columns=["label", "start_time", "end_time"])
    cap = cv2.VideoCapture(str(src))
    n_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    if len(pts) > 2 * n_frames or np.any(np.diff(pts) < 0):
        cap.release()
        return f"{run}: SKIPPED - camera.pts is corrupt ({len(pts)} times for {n_frames} frames)"
    w, h =int(cap.get(cv2.CAP_PROP_FRAME_WIDTH)), int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    out = cv2.VideoWriter(str(vd / "verify.mp4"), cv2.VideoWriter_fourcc(*"mp4v"), FPS, (w, h))
    n_out = int(np.floor(pts[-1] * FPS)) + 1
    i, frame, ok = -1, None, True
    for n in range(n_out):
        t = n / FPS
        while ok and i + 1 < len(pts) and pts[i + 1] <= t + 1e-6:     # newest input frame not after t
            ok, f = cap.read()
            if ok:
                frame, i = f, i + 1
        if frame is None:
            continue
        img = frame.copy()
        # clock
        txt = f"{t:6.1f} s   {int(t // 60)}:{t % 60:04.1f}"
        cv2.rectangle(img, (0, h - 60), (430, h), (0, 0, 0), -1)
        cv2.putText(img, txt, (12, h - 18), cv2.FONT_HERSHEY_SIMPLEX, 1.2, (255, 255, 255), 3)
        # active draft events
        act = ev[(ev["start_time"] <= t) & (ev["end_time"] >= t)]
        if len(act):
            lab = " + ".join(f"{r.label} {r.start_time:.1f}-{r.end_time:.1f}" for r in act.itertuples())
            col = COLORS.get(act.iloc[0]["label"], (255, 255, 255))
            (tw, _), _ = cv2.getTextSize(lab, cv2.FONT_HERSHEY_SIMPLEX, 0.8, 2)
            cv2.rectangle(img, (0, h - 105), (tw + 24, h - 62), (0, 0, 0), -1)
            cv2.putText(img, lab, (12, h - 74), cv2.FONT_HERSHEY_SIMPLEX, 0.8, col, 2)
        out.write(img)
    cap.release()
    out.release()
    return f"{run}: verify.mp4 written ({n_out / FPS / 60:.1f} min, {n_out - len(pts)} dropped frames filled)"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("runs", nargs="*")
    ap.add_argument("--jobs", type=int, default=1)
    a = ap.parse_args()
    cfg = load_config()
    root = Path(cfg["paths"]["runs_csv"])
    runs = a.runs or sorted(p.name for p in root.iterdir() if (vdir(cfg, p.name) / "annotated.mp4").exists())
    with ThreadPoolExecutor(a.jobs) as ex:
        for msg in ex.map(lambda r: make(cfg, r), runs):
            print(msg, flush=True)


if __name__ == "__main__":
    main()

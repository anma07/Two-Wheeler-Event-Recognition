"""Split one long ride into two rides, video and labels included.

    venv_ml/bin/python Code/ML/split_ride.py run_20261018T173551 [--at SECONDS] [--dry-run]

How the cut is chosen
  * The cut is made at a video KEYFRAME (the Pi camera writes one every 60 frames = 2 s, with the
    stream headers repeated), so the .h264 is cut byte-exactly with no re-encoding and both halves play.
  * Default cut: the keyframe closest to the middle of the ride that lies inside a 'straight' stretch
    with >= MARGIN_S of straight on both sides, so no labelled event is cut in half. The stretches come from
    labels_verified.csv (the hand-checked labels) if the ride has one, else from imu_gps_labelled.csv.

What is written
  * Part A = everything before the cut frame, times unchanged.
  * Part B = the cut frame onwards. Its clocks are shifted so it looks like a fresh ride:
      elapsed_s / elapsed_ns   -= D        (D = sensor time between frame 0 and the cut frame)
      video time / pts         -= pts[k]   (the cut frame becomes frame 0)
      frame indices            -= k
    D is chosen so the camera-to-sensor offset of part B is the same as the original ride's.
    Absolute clocks (*_mono_ns, utc, sensor timestamps) are left untouched (they are real times).
  * Names: part A keeps the ride's name (it starts at the same time); part B is named after its own start
    time, e.g. run_20261018T174914 cut 282 s in -> run_20261018T174914 + run_20261018T175356.
  * labels_verified.csv and labels_draft.csv (video time) are split too; part B's times are shifted.
  * The original folder is MOVED (not deleted) to runs_unsplit/ next to runs/, so the pipeline does not see
    the same data twice. Helper outputs (video_labels/, annotated.mp4, verify.mp4) stay with the original.
"""
from __future__ import annotations

import argparse
import json
import re
import shutil
import sys
from datetime import datetime, timedelta
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common.data import load_config, video_dir  # noqa: E402

MARGIN_S = 4.0
COPY_AS_IS = ["status.json", "camera.stderr.log"]


# ------------------------------------------------------------------ h264
def h264_frames(path: Path):
    """-> (byte offset where each IDR access unit starts incl. its SPS/PPS, frame index of each IDR, n_frames)."""
    data = path.read_bytes()
    starts = [m.start() for m in re.finditer(b"\x00\x00\x01", data)]
    frame = 0
    pending_hdr = None          # offset of the first SPS/PPS before the next slice
    idr = []
    for s in starts:
        t = data[s + 3] & 0x1F
        off = s - 1 if s > 0 and data[s - 1] == 0 else s        # include the 4th zero of 00 00 00 01
        if t in (7, 8, 9, 6):                                   # SPS, PPS, AUD, SEI precede a frame
            if pending_hdr is None:
                pending_hdr = off
            continue
        if t in (1, 5):
            first_mb_zero = data[s + 4] & 0x80                  # ue(v)==0 -> first slice of a picture
            if first_mb_zero:
                if t == 5:
                    idr.append((frame, pending_hdr if pending_hdr is not None else off))
                frame += 1
            pending_hdr = None
    return data, idr, frame


# ------------------------------------------------------------------ choose cut
def choose_cut(lab: pd.DataFrame, sync: pd.DataFrame, idr_frames: list[int], at: float | None,
               verified: pd.DataFrame | None = None):
    t = lab["elapsed_s"].to_numpy(float)
    if verified is not None:                 # hand-checked events (video time) -> straight gaps on sensor time
        off = float(np.median(sync["elapsed_s"] - sync["video_time_s"]))
        ev = verified[verified["label"] != "straight"].sort_values("start_time")
        gaps, cur = [], t[0]
        for a, b in zip(ev["start_time"] + off, ev["end_time"] + off):
            if a > cur:
                gaps.append((cur, a))
            cur = max(cur, b)
        gaps.append((cur, t[-1]))
        straights = [(a, b) for a, b in gaps if b - a >= 2 * MARGIN_S]
    else:
        labels = lab["labels"].astype(str).to_numpy()
        change = np.flatnonzero(labels[1:] != labels[:-1]) + 1
        segs = [(labels[s], t[s], t[e - 1]) for s, e in zip(np.r_[0, change], np.r_[change, len(labels)])]
        straights = [(a, b) for l, a, b in segs if l == "straight" and b - a >= 2 * MARGIN_S]
    fr = sync.set_index("frame_index")
    target = at if at is not None else (t[0] + t[-1]) / 2
    best = None
    for k in idr_frames:
        if k == 0 or k not in fr.index:
            continue
        te = float(fr.at[k, "elapsed_s"])
        ok = any(a + MARGIN_S <= te <= b - MARGIN_S for a, b in straights)
        if not ok:
            continue
        d = abs(te - target)
        if best is None or d < best[0]:
            best = (d, k, te)
    if best is None:
        raise SystemExit("no keyframe inside a long straight segment found")
    return best[1], best[2]


# ------------------------------------------------------------------ writers
def split_rows(df, col, thr):
    return df[df[col] < thr].copy(), df[df[col] >= thr].copy()


def fix_frame_cols(df, k, P_s, part):
    """IMU rows: drop camera links that point into the other half, shift part B."""
    if "camera_frame_idx" not in df:
        return df
    idx = pd.to_numeric(df["camera_frame_idx"], errors="coerce")
    other = (idx >= k) if part == "a" else ((idx < k) & (idx != -1))
    df.loc[other, "camera_frame_idx"] = -1
    for c in ("camera_video_time_s", "camera_frame_offset_ms"):
        if c in df:
            df.loc[other, c] = np.nan
    if part == "b":
        m = df["camera_frame_idx"] != -1
        df.loc[m, "camera_frame_idx"] = df.loc[m, "camera_frame_idx"].astype(int) - k
        df["camera_video_time_s"] = (pd.to_numeric(df["camera_video_time_s"], errors="coerce") - P_s).round(6)
    return df


def write_csv(df, path):
    df.to_csv(path, index=False)


def split_events(df: pd.DataFrame, cut_s: float):
    """Event table on video time -> (part A, part B with times shifted); rows crossing the cut are clipped."""
    A = df[df["start_time"] < cut_s].copy()
    A["end_time"] = A["end_time"].clip(upper=cut_s)
    B = df[df["end_time"] > cut_s].copy()
    B["start_time"] = (B["start_time"].clip(lower=cut_s) - cut_s).round(2)
    B["end_time"] = (B["end_time"] - cut_s).round(2)
    return A[A.end_time > A.start_time], B[B.end_time > B.start_time]


def name_plus(run: str, seconds: float) -> str:
    t = datetime.strptime(run[4:19], "%Y%m%dT%H%M%S") + timedelta(seconds=round(seconds))
    return "run_" + t.strftime("%Y%m%dT%H%M%S") + run[19:]


def split_run(cfg, run, at=None, dry=False):
    csv_dir = Path(cfg["paths"]["runs_csv"]) / run
    single = (csv_dir / "camera.h264").exists()          # video kept in the run folder itself
    vid_dir = csv_dir if single else video_dir(cfg, run)
    h264 = vid_dir / "camera.h264"
    lab = pd.read_csv(csv_dir / "imu_gps_labelled.csv", low_memory=False)
    verified = pd.read_csv(csv_dir / "labels_verified.csv") if (csv_dir / "labels_verified.csv").exists() else None
    draft = pd.read_csv(csv_dir / "labels_draft.csv") if (csv_dir / "labels_draft.csv").exists() else None
    sync = pd.read_csv(csv_dir / "synchronized_dataset_v2.csv", low_memory=False)
    pts = np.array([float(x) for x in (csv_dir / "camera.pts").read_text().split("\n")[1:] if x.strip()])

    print(f"[{run}] scanning video ...", flush=True)
    data, idr, n_frames = h264_frames(h264)
    assert n_frames == len(pts) == len(sync), (n_frames, len(pts), len(sync))
    idr_off = dict(idr)
    k, te = choose_cut(lab, sync, [f for f, _ in idr], at, verified)
    fk = sync.set_index("frame_index").loc[k]
    T_mono = int(fk["frame_mono_ns"])
    T_sensor = int(fk["sensor_timestamp_ns"])
    P_ms = float(pts[k])
    D = float(fk["elapsed_s"] - sync["elapsed_s"].iloc[0])      # keeps camera->sensor offset unchanged
    dur = lab["elapsed_s"].iloc[-1] - lab["elapsed_s"].iloc[0]
    info = dict(run=run, cut_frame=int(k), cut_video_time_s=round(P_ms / 1000, 3),
                cut_ride_time_s=round(te, 3), cut_utc=str(lab.loc[(lab.elapsed_s - te).abs().idxmin(), "utc_time"]),
                part_b_time_shift_s=round(D, 6), h264_byte_offset=int(idr_off[k]),
                ride_duration_s=round(float(dur), 1), part_a=run, part_b=name_plus(run, D),
                cut_by="labels_verified.csv" if verified is not None else "imu_gps_labelled.csv")
    print(json.dumps(info, indent=2))
    if dry:
        return info

    runs_root = csv_dir.parent
    if (runs_root / info["part_b"]).exists():
        raise SystemExit(f"{runs_root / info['part_b']} already exists - not overwriting")
    # move the original out of the way first (part A takes its name); kept, not deleted
    unsplit = runs_root.parent / (runs_root.name + "_unsplit") / run
    if unsplit.exists():
        raise SystemExit(f"{unsplit} already exists - not overwriting")
    unsplit.parent.mkdir(exist_ok=True)
    shutil.move(str(csv_dir), str(unsplit))
    print(f"  moved original {csv_dir} -> {unsplit}")
    csv_dir = unsplit
    if single:
        vid_dir = unsplit
    out_roots = {}
    for part, name in (("a", info["part_a"]), ("b", info["part_b"])):
        cd = runs_root / name
        vd = cd if single else vid_dir.parent / name
        cd.mkdir()
        vd.mkdir(exist_ok=True)
        out_roots[part] = (cd, vd)

    shift_ns = int(round(D * 1e9))
    P_s = P_ms / 1000.0

    def both(fname, writer):
        """writer(part) -> content written to csv dir and video dir."""
        for part, (cd, vd) in out_roots.items():
            writer(part, cd / fname)
            if vd != cd and ((vid_dir / fname).exists() or fname == "camera.pts"):
                shutil.copyfile(cd / fname, vd / fname)

    # IMU-row CSVs (sensor-time split)
    for fname in ("imu_gps_labelled.csv", "imu_camera_synced_v2.csv"):
        df = pd.read_csv(csv_dir / fname, low_memory=False)
        A, B = split_rows(df, "sample_mono_ns", T_mono)
        A = fix_frame_cols(A, k, P_s, "a")
        B = fix_frame_cols(B, k, P_s, "b")
        B["elapsed_s"] = (B["elapsed_s"] - D).round(6)
        parts = dict(a=A, b=B)
        both(fname, lambda p, path: write_csv(parts[p], path))

    df = pd.read_csv(csv_dir / "imu.csv", low_memory=False)
    A, B = split_rows(df, "sample_mono_ns", T_mono)
    B["elapsed_ns"] = B["elapsed_ns"] - shift_ns
    parts = dict(a=A, b=B)
    both("imu.csv", lambda p, path: write_csv(parts[p], path))

    df = pd.read_csv(csv_dir / "gps.csv", low_memory=False, dtype={"nmea_time_utc": str, "nmea_date": str})
    A, B = split_rows(df, "arrival_mono_ns", T_mono)
    B["elapsed_ns"] = B["elapsed_ns"] - shift_ns
    parts = dict(a=A, b=B)
    both("gps.csv", lambda p, path: write_csv(parts[p], path))

    df = pd.read_csv(csv_dir / "health.csv", low_memory=False)
    A, B = split_rows(df, "mono_ns", T_mono)
    B["elapsed_ns"] = pd.to_numeric(B["elapsed_ns"], errors="coerce").sub(shift_ns).astype("Int64")
    parts = dict(a=A, b=B)
    both("health.csv", lambda p, path: write_csv(parts[p], path))

    # per-frame CSV
    A, B = split_rows(sync, "frame_index", k)
    B["frame_index"] -= k
    B["frame_pts_ms"] = (B["frame_pts_ms"] - P_ms).round(3)
    B["video_time_s"] = (B["video_time_s"] - P_s).round(3)
    B["elapsed_s"] = (B["elapsed_s"] - D).round(6)
    parts = dict(a=A, b=B)
    both("synchronized_dataset_v2.csv", lambda p, path: write_csv(parts[p], path))

    # camera.pts
    hdr = (csv_dir / "camera.pts").read_text().split("\n")[0]
    pparts = dict(a=pts[:k], b=pts[k:] - P_ms)
    both("camera.pts", lambda p, path: path.write_text(hdr + "\n" + "".join(f"{v:.3f}\n" for v in pparts[p])))

    # camera_metadata.txt (one block per frame, blank-line separated)
    blocks = [b for b in (csv_dir / "camera_metadata.txt").read_text().split("\n\n") if b.strip()]
    assert len(blocks) == len(pts), (len(blocks), len(pts))
    st = [int(re.search(r"SensorTimestamp=(\d+)", b).group(1)) for b in blocks]
    assert st[k] == T_sensor
    mparts = dict(a=blocks[:k], b=blocks[k:])
    both("camera_metadata.txt", lambda p, path: path.write_text("\n\n".join(mparts[p]) + "\n\n"))

    # json
    man = json.loads((csv_dir / "manifest.json").read_text())
    rep = json.loads((csv_dir / "sync_report_v2.json").read_text())
    for part in ("a", "b"):
        m, r = json.loads(json.dumps(man)), json.loads(json.dumps(rep))
        note = dict(info, part=part,
                    note="Made by Code/ML/split_ride.py. Part b clocks shifted: elapsed -= part_b_time_shift_s, "
                         "video time -= cut_video_time_s, frame index -= cut_frame. Absolute clocks unchanged.")
        if part == "b":
            m["origin_mono_ns"] = int(m["origin_mono_ns"]) + shift_ns
            o = datetime.fromisoformat(m["origin_utc"])
            m["origin_utc"] = (o + timedelta(seconds=D)).isoformat()
            r["camera_timing"]["frame0_mono_ns"] = T_mono
            r["camera_timing"]["frame0_sensor_timestamp_ns"] = T_sensor
            r["sync_cue_video_time_s"] = None
            m.pop("sync_cue_mono_ns", None)
        m["split_from"] = note
        r["split_from"] = note
        r["camera"]["frames"] = int(k if part == "a" else len(pts) - k)
        cd, vd = out_roots[part]
        for fn, obj in (("manifest.json", m), ("sync_report_v2.json", r)):
            (cd / fn).write_text(json.dumps(obj, indent=2) + "\n")
            if vd != cd:
                shutil.copyfile(cd / fn, vd / fn)
    for fn in COPY_AS_IS:
        for part, (cd, vd) in out_roots.items():
            if (csv_dir / fn).exists():
                shutil.copyfile(csv_dir / fn, cd / fn)
                if vd != cd:
                    shutil.copyfile(csv_dir / fn, vd / fn)
    # labels on video time
    for fn, tab in (("labels_verified.csv", verified), ("labels_draft.csv", draft)):
        if tab is not None:
            A, B = split_events(tab, P_s)
            A.to_csv(out_roots["a"][0] / fn, index=False)
            B.to_csv(out_roots["b"][0] / fn, index=False)

    # video: cut at the keyframe's headers
    off = idr_off[k]
    (out_roots["a"][1] / "camera.h264").write_bytes(data[:off])
    (out_roots["b"][1] / "camera.h264").write_bytes(data[off:])
    del data

    if not single:                                  # separate video folder: move its original too
        dst = vid_dir.parent.parent / (vid_dir.parent.name + "_unsplit") / vid_dir.name
        dst.parent.mkdir(exist_ok=True)
        shutil.move(str(vid_dir), str(dst))
        print(f"  moved original {vid_dir} -> {dst}")
    print(f"[{run}] done -> {info['part_a']}, {info['part_b']}")
    return info


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("runs", nargs="+")
    ap.add_argument("--at", type=float, help="preferred cut time (ride seconds); default = middle")
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()
    cfg = load_config()
    for r in a.runs:
        split_run(cfg, r, a.at, a.dry_run)


if __name__ == "__main__":
    main()

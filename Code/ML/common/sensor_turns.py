"""Find left turns, right turns and U-turns from the IMU gyro (or GPS heading on vibration rides).

Used to pre-fill turn events in labels_draft.csv (a person still checks every event on the video).

Angles are REAL heading changes of the scooter:
    45 deg <= |change| < 140 deg  and  <= 15 s  -> left_turn / right_turn
    |change| >= 140 deg           and  <= 25 s  -> u_turn
    (same limits as config.yaml events.turn / events.uturn)

Gyro: yaw rate in the bike frame (common.data.load_ride, + = left), smoothed 0.5 s, slow bias removed.
      A turn = yaw rate >= 8 deg/s (same direction), extended while >= 3 deg/s; pieces < 1.5 s apart joined.
      The angle is integrated over the turn, extended up to 1 s each side while turning the same way.
GPS : on vibration rides the gyro is unusable (mount shakes, readings of 1000+ deg in a turn), so the 1 Hz GPS
      course (only while moving >= 3 km/h) gives the heading change instead, same rules (course rate >= 8 deg/s).
"""
from __future__ import annotations

import numpy as np
import pandas as pd

TURN_DEG = (45.0, 140.0)
MAX_TURN_S, MAX_UTURN_S = 15.0, 25.0
ON_DPS, OFF_DPS, JOIN_S, PAD_S = 8.0, 3.0, 1.5, 1.0
BIAS_WIN_S = 61          # slow gyro drift removed with a 61 s running median


def _segments(t, rate, on=ON_DPS, off=OFF_DPS, join=JOIN_S, with_parts=False):
    act, sgn = np.abs(rate) >= on, np.sign(rate)
    segs, i, n = [], 0, len(rate)
    while i < n:
        if not act[i]:
            i += 1
            continue
        s, j, a = sgn[i], i, i
        while j < n and sgn[j] == s and abs(rate[j]) >= off:
            j += 1
        while a > 0 and sgn[a - 1] == s and abs(rate[a - 1]) >= off:
            a -= 1
        segs.append([a, j, s])
        i = max(j, i + 1)
    merged = []
    for a, b, s in segs:
        if merged and merged[-1][2] == s and t[a] - t[merged[-1][1] - 1] <= join:
            merged[-1][1] = b
            merged[-1][3].append((a, b))
        else:
            merged.append([a, b, s, [(a, b)]])
    return merged if with_parts else [m[:3] for m in merged]


def _classify(deg, dur):
    A = abs(deg)
    if A >= TURN_DEG[1] and dur <= MAX_UTURN_S:
        return "u_turn"
    if TURN_DEG[0] <= A < TURN_DEG[1] and dur <= MAX_TURN_S:
        return "left_turn" if deg > 0 else "right_turn"
    return None


def gyro_turns(ride, fs: float) -> list[tuple[str, float, float, float]]:
    """-> [(label, start_s, end_s, degrees)] on sensor time (ride.t)."""
    t, y = ride.t, ride.X[:, 5].astype(float)
    k = max(1, int(0.5 * fs))
    ys = np.convolve(y, np.ones(k) / k, mode="same")
    step = int(fs)
    idx = np.arange(0, len(ys), step)
    med = pd.Series(ys[idx]).rolling(BIAS_WIN_S, center=True, min_periods=1).median().to_numpy()
    ys = ys - np.interp(np.arange(len(ys)), idx, med)
    pad = int(PAD_S * fs)
    out = []

    def one(a, b):
        s = np.sign(ys[a:b].sum())
        a2, b2 = a, b                        # extend up to PAD_S while still turning the same way
        while a2 > max(0, a - pad) and np.sign(ys[a2 - 1]) == s:
            a2 -= 1
        while b2 < min(len(ys), b + pad) and np.sign(ys[b2]) == s:
            b2 += 1
        deg = float(ys[a2:b2].sum() / fs)
        lab = _classify(deg, t[b - 1] - t[a])
        return (lab, float(t[a]), float(t[b - 1]), deg) if lab else None

    for a, b, _, parts in _segments(t, ys, with_parts=True):
        ev = one(a, b)
        if ev:
            out.append(ev)
        elif len(parts) > 1:                 # joined pieces too long / too big -> keep the pieces that qualify
            out.extend(e for e in (one(pa, pb) for pa, pb in parts) if e)
    return out


def gps_turns(raw: pd.DataFrame) -> list[tuple[str, float, float, float]]:
    """raw: rows with elapsed_s, gps_course_deg, gps_speed_kmh. Course is clockwise (+ = right) -> flipped."""
    d = raw[["elapsed_s", "gps_course_deg", "gps_speed_kmh"]].apply(pd.to_numeric, errors="coerce").dropna()
    d = d[d["gps_course_deg"].diff().ne(0) | d["gps_speed_kmh"].diff().ne(0)]      # one row per GPS fix
    d = d.groupby(d["elapsed_s"].round(0)).first().reset_index(drop=True)
    if len(d) < 10:
        return []
    t = d["elapsed_s"].to_numpy()
    moving = d["gps_speed_kmh"].to_numpy() >= 3.0
    c = np.degrees(np.unwrap(np.radians(d["gps_course_deg"].to_numpy())))
    dc = np.r_[0.0, np.diff(c)] * moving * np.r_[0.0, moving[:-1]]                # ignore course while stopped
    rate = -dc / np.maximum(np.r_[1.0, np.diff(t)], 1e-3)                          # + = left
    rate_s = pd.Series(rate).rolling(3, center=True, min_periods=1).mean().to_numpy()
    out = []
    for a, b, _ in _segments(t, rate_s, join=2.5):
        a2, b2 = max(0, a - 1), min(len(t), b + 1)
        deg = float(np.sum(-dc[a2 + 1:b2]))
        lab = _classify(deg, t[b - 1] - t[a] + 1.0)
        if lab:
            out.append((lab, float(t[a] - 0.5), float(t[b - 1] + 0.5), deg))
    return out

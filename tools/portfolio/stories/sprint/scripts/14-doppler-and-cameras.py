"""Chapter 14 figures: a passing engine's Doppler curve, the starter's gun heard across a
stadium, and the cycle test that puts several cameras on one timeline.

Standard library only. Every table is computed from public physics; nothing here is a
measurement. Run from anywhere:  python 14-doppler-and-cameras.py
"""
import csv
import math
import random
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent / "data"


def write(name, header, rows):
    with open(DATA / name, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(rows)
    print(name, len(rows), "rows")


def sound_speed(t_c):
    """Dry air, m/s."""
    return 331.3 * math.sqrt(1 + t_c / 273.15)


C = 343.0  # 20 degC


def pass_curve(v, r0, f0, t_e):
    """Straight level pass, closest approach at emission time 0. Returns heard time, range,
    radial speed (positive approaching) and heard frequency."""
    R = math.hypot(r0, v * t_e)
    vr = -v * v * t_e / R
    f = f0 * C / (C - vr)
    return t_e + R / C, R, vr, f


# 1. Doppler family: speeds x miss distances x two harmonics of a 1 kHz tone ------------
rows = []
for v in (50, 70, 90, 120):
    for r0 in (150, 300, 600, 1200):
        for h in (1, 2):
            f0 = 1000.0 * h
            prev = None
            for i in range(-240, 241):
                t_e = i * 0.25
                t_o, R, vr, f = pass_curve(v, r0, f0, t_e)
                slope = None
                if prev is not None:
                    slope = (f - prev[1]) / (t_o - prev[0])
                prev = (t_o, f)
                rows.append([round(t_e, 2), round(t_o, 3), round(R, 1), round(vr, 2), round(f, 2),
                             round(f / f0, 5), "" if slope is None else round(slope / h, 3), v, r0, h])
write("14-doppler.csv",
      ["t_emit_s", "t_heard_s", "range_m", "radial_speed_ms", "freq_hz", "freq_ratio", "slope_hz_s",
       "speed_ms", "miss_m", "harmonic"], rows)

# 2. Reading the curve back: plateaus give speed and tone, steepness gives miss distance ----
rows = []
f0 = 1000.0
for v in (50, 70, 90, 120):
    for r0 in (150, 300, 600, 1200):
        for half in (15, 30, 60, 120):
            _, _, _, f_plus = pass_curve(v, r0, f0, -half)
            _, _, _, f_minus = pass_curve(v, r0, f0, half)
            v_hat = C * (f_plus - f_minus) / (f_plus + f_minus)
            f0_hat = 2 * f_plus * f_minus / (f_plus + f_minus)
            # slope at the centre from two heard samples 0.1 s of emission apart
            ta, _, _, fa = pass_curve(v, r0, f0, -0.05)
            tb, _, _, fb = pass_curve(v, r0, f0, 0.05)
            slope = (fb - fa) / (tb - ta)
            r0_hat = -f0_hat * v_hat ** 2 / (C * slope)
            rows.append([v, r0, f"±{half} s", round(f_plus, 1), round(f_minus, 1), round(v_hat, 2),
                         round(f0_hat, 1), round(slope, 2), round(r0_hat, 1),
                         round(100 * (v_hat - v) / v, 2), round(100 * (r0_hat - r0) / r0, 2)])
write("14-doppler-inversion.csv",
      ["speed_ms", "miss_m", "heard_span", "f_plus_hz", "f_minus_hz", "speed_read_ms", "tone_read_hz",
       "centre_slope_hz_s", "miss_read_m", "speed_error_pct", "miss_error_pct"], rows)

# 3. The gun across a stadium-sized bowl --------------------------------------------------
# Field centre at (0, 0); home straight along y = -36 m; the 100 m start line at x = -55 m.
gun = (-55.0, -36.0)
rows = []
for t_c in (10, 20, 30):
    c = sound_speed(t_c)
    for ix in range(-65, 66):
        for iy in range(-45, 46):
            x, y = 2.0 * ix, 2.0 * iy
            q = (x / 130.0) ** 2 + (y / 90.0) ** 2
            if q > 1.0 or (ix % 2) or (iy % 2):
                continue
            if (x / 88.0) ** 2 + (y / 52.0) ** 2 <= 1.0:
                zone = "infield and track"
            else:
                zone = "stands"
            d = math.hypot(x - gun[0], y - gun[1])
            rows.append([x, y, round(d, 1), round(1000 * d / c, 1), t_c, zone])
write("14-gun.csv", ["x_m", "y_m", "distance_m", "delay_ms", "air_c", "zone"], rows)

# 4. Six cameras, all twenty triangles, picture and sound, one camera with a 2 s cut -----
rng = random.Random(14)
cams = "ABCDEF"
start = {k: rng.uniform(0, 20) for k in cams}             # start of each recording, s
dist = {k: rng.uniform(20, 180) for k in cams}            # distance to the sound source, m
c_true = sound_speed(18)
cut_cam = "D"
half_pic, half_snd = 0.05, 0.01                          # one series step + half a frame each
edge = {}
for i, a in enumerate(cams):
    for b in cams[i + 1:]:
        o = start[b] - start[a]
        pic = o + rng.gauss(0, 0.011)
        snd = o - (dist[b] - dist[a]) / c_true + rng.gauss(0, 0.001)
        if cut_cam in (a, b):
            # the correlation locked onto material after the cut for some pairs
            if rng.random() < 0.5:
                shift = 2.0 if b == cut_cam else -2.0
                pic -= shift
                snd -= shift
        edge[(a, b)] = (pic, snd)


def off(a, b, ch):
    if (a, b) in edge:
        return edge[(a, b)][ch]
    return -edge[(b, a)][ch]


rows = []
for i, a in enumerate(cams):
    for j, b in enumerate(cams[i + 1:], i + 1):
        for c in cams[j + 1:]:
            for ch, name, hw in ((0, "picture", half_pic), (1, "sound", half_snd)):
                s = off(a, b, ch) + off(b, c, ch) + off(c, a, ch)
                h = 3 * hw
                rows.append([f"{a}-{b}-{c}", name, round(s, 4), round(s - h, 4), round(s + h, 4),
                             "closes" if abs(s) <= h else "does not close",
                             "through D" if cut_cam in (a, b, c) else "avoids D"])
write("14-cycles.csv", ["cycle", "channel", "sum_s", "low_s", "high_s", "verdict", "camera_d"], rows)

rows = []
for i, a in enumerate(cams):
    for b in cams[i + 1:]:
        if cut_cam in (a, b):
            continue
        pic, snd = edge[(a, b)]
        diff = pic - snd
        lo_t, hi_t = diff - (half_pic + half_snd), diff + (half_pic + half_snd)
        lo = min(lo_t * 325, lo_t * 356)
        hi = max(hi_t * 325, hi_t * 356)
        rows.append([f"{a}{b}", round(dist[b] - dist[a], 1), round(lo, 1), round(hi, 1),
                     round(diff * c_true, 1)])
write("14-distances.csv", ["pair", "true_m", "low_m", "high_m", "read_m"], rows)

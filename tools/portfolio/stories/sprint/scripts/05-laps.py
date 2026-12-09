"""Chapter 05 figures: the recorded laps in sighthound's public/ folder.

Reads, from a checkout of github.com/fullscreen-triangle/sighthound:
  public/OutdoorRun20220427174453.gpx   Coros, Puchheim, 2022-04-27 (one lap, 1 s fixes)
  public/8716659574_ACTIVITY.fit        Garmin, the same lap (smart recording, running dynamics)
  public/TrackRun20220204183213.fit     Coros track mode, near Freising, 2022-02-04 (power)

Writes to ../data:
  05-laps.csv       one row per fix of the Puchheim lap, both watches, positions in local metres
  05-dynamics.csv   the fixes that carry running dynamics (stance time, oscillation, step length)
  05-ovals.csv      the three ovals rotated onto their long axis, with standard-track outlines
  05-kalman.csv     sighthound's constant-velocity Kalman filter run on the Coros lap

Privacy: no latitude or longitude is written. Each place is re-expressed in metres east and north
of the median of its own fixes, and any fix more than 120 m from that centre (off the oval) is
dropped and counted. Standard library only:  python 05-laps.py [path-to-sighthound]
"""
import csv
import math
import os
import re
import struct
import sys
from datetime import datetime, timezone
from pathlib import Path

REPO = Path(sys.argv[1] if len(sys.argv) > 1 else os.environ.get(
    "SIGHTHOUND", Path.home() / "Documents" / "physics" / "sighthound"))
DATA = Path(__file__).resolve().parent.parent / "data"
R_EARTH = 6_371_000.0
CROP_M = 120.0


def write(name, header, rows):
    with open(DATA / name, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(header)
        for r in rows:
            w.writerow(["" if v is None else (round(v, 3) if isinstance(v, float) else v) for v in r])
    print(f"{name}: {len(rows)} rows")


# ── a minimal FIT decoder (record, lap and session messages) ────────────────────────────

BASE = {0x00: ("B", 0xFF), 0x01: ("b", 0x7F), 0x02: ("B", 0xFF), 0x83: ("h", 0x7FFF),
        0x84: ("H", 0xFFFF), 0x85: ("i", 0x7FFFFFFF), 0x86: ("I", 0xFFFFFFFF),
        0x88: ("f", None), 0x89: ("d", None), 0x0A: ("B", 0), 0x8B: ("H", 0), 0x8C: ("I", 0),
        0x8E: ("q", 0x7FFFFFFFFFFFFFFF), 0x8F: ("Q", 0xFFFFFFFFFFFFFFFF), 0x90: ("Q", 0)}
FIT_EPOCH = 631065600  # 1989-12-31T00:00:00Z in Unix seconds


def read_fit(path):
    """Return {global message number: [ {field number: raw value} ]}."""
    b = path.read_bytes()
    hsize = b[0]
    size = struct.unpack_from("<I", b, 4)[0]
    assert b[8:12] == b".FIT", "not a FIT file"
    pos, end = hsize, hsize + size
    defs, out, last_ts = {}, {}, 0
    while pos < end:
        h = b[pos]; pos += 1
        if h & 0x80:                                    # compressed-timestamp data message
            local, offset = (h >> 5) & 0x3, h & 0x1F
            ts = (last_ts & ~0x1F) + offset
            if offset < (last_ts & 0x1F):
                ts += 0x20
            last_ts = ts
            compressed = ts
        elif h & 0x40:                                  # definition message
            local = h & 0x0F
            arch = b[pos + 1]
            end_ = ">" if arch else "<"
            gnum = struct.unpack_from(end_ + "H", b, pos + 2)[0]
            n = b[pos + 4]; pos += 5
            fields = []
            for _ in range(n):
                fields.append((b[pos], b[pos + 1], b[pos + 2])); pos += 3
            dev = []
            if h & 0x20:
                nd = b[pos]; pos += 1
                for _ in range(nd):
                    dev.append(b[pos + 1]); pos += 3
            defs[local] = (gnum, end_, fields, sum(dev))
            continue
        else:
            local, compressed = h & 0x0F, None
        gnum, end_, fields, devsize = defs[local]
        msg = {}
        for num, sz, bt in fields:
            fmt, inv = BASE.get(bt, (None, None))
            raw = b[pos:pos + sz]; pos += sz
            if fmt is None or struct.calcsize(fmt) > sz:
                continue
            v = struct.unpack_from(end_ + fmt, raw, 0)[0]
            if inv is not None and v == inv:
                continue
            msg[num] = v
        pos += devsize
        if 253 in msg:
            last_ts = msg[253]
        elif compressed is not None:
            msg[253] = compressed
        out.setdefault(gnum, []).append(msg)
    return out


SEMI = 180.0 / 2 ** 31


def fit_records(path):
    """Record messages (global 20) as dicts in physical units."""
    rows = []
    for m in read_fit(path).get(20, []):
        r = {"ts": m.get(253, 0) + FIT_EPOCH}
        if 0 in m and 1 in m:
            r["lat"], r["lon"] = m[0] * SEMI, m[1] * SEMI
        if 3 in m: r["hr"] = m[3]
        if 4 in m: r["cad"] = m[4] + m.get(53, 0) / 128.0           # strides (one foot) per minute
        if 5 in m: r["dist"] = m[5] / 100.0
        sp = m.get(73, m.get(6))
        if sp is not None: r["speed"] = sp / 1000.0
        if 7 in m: r["power"] = m[7]
        if 39 in m: r["vosc"] = m[39] / 10.0                        # mm
        if 41 in m: r["stance"] = m[41] / 10.0                      # ms
        if 85 in m: r["step"] = m[85] / 10.0                        # mm
        rows.append(r)
    return rows


def gpx_records(path):
    t = path.read_text(encoding="utf-8")
    rows = []
    for lat, lon, tm, hr, dist, cad in re.findall(
            r'<trkpt lat="([-\d.]+)" lon="([-\d.]+)">.*?<time>(.*?)</time>.*?<heartrate>(\d+)</heartrate>'
            r'.*?<distance>([\d.]+)</distance>.*?<cadence>(\d+)</cadence>', t, re.S):
        ts = datetime.strptime(tm, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc).timestamp()
        rows.append({"ts": ts, "lat": float(lat), "lon": float(lon), "hr": int(hr),
                     "dist": float(dist), "cad": float(cad)})
    # The GPX carries no speed: take it from the watch's own distance channel, centred over 4 s.
    for i, r in enumerate(rows):
        a, b = rows[max(0, i - 2)], rows[min(len(rows) - 1, i + 2)]
        r["speed"] = (b["dist"] - a["dist"]) / (b["ts"] - a["ts"]) if b["ts"] > a["ts"] else 0.0
    return rows


def median(xs):
    s = sorted(xs)
    n = len(s)
    return s[n // 2] if n % 2 else 0.5 * (s[n // 2 - 1] + s[n // 2])


def to_local(rows, lat0, lon0):
    for r in rows:
        if "lat" in r:
            r["east"] = R_EARTH * math.radians(r["lon"] - lon0) * math.cos(math.radians(lat0))
            r["north"] = R_EARTH * math.radians(r["lat"] - lat0)


def crop(rows):
    keep = [r for r in rows if "east" in r and math.hypot(r["east"], r["north"]) <= CROP_M]
    return keep, len(rows) - len(keep)


def principal_angle(rows):
    xs = [r["east"] for r in rows]; ys = [r["north"] for r in rows]
    mx, my = sum(xs) / len(xs), sum(ys) / len(ys)
    sxx = sum((x - mx) ** 2 for x in xs); syy = sum((y - my) ** 2 for y in ys)
    sxy = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    return 0.5 * math.atan2(2 * sxy, sxx - syy), mx, my


def path_length(rows):
    return sum(math.hypot(b["east"] - a["east"], b["north"] - a["north"]) for a, b in zip(rows, rows[1:]))


# ── read the three sessions ─────────────────────────────────────────────────────────────

pub = REPO / "public"
coros_p = gpx_records(pub / "OutdoorRun20220427174453.gpx")
garmin_p = [r for r in fit_records(pub / "8716659574_ACTIVITY.fit") if "lat" in r]
coros_f = [r for r in fit_records(pub / "TrackRun20220204183213.fit") if "lat" in r]

lat_p, lon_p = median([r["lat"] for r in coros_p]), median([r["lon"] for r in coros_p])
lat_f, lon_f = median([r["lat"] for r in coros_f]), median([r["lon"] for r in coros_f])
to_local(coros_p, lat_p, lon_p); to_local(garmin_p, lat_p, lon_p); to_local(coros_f, lat_f, lon_f)

SESS = [("Puchheim · Coros", "Puchheim", "Coros", coros_p),
        ("Puchheim · Garmin", "Puchheim", "Garmin", garmin_p),
        ("Freising · Coros track mode", "Freising", "Coros", coros_f)]
for name, _, _, rows in SESS:
    kept, dropped = crop(rows)
    rows[:] = kept
    t0 = rows[0]["ts"]
    for r in rows:
        r["t"] = r["ts"] - t0
    print(f"{name}: {len(rows)} fixes kept, {dropped} dropped (> {CROP_M:.0f} m from centre); "
          f"{rows[-1]['t']:.0f} s; path {path_length(rows):.0f} m; "
          f"own distance {rows[-1].get('dist', 0):.1f} m")


def steps_per_min(r):
    return 2 * r["cad"] if r.get("cad") else None


# 05-laps.csv: the Puchheim lap as the two watches recorded it
laps = []
for name, place, dev, rows in SESS:
    if place != "Puchheim":
        continue
    for i, r in enumerate(rows):
        laps.append([name, place, dev, i, r["t"], r["east"], r["north"], r.get("speed"), r.get("hr"),
                     steps_per_min(r), r.get("dist"), r.get("stance"), r.get("vosc"), r.get("step"),
                     r.get("power")])
write("05-laps.csv", ["session", "place", "device", "fix", "t_s", "east_m", "north_m", "speed_ms", "hr_bpm",
                      "cadence_spm", "dist_m", "stance_ms", "vosc_mm", "step_mm", "power_w"], laps)

# 05-dynamics.csv: fixes with running dynamics, plus three quantities derived from them
dyn = []
for name, place, dev, rows in SESS:
    for r in rows:
        if not (r.get("stance") and r.get("vosc") and r.get("cad")):
            continue
        f_step = steps_per_min(r) / 60.0
        tc = r["stance"] / 1000.0
        dy = r["vosc"] / 1000.0
        duty = tc * f_step / 2.0                               # duty factor: one foot's contact / stride period
        flight = (1.0 / f_step - tc) * 1000.0                  # ms airborne per step
        fv_bw = 1.0 + 2.0 * dy / (9.81 * tc ** 2)              # sighthound dynamics.py, mid-stance, in body weights
        dyn.append([name, r["t"], r.get("speed"), r.get("hr"), steps_per_min(r), r["stance"], r["vosc"],
                    r.get("step"), r.get("power"), duty, flight, fv_bw,
                    100.0 * r["vosc"] / r["step"] if r.get("step") else None])
write("05-dynamics.csv", ["session", "t_s", "speed_ms", "hr_bpm", "cadence_spm", "stance_ms", "vosc_mm",
                          "step_mm", "power_w", "duty_factor", "flight_ms", "fv_bodyweights",
                          "vertical_ratio_pct"], dyn)
for name, *_ in SESS:
    d = [r for r in dyn if r[0] == name]
    if d:
        print(f"  {name}: {len(d)} dynamics rows; mean stance {sum(r[5] for r in d)/len(d):.0f} ms, "
              f"vosc {sum(r[6] for r in d)/len(d):.1f} mm, step {sum(r[7] for r in d if r[7])/len(d):.0f} mm, "
              f"F_v {sum(r[11] for r in d)/len(d):.2f} BW, duty {sum(r[9] for r in d)/len(d):.3f}, flight {sum(r[10] for r in d)/len(d):.0f} ms"
              + (f", power {sum(r[8] for r in d if r[8])/len(d):.0f} W" if d[0][8] else ""))


# 05-ovals.csv: each place rotated onto its own long axis, centred, plus standard lane outlines
def stadium(radius, straight=84.39, step=2.0):
    """A standard track's measurement line: two straights joined by semicircles, centred at 0."""
    pts = []
    half = straight / 2
    n_s = int(straight / step)
    n_a = int(math.pi * radius / step)
    for i in range(n_s):
        pts.append((-half + i * step, -radius))
    for i in range(n_a):
        a = -math.pi / 2 + math.pi * i / n_a
        pts.append((half + radius * math.cos(a), radius * math.sin(a)))
    for i in range(n_s):
        pts.append((half - i * step, radius))
    for i in range(n_a):
        a = math.pi / 2 + math.pi * i / n_a
        pts.append((-half + radius * math.cos(a), radius * math.sin(a)))
    return pts


ovals = []
angle_p, cx_p, cy_p = principal_angle(coros_p)
angle_f, cx_f, cy_f = principal_angle(coros_f)
for name, place, dev, rows in SESS:
    ang, cx, cy = (angle_p, cx_p, cy_p) if place == "Puchheim" else (angle_f, cx_f, cy_f)
    us, vs = [], []
    for r in rows:
        x, y = r["east"] - cx, r["north"] - cy
        u = x * math.cos(ang) + y * math.sin(ang)
        v = -x * math.sin(ang) + y * math.cos(ang)
        us.append(u); vs.append(v)
        ovals.append([name, u, v, r.get("speed"), r["t"]])
    print(f"  {name}: long axis {math.degrees(ang):.0f} deg from east; extent {max(us)-min(us):.0f} x {max(vs)-min(vs):.0f} m")
for lane, radius in (("Standard track, lane 1", 36.8), ("Standard track, lane 8", 36.5 + 7 * 1.22 + 0.20)):
    pts = stadium(radius)
    per = 2 * 84.39 + 2 * math.pi * radius
    print(f"  {lane}: radius {radius:.2f} m, lap {per:.1f} m, outline {84.39 + 2*radius:.1f} x {2*radius:.1f} m")
    for u, v in pts:
        ovals.append([lane, u, v, None, None])
write("05-ovals.csv", ["outline", "along_m", "across_m", "speed_ms", "t_s"], ovals)


# 05-kalman.csv: the constant-velocity filter of core/dynamic_filtering.py, run in metres
def kalman_axis(zs, dts, q, r, p0=1e4, adaptive=False, alpha_hist=None):
    """One axis of the 4-state filter (F, H, Q, R are block-diagonal, so the axes decouple).
    P0 = 1e4 r, as in the code (P0 = 100 deg^2 against r = 0.01 deg^2). Returns positions,
    velocities and innovation terms (y, S) per step."""
    x = [zs[0], 0.0]
    P = [[p0, 0.0], [0.0, p0]]
    out = []
    for k, (z, dt) in enumerate(zip(zs, dts)):
        a = alpha_hist[k] if alpha_hist else 1.0
        if k > 0:
            x = [x[0] + dt * x[1], x[1]]
            q11, q12, q22 = q * dt ** 4 / 4, q * dt ** 3 / 2, q * dt ** 2
            P = [[P[0][0] + dt * (P[1][0] + P[0][1]) + dt * dt * P[1][1] + a * q11, P[0][1] + dt * P[1][1] + a * q12],
                 [P[1][0] + dt * P[1][1] + a * q12, P[1][1] + a * q22]]
        y = z - x[0]
        S = P[0][0] + r
        K = [P[0][0] / S, P[1][0] / S]
        x = [x[0] + K[0] * y, x[1] + K[1] * y]
        P = [[(1 - K[0]) * P[0][0], (1 - K[0]) * P[0][1]],
             [P[1][0] - K[1] * P[0][0], P[1][1] - K[1] * P[0][1]]]
        out.append((x[0], x[1], y, S))
    return out


def run_filter(rows, ratio, adaptive=False):
    r_m2 = 1.0
    q = ratio * r_m2
    ts = [r["t"] for r in rows]
    dts = [0.0] + [b - a for a, b in zip(ts, ts[1:])]
    ex = [r["east"] for r in rows]; ny = [r["north"] for r in rows]
    if not adaptive:
        return kalman_axis(ex, dts, q, r_m2), kalman_axis(ny, dts, q, r_m2), None
    # sighthound-filtering/src/lib.rs: inflate process noise when the innovation's Mahalanobis
    # distance exceeds twice the median of the last 50, deflate below half of it.
    alphas, hist, alpha = [], [], 1.0
    for k in range(len(rows)):
        alphas.append(alpha)
        fx = kalman_axis(ex[:k + 1], dts[:k + 1], q, r_m2, alpha_hist=alphas)
        fy = kalman_axis(ny[:k + 1], dts[:k + 1], q, r_m2, alpha_hist=alphas)
        _, _, yx, sx = fx[-1]; _, _, yy, sy = fy[-1]
        d = math.sqrt(yx * yx / sx + yy * yy / sy)
        hist.append(d); hist[:] = hist[-50:]
        med = sorted(hist)[len(hist) // 2]
        if d > 2 * med:
            alpha = min(alpha * 1.2, 10.0)
        elif d < 0.5 * med:
            alpha = max(alpha * 0.9, 0.1)
    return (kalman_axis(ex, dts, q, r_m2, alpha_hist=alphas),
            kalman_axis(ny, dts, q, r_m2, alpha_hist=alphas), alphas)


kal = []
for r in coros_p:
    kal.append(["raw fixes", r["t"], r["east"], r["north"], r["speed"], 0.0, None])
SETTINGS = [("q/r = 10 (follow the fixes)", 10.0, False),
            ("q/r = 0.1 (sighthound default)", 0.1, False),
            ("q/r = 0.001", 1e-3, False),
            ("q/r = 0.00001 (trust the model)", 1e-5, False),
            ("adaptive, from q/r = 0.001", 1e-3, True)]
for label, ratio, adaptive in SETTINGS:
    fx, fy, alphas = run_filter(coros_p, ratio, adaptive)
    res = []
    for k, r in enumerate(coros_p):
        e_, n_ = fx[k][0], fy[k][0]
        sp = math.hypot(fx[k][1], fy[k][1])
        dev = math.hypot(e_ - r["east"], n_ - r["north"])
        res.append(dev)
        kal.append([label, r["t"], e_, n_, sp, dev, alphas[k] if alphas else None])
    print(f"  Kalman {label}: mean departure from fixes {sum(res)/len(res):.2f} m, max {max(res):.2f} m"
          + (f"; alpha range {min(alphas):.2f}-{max(alphas):.2f}" if alphas else ""))
write("05-kalman.csv", ["setting", "t_s", "east_m", "north_m", "speed_ms", "departure_m", "alpha"], kal)

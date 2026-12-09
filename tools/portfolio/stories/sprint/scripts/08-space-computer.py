"""Chapter 08 figures: space-computer, the clip library and its biomechanics core.

Sources, all read-only, all committed to github.com/fullscreen-triangle/space-computer:
- `datasources/models/*_pose_data.json`: MediaPipe landmarks for 13 clips (3,874 frames);
- `datasources/posture/*_biomechanics_analysis.json`: the two "posture analysis" files, read
  only to show how they differ from a measured joint-angle series;
- `orchestration/biomech_core/` (muscle.py, segments.py, kinematics.py, optimization.py): the
  equations are re-stated here and evaluated, not imported.

No video frame is read or reproduced. Standard library only.

    python 08-space-computer.py [--space-computer PATH]
"""
import argparse
import csv
import json
import math
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent / "data"
ap = argparse.ArgumentParser()
ap.add_argument("--space-computer", default="C:/Users/kunda/AppData/Local/Temp/claude/s/537151882393/"
                "scratchpad/story-research/src/space-computer")
SC = Path(ap.parse_args().space_computer)


def write(name, header, rows):
    with open(DATA / name, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(rows)
    print(f"{name}: {len(rows)} rows, {(DATA / name).stat().st_size:,} bytes")


CLIPS = {  # clip: (sport, what the footage is; none of it is reproduced)
    "beijing": "100 m", "bolt-force-motion": "100 m", "powell-start": "100 m",
    "powell-anchor": "4×100 m relay", "struggle": "400 m", "lomu": "rugby", "koroibete": "rugby",
    "drogba-header": "football", "boundary-nz": "cricket", "chisora": "boxing", "pound": "MMA",
    "popescu": "fencing", "hezvo": "dance",
}
NAMES = ["nose", "left eye (inner)", "left eye", "left eye (outer)", "right eye (inner)", "right eye",
         "right eye (outer)", "left ear", "right ear", "mouth (left)", "mouth (right)", "left shoulder",
         "right shoulder", "left elbow", "right elbow", "left wrist", "right wrist", "left pinky",
         "right pinky", "left index", "right index", "left thumb", "right thumb", "left hip", "right hip",
         "left knee", "right knee", "left ankle", "right ankle", "left heel", "right heel",
         "left foot index", "right foot index"]


def part(i):
    if i <= 10:
        return "head"
    if i in (11, 12, 23, 24):
        return "torso"
    if i in (13, 15, 17, 19, 21):
        return "left arm"
    if i in (14, 16, 18, 20, 22):
        return "right arm"
    return "left leg" if i % 2 == 1 else "right leg"


def load(clip):
    d = json.loads((SC / "datasources/models" / f"{clip}_pose_data.json").read_text(encoding="utf-8"))
    return d["video_info"], d["pose_data"]


def angle(a, b, c):
    v1, v2 = (a[0] - b[0], a[1] - b[1]), (c[0] - b[0], c[1] - b[1])
    n = math.hypot(*v1) * math.hypot(*v2)
    return math.degrees(math.acos(max(-1.0, min(1.0, (v1[0] * v2[0] + v1[1] * v2[1]) / n)))) if n else float("nan")


# ── 1. The architecture as the README and the code lay it out ──────────────────────────────
A = [
    ("13 clips (third-party footage)", "MediaPipe landmarks, 33 per frame", "data"),
    ("MediaPipe landmarks, 33 per frame", "ingestion: named joints, CoM, speed", "data"),
    ("13 clips (third-party footage)", "YOLOv8-pose / RTMPose (2D)", "vision"),
    ("YOLOv8-pose / RTMPose (2D)", "MotionBERT-Lite (2D→3D, 27 frames)", "vision"),
    ("MotionBERT-Lite (2D→3D, 27 frames)", "segments (Dempster, de Leva)", "biomechanics"),
    ("ingestion: named joints, CoM, speed", "segments (Dempster, de Leva)", "biomechanics"),
    ("segments (Dempster, de Leva)", "kinematics (Butterworth 6 Hz)", "biomechanics"),
    ("kinematics (Butterworth 6 Hz)", "kinetics (Newton–Euler)", "biomechanics"),
    ("kinetics (Newton–Euler)", "muscle (Hill model)", "biomechanics"),
    ("kinematics (Butterworth 6 Hz)", "stability (sway, ApEn, DFA)", "biomechanics"),
    ("kinetics (Newton–Euler)", "optimisation (minimum jerk)", "biomechanics"),
    ("muscle (Hill model)", "retrieval + query processor", "language"),
    ("stability (sway, ApEn, DFA)", "retrieval + query processor", "language"),
    ("optimisation (minimum jerk)", "retrieval + query processor", "language"),
    ("13 clips (third-party footage)", "BLIP-2 captions, Video Swin features", "vision"),
    ("BLIP-2 captions, Video Swin features", "retrieval + query processor", "language"),
    ("MediaPipe landmarks, 33 per frame", "stick figure rendered", "verification"),
    ("stick figure rendered", "Stable Diffusion image of its description", "verification"),
    ("Stable Diffusion image of its description", "CLIP similarity ≥ 0.7", "verification"),
    ("CLIP similarity ≥ 0.7", "Llama-3-8B / Mistral-7B", "language"),
    ("retrieval + query processor", "Llama-3-8B / Mistral-7B", "language"),
    ("Llama-3-8B / Mistral-7B", "chat and voice (XTTS-v2)", "language"),
    ("13 clips (third-party footage)", "S-entropy gas field (Rust, Aug 2025)", "s-entropy"),
    ("S-entropy gas field (Rust, Aug 2025)", "gas subtraction: the missing molecules", "s-entropy"),
]
write("08-architecture.csv", ["source", "target", "layer"], A)

# ── 2. Detection across every frame of the library; 3. skeletons from every clip ──────────
frames_rows, skel_rows, inv = [], [], []
for clip, sport in CLIPS.items():
    vi, frames = load(clip)
    W, H = vi["width"], vi["height"]
    det = [p for p in frames if p["poses"]]
    if clip == "powell-start":
        det = [p for p in det if 178 <= p["frame"] <= 889]
    inv.append((clip, len(frames), sum(1 for p in frames if p["poses"])))
    for p in frames:
        ok = bool(p["poses"])
        frames_rows.append([clip, sport, p["frame"], round(p["timestamp"], 3), "pose found" if ok else "no pose",
                            round(p["poses"][0]["confidence"], 3) if ok else "", vi["fps"], f"{W}×{H}"])
    if not det:
        continue
    k = max(1, len(det) // 30)
    for p in det[::k][:30]:
        L = p["poses"][0]["landmarks"]
        for i, l in enumerate(L):
            skel_rows.append([clip, sport, p["frame"], round(p["timestamp"], 3), NAMES[i], part(i),
                              round(l["x"] * W / H, 4), round(1 - l["y"], 4), round(l["z"] * W / H, 4),
                              round(l["visibility"], 3)])
print("  frames", sum(i[1] for i in inv), "with pose", sum(i[2] for i in inv))
write("08-frames.csv", ["clip", "sport", "frame", "t_s", "pose", "confidence", "fps", "resolution"], frames_rows)
write("08-skeletons.csv", ["clip", "sport", "frame", "t_s", "landmark", "part", "x", "height", "depth",
                           "visibility"], skel_rows)

# ── 4. Bones that should not stretch (powell-start, the continuous run 178-889) ───────────
BONES = [(11, 12, "shoulders"), (11, 13, "left upper arm"), (13, 15, "left forearm"), (12, 14, "right upper arm"),
         (14, 16, "right forearm"), (11, 23, "left flank"), (12, 24, "right flank"), (23, 24, "pelvis"),
         (23, 25, "left thigh"), (25, 27, "left shank"), (24, 26, "right thigh"), (26, 28, "right shank"),
         (27, 29, "left heel"), (28, 30, "right heel"), (29, 31, "left sole"), (30, 32, "right sole"),
         (27, 31, "left foot"), (28, 32, "right foot")]
vi, frames = load("powell-start")
W, H, FPS = vi["width"], vi["height"], vi["fps"]
run = [p for p in frames if p["poses"] and 178 <= p["frame"] <= 889]
per = {b: [] for b in BONES}
for p in run[::2]:
    L = p["poses"][0]["landmarks"]
    for b in BONES:
        a, c = L[b[0]], L[b[1]]
        d2 = math.hypot((a["x"] - c["x"]) * W, (a["y"] - c["y"]) * H)
        d3 = math.sqrt(d2 ** 2 + ((a["z"] - c["z"]) * W) ** 2)
        per[b].append((p["frame"], p["timestamp"], d2, d3))
rows = []
for b, vals in per.items():
    m2 = sorted(v[2] for v in vals)[len(vals) // 2]
    m3 = sorted(v[3] for v in vals)[len(vals) // 2]
    side = "left" if b[2].startswith("left") else "right" if b[2].startswith("right") else "centre"
    for f, t, d2, d3 in vals:
        rows.append([f, round(t, 3), NAMES[b[0]], NAMES[b[1]], b[2], side, round(d2, 1), round(d2 / m2, 3),
                     round(d3 / m3, 3)])
write("08-bones.csv", ["frame", "t_s", "source", "target", "bone", "side", "length_px", "length_2d_ratio",
                       "length_3d_ratio"], rows)

# ── 5. Powell's block start: angles, angular velocity, Butterworth, centre of mass ────────
DELEVA = {"head": 0.0694, "trunk": 0.4346, "upper arm": 0.0271, "forearm": 0.0162, "hand": 0.0061,
          "thigh": 0.1416, "shank": 0.0433, "foot": 0.0137}           # segments.py, male
DELEVA_COM = {"upper arm": 0.5772, "forearm": 0.4574, "hand": 0.79, "thigh": 0.4095, "shank": 0.4459,
              "foot": 0.4415, "trunk": 0.5138}


def butter2(fc, fs):
    """2nd-order Butterworth low-pass (bilinear transform), as scipy.signal.butter(2, fc/(fs/2))."""
    K = math.tan(math.pi * fc / fs)
    q = math.sqrt(2)
    n = 1 / (1 + q * K + K * K)
    b = (K * K * n, 2 * K * K * n, K * K * n)
    a = (1.0, 2 * (K * K - 1) * n, (1 - q * K + K * K) * n)
    return b, a


def lfilter(b, a, x, zi):
    y, z1, z2 = [], zi[0] * x[0], zi[1] * x[0]
    for v in x:
        out = b[0] * v + z1
        z1 = b[1] * v - a[1] * out + z2
        z2 = b[2] * v - a[2] * out
        y.append(out)
    return y


def filtfilt(b, a, x):
    """Zero-phase forward-backward filtering with scipy's default odd extension (3·max(len(a),len(b)))."""
    pad = 9
    ext = [2 * x[0] - x[i] for i in range(pad, 0, -1)] + x + [2 * x[-1] - x[-1 - i] for i in range(1, pad + 1)]
    # steady-state initial conditions (lfilter_zi) for a biquad
    s = sum(b) / sum(a)
    zi = (s - b[0], b[2] - a[2] * s)
    y = lfilter(b, a, ext, zi)
    y = lfilter(b, a, y[::-1], zi)[::-1]
    return y[pad:-pad]


B, Acoef = butter2(6.0, FPS)
t, lk, rk, lh, rh, lean, com4, comw = [], [], [], [], [], [], [], []
for p in run:
    L = p["poses"][0]["landmarks"]
    P = [(l["x"] * W, (1 - l["y"]) * H) for l in L]
    mid = lambda i, j: ((P[i][0] + P[j][0]) / 2, (P[i][1] + P[j][1]) / 2)
    hc, sc = mid(23, 24), mid(11, 12)
    t.append(p["timestamp"])
    lk.append(angle(P[23], P[25], P[27])); rk.append(angle(P[24], P[26], P[28]))
    lh.append(angle(P[11], P[23], P[25])); rh.append(angle(P[12], P[24], P[26]))
    lean.append(math.degrees(math.atan2(sc[0] - hc[0], sc[1] - hc[1])))
    com4.append(((P[11][0] + P[12][0] + P[23][0] + P[24][0]) / 4, (P[11][1] + P[12][1] + P[23][1] + P[24][1]) / 4))
    segs = [("head", mid(7, 8), None, None), ("trunk", sc, hc, DELEVA_COM["trunk"])]
    for s in ("left", "right"):
        o = 0 if s == "left" else 1
        sh, el, wr, ix = P[11 + o], P[13 + o], P[15 + o], P[19 + o]
        hp, kn, an, he, ft = P[23 + o], P[25 + o], P[27 + o], P[29 + o], P[31 + o]
        segs += [("upper arm", sh, el, DELEVA_COM["upper arm"]), ("forearm", el, wr, DELEVA_COM["forearm"]),
                 ("hand", wr, ix, DELEVA_COM["hand"]), ("thigh", hp, kn, DELEVA_COM["thigh"]),
                 ("shank", kn, an, DELEVA_COM["shank"]), ("foot", he, ft, DELEVA_COM["foot"])]
    mx = my = ms = 0.0
    for name, prox, dist, c in segs:
        r = prox if dist is None else (prox[0] + c * (dist[0] - prox[0]), prox[1] + c * (dist[1] - prox[1]))
        mx += DELEVA[name] * r[0]; my += DELEVA[name] * r[1]; ms += DELEVA[name]
    comw.append((mx / ms, my / ms))
n = len(t)
w_raw = [(lk[1] - lk[0]) / (t[1] - t[0])] + [(lk[i + 1] - lk[i - 1]) / (t[i + 1] - t[i - 1]) for i in range(1, n - 1)] \
    + [(lk[-1] - lk[-2]) / (t[-1] - t[-2])]
w_f = filtfilt(B, Acoef, w_raw)
lk_f = filtfilt(B, Acoef, lk)
rows = []
for i in range(n):
    rows.append([run[i]["frame"], round(t[i], 3), round(lk[i], 1), round(lk_f[i], 1), round(rk[i], 1), round(lh[i], 1),
                 round(rh[i], 1), round(lean[i], 1), round(w_raw[i], 1), round(w_f[i], 1),
                 round(com4[i][0], 1), round(com4[i][1], 1), round(comw[i][0], 1), round(comw[i][1], 1)])
sd = lambda v: math.sqrt(sum(x * x for x in v) / len(v) - (sum(v) / len(v)) ** 2)
print(f"  Powell knee omega sd raw {sd(w_raw):.0f} deg/s, filtered {sd(w_f):.0f}; Butterworth b={B}, a={Acoef}")
write("08-powell.csv", ["frame", "t_s", "left_knee_deg", "left_knee_filtered_deg", "right_knee_deg", "left_hip_deg",
                        "right_hip_deg", "trunk_lean_deg", "left_knee_w_raw_dps", "left_knee_w_filtered_dps",
                        "com_4joint_x_px", "com_4joint_y_px", "com_segments_x_px", "com_segments_y_px"], rows)

# ── 6. The Hill muscle of muscle.py ────────────────────────────────────────────────────────
rows = []
for i in range(121):
    x = 0.4 + 0.01 * i
    rows.append(["active force–length", round(x, 3), "", round(math.exp(-((x - 1) / 0.4) ** 2), 4), ""])
    if x > 1:
        rows.append(["passive force–length", round(x, 3), "", round(0.2 * math.exp(10 * (x - 1) - 1), 4), ""])
for i in range(101):
    v = -1 + 0.01 * i
    f = (1 + v) / (1 - v / 0.25)
    rows.append(["force–velocity, shortening", "", round(v, 3), round(f, 4), round(-v * f, 4)])
for i in range(101):
    v = 0.01 * i
    rows.append(["force–velocity, lengthening", "", round(v, 3), round(1.8 - 0.8 * (1 + v) / (1 + 2 * v), 4), ""])
write("08-hill.csv", ["curve", "length_norm", "velocity_norm", "force_norm", "power_norm"], rows)


# ── 7. Minimum jerk (optimization.py): the general quintic ────────────────────────────────
def quintic(x0, xf, v0, vf, a0, af, T=1.0):
    c0, c1, c2 = x0, v0 * T, 0.5 * a0 * T * T
    r = (xf - x0 - v0 * T - 0.5 * a0 * T * T, vf * T - v0 * T - a0 * T * T, af * T * T - a0 * T * T)
    M = [[1, 1, 1], [3, 4, 5], [6, 12, 20]]
    det = lambda m: (m[0][0] * (m[1][1] * m[2][2] - m[1][2] * m[2][1]) - m[0][1] * (m[1][0] * m[2][2] - m[1][2] * m[2][0])
                     + m[0][2] * (m[1][0] * m[2][1] - m[1][1] * m[2][0]))
    D = det(M)
    cs = []
    for k in range(3):
        Mk = [row[:] for row in M]
        for j in range(3):
            Mk[j][k] = r[j]
        cs.append(det(Mk) / D)
    return [c0, c1, c2] + cs


CASES = [("rest to rest", 0, 1, 0, 0, 0, 0), ("from rest, arriving at speed 1.5", 0, 1, 0, 1.5, 0, 0),
         ("leaving at speed 1.5, arriving at rest", 0, 1, 1.5, 0, 0, 0)]
rows = []
for name, *bc in CASES:
    c = quintic(*bc)
    J = 0.0
    for k in range(101):
        u = k / 100
        x = sum(c[i] * u ** i for i in range(6))
        v = sum(i * c[i] * u ** (i - 1) for i in range(1, 6))
        a = sum(i * (i - 1) * c[i] * u ** (i - 2) for i in range(2, 6))
        j = sum(i * (i - 1) * (i - 2) * c[i] * u ** (i - 3) for i in range(3, 6))
        J += j * j / 100
        rows.append([name, round(u, 2), round(x, 4), round(v, 4), round(a, 3), round(j, 2)])
    print(f"  minimum jerk, {name}: integral of squared jerk {J:.0f}")
write("08-minjerk.csv", ["case", "tau", "position", "velocity", "acceleration", "jerk"], rows)

# ── 8. The two posture files next to measured series ──────────────────────────────────────
rows = []
for fname, label in (("berlin_biomechanics_analysis.json", "posture file: berlin"),
                     ("bolt_100m_record_side_biomechanics_analysis.json", "posture file: bolt_100m_record_side")):
    d = json.loads((SC / "datasources/posture" / fname).read_text(encoding="utf-8"))["frames"]
    ks = sorted(d, key=int)[:521]
    prev = None
    for k in ks:
        ja = d[k]["joint_angles"]
        step = "" if prev is None else round(abs(ja["knee"] - prev), 2)
        rows.append([label, int(k), round(ja["knee"], 2), round(ja["hip"], 2), step])
        prev = ja["knee"]
for clip, label, lo, hi in (("powell-start", "landmarks: powell-start", 178, 889),
                            ("bolt-force-motion", "landmarks: bolt-force-motion", 0, 10 ** 6)):
    vi, frames = load(clip)
    W, H = vi["width"], vi["height"]
    prev = None
    k = 0
    for p in frames:
        if not p["poses"] or not lo <= p["frame"] <= hi:
            continue
        L = p["poses"][0]["landmarks"]
        P = [(l["x"] * W, l["y"] * H) for l in L]
        kn, hp = angle(P[23], P[25], P[27]), angle(P[11], P[23], P[25])
        rows.append([label, k, round(kn, 2), round(hp, 2), "" if prev is None else round(abs(kn - prev), 2)])
        prev = kn
        k += 1
for label in sorted({r[0] for r in rows}):
    st = [r[4] for r in rows if r[0] == label and r[4] != ""]
    print(f"  {label}: mean |Δknee| {sum(st) / len(st):.1f} deg over {len(st)} steps")
write("08-posture.csv", ["source", "frame_index", "knee_deg", "hip_deg", "knee_step_deg"], rows)

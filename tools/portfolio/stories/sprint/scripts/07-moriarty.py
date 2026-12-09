"""Chapter 07 figures: moriarty-sese-seko, the first pass at reading a sprint from video.

Sources, all read-only:
- the moriarty-sese-seko README as it stood at commit 83f764f (2025-05-18), whose "Berlin 2009
  World Record Analysis" section holds the finalists' reaction times, Bolt's 10 m segments and
  his 20 m stride table (read with `git show 83f764f:README.md`);
- `examples/sprint_analysis.tbn`, the Turbulance program whose fuzzy sets define an "optimal"
  stride frequency;
- the MediaPipe landmark files that space-computer committed in `datasources/models/`
  (`bolt-force-motion_pose_data.json`, `powell-start_pose_data.json`); moriarty's pipeline
  produced the same kind of file, and its own were not committed.

No video frame is read or reproduced: every figure is drawn from landmark coordinates or from
numbers printed in the README. Standard library only.

    python 07-moriarty.py [--moriarty PATH] [--space-computer PATH]
"""
import argparse
import csv
import json
import math
import re
import subprocess
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent / "data"
ap = argparse.ArgumentParser()
ap.add_argument("--moriarty", default="C:/Users/kunda/Documents/portfolio/moriarty-sese-seko")
ap.add_argument("--space-computer", default="C:/Users/kunda/AppData/Local/Temp/claude/s/537151882393/"
                "scratchpad/story-research/src/space-computer")
args = ap.parse_args()
MOR, SC = Path(args.moriarty), Path(args.space_computer)


def write(name, header, rows):
    with open(DATA / name, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(rows)
    print(f"{name}: {len(rows)} rows, {(DATA / name).stat().st_size:,} bytes")


# ── MediaPipe BlazePose: names, body parts and the 35 drawn connections ─────────────────────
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


def angle(a, b, c):
    """Angle at b between b->a and b->c, degrees (the dot-product formula of the chapter)."""
    v1, v2 = (a[0] - b[0], a[1] - b[1]), (c[0] - b[0], c[1] - b[1])
    n = math.hypot(*v1) * math.hypot(*v2)
    return math.degrees(math.acos(max(-1.0, min(1.0, (v1[0] * v2[0] + v1[1] * v2[1]) / n)))) if n else float("nan")


def load(clip):
    d = json.loads((SC / "datasources/models" / f"{clip}_pose_data.json").read_text(encoding="utf-8"))
    return d["video_info"], d["pose_data"]


# ── 1. The pipeline as the code wires it ───────────────────────────────────────────────────
P = [  # source, target, module group of the target, file of the target
    ("video frames", "person boxes (Faster R-CNN)", "pose", "src/core/pose/human_detector.py"),
    ("person boxes (Faster R-CNN)", "identities (IoU + Hungarian)", "pose", "src/core/pose/multi_person_tracker.py"),
    ("identities (IoU + Hungarian)", "athletes (distance to track green)", "pose", "src/core/pose/athlete_detection.py"),
    ("athletes (distance to track green)", "speed (one px-per-m scale)", "motion", "src/core/motion/movement_detector.py"),
    ("video frames", "33 landmarks (BlazePose)", "pose", "src/pipeline.py"),
    ("33 landmarks (BlazePose)", "One-Euro smoothing", "pose", "src/core/pose/one_euro_filter.py"),
    ("One-Euro smoothing", "kinematics (angles, velocities)", "dynamics", "src/core/dynamics/kinematics_analyzer.py"),
    ("kinematics (angles, velocities)", "stride (length, frequency, contact)", "dynamics", "src/core/dynamics/stride_analyzer.py"),
    ("stride (length, frequency, contact)", "synchronisation (coherence)", "dynamics", "src/core/dynamics/sync_analyzer.py"),
    ("kinematics (angles, velocities)", "ground reaction force", "dynamics", "src/core/dynamics/grf_analyzer.py"),
    ("ground reaction force", "leg inverse dynamics", "dynamics", "src/core/dynamics/dynamics_analyzer.py"),
    ("One-Euro smoothing", "stabilography (sway)", "motion", "src/core/motion/stabilography.py"),
    ("video frames", "scene cuts and quality", "scene", "src/core/scene"),
    ("stride (length, frequency, contact)", "language model (OPT-1.3B)", "interpretation", "src/moriarty_pipeline.py"),
    ("ground reaction force", "language model (OPT-1.3B)", "interpretation", "src/moriarty_pipeline.py"),
    ("synchronisation (coherence)", "language model (OPT-1.3B)", "interpretation", "src/moriarty_pipeline.py"),
    ("stabilography (sway)", "language model (OPT-1.3B)", "interpretation", "src/moriarty_pipeline.py"),
    ("leg inverse dynamics", "reports and overlays", "interpretation", "src/core/motion/visualization.py"),
    ("speed (one px-per-m scale)", "reports and overlays", "interpretation", "src/core/motion/visualization.py"),
    ("scene cuts and quality", "reports and overlays", "interpretation", "src/core/motion/visualization.py"),
    ("language model (OPT-1.3B)", "reports and overlays", "interpretation", "src/core/motion/visualization.py"),
]
write("07-pipeline.csv", ["source", "target", "module", "file"], P)

# ── 2-5. The Berlin tables, as the README printed them at 83f764f ─────────────────────────
readme = subprocess.run(["git", "-C", str(MOR), "show", "83f764f:README.md"], capture_output=True,
                        text=True, encoding="utf-8", check=True).stdout


def md_table(after):
    lines = readme[readme.index(after):].splitlines()[1:]
    out = []
    for l in lines:
        if not l.startswith("|"):
            if out:
                break
            continue
        out.append([c.strip().strip("*").strip() for c in l.strip().strip("|").split("|")])
    return out[2:]


fin = md_table("**Final Results with Reaction Times:**")
rows = []
for pos, ath, cty, tm, rt in fin:
    t = float(re.match(r"[\d.]+", tm)[0])
    mark = (re.search(r"\((\w+)\)", tm) or [None, ""])[1]
    r = float(rt)
    rows.append([int(pos), ath, cty, t, mark, r, round(t - r, 3)])
write("07-reaction.csv", ["position", "athlete", "country", "time_s", "mark", "reaction_s", "time_after_reaction_s"], rows)

seg = md_table("**Velocity by 10m Segments (Bolt):**")
rows, t0 = [], 0.0
for s, v, dt in seg:
    a, b = (int(x) for x in re.findall(r"\d+", s)[:2])
    dt, v = float(dt), float(v)
    phase = "0–20 m" if b <= 20 else "20–60 m" if b <= 60 else "60–80 m" if b <= 80 else "80–100 m"
    rows.append([a, b, f"{a}–{b} m", phase, v, dt, round(t0, 2), round(t0 + dt, 2), round(10 / dt, 2)])
    t0 += dt
print("  10 m splits sum to", round(t0, 2), "s")
write("07-splits.csv", ["seg_start_m", "seg_end_m", "segment", "phase", "velocity_reported_mps", "split_s",
                        "t_start_s", "t_end_s", "mean_velocity_mps"], rows)

stride = md_table("**Stride Analysis by 20m Segments:**")
rows = []
for itv, tm, L, f in stride:
    a, b = (int(x) for x in re.findall(r"\d+", itv)[:2])
    tm, L, f = float(tm), float(L), float(f)
    rows.append(["Bolt, Berlin 2009", f"{a}–{b} m", f, L, round(L * f, 2), round(20 / tm, 2), round(20 / L, 1)])
bolt_freq = [(r[1], r[2]) for r in rows]
for v in (7.0, 10.0, 11.5, 12.4):
    for k in range(0, 61):
        f = 3.6 + 0.025 * k
        rows.append([f"constant speed {v:g} m/s", "speed contour", round(f, 3), round(v / f, 4), v, v, ""])
write("07-strides.csv", ["series", "interval", "frequency_hz", "length_m", "speed_lxf_mps", "speed_20_over_t_mps",
                         "steps_in_20m"], rows)

# Fuzzy sets of examples/sprint_analysis.tbn (stride frequency only)
tbn = (MOR / "examples/sprint_analysis.tbn").read_text(encoding="utf-8")
block = tbn[tbn.index("stride_frequency:"):tbn.index("ground_contact_time:")]
sets = {m[1]: (m[2], [float(x) for x in m[3].split(",")]) for m in
        re.finditer(r"-\s*(\w+):\s*(triangular|trapezoidal)\(([^)]*)\)", block)}


def mu(kind, p, x):
    if kind == "triangular":
        a, b, c = p
        return max(0.0, min((x - a) / (b - a), (c - x) / (c - b)))
    a, b, c, d = p
    return max(0.0, min((x - a) / (b - a), 1.0, (d - x) / (d - c)))


rows = []
for k in range(0, 541):
    x = round(3.4 + 0.005 * k, 3)
    for name, (kind, p) in sets.items():
        rows.append([f"{name} (the tool's set)", x, round(mu(kind, p, x), 4)])
for itv, f in bolt_freq:
    kind, p = sets["optimal"]
    rows.append([f"Bolt, {itv}", f, round(mu(kind, p, f), 4)])
write("07-fuzzy.csv", ["set", "frequency_hz", "membership"], rows)

# ── 6. A skeleton through 203 frames (bolt-force-motion) ──────────────────────────────────
vi, frames = load("bolt-force-motion")
W, H, FPS = vi["width"], vi["height"], vi["fps"]
rows = []
series = []  # per frame: t, hip centre, left ankle (px, y up) and normalised hip y
for p in frames:
    if not p["poses"]:
        continue
    L = p["poses"][0]["landmarks"]
    px = [(l["x"] * W, (1 - l["y"]) * H) for l in L]
    knee = angle(px[23], px[25], px[27])
    hipx = (px[23][0] + px[24][0]) / 2
    hipy = (px[23][1] + px[24][1]) / 2
    leg = (math.dist(px[23], px[27]) + math.dist(px[24], px[28])) / 2
    series.append((p["frame"], p["timestamp"], hipx, hipy, px[27][1], leg))
    for i, l in enumerate(L):
        rows.append([p["frame"], round(p["timestamp"], 4), NAMES[i], part(i), round(px[i][0], 1), round(px[i][1], 1),
                     round(l["z"] * W, 1), round(l["visibility"], 3), round(knee, 1), round(hipx, 1)])
write("07-skeleton.csv", ["frame", "t_s", "landmark", "part", "x_px", "height_px", "depth_px", "visibility",
                          "left_knee_deg", "hip_x_px"], rows)


# ── 7. From positions to forces: differences, One-Euro, and the force formula ─────────────
def one_euro(xs, rate, mincutoff=1.0, beta=0.05, dcutoff=1.0):
    """The One-Euro filter as src/core/pose/one_euro_filter.py states it (Casiez et al. 2012)."""
    def alpha(fc):
        tau = 1 / (2 * math.pi * fc)
        return 1 / (1 + tau * rate)
    out, xp, dxh, xh = [], None, 0.0, None
    for x in xs:
        if xp is None:
            xh = x
        else:
            dx = (x - xp) * rate
            ad = alpha(dcutoff)
            dxh = ad * dx + (1 - ad) * dxh
            a = alpha(mincutoff + beta * abs(dxh))
            xh = a * x + (1 - a) * xh
        xp = x
        out.append(xh)
    return out


t = [s[1] for s in series]
hipx = [s[2] for s in series]
hipy = [s[3] for s in series]
ank = [s[4] for s in series]
leg_px = sorted(s[5] for s in series)[len(series) // 2]
# One-Euro on MediaPipe's normalised coordinates (the units the pipeline hands it), at the clip's rate
ank_n = [a / H for a in ank]
hip_n = [h / H for h in hipy]
ank_e = [a * H for a in one_euro(ank_n, FPS)]
ank_e4 = [a * H for a in one_euro(ank_n, FPS, beta=4.0)]
hip_e4 = [h * H for h in one_euro(hip_n, FPS, beta=4.0)]
K_DEFAULT = W / 100.0          # SpeedEstimator.calibrate: frame width = 100 m
K_BODY = leg_px / 1.0          # illustration: a hip-to-ankle length of 1.0 m
G, M = 9.81, 70.0
rows = []
for n in range(len(series)):
    v_raw = (ank[n] - ank[n - 1]) * FPS if n >= 1 else None
    v_e = (ank_e[n] - ank_e[n - 1]) * FPS if n >= 1 else None
    v_e4 = (ank_e4[n] - ank_e4[n - 1]) * FPS if n >= 1 else None
    a_raw = (hipy[n] - 2 * hipy[n - 1] + hipy[n - 2]) * FPS ** 2 if n >= 2 else None
    a_e4 = (hip_e4[n] - 2 * hip_e4[n - 1] + hip_e4[n - 2]) * FPS ** 2 if n >= 2 else None
    fd = (M * (G + a_e4 / K_DEFAULT)) / (M * G) if a_e4 is not None else None
    fb = (M * (G + a_e4 / K_BODY)) / (M * G) if a_e4 is not None else None
    fr = (M * (G + a_raw / K_BODY)) / (M * G) if a_raw is not None else None
    r = lambda v, d=1: "" if v is None else round(v, d)
    rows.append([series[n][0], round(t[n], 4), round(hipx[n], 1), round(ank[n], 1), round(ank_e[n], 1),
                 round(ank_e4[n], 1), r(v_raw), r(v_e), r(v_e4), r(a_raw, 0), r(a_e4, 0), r(fr, 2), r(fb, 2), r(fd, 2)])
print(f"  leg length median {leg_px:.1f} px -> {K_BODY:.1f} px/m; default {K_DEFAULT:.1f} px/m")
write("07-derivatives.csv", ["frame", "t_s", "hip_x_px", "ankle_height_px", "ankle_euro_default_px",
                             "ankle_euro_beta4_px", "ankle_v_raw_pxps", "ankle_v_euro_default_pxps",
                             "ankle_v_euro_beta4_pxps", "hip_a_raw_pxps2", "hip_a_euro_beta4_pxps2",
                             "fv_raw_body_scale_bw", "fv_body_scale_bw", "fv_default_scale_bw"], rows)

# ── 8. Sway in the set position: rambling and trembling (powell-start) ───────────────────
vi, frames = load("powell-start")
W, H, FPS = vi["width"], vi["height"], vi["fps"]
run = []
for p in frames:
    if p["poses"] and 178 <= p["frame"] <= 889:
        L = p["poses"][0]["landmarks"]
        run.append((p["frame"], p["timestamp"], (L[23]["x"] + L[24]["x"]) / 2 * W,
                    (1 - (L[23]["y"] + L[24]["y"]) / 2) * H))
# the set position: the stretch before the hip centre has moved 4 px from where the run began
x0 = sum(r[2] for r in run[:10]) / 10
still = []
for r in run:
    if abs(r[2] - x0) > 4:
        break
    still.append(r)
print(f"  set position: frames {still[0][0]}-{still[-1][0]} ({len(still)} frames)")


def gradient(v):
    n = len(v)
    return [v[1] - v[0]] + [(v[i + 1] - v[i - 1]) / 2 for i in range(1, n - 1)] + [v[-1] - v[-2]]


def interp(xs, xp, fp):
    out = []
    for x in xs:
        if x <= xp[0]:
            out.append(fp[0]); continue
        if x >= xp[-1]:
            out.append(fp[-1]); continue
        j = max(k for k in range(len(xp)) if xp[k] <= x)
        if xp[j] == x:
            out.append(fp[j]); continue
        out.append(fp[j] + (fp[j + 1] - fp[j]) * (x - xp[j]) / (xp[j + 1] - xp[j]))
    return out


def ramble(v):
    """stabilography.py: zero crossings of np.gradient are instant equilibrium points."""
    d = gradient(v)
    sb = [x < 0 for x in d]
    iep = [i for i in range(len(v) - 1) if sb[i] != sb[i + 1]]
    idx = list(range(len(v)))
    r = interp(idx, iep, [v[i] for i in iep]) if len(iep) >= 2 else v[:]
    return r, set(iep)


xs = [r[2] for r in still]
ys = [r[3] for r in still]
mx, my = sum(xs) / len(xs), sum(ys) / len(ys)
xs = [x - mx for x in xs]
ys = [y - my for y in ys]
rx, iepx = ramble(xs)
ry, iepy = ramble(ys)
rows = []
for i, r in enumerate(still):
    rows.append([r[0], round(r[1], 4), "position", round(xs[i], 2), round(ys[i], 2), "yes" if i in iepx else "no"])
    rows.append([r[0], round(r[1], 4), "rambling", round(rx[i], 2), round(ry[i], 2), "yes" if i in iepx else "no"])
    rows.append([r[0], round(r[1], 4), "trembling", round(xs[i] - rx[i], 2), round(ys[i] - ry[i], 2),
                 "yes" if i in iepx else "no"])
sd = lambda v: math.sqrt(sum(x * x for x in v) / len(v) - (sum(v) / len(v)) ** 2)
print(f"  sway sd x {sd(xs):.2f} px, rambling {sd(rx):.2f}, trembling {sd([a - b for a, b in zip(xs, rx)]):.2f};"
      f" {len(iepx)} equilibrium points in x")
write("07-sway.csv", ["frame", "t_s", "component", "fore_aft_px", "vertical_px", "equilibrium_point_x"], rows)

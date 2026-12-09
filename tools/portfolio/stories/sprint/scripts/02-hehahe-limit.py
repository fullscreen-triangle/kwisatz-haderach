"""Chapter 02 figures (hehahe): the ledger of the 9.57 s derivation, its pipeline, the stated
velocity profile against the Berlin splits, the drag-power bound, the leave-one-out table,
the claims tables, and the record's century.

Standard library only. Numbers are transcribed from the public hehahe repository
(upward/docs/hundred/limit/hundred-metres-limit-derivation.tex and sections/, and
upward/hundred/*.py); curves are computed from the equations stated there.

    python 02-hehahe-limit.py [path/to/hehahe]
"""
import csv
import math
import re
import sys
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent / "data"
HEHAHE = Path(sys.argv[1]) if len(sys.argv) > 1 else Path.home() / "Documents" / "physics" / "hehahe"


def write(name, header, rows):
    with open(DATA / name, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(rows)
    print(name, len(rows), "rows")


# 1. The ledger, as a waterfall of cumulative intervals ──────────────────────────────────
def waterfall(route, terms):
    out, acc = [], 0.0
    for term, value in terms:
        lo, hi = acc, acc + value
        out.append([route, term, round(value, 3), round(min(lo, hi), 3), round(max(lo, hi), 3)])
        acc = hi
    return out, acc


rows = []
r, total = waterfall("Step 4 (l. 302)", [("reaction", 0.145), ("0–30 m", 3.75), ("30–65 m", 2.81),
                                         ("65–100 m", 2.86), ("coupling +0.8(1−η)", 0.086),
                                         ("surface", -0.05)])
rows += r
print("Step 4 total", round(total, 3))
r, total = waterfall("kinematics.tex (l. 430)", [("reaction", 0.145), ("0–30 m", 3.75),
                                                 ("30–65 m", 2.81), ("65–100 m", 2.86)])
rows += r
print("kinematic total", round(total, 3))
r, total = waterfall("race-phases.tex (l. 328)", [("reaction", 0.145), ("0–30 m", 3.75),
                                                  ("30–65 m", 2.75), ("65–100 m", 2.85)])
rows += r
r, _ = waterfall("Step 3, first attempt (l. 276)", [("0–30 m", 3.75), ("30–65 m", 2.81),
                                                    ("65–100 m", 2.86), ("÷ η^0.8 as printed", 10.23 - 9.42)])
rows += r
rows.append(["boxed theorem (l. 330)", "9.57 ± 0.03", 9.57, 9.54, 9.60])
write("02-ledger.csv", ["route", "term", "value_s", "low_s", "high_s"], rows)

# 2. The derivation as a pipeline (one row per arrow) ────────────────────────────────────
edges = [
    ("C3 stride: L ≤ 2.6 L_leg, f ≤ 1/(t_c+t_f)", "Step 1: v_max = 2.77 × 4.50 = 12.47"),
    ("C4 power: v ≤ (2P/ρAC_d)^(1/3)", "Step 1: v_max = 2.77 × 4.50 = 12.47"),
    ("Step 1: v_max = 2.77 × 4.50 = 12.47", "Step 2: profile v(x), t_kin = 9.42"),
    ("Step 2: profile v(x), t_kin = 9.42", "Step 3: coupling Δt = 0.086"),
    ("C2 neural: t = 9.2 + 0.8(1−η)", "Step 3: coupling Δt = 0.086"),
    ("Step 3: coupling Δt = 0.086", "Step 4: 0.145 + 9.42 + 0.086 − 0.05 = 9.601"),
    ("reaction 0.145 s", "Step 4: 0.145 + 9.42 + 0.086 − 0.05 = 9.601"),
    ("surface −0.05 s (§8)", "Step 4: 0.145 + 9.42 + 0.086 − 0.05 = 9.601"),
    ("Step 4: 0.145 + 9.42 + 0.086 − 0.05 = 9.601", "Theorem: 9.57 ± 0.03 s"),
    ("Step 5: σ = 0.027 s", "Theorem: 9.57 ± 0.03 s"),
    ("C1 biochemical: t ≤ τ_PCr + σ = 10.0", "Theorem: 9.57 ± 0.03 s"),
]
write("02-pipeline.csv", ["source", "target"], edges)

# 3. The stated velocity profile (l. 261) against the Berlin segment speeds ───────────────
VMAX = 12.47


def v_model(x):
    if x <= 30:
        return VMAX * math.tanh(x / 25)
    if x <= 65:
        return VMAX
    return VMAX * math.exp(-(x - 65) / 80)


rows = []
for i in range(1, 401):
    x = i * 0.25
    rows.append(["stated profile v(x), l. 261", round(x, 2), round(v_model(x), 3)])
src = (HEHAHE / "upward/hundred/predictive_model_validation.py").read_text(encoding="utf-8")
block = src[src.index("BERLIN_2009_COMPLETE = {"):src.index("DISTANCES = ")]
for name in ("Bolt", "Gay", "Powell"):
    body = re.search(rf"'{name}': \{{(.*?)\n    \}}", block, re.S).group(1)
    s = [float(v) for v in re.findall(r"[0-9.]+", re.search(r"np\.array\(\[(.*?)\]\)", body).group(1))]
    for k in range(10):
        rows.append([f"Berlin splits, {name} (set A)", 10 * k + 5, round(10 / (s[k + 1] - s[k]), 3)])
write("02-profile.csv", ["series", "x_m", "v_ms"], rows)

# the integrals of Step 2, evaluated as written
seg2 = 35 / VMAX
seg3 = 80 / VMAX * (math.exp(35 / 80) - 1)
print("30-65 m:", round(seg2, 3), " 65-100 m as written:", round(seg3, 3),
      " speed at 100 m:", round(v_model(100), 2))
for eps in (1.0, 0.1, 0.01):
    seg1 = 25 / VMAX * (math.log(math.sinh(30 / 25)) - math.log(math.sinh(eps / 25)))
    print(f"0-30 m from x = {eps} m:", round(seg1, 3))
# start point at which the first integral equals 3.75 s
target = math.exp(math.log(math.sinh(1.2)) - 3.75 * VMAX / 25)
print("first integral = 3.75 s if started at x =", round(25 * math.asinh(target), 2), "m")

# 4. Drag power and the cube-root bound (dynamics.tex ll. 331-351, 406-425) ───────────────
rows = []
RHO = 1.2
for label, acd in (("drag, A·C_d = 0.45 × 0.9", 0.45 * 0.9), ("drag, A·C_d = 0.50 × 1.1", 0.50 * 1.1)):
    for i in range(0, 231):
        v = i * 0.1
        rows.append([label, round(v, 2), round(0.5 * RHO * acd * v ** 3, 1)])
    for p in (2200, 2500):
        print(label, "P =", p, "-> v =", round((2 * p / (RHO * acd)) ** (1 / 3), 2),
              "; drag at 12.47 m/s =", round(0.5 * RHO * acd * VMAX ** 3), "W")
for p in (2200, 2500):
    for i in range(0, 231, 5):
        rows.append([f"P_available = {p} W", round(i * 0.1, 2), p])
write("02-power.csv", ["series", "v_ms", "power_w"], rows)

# 5. Leave-one-out table, Berlin final (ll. 605-628) ──────────────────────────────────────
loocv = [("Bolt", 9.58, 9.57), ("Gay", 9.71, 9.73), ("Powell", 9.84, 9.81), ("Bailey", 9.93, 9.95),
         ("Thompson", 9.93, 9.91), ("Chambers", 10.00, 10.03), ("Burns", 10.00, 9.98),
         ("Patton", 10.34, 10.31)]
rows = [[a, act, pred, round(pred - act, 3)] for a, act, pred in loocv]
rmse = math.sqrt(sum((p - a) ** 2 for _, a, p in loocv) / len(loocv))
print("LOOCV RMSE recomputed:", round(rmse, 4))
write("02-loocv.csv", ["athlete", "actual_s", "predicted_s", "residual_s"], rows)

# 6. Claims stated in tables: model comparison (ll. 404-416), sensitivity (ll. 423-440) ───
rows = [
    ["Predicted limit by model (s)", "Energy-only", 9.2, 9.4],
    ["Predicted limit by model (s)", "Force–velocity", 8.8, 9.1],
    ["Predicted limit by model (s)", "Neural recruitment", 9.3, 9.6],
    ["Predicted limit by model (s)", "Oscillatory coupling", 9.54, 9.60],
    ["Δt100 for ±10 % (s)", "stride length L", -0.34, 0.34],
    ["Δt100 for ±10 % (s)", "stride frequency f", -0.32, 0.32],
    ["Δt100 for ±10 % (s)", "coupling η", -0.08, 0.08],
    ["Δt100 for ±10 % (s)", "τ_PCr", -0.05, 0.05],
    ["Δt100 for ±10 % (s)", "P_available", -0.12, 0.12],
]
write("02-claims.csv", ["table", "item", "low", "high"], rows)

# 7. A century of the 100 m (upward/hundred/historical_progression.py, ll. 26-78) ─────────
src = (HEHAHE / "upward/hundred/historical_progression.py").read_text(encoding="utf-8")


def arr(name):
    return [float(v) for v in re.findall(r"[0-9.]+", re.search(rf"{name} = np\.array\(\[(.*?)\]\)", src, re.S).group(1))]


wr_y, wr_t = arr("wr_years"), arr("wr_times")
ch_y, ch_t = arr("champ_years"), arr("champ_times")
rows = [[int(y), t, "world record"] for y, t in zip(wr_y, wr_t)]
rows += [[int(y), t, "championship winner"] for y, t in zip(ch_y, ch_t)]


def limit_model(y):
    return 10.0 if y < 1968 else 9.90 if y < 1988 else 9.75 if y < 2008 else 9.65 if y < 2009 else 9.57


rows += [[y, limit_model(y), "model limit (step function)"] for y in range(1912, 2024)]
write("02-history.csv", ["year", "time_s", "series"], rows)

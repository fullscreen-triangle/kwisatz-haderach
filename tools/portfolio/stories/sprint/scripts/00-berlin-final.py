"""Prologue figures: the Berlin final ten metres at a time, the two versions of the record's
split table, a ghost race between 9.58 and 10.78, and every number the programme called a limit.

Standard library only. The splits are parsed from the public hehahe repository
(upward/hundred/predictive_model_validation.py, BERLIN_2009_COMPLETE, called set A here, and
upward/hundred/biomechanical_parameter_validation.py, the profiles at its line ~247, set B).
Pass the hehahe checkout as the first argument if it is not at the default path.

    python 00-berlin-final.py [path/to/hehahe]
"""
import csv
import math
import re
import sys
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent / "data"
HEHAHE = Path(sys.argv[1]) if len(sys.argv) > 1 else Path.home() / "Documents" / "physics" / "hehahe"
DIST = [0, 10, 20, 30, 40, 50, 60, 70, 80, 90, 100]
SEGS = [f"{a}–{a + 10} m" for a in range(0, 100, 10)]


def write(name, header, rows):
    with open(DATA / name, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(rows)
    print(name, len(rows), "rows")


def nums(s):
    return [float(x) for x in re.findall(r"[-0-9.]+", s)]


# ── set A: BERLIN_2009_COMPLETE ───────────────────────────────────────────────────────────
src_a = (HEHAHE / "upward/hundred/predictive_model_validation.py").read_text(encoding="utf-8")
block = src_a[src_a.index("BERLIN_2009_COMPLETE = {"):src_a.index("DISTANCES = ")]
athletes = {}
for m in re.finditer(r"'(\w+)': \{(.*?)\n    \}", block, re.S):
    name, body = m.group(1), m.group(2)
    rec = {"splits": nums(re.search(r"np\.array\(\[(.*?)\]\)", body).group(1))}
    for key in ("reaction", "final_time", "height", "mass", "age"):
        rec[key] = float(re.search(rf"'{key}': ([0-9.]+)", body).group(1))
    athletes[name] = rec
assert len(athletes) == 8, athletes.keys()

rows = []
for place, (name, r) in enumerate(athletes.items(), start=1):
    s = r["splits"]
    for i in range(10):
        dt = s[i + 1] - s[i]
        rows.append([name, place, SEGS[i], DIST[i] + 5, round(s[i + 1], 2), round(dt, 2),
                     round(10 / dt, 2), r["reaction"], r["final_time"], r["height"], r["mass"],
                     int(r["age"])])
write("00-berlin-splits.csv",
      ["athlete", "place", "segment", "mid_m", "split_s", "segment_s", "velocity_ms",
       "reaction_s", "final_s", "height_m", "mass_kg", "age"], rows)

# ── set B: the profiles in biomechanical_parameter_validation.py ─────────────────────────
src_b = (HEHAHE / "upward/hundred/biomechanical_parameter_validation.py").read_text(encoding="utf-8")
b_sets = [nums(x) for x in re.findall(r"times_[123] = np\.array\(\[(.*?)\]\)", src_b)]
assert len(b_sets) == 3
rows = []
for name, sb in zip(["Bolt", "Gay", "Powell"], b_sets):
    for label, s in (("A (predictive_model_validation.py)", athletes[name]["splits"]),
                     ("B (biomechanical_parameter_validation.py)", sb)):
        for i in range(10):
            dt = s[i + 1] - s[i]
            rows.append([name, label, f"{name} · {label[0]}", SEGS[i], DIST[i] + 5,
                         round(s[i + 1], 2), round(10 / dt, 2)])
write("00-split-sets.csv",
      ["athlete", "split_set", "series", "segment", "mid_m", "split_s", "velocity_ms"], rows)

# ── ghost race: Bolt's set-A splits against the same race stretched to 10.78 s ───────────
# Distance at time t is a monotone cubic (Fritsch–Carlson) through the 11 split points.
# The 10.78 s runner is the same curve uniformly stretched in time by 10.78 / 9.58: a
# stated assumption, not a measurement of anyone.
bs = athletes["Bolt"]["splits"]


def pchip(xs, ys):
    n = len(xs)
    h = [xs[i + 1] - xs[i] for i in range(n - 1)]
    d = [(ys[i + 1] - ys[i]) / h[i] for i in range(n - 1)]
    m = [0.0] * n
    m[0], m[-1] = d[0], d[-1]
    for i in range(1, n - 1):
        if d[i - 1] * d[i] <= 0:
            m[i] = 0.0
        else:
            w1, w2 = 2 * h[i] + h[i - 1], h[i] + 2 * h[i - 1]
            m[i] = (w1 + w2) / (w1 / d[i - 1] + w2 / d[i])

    def f(x):
        i = max(0, min(n - 2, next((k for k in range(n - 1) if x <= xs[k + 1]), n - 2)))
        t = (x - xs[i]) / h[i]
        h00, h10 = 2 * t**3 - 3 * t**2 + 1, t**3 - 2 * t**2 + t
        h01, h11 = -2 * t**3 + 3 * t**2, t**3 - t**2
        y = h00 * ys[i] + h10 * h[i] * m[i] + h01 * ys[i + 1] + h11 * h[i] * m[i]
        dy = ((6 * t**2 - 6 * t) * ys[i] + (3 * t**2 - 4 * t + 1) * h[i] * m[i]
              + (-6 * t**2 + 6 * t) * ys[i + 1] + (3 * t**2 - 2 * t) * h[i] * m[i + 1]) / h[i]
        y = h00 * ys[i] + h10 * h[i] * m[i] + h01 * ys[i + 1] + h11 * h[i] * m[i + 1]
        return y, dy
    return f


bolt = pchip(bs, DIST)
k = 10.78 / 9.58
rows = []
t = 0.0
while t <= 10.78 + 1e-9:
    xb, vb = bolt(min(t, 9.58)) if t <= 9.58 else (100.0, float("nan"))
    xg, vg = bolt(t / k)
    vg /= k
    gap = (xb - xg) if t <= 9.58 else float("nan")
    rows.append([round(t, 2), "9.58 (Berlin splits)", round(xb, 2),
                 "" if math.isnan(vb) else round(vb, 2), "" if math.isnan(gap) else round(gap, 2)])
    rows.append([round(t, 2), "10.78 (same race, stretched)", round(xg, 2), round(vg, 2),
                 "" if math.isnan(gap) else round(gap, 2)])
    t += 0.02
write("00-ghost.csv", ["t_s", "runner", "x_m", "v_ms", "gap_m"], rows)

# ── every number the programme called a limit, in order of writing ────────────────────────
limits = [
    ("2025-09-26", "huygens", "berlin.md", "capacity integral", 9.18, 0.07),
    ("2025-09-26", "huygens", "biochemical-oscillatory-coupling.tex", "oscillatory decoupling", 9.18, 0.12),
    ("2025-10-08", "hehahe", "hundred-berlin-metres.tex", "extreme value (stated)", 9.56, 0.0),
    ("2025-10-08", "hehahe", "hundred-berlin-metres.tex", "95% lower bound (stated)", 9.49, 0.0),
    ("2026-01-25", "hehahe", "race-phases.tex", "phase sum", 9.50, 0.0),
    ("2026-01-25", "hehahe", "race-phases.tex", "phase sum + precision", 9.57, 0.07),
    ("2026-01-25", "hehahe", "hundred-metres-limit-derivation.tex", "figure caption: physical laws", 9.27, 0.15),
    ("2026-01-25", "hehahe", "hundred-metres-limit-derivation.tex", "Step 4 arithmetic", 9.601, 0.0),
    ("2026-01-25", "hehahe", "hundred-metres-limit-derivation.tex", "boxed theorem", 9.57, 0.03),
]
rows = []
for i, (date, repo, f, method, v, s) in enumerate(limits, start=1):
    w = s if s else 0.004  # a point without a stated uncertainty is drawn as a short tick
    rows.append([i, date, repo, f, f"{i}. {method}", v, round(v - w, 3), round(v + w, 3),
                 "stated ±" if s else "point value"])
rows.append([len(limits) + 1, "2009-08-16", "record", "", f"{len(limits) + 1}. the record itself",
             9.58, 9.576, 9.584, "point value"])
write("00-limits.csv", ["order", "date", "repo", "file", "method", "value_s", "low_s", "high_s",
                        "kind"], rows)

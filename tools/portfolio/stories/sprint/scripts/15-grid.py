"""Chapter 15 figures: a synthetic Continental-European grid frequency, the swing equation's
answer to a lost power station, and the structure function that lets a hum track measure
its own noise.

All synthetic. The grid model is the one the geocoder's tests use: an AR(1) process about
50 Hz with a 300 s correlation time and a 20 mHz standard deviation, sampled once a second.
No historical grid record is reproduced. Standard library only.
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


TAU, SIGMA = 300.0, 20.0  # s, mHz


def ar1(n, seed, dt=1.0):
    rng = random.Random(seed)
    a = math.exp(-dt / TAU)
    s = SIGMA * math.sqrt(1 - a * a)
    x = rng.gauss(0, SIGMA)
    out = []
    for _ in range(n):
        out.append(x)
        x = a * x + s * rng.gauss(0, 1)
    return out


# 1. Two synthetic hours, three realisations -------------------------------------------
rows = []
stats = {}
for label, seed in (("A", 1501), ("B", 1502), ("C", 1503)):
    x = ar1(7200, seed)
    steps = [0.0] + [x[i] - x[i - 1] for i in range(1, len(x))]
    stats[label] = (math.sqrt(sum(v * v for v in x) / len(x)),
                    sum(abs(s) for s in steps[1:]) / (len(x) - 1), min(x), max(x))
    for t, (d, st) in enumerate(zip(x, steps)):
        band = "within ±20 mHz" if abs(d) <= 20 else ("20 to 50 mHz" if abs(d) <= 50 else "beyond 50 mHz")
        rows.append([label, t, round(t / 60, 3), round(d, 2), round(st, 2), band])
write("15-grid.csv", ["realisation", "t_s", "minute", "deviation_mhz", "step_mhz", "band"], rows)
for k, v in stats.items():
    print("realisation", k, "rms %.1f mHz, mean |step| %.2f mHz, range %.1f .. %.1f" % v)

# 2. The swing equation after the loss of 1 % of generation -----------------------------
# 2H/f0 df/dt = (Pm - Pe)/S - D (f - f0)/f0 ;  primary control: Tg dPm/dt = -(1/R) df/f0 - Pm
# Per-unit on the system's rating S. Illustrative parameters, not a model of any real event.
F0 = 50.0
DP = 0.01        # lost generation, per unit
D = 1.0          # load damping, per unit power per unit frequency
INV_R = 2.3      # governor gain, per unit power per unit frequency
TG = 6.0         # governor time constant, s
rows = []
for case, H, gain in (("H = 2 s", 2.0, INV_R), ("H = 4 s", 4.0, INV_R), ("H = 6 s", 6.0, INV_R),
                      ("H = 4 s, no primary control", 4.0, 0.0)):
    df = 0.0     # per unit
    pm = 0.0     # extra mechanical power, per unit
    dt = 0.001
    t = 0.0
    nadir = 0.0
    for i in range(int(60 / dt) + 1):
        rocof = (pm - DP - D * df) / (2 * H)          # per unit per second
        if i % 50 == 0:
            rows.append([case, round(t, 2), round(df * F0 * 1000, 2), round(rocof * F0 * 1000, 2),
                         round(pm * 100, 3)])
        nadir = min(nadir, df)
        dpm = (-gain * df - pm) / TG
        df += rocof * dt
        pm += dpm * dt
        t += dt
    print(case, "nadir %.0f mHz, final %.0f mHz, initial RoCoF %.0f mHz/s" %
          (nadir * F0 * 1000, df * F0 * 1000, -DP / (2 * H) * F0 * 1000))
write("15-swing.csv", ["case", "t_s", "deviation_mhz", "rocof_mhz_s", "reserve_pct"], rows)

# 3. Structure function: how far the grid moves in L seconds, and what a noisy track adds ---
x = ar1(40000, 1599)
# a hum track: Hann-weighted 4 s frame averages of the 1 s record plus 3 mHz frame noise
rng = random.Random(1598)
w = [math.sin(math.pi * (i + 0.5) / 4) ** 2 for i in range(4)]
ws = sum(w)
track = [sum(w[j] * x[i + j] for j in range(4)) / ws + rng.gauss(0, 3.0) for i in range(len(x) - 4)]


def rms_change(series, lag):
    n = len(series) - lag
    return math.sqrt(sum((series[i + lag] - series[i]) ** 2 for i in range(n)) / n)


rows = []
lags = list(range(1, 61)) + list(range(62, 301, 2)) + list(range(305, 1201, 5))
for L in lags:
    theory = math.sqrt(2 * SIGMA ** 2 * (1 - math.exp(-L / TAU)))
    rows.append([L, "grid, theory", round(theory, 3)])
    rows.append([L, "grid, one realisation", round(rms_change(x, L), 3)])
    rows.append([L, "hum track (4 s frames, 3 mHz noise)", round(rms_change(track, L), 3)])
write("15-structure.csv", ["lag_s", "series", "rms_change_mhz"], rows)
d4, d8 = rms_change(track, 4) ** 2, rms_change(track, 8) ** 2
print("frame noise estimate sqrt(D(4) - D(8)/2) = %.2f mHz (true 3)" % math.sqrt(d4 - d8 / 2))

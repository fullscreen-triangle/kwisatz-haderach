"""Chapter 16 figures: where mains flicker lands when a camera samples it.

alias(f, r) = |f - r round(f / r)| for flicker f = 2 f_grid; the exposure's sinc attenuation;
the alias as the grid wanders; and the stripes a rolling shutter draws. Public physics,
standard library only. The readability guard is two bins of an 8 s Welch window (0.25 Hz)
from 0 Hz and from r/2, as the image reader of the programme declares.
"""
import csv
import math
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent / "data"
GUARD = 0.25


def write(name, header, rows):
    with open(DATA / name, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(rows)
    print(name, len(rows), "rows")


def alias(f, r):
    return abs(f - r * round(f / r))


def readable(a, r):
    return GUARD <= a <= r / 2 - GUARD


NAMED = {23.976: "film (NTSC pull-down)", 24.0: "film", 25.0: "PAL / European TV", 29.97: "NTSC TV",
         30.0: "30 fps", 48.0: "48 fps", 50.0: "PAL / European TV", 59.94: "NTSC TV", 60.0: "60 fps",
         100.0: "high speed", 120.0: "high speed"}

# 1. Alias against frame rate, 10 to 130 fps ------------------------------------------
rows = []
rates = [round(10 + 0.05 * i, 3) for i in range(int(120 / 0.05) + 1)] + list(NAMED)
for r in sorted(set(rates)):
    for g in (50, 60):
        a = alias(2 * g, r)
        rows.append([r, f"{g} Hz grid", 2 * g, round(a, 4), round(a / (r / 2), 4),
                     "readable" if readable(a, r) else "unreadable",
                     NAMED.get(r, "sweep")])
write("16-alias.csv", ["frame_rate_fps", "grid", "flicker_hz", "alias_hz", "alias_over_nyquist",
                       "reading", "standard"], rows)
for r in (23.976, 24, 25, 29.97, 30, 48, 50, 59.94, 60):
    print(r, [round(alias(2 * g, r), 3) for g in (50, 60)])

# 2. Alias over grid frequency and frame rate -----------------------------------------
rows = []
for i in range(0, 201):
    g = round(45 + 0.1 * i, 2)
    for j in range(0, 221):
        r = round(20 + 0.2 * j, 2)
        a = alias(2 * g, r)
        rows.append([g, r, round(a, 3), "readable" if readable(a, r) else "unreadable"])
write("16-alias-map.csv", ["grid_hz", "frame_rate_fps", "alias_hz", "reading"], rows)

# 3. Exposure attenuation |sinc(2 f_g e)| ----------------------------------------------
NAMED_SHUTTER = {1 / 2000: "1/2000", 1 / 1000: "1/1000", 1 / 500: "1/500", 1 / 250: "1/250",
                 1 / 200: "1/200", 1 / 150: "1/150", 1 / 125: "1/125", 1 / 120: "1/120",
                 1 / 100: "1/100", 1 / 60: "1/60", 1 / 50: "1/50", 1 / 30: "1/30", 1 / 25: "1/25"}


def sinc(x):
    return 1.0 if x == 0 else math.sin(math.pi * x) / (math.pi * x)


rows = []
exps = [10 ** (-3.4 + 2.0 * i / 599) for i in range(600)] + list(NAMED_SHUTTER)
for e in sorted(exps):
    for g in (50, 60):
        rows.append([round(e * 1000, 4), NAMED_SHUTTER.get(e, ""), f"{g} Hz grid",
                     round(abs(sinc(2 * g * e)), 4)])
write("16-exposure.csv", ["exposure_ms", "shutter", "grid", "attenuation"], rows)
for e, lab in NAMED_SHUTTER.items():
    print(lab, round(abs(sinc(100 * e)), 3), round(abs(sinc(120 * e)), 3))

# 4. The alias while a 50 Hz grid wanders ----------------------------------------------
rows = []
for r in (24.0, 25.0, 29.97, 30.0, 50.0, 59.94, 60.0):
    for i in range(-100, 101):
        d = i * 2.0  # mHz
        a = alias(2 * (50 + d / 1000), r)
        rows.append([d, f"{r:g} fps", round(a * 1000, 2), "readable" if readable(a, r) else "unreadable"])
write("16-wander-alias.csv", ["deviation_mhz", "frame_rate", "alias_mhz", "reading"], rows)

# 5. Rolling-shutter stripes at 25 fps under 50 Hz light ------------------------------
# 1080 rows read out in 1/50 s (line period 18.5 us), 1/250 s exposure, 10 % modulation.
# Every fourth frame of 20 s; rows in bins of 10. Three panels side by side on one axis.
ROWS, READOUT, R, EXPO, M = 1080, 1 / 50, 25.0, 1 / 250, 0.10
TL = READOUT / ROWS
att = abs(sinc(100 * EXPO))
rows = []
for p, dmhz in enumerate((0.0, 30.0, -30.0)):
    f = 2 * (50 + dmhz / 1000)
    for k in range(125):
        n = 4 * k
        for b in range(108):
            j = 10 * b + 5
            t = n / R + j * TL + EXPO / 2
            inten = 1 + M * att * math.cos(2 * math.pi * f * t)
            rows.append([p * 140 + k, n, round(n / R, 2), j, round(inten, 4), f"{dmhz:+.0f} mHz"])
write("16-rolling.csv", ["panel_x", "frame", "time_s", "row", "intensity", "deviation"], rows)
print("band period", 1 / (100 * TL), "rows; bands per frame", 100 * READOUT)

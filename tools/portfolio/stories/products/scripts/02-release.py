"""Chapter 02 figures: the release boundary and the retention-factor module, re-computed.

1. A reading v ± u on a quantity respect touches the cells of [v - u, v + u]; a holder's policy
   widens it to blocks of `coarsen` cells and declines it if what would be excluded,
   log2(full / remaining), passes the budget in bits. The sweep is the book's: one reading at
   k = 4.52 on the demo's retention-factor respect (0 to 20 in cells of 0.05), for a range of
   uncertainties, coarsenings and budgets.
2. The demo's only module computes k = (tR - t0) / t0 and propagates first-order uncertainty,
   u_k^2 = (u_tR / t0)^2 + (tR u_t0 / t0^2)^2, as its manifest and source state. The grid of
   retention and hold-up times is the book's; the module's own three cases are marked.
Standard library only.
"""
import csv
import math
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent / "data"
RES, N = 0.05, 400


def write(name, header, rows):
    with open(DATA / name, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(rows)
    print(name, len(rows), "rows")


def cell(x):
    return math.floor(x / RES + 1e-9)


def touched(v, u):
    a, b = cell(v - u), cell(v + u)
    return max(0, a), min(N - 1, b)


def coarsen(a, b, k):
    return (a // k) * k, min(N - 1, (b // k + 1) * k - 1)


# 1. The release boundary ------------------------------------------------------------
rows = []
V = 4.52
for i in range(1, 201):
    u = round(0.0025 * i, 4)              # 0.0025 to 0.5
    a, b = touched(V, u)
    for k in (1, 2, 4, 8, 16, 32):
        a2, b2 = coarsen(a, b, k)
        n = b2 - a2 + 1
        bits = math.log2(N / n)
        for budget in (3, 5, 8):
            rows.append([u, f"{k}", f"{budget} bits", b - a + 1, n, round(bits, 4),
                         "released" if bits <= budget + 1e-9 else "declined"])
write("02-boundary.csv", ["uncertainty", "coarsen", "budget", "cells_read", "cells_released", "bits", "outcome"], rows)
# The smallest block that lets a reading pass a 3-bit budget: n >= 400 / 2^3 = 50 cells.
print("cells needed under 3 bits:", math.ceil(N / 2 ** 3), "; under 8 bits:", math.ceil(N / 2 ** 8))

# 2. The retention-factor module ------------------------------------------------------
CASES = {(5.0, 1.0, 0.01, 0.01), (2.5, 1.25, 0.0, 0.0)}
rows = []
for i in range(0, 55):
    tr = round(1.5 + 0.25 * i, 2)        # 1.5 to 15 min
    for j in range(0, 29):
        t0 = round(0.6 + 0.05 * j, 2)    # 0.6 to 2.0 min
        for u_tr in (0.01, 0.02):
            u_t0 = 0.01
            if tr < t0:
                continue
            k = (tr - t0) / t0
            uk = math.sqrt((u_tr / t0) ** 2 + (tr * u_t0 / t0 ** 2) ** 2)
            if k + uk >= 20:
                continue
            a, b = touched(k, uk)
            n = b - a + 1
            bits = math.log2(N / n)
            a2, b2 = coarsen(a, b, 2)
            rows.append([tr, t0, f"{u_tr} min", round(k, 4), round(uk, 5), str(n) if n < 8 else "8 or more",
                         round(bits, 4), "released" if bits <= 8 else "declined",
                         round(math.log2(N / (b2 - a2 + 1)), 4), "grid"])
for tr, t0, u_tr, u_t0 in sorted(CASES):
    k = (tr - t0) / t0
    uk = math.sqrt((u_tr / t0) ** 2 + (tr * u_t0 / t0 ** 2) ** 2)
    a, b = touched(k, uk)
    n = b - a + 1
    a2, b2 = coarsen(a, b, 2)
    rows.append([tr, t0, f"{u_tr} min", round(k, 4), round(uk, 5), str(n), round(math.log2(N / n), 4),
                 "released" if math.log2(N / n) <= 8 else "declined", round(math.log2(N / (b2 - a2 + 1)), 4), "module case"])
    print("case", tr, t0, "k", k, "u_k", uk)
write("02-module.csv", ["tR_min", "t0_min", "u_tR", "k", "u_k", "cells_touched", "bits", "budget_8_coarsen_1",
                        "bits_coarsen_2", "row"], rows)

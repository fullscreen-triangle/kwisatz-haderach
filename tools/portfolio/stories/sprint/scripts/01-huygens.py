"""Chapter 01 figures (huygens): the 9.18 s capacity integral rebuilt from its stated inputs,
Table 4.1 as intervals, a Kuramoto synchronisation sweep, the barrier formula's family of
solutions, the coupling table, and the elite coherence trace.

Standard library only. Everything here is computed from equations and numbers stated in the
public huygens repository (docs/ocillations/applications/sprint-running/); nothing is a
measurement. Run from anywhere:  python 01-huygens.py
"""
import cmath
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


# 1. The capacity integral, rebuilt from berlin.md §5.1's stated inputs ─────────────────
# t = t30 + (50 m at v_max from 30 to 80 m) + (80-100 m with speed falling linearly in
# distance from v_max to v_max (1 - loss)). The reconstruction is this book's; the input
# ranges are the chapter's: 0-30 m in 3.8-4.1 s, 12.8-13.2 m/s, velocity loss under 5 %.
rows = []
for i in range(16):
    t30 = 3.80 + 0.02 * i
    for j in range(9):
        vmax = 12.80 + 0.05 * j
        for loss_pct in range(0, 6):
            v_end = vmax * (1 - loss_pct / 100)
            if loss_pct == 0:
                t_last = 20 / vmax
            else:  # v linear in x: integral of dx / v = L ln(v0 / v1) / (v0 - v1)
                t_last = 20 * math.log(vmax / v_end) / (vmax - v_end)
            t100 = t30 + 50 / vmax + t_last
            rows.append([round(t30, 2), round(vmax, 2), loss_pct, round(t100, 3),
                         "within 9.18 ± 0.07" if abs(t100 - 9.18) <= 0.07 else "outside"])
write("01-capacity.csv", ["t30_s", "vmax_ms", "loss_pct", "t100_s", "band"], rows)

# 2. Table 4.1 of berlin.md, current elite against the stated theoretical maximum ────────
table = [
    ("Glycolytic ATP (mmol/kg/min)", 100, 120, 190, 210),
    ("PCr system (mmol/kg/s)", 15, 18, 20, 22),
    ("Neural frequency (Hz)", 80, 120, 120, 140),
    ("Motor-unit recruitment (%)", 85, 90, 95, 98),
    ("Power output (W/kg)", 25, 28, 31, 33),
]
rows = []
for system, a, b, c, d in table:
    rows.append([system, "current elite", a, b])
    rows.append([system, "theoretical maximum", c, d])
write("01-table41.csv", ["system", "level", "low", "high"], rows)

# 3. Kuramoto: N phase oscillators, Gaussian natural frequencies (sigma = 1) ─────────────
# d theta_i/dt = omega_i + K r sin(psi - theta_i)   (mean-field form of the sum)
# Critical coupling for this frequency density: K_c = 2 / (pi g(0)) = 2 sqrt(2 pi) / pi.
rng = random.Random(1665)  # the year Huygens saw two pendulum clocks synchronise
N, DT, T_END = 300, 0.05, 50.0
omega = [rng.gauss(0.0, 1.0) for _ in range(N)]
theta0 = [rng.uniform(0, 2 * math.pi) for _ in range(N)]
rows = []
for kk in range(0, 17):
    K = 0.25 * kk
    th = list(theta0)
    step = 0
    while step * DT <= T_END + 1e-9:
        z = sum(cmath.exp(1j * x) for x in th) / N
        r, psi = abs(z), cmath.phase(z)
        if step % 10 == 0:
            t = step * DT
            rows.append([K, round(t, 2), round(r, 4), "late (t ≥ 30 s)" if t >= 30 else "early"])
        # Heun step
        k1 = [omega[i] + K * r * math.sin(psi - th[i]) for i in range(N)]
        mid = [th[i] + DT * k1[i] for i in range(N)]
        z2 = sum(cmath.exp(1j * x) for x in mid) / N
        r2, psi2 = abs(z2), cmath.phase(z2)
        th = [th[i] + 0.5 * DT * (k1[i] + omega[i] + K * r2 * math.sin(psi2 - mid[i]))
              for i in range(N)]
        step += 1
write("01-kuramoto.csv", ["K", "t", "r", "stage"], rows)
print("K_c =", 2 * math.sqrt(2 * math.pi) / math.pi)

# 4. The barrier formula t = tau ln(C0 / C_crit): which (tau, ratio) give 9.18 ± 0.12 s ──
rows = []
for i in range(60):
    tau = 1.0 + i * (39.0 / 59)
    for j in range(60):
        ratio = 1.05 + j * (1.95 / 59)
        t = tau * math.log(ratio)
        rows.append([round(tau, 3), round(ratio, 4), round(t, 3),
                     "9.18 ± 0.12 s" if abs(t - 9.18) <= 0.12 else "other"])
write("01-barrier.csv", ["tau_s", "ratio", "t_barrier_s", "band"], rows)

# 5. The coupling table of biochemical-oscillatory-coupling.tex (ll. 214-219) ────────────
coupling = [
    ("Molecular–cellular", (0.82, 0.04), (0.67, 0.08), 0.95),
    ("Cellular–tissue", (0.78, 0.06), (0.61, 0.12), 0.92),
    ("Tissue–organ", (0.85, 0.03), (0.73, 0.09), 0.96),
    ("Organ–system", (0.91, 0.02), (0.81, 0.07), 0.98),
]
rows = []
for pair, (e, es), (s, ss), th in coupling:
    rows.append([pair, "elite (± SD)", e, round(e - es, 3), round(e + es, 3)])
    rows.append([pair, "sub-elite (± SD)", s, round(s - ss, 3), round(s + ss, 3)])
    rows.append([pair, "theoretical maximum", th, round(th - 0.003, 3), round(th + 0.003, 3)])
write("01-coupling.csv", ["pair", "level", "value", "low", "high"], rows)

# 6. Psi_elite(t) = 0.94 exp(-t / 12.3) cos(2 pi 0.8 t + 0.15), with its envelope ─────────
rows = []
for i in range(0, 601):
    t = i * 0.02
    env = 0.94 * math.exp(-t / 12.3)
    rows.append([round(t, 2), "Psi_elite(t)", round(env * math.cos(2 * math.pi * 0.8 * t + 0.15), 4)])
    rows.append([round(t, 2), "envelope 0.94 exp(-t/12.3)", round(env, 4)])
write("01-psi.csv", ["t_s", "series", "value"], rows)

"""Chapter 04 figures (homo-veloce): the stride model's curves for three bodies, its race
profile, its force-velocity-power line, and the environmental solver's wind and altitude
corrections.

Standard library only. The equations are transcribed from the public homo-veloce
repository (src/modeling/biomechanical/stride_model.py and
src/data_processing/solver_framework.py, commit bf60fbf); the repository holds no data, so
everything here is the model evaluated on a grid. The three bodies are inputs, not athletes.

    python 04-homo-veloce.py
"""
import csv
import math
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent / "data"
BODIES = [("170 cm, 68 kg", 170.0, 68.0), ("180 cm, 75 kg (default)", 180.0, 75.0),
          ("195 cm, 94 kg", 195.0, 94.0)]


def write(name, header, rows):
    with open(DATA / name, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(rows)
    print(name, len(rows), "rows")


class Stride:
    """StrideModel, ll. 67-297, without numpy."""

    def __init__(self, h_cm, m):
        self.h_cm, self.h, self.m = h_cm, h_cm / 100, m

    def length(self, v):
        L = self.h * (1.35 + 0.08 * v * (1 - math.exp(-v / 12)))
        if v > 10.5:
            L *= 1.0 - 0.01 * (v - 10.5)
        return L

    def fmax(self):
        return 4.8 - max(0.0, (self.h_cm - 180) * 0.01)

    def freq(self, v):
        return min(max(v / self.length(v), 3.8), self.fmax())

    def contact(self, v):
        return min(max(0.200 * math.exp(-0.15 * v) + 0.085, 0.085), 0.200)

    def forces(self, v):
        fh = max(0.0, self.m * 23.0 * (1 - v / 12))
        return 2.2 * self.m * 9.81, fh, fh * self.contact(v), fh * v

    def cost(self, v):
        L, f = self.length(v), v / self.length(v)
        if f > self.fmax():
            L = v / self.fmax()
        return 1.0 + 0.15 * (L / (0.53 * self.h) - 2.5) ** 2

    def vmax(self, iterations=5):
        v = 10.0
        for _ in range(iterations):
            L = self.length(v)
            area = 0.25 * self.h ** 0.725 * self.m ** 0.425
            drag = 0.5 * 1.225 * 0.9 * area * v ** 2
            cap = self.m * 23.0 * (1 - v / 12)
            if v / L > self.fmax():
                v = self.fmax() * L
            elif cap < drag:
                v *= 0.98
            else:
                v *= 1.02
        return v

    def vmax_exact(self):
        """Where force capacity equals drag (bisection), the frequency ceiling permitting."""
        area = 0.25 * self.h ** 0.725 * self.m ** 0.425
        lo, hi = 5.0, 12.0
        for _ in range(60):
            v = 0.5 * (lo + hi)
            ok = self.m * 23.0 * (1 - v / 12) >= 0.5 * 1.225 * 0.9 * area * v ** 2
            ok = ok and v / self.length(v) <= self.fmax()
            lo, hi = (v, hi) if ok else (lo, v)
        return lo


rows = []
for label, h, m in BODIES:
    s = Stride(h, m)
    for i in range(0, 91):
        v = 3.0 + 0.1 * i
        _, fh, imp, p = s.forces(v)
        rows.append([label, round(v, 2), round(s.length(v), 3), round(v / s.length(v), 3),
                     round(s.freq(v), 3), round(s.contact(v) * 1000, 1), round(fh, 1),
                     round(p, 1), round(s.cost(v), 4)])
write("04-stride.csv", ["body", "v_ms", "length_m", "freq_raw_hz", "freq_clipped_hz", "contact_ms",
                        "f_horizontal_n", "power_w", "cost_factor"], rows)

# race profile: v(t) = vmax (1 - exp(-(t - 0.15)/1.0)), 10 ms grid, trapezoidal distance
rows = []
RUNS = [(f"{label} · 5 iterations (as coded)", h, m, 5) for label, h, m in BODIES]
RUNS += [(f"{label} · balance solved exactly", h, m, 0) for label, h, m in BODIES]
for label, h, m, n_it in RUNS:
    s = Stride(h, m)
    vm = s.vmax(n_it) if n_it else s.vmax_exact()
    t, x, v_prev = 0.15, 0.0, 0.0
    finish = None
    while x < 100:
        t_next = t + 0.01
        v = vm * (1 - math.exp(-(t_next - 0.15) / 1.0))
        x_next = x + 0.5 * (v + v_prev) * 0.01
        if x_next >= 100:
            finish = t + (100 - x) / (x_next - x) * 0.01
        t, x, v_prev = t_next, x_next, v
        if round(t * 100) % 5 == 0 or finish:
            rows.append([label, round(t, 2), round(min(x, 100), 2), round(v, 3),
                         round(s.length(v), 3) if v > 0 else "", round(vm, 3)])
    print(label, "vmax", round(vm, 3), "finish", round(finish, 3))
write("04-race.csv", ["body", "t_s", "x_m", "v_ms", "length_m", "vmax_ms"], rows)

# force-velocity: F = F0 (1 - v/v0), F0 = 8 N/kg x 75 kg, v0 = 12 m/s; P = F v
rows = []
F0, V0 = 8.0 * 75, 12.0
for i in range(0, 121):
    v = i * 0.1
    F = F0 * (1 - v / V0)
    rows.append([round(v, 2), round(F, 1), round(F * v, 1)])
write("04-fv.csv", ["v_ms", "force_n", "power_w"], rows)

# environment: wind dt = a w (1 - b|w|); altitude dt = t_sea k (1 - exp(-g M h / R T))
rows = []
for event, a, b in (("100 m", 0.055, 0.03), ("200 m", 0.09, 0.04)):
    for i in range(0, 81):
        w = -4.0 + 0.1 * i
        rows.append([event, round(w, 2), round(a * w * (1 - b * abs(w)), 4),
                     "record-legal" if w <= 2.0 else "over +2.0 m/s"])
write("04-wind.csv", ["event", "wind_ms", "gain_s", "legality"], rows)
rows = []
for event, t_sea, k in (("100 m", 10.0, 0.03), ("200 m", 20.0, 0.025), ("400 m", 45.0, 0.018)):
    for i in range(0, 51):
        alt = i * 50.0
        ratio = math.exp(-9.81 * 0.02896 * alt / (8.31446 * 293.15))
        rows.append([event, alt, round(ratio, 4), round(t_sea * k * (1 - ratio), 4)])
write("04-altitude.csv", ["event", "altitude_m", "density_ratio", "gain_s"], rows)
w = 0.9
print("+0.9 m/s at 100 m:", round(0.055 * w * (1 - 0.03 * w), 4))

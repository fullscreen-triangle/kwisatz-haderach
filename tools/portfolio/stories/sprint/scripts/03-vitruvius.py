"""Chapter 03 figures (Vitruvius): closed-but-incoherent circuits regenerated with the
repository's seed, the reflex loop's latency budget and the strata, the Thelen (2003) muscle
curves, the minimum-jerk swing, and what a shoe pod can know about force.

Standard library only. The coherence sweep re-implements group C1 of the public
hehahe/musculo-skeletal/python/validate_coherence.py (seed 20260819) without importing it,
because the repository's results/ folder is gitignored; every other table is computed from
equations stated in vitruvius/hill.py, vitruvius/gait_dynamics.py and the language
specification. No personal recording is read.  Run from anywhere:  python 03-vitruvius.py
"""
import csv
import math
import random
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent / "data"
G = 9.81


def write(name, header, rows):
    with open(DATA / name, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(rows)
    print(name, len(rows), "rows")


# 1. Closure is not coherence: group C1, regenerated ─────────────────────────────────────
# A five-compartment circulation c0 -> c1 -> c2 -> c3 -> c4 -> c0 with a parallel route
# c0 -> p0 -> c2 whose delay differs from c0 -> c1 -> c2 by `mismatch`. The margin is minus
# the largest delay disagreement between two directed simple routes joining one pair.
RNG = random.Random(20260819)


def simple_paths(adj, src, dst):
    out = []

    def walk(node, seen):
        if node == dst and len(seen) > 1:
            out.append(seen)
            return
        for nxt in adj.get(node, []):
            if nxt not in seen:
                walk(nxt, seen + (nxt,))
    walk(src, (src,))
    return out


def margin(elements):
    adj, delay = {}, {}
    for (a, b, d) in elements:
        adj.setdefault(a, []).append(b)
        delay[(a, b)] = d
    verts = sorted({a for a, _, _ in elements} | {b for _, b, _ in elements})
    worst = 0.0
    for a in verts:
        for b in verts:
            if a == b:
                continue
            lats = [sum(delay[(p[i], p[i + 1])] for i in range(len(p) - 1))
                    for p in simple_paths(adj, a, b)]
            if len(lats) >= 2:
                worst = max(worst, max(lats) - min(lats))
    return -worst


rows = []
for i in range(200):
    candidate = RNG.uniform(4e-3, 30e-3)
    mism = RNG.choice([0.0, 0.0, candidate])
    names = ["c0", "c1", "c2", "c3", "c4"]
    els = []
    for k in range(4):
        d = RNG.uniform(2e-3, 12e-3)
        RNG.uniform(0.5, 3.0)  # gain: drawn by the original, irrelevant to delay
        els.append((names[k], names[k + 1], d))
    els.append(("c4", "c0", RNG.uniform(4e-3, 10e-3)))
    base = els[0][2] + els[1][2]
    els += [("c0", "p0", base / 2), ("p0", "c2", base / 2 + mism)]
    loop = sum(e[2] for e in els[:5])
    m = margin(els)
    rows.append([i + 1, "closed", "coherent" if m >= -1e-12 else "incoherent",
                 round(-m * 1000, 3), round(loop * 1000, 2)])
inc = [r for r in rows if r[2] == "incoherent"]
print("incoherent:", len(inc), "worst ms:", max(r[3] for r in rows),
      "smallest nonzero ms:", min(r[3] for r in inc))
write("03-coherence.csv", ["circuit", "closure", "coherence", "disagreement_ms", "loop_ms"], rows)

# 2. The reflex loop's latency budget (spec. §strata) and the three strata ───────────────
rows = [
    ["reflex loop, upper limb", "spindle mechanotransduction", 1, 5],
    ["reflex loop, upper limb", "afferent conduction", 5, 15],
    ["reflex loop, upper limb", "monosynaptic delay", 0.5, 1],
    ["reflex loop, upper limb", "efferent conduction", 5, 15],
    ["reflex loop, upper limb", "neuromuscular transmission", 0.5, 1],
    ["reflex loop, upper limb", "excitation–contraction coupling", 10, 20],
    ["reflex loop, upper limb", "sum, upper limb (stated)", 22, 57],
    ["reflex loop, upper limb", "measured, upper limb", 30, 40],
    ["reflex loop, lower limb", "sum, lower limb (stated)", 32, 72],
    ["reflex loop, lower limb", "measured, lower limb", 40, 50],
    ["strata (ms)", "reflex stratum", 30, 100],
    ["strata (ms)", "spinal stratum", 200, 1000],
    ["strata (ms)", "supraspinal stratum", 1000, 5000],
]
write("03-latency.csv", ["group", "component", "low_ms", "high_ms"], rows)

# 3. Thelen (2003) curves with the parameters in hill.py (a generic unit, not a named muscle)
GAMMA, KPE, EPSM0, AF, FMLEN = 0.45, 5.0, 0.6, 0.25, 1.4
EPST0, KTTOE, FTTOE = 0.04, 3.0, 0.33
EPSTTOE = 0.99 * EPST0 * math.e ** 3 / (1.66 * math.e ** 3 - 0.67)
KTLIN = 0.67 / (EPST0 - EPSTTOE)


def fv(vbar, a):
    """Forward force-velocity, v in units of v_max (negative = shortening), fl = 1."""
    if vbar <= 0:
        num = AF * a * (4 * vbar + (3 * a + 1))
        den = -4 * vbar + AF * (3 * a + 1)
    else:
        k = 3 * a * FMLEN - 3 * a + FMLEN - 1
        num = a * (AF * k + 8 * vbar * FMLEN * (AF + 1))
        den = AF * k + 8 * vbar * (AF + 1)
    return num / den


rows = []
for i in range(0, 161):
    lb = 0.4 + i * 0.01
    rows.append(["active force–length", "normalised fibre length", round(lb, 3),
                 round(math.exp(-(lb - 1) ** 2 / GAMMA), 4)])
    fpe = 0.0 if lb <= 1 else (math.exp(KPE * (lb - 1) / EPSM0) - 1) / (math.exp(KPE) - 1)
    rows.append(["passive force–length", "normalised fibre length", round(lb, 3), round(fpe, 4)])
for a in (1.0, 0.5, 0.2):
    for i in range(0, 151):
        vb = -1.0 + i * 0.01
        # the shortening branch reaches zero force at v = -(0.25 + 0.75 a) v_max
        if vb < -(0.25 + 0.75 * a):
            continue
        rows.append([f"force–velocity, a = {a}", "fibre velocity / v_max", round(vb, 3),
                     round(fv(vb, a), 4)])
for i in range(0, 121):
    eps = i * 0.0005
    if eps <= EPSTTOE:
        f = FTTOE / (math.exp(KTTOE) - 1) * (math.exp(KTTOE * eps / EPSTTOE) - 1)
    else:
        f = KTLIN * (eps - EPSTTOE) + FTTOE
    rows.append(["tendon toe and linear region", "tendon strain", round(eps, 4), round(f, 4)])
write("03-thelen.csv", ["curve", "axis", "x", "force_norm"], rows)

# 4. Minimum jerk: x = xi + dx (10 s^3 - 15 s^4 + 6 s^5), s = t / D ──────────────────────
rows = []
D, DX = 1.0, 1.0
for i in range(0, 201):
    s = i / 200
    x = DX * (10 * s ** 3 - 15 * s ** 4 + 6 * s ** 5)
    v = DX / D * (30 * s ** 2 - 60 * s ** 3 + 30 * s ** 4)
    a = DX / D ** 2 * (60 * s - 180 * s ** 2 + 120 * s ** 3)
    j = DX / D ** 3 * (60 - 360 * s + 360 * s ** 2)
    rows.append([round(s, 3), round(x, 5), round(v, 5), round(a, 5), round(j, 4)])
print("peak/mean speed:", max(r[2] for r in rows) / 1.0)
write("03-minjerk.csv", ["s", "position", "speed", "acceleration", "jerk"], rows)

# 5. What a shoe pod can know: impulse-momentum and the spring-mass geometry ─────────────
# Nominal runner, stated in the chapter: m = 75 kg, L0 = 0.95 m. Grid of speeds and contact
# times; step period from a step frequency that rises with speed (2.6 + 0.12 v steps/s,
# a nominal choice). Over one step (one contact) F_mean tc = m g t_step, so
# F_mean / mg = t_step / tc (exact); F_peak = (pi/2) F_mean (half-sine);
# stance drop dy = F_peak tc^2 / (m pi^2) - g tc^2 / 8 (half-sine); leg compression
# dL = dy + L0 (1 - cos theta), theta = asin(v tc / 2 L0); k_vert = F_peak/dy,
# k_leg = F_peak/dL.
M, L0 = 75.0, 0.95
rows = []
for iv in range(0, 19):
    v = 4.0 + 0.5 * iv
    step_f = 2.6 + 0.12 * v
    t_step = 1 / step_f
    for ic in range(0, 15):
        tc = 0.080 + 0.010 * ic
        if tc >= 0.9 * t_step:
            continue
        # impulse-momentum over one step (one contact): F_mean tc = m g t_step
        fmean_bw = t_step / tc
        fpeak_bw = math.pi / 2 * fmean_bw
        fpeak = fpeak_bw * M * G
        dy = fpeak * tc ** 2 / (M * math.pi ** 2) - G * tc ** 2 / 8
        ratio = v * tc / (2 * L0)
        if ratio >= 1 or dy <= 0:
            continue
        dl = dy + L0 * (1 - math.cos(math.asin(ratio)))
        tf = t_step - tc
        rows.append([v, round(tc * 1000), round(tc / t_step, 3), round(fmean_bw, 3),
                     round(fpeak_bw, 3), round(dy * 100, 2), round(dl * 100, 2),
                     round(fpeak / dy / 1000, 1), round(fpeak / dl / 1000, 1),
                     round(G * tf ** 2 / 8 * 100, 2)])
write("03-podforce.csv", ["speed_ms", "contact_ms", "contact_fraction", "fmean_bw", "fpeak_bw", "stance_drop_cm",
                          "leg_compression_cm", "k_vert_kn_m", "k_leg_kn_m", "flight_rise_cm"], rows)

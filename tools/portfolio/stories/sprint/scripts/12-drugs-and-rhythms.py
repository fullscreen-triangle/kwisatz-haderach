"""Chapter 12 figures: drugs in a running body and the phase-locking of rhythms (mekaneck).

Standard library only. Sources, per table:

  12-clearance.csv   the well-stirred liver of monograph/chapters/ch12_pharmacology.tex:559-564
                     (Q_H = 90 L/h at rest) under the regime modifiers of ch12:605-614.
  12-pk-tests.csv    the 33 pharmacokinetic tests committed in nebuchadnezzar,
                     crown-prince/publication/validation/validation_pharmacokinetics.json (read from
                     the local checkout; public on GitHub).
  12-muscle.csv      force-length and force-velocity of ch06_musculoskeletal_derivation.tex:416-473.
                     Breakpoints follow the monograph's own panel (figures/musculo-skeletal-derivation/
                     panel3_muscle_mechanics.png); a/F0 = 0.25 is the literature value that panel uses.
  12-phases.csv      illustration only: phase differences drawn from von Mises distributions whose mean
                     resultant length equals each PLV in the 400 m table of
                     docs/perception/anthropometric-cardiac-oscillations.tex:798-812.
  12-kuramoto.csv    the Kuramoto model of mekaneck/src/common.py:135-162 (N oscillators, frequencies
                     ~ N(10 Hz, 2 Hz)), integrated in the rotating frame; regimes by common.py:26-28,174-185.
  12-ki.csv          the antidepressant binding table of mekaneck/src/pharmacology/run_pharmacology_validation.py:44-123.
  12-composition.csv chatelier/validation/results/algebra_results.json (type-averaged test).
"""
import csv
import json
import math
import random
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent / "data"
NEB = Path("C:/Users/kunda/Documents/systems/nebuchadnezzar")
MEK = Path("C:/Users/kunda/Documents/systems/mekaneck")


def write(name, header, rows):
    with open(DATA / name, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(rows)
    print(name, len(rows), "rows")


# 1. Hepatic clearance across cardiovascular regimes ---------------------------------------
regimes = [("rest", 1.0), ("submaximal exercise", 0.5), ("maximal exercise", 0.2),
           ("compensated heart failure", 0.6), ("hypovolaemia", 0.3)]
rows = []
for name, qr in regimes:
    qh = 90.0 * qr
    for j in range(81):
        cl_int = 10 ** (0 + 4 * j / 80)       # f_u * CL_int, 1 .. 10,000 L/h
        cl = qh * cl_int / (qh + cl_int)
        cl_rest = 90.0 * cl_int / (90.0 + cl_int)
        e = cl / qh
        cls = "capacity-limited (E < 0.3)" if e < 0.3 else "flow-limited (E > 0.7)" if e > 0.7 else "intermediate"
        rows.append([name, qr, round(qh, 1), round(math.log10(cl_int), 3), round(cl_int, 2), round(cl, 3),
                     round(e, 4), round(cl / cl_rest, 4), round(cl_rest / cl, 3), cls])
write("12-clearance.csv", ["regime", "QH_ratio", "QH_L_per_h", "log10_fuCLint", "fuCLint_L_per_h", "CLH_L_per_h",
                           "extraction", "CL_over_rest", "half_life_factor", "class"], rows)

# 2. The 33 PK tests ---------------------------------------------------------------------
tests = json.loads((NEB / "crown-prince/publication/validation/validation_pharmacokinetics.json")
                   .read_text(encoding="utf-8"))["tests"]
rows = []
for t in tests:
    n = t["name"]
    fam = ("bioavailability" if n.startswith("oral_bio") else "volume of distribution" if n.startswith("Vd") or "K_p" in n or "Kp" in n
           else "half-life" if n.startswith("t_half") else "Michaelis-Menten" if n.startswith("michaelis")
           else "clearance" if "CL" in n or "clearance" in n.lower() or "GFR" in n or "PAH" in n or "inulin" in n
           else "dosing" if any(k in n for k in ("AUC", "Css", "loading")) else "other")
    if "predicted_CL_human_L_per_h" in t:      # allometric test: a range, plotted at its midpoint
        p, o = float(t["predicted_CL_human_L_per_h"]), sum(t["expected_range_L_per_h"]) / 2
        err, units = abs(p - o) / o, "L/h"
    elif isinstance(t.get("predicted"), (int, float)):
        p, o = float(t["predicted"]), float(t["observed"])
        err, units = t.get("rel_error", t.get("abs_error", 0.0)), t.get("units", "")
    else:                                      # a categorical test (stereoselectivity): no number to plot
        rows.append([n, "other", "", "", "", "", "", "", "passed" if t["passed"] else "failed"])
        continue
    lp = round(math.log10(p), 4) if p > 0 else ""
    lo = round(math.log10(o), 4) if o > 0 else ""
    rows.append([n, fam, p, o, lp, lo, round(float(err), 4), units, "passed" if t["passed"] else "failed"])
write("12-pk-tests.csv", ["test", "family", "predicted", "observed", "log10_predicted", "log10_observed",
                          "error", "units", "result"], rows)


# 3. The sprinter's muscle curves --------------------------------------------------------
def rho(L):
    if L <= 1.27 or L >= 3.65:
        return 0.0
    if L < 1.67:
        return (L - 1.27) / 0.40
    if L <= 2.25:
        return 1.0
    return (3.65 - L) / 1.40


A_F0 = 0.25
rows = []
for i in range(61):
    L = 1.0 + 3.0 * i / 60
    for j in range(21):
        v = j / 20
        fv = (1 - v) / (1 + v / A_F0)
        F = rho(L) * fv
        zone = "ascending limb" if 1.27 < L < 1.67 else "plateau" if 1.67 <= L <= 2.25 else \
            "descending limb" if 2.25 < L < 3.65 else "no overlap"
        rows.append([round(L, 3), v, round(fv, 4), round(F, 4), round(F * v, 4), zone])
write("12-muscle.csv", ["sarcomere_um", "v_over_vmax", "F_velocity", "F_over_F0", "power_over_F0vmax", "zone"], rows)


# 4. What a PLV looks like ---------------------------------------------------------------
def a1(k):   # mean resultant length of a von Mises distribution, I1(k)/I0(k)
    s0 = s1 = 0.0
    term0, term1 = 1.0, k / 2
    for m in range(60):
        s0 += term0
        s1 += term1
        term0 *= (k / 2) ** 2 / ((m + 1) ** 2)
        term1 *= (k / 2) ** 2 / ((m + 1) * (m + 2))
    return s1 / s0


def kappa_for(R):
    lo, hi = 0.0, 50.0
    for _ in range(80):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if a1(mid) < R else (lo, mid)
    return (lo + hi) / 2


levels = [("gamma (40 Hz)", 40.0, 16.84, 0.71, "17:1", "neural"), ("beta (20 Hz)", 20.0, 8.42, 0.79, "8:1", "neural"),
          ("alpha (10 Hz)", 10.0, 4.21, 0.76, "4:1", "neural"), ("respiratory (0.42 Hz)", 0.42, 0.18, 0.68, "1:6", "body"),
          ("gait (3.34 Hz)", 3.34, 1.41, 0.78, "7:5", "body"), ("stance (1.67 Hz)", 1.67, 0.70, 0.82, "2:3", "body")]
rng = random.Random(1201)
rows = []
for name, f, ratio, plv, rat, grp in levels:
    k = kappa_for(plv)
    for i in range(400):
        # Best-Fisher sampler for the von Mises distribution
        tau = 1 + math.sqrt(1 + 4 * k * k)
        rr = (tau - math.sqrt(2 * tau)) / (2 * k)
        r = (1 + rr * rr) / (2 * rr)
        while True:
            u1, u2, u3 = rng.random(), rng.random(), rng.random()
            z = math.cos(math.pi * u1)
            fz = (1 + r * z) / (r + z)
            c = k * (r - fz)
            if c * (2 - c) - u2 > 0 or math.log(c / u2) + 1 - c >= 0:
                break
        th = math.copysign(math.acos(fz), u3 - 0.5)
        rad = 0.55 + 0.45 * rng.random()
        rows.append([name, grp, f, ratio, plv, rat, round(math.degrees(th), 2),
                     round(rad * math.cos(th), 4), round(rad * math.sin(th), 4)])
write("12-phases.csv", ["level", "group", "freq_Hz", "ratio_to_cardiac", "PLV", "rational", "phase_diff_deg",
                        "x", "y"], rows)


# 5. Kuramoto: coupling against coherence ---------------------------------------------------
def regime(R):
    return "phase-locked (R >= 0.95)" if R >= 0.95 else "coherent (R >= 0.8)" if R >= 0.8 else \
        "turbulent (R <= 0.3)" if R <= 0.3 else "aperture-dominated (R <= 0.5)" if R <= 0.5 else "cascade"


rows = []
N, SIG = 200, 2.0 * 2 * math.pi
for seed in range(3):
    rng = random.Random(1250 + seed)
    om = [rng.gauss(0, SIG) for _ in range(N)]
    for kk in range(0, 41):
        K = kk * 1.0
        th = [rng.uniform(0, 2 * math.pi) for _ in range(N)]
        dt, Rs = 0.002, []
        for step in range(3000):
            cx = sum(math.cos(x) for x in th) / N
            sy = sum(math.sin(x) for x in th) / N
            R = math.hypot(cx, sy)
            psi = math.atan2(sy, cx)
            if step >= 2000:
                Rs.append(R)
            th = [x + dt * (w + K * R * math.sin(psi - x)) for x, w in zip(th, om)]
        Rm = sum(Rs) / len(Rs)
        rows.append([seed + 1, K, round(Rm, 4), regime(Rm)])
write("12-kuramoto.csv", ["run", "K_per_s", "R", "regime"], rows)
print("Kc (Gaussian, Kuramoto) =", round(SIG * math.sqrt(8 / math.pi), 2), "s^-1")

# 6. Antidepressant binding profiles -----------------------------------------------------
drugs = {
    "fluoxetine": ("SSRI", "monopole", {"SERT": 0.8, "5HT2C": 72, "NET": 370, "DAT": 3600}, 0.62, 4),
    "sertraline": ("SSRI", "monopole", {"SERT": 0.29, "DAT": 25, "NET": 420, "5HT2C": 2200}, 0.63, 4),
    "escitalopram": ("SSRI", "monopole", {"SERT": 1.1, "NET": 7800, "DAT": 27400}, 0.63, 3),
    "paroxetine": ("SSRI", "monopole", {"SERT": 0.13, "NET": 40, "DAT": 490, "mACh": 108}, 0.61, 4),
    "venlafaxine": ("SNRI", "dipole", {"SERT": 8.9, "NET": 1060, "DAT": 9300}, 0.64, 4),
    "duloxetine": ("SNRI", "dipole", {"SERT": 0.8, "NET": 7.5, "DAT": 240}, 0.62, 4),
    "desvenlafaxine": ("SNRI", "dipole", {"SERT": 40.2, "NET": 558.4}, 0.59, 4),
    "amitriptyline": ("TCA", "quadrupole", {"SERT": 4.3, "NET": 35, "H1": 1.1, "mACh": 18, "alpha1": 27}, 0.63, 4),
    "imipramine": ("TCA", "quadrupole", {"SERT": 1.4, "NET": 37, "H1": 11, "mACh": 46, "alpha1": 32}, 0.60, 5),
    "clomipramine": ("TCA", "quadrupole", {"SERT": 0.28, "NET": 38, "H1": 31, "mACh": 37, "alpha1": 39}, 0.62, 5),
    "nortriptyline": ("TCA", "quadrupole", {"SERT": 18, "NET": 4.4, "H1": 10, "mACh": 37, "alpha1": 55}, 0.59, 5),
}
rows = []
for d, (cls, ap, tg, resp, onset) in drugs.items():
    for t, ki in tg.items():
        rows.append([d, cls, ap, t, ki, round(math.log10(ki), 3), "below 100 nM" if ki < 100 else "100 nM or above",
                     resp, onset])
write("12-ki.csv", ["drug", "class", "aperture", "target", "Ki_nM", "log10_Ki_nM", "strength", "response_rate",
                    "onset_weeks"], rows)

# 7. The composition law against its rivals ----------------------------------------------
alg = json.loads((MEK / "chatelier/validation/results/algebra_results.json").read_text(encoding="utf-8"))
rows = []
for reg, d in alg["checks"]["type_averaged_test"].items():
    for law, v in d["laws"].items():
        rows.append([reg, law.replace("_", " "), round(v["pearson_r"], 4), round(v["rmse"], 4),
                     round(d["type_separation_eta"], 5)])
write("12-composition.csv", ["regime", "law", "pearson_r", "rmse", "type_separation_eta"], rows)

"""Chapter 09 figures: Borgia's ladders and the links they need.

Every table is computed here, standard library only. The models are the ones committed in the borgia repository
(``docs/publications/categorical-ladder/categorical-ladder.tex``: composition, circulation, uniformity, the two
sensitivities) and in the chromatography extension (``src/dcat_ap_plus_chromatography/ladder.py``: the contact
ladder, ported line for line; ``docs/notebooks/src/14-contact-ladder.py`` and ``17-computing-steps.py``: the
flow-rate test and the computing steps). Retention data are the RepoRT extracts committed beside the notebooks
(datasets 0187-0196, CC BY-SA 4.0; Kretschmer et al., Nature Methods 21, 153-155, 2024).

  09-elution.csv     four analytes of the explainer's hero figure moving through a column under one program,
                     solved by the ported ladder (exact retention times checked against the explainer's).
  09-ladders.csv     the explainer's linear and derived (circuit) presets, rung by rung, with the composite.
  09-sensitivity.csv the gain in composite power from improving each rung by 0.01, additively and in
                     proportion to its headroom (the paper's Propositions "additive" and "proportional").
  09-rings.csv       circulation per rung and uniformity of the paper's eight rings and substitution series,
                     with 3,000 random six-rung cycles drawn by the book (illustrative).
  09-flow.csv        the book's refit of the flow-rate test: per compound, contact numbers fitted at three
                     flows and retention predicted at the others, against the affine-in-1/F baseline.
  09-baselines.csv   the full analysis's documented errors (results/flow-rates.json), every model and design.
  09-completion.csv  notebook 17's computing steps on ten RepoRT runs, one row per attempted step.
  09-links.csv       the compound chain and the hub identifiers it links out to, with licences (explainer).
"""

import csv
import math
import random
from itertools import pairwise
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent / "data"
CHR = Path.home() / "Documents/bioinformatics/borgia/dcat-ap-plus-chromatography/docs/notebooks/data/report"


def write(name, header, rows):
    with open(DATA / name, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(header)
        w.writerows(rows)
    print(name, len(rows))


# ------------------------------------------------------------------ the contact ladder (port of ladder.py)
CAP = 700.0


class Program:
    def __init__(self, times, fractions):
        self.times, self.fractions = list(times), list(fractions)

    def fraction(self, t):
        ts, fs = self.times, self.fractions
        if t < ts[0]:
            return fs[0]
        for (a, fa), (b, fb) in pairwise(zip(ts, fs)):
            if a <= t < b:
                return fa + (fb - fa) * (t - a) / (b - a)
        return fs[-1]


def factor(lnk, s, phi, ref=0.5):
    return math.exp(lnk - s * (phi - ref))


def segment_crossing(start, end, low, slope, remaining):
    rate = math.exp(min(low, CAP))
    if rate == 0.0:
        return 0.0, math.nan
    if slope == 0:
        if rate * (end - start) >= remaining:
            return remaining, start + remaining / rate
        return rate * (end - start), math.nan
    growth = slope * (end - start)
    total = math.inf if growth > CAP else rate * math.expm1(growth) / slope
    if total >= remaining:
        if slope > 0:
            x = math.log(slope * remaining) - min(low, CAP)
            return remaining, start + (x + math.log1p(math.exp(-x)) if x > 0 else math.log1p(math.exp(x))) / slope
        return remaining, start + math.log1p(slope * remaining / rate) / slope
    return total, math.nan


def elute(program, lnk, s, t0, dwell=0.0, ref=0.5):
    """Exact (t_R, nu_R, phi_e) for a piecewise-linear program: ladder.elute, line for line."""
    knots = [(t + dwell) / t0 for t in program.times]
    values = program.fractions
    low_s = -lnk - s * ref
    remaining, y = 1.0, None
    segments = []
    if knots[0] > 0:
        segments.append((0.0, knots[0], values[0], values[0]))
    for (a, fa), (b, fb) in pairwise(zip(knots, values)):
        if b > a and b > 0:
            start = max(a, 0.0)
            segments.append((start, b, fa + (fb - fa) * (start - a) / (b - a), fb))
    segments.append((max(knots[-1], 0.0), math.inf, values[-1], values[-1]))
    for start, end, f0, f1 in segments:
        slope = 0.0 if math.isinf(end) else s * (f1 - f0) / (end - start)
        used, crossing = segment_crossing(start, end, low_s + s * f0, slope, remaining)
        if not math.isnan(crossing):
            y = crossing
            break
        remaining -= used
    if y is None:
        return math.inf, math.inf, values[-1]
    nu = y + 1
    tr = nu * t0
    return tr, nu, program.fraction(tr - t0 - dwell)


def linear_gradient(phi0, g, lnk, s, ref=0.5):
    b = s * g
    k0 = factor(lnk, s, phi0, ref)
    y = math.log1p(b * k0) / b
    return 1 + y, phi0 + g * y


# ----------------------------------------------------------------------------- 1. hero elution figure
hero = Program((0, 2, 17, 20), (0.05, 0.05, 0.999, 0.999))
T0, TD = 0.735, 1.0
ANALYTES = {"A": (1, 12), "B": (3, 12), "C": (3, 6), "D": (5, 12)}
EXPECT = {"A": 11.391498557441967, "B": 14.03019258367006, "C": 15.383609244051172, "D": 16.665131071163778}
rows = []
for name, (lnk, s) in ANALYTES.items():
    tr, nu, phi = elute(hero, lnk, s, T0, TD)
    print(f"{name}: tR {tr:.9f} (explainer {EXPECT[name]:.9f}), column volumes {nu:.4f}, phi_e {phi:.4f}")
    # trajectory: xi(y) = integral of 1/k(phi_p(y t0 - tD)) dy, nu = y + xi; fine trapezoid in y
    dy = 0.0005
    y, xi, last_t = 0.0, 0.0, -1.0
    while xi < 1.0:
        phi_here = hero.fraction(y * T0 - TD)
        t = (y + xi) * T0
        if t - last_t >= 0.1:
            k = factor(lnk, s, phi_here)
            rows.append([f"{name}: ln k(0.5) = {lnk}, S = {s}", round(t, 3), round(xi, 5), round(phi_here, 4),
                         round(math.log10(k), 4), round(1 / (1 + k), 6), round(tr, 4)])
            last_t = t
        rate = 1 / factor(lnk, s, phi_here)
        rate2 = 1 / factor(lnk, s, hero.fraction((y + dy) * T0 - TD))
        xi += 0.5 * (rate + rate2) * dy
        y += dy
    rows.append([f"{name}: ln k(0.5) = {lnk}, S = {s}", round(tr, 3), 1.0, round(phi, 4),
                 round(math.log10(factor(lnk, s, phi)), 4), round(1 / (1 + factor(lnk, s, phi)), 6), round(tr, 4)])
write("09-elution.csv", ["analyte", "t_min", "position", "phi_at_band", "log10_k", "speed", "t_R"], rows)

nu, phi = linear_gradient(0.05, (0.95 - 0.05) / 15 * T0, 3.0, 12.0)
print("closed form check (explainer: 0.6970029985 at 15.6713 column volumes):", round(phi, 10), round(nu, 4))

# ----------------------------------------------------------------------- 2. ladders and 3. sensitivity
PRESETS = [
    ("P450 cycle, linear (artefact plan)", "linear", [0.62, 0.55, 0.48, 0.41], 0.95),
    ("two strong rungs", "linear", [0.9, 0.8], 0.95),
    ("one inert rung", "linear", [0.7, 0.0, 0.6], 0.85),
    ("PX-a, four steps", "linear", [0.45, 0.30, 0.55, 0.20], 0.80),
    ("circuit R = 2, 1, 1; R_M = 1", "derived", None, 0.80),
    ("circuit R = 8, 1, 1; R_M = 1", "derived", None, 0.90),
]
CIRCUITS = {"circuit R = 2, 1, 1; R_M = 1": ([2, 1, 1], 1), "circuit R = 8, 1, 1; R_M = 1": ([8, 1, 1], 1)}
lad_rows, sens_rows = [], []
for name, kind, pis, target in PRESETS:
    if pis is None:
        rs, rm = CIRCUITS[name]
        pis = [r / (sum(rs[i:]) + rm) for i, r in enumerate(rs)]
        print(name, [round(p, 4) for p in pis], "composite", 1 - rm / (sum(rs) + rm),
              "control coefficients", [round(r / (sum(rs) + rm), 4) for r in rs])
    q = 1.0
    lad_rows.append([name, kind, 0, 0.0, 0.0, target, ""])
    for j, p in enumerate(pis):
        q *= 1 - p
        lad_rows.append([name, kind, j + 1, p, round(1 - q, 6), target, ""])
    composite = 1 - q
    verdict = "meets the target" if composite >= target - 1e-12 else "subfloor"
    for r in lad_rows:
        if r[0] == name:
            r[6] = verdict
    print(f"{name}: composite {composite:.6f}, target {target}, {verdict}, shortfall {max(0, target - composite):.4f}")
    for j, p in enumerate(pis):
        add = q / (1 - p) if p < 1 else float("nan")  # dP/dpi_j = prod_{k != j}(1 - pi_k)
        without = 1 - q / (1 - p)
        survives = "target still met without it" if without >= target - 1e-12 else "target lost without it"
        sens_rows.append([name, j + 1, p, "additive: +0.01 to the rung", round(0.01 * add, 6), round(without, 6), survives])
        sens_rows.append([name, j + 1, p, "proportional: +1 % of the rung's headroom", round(0.01 * (1 - p) * add, 6),
                          round(without, 6), survives])
write("09-ladders.csv", ["ladder", "kind", "rung", "power", "composite_so_far", "target", "verdict"], lad_rows)
write("09-sensitivity.csv", ["ladder", "rung", "power", "improvement", "gain", "composite_without_rung", "if_removed"],
      sens_rows)

# --------------------------------------------------------------------------------------------- 4. rings


def rho_u(p):
    rho = -sum(math.log(1 - x) for x in p)
    m = sum(p) / len(p)
    sd = math.sqrt(sum((x - m) ** 2 for x in p) / len(p))
    return rho, (max(0.0, 1 - sd / m) if m > 0 else 0.0)


RINGS = [
    ("benzene", "aromatic", [0.5] * 6), ("naphthalene", "aromatic", [0.5] * 10),
    ("pyridine", "aromatic", [0.5, 0.5, 0.62, 0.5, 0.5, 0.5]),
    ("pyrimidine", "aromatic", [0.5, 0.62, 0.5, 0.62, 0.5, 0.5]),
    ("pyrazine", "aromatic", [0.62, 0.5, 0.5, 0.62, 0.5, 0.5]),
    ("triazine", "aromatic", [0.62, 0.5, 0.62, 0.5, 0.62, 0.5]),
    ("cyclohexane", "saturated", [0.33] * 6), ("cyclopentane", "saturated", [0.33] * 5),
    ("cyclobutane", "saturated", [0.3] * 4),
]
rows = []
for name, cls, p in RINGS:
    rho, u = rho_u(p)
    print(f"{name:13} n {len(p):2} rho {rho:.3f} rho/n {rho / len(p):.3f} u {u:.3f}")
    rows.append([name, cls, len(p), round(rho, 4), round(rho / len(p), 4), round(u, 4)])
rng = random.Random(9)
for _ in range(3000):
    p = [rng.uniform(0.05, 0.8) for _ in range(6)]
    rho, u = rho_u(p)
    rows.append(["random six-rung cycle", "random (book)", 6, round(rho, 4), round(rho / 6, 4), round(u, 4)])
write("09-rings.csv", ["ring", "class", "n", "rho", "rho_per_rung", "uniformity"], rows)

# equal composite power, different uniformity: the paper's remark, re-drawn by the book
diff = 0
for _ in range(4000):
    a = [rng.uniform(0.05, 0.9) for _ in range(4)]
    q = math.prod(1 - x for x in a)
    b = [rng.uniform(0.05, 0.9) for _ in range(3)]
    last = 1 - q / math.prod(1 - x for x in b)
    if 0 < last < 1:
        b.append(last)
        diff += abs(rho_u(a)[1] - rho_u(b)[1]) > 1e-9
print("book's own draw: equal composite, different uniformity", diff, "of 4000 (paper: 2755 of 4000, own construction)")

# ------------------------------------------------------------------------------------- 5. flow refit
datasets = {}
with open(CHR / "datasets.csv", encoding="utf-8") as fh:
    for r in csv.DictReader(fh):
        datasets[r["dataset"]] = r
progs = {}
with open(CHR / "programs.csv", encoding="utf-8") as fh:
    for r in csv.DictReader(fh):
        progs.setdefault(r["dataset"], []).append((float(r["time"]), float(r["fraction"])))
prog = Program([t for t, _ in progs["0187"]], [f for _, f in progs["0187"]])
print("program 0187", progs["0187"])
series = {}
with open(CHR / "flow-series.csv", encoding="utf-8") as fh:
    for r in csv.DictReader(fh):
        d = datasets[r["dataset"]]
        mode = "pos" if d["name"].endswith("_pos") else "neg"
        series.setdefault((r["compound"], mode), {})[float(d["flow_rate"])] = float(r["retention_time"])
FLOWS = (0.2, 0.25, 0.3, 0.35, 0.4)
positive = {c: v for (c, m), v in series.items() if m == "pos" and all(f in v for f in FLOWS)}
rep = [abs(series[(c, "pos")][f] - series[(c, "neg")][f]) * 60 for (c, m) in series if m == "pos"
       for f in FLOWS if (c, "neg") in series and f in series[(c, "neg")] and f in series[(c, "pos")]]
rep.sort()
print(len(positive), "compounds at all five flows; replicate median", rep[len(rep) // 2], "mean", sum(rep) / len(rep), len(rep))
V0 = 0.2205
GRID_A = [-4 + i for i in range(17)]
GRID_S = [1 + i * 29 / 14 for i in range(15)]


def fit(runs):
    """Grid start, then Levenberg-Marquardt with central differences (ladder.fit_contact_numbers)."""
    obs = [r[2] for r in runs]

    def res(a, s):
        return [elute(prog, a, s, t0, td)[0] - o for (t0, td, _), o in zip(runs, obs)]

    def cost(a, s):
        return sum(x * x for x in res(a, s))

    a, s = min(((a, s) for a in GRID_A for s in GRID_S), key=lambda p: cost(*p))
    c = cost(a, s)
    damping = 1e-3
    for _ in range(60):
        r = res(a, s)
        h = 1e-5
        ja = [(x - y) / (2 * h) for x, y in zip(res(a + h, s), res(a - h, s))]
        js = [(x - y) / (2 * h) for x, y in zip(res(a, s + h), res(a, s - h))]
        n11 = sum(x * x for x in ja)
        n12 = sum(x * y for x, y in zip(ja, js))
        n22 = sum(y * y for y in js)
        g1 = -sum(x * y for x, y in zip(ja, r))
        g2 = -sum(x * y for x, y in zip(js, r))
        m11 = n11 + damping * (n11 + 1e-12)
        m22 = n22 + damping * (n22 + 1e-12)
        det = m11 * m22 - n12 * n12
        if det == 0:
            break
        da = (g1 * m22 - n12 * g2) / det
        ds = (m11 * g2 - n12 * g1) / det
        ta, ts = a + da, max(s + ds, 1e-6)
        tc = cost(ta, ts)
        if tc < c:
            a, s, c, damping = ta, ts, tc, damping / 3
            if max(abs(da), abs(ds)) < 1e-10:
                break
        else:
            damping *= 4
            if damping > 1e8:
                break
    return a, s


def affine(xs, ys):
    n = len(xs)
    mx, my = sum(xs) / n, sum(ys) / n
    b = sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / sum((x - mx) ** 2 for x in xs)
    return my - b * mx, b


DESIGNS = {"interpolation (fit 0.20, 0.30, 0.40)": ((0.2, 0.3, 0.4), (0.25, 0.35), 0.05),
           "extrapolation (fit 0.20, 0.25, 0.30)": ((0.2, 0.25, 0.3), (0.35, 0.4), 0.0)}
rows = []
for design, (train, test, vd) in DESIGNS.items():
    errs = {f: ([], []) for f in test}
    for comp in sorted(positive, key=int):
        v = positive[comp]
        a, s = fit([(V0 / f, vd / f, v[f]) for f in train])
        icpt, slope = affine([1 / f for f in train], [v[f] for f in train])
        for f in test:
            tr, nu, phi = elute(prog, a, s, V0 / f, vd / f)
            el = (tr - v[f]) * 60
            ea = (icpt + slope / f - v[f]) * 60
            errs[f][0].append(abs(el))
            errs[f][1].append(abs(ea))
            rows.append([design, comp, f"{f:.2f} mL/min", round(v[f], 4), round(el, 3), round(ea, 3),
                         round(abs(el), 3), round(abs(ea), 3), round(a, 4), round(s, 4), round(phi, 4)])
    for f, (le, ae) in errs.items():
        le2, ae2 = sorted(le), sorted(ae)
        print(f"{design} {f}: ladder MAE {sum(le) / len(le):.3f} s (median {le2[len(le2) // 2]:.3f}), affine 1/F {sum(ae) / len(ae):.3f} s")
write("09-flow.csv", ["design", "compound", "test_flow", "observed_min", "ladder_error_s", "affine_error_s",
                      "ladder_abs_s", "affine_abs_s", "lnk_05", "S", "phi_e"], rows)

# --------------------------------------------------------------------------------- 6. documented errors
import json

doc = json.loads((CHR / "results" / "flow-rates.json").read_text(encoding="utf-8"))
NAMES = {"ladder": "contact ladder (2 numbers)", "linear_invF": "affine in 1/F (2 numbers)",
         "linear_F": "affine in F (2 numbers)", "const_time": "same time as nearest flow",
         "const_volume": "same volume as nearest flow"}
rows = []
for design in ("interpolation", "extrapolation", "far_extrapolation"):
    for f, models in doc[design].items():
        if f == "VD_mL":
            continue
        for m, vals in models.items():
            rows.append([design.replace("_", " "), f"{float(f):.2f} mL/min", NAMES[m], round(vals["mae"], 3),
                         round(vals["median"], 3), vals["n"]])
write("09-baselines.csv", ["design", "test_flow", "model", "mae_s", "median_s", "n"], rows)

# ------------------------------------------------------------------------------------- 7. completion
runs = [f"{i:04d}" for i in range(187, 197)]
flows_all = {}
with open(CHR / "flow-series.csv", encoding="utf-8") as fh:
    for r in csv.DictReader(fh):
        flows_all.setdefault(r["compound"], {})[r["dataset"]] = float(r["retention_time"])
present = [c for c, d in flows_all.items() if all(x in d for x in runs)]
on_ramp = sorted((flows_all[c]["0187"], c) for c in present if 6.0 <= flows_all[c]["0187"] <= 14.0)
idx = [round(i * (len(on_ramp) - 1) / 4) for i in range(5)]
chosen = [on_ramp[i][1] for i in idx]
print("notebook 17's five compounds, re-selected:", chosen)
rows = []
for d in runs:
    t0 = float(datasets[d]["hold_up_time"])
    stated_cv = d == "0187"
    rows.append([d, "column volume", "checked against the stated value" if stated_cv else "computed", "", ""])
    rows.append([d, "dwell time", "declined", "dwell volume not stated", ""])
    rows.append([d, "mean linear velocity", "declined", "column length not stated", ""])
    rows.append([d, "compressibility factor", "declined", "inlet pressure not stated", ""])
    for c in chosen:
        tr = flows_all[c][d]
        k = tr / t0 - 1
        rows.append([d, "retention factor", "computed", "", round(k, 4)])
        rows.append([d, "plate number", "declined", "peak width not stated", ""])
        rows.append([d, "elution composition", "declined", "dwell time not stated, no convention", ""])
        phi = prog.fraction(tr - t0)
        rows.append([d, "elution composition", "computed under dwell:zero (separate stage)", "", round(phi, 4)])
        if d == "0189":
            print(f"  run 0189 compound {c}: k {k:.4f}, phi_e (dwell zero) {phi:.4f}")
write("09-completion.csv", ["run", "step", "outcome", "reason", "value"], rows)
from collections import Counter

print(Counter(r[2] for r in rows))

# ------------------------------------------------------------------------------------------ 8. links
E = [
    ("stated structure (SMILES, InChI, molfile)", "parse", "chain", "built"),
    ("parse", "standardise (rdkit-cleanup@1)", "chain", "specified"),
    ("standardise (rdkit-cleanup@1)", "InChIKey", "chain", "specified"),
    ("InChIKey", "check against stated formula", "chain", "built"),
    ("InChIKey", "ChEBI (CC BY 4.0)", "link out", "open"),
    ("InChIKey", "PubChem (public domain)", "link out", "open"),
    ("InChIKey", "Wikidata (CC0)", "link out", "open"),
    ("InChIKey", "ChEMBL (CC BY-SA 3.0)", "link out", "open"),
    ("InChIKey", "MassBank (CC BY 4.0)", "link out", "open"),
    ("InChIKey", "RepoRT (CC BY-SA 4.0)", "link out", "open"),
    ("InChIKey", "KEGG (restricted)", "link out", "restricted"),
    ("InChIKey", "HMDB (licence to confirm)", "link out", "to confirm"),
    ("InChIKey", "UniChem (licence to confirm)", "link out", "to confirm"),
    ("reaction identifier", "Rhea (licence to confirm)", "link out", "to confirm"),
    ("reaction identifier", "MetaNetX (licence to confirm)", "link out", "to confirm"),
    ("reaction identifier", "TECRDB (public domain)", "link out", "open"),
    ("reaction identifier", "eQuilibrator (CC BY 4.0)", "link out", "open"),
    ("reaction identifier", "Reactome (CC BY 4.0)", "link out", "open"),
    ("check against stated formula", "elution position (chromatography)", "consumer", "built"),
    ("InChIKey", "reaction identifier", "chain", "specified"),
]
write("09-links.csv", ["source", "target", "edge", "status"], [list(e) for e in E])

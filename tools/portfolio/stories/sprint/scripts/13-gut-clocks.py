"""Chapter 13 figures: the microbiome as coupled oscillators (hippodrome).

Standard library only. Sources, per table (github.com/fullscreen-triangle/hippodrome):

  13-atp-biomass.csv  the ATP-biomass oscillator of validation/src/oscillatory/cellular_metabolic.py:20-30,
                      40-62, 168-182, integrated by RK4. The three stress conditions are the module's own;
                      the run started at the steady state (ATP = v/k, B = mu v /(k delta)) is added here.
  13-signals.csv      the five synthetic scale signals of validation/src/navigation/coupling_strength.py:27-34
                      (one week, 1,000 points, noise 0.1; seeded here).
  13-dysbiosis.csv    the patient simulation and score of validation/src/oscillatory/biomarkers.py:20-37, 67-84,
                      repeated 300 times per severity with a fixed seed (the module itself runs once, unseeded).
  13-franzosa.csv     per-sample summaries of FRANZOSA_IBD_2019 (metadata.tsv, genera.tsv) as committed in
                      49ed2b5 under datasets/microbiome-metabolome-curated-data-main (Borenstein lab, MIT
                      licence) and untracked the same day. Computed for this book; hippodrome never ran its
                      coupling model on these samples. Pass the two extracted TSV files as arguments.
  13-richness.csv     publication/data/exp4_richness_components.csv (committed), trimmed to the plotted columns.
  13-threshold.csv    publication/data/exp4_roc_curve.csv (committed), beside the same curve computed from
                      the two Gaussians of publication/data/exp4_summary.json.

usage: python 13-gut-clocks.py <metadata.tsv> <genera.tsv> [hippodrome checkout]
"""
import csv
import json
import math
import random
import sys
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent / "data"
HIP = Path(sys.argv[3]) if len(sys.argv) > 3 else Path("C:/Users/kunda/Documents/health/hippodrome")


def write(name, header, rows):
    with open(DATA / name, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(rows)
    print(name, len(rows), "rows")


# 1. The ATP-biomass oscillator ----------------------------------------------------------
P = dict(v=1.0, k=0.3, mu=0.5, delta=0.1, a1=0.2, b1=0.15, w=2 * math.pi / 8, phi=0.0)


def rhs(t, y, p):
    a, b = y
    return [p["v"] - p["k"] * a - p["a1"] * math.cos(p["w"] * t + p["phi"]),
            p["mu"] * a - p["delta"] * b + p["b1"] * math.sin(p["w"] * t + p["phi"])]


def run(p, y0, t_end, n):
    dt = t_end / (n - 1)
    out, y, t = [], list(y0), 0.0
    for i in range(n):
        out.append((t, y[0], y[1]))
        k1 = rhs(t, y, p)
        k2 = rhs(t + dt / 2, [y[j] + dt / 2 * k1[j] for j in range(2)], p)
        k3 = rhs(t + dt / 2, [y[j] + dt / 2 * k2[j] for j in range(2)], p)
        k4 = rhs(t + dt, [y[j] + dt * k3[j] for j in range(2)], p)
        y = [y[j] + dt * (k1[j] + 2 * k2[j] + 2 * k3[j] + k4[j]) / 6 for j in range(2)]
        t += dt
    return out


def pearson(x, y):
    mx, my = sum(x) / len(x), sum(y) / len(y)
    sxy = sum((a - mx) * (b - my) for a, b in zip(x, y))
    sx = math.sqrt(sum((a - mx) ** 2 for a in x))
    sy = math.sqrt(sum((b - my) ** 2 for b in y))
    return sxy / (sx * sy)


# The repository's reproduction: 24 h, 1000 points, from [ATP] = 1.0, B = 0.5
rep = run(P, (1.0, 0.5), 24.0, 1000)
A = [r[1] for r in rep]
B = [r[2] for r in rep]
print("reproduction: ATP half range %.4f, biomass half range %.4f, r %.4f" %
      ((max(A) - min(A)) / 2, (max(B) - min(B)) / 2, pearson(A, B)))

scen = [("normal (repository)", {}, (1.0, 0.5)),
        ("nutrient stress", {"v": 0.6, "a1": 0.4}, (1.0, 0.5)),
        ("high energy", {"v": 1.5, "a1": 0.1}, (1.0, 0.5)),
        ("normal, started at steady state", {}, (1.0 / 0.3, 0.5 * (1.0 / 0.3) / 0.1))]
rows = []
for name, upd, y0 in scen:
    p = dict(P, **upd)
    traj = run(p, y0, 72.0, 1441)
    a24 = [r[1] for r in traj if r[0] <= 24.0001]
    b24 = [r[2] for r in traj if r[0] <= 24.0001]
    amp = (max(a24) - min(a24)) / 2
    print("%-34s ATP half-range over 24 h %.3f, r %.3f" % (name, amp, pearson(a24, b24)))
    for i, (t, a, b) in enumerate(traj):
        if i % 2 == 0:
            rows.append([name, round(t, 3), round(a, 4), round(b, 4),
                         "first 24 h (the repository's window)" if t <= 24.0001 else "24 to 72 h"])
write("13-atp-biomass.csv", ["scenario", "t_h", "ATP", "biomass", "window"], rows)
print("periodic ATP amplitude alpha/sqrt(k^2+w^2) =", round(0.2 / math.sqrt(0.09 + P["w"] ** 2), 3))

# 2. Five synthetic scales, one week -------------------------------------------------------
rng = random.Random(1302)
n = 1000
ts = [168 * i / (n - 1) for i in range(n)]
sig = {
    "cellular (8 h)": [math.sin(2 * math.pi * t / 8) + 0.1 * rng.gauss(0, 1) for t in ts],
    "population (8 h + 24 h)": [0.67 * math.sin(2 * math.pi * t / 8) + 0.33 * math.sin(2 * math.pi * t / 24) + 0.1 * rng.gauss(0, 1) for t in ts],
    "community (48 h)": [0.72 * math.sin(2 * math.pi * t / 48) + 0.1 * rng.gauss(0, 1) for t in ts],
    "host (24 h)": [0.84 * math.sin(2 * math.pi * t / 24) + 0.1 * rng.gauss(0, 1) for t in ts],
    "environment (168 h)": [0.59 * math.sin(2 * math.pi * t / 168) + 0.1 * rng.gauss(0, 1) for t in ts],
}
names = list(sig)
for i in range(4):
    print("|corr| %s - %s = %.3f" % (names[i], names[i + 1], abs(pearson(sig[names[i]], sig[names[i + 1]]))))
rows = []
for k, (name, s) in enumerate(sig.items()):
    for t, x in zip(ts, s):
        rows.append([name, round(t, 3), round(x, 4), round(x + 3 * (4 - k), 4), round(t % 24, 3)])
write("13-signals.csv", ["scale", "t_h", "value", "stacked", "hour_of_day"], rows)

# 3. The dysbiosis score, simulated many times -----------------------------------------------
W = {"cellular-population": 0.25, "population-community": 0.30, "community-host": 0.35, "host-environment": 0.10}
H = {"cellular-population": 0.67, "population-community": 0.72, "community-host": 0.84, "host-environment": 0.59}
rng = random.Random(1303)
rows = []
for level, d in (("healthy", 0.0), ("mild", 0.3), ("moderate", 0.6), ("severe", 0.9)):
    for i in range(300):
        c = {}
        for pair, hv in H.items():
            disruption = 1 - d * rng.uniform(0.5, 1.0)
            noise = 0.1 * d * rng.gauss(0, 1)
            c[pair] = max(0.1, hv * disruption + noise)
        D = sum(W[p] * abs(1 - c[p] / H[p]) for p in H)
        rows.append([level, d, round(D, 4)] + [round(c[p], 4) for p in H])
write("13-dysbiosis.csv", ["severity", "dysbiosis_parameter", "score"] + ["C_" + p.replace("-", "_") for p in H], rows)

# 4. The Franzosa IBD cohort, as committed in 49ed2b5 ---------------------------------------
if len(sys.argv) > 2:
    meta = {}
    with open(sys.argv[1], encoding="utf-8") as f:
        for r in csv.DictReader(f, delimiter="\t"):
            meta[r["Sample"]] = r
    PHYLA = {"p__Firmicutes": "Firmicutes", "p__Bacteroidota": "Bacteroidota", "p__Proteobacteria": "Proteobacteria",
             "p__Actinobacteriota": "Actinobacteriota", "p__Verrucomicrobiota": "Verrucomicrobiota"}
    rows = []
    with open(sys.argv[2], encoding="utf-8") as f:
        head = f.readline().rstrip("\n").split("\t")
        cols = head[1:]
        phylum = []
        for c in cols:
            ph = next((v for k, v in PHYLA.items() if (";" + k) in c and (";" + k + "_") not in c), None)
            if ph is None and ";p__Firmicutes" in c:
                ph = "Firmicutes"      # Firmicutes_A, _B, _C ... grouped
            phylum.append(ph)
        for line in f:
            parts = line.rstrip("\n").split("\t")
            sid, vals = parts[0], [float(x) if x not in ("", "NA") else 0.0 for x in parts[1:]]
            tot = sum(vals)
            if tot <= 0 or sid not in meta:
                continue
            p = [x / tot for x in vals]
            sh = -sum(x * math.log(x) for x in p if x > 0)
            rich = sum(1 for x in p if x > 1e-4)
            shares = {v: 0.0 for v in PHYLA.values()}
            for x, ph in zip(p, phylum):
                if ph:
                    shares[ph] += x
            m = meta[sid]
            cal = m["Fecal.Calprotectin"]
            rows.append([m["Study.Group"], m["Age"], cal if cal not in ("NA", "") else "", round(sh, 4), rich,
                         round(shares["Firmicutes"], 4), round(shares["Bacteroidota"], 4),
                         round(shares["Proteobacteria"], 4), round(shares["Actinobacteriota"], 4),
                         round(shares["Verrucomicrobiota"], 4),
                         "yes" if m["antibiotic"] == "Yes" else "no", "yes" if m["immunosuppressant"] == "Yes" else "no"])
    write("13-franzosa.csv", ["group", "age_years", "calprotectin", "shannon", "genera_detected", "Firmicutes",
                              "Bacteroidota", "Proteobacteria", "Actinobacteriota", "Verrucomicrobiota",
                              "antibiotic", "immunosuppressant"], rows)
    for g in ("Control", "CD", "UC"):
        s = sorted(r[3] for r in rows if r[0] == g)
        print(g, len(s), "median Shannon %.3f" % s[len(s) // 2])

# 5. Categorical richness, as the publication simulated it ---------------------------------
rows = []
with open(HIP / "publication/data/exp4_richness_components.csv", encoding="utf-8") as f:
    for r in csv.DictReader(f):
        rows.append([r["state"], int(r["n_isoforms"]), round(float(r["n_conformations"]), 3), int(r["n_ptm_sites"]),
                     int(r["n_interactions"]), int(r["n_pathways"]), round(float(r["log10_R"]), 4)])
write("13-richness.csv", ["state", "isoforms", "conformations", "ptm_sites", "interactions", "pathways", "log10_R"], rows)


# 6. Threshold sweep: the repository's ROC and the Gaussian one ------------------------------
def phi(z):
    return 0.5 * (1 + math.erf(z / math.sqrt(2)))


s4 = json.loads((HIP / "publication/data/exp4_summary.json").read_text(encoding="utf-8"))["distributions"]
rows = []
with open(HIP / "publication/data/exp4_roc_curve.csv", encoding="utf-8") as f:
    for r in csv.DictReader(f):
        rows.append(["repository simulation (exp4_roc_curve.csv)", round(float(r["log10_threshold"]), 4),
                     round(float(r["TPR"]), 4), round(float(r["FPR"]), 4)])
for i in range(101):
    th = 2 + 5 * i / 100
    tpr = 1 - phi((th - s4["dysbiotic_mean_log10_R"]) / s4["dysbiotic_std_log10_R"])
    fpr = 1 - phi((th - s4["healthy_mean_log10_R"]) / s4["healthy_std_log10_R"])
    rows.append(["two Gaussians from exp4_summary.json", round(th, 4), round(tpr, 4), round(fpr, 4)])
write("13-threshold.csv", ["source", "log10_threshold", "TPR", "FPR"], rows)
th = 4.5
print("at 10^4.5: sensitivity %.3f specificity %.3f" % (
    1 - phi((th - s4["dysbiotic_mean_log10_R"]) / s4["dysbiotic_std_log10_R"]),
    phi((th - s4["healthy_mean_log10_R"]) / s4["healthy_std_log10_R"])))

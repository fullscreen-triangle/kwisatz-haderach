"""Chapter 06 figures: gospel's fitness scorer, its fuzzy memberships, the README's changing aim,
and the Arabidopsis reanalysis where the method ended up.

Reads, from checkouts of github.com/fullscreen-triangle/gospel (and sighthound, for the commit
timeline only):
  gospel/domains/fitness/constants.py        gene tables and SNPs (parsed, not imported)
  gospel/domains/fitness/models.py           scoring rules, re-implemented below line by line
  docs/gospel.tex                             the three fuzzy membership functions
  git history of README.md and of every commit (read-only `git log` / `git show`)
  vivid-symbolism/collaboration/arabidopsis-gwas/results/E4_canonical.json   the lambda family

Writes to ../data:
  06-genes.csv     one row per (table, gene, factor): the scorer's whole knowledge base
  06-scoring.csv   every gene x consequence class through FitnessDomain.analyze_variant
  06-fuzzy.csv     the pathogenicity, expression and conservation memberships on a grid
  06-readme.csv    each README version of both repositories: date, length, sprint vocabulary
  06-commits.csv   every commit of both repositories: date and the top-level area it touched most
  06-lambda.csv    Spearman loadings of the lambda-family response on drought loss and on vigour

No genotype is read or written: the scorer is run on gene names and consequence classes only.
Standard library only:  python 06-gospel.py [path-to-gospel] [path-to-sighthound]
"""
import ast
import csv
import json
import math
import os
import subprocess
import sys
from collections import Counter
from datetime import date
from pathlib import Path

DOCS = Path.home() / "Documents"
GOSPEL = Path(sys.argv[1] if len(sys.argv) > 1 else os.environ.get("GOSPEL", DOCS / "bioinformatics" / "gospel"))
SIGHTHOUND = Path(sys.argv[2] if len(sys.argv) > 2 else os.environ.get("SIGHTHOUND", DOCS / "physics" / "sighthound"))
DATA = Path(__file__).resolve().parent.parent / "data"


def write(name, header, rows):
    with open(DATA / name, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(header)
        for r in rows:
            w.writerow(["" if v is None else (round(v, 4) if isinstance(v, float) else v) for v in r])
    print(f"{name}: {len(rows)} rows")


# ── 1. the knowledge base ───────────────────────────────────────────────────────────────
tree = ast.parse((GOSPEL / "gospel/domains/fitness/constants.py").read_text(encoding="utf-8"))
K = {}
for node in tree.body:
    if isinstance(node, ast.Assign) and isinstance(node.targets[0], ast.Name):
        K[node.targets[0].id] = ast.literal_eval(node.value)
TABLES = ["PERFORMANCE_GENES", "POWER_GENES", "ENDURANCE_GENES", "INJURY_RISK_GENES", "RECOVERY_GENES"]
LABEL = {"PERFORMANCE_GENES": "performance", "POWER_GENES": "power", "ENDURANCE_GENES": "endurance",
         "INJURY_RISK_GENES": "injury risk", "RECOVERY_GENES": "recovery"}
genes = []
for t in TABLES:
    for g, d in K[t].items():
        genes.append([LABEL[t], g, "score", d["score"]])
        for k, v in d.items():
            if k.endswith("_factor"):
                genes.append([LABEL[t], g, k[:-7].replace("_", " "), v])
for rs, d in K["FITNESS_SNPS"].items():
    genes.append(["SNP effect size", f"{d['gene']} {rs}", "effect size", d["effect_size"]])
write("06-genes.csv", ["table", "gene", "factor", "value"], genes)

# ── 2. FitnessDomain.analyze_variant (gospel/domains/fitness/models.py), every gene x consequence
CONSEQ = [("stop_gained", 1.0), ("missense", 0.8), ("inframe_deletion", 0.7), ("regulatory_region", 0.5),
          ("other", 0.3), ("synonymous", 0.1)]
WEIGHTS = {"endurance": 1.0, "power": 1.0, "injury_risk": 1.0, "recovery": 1.0, "muscle_composition": 0.8,
           "vo2_max": 0.9, "metabolism": 0.7, "tendon_strength": 0.6}


def analyze(gene, factor):
    P, E, I, Rc = K["POWER_GENES"], K["ENDURANCE_GENES"], K["INJURY_RISK_GENES"], K["RECOVERY_GENES"]
    s = dict(sprint=0.0, power=0.0, endurance=0.0, injury_risk=0.0, recovery=0.0, muscle_composition=0.0,
             metabolism=0.0)
    if gene in P:
        s["power"] = P[gene].get("score", 0.0)
        s["sprint"] = P[gene].get("sprint_factor", 0.8) * s["power"]
        s["muscle_composition"] = P[gene].get("muscle_comp_factor", 0.7) * s["power"]
    if gene in E:
        s["endurance"] = E[gene].get("score", 0.0)
        s["metabolism"] = E[gene].get("metabolism_factor", 0.7) * s["endurance"]
    if gene in I:
        s["injury_risk"] = I[gene].get("score", 0.0)
    if gene in Rc:
        s["recovery"] = Rc[gene].get("score", 0.0)
    s = {k: v * factor for k, v in s.items()}
    overall = sum(v * WEIGHTS.get(k, 1.0) for k, v in s.items()) / sum(WEIGHTS.get(k, 1.0) for k in s)
    relevant = sum(1 for v in s.values() if v >= 0.2)
    return s, overall, relevant


home = {}
for t in TABLES:
    for g in K[t]:
        home.setdefault(g, LABEL[t])
scoring = []
for g, tab in home.items():
    for c, f in CONSEQ:
        s, overall, rel = analyze(g, f)
        scoring.append([g, tab, c.replace("_", " "), f, s["sprint"], s["power"], s["muscle_composition"],
                        s["endurance"], s["metabolism"], s["injury_risk"], s["recovery"], overall, rel])
write("06-scoring.csv", ["gene", "table", "consequence", "consequence_factor", "sprint", "power", "muscle",
                         "endurance", "metabolism", "injury_risk", "recovery", "overall", "traits_flagged"], scoring)
for g in ("ACTN3", "MSTN", "IGF1", "MTOR", "IL6"):
    s, o, _ = analyze(g, 1.0)
    print(f"  {g} stop_gained: sprint {s['sprint']:.3f} power {s['power']:.3f} overall {o:.3f}")

# ── 3. fuzzy memberships (docs/gospel.tex, "Fuzzy Membership Functions")
def mu_path(c):
    return 0.0 if c < 10 else (c - 10) / 5 if c < 15 else 1.0 if c <= 25 else (30 - c) / 5 if c <= 30 else 0.0


fz = []
N = 200
for i in range(N + 1):
    u = i / N
    c, fc, pp = 40 * u, -1 + 6 * u, -2 + 10 * u
    fz.append(["pathogenicity (CADD)", c, None, None, mu_path(c)])
    fz.append(["expression (log2 FC)", None, fc, None, math.exp(-(fc - 2.0) ** 2 / (2 * 0.5 ** 2))])
    fz.append(["conservation (PhyloP)", None, None, pp, 1 / (1 + math.exp(-2.0 * (pp - 3.0)))])
write("06-fuzzy.csv", ["evidence", "cadd", "log2fc", "phylop", "membership"], fz)


# ── 4. the aim, by README version; 5. the commit timelines
def git(repo, *args):
    return subprocess.run(["git", "-C", str(repo), *args], capture_output=True, text=True, encoding="utf-8",
                          errors="replace").stdout


def year(d):
    y, m, dd = map(int, d.split("-"))
    start = date(y, 1, 1).toordinal()
    return y + (date(y, m, dd).toordinal() - start) / (date(y + 1, 1, 1).toordinal() - start)


readme = []
for name, repo in (("gospel", GOSPEL), ("sighthound", SIGHTHOUND)):
    for line in git(repo, "log", "--format=%h %ad", "--date=short", "--", "README.md").split("\n"):
        if not line.strip():
            continue
        h, d = line.split()
        t = git(repo, "show", f"{h}:README.md")
        low = t.lower()
        readme.append([name, h, d, year(d), len(t.split()), low.count("sprint"), low.count("actn3"),
                       low.count("pollio"), low.count("athlet"), low.count("entropy"), low.count("metacogniti")])
readme.sort(key=lambda r: (r[0], r[3]))
write("06-readme.csv", ["repo", "commit", "date", "year", "words", "sprint", "actn3", "pollio", "athlete",
                        "entropy", "metacognitive"], readme)

commits = []
for name, repo in (("gospel", GOSPEL), ("sighthound", SIGHTHOUND)):
    out = git(repo, "log", "--format=@@%h %ad", "--date=short", "--name-only")
    for block in out.split("@@")[1:]:
        lines = [x for x in block.strip().split("\n") if x.strip()]
        h, d = lines[0].split()
        tops = Counter(p.split("/")[0] if "/" in p else "(root files)" for p in lines[1:])
        area = tops.most_common(1)[0][0] if tops else "(none)"
        commits.append([name, h, d, year(d), len(lines) - 1, area])
# keep the areas readable: the seven busiest per repository, the rest as "other"
for name in ("gospel", "sighthound"):
    top = {a for a, _ in Counter(c[5] for c in commits if c[0] == name).most_common(7)}
    for c in commits:
        if c[0] == name and c[5] not in top:
            c[5] = "other"
        if c[0] == name:
            c[5] = f"{name}: {c[5]}"
commits.sort(key=lambda r: r[3])
write("06-commits.csv", ["repo", "commit", "date", "year", "files", "area"], commits)
for name in ("gospel", "sighthound"):
    cs = [c for c in commits if c[0] == name]
    print(f"  {name}: {len(cs)} commits, {cs[0][2]} to {cs[-1][2]}")

# ── 6. the lambda family (Arabidopsis drought-rescue reanalysis, E4_canonical.json)
e4 = json.loads((GOSPEL / "vivid-symbolism/collaboration/arabidopsis-gwas/results/E4_canonical.json")
                .read_text(encoding="utf-8"))
lam = []
for organ, o in e4["organs"].items():
    lo, hi = o["within_admissible"]["lambda_lo"], o["within_admissible"]["lambda_hi"]
    for l, a, b in zip(e4["lambda_grid"], o["loading"]["rho_vs_loss"], o["loading"]["rho_vs_MN"]):
        where = "inside the data-admissible interval" if lo <= l <= hi else "outside it"
        name = {0.0: "rescue (λ = 0)", 1.0: "percentage increase (λ = 1)"}.get(round(l, 2), "")
        lam.append([organ, l, a, b, where, name])
    print(f"  {organ}: lambda_hat {o['lambda_hat_corrected']:.3f} {o['lambda_ci95_corrected']}; "
          f"admissible [{lo:.3f}, {hi:.3f}]")
write("06-lambda.csv", ["organ", "lambda", "rho_drought_loss", "rho_vigour", "admissible", "named"], lam)

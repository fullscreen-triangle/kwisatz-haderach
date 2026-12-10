"""Chapter 08 figures: hinde, the blueprint for chemistry extensions on science packages.

Every table is computed here, standard library only. Sources: the hinde repository's programme
(``src/hinde/data/programme.toml``: lanes, steps, decisions, joins) and the state its ``hinde steps``
command reported on 9 December 2026; the blueprint's extension sheets and tables (read 18 Nov 2026 by the
blueprint itself, and not re-run here); ``docs/notes/architecture.md`` and Lavoisier's ``docs/hinde-response.md``
for the two thresholds. Curves that no document draws (the threshold against the number of alternatives, the
binomial count of interval misses) are the book's re-computation of formulas the documents state.

  08-sheets.csv      eight extensions x the eight fields of their sheets: content, or nothing yet.
  08-shared.csv      what one extension consumes from another (blueprint, Figure 3).
  08-steps.csv       the programme's 55 steps as edges from what each waits on, with lane and state.
  08-maps.csv        one row per record put through the first identifier map of four chains.
  08-threshold.csv   theta* = ln(A / alpha) against the number of alternatives A, three budgets.
  08-misses.csv      how many of 2,241 interval conclusions miss, at three interval levels.
  08-answers.csv     one row per answer or refusal in the extensions' own measured runs.
"""

import csv
import math
import tomllib
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent / "data"
PROGRAMME = Path.home() / "Documents/semantics/hinde/src/hinde/data/programme.toml"


def write(name, header, rows):
    with open(DATA / name, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(header)
        w.writerows(rows)
    print(name, len(rows))


# ------------------------------------------------------------------------------- 1. extension sheets
C, NO, NM, NY = "in the sheet", "nothing of its own", "nothing by margin", "nothing yet"
SHEETS = {
    "chromatography": {"Records": (C, "run, column, pump program, peak; 47 classes, 48 slots"),
                       "Converts": (C, "38 HPLC runs"),
                       "Computes": (C, "column volume, dwell time, retention factor, plate number; elution composition by tool"),
                       "Decides": (C, "peak identity; no peak published at 8.81 nats"),
                       "Concludes": (C, "stated against computed, within two combined uncertainties"),
                       "Asks": (C, "RepoRT supplies records"),
                       "Offers": (C, "universal elution position, to compound"),
                       "Measured": (C, "held-out flows 3.2-5.1 s; 59 computed, 130 declined")},
    "compound": {"Records": (C, "entity with stated SMILES, InChI or molfile"), "Converts": (NO, "works on what others state"),
                 "Computes": (C, "parse, standardise, InChI and InChIKey, formula, mass"),
                 "Decides": (NM, "identity per level: same, different, underdetermined"),
                 "Concludes": (C, "dominant microspecies by a threshold"),
                 "Asks": (C, "PubChem, ChEBI, Wikidata, UniChem, ChEMBL, MassBank by InChIKey"),
                 "Offers": (C, "structure keys to every chemistry extension"),
                 "Measured": (NY, "four glucose keys computed with RDKit")},
    "metabolomics": {"Records": (C, "library spectrum, compound, feature"), "Converts": (C, "MSP, NIST binary, mzTab-M"),
                     "Computes": (C, "isotope fit, spectral match, calibration, concentration interval"),
                     "Decides": (C, "composition and identity over a frozen snapshot plus none"),
                     "Concludes": (C, "identification level"), "Asks": (C, "ChEBI, KEGG, MetaboLights"),
                     "Offers": (C, "concentration intervals, to the reaction network"),
                     "Measured": (C, "5,328 spectra, 727 compounds; threshold 17.07 nats")},
    "proteomics": {"Records": (C, "glycoform distribution, peptide, glycosite, library"),
                   "Converts": (C, "34 NIST glycopeptide libraries, 9,948 distributions"),
                   "Computes": (C, "peptide location by sequence; composition score"),
                   "Decides": (C, "match between distributions; isoform of an accession"),
                   "Concludes": (NY, ""), "Asks": (C, "UniProtKB, NCBI Protein, PRIDE"), "Offers": (NY, ""),
                   "Measured": (C, "1,262 of 1,271 peptides located; precision 79.2 %")},
    "enzyme": {"Records": (C, "structure and chain, contact graph, ligand, catalytic step"),
               "Converts": (C, "structure files, by digest"),
               "Computes": (C, "contact graphs; separation by minimum cut; reaction energy"),
               "Decides": (NM, "so far"), "Concludes": (C, "3,371 step verdicts"),
               "Asks": (C, "PDB; a PDB to UniProt map"), "Offers": (C, "contact graph answer files, to P450"),
               "Measured": (C, "stated values on 1PHC, 1TQN, 1BU7, 2CPP")},
    "P450": {"Records": (C, "enzyme state, catalytic step with power interval, process"),
             "Converts": (NO, ""),
             "Computes": (C, "step power by three routes; composite; target; sensitivity"),
             "Decides": (NM, "a shortfall is a value"), "Concludes": (C, "the closed catalytic cycle"),
             "Asks": (NO, "no request at run time"), "Offers": (C, "the composition algebra, one deciding copy"),
             "Measured": (NY, "example powers are illustrations")},
    "reaction network": {"Records": (C, "reaction, molecule, network"),
                         "Converts": (C, "thermodynamics table; 796 molecules, 197 reactions"),
                         "Computes": (C, "pooled energy intervals; cycle basis; three-valued cycle test"),
                         "Decides": (C, "a direction several databases report"),
                         "Concludes": (C, "direction from the sign of an energy interval"),
                         "Asks": (C, "Rhea; MetaNetX; eQuilibrator and Reactome supply records"),
                         "Offers": (C, "the reaction circuit package"),
                         "Measured": (C, "24 answered, 36 refused; reporter 45 of 62")},
    "microbiology": {"Records": (C, "organism model, reaction, medium, network question"),
                     "Converts": (C, "a genome-scale E. coli model"),
                     "Computes": (C, "producibility; compartment split; 2,241 energy intervals"),
                     "Decides": (NM, "so far"), "Concludes": (C, "directions from energy intervals"),
                     "Asks": (C, "BiGG to KEGG through MetaNetX"), "Offers": (NY, ""),
                     "Measured": (C, "ten circuit predictions with stated outcomes")},
}
STATE = {"chromatography": "package built, program proposed", "compound": "specified",
         "metabolomics": "engine built, program proposed", "proteomics": "earlier code, program proposed",
         "enzyme": "module built, program proposed", "P450": "specified",
         "reaction network": "package built, program written", "microbiology": "package built, program proposed"}
rows = []
for ext, fields in SHEETS.items():
    for field, (val, detail) in fields.items():
        rows.append([ext, field, val, detail, STATE[ext]])
write("08-sheets.csv", ["extension", "field", "content", "detail", "state"], rows)

# ----------------------------------------------------------------------------------- 2. shared things
EDGES = [
    ("compound: structure keys", "metabolomics", "package pinned", "specified"),
    ("compound: structure keys", "microbiology", "package pinned", "specified"),
    ("compound: structure keys", "reaction network", "package pinned", "specified"),
    ("chromatography: elution positions", "compound: structure keys", "dataset read", "built"),
    ("enzyme: contact graphs", "P450", "dataset read", "built"),
    ("reaction circuit package", "reaction network", "package pinned", "proposed"),
    ("reaction circuit package", "microbiology", "package pinned", "proposed"),
    ("reaction circuit package", "enzyme: contact graphs", "package pinned", "proposed"),
    ("metabolomics", "reaction network", "dataset read", "proposed"),
    ("snapshot registry", "reaction circuit package", "package pinned", "proposed"),
    ("snapshot registry", "compound: structure keys", "package pinned", "proposed"),
    ("snapshot registry", "proteomics", "package pinned", "proposed"),
]
write("08-shared.csv", ["source", "target", "kind", "state"], [list(e) for e in EDGES])

# ------------------------------------------------------------------------------------ 3. programme
prog = tomllib.loads(PROGRAMME.read_text(encoding="utf-8"))
lanes = {l["code"]: l["name"] for l in prog["lane"]}
decisions = {d["id"]: d for d in prog["decision"]}
blocked_by = {}
for d in prog["decision"]:
    for s in d["blocks"]:
        blocked_by.setdefault(s, []).append(d["id"])
# state reported by `hinde steps`, 9 Dec 2026: HINDE1-9 passed; steps with nothing open are ready
passed = {f"HINDE{i}" for i in range(1, 10)}
steps = {s["id"]: s for s in prog["step"]}


def state(sid):
    if sid in passed:
        return "passed"
    s = steps[sid]
    if any(a not in passed for a in s["after"]) or any(decisions[d]["state"] == "open" for d in blocked_by.get(sid, [])):
        return "waiting"
    return "ready"


rows = []
for sid, s in steps.items():
    lane = f"{s['lane']} ({lanes[s['lane']]})"
    preds = [(a, "waits on a step") for a in s["after"]] + [(d, "waits on a decision") for d in blocked_by.get(sid, [])]
    if not preds:
        preds = [("start", "nothing to wait on")]
    for p, kind in preds:
        rows.append([p, sid, kind, lane, state(sid)])
from collections import Counter

print(Counter(state(s) for s in steps), len(steps), "steps;", len(lanes), "lanes")
write("08-steps.csv", ["source", "target", "edge", "lane", "state"], rows)

# ------------------------------------------------------------------------------------------- 4. maps
rows = []
for i in range(5328):
    rows.append(["library spectrum to structure key (metabolomics)", "lost: no structure identifier"])
for i in range(796):
    out = "kept: KEGG stated" if i < 239 else "kept: KEGG through a conjugate acid or base" if i < 548 else "lost: no KEGG identifier"
    rows.append(["small molecule to KEGG (reaction network)", out])
for i in range(197):
    rows.append(["reaction unblocked by MetaNetX (reaction network)", "kept: unblocked" if i < 34 else "lost: still blocked"])
for i in range(1271):
    rows.append(["peptide to reference protein (proteomics)", "kept: located by sequence" if i < 1262 else "lost: not located"])
write("08-maps.csv", ["map", "outcome"], rows)

# -------------------------------------------------------------------------------------- 5. threshold
rows = []
for j in range(0, 141):
    A = 10 ** (j / 20)  # 1 to 10^7 alternatives
    if A < 2:
        continue
    for alpha in (0.05, 0.01, 0.001):
        theta = math.log(A / alpha)
        rows.append([f"α = {alpha}", round(math.log10(A), 3), round(theta, 4), math.ceil(theta / math.log(10)),
                     "curve (book's re-computation)"])
A_lav = 5328 * 244
th = math.log(A_lav / 0.05)
print("Lavoisier: A =", A_lav, "theta =", th)
rows.append(["α = 0.05", round(math.log10(A_lav), 3), round(th, 4), math.ceil(th / math.log(10)),
             "metabolomics library: 5,328 spectra x 244 formulas, 17.07 nats"])
A_hplc = 0.05 * math.exp(8.81)
rows.append(["α = 0.05", round(math.log10(A_hplc), 3), 8.81, math.ceil(8.81 / math.log(10)),
             "HPLC catalogue: 8.81 nats, no peak solved"])
print("HPLC: theta 8.81 at alpha 0.05 corresponds to A =", A_hplc)
write("08-threshold.csv", ["budget", "log10_alternatives", "theta_nats", "lookups_at_LR_10", "point"], rows)

# ----------------------------------------------------------------------------------------- 6. misses
rows = []
N = 2241
for level in (0.05, 0.01, 0.001):
    logp = [math.lgamma(N + 1) - math.lgamma(k + 1) - math.lgamma(N - k + 1) + k * math.log(level) +
            (N - k) * math.log1p(-level) for k in range(0, 160)]
    cum = 0.0
    for k, lp in enumerate(logp):
        p = math.exp(lp)
        cum += p
        if p > 1e-6 or k <= 3 * N * level:
            rows.append([f"interval level {level}", k, round(p, 8), round(cum, 8), round(N * level, 2)])
    print(level, "expected", N * level, "sd", math.sqrt(N * level * (1 - level)))
write("08-misses.csv", ["level", "misses", "probability", "cumulative", "expected"], rows)

# ---------------------------------------------------------------------------------------- 7. answers
rows = []
chrom = ([("computed", "column volume", "")] * 9 + [("computed", "retention factor", "")] * 50 +
         [("declined", "elution composition", "stage: dwell time not stated")] * 50 +
         [("declined", "plate number", "stage: peak width not stated")] * 50 +
         [("declined", "compressibility factor", "stage: inlet pressure not stated")] * 10 +
         [("declined", "dwell time", "stage: dwell volume not stated")] * 10 +
         [("declined", "mean linear velocity", "stage: column length not stated")] * 10 +
         [("checked", "column volume", "stated value consistent")])
for o, slot, why in chrom:
    rows.append(["chromatography, ten RepoRT runs", o, slot, why])
for i in range(60):
    rows.append(["reaction network, example", "answered" if i < 24 else "refused", "reaction direction", ""])
for i in range(62):
    rows.append(["reaction network, one reporter", "agrees" if i < 45 else "disagrees (systematic, guarded)",
                 "reported direction", ""])
write("08-answers.csv", ["run", "outcome", "slot", "reason"], rows)

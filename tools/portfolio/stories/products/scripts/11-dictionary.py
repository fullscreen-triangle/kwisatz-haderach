"""Products, page 11: the Shona dictionary (duramazwi).

Two kinds of figure data:

1. The build plan's own model, recomputed from its formulas and default assumptions (the
   "Shona Dictionary Pipeline" design page, its cost model and threshold cards P5, P6, H3):
       θ* = ln(A/α), A = concepts · facets · values per facet
       growing threshold at the last node θ_i = ln(k π² i² / (6α))
       nats per net witnessing passage c = ln((1 − ε) k / ε)
       net passages needed = ⌈θ*/c⌉
   and the plan's node catalogue (stages 0–7), each node marked by what the repository holds
   today (built / built differently / partial / plan only). The marking is this book's reading
   of the code in crates/ and server/, not a field of the plan.

2. The built graph, aggregated from the repository's own build of 8 December 2026
   (build/graph/graph.json, build/public/dictionary.json, batches/001.json). Only lexemes,
   statistics and model-written proposals are used; no contributor or account data is read.
       lexemes       329 nodes: kind, origin, commitment, attestation, separation cost
       contrasts     the minimal set of above-floor contrasts that separates each adjective
                     from its sibling adjectives (book's recomputation over the contact edges)
       definitions   the seven definition attempts in the ledger and their cross-demand
       batch         batch 001: 40 words and the 103 problems they cover
       steering      the 799 foci of the steering queue and the field's allocation

Usage: python 11-dictionary.py [path to the duramazwi checkout]
Standard library only.
"""
import csv
import itertools
import json
import math
import sys
from collections import Counter
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "data"
DZ = Path(sys.argv[1]) if len(sys.argv) > 1 else Path.home() / "Documents" / "portfolio" / "duramazwi"


def write(name, rows):
    with open(OUT / name, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    print(name, len(rows))


# --- 1. the plan ------------------------------------------------------------------------------
STAGES = {"F": "0 Foundations", "C": "1 Corpus", "L": "2 Lexicon induction", "G": "3 Generation loop",
          "P": "4 Evidence and status", "R": "5 Definition assembly", "H": "6 Human review",
          "S": "7 Storage and publishing"}
# id, name, who decides (plan's legend), primary upstream node, status in the repository today
PLAN = [
    ("F1", "upper categories", "fixed by hand", "hand-written tables", "partial"),
    ("F2", "facet value vocabularies", "fixed by hand", "hand-written tables", "plan only"),
    ("F3", "defining vocabulary", "fixed by hand", "hand-written tables", "built differently"),
    ("F4", "grammar tables", "fixed by hand", "hand-written tables", "built"),
    ("F5", "program P, h(P)", "storage", "F4", "built differently"),
    ("C1", "acquire sources + licences", "human work", "sources", "built"),
    ("C2", "normalise, language ID", "deterministic", "C1", "partial"),
    ("C3", "dedup + independence clusters", "deterministic", "C2", "built"),
    ("C4", "passages", "deterministic", "C3", "built"),
    ("C5", "morphological analysis", "deterministic", "C4", "built differently"),
    ("C6", "disambiguation", "deterministic", "C5", "built differently"),
    ("C7", "lemma + dense indexes", "storage", "C6", "plan only"),
    ("C8", "document store", "storage", "C1", "partial"),
    ("L1", "root inventory", "deterministic", "C6", "built"),
    ("L2", "derivation graph", "deterministic", "L1", "built"),
    ("L3", "loan detection", "deterministic", "L1", "partial"),
    ("L4", "sense candidates", "deterministic", "L1", "plan only"),
    ("G1", "steer", "deterministic", "L4", "built differently"),
    ("G3", "retrieve passages", "deterministic", "G1", "partial"),
    ("G4", "model proposes", "language model", "G1", "built"),
    ("G5", "cue compiler + lexical gate", "deterministic", "G4", "partial"),
    ("G6", "witness", "deterministic", "G3", "built differently"),
    ("G7", "admission", "deterministic", "G6", "built differently"),
    ("G8", "virtual stratum", "storage", "G7", "built"),
    ("G9", "blind translation audit", "deterministic", "G8", "plan only"),
    ("P1", "observation models", "deterministic", "G6", "plan only"),
    ("P2", "model of none-of-these", "deterministic", "P1", "plan only"),
    ("P3", "rules: inheritance, derivation", "deterministic", "L2", "partial"),
    ("P4", "depth to evidence", "deterministic", "P3", "plan only"),
    ("P5", "margin + status", "deterministic", "P1", "built differently"),
    ("P6", "threshold budget", "deterministic", "P5", "plan only"),
    ("P7", "propagation", "deterministic", "P5", "plan only"),
    ("R1", "canonical nest", "deterministic", "P5", "built differently"),
    ("R2", "select solved steps", "deterministic", "R1", "plan only"),
    ("R3", "Shona realiser", "deterministic", "R2", "plan only"),
    ("R4", "validators", "deterministic", "R3", "partial"),
    ("R5", "entry assembly", "deterministic", "R4", "built"),
    ("R6", "model verifier", "language model", "R5", "plan only"),
    ("H1", "review priority queue", "human work", "R4", "plan only"),
    ("H2", "reviewer console", "human work", "H1", "partial"),
    ("H3", "judgments as observations", "human work", "H2", "built differently"),
    ("H4", "program edits", "human work", "H2", "partial"),
    ("H5", "tone elicitation", "human work", "H2", "plan only"),
    ("H6", "sign-off ledger", "storage", "H2", "plan only"),
    ("H7", "reviewer reliability", "human work", "H3", "plan only"),
    ("S1", "stage dataset", "storage", "P5", "built differently"),
    ("S2", "event log", "storage", "H2", "built"),
    ("S3", "stage diff", "deterministic", "S1", "built"),
    ("S4", "print edition", "deterministic", "S1", "plan only"),
    ("S5", "web edition", "deterministic", "S1", "built"),
    ("S6", "metrics + audit", "deterministic", "S1", "partial"),
]


def plan():
    label = {i: f"{i} {n}" for i, n, *_ in PLAN}
    rows = []
    for i, name, who, up, status in PLAN:
        rows.append({"source": label.get(up, up), "target": label[i], "stage": STAGES[i[0]],
                     "decided_by": who, "status": status})
    return rows


def thresholds():
    """The plan's threshold arithmetic over a grid of its own inputs (defaults: 20,000 concepts,
    30 facets, 3 values, α = 0.05, ε = 0.10)."""
    rows = []
    for n in (2000, 20000, 100000):
        for k in (2, 3, 5):
            nodes = n * 30
            a = nodes * k
            t = math.log(a / 0.05)
            tg = math.log(k * math.pi ** 2 * nodes ** 2 / (6 * 0.05))
            for e100 in range(2, 41):
                eps = e100 / 100
                c = math.log((1 - eps) * k / eps)
                rows.append({"concepts": f"{n:,} concepts", "values_per_facet": f"k = {k}", "witness_error": eps,
                             "theta_fixed": round(t, 4), "theta_growing_last": round(tg, 4),
                             "nats_per_passage": round(c, 4), "net_passages_needed": math.ceil(t / c),
                             "is_default": "plan default" if (n, k, e100) == (20000, 3, 10) else "other"})
    return rows


def costs():
    """The plan's storage model (planning estimates, not measurements) at its defaults and at ten
    times the corpus and five times the concepts."""
    rows = []
    for label, n, T in (("plan default: 20,000 concepts, 100M tokens", 20000, 100e6),
                        ("100,000 concepts, 1B tokens", 100000, 1e9)):
        f, obs = 30, 12
        nodes = n * f
        passages = T / 50
        trig = nodes * 15 * 110 + n * 40 * 110
        items = [
            ("raw corpus (C8)", T * 6), ("morphological analyses (C5–C6)", T * 60), ("lemma index (C7a)", T * 12),
            ("dense index (C7b)", passages * 768 * 2 * 1.3), ("observations", nodes * obs * 96),
            ("stage dataset, TriG", trig), ("stage dataset, JSON-LD", 2 * trig),
            ("10 retained stages, gzip", 10 * 3 * trig / 8), ("tone recordings (H5)", n * 2 * 8 * 52800),
            ("entries, ledger, event log", n * 4000 + n * 200 + 1e9),
        ]
        for name, b in items:
            rows.append({"scenario": label, "item": name, "low": 0.0, "gigabytes": round(b / 1e9, 4)})
    return rows


# --- 2. the built graph -----------------------------------------------------------------------
def load():
    g = json.loads((DZ / "build/graph/graph.json").read_text(encoding="utf-8"))
    pub = json.loads((DZ / "build/public/dictionary.json").read_text(encoding="utf-8"))
    batch = json.loads((DZ / "batches/001.json").read_text(encoding="utf-8"))
    return g, pub, batch


def lexemes(g, pub):
    commit = {c["node"]: c["status"] for c in g["commitments"]}
    defined = {x["node"] for x in g["definitions"] if x["status"] == "quiescent"}
    entry = {e["id"]: e for e in pub["entries"]}
    floor = g["floor"]
    above = Counter()
    for e in g["edges"]:
        if e["weight"] > floor:
            above[e["from"]] += 1
            above[e["to"]] += 1
    kinds = {"root": "verb root", "stem": "noun stem", "adj": "adjective stem"}
    rows = []
    for n in g["nodes"]:
        c = commit[n["id"]]
        total = n["contact"]
        rows.append({
            "headword": entry[n["id"]]["headword"], "kind": kinds[n["kind"]],
            "origin": "seed lexicon" if n["origin"] == "seed" else "induced from the corpus",
            "letter": entry[n["id"]]["letter"],
            "commitment": {"committed": "committed", "open": "open", "unanchored": "not a genuine region"}[c],
            "definition": "quiescent definition" if n["id"] in defined else "no definition yet",
            "clusters": n["clusters"], "tokens": n["tokens"], "log2_tokens": round(math.log2(n["tokens"]), 4) if n["tokens"] else 0,
            "separation": round(n["separation"], 3), "contrasts_above_floor": above[n["id"]],
            "medium_share": round(n["medium"] / total, 4) if total else 1.0,
        })
    return rows


def flow(lex):
    rows = []
    for r in lex:
        rows.append({"source": r["origin"], "target": r["commitment"], "step": "origin → closure"})
        rows.append({"source": r["commitment"], "target": r["definition"], "step": "closure → definition"})
    return rows


def contrasts(g, pub):
    """Minimal distinguishing sets among the adjective stems: for each adjective v, the smallest
    set F of its above-floor contrasts such that every sibling adjective lacks at least one member
    of F. An empty contrast set cannot separate anything; a sibling holding all of v's contrasts
    cannot be separated from it at this resolution."""
    floor = g["floor"]
    label = {e["id"]: e["headword"] for e in pub["entries"]}
    adj = sorted(n["id"] for n in g["nodes"] if n["kind"] == "adj")
    nbr = {a: {} for a in adj}
    for e in g["edges"]:
        if e["weight"] > floor:
            for x, y in ((e["from"], e["to"]), (e["to"], e["from"])):
                if x in nbr:
                    nbr[x][y] = e["weight"]
    rows = []
    summary = {}
    for v in adj:
        mine = sorted(nbr[v], key=lambda u: -nbr[v][u])
        sibs = [u for u in adj if u != v]
        best = None
        if mine:
            for size in range(1, min(len(mine), 5) + 1):
                for combo in itertools.combinations(mine, size):
                    if all(any(f not in nbr[u] for f in combo) for u in sibs):
                        best = combo
                        break
                if best:
                    break
        unseparated = [label[u] for u in sibs if mine and set(mine) <= set(nbr[u])]
        summary[v] = (len(mine), len(best) if best else 0)
        state = ("no contrast above the floor" if not mine else "separated" if best else "not separated")
        if not mine:
            rows.append({"adjective": label[v], "contrast": "(none)", "weight": 0.0, "in_minimal_set": "no contrast",
                         "held_by_siblings": 0, "contrasts_of_adjective": 0, "minimal_set_size": "0", "state": state})
        for u in mine:
            held = sum(1 for s in sibs if u in nbr[s])
            rows.append({"adjective": label[v], "contrast": label.get(u, u), "weight": round(nbr[v][u], 3),
                         "in_minimal_set": "in the minimal set" if best and u in best else "other contrast",
                         "held_by_siblings": held, "contrasts_of_adjective": len(mine),
                         "minimal_set_size": str(len(best)) if best else "none", "state": state})
        print(" ", label[v], len(mine), [label.get(u, u) for u in best] if best else best, unseparated)
    return rows


def definitions(g):
    attempt = Counter()
    rows = []
    for x in g["definitions"]:
        attempt[x["node"]] += 1
        head = x["node"].split(":", 1)[1]
        rows.append({"ledger_seq": x["seq"], "lexeme": head, "attempt": attempt[x["node"]], "text": x["text"],
                     "demand_to_headword": round(x["demand_to_headword"], 3),
                     "demand_to_definition": round(x["demand_to_definition"], 3),
                     "total_demand": round(x["demand_to_headword"] + x["demand_to_definition"], 3),
                     "distance": round(x["distance"], 4), "foreign_contrasts": len(x["foreign"]),
                     "uncarried_contrasts": len(x["uncarried"]),
                     "status": "admitted (quiescent)" if x["status"] == "quiescent" else "virtual (demand)",
                     "proposed_by": "language model" if not x["source"].startswith("human") else "person"})
    return rows


def batch_rows(batch):
    rows = []
    for e in batch["entries"]:
        for c in e["covers"]:
            cat, _, val = c.partition(":")
            rows.append({"word": e["headword"], "problem_kind": cat, "problem": c,
                         "lexeme_kind": {"root": "verb root", "stem": "noun stem", "adj": "adjective stem"}.get(e["kind"], e["kind"])})
    return rows


def steering(g):
    rows = []
    names = {"candidate": "candidate lexeme", "place": "place a lexeme", "define": "define a lexeme",
             "prediction": "predicted word", "cell": "shared cell"}
    for q in g["queue"]:
        rows.append({"focus_kind": names.get(q["kind"], q["kind"]), "priority": round(q["priority"], 4),
                     "share": q["share"], "log10_share": round(math.log10(q["share"]), 4) if q["share"] > 0 else -12})
    return rows


if __name__ == "__main__":
    write("11-plan.csv", plan())
    write("11-thresholds.csv", thresholds())
    write("11-storage.csv", costs())
    g, pub, b = load()
    lex = lexemes(g, pub)
    write("11-lexemes.csv", lex)
    write("11-closure-flow.csv", flow(lex))
    write("11-contrasts.csv", contrasts(g, pub))
    write("11-definitions.csv", definitions(g))
    write("11-batch.csv", batch_rows(b))
    write("11-steering.csv", steering(g))
    print("commitment", Counter(r["commitment"] for r in lex), "kinds", Counter(r["kind"] for r in lex))
    print("field", {k: g["field"][k] for k in ("coherence_norm", "error", "regime", "acts", "beta")})

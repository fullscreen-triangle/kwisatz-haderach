"""Products, page 04: Folly, answers-first claim verification.

Every number here is recomputed from folly-search's own decision rule and constants
(the package is private; the rule and constants are restated so that the computation is
checkable):

  threshold    θ* = ln(A / α), A the number of alternatives in the catalogue
               (decision core, dcat_ap_plus_chromatography/status.py: catalogue_threshold)
  margin       sum over independent sources of ln(rate under "yes" / rate under ⊥)
               (status.py: assess; folly/observe.py: ObservationModel.observe)
  rates        folly/observe.py: ILLUSTRATIVE (the design page's rates, not calibrated)
               index and composite grounds 0.60 / 0.05 / 0.05 / 0.30
               symbol and collapsed grounds 0.50 / 0.08 / 0.05 / 0.25
               icon ground 0.40 / 0.10 / 0.05 / 0.20
               (hit_true, hit_false, neg_true, neg_false)

Sources of the cases:
  the worked example        the design page's nine passages; tests/test_search.py::test_worked_example
  the zorbamide fixture     tests/fixtures/provenance, tests/test_provenance.py (readings as the
                            offline test run reports them: document, origin, use, ground, cluster)
  live runs                 folly-search README, "Answers first" and "Narrowing by filled slots"
                            (measured 12, 15 and 16 Nov 2026)
  the CYP vocabulary        data/vocabularies/human-cyp.json (56 reviewed human CYP genes, UniProt,
                            retrieved 2026-11-10)

Writes ../data/04-*.csv.  Standard library only.   python 04-folly.py
"""
import csv
import math
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "data"

RATES = {  # ground: (hit_true, hit_false, neg_true, neg_false)
    "index": (0.60, 0.05, 0.05, 0.30),
    "composite": (0.60, 0.05, 0.05, 0.30),
    "symbol": (0.50, 0.08, 0.05, 0.25),
    "collapsed": (0.50, 0.08, 0.05, 0.25),
    "icon": (0.40, 0.10, 0.05, 0.20),
}


def llr(ground, negated=False):
    ht, hf, nt, nf = RATES[ground]
    return math.log(nt / nf) if negated else math.log(ht / hf)


def theta(alternatives, alpha=0.05):
    return math.log(alternatives / alpha)


def write(name, rows):
    with open(OUT / name, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    print(name, len(rows))


# ---------------------------------------------------------------------------------------------
def thresholds():
    """θ* against the number of alternatives, and how many independent supporting sources of each
    ground a yes/⊥ node needs, with nothing against it, to reach it."""
    cases = {1: "one claim piped in (θ* = ln 20)", 2: "midazolam, live ask (2 claims)",
             3: "zorbamide fixture (3 claims)", 56: "worked example (56 isoform nodes)"}
    rows = []
    for alpha in (0.01, 0.05, 0.10):
        for a in range(1, 61):
            t = theta(a, alpha)
            rows.append({
                "alternatives": a, "alpha": f"α = {alpha:.2f}", "theta": round(t, 4),
                "index_sources_needed": str(math.ceil(t / llr("index"))),
                "symbol_sources_needed": str(math.ceil(t / llr("symbol"))),
                "icon_sources_needed": str(math.ceil(t / llr("icon"))),
                "error_bound_per_node": round(math.exp(-t), 6),
                "case": cases.get(a, "other") if alpha == 0.05 else "other",
            })
    return rows


def weights():
    rows = []
    for g, (ht, hf, nt, nf) in RATES.items():
        rows.append({"ground": g, "reading": "positive (support)", "rate_if_true": ht, "rate_if_not": hf,
                     "nats": round(math.log(ht / hf), 4)})
        rows.append({"ground": g, "reading": "negated (dissent)", "rate_if_true": nt, "rate_if_not": nf,
                     "nats": round(math.log(nt / nf), 4)})
    return rows


# ---------------------------------------------------------------------------------------------
STEPS = [  # passage (paraphrased composite, as on the design page), kind, ground, negated
    ("Midazolam 1'-hydroxylation measured in pooled HLM", "echo: names no isoform", None, False),
    ("Ketoconazole inhibited CYP3A4 (low-nanomolar Ki)", "another class: an inhibition", None, False),
    ("Recombinant CYP3A4 formed 1'-hydroxymidazolam (lab 1)", "support", "index", False),
    ("A review restating lab 1 word for word", "copy of an earlier source", None, False),
    ("Catalysed by 'nifedipine oxidase', an alternative UniProt name (lab 2)", "support", "index", False),
    ("No 1'-hydroxymidazolam without cytochrome b5 (lab 3)", "dissent", "index", True),
    ("The model's own answer: CYP3A4 is the main hydroxylase", "model: never evidence", None, False),
    ("A CYP3A4-selective antibody abolished formation in HLM (lab 4)", "support", "index", False),
    ("CYP3A4 content across donors predicted the rate (lab 5)", "support", "index", False),
]


def worked():
    t = theta(56)
    rows, m, obs = [], 0.0, False
    rows.append({"step": 0, "passage": "before reading", "kind": "start", "delta": 0.0, "value": 0.0,
                 "series": "margin of CYP3A4 over ⊥", "status": "assumed"})
    for i, (text, kind, ground, neg) in enumerate(STEPS, 1):
        d = llr(ground, neg) if ground else 0.0
        m += d
        obs = obs or ground is not None
        status = "assumed" if not obs else ("solved" if m >= t else "declined" if m <= -t else "undecided")
        rows.append({"step": i, "passage": text, "kind": kind, "delta": round(d, 4), "value": round(m, 4),
                     "series": "margin of CYP3A4 over ⊥", "status": status})
    for i in range(0, len(STEPS) + 1):
        rows.append({"step": i, "passage": "θ* = ln(56/0.05)", "kind": "threshold", "delta": 0.0,
                     "value": round(t, 4), "series": "θ* = 7.02", "status": "threshold"})
    return rows


def isoform_nodes():
    vocab = ["CYP1A1", "CYP1A2", "CYP1B1", "CYP2A6", "CYP2A7", "CYP2A13", "CYP2B6", "CYP2C8", "CYP2C9", "CYP2C18",
             "CYP2C19", "CYP2D6", "CYP2D7", "CYP2E1", "CYP2F1", "CYP2J2", "CYP2R1", "CYP2S1", "CYP2U1", "CYP2W1",
             "CYP3A4", "CYP3A5", "CYP3A7", "CYP3A43", "CYP4A11", "CYP4A22", "CYP4B1", "CYP4F2", "CYP4F3", "CYP4F8",
             "CYP4F11", "CYP4F12", "CYP4F22", "CYP4V2", "CYP4X1", "CYP4Z1", "CYP7A1", "CYP7B1", "CYP8B1", "CYP11A1",
             "CYP11B1", "CYP11B2", "CYP17A1", "CYP19A1", "CYP20A1", "CYP21A2", "CYP24A1", "CYP26A1", "CYP26B1",
             "CYP26C1", "CYP27A1", "CYP27B1", "CYP27C1", "CYP39A1", "CYP46A1", "CYP51A1"]
    assert len(vocab) == 56
    # the fixture's observations per node (tests/test_search.py::test_worked_example)
    seen = {
        "CYP3A4": [("index", False)] * 4 + [("index", True)],
        "CYP3A5": [("index", False)] * 2,
        "CYP3A7": [("index", False)],
        "CYP2C8": [("icon", False)],
    }
    t = theta(56)
    rows = []
    for c in vocab:
        o = seen.get(c, [])
        m = sum(llr(g, n) for g, n in o)
        contact = sum(1 for g, n in o if not n and g in ("index", "composite"))
        status = "assumed" if not o else ("solved" if m >= t else "declined" if m <= -t else "undecided")
        grounding = {0: "unsupported", 1: "single-sourced", 2: "two-sourced"}.get(contact, "grounded") if o else "no observation"
        fam = "CYP" + "".join(ch for ch in c[3:5] if ch.isdigit())
        rows.append({"isoform": c, "family": fam, "margin": round(m, 4), "theta": round(t, 4),
                     "status": status, "grounding": grounding, "observations": len(o),
                     "to_threshold": round(max(t - m, 0), 4)})
    return rows


# ---------------------------------------------------------------------------------------------
# Readings of the zorbamide fixture as the offline run reports them (claim, document, origin, use,
# ground, cluster). p03 is a near copy of p01 and joins its cluster; p10 is the plain search's one
# document; the Wikidata statement is a stub with a curated source.
ZORB = [
    ("ZYP1", "p10-review", "plain search's document", "support", "symbol", "p10-review"),
    ("ZYP1", "p01-zyp1", "paper naming both", "support", "index", "p01-zyp1"),
    ("ZYP1", "p02-recombinant", "paper naming both", "support", "index", "p02-recombinant"),
    ("ZYP1", "p03-zyp1-copy", "paper naming both", "support", "index", "p01-zyp1"),
    ("ZYP1", "p05-alias", "paper naming both", "support", "index", "p05-alias"),
    ("ZYP1", "doi:10.9999/zorb.1", "source cited by model A", "support", "index", "doi:10.9999/zorb.1"),
    ("ZYP1", "Wikidata Q1–Q2", "Wikidata statement", "support", "symbol", "wikidata:Q99"),
    ("ZYP2", "p10-review", "plain search's document", "silent", "symbol", "p10-review"),
    ("ZYP2", "p04-zyp2-not", "paper naming both", "dissent", "index", "p04-zyp2-not"),
    ("ZYP2", "p07-table", "paper naming both", "silent", "index", "p07-table"),
    ("ZYP2", "p08-zyp2-panel", "paper naming both", "dissent", "index", "p08-zyp2-panel"),
    ("ZYP2", "p09-zyp2-substrate", "paper naming both", "dissent", "index", "p09-zyp2-substrate"),
    ("ZYP2", "doi:10.9999/zorb.1", "source cited by model A", "silent", "index", "doi:10.9999/zorb.1"),
    ("ZYP9", "p10-review", "plain search's document", "silent", "symbol", "p10-review"),
    ("ZYP9", "p06-mention", "paper naming both", "mention", "symbol", "p06-mention"),
    ("ZYP9", "p07-table", "paper naming both", "silent", "index", "p07-table"),
]


def zorbamide():
    t = theta(3)
    rows, seen, margin = [], set(), {}
    for claim, doc, origin, use, ground, cluster in ZORB:
        counted = use in ("support", "dissent") and (claim, cluster) not in seen
        if counted:
            seen.add((claim, cluster))
        d = llr(ground, use == "dissent") if counted else 0.0
        margin[claim] = margin.get(claim, 0.0) + d
        rows.append({"claim": f"zorbamide metabolised by {claim}", "document": doc, "origin": origin, "use": use,
                     "ground": ground, "counted": "yes" if counted else ("same source as p01" if use in ("support", "dissent") else "no"),
                     "nats": round(d, 4)})
    observed = {c for c, _ in seen}
    verdict = {}
    for c, m in margin.items():
        verdict[c] = ("unread" if c not in observed else "supported" if m >= t else "contradicted" if m <= -t
                      else "undecided")
    for r in rows:
        c = r["claim"].split()[-1]
        r["claim_margin"] = round(margin[c], 4)
        r["verdict"] = verdict[c]
    print("zorbamide margins", {k: round(v, 4) for k, v in margin.items()}, "theta", round(t, 4))
    assert abs(margin["ZYP1"] - 13.6048) < 1e-3 and abs(margin["ZYP2"] + 5.3753) < 1e-3
    return rows


# ---------------------------------------------------------------------------------------------
def runs():
    """Margins against thresholds, over the cases the documents report. Negative margins are leads of ⊥."""
    t2, t3, t1, t56 = theta(2), theta(3), theta(1), theta(56)
    cases = [
        ("live ask, 15 Nov 2026", "midazolam metabolised by CYP3A4", 4 * llr("index") + llr("symbol"), t2,
         "supported", "4 contact-ground sources and 1 symbol-ground source (book's decomposition of 11.77)"),
        ("live ask, 15 Nov 2026", "midazolam metabolised by CYP2C9", llr("index"), t2, "undecided",
         "one sentence, an IC50 table row (table rows are skipped since)"),
        ("zorbamide fixture", "zorbamide metabolised by ZYP1", 4 * llr("index") + 2 * llr("symbol"), t3, "supported",
         "6 independent sources; p03 joins p01"),
        ("zorbamide fixture", "zorbamide metabolised by ZYP2", 3 * llr("index", True), t3, "contradicted",
         "3 dissenting sources"),
        ("zorbamide fixture", "zorbamide metabolised by ZYP9", 0.0, t3, "unread", "one mention, no relation word"),
        ("claim piped in (CLI test)", "zorbamide metabolised by ZYP2 (alone)", 3 * llr("index", True), t1,
         "contradicted", "one claim: θ* = ln 20"),
        ("worked example (schema search)", "CYP3A4 catalyses midazolam 1'-OH", 4 * llr("index") + llr("index", True), t56,
         "supported", "4 for, 1 against"),
        ("worked example (schema search)", "CYP3A5 catalyses midazolam 1'-OH", 2 * llr("index"), t56, "undecided", "two-sourced"),
        ("worked example (schema search)", "CYP3A7 catalyses midazolam 1'-OH", llr("index"), t56, "undecided", "single-sourced"),
        ("worked example (schema search)", "CYP2C8 catalyses midazolam 1'-OH", llr("icon"), t56, "undecided",
         "a docking prediction: icon ground only"),
    ]
    rows = []
    for run, claim, m, t, verdict, note in cases:
        rows.append({"run": run, "claim": claim, "margin": round(m, 4), "theta": round(t, 4),
                     "low": round(min(0.0, m), 4), "high": round(max(0.0, m), 4),
                     "lead_over_threshold": round(abs(m) - t, 4), "verdict": verdict, "note": note})
    return rows


def tree():
    """Counts measured against Europe PMC on 12 Nov 2026 (folly-search README)."""
    paths = [
        ("biocatalysis tree", 0, "transaminase, no context words", 88995),
        ("biocatalysis tree", 1, "+ biocatalysis context words", 629),
        ("biocatalysis tree", 2, "with full text", 195),
        ("biocatalysis tree", 3, "+ buffer = HEPES (Methods)", 48),
        ("biocatalysis tree", 4, "+ analysis = LC-MS", 8),
        ("biocatalysis tree", 5, "+ ionisation = ESI (only below LC-MS)", 6),
        ("biocatalysis tree", 6, "+ stationary phase = C18", 4),
        ("request from another tool", 0, "context words alone", 300238),
        ("request from another tool", 1, "+ transaminase", 921),
        ("request from another tool", 2, "+ acetophenone", 95),
        ("request from another tool", 3, "+ HEPES (Methods)", 16),
    ]
    rows = []
    for run, depth, label, n in paths:
        rows.append({"path": run, "depth": depth, "filter": label, "papers": n, "log10_papers": round(math.log10(n), 4)})
    return rows


if __name__ == "__main__":
    write("04-thresholds.csv", thresholds())
    write("04-weights.csv", weights())
    write("04-worked-example.csv", worked())
    write("04-isoform-nodes.csv", isoform_nodes())
    write("04-zorbamide.csv", zorbamide())
    write("04-runs.csv", runs())
    write("04-filter-tree.csv", tree())

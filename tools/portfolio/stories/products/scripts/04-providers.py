"""Products, page 04: Folly's provider layer (models answer contracts, sources settle them).

Every number here is recomputed from folly-search's provider layer and its decision rule
(the package is private; the rules and constants are restated so that the computation is
checkable):

  status table   folly/data/provider-status.toml: every native outcome has one row, and each row
                 says what the outcome does to a node (an observation, or a refusal sentence
                 `<label>: <blocker>`); an outcome with no row is folly's own defect
                 (folly/providers/status.py: translate)
  calibration    folly/providers/ledger.py: Laplace-smoothed rates (k + 1) / (n + 2), kept within
                 [0.02, 0.98] (FLOOR), counted from MIN_SETTLED = 5 settled reports; an `each`
                 cell said to hold moves the node by ln(P(holds | true) / P(holds | false))
  threshold      θ* = ln(A / α), α = 0.05 (decision core: catalogue_threshold)
  rates          folly/observe.py: ILLUSTRATIVE; contact ground support ln 12, symbol ground
                 support ln 6.25, contact ground dissent ln(1/6)
  the loop       folly/providers/run.py: propose, freeze, report, witness, settle, decide

Sources of the cases (tests/test_providers.py, against tests/fixtures/provenance):
  test_a_run_settles_on_sources_and_keeps_actors_out_until_calibrated
  test_a_calibrated_cluster_decides_what_sources_cannot_reach
  test_a_calibrated_cluster_never_overturns_the_sources
  test_agreement_is_one_witness_not_many
  test_one_contracts_and_calibration_by_accuracy
The book also ran these scenarios with the package on the fixtures (10 December 2026) and the
margins below agree with that run to four decimals: ZYP1 6.8024, ZYP2 5.3753, ZYP9 3.0445.

Writes ../data/04-lanes.csv, 04-status.csv, 04-calibration.csv, 04-contracts.csv.
Standard library only.   python 04-providers.py
"""
import csv
import math
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "data"
ALPHA = 0.05
FLOOR = 0.02
MIN_SETTLED = 5


def write(name, rows):
    with open(OUT / name, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    print(name, len(rows))


def theta(a, alpha=ALPHA):
    return math.log(a / alpha)


# ---------------------------------------------------------------------------------------------
# 1  The lanes: who feeds which step of a contract run (run.py; the charter's loop).

PERSON, MODELS, SOURCES, CORE, LEDGER = (
    "the person", "models (actors)", "search engines (sources)", "coordinator and decision core", "the ledger")
LANE = {
    "question": PERSON, "contract file": PERSON, "a person's settlement": PERSON,
    "reader model: positions and assumptions": MODELS,
    "1 propose: every model lists candidates": MODELS,
    "2 report: every model answers every contract, blind": MODELS,
    "3 witness: sources read every cell, in rounds": SOURCES,
    "freeze: union of candidates, digest recorded": CORE,
    "4 settle: decided on the sources alone": CORE,
    "one averaged observation for all models": CORE,
    "6 decide: margin against θ*": CORE,
    "node states, margins, needs, stage key": CORE,
    "ledger: reports and settlements, append-only": LEDGER,
    "5 calibrate: each model version's record": LEDGER,
    "next run": PERSON,
}
EDGES = [  # source, target, what passes, how it can reach a status
    ("question", "reader model: positions and assumptions", "the question", "setup"),
    ("reader model: positions and assumptions", "1 propose: every model lists candidates", "positions without cells", "setup"),
    ("contract file", "freeze: union of candidates, digest recorded", "contracts with their cells", "setup"),
    ("1 propose: every model lists candidates", "freeze: union of candidates, digest recorded", "candidates and spellings", "setup"),
    ("freeze: union of candidates, digest recorded", "2 report: every model answers every contract, blind", "frozen contracts, cells in each model's own order", "setup"),
    ("freeze: union of candidates, digest recorded", "3 witness: sources read every cell, in rounds", "frozen cells and their spellings", "setup"),
    ("3 witness: sources read every cell, in rounds", "4 settle: decided on the sources alone", "one observation per independent source", "sources: settle and decide"),
    ("3 witness: sources read every cell, in rounds", "6 decide: margin against θ*", "one observation per independent source", "sources: settle and decide"),
    ("4 settle: decided on the sources alone", "ledger: reports and settlements, append-only", "settlements, basis sources", "record"),
    ("a person's settlement", "ledger: reports and settlements, append-only", "settlements, basis person", "record"),
    ("2 report: every model answers every contract, blind", "ledger: reports and settlements, append-only", "every report and refusal", "record"),
    ("ledger: reports and settlements, append-only", "5 calibrate: each model version's record", "latest report on each settled node", "record"),
    ("5 calibrate: each model version's record", "one averaged observation for all models", "rates per model version, from 5 settled reports", "models: one averaged observation"),
    ("2 report: every model answers every contract, blind", "one averaged observation for all models", "this run's reports", "models: one averaged observation"),
    ("one averaged observation for all models", "6 decide: margin against θ*", "one observation, only on nodes the sources left open", "models: one averaged observation"),
    ("6 decide: margin against θ*", "node states, margins, needs, stage key", "statuses and states", "output"),
    ("node states, margins, needs, stage key", "next run", "needs: candidates, evidence, reach", "output"),
]
SHORT = {  # the names the figure draws; the long names above say what each step does
    "reader model: positions and assumptions": "reader model",
    "1 propose: every model lists candidates": "1 propose",
    "2 report: every model answers every contract, blind": "2 report",
    "3 witness: sources read every cell, in rounds": "3 witness",
    "freeze: union of candidates, digest recorded": "freeze",
    "4 settle: decided on the sources alone": "4 settle",
    "one averaged observation for all models": "models as one",
    "6 decide: margin against θ*": "6 decide",
    "node states, margins, needs, stage key": "node states",
    "ledger: reports and settlements, append-only": "ledger",
    "5 calibrate: each model version's record": "5 calibrate",
}
write("04-lanes.csv", [{"source": SHORT.get(s, s), "target": SHORT.get(t, t), "lane": LANE[s], "carries": c, "path": p}
                       for s, t, c, p in EDGES])

# ---------------------------------------------------------------------------------------------
# 2  The status table (provider-status.toml): one line per native outcome, from its row to its effect.

TABLE = [  # row, effect (observation, or the refusal's label: blocker), natives
    ("published", "observation", ["model:answered", "source:answered"]),
    ("empty-finding", "observation", ["source:empty"]),
    ("not-known", "underdetermined: corpus", ["model:unknown"]),
    ("declined-by-model", "unsupported: model", ["model:refusal"]),
    ("no-access", "unsupported: model", ["http:401", "http:403", "http:404", "key:missing", "model:unknown-model"]),
    ("not-finished", "exhausted: budget", ["http:408", "http:429", "http:5xx", "net:timeout", "net:connection"]),
    ("over-budget", "refused: budget", ["budget:spent"]),
    ("out-of-scope", "refused: plan", ["scope:private"]),
    ("cannot-serve", "unsupported: model", ["capability:missing"]),
    ("unreadable", "unparsable: engine", ["answer:not-json", "answer:shape", "answer:unknown-cell"]),
    ("defect", "defect: engine", ["answer:not-asked"]),
    ("no row: folly's own defect", "defect: engine", ["an unlisted outcome (e.g. http:418)"]),
]
rows = []
for row, effect, natives in TABLE:
    learns = "an observation" if effect == "observation" else "nothing: a refusal"
    for n in natives:
        family = n.split(":", 1)[0] if ":" in n and not n.startswith("an ") else "unlisted"
        rows.append({"source": row, "target": effect, "native": n, "family": family, "learns": learns})
write("04-status.csv", rows)

# ---------------------------------------------------------------------------------------------
# 3  What a calibrated cluster of models can add to one `each` node (ledger.py).


def rate(k, n):
    return min(1 - FLOOR, max(FLOOR, (k + 1) / (n + 2)))


def cluster_nats(settled, right):
    """ln P(holds|true)/P(holds|false) for a record of `settled` cells, half holding, a share
    `right` of them answered correctly. Zero below MIN_SETTLED: the reports do not count."""
    if settled < MIN_SETTLED:
        return 0.0
    half = settled / 2
    p_t = rate(right * half, half)
    p_f = rate((1 - right) * half, half)
    return math.log(p_t / p_f)


def alone(nats):
    """The largest catalogue (alternatives A) in which this observation alone clears θ*."""
    a = math.floor(ALPHA * math.exp(nats) + 1e-9)
    return "none" if a < 1 else f"A ≤ {a}" if a > 1 else "A = 1 only"


rows = []
for record, right in (("a perfect record", 1.0), ("90 % right", 0.9), ("75 % right", 0.75), ("50 % right (a coin)", 0.5)):
    for n in range(0, 121, 2):
        v = cluster_nats(n, right)
        rows.append({"settled": n, "series": record, "nats": round(v, 4),
                     "counts": "yes" if n >= MIN_SETTLED else "no: fewer than 5 settled",
                     "decides_alone": alone(v) if n >= MIN_SETTLED else "none"})
for a in (1, 2, 3):
    for n in range(0, 121, 4):
        rows.append({"settled": n, "series": f"θ* for A = {a} ({theta(a):.2f})", "nats": round(theta(a), 4),
                     "counts": "threshold line", "decides_alone": "threshold line"})
for n in range(0, 121, 4):
    rows.append({"settled": n, "series": "ceiling ln 49 (3.89)", "nats": round(math.log(49), 4),
                 "counts": "threshold line", "decides_alone": "threshold line"})
write("04-calibration.csv", rows)

# ---------------------------------------------------------------------------------------------
# 4  Contract runs on the zorbamide fixture (test_providers.py), margins in closed form.

ZYP1 = 2 * math.log(12) + math.log(6.25)        # p01 (with its copy p03), p02: contact; the review p10: symbol
ZYP2 = -3 * math.log(6)                          # p04, p08, p09: three contact-ground dissents
CAL = cluster_nats(40, 1.0)                      # 20 compounds x 2 cells, all right: ln 21
T1, T3 = theta(1), theta(3)

CASES = [  # scenario, node, signed margin, θ*, status, state, the models' lead, need
    ("A: an uncalibrated model says all three hold", "ZYP1", ZYP1, T3, "solved", "convergent", "not counted (2 of 5 reports)", "none"),
    ("A: an uncalibrated model says all three hold", "ZYP2", ZYP2, T3, "declined", "convergent", "not counted (2 of 5 reports)", "none"),
    ("A: an uncalibrated model says all three hold", "ZYP9", 0.0, T3, "assumed", "assumed", "not counted (2 of 5 reports)", "reach"),
    ("B: a calibrated model, ZYP9 alone (A = 1)", "ZYP9", CAL, T1, "solved", "unconfirmed", "ZYP9", "corroboration"),
    ("C: the same model, all three cells (A = 3)", "ZYP1", ZYP1, T3, "solved", "convergent", "none", "none"),
    ("C: the same model, all three cells (A = 3)", "ZYP2", ZYP2, T3, "declined", "convergent", "none", "none"),
    ("C: the same model, all three cells (A = 3)", "ZYP9", CAL, T3, "undecided", "open", "ZYP9", "evidence"),
    ("D: a calibrated contrarian says ZYP2 holds (A = 1)", "ZYP2", ZYP2, T1, "declined", "contested", "ZYP2", "a person"),
    ("E: four identical calibrated models, ZYP9 alone (A = 1)", "ZYP9", CAL, T1, "solved", "unconfirmed", "ZYP9", "corroboration"),
    ("F: a one-of contract over the three cells (A = 3)", "which enzyme: ZYP1", ZYP1, T3, "solved", "convergent", "not counted (1 of 5 reports)", "none"),
]
rows = []
for scen, node, m, t, status, state, lead, need in CASES:
    rows.append({"scenario": scen, "node": f"{scen[0]}: {node}", "margin": round(m, 4), "theta": round(t, 4),
                 "low": round(min(0.0, m), 4), "high": round(max(0.0, m), 4),
                 "lead_over_threshold": round(abs(m) - t, 4), "status": status, "state": state,
                 "models_lead": lead, "need": need})
write("04-contracts.csv", rows)

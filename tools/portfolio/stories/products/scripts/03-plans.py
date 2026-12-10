"""Chapter 03 figures, part 1: what a Staged HFQ plan decides before and at each step.

Staged HFQ is a design proposal; nothing in it is implemented. Every table here is the book's
re-computation from the rules the proposal and the HFQ manuscript state, never a measurement.

  03-verdicts.csv      all 2^9 truth assignments of the nine ordered verdict tests, each with the
                       verdict Staged HFQ's order assigns and the verdict HFQ's (R1)-(R6) would
  03-capabilities.csv  HFQ's own Req table (hegel ckg/validation-federated/hfq/adapters.py,
                       PREDICATE_FEATURES) against the sources the worked plan declares, both
                       as declared and as verified
  03-addresses.csv     a small role facet compiled to addresses; subsumption as prefix
                       comparison; the receiver's fibre
Standard library only.
"""
import csv
import itertools
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent / "data"


def write(name, header, rows):
    with open(DATA / name, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(rows)
    print(name, len(rows), "rows")


# 1. The ordered verdict list ---------------------------------------------------------------
# Tests in the order of the explainer's Figure 3. The first that holds decides.
TESTS = [
    ("static", "plan failed the static check", "unsupported", "model"),
    ("starved", "an input is non-answered, or retention below expectation", "starved", "corpus"),
    ("budget", "budget below the cost at this input size", "refused", "budget"),
    ("unfinished", "issued but not finished within budget", "exhausted", "engine"),
    ("inert", "a constraint is inert, or a control cannot fail", "inert", "not fixed"),
    ("subfloor", "difference below the declared floor", "subfloor", "not fixed"),
    ("nomargin", "observed, but no margin reaches theta*", "underdetermined", "not fixed"),
    ("unobserved", "nothing observed at this stage", "absent", "not fixed"),
    ("certempty", "empty, exclusions witnessed or closure declared", "certified-empty", "none"),
]
ORDER = [t[2] for t in TESTS] + ["answered"]


def staged(bits):
    for (key, _, verdict, blocker), b in zip(TESTS, bits):
        if b:
            return verdict, blocker
    return "answered", "none"


def hfq(bits):
    """HFQ's (R1)-(R6): starved first, then unsupported, refused, exhausted, empty, answered.
    HFQ has no inert, subfloor or margin verdicts; a step that observed something answers."""
    t = dict(zip([k for k, *_ in TESTS], bits))
    if t["starved"]:
        return "starved"
    if t["static"]:
        return "unsupported"
    if t["budget"]:
        return "refused"
    if t["unfinished"]:
        return "exhausted"
    if t["unobserved"] or t["certempty"]:
        return "empty"
    return "answered"


rows = []
for bits in itertools.product((0, 1), repeat=len(TESTS)):
    v, blk = staged(bits)
    first = ORDER.index(v)
    n_true = sum(bits)
    masked = sum(bits[first + 1:]) if v != "answered" else 0
    rows.append(["".join(map(str, bits)), v, blk, "payload" if v == "answered" else "no payload",
                 f"rule {first + 1}", n_true, str(n_true), masked, hfq(bits),
                 "agree" if hfq(bits) == v or (v in ("absent", "certified-empty") and hfq(bits) == "empty") else "differ"])
write("03-verdicts.csv", ["assignment", "verdict", "blocker", "payload", "rule", "conditions_true",
                          "conditions_true_n", "masked", "hfq_verdict", "orders"], rows)
for v in ORDER:
    print(f"  {v:16s}", sum(1 for r in rows if r[1] == v))
print("  differ:", sum(1 for r in rows if r[-1] == "differ"))

# 2. Capabilities, declared and verified ---------------------------------------------------
# HFQ's Req table, verbatim from adapters.py.
REQ = {
    "descendants_of": {"path"}, "ancestors_of": {"path"}, "record": {"lookup"},
    "link": {"lookup", "link"}, "reactions_consuming": {"pattern", "bind"},
    "reactions_producing": {"pattern", "bind"}, "enzyme_of": {"pattern", "bind"},
    "participants_of": {"pattern", "bind"}, "count_of": {"pattern", "agg"},
    "matching": {"pattern", "regex"}, "excluding": {"pattern", "neg"},
    "ranked_by": {"pattern", "order"}, "restricted": {"pattern", "filter"},
}
# The worked plan's declarations (explainer, "Worked plan"). A source with no `verified`
# clause has nothing verified: the proposal's open decision says only differential testing
# produces `verified`.
SOURCES = {
    "RHEA": ({"pattern", "path", "bind", "filter", "batch"}, {"pattern", "bind", "filter"}),
    "UNIPROT": ({"lookup", "link", "batch"}, set()),
    "EPMC": ({"lookup", "count"}, set()),
}
rows = []
for src, (declared, verified) in SOURCES.items():
    for basis, caps in (("declared", declared), ("verified", verified)):
        for pred, req in REQ.items():
            missing = sorted(req - caps)
            rows.append([src, basis, pred, len(missing), " ".join(missing) or "-",
                         "admitted" if not missing else "refused before contact"])
write("03-capabilities.csv", ["source", "basis", "predicate", "missing_n", "missing", "check"], rows)
for src in SOURCES:
    for basis in ("declared", "verified"):
        n = sum(1 for r in rows if r[0] == src and r[1] == basis and r[3] == 0)
        print(f"  {src:8s} {basis:9s} admits {n}/13")

# 3. Addresses and fibres ------------------------------------------------------------------
# The explainer's facet chain participant < catalyst < used_catalyst, with the sibling roles
# its expected graph names (substrate) and one more (product) for contrast. One trit per level.
ADDR = {"participant": "0", "catalyst": "00", "used_catalyst": "000", "substrate": "01", "product": "02"}
FIBRE = {"used_catalyst": "prov:used", "catalyst": "prov:used"}   # the receiver's declared fibre
rows = []
for a, b in itertools.product(ADDR, ADDR):
    pa, pb = ADDR[a], ADDR[b]
    if a == b:
        rel = "same"
    elif pa.startswith(pb):
        rel = "below (a under b)"
    elif pb.startswith(pa):
        rel = "above (b under a)"
    else:
        rel = "unrelated"
    k = 0
    while k < min(len(pa), len(pb)) and pa[k] == pb[k]:
        k += 1
    merged = a != b and FIBRE.get(a) is not None and FIBRE.get(a) == FIBRE.get(b)
    rows.append([a, b, pa, pb, rel, k, "merged by the receiver" if merged else ("same" if a == b else "kept apart"),
                 "refused if a step tells them apart" if merged else "allowed"])
write("03-addresses.csv", ["a", "b", "address_a", "address_b", "relation", "shared_prefix",
                           "receiver", "relax"], rows)

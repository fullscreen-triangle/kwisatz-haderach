"""Chapter 02 figures: Enthalpy's six-holder demonstration, re-computed.

The book re-implements, in the standard library, the rules the Enthalpy specification states:
acts identified by the SHA-256 of their canonical JSON; a `within` act leaves some cells of a
respect possible; witnessed acts intersect; a position is determined when one cell remains and
corroborated when three holders force it alone; a contract is a file whose name is the hash of
{item, respect, requires}; a node, in one step, answers every contract whose position changed
since it last looked, passes each answer through its release boundary (respects named, coarsening,
a budget in bits), and appends a `rest` naming the state it looked at where it has nothing to add.

The inputs are what each holder of the demonstration can say on each position, as the explainer
publishes it (the released cells, the declines and the budgets), not the holders' private tables.
Fay's paraxanthine reading is given only as an interval two cells wide: its location never left
fay's node, and only its width matters to the budget. The script checks that the re-computation
reaches the demonstration's published end state: a fixed point after 3 rounds, 58 acts, six
contracts with the outcomes the explainer lists.
"""
import csv
import hashlib
import json
import math
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent / "data"


def write(name, header, rows):
    with open(DATA / name, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(rows)
    print(name, len(rows), "rows")


def canonical(v):
    return json.dumps(v, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def sha(v):
    return hashlib.sha256(canonical(v).encode("utf-8")).hexdigest()


# The schema: a quantity respect is [lo, hi) cut into cells of one resolution; a listed respect
# is a finite list of cells.
SIZE = {"retention_factor": 400, "retention_time": 3000, "holdup_time": 500, "peak_shape": 3}
SHAPES = ["symmetric", "tailing", "fronting"]
RES = {"retention_factor": 0.05}

CAF, THB, PXN, TMX = ("caffeine@C18-A", "theobromine@C18-A", "paraxanthine@C18-A",
                      "1,3,7-trimethylxanthine@C18-A")
NAMES = {CAF: "caffeine", THB: "theobromine", PXN: "paraxanthine", TMX: "1,3,7-trimethylxanthine"}
WITNESSING = {"measured", "computed", "stated"}

# What each holder can say, by position: (method, cells as the holder's node would put them
# forward). Retention time is held by ana and ben, but no policy names it.
CAN = {
    "ana": {(CAF, "retention_time"): ("measured", [[0, 0]]),
            (CAF, "retention_factor"): ("computed", [[89, 91]]),
            (THB, "retention_factor"): ("computed", [[31, 32]]),
            (CAF, "peak_shape"): ("measured", ["tailing"])},
    "ben": {(CAF, "retention_time"): ("measured", [[0, 0]]),
            (CAF, "retention_factor"): ("computed", [[89, 91]]),   # widened to [88, 91] by coarsen 2
            (CAF, "peak_shape"): ("measured", ["tailing"])},
    "chi": {(CAF, "retention_factor"): ("stated", [[90, 91]]),
            (CAF, "peak_shape"): ("stated", ["tailing"])},
    "dan": {(THB, "retention_factor"): ("measured", [[41, 42]])},
    "eve": {(CAF, "retention_factor"): ("stated", [[88, 90]])},
    "fay": {(PXN, "retention_factor"): ("computed", [[0, 1]])},    # two cells wide; location withheld
}
POLICY = {  # respect -> (coarsen, budget in bits); a respect not named never leaves
    "ana": {"retention_factor": (1, 8.0), "peak_shape": (1, math.inf)},
    "ben": {"retention_factor": (2, 8.0), "peak_shape": (1, math.inf)},
    "chi": {"retention_factor": (1, math.inf), "peak_shape": (1, math.inf)},
    "dan": {"retention_factor": (1, math.inf)},
    "eve": {"retention_factor": (1, math.inf)},
    "fay": {"retention_factor": (1, 3.0)},
}
ORDER = ["ana", "ben", "chi", "dan", "eve", "fay"]


# Possible sets ------------------------------------------------------------------------
def full(respect):
    return frozenset(SHAPES) if respect == "peak_shape" else (0, SIZE[respect] - 1)


def meet(respect, a, b):
    if respect == "peak_shape":
        return a & b
    if a is None or b is None:
        return None
    lo, hi = max(a[0], b[0]), min(a[1], b[1])
    return (lo, hi) if lo <= hi else None


def of_cells(respect, cells):
    return frozenset(cells) if respect == "peak_shape" else tuple(cells[0])


def size(respect, p):
    if respect == "peak_shape":
        return len(p)
    return 0 if p is None else p[1] - p[0] + 1


def bits(respect, p):
    n = size(respect, p)
    return math.inf if n == 0 else math.log2(SIZE[respect] / n)


# Acts -------------------------------------------------------------------------------
SEQ = [0]


def act(kind, holder, method, body, at=None):
    if at is None:
        SEQ[0] += 1
        at = f"t{SEQ[0]:04d}"
    core = {"kind": kind, "holder": holder, "method": method, "at": at, "body": body}
    return {"id": sha(core), **core}


def pos_of(a):
    b = a["body"]
    return (b["item"], b["respect"]) if "item" in b and "respect" in b else None


# Standings --------------------------------------------------------------------------
def standings(stage, contracts):
    within, declines, touch, rests, commits = {}, {}, {}, {}, []
    for a in stage:
        p = pos_of(a)
        if a["kind"] == "within":
            within.setdefault(p, []).append(a)
            touch.setdefault(("pos", p), []).append(a["id"])
        elif a["kind"] == "decline":
            declines.setdefault(p, []).append(a)
            touch.setdefault(("pos", p), []).append(a["id"])
        elif a["kind"] == "commit":
            commits.append(a)
            for x in (a["body"]["a"], a["body"]["b"]):
                touch.setdefault(("item", x), []).append(a["id"])
        elif a["kind"] == "install":
            touch.setdefault(("writes", a["body"]["writes"]), []).append(a["id"])
        elif a["kind"] == "rest":
            rests.setdefault(a["body"]["contract"], {}).setdefault(a["holder"], set()).add(a["body"]["seen"])
    positions = set(within) | set(declines) | {c["pos"] for c in contracts}
    W = {}
    for p in positions:
        w = full(p[1])
        for a in within.get(p, []):
            if a["method"] in WITNESSING:
                w = meet(p[1], w, of_cells(p[1], a["body"]["cells"]))
        W[p] = w
    same = {}
    for c in commits:
        same.setdefault(c["body"]["a"], set()).add(c["body"]["b"])
        same.setdefault(c["body"]["b"], set()).add(c["body"]["a"])
    out = {}
    for p in positions:
        item, r = p
        w = W[p]
        here = within.get(p, [])
        st = {"status": "open", "remaining": w, "holders": sorted({a["holder"] for a in here}),
              "forcing": [], "corroborated": False, "declines": declines.get(p, [])}
        if size(r, w) == 0:
            st["status"] = "contested"
        elif size(r, w) == 1:
            per = {}
            for a in here:
                if a["method"] in WITNESSING:
                    per[a["holder"]] = meet(r, per.get(a["holder"], full(r)), of_cells(r, a["body"]["cells"]))
            st["status"] = "determined"
            st["forcing"] = sorted(h for h, q in per.items() if size(r, q) == 1)
            st["corroborated"] = len(st["forcing"]) >= 3
        else:
            assumed = None
            for other in same.get(item, ()):
                if (other, r) in W:
                    assumed = meet(r, w if assumed is None else assumed, W[(other, r)])
            if assumed is not None and size(r, assumed) == 1:
                st["status"], st["remaining"] = "assumed", assumed
            elif size(r, w) < SIZE[r]:
                st["status"] = "narrowed"
        out[p] = st
    members = sorted({a["holder"] for a in stage})
    rows = []
    for c in sorted(contracts, key=lambda c: c["id"]):
        p = c["pos"]
        ids = set(touch.get(("pos", p), ())) | set(touch.get(("item", p[0]), ())) | set(touch.get(("writes", p[1]), ()))
        seen = sha(sorted(ids))
        rested = sorted(h for h, s in rests.get(c["id"], {}).items() if seen in s)
        waiting = [h for h in members if h not in rested]
        rows.append({**c, "seen": seen, "rested": rested, "waiting": waiting,
                     "state": contract_state(c, out[p], waiting)})
    return out, rows


def contract_state(c, st, waiting):
    if st["status"] == "determined" and (c["requires"] == "determined" or st["corroborated"]):
        return "convergent"
    if st["status"] == "contested":
        return "contested"
    if waiting:
        return "open"
    if st["status"] in ("assumed", "unconfirmed"):
        return st["status"]
    if not st["holders"]:
        return "declined" if st["declines"] else "starved"
    if st["status"] == "determined":
        return "uncorroborated"
    return "underdetermined"


# The release boundary ---------------------------------------------------------------
def release(holder, cand, released):
    item, r = pos_of(cand)
    pol = POLICY[holder].get(r)
    if pol is None:
        return act("decline", holder, "declared", {"item": item, "respect": r,
                                                    "reason": f"{r} is not released by this holder"})
    k, budget = pol
    cells = cand["body"]["cells"]
    if r != "peak_shape":
        (a, b), = cells
        cells = [[(a // k) * k, min(SIZE[r] - 1, (b // k + 1) * k - 1)]]
    so_far = full(r)
    mine = [x for x in released if x["kind"] == "within" and pos_of(x) == (item, r)]
    for x in mine:
        so_far = meet(r, so_far, of_cells(r, x["body"]["cells"]))
    after = meet(r, so_far, of_cells(r, cells))
    if mine and size(r, after) == size(r, so_far) and size(r, after) > 0:
        return act("decline", holder, "declared", {"item": item, "respect": r,
                                                    "reason": "already released; a new act would exclude nothing"})
    b = bits(r, after)
    if b > budget + 1e-9:
        return act("decline", holder, "declared", {"item": item, "respect": r,
                                                    "reason": f"budget: releasing would exclude {b:.2f} bits of {budget:g} for this item"})
    return act("within", holder, cand["method"], {"item": item, "respect": r, "cells": cells})


# The run ----------------------------------------------------------------------------
def contract(item, respect, requires="determined"):
    content = {"item": item, "respect": respect, "requires": requires}
    return {"id": sha(content), "pos": (item, respect), "requires": requires}


def run(order):
    SEQ[0] = 0
    stage = [act("install", "ana", "declared", {"name": "retention-factor", "writes": "retention_factor",
                                                 "reads": ["retention_time", "holdup_time"]}),
             act("commit", "ben", "declared", dict(zip(("kind", "a", "b"), ("same", *sorted((TMX, CAF))))))]
    contracts = [contract(CAF, "retention_factor"), contract(CAF, "retention_time"),
                 contract(THB, "retention_factor"), contract(PXN, "retention_factor"),
                 contract(CAF, "peak_shape"), contract(TMX, "retention_factor")]
    trace = [(0, a) for a in stage]
    for rnd in range(1, 21):
        added = 0
        for h in order:
            _, rows = standings(stage, contracts)
            mine = [a for a in stage if a["holder"] == h]
            looked = {(a["body"]["contract"], a["body"]["seen"]) for a in mine if a["kind"] == "rest"}
            st, _ = standings(stage, contracts)
            new = []
            for row in rows:
                if (row["id"], row["seen"]) in looked:
                    continue
                p = row["pos"]
                here = st.get(p)
                settled = here is not None and here["status"] == "determined" and here["corroborated"]
                answered = any(a["kind"] == "within" and pos_of(a) == p for a in mine + new)
                got = []
                if not settled and not answered and p in CAN[h]:
                    method, cells = CAN[h][p]
                    cand = {"kind": "within", "method": method, "body": {"item": p[0], "respect": p[1], "cells": cells}}
                    out = release(h, cand, mine + new + got)
                    dup = out["kind"] == "decline" and any(
                        a["kind"] == "decline" and pos_of(a) == p and a["body"]["reason"] == out["body"]["reason"]
                        for a in mine + new + got)
                    if not dup:
                        got.append(out)
                if got:
                    new.extend(got)
                else:
                    new.append(act("rest", h, "declared", {"contract": row["id"], "seen": row["seen"]}, at=""))
            stage.extend(new)
            trace.extend((rnd, a) for a in new)
            added += len(new)
        if added == 0:
            return rnd, stage, contracts, trace
    raise RuntimeError("no fixed point")


rounds, stage, contracts, trace = run(ORDER)
st, rows = standings(stage, contracts)
states = {NAMES[r["pos"][0]] + " / " + r["pos"][1]: r["state"] for r in rows}
print("rounds", rounds, "acts", len(stage), states)
assert rounds == 3 and len(stage) == 58, (rounds, len(stage))
assert states == {"caffeine / retention_factor": "convergent", "caffeine / peak_shape": "convergent",
                  "theobromine / retention_factor": "contested", "paraxanthine / retention_factor": "declined",
                  "caffeine / retention_time": "declined", "1,3,7-trimethylxanthine / retention_factor": "assumed"}
rev_rounds, rev_stage, rev_contracts, _ = run(list(reversed(ORDER)))
rev_st, rev_rows = standings(rev_stage, rev_contracts)
assert {r["id"]: r["state"] for r in rev_rows} == {r["id"]: r["state"] for r in rows}
print("reversed order:", rev_rounds, "rounds,", len(rev_stage), "acts, same outcomes")

# 1. The cells each holder left possible, caffeine and theobromine --------------------
rows_cells = []
labels = {}
for p, window in (((CAF, "retention_factor"), range(84, 96)), ((THB, "retention_factor"), range(28, 46))):
    for c in window:
        labels[c] = f"{c * 0.05:.2f}"
    per = {}
    for a in stage:
        if a["kind"] == "within" and pos_of(a) == p:
            per[a["holder"]] = (a["method"], of_cells(p[1], a["body"]["cells"]))
    for h, (method, (lo, hi)) in sorted(per.items()):
        for c in range(lo, hi + 1):
            rows_cells.append([NAMES[p[0]], h, method, f"{c * 0.05:.2f}", round(c * 0.05, 2), round((c + 1) * 0.05, 2),
                               hi - lo + 1, round(math.log2(400 / (hi - lo + 1)), 3)])
    w = st[p]["remaining"]
    if w is not None:
        for c in range(w[0], w[1] + 1):
            rows_cells.append([NAMES[p[0]], "all together", "intersection", f"{c * 0.05:.2f}", round(c * 0.05, 2),
                               round((c + 1) * 0.05, 2), w[1] - w[0] + 1, round(math.log2(400 / (w[1] - w[0] + 1)), 3)])
write("02-demo-cells.csv", ["compound", "holder", "method", "cell", "k_low", "k_high", "cells_left", "bits"], rows_cells)
print("cell domain:", [labels[c] for c in sorted(labels)])

# 2. Disclosure: bits = log2(full / remaining), the curve and the demo's releases --------
rows_bits = []
for n in range(1, 401):
    rows_bits.append(["retention factor, 400 cells", "(curve)", "(curve)", n, round(n / 400, 5), round(math.log2(400 / n), 4), "(curve)", "curve"])
for n in range(1, 4):
    rows_bits.append(["peak shape, 3 cells", "(curve)", "(curve)", n, round(n / 3, 5), round(math.log2(3 / n), 4), "(curve)", "curve"])
for a in stage:
    if a["kind"] == "within":
        item, r = pos_of(a)
        q = of_cells(r, a["body"]["cells"])
        n = size(r, q)
        budget = POLICY[a["holder"]][r][1]
        rows_bits.append(["released by a holder", a["holder"], f"{NAMES[item]} / {r.replace('_', ' ')}", n, round(n / SIZE[r], 5),
                          round(math.log2(SIZE[r] / n), 4), "none" if budget == math.inf else f"{budget:g} bits", "released"])
    elif a["kind"] == "decline" and "budget" in a["body"]["reason"]:
        rows_bits.append(["released by a holder", a["holder"], f"{NAMES[a['body']['item']]} / retention factor", 2, 0.005,
                          round(math.log2(200), 4), "3 bits", "declined: over budget"])
write("02-disclosure.csv", ["series", "holder", "position", "cells_left", "fraction_left", "bits", "budget", "outcome"], rows_bits)

# 3. The act log, round by round --------------------------------------------------------
short = {r["id"]: f"{NAMES[r['pos'][0]]} / {r['pos'][1].replace('_', ' ')}" for r in rows}
rows_trace = []
for seq, (rnd, a) in enumerate(trace, 1):
    if a["kind"] == "rest":
        on = short[a["body"]["contract"]]
    elif pos_of(a):
        it, r = pos_of(a)
        on = f"{NAMES[it]} / {r.replace('_', ' ')}"
    elif a["kind"] == "commit":
        on = "1,3,7-trimethylxanthine = caffeine"
    else:
        on = "module retention-factor"
    rows_trace.append([seq, f"round {rnd}" if rnd else "set-up", a["holder"], a["kind"], a["method"], on])
write("02-trace.csv", ["seq", "round", "holder", "kind", "method", "on"], rows_trace)
for r in rows:
    print(short[r["id"]], r["state"], "rested", len(r["rested"]), "waiting", r["waiting"])
per_round = {}
for rnd, a in trace:
    per_round.setdefault(rnd, {}).setdefault(a["kind"], 0)
    per_round[rnd][a["kind"]] += 1
print(per_round)

"""Chapter 02 figures: standings over a large synthetic record, and why clashes differ by respect.

1. Enthalpy's Rust engine ships a deterministic generator for timing (`synth`): a linear
   congruential generator (multiplier 6364136223846793005, increment 1442695040888963407, output
   the top 31 bits), 50 holders, items = acts / 20 + 1, a quantity respect `k` (0 to 100 in cells
   of 0.01) and a listed respect `shape` of four cells. Of every hundred acts, 80 are intervals on
   k one to forty cells wide around the item's true cell, one in fifty of them centred 3000 cells
   away (so some positions are contested), with methods measured, computed, stated, stated, model;
   12 are shape readings that name the true shape and possibly one other; 6 are contracts with a
   rest at a state that never existed; 2 are commitments between two random items.
   The book re-implements the generator and the standing rules in the standard library, for the
   record the explainer timed (200,000 acts, seed 7), and checks the counts against the engine's
   own `standings` output on the same record.
2. On a quantity, intervals with no common point always include a disjoint pair (Helly's theorem
   in one dimension); listed cells can clash as a set although every two acts meet. The book's
   Monte Carlo draws random acts on both kinds of respect and classifies each empty intersection.
"""
import csv
import math
import random
from collections import Counter, defaultdict
from itertools import combinations
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent / "data"
MASK = (1 << 64) - 1


class Lcg:
    def __init__(self, seed):
        self.s = seed

    def next(self):
        self.s = (self.s * 6364136223846793005 + 1442695040888963407) & MASK
        return self.s >> 33

    def below(self, n):
        return self.next() % n


def synth(n=200_000, seed=7, holders=50):
    items = n // 20 + 1
    rng = Lcg(seed)
    truth = [rng.below(9000) + 500 for _ in range(items)]
    shapes = ["symmetric", "tailing", "fronting", "split"]
    methods = ["measured", "computed", "stated", "stated", "model"]
    acts, contracts, commits = [], set(), []
    for _ in range(n):
        h = rng.below(holders)
        item = rng.below(items)
        roll = rng.below(100)
        if roll < 80:
            width = rng.below(40) + 1
            t = truth[item]
            centre = (t + 3000) % 9900 if rng.below(50) == 0 else t
            lo = max(0, centre - rng.below(width + 1))
            method = methods[rng.below(5)]
            acts.append((h, item, "k", method, (lo, lo + width)))
        elif roll < 92:
            s = shapes[item % 4]
            other = shapes[rng.below(4)]
            acts.append((h, item, "shape", "measured", frozenset({s, other})))
        elif roll < 98:
            contracts.add(item)
            rng.next()
        else:
            other = rng.below(items)
            if other == item:
                continue
            commits.append((item, other))
    return items, acts, contracts, commits


def meet(a, b):
    if isinstance(a, frozenset):
        return a & b
    if a is None or b is None:
        return None
    lo, hi = max(a[0], b[0]), min(a[1], b[1])
    return (lo, hi) if lo <= hi else None


def size(p):
    if isinstance(p, frozenset):
        return len(p)
    return 0 if p is None else p[1] - p[0] + 1


FULL = {"k": (0, 9999), "shape": frozenset({"symmetric", "tailing", "fronting", "split"})}
SIZES = {"k": 10000, "shape": 4}

items, acts, contracts, commits = synth()
by_pos = defaultdict(list)
for h, item, r, method, cells in acts:
    by_pos[(item, r)].append((h, method, cells))
for item in contracts:
    by_pos.setdefault((item, "k"), [])
W = {}
for pos, here in by_pos.items():
    w = FULL[pos[1]]
    for h, method, cells in here:
        if method != "model":
            w = meet(w, cells)
    W[pos] = w

# Commitments: refuted where the two items' witnessed sets on a shared respect are disjoint.
refuted = 0
live = []
for a, b in commits:
    if any((a, r) in W and (b, r) in W and size(meet(W[(a, r)], W[(b, r)])) == 0 for r in ("k", "shape")):
        refuted += 1
    else:
        live.append((a, b))

rows, count = [], Counter()
for (item, r), here in sorted(by_pos.items()):
    w = W[(item, r)]
    wit = [x for x in here if x[1] != "model"]
    models = [x for x in here if x[1] == "model"]
    status, corroborated = "open", False
    if size(w) == 0:
        status = "contested"
    elif size(w) == 1:
        status = "determined"
        per = {}
        for h, _, cells in wit:
            per[h] = meet(per.get(h, FULL[r]), cells)
        corroborated = sum(1 for q in per.values() if size(q) == 1) >= 3
    else:
        u = w
        for _, _, cells in models:
            if size(meet(w, cells)):
                u = meet(u, cells)
        if size(u) == 1:
            status = "unconfirmed"
        elif size(w) < SIZES[r]:
            status = "narrowed"
    count[(r, status)] += 1
    n = size(w)
    rows.append(["k (10,000 cells)" if r == "k" else "shape (4 cells)", status,
                 "yes" if corroborated else "no", len(here), len({x[0] for x in wit}), n,
                 round(math.log2(SIZES[r] / n), 3) if n else "", "yes" if item in contracts and r == "k" else "no"])

ENGINE = {("shape", "determined"): 6810, ("k", "narrowed"): 3656, ("k", "determined"): 3276,
          ("shape", "narrowed"): 2263, ("k", "contested"): 2212, ("k", "unconfirmed"): 857}
print(sorted(count.items()))
assert dict(count) == ENGINE, "differs from the engine's standings"
assert refuted == 4017 and not live, (refuted, len(live))
print("matches the engine: 19,074 positions; all", refuted, "commitments refuted")
with open(DATA / "02-synth.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["respect", "status", "corroborated", "acts", "witnesses", "cells_left", "bits", "contract"])
    w.writerows(rows)
print("02-synth.csv", len(rows), "rows")

# 2. Clashes: pairwise on a quantity, possibly only as a set on a listed respect -----------
rng = random.Random(20261209)
rows = []
for kind in ("quantity: intervals", "listed: four cells"):
    for n_acts in range(2, 7):
        for _ in range(800):
            if kind.startswith("quantity"):
                sets = []
                for _ in range(n_acts):
                    a = rng.randrange(0, 40)
                    sets.append((a, a + rng.randrange(0, 15)))
            else:
                sets = [frozenset(rng.sample(["a", "b", "c", "d"], rng.choice([2, 3]))) for _ in range(n_acts)]
            acc = sets[0]
            for s in sets[1:]:
                acc = meet(acc, s)
            if size(acc):
                outcome = "not contested"
            elif any(size(meet(x, y)) == 0 for x, y in combinations(sets, 2)):
                outcome = "clash with a disjoint pair"
            else:
                outcome = "clash only as a set"
            rows.append([kind, f"{n_acts} acts", outcome])
c = Counter((r[0], r[2]) for r in rows)
print(sorted(c.items()))
assert c[("quantity: intervals", "clash only as a set")] == 0
with open(DATA / "02-clash.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["respect", "acts", "outcome"])
    w.writerows(rows)
print("02-clash.csv", len(rows), "rows")

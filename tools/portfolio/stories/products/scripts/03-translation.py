"""Chapter 03 figures, part 2: identifier translation and the request budget.

The book's re-computation of results stated in the HFQ manuscript (hegel
ckg/docs/hegel-federated-querying, part 4 "Translation" and part 5 "Execution"), which Staged
HFQ keeps unchanged. Nothing here was measured against a live service.

  03-chains.csv      two-stage translation chains over 8 identifiers, injective (constructed)
                     and random (classified after drawing): surviving fraction against the
                     bounds of thm:retention (b) and (c)
  03-starvation.csv  prop:starve-common: chance a downstream step gets a non-empty payload after
                     a translation of retention r, P = 1 - (1-p)^(rN)
  03-routes.csv      thm:route-extent: expected divergence and union of two sound routes over 40
                     true correspondences, each resolved independently with coverage c1, c2
  03-allocation.csv  thm:allocation: water-filling with gamma_i(e) = w_i log(1+e), w = 1,2,4,8,
                     the prototype's default yield; 45 budgets from 1 to 2048
Standard library only; fixed seeds.
"""
import csv
import math
import random
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent / "data"


def write(name, header, rows):
    with open(DATA / name, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(rows)
    print(name, len(rows), "rows")


# 1. Retention chains ----------------------------------------------------------------------
rng = random.Random(3)
N, P_DOM, MAX_IMG, UNIVERSE = 8, 0.8, 3, 8


def draw_map(src, injective, fresh, max_img=MAX_IMG):
    """A partial map on src: each element in the domain with P_DOM, 1..max_img images."""
    m = {}
    for u in src:
        if rng.random() < P_DOM:
            k = rng.randint(1, max_img)
            if injective:
                m[u] = {next(fresh) for _ in range(k)}
            else:
                m[u] = {f"t{rng.randrange(UNIVERSE)}" for _ in range(k)}
    return m


def counter():
    i = 0
    while True:
        i += 1
        yield f"f{i}"


def is_injective(m, src):
    seen = set()
    for u in src:
        for v in m.get(u, ()):
            if v in seen:
                return False
            seen.add(v)
    return True


rows = []
POPULATIONS = {"fresh images, one each": (True, 1), "fresh images, up to three": (True, 3),
               "shared pool of 8, up to three": (False, 3)}
for population, (fresh_ids, cap) in POPULATIONS.items():
    made = 0
    while made < 1000:
        fresh = counter()
        s0 = [f"s{i}" for i in range(N)]
        m1 = draw_map(s0, fresh_ids, fresh, cap)
        s1 = sorted({v for u in s0 for v in m1.get(u, ())})
        if not s1:
            continue
        m2 = draw_map(s1, fresh_ids, fresh, cap)
        s2 = {v for u in s1 for v in m2.get(u, ())}
        r1 = sum(1 for u in s0 if u in m1) / len(s0)
        r2 = sum(1 for u in s1 if u in m2) / len(s1)
        surv = sum(1 for u in s0 if any(v in m2 for v in m1.get(u, ()))) / len(s0)
        inj = is_injective(m1, s0) and is_injective(m2, s1)
        functional = all(len(v) == 1 for v in m1.values()) and all(len(v) == 1 for v in m2.values())
        kind = ("injective and functional" if functional else "injective, amplifying") if inj else "non-injective"
        upper, lower = min(r1, r2), 1 - (1 - r1) - (1 - r2)
        a1 = len(s1) / max(1, sum(1 for u in s0 if u in m1))
        a2 = len(s2) / max(1, sum(1 for u in s1 if u in m2))
        product = r1 * a1 * r2 * a2
        assert abs(product - len(s2) / len(s0)) < 1e-12          # thm:retention (a), unconditional
        viol = "above the upper bound" if surv > upper + 1e-12 else (
            "below the lower bound" if surv < lower - 1e-12 else "within both bounds")
        rows.append([population, kind, round(r1, 4), round(r2, 4), round(upper, 4), round(lower, 4),
                     round(surv, 4), round(surv - upper, 4), viol])
        made += 1
write("03-chains.csv", ["drawn_as", "chain", "r1", "r2", "min_r", "lower_bound", "surviving",
                        "surviving_minus_min_r", "bounds"], rows)
for kind in ("injective and functional", "injective, amplifying", "non-injective"):
    sub = [r for r in rows if r[1] == kind]
    up = sum(1 for r in sub if r[-1] == "above the upper bound")
    lo = sum(1 for r in sub if r[-1] == "below the lower bound")
    print(f"  {kind:26s} n={len(sub)} above upper {up} ({100 * up / len(sub):.1f}%), below lower {lo}")

# 2. Starvation once translation enters ----------------------------------------------------
rows = []
for p in (0.01, 0.02, 0.05):
    for n in (10, 20, 50, 100, 200):
        for i in range(1, 41):
            r = i / 40
            ok = 1 - (1 - p) ** (r * n)
            ratio = (1 - p) ** (-n * (1 - r))     # failure with translation / failure without
            rows.append([r, str(n), f"p = {p}", round(ok, 5), round(math.log10(ratio), 4),
                         "below 0.6: starved" if r < 0.6 else "passes expect partial 0.6"])
write("03-starvation.csv", ["retention", "inputs_N", "hit_p", "p_nonempty", "log10_excess_failure",
                            "retention_check"], rows)

# 3. Two routes ----------------------------------------------------------------------------
TRUE = 40
rows = []
for i in range(41):
    for j in range(41):
        c1, c2 = i / 40, j / 40
        div = TRUE * (c1 + c2 - 2 * c1 * c2)          # expected |R(S) symmetric-difference R'(S)|
        union = TRUE * (1 - (1 - c1) * (1 - c2))       # expected |R(S) union R'(S)|
        frac = div / union if union else 0.0
        rows.append([c1, c2, round(div, 3), round(union, 3), round(frac, 4),
                     "both total" if c1 == c2 == 1 else ("equal coverage" if i == j else "unequal coverage")])
write("03-routes.csv", ["coverage_direct", "coverage_indirect", "divergence", "union", "divergence_share",
                        "case"], rows)

# 4. Water-filling ------------------------------------------------------------------------
W = [1, 2, 4, 8]


def solve(budget, weights):
    lo, hi = 1e-12, max(weights)
    for _ in range(200):
        p = math.sqrt(lo * hi)
        spent = sum(max(0.0, w / p - 1) for w in weights)
        if spent > budget:
            lo = p
        else:
            hi = p
    p = math.sqrt(lo * hi)
    return p, [max(0.0, w / p - 1) for w in weights]


rows = []
budgets = [2 ** (11 * k / 44) for k in range(45)]
for b in budgets:
    p, e = solve(b, W)
    support = sum(1 for x in e if x > 1e-9)
    total = sum(w * math.log(1 + x) for w, x in zip(W, e))
    for w, x in zip(W, e):
        rows.append([round(b, 3), round(math.log2(b), 3), f"weight {w}", round(x, 4), round(p, 6),
                     round(math.log10(p), 4), support, round(total, 3),
                     "funded" if x > 1e-9 else "unfunded (marginal yield below the price)"])
write("03-allocation.csv", ["budget", "log2_budget", "step", "effort", "price", "log10_price",
                            "support", "total_yield", "funded"], rows)
print("  price at B=1:", round(solve(1, W)[0], 4), " at B=2048:", f"{solve(2048, W)[0]:.3e}")

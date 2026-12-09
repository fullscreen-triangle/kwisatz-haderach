"""Chapter 10: the Glycolytic Query Investment Cycle (2025) against water-filling (2026).

The 2025 allocator is app/core/glycolytic_cycle.py of four-sided-triangle, reproduced exactly:
  gain       g = (10 + min(|q|/50, 10) + 5[explain|elaborate] + 7[compare|contrast] + 8[calculate|compute])
                 x 1.2 (biomechanics) | 1.1 (physiology) | 1
  resources  r = (5 + min(|q|/30, 15) + 10[detailed|comprehensive] + 15[calculate|compute]
                 + 20[optimize|simulate]) x 1.3 (biomechanics) | 1.2 (physiology) | 1   (+2 per completion criterion)
  ROI rho = g / r (historical adjustment 1 on a fresh instance); every component first gets 5 of the
  budget, the rest is shared in proportion to rho among components with rho >= 0.3.

The 2026 allocator is the water-filling theorem of publications/federated-retrieval-augmentation
(Theorem 10.4), with the saturating gain its exp09 uses, gamma_i(a) = m_i (1 - exp(-a / tau_i)). Taking
m_i = g_i and tau_i = r_i (an illustrative choice: the 2025 code gives no gain curve) makes the marginal
gain at zero equal to the 2025 ROI, and the optimum a_i = tau_i ln(rho_i / lambda), for every component
with rho_i > lambda, at one price lambda.

Writes to ../data/:
  10-allocator-grid.csv   g, r and rho over query length x verb x domain (exact 2025 formulas)
  10-allocation-sweep.csv four Berlin sub-queries, budgets 20..400, both allocators; the gain column
                          uses the illustrative curve above

Standard library only.   python 10-allocation.py
"""
import csv
import math
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "data"
DOMAIN_G = {"biomechanics": 1.2, "physiology": 1.1, "other": 1.0}
DOMAIN_R = {"biomechanics": 1.3, "physiology": 1.2, "other": 1.0}


def gain(q: str, domain: str) -> float:
    l = q.lower()
    g = 10 + min(len(q) / 50, 10) + 5 * ("explain" in l or "elaborate" in l) \
        + 7 * ("compare" in l or "contrast" in l) + 8 * ("calculate" in l or "compute" in l)
    return g * DOMAIN_G[domain]


def resources(q: str, domain: str, criteria: int = 0) -> float:
    l = q.lower()
    r = 5 + min(len(q) / 30, 15) + 10 * ("detailed" in l or "comprehensive" in l) \
        + 15 * ("calculate" in l or "compute" in l) + 20 * ("optimize" in l or "simulate" in l)
    return r * DOMAIN_R[domain] + 2 * criteria


def gqic(rhos, budget, a_min=5.0, threshold=0.3):
    rest = budget - a_min * len(rhos)
    total = sum(rhos)
    return [a_min + (rho / total * rest if rho >= threshold and rest > 0 else 0) for rho in rhos]


def water_fill(m, tau, budget):
    rho = [mi / ti for mi, ti in zip(m, tau)]
    alloc = lambda lam: [ti * max(0.0, math.log(r / lam)) for ti, r in zip(tau, rho)]
    lo, hi = 1e-9, max(rho)
    for _ in range(200):  # bisection on log(lambda): spent budget falls as the price rises
        mid = math.sqrt(lo * hi)
        if sum(alloc(mid)) > budget:
            lo = mid
        else:
            hi = mid
    lam = math.sqrt(lo * hi)
    return alloc(lam), lam


def write(name, rows):
    with open(OUT / name, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    print(name, len(rows))


def grid():
    verbs = {"no keyword": "", "explain": "explain ", "compare": "compare ", "calculate": "calculate ",
             "optimize or simulate": "optimize ", "detailed": "detailed "}
    rows = []
    for n in range(20, 601, 20):
        for verb, word in verbs.items():
            q = (word + "x" * n)[:n] if word else "x" * n
            for domain in DOMAIN_G:
                g, r = gain(q, domain), resources(q, domain)
                rows.append({"query_chars": n, "keyword": verb, "domain": domain, "gain": round(g, 3),
                             "resources": round(r, 3), "roi": round(g / r, 4),
                             "shares_the_budget": "yes" if g / r >= 0.3 else "no (minimum only)"})
    return rows


SUBQUERIES = [
    ("stride length and frequency for 9.58 s",
     "Calculate the stride length and stride frequency needed to run 100 m in 9.58 s", "biomechanics"),
    ("energy systems by phase",
     "Explain the energy system contributions across the phases of a 100 m sprint", "physiology"),
    ("reaction times of the Berlin finalists",
     "Compare the reaction times of the Berlin 2009 100 m finalists", "other"),
    ("tailwind of +0.9 m/s",
     "Optimize and simulate the effect of a +0.9 m/s tailwind on the finish time", "biomechanics"),
]


def sweep():
    g = [gain(q, d) for _, q, d in SUBQUERIES]
    r = [resources(q, d) for _, q, d in SUBQUERIES]
    rho = [gi / ri for gi, ri in zip(g, r)]
    rows = []
    for budget in range(20, 401, 5):
        a_g = gqic(rho, budget)
        a_w, lam = water_fill(g, r, budget)
        for method, alloc in (("2025 glycolytic cycle (ROI shares)", a_g), ("2026 water-filling (one price)", a_w)):
            got = [gi * (1 - math.exp(-a / ri)) for gi, ri, a in zip(g, r, alloc)]
            for (label, _, _), gi, ri, a, v in zip(SUBQUERIES, g, r, alloc, got):
                rows.append({"method": method, "budget": budget, "subquery": label, "roi": round(gi / ri, 4),
                             "allocation": round(a, 4), "share": round(a / budget, 4),
                             "marginal_gain": round(gi / ri * math.exp(-a / ri), 5),
                             "gain_illustrative": round(v, 4), "total_gain_illustrative": round(sum(got), 4)})
    print("budget 100:", [(s[0], round(x, 2)) for s, x in zip(SUBQUERIES, gqic(rho, 100))],
          [round(x, 2) for x in water_fill(g, r, 100)[0]], "lambda", round(water_fill(g, r, 100)[1], 4))
    return rows


if __name__ == "__main__":
    write("10-allocator-grid.csv", grid())
    write("10-allocation-sweep.csv", sweep())

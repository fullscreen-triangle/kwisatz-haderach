"""Chapter 20 figures: the decision rule in two other catalogues (road friction from probe
vehicles; the place of an economic activity, and the cost a ledger cannot see).

All synthetic. Tyre forces use a public "magic formula" curve; thresholds are ln(A/alpha) and
the least m with C(N, m) u^m <= alpha; costs are Neumann series on random productive graphs.
The lineage tables restate dates and citations recorded in the repositories' histories.
Standard library only.
"""
import csv
import math
import random
from datetime import date
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent / "data"


def write(name, header, rows):
    with open(DATA / name, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(rows)
    print(name, len(rows), "rows")


# 1. Only where grip binds does used friction equal the road's -------------------------------
def magic(s, peak, B=12.0, C=1.9, E=0.95):
    x = B * s
    return peak * math.sin(C * math.atan(x - E * (x - math.atan(x))))


def slip_at_peak(peak):
    best = max((magic(i / 10000, peak), i / 10000) for i in range(1, 6000))
    return best[1]


SURF = (("dry asphalt", 0.95), ("wet asphalt", 0.55), ("packed snow", 0.25))
LIMITS = (("commanded motion", 0.02, 0.35), ("power", 0.15, 0.6), ("grip", 0.85, 1.25))
rng = random.Random(20)
rows = []
sp = slip_at_peak(1.0)
for surf, mu in SURF:
    for lim, lo, hi in LIMITS:
        n = 260 if lim != "grip" else 140
        for _ in range(n):
            ratio = rng.uniform(lo, hi)
            used = magic(ratio * sp, mu) + rng.gauss(0, 0.015)
            rows.append([round(ratio, 4), round(max(used, 0.0), 4), lim, surf, mu])
write("20-friction.csv", ["slip_over_peak", "used_friction", "binding_limit", "surface", "road_peak"], rows)
print("slip at peak", sp)

# 2. A segment's grip band: margin against readings, inside a band and on a boundary -----------
BANDS = (("very low", 0.0, 0.15), ("low", 0.15, 0.30), ("reduced", 0.30, 0.45), ("fair", 0.45, 0.60),
         ("good", 0.60, 1.5))


def Phi(z):
    return 0.5 * (1 + math.erf(z / math.sqrt(2)))


def margins(xs, u):
    n = len(xs)
    xb = sum(xs) / n
    S = sum((x - xb) ** 2 for x in xs)
    sd = u / math.sqrt(n)
    lnC = -0.5 * n * math.log(2 * math.pi * u * u) - S / (2 * u * u) + math.log(math.sqrt(2 * math.pi) * sd)
    ll = {}
    for name, a, b in BANDS:
        p = Phi((b - xb) / sd) - Phi((a - xb) / sd)
        ll[name] = lnC + (math.log(p / (b - a)) if p > 0 else -1e9)
    ll["none"] = n * math.log(1 / 1.5)
    order = sorted(ll.items(), key=lambda kv: -kv[1])
    return order[0][0], order[0][1] - order[1][1]


rows = []
U = 0.06
for mu, lab in ((0.80, "0.80, inside 'good'"), (0.52, "0.52, inside 'fair'"), (0.63, "0.63, near a boundary"),
                (0.60, "0.60, on the boundary")):
    for seed in (1, 2, 3):
        r = random.Random(2000 + seed + int(mu * 100))
        xs = []
        for n in range(1, 151):
            xs.append(mu + r.gauss(0, U))
            if n < 2:
                continue
            lead, m = margins(xs, U)
            rows.append([n, lab, f"run {seed}", round(m, 3), lead])
write("20-grip.csv", ["readings", "true_friction", "run", "margin_nats", "leader"], rows)
print("theta for A=1016, alpha=0.05:", round(math.log(1016 / 0.05), 2))

# 3. Thresholds: ln(A / alpha) and the least m with C(N, m) u^m <= alpha -------------------------
rows = []
for alpha in (0.01, 0.05, 0.1):
    for i in range(0, 121):
        A = 10 ** (i / 20)
        rows.append([round(A, 2), round(i / 20, 2), f"alpha = {alpha:g}", round(math.log(A / alpha), 3)])
write("20-threshold.csv", ["alternatives", "log10_alternatives", "alpha", "theta_nats"], rows)

rows = []
for k in (2.0, 2.5, 3.0, 3.5, 4.0):
    for p in (0.0, 0.001, 0.01, 0.05):
        u = p + math.exp(-k * k / 2)
        for N in range(1, 13):
            m = next((m for m in range(1, N + 1) if math.comb(N, m) * u ** m <= 0.01), None)
            rows.append([N, f"k = {k:g}", f"p = {p:g}", round(u, 5), "" if m is None else m,
                         "no margin" if m is None else "margin exists"])
write("20-margin.csv", ["sources", "radius_multiple", "fault_bound", "u", "margin_m", "decidable"], rows)
u = 0.01 + math.exp(-4.5)
print("u at k=3, p=0.01:", round(u, 4), [next((m for m in range(1, N + 1) if math.comb(N, m) * u ** m <= 0.01), None) for N in range(1, 8)])

# 4. What a ledger r tiers deep cannot see -------------------------------------------------------
rows = []


def economy(theta, n, seed):
    r = random.Random(seed)
    M = [[0.0] * n for _ in range(n)]
    for b in range(n):
        users = r.sample([a for a in range(n) if a != b], 3)
        w = [r.random() for _ in users]
        s = sum(w)
        for a, x in zip(users, w):
            M[a][b] = theta * x / s          # column sums equal theta: rho(M) = theta
    v = [r.uniform(0.5, 1.5) for _ in range(n)]
    return M, v


def mv(M, x):
    return [sum(M[i][j] * x[j] for j in range(len(x))) for i in range(len(x))]


for theta in (0.3, 0.6, 0.85):
    n = 40
    M, v = economy(theta, n, int(theta * 100))
    terms = [v]
    for _ in range(400):
        terms.append(mv(M, terms[-1]))
    E = [sum(t[i] for t in terms) for i in range(n)]
    partial = [[0.0] * n]                  # E^(-1) = 0
    acc = [0.0] * n
    for t in terms[:30]:
        acc = [a + b for a, b in zip(acc, t)]
        partial.append(acc[:])             # partial[k+1] = E^(k)
    for a in range(12):
        true = v[a] + sum(M[a][b] * E[b] for b in range(n))
        for r in range(0, 16):
            led = v[a] + sum(M[a][b] * partial[r][b] for b in range(n))
            rows.append([r, f"spectral radius {theta:g}", f"firm {a + 1}", round(1 - led / true, 5)])
# the non-locality construction: a chain whose only direct cost sits r+1 tiers away
for depth in (3, 6, 9):
    for r in range(0, 16):
        rows.append([r, f"chain, all cost {depth} tiers up", "the chain's first firm", 1.0 if r < depth else 0.0])
write("20-hidden.csv", ["ledger_depth", "economy", "firm", "hidden_share"], rows)

# 5. One idea, five repositories: who took what from whom ----------------------------------------
E5 = [("tsuchi", "geodcat-ap-plus-consumer", "adapted its schema (bands, outcomes, grid emitter)", "2026-12-06"),
      ("gdc-imprints", "tsuchi", "the same nine source files, renamed vocabulary", "2026-12-06"),
      ("geodcat-ap-plus-consumer", "gdc-imprints", "reads hum tracks from it", "2026-12-06"),
      ("kage", "geodcat-ap-plus-consumer", "hands derived places and times to it", "2026-12-06"),
      ("kage", "tsuchi", "reads its hum report", "2026-12-06"),
      ("mobility-dcat-ap-plus-road", "geodcat-ap-plus-consumer", "cites its corroboration rule", "2026-12-08"),
      ("dcat-ap-plus-finance", "geodcat-ap-plus-consumer", "same ephemeris and shadow test (not cited)", "2026-12-08"),
      ("tsuchi", "heihachi", "lives in its tree; plans to use its matching engine", "2026-12-06")]
write("20-lineage.csv", ["source", "target", "relation", "date"], E5)

D0 = date(2026, 10, 1)


def day(s):
    y, m, d = map(int, s.split("-"))
    return (date(y, m, d) - D0).days


T = [("geodcat-ap-plus-consumer", "span", "2026-10-21", "2026-12-08"),
     ("geodcat-ap-plus-consumer", "geocoding schema", "2026-12-02", "2026-12-02"),
     ("geodcat-ap-plus-consumer", "geocoding engine and imprints", "2026-12-06", "2026-12-06"),
     ("geodcat-ap-plus-consumer", "Earth rotation from stars", "2026-12-07", "2026-12-07"),
     ("geodcat-ap-plus-consumer", "zonal tides, manuscript", "2026-12-08", "2026-12-08"),
     ("mobility-dcat-ap-plus-road", "span", "2026-10-22", "2026-12-08"),
     ("mobility-dcat-ap-plus-road", "placement takes the rule", "2026-12-08", "2026-12-08"),
     ("dcat-ap-plus-finance", "span", "2026-11-10", "2026-12-09"),
     ("dcat-ap-plus-finance", "places and shadows", "2026-12-08", "2026-12-08"),
     ("kage", "span", "2026-12-06", "2026-12-08"),
     ("tsuchi", "span", "2026-12-06", "2026-12-06")]
write("20-timeline.csv", ["repository", "event", "start_day", "end_day", "kind"],
      [[r, e, day(a), day(b) + (0.9 if a == b else 0), "active span" if e == "span" else "event"] for r, e, a, b in T])

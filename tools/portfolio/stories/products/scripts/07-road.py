"""Products page 07 figures: road placement in mobility-dcat-ap-plus-road.

The book's own re-implementation, in the standard library, of the placement node as the
repository's `placement.py` and `nodes.py` define it: the log-likelihood of a fix across and
along a centreline and of the odometer's distance under `on` and `none`, the threshold
ln(A / alpha), and the corroboration rule (`nodes.corroborated`). Passes are drawn as the
repository's `simulation.track` and `simulation.odometer` draw them. The road is a straight
400 m segment in a local plane, metres east and north of its first vertex: no place on the
Earth is used. Parameters are the packaged ones (w = 5 m, C = 500 m, epsilon = 0.01, k = 3);
odometer uncertainty 2 m; theta = ln(100 / 0.05) as for a release of 100 alternatives, the
setting of the explainer's simulation, whose percentages these re-computations are compared with.

1. 07-plan.csv         plan view: fixes of sample passes on the segment and on neighbouring roads
2. 07-loglik.csv       log-likelihood ratio (on - none) of one fix and of the odometer
3. 07-on-segment.csv   2,000 passes per condition on the segment: status and each sensor's lead
4. 07-neighbours.csv   passes on a parallel road, by offset and length: shares of each status
5. 07-quadrant.csv     each sensor's own margin, pass by pass, in four situations
6. 07-margins.csv      the node's margin as fixes accumulate, against the threshold
7. 07-sweeps.csv       declared half-width and length ratio: where a neighbour is told apart
"""
import csv
import math
import random
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent / "data"

W, C, EPS, K = 5.0, 500.0, 0.01, 3.0     # road_half_width, corridor, length_uncertainty, travel_scale
L = 400.0                                # the segment, m
U = 2.0                                  # odometer uncertainty, m
THETA = math.log(100 / 0.05)             # 7.60 nats


def write(name, header, rows):
    with open(DATA / name, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(rows)
    print(name, len(rows), "rows")


# The model, as placement.py states it --------------------------------------------------

def normal(x, mean, sd):
    z = (x - mean) / sd
    return -0.5 * z * z - math.log(sd * math.sqrt(2.0 * math.pi))


def between(x, length, sd):
    """Uniform on [0, length] blurred by N(0, sd^2); the Mills-ratio tail far outside."""
    root = sd * math.sqrt(2.0)
    mass = 0.5 * (math.erf((length - x) / root) - math.erf(-x / root))
    if mass > 0.0:
        return math.log(mass / length)
    beyond = -x if x < 0.0 else x - length
    return normal(beyond, 0.0, sd) + math.log(sd * sd / beyond / length)


def fix_loglik(along, across, a, w=W, length=L):
    on = math.log(2.0) + normal(across, 0.0, math.hypot(a, w)) + between(along, length, a)
    none = (math.log(2.0) + normal(across, 0.0, math.hypot(a, C))
            + normal(along, length / 2.0, math.sqrt(a * a + (length / 2.0) ** 2 + C * C)))
    return on, none


def odometer_loglik(d, length=L):
    sd = math.hypot(U, EPS * length)
    mean = K * length
    return normal(d, length, sd), -math.log(mean) - d / mean


def decide(gnss, odo, n_fix, has_odo, theta=THETA):
    """nodes.corroborated for two sensors and the candidates on / none."""
    seen = []
    if n_fix:
        seen.append(gnss)
    if has_odo:
        seen.append(odo)
    if not seen:
        return "assumed", 0.0
    on = sum(s[0] for s in seen)
    none = sum(s[1] for s in seen)
    leader = "on" if on > none else "none"   # ties go to the name first in order: "none" < "on"
    margin = abs(on - none)
    if margin < theta:
        return "undecided", on - none
    agreed = len(seen) >= 2 and all((s[0] > s[1]) == (leader == "on") and s[0] != s[1] for s in seen)
    if not agreed:
        return "undecided", on - none
    return ("solved" if leader == "on" else "declined"), on - none


# A pass, drawn as simulation.track and simulation.odometer draw one ----------------------

def pass_on(rng, n, a, offset=0.0, start=0.0, length=L, w=W):
    """Fixes of a pass on a straight road parallel to the segment: `offset` m to its side,
    from `start` along it, `length` long. Returns (along, across) of each fix relative to the
    segment, and the odometer's distance."""
    fixes = []
    for k in range(n):
        along = start + length * (k + 0.5) / n + rng.gauss(0.0, a)
        side = offset + rng.gauss(0.0, w) + rng.gauss(0.0, a)
        fixes.append((along, abs(side)))     # station(): distance across is unsigned
    d = length + rng.gauss(0.0, math.hypot(U, EPS * length))
    return fixes, d


def read(fixes, d, a, use_fix=True, use_odo=True, w=W):
    g_on = g_none = 0.0
    for along, across in fixes:
        on, none = fix_loglik(along, across, a, w)
        g_on += on
        g_none += none
    o = odometer_loglik(d)
    status, total = decide((g_on, g_none), o, len(fixes) if use_fix else 0, use_odo)
    return status, total, g_on - g_none, o[0] - o[1]


rng = random.Random(16)
print("theta", round(THETA, 3))

# 1. Plan view -----------------------------------------------------------------------------
rows = []
for road, offset, start, length in (("the segment", 0, 0, L), ("same length, 10 m beside", 10, 0, L),
                                    ("same length, 30 m beside", 30, 0, L),
                                    ("1.5 × as long, 50 m beside", 50, -L / 4, 1.5 * L)):
    for run in range(6):
        for a in (3.0, 10.0):
            fixes = []
            for k in range(10):
                along = start + length * (k + 0.5) / 10 + rng.gauss(0.0, a)
                side = offset + rng.gauss(0.0, W) + rng.gauss(0.0, a)
                fixes.append((along, side))
            for along, side in fixes:
                on, none = fix_loglik(along, abs(side), a)
                rows.append([road, f"{a:g} m", run + 1, round(along, 2), round(side, 2), round(on - none, 3),
                             "favours on" if on > none else "favours none"])
for x in range(0, 401, 10):           # the segment's centreline and its declared half-width
    for y, what in ((0, "centreline"), (W, "half-width w"), (-W, "half-width w")):
        rows.append([what, "", "", x, y, "", ""])
write("07-plan.csv", ["road", "accuracy", "pass", "along_m", "across_m", "fix_llr", "fix_favours"], rows)

# 2. Log-likelihood ratios of single observations ------------------------------------------
rows = []
for a in (3.0, 10.0):
    for i in range(0, 801):
        across = i * 0.1
        on, none = fix_loglik(L / 2, across, a)
        rows.append(["one fix, across the centreline (at mid-segment)", f"fix accuracy {a:g} m", across, round(on - none, 4)])
    for i in range(-150, 551):
        along = float(i)
        on, none = fix_loglik(along, 0.0, a)
        rows.append(["one fix, along the centreline (on it)", f"fix accuracy {a:g} m", along, round(on - none, 4)])
for i in range(300, 701):
    d = float(i)
    on, none = odometer_loglik(d)
    rows.append(["odometer distance travelled", "u = 2 m, ε = 1 %", d, round(on - none, 4)])
write("07-loglik.csv", ["observation", "setting", "metres", "llr_on_minus_none"], rows)
print("fix at 0 m across, mid-segment, a=3:", round(fix_loglik(L / 2, 0, 3)[0] - fix_loglik(L / 2, 0, 3)[1], 2))
print("odometer at L:", round(odometer_loglik(L)[0] - odometer_loglik(L)[1], 2))
for x in (10, 15, 17, 20, 30):
    print("fix across", x, "a=3: llr", round(fix_loglik(L / 2, x, 3)[0] - fix_loglik(L / 2, x, 3)[1], 2))

# 3. Passes on the segment -----------------------------------------------------------------
N = 2000
rows = []
summary = {}
for n, a, use_fix, use_odo, label in ((1, 3.0, True, True, "1 fix, 3 m"), (1, 10.0, True, True, "1 fix, 10 m"),
                                      (3, 3.0, True, True, "3 fixes, 3 m"), (3, 10.0, True, True, "3 fixes, 10 m"),
                                      (10, 3.0, True, True, "10 fixes, 3 m"), (10, 10.0, True, True, "10 fixes, 10 m"),
                                      (10, 3.0, True, False, "10 fixes, 3 m, no odometer"),
                                      (0, 3.0, False, True, "odometer only")):
    counts = {"solved": 0, "declined": 0, "undecided": 0}
    for p in range(N):
        fixes, d = pass_on(rng, n, a)
        status, total, g, o = read(fixes if use_fix else [], d, a, use_fix, use_odo)
        counts[status] += 1
        both = "both favour on" if (g > 0 or not use_fix) and (o > 0 or not use_odo) else "a sensor favours none"
        rows.append([label, status, round(total, 3), round(g, 3) if use_fix else "", round(o, 3) if use_odo else "", both])
    summary[label] = {k: round(100 * v / N, 2) for k, v in counts.items()}
    print(label, summary[label])
write("07-on-segment.csv", ["condition", "status", "margin_on_minus_none", "gnss_llr", "odometer_llr", "sensors"], rows)

# 4. Passes on a neighbouring road ---------------------------------------------------------
rows = []
NN = 2000
for ratio, start in ((1.0, 0.0), (1.5, -L / 4)):
    for offset in (5, 10, 15, 20, 25, 30, 40, 50, 100, 200):
        counts = {"solved": 0, "declined": 0, "undecided": 0}
        for p in range(NN):
            fixes, d = pass_on(rng, 10, 3.0, offset=offset, start=start, length=ratio * L)
            status, *_ = read(fixes, d, 3.0)
            counts[status] += 1
        for status, c in counts.items():
            rows.append([f"{ratio:g} × the segment's length", offset, status, round(100 * c / NN, 2),
                         "wrong" if status == "solved" else ("right" if status == "declined" else "withheld")])
        print("neighbour", ratio, offset, {k: round(100 * v / NN, 2) for k, v in counts.items()})
write("07-neighbours.csv", ["neighbour", "offset_m", "status", "share_pct", "outcome"], rows)

# 5. Each sensor's own margin ----------------------------------------------------------------
rows = []
for label, offset, start, ratio in (("on the segment", 0, 0, 1.0), ("same length, 20 m beside", 20, 0, 1.0),
                                    ("same length, 40 m beside", 40, 0, 1.0), ("1.5 × as long, 20 m beside", 20, -L / 4, 1.5)):
    for p in range(500):
        fixes, d = pass_on(rng, 10, 3.0, offset=offset, start=start, length=ratio * L)
        status, total, g, o = read(fixes, d, 3.0)
        rows.append([label, status, round(g, 3), round(o, 3), round(total, 3),
                     round(math.copysign(math.log10(1 + abs(g)), g), 4), round(math.copysign(math.log10(1 + abs(o)), o), 4)])
write("07-quadrant.csv", ["situation", "status", "gnss_llr", "odometer_llr", "total", "gnss_signed_log", "odometer_signed_log"], rows)

# 6. The margin as fixes accumulate -----------------------------------------------------------
rows = []
for label, offset, a in (("on the segment, 3 m fixes", 0, 3.0), ("on the segment, 10 m fixes", 0, 10.0),
                         ("same length, 20 m beside, 3 m fixes", 20, 3.0)):
    for run in range(5):
        n = 20
        fixes, d = pass_on(rng, n, a, offset=offset)
        rng.shuffle(fixes)                       # fixes arrive in any order
        o = odometer_loglik(d)
        g_on = g_none = 0.0
        rows.append([label, run + 1, 0, round(o[0] - o[1], 3), "undecided", round(THETA, 3)])
        for k, (along, across) in enumerate(fixes, start=1):
            on, none = fix_loglik(along, across, a)
            g_on += on
            g_none += none
            status, total = decide((g_on, g_none), o, k, True)
            rows.append([label, run + 1, k, round(total, 3), status, round(THETA, 3)])
write("07-margins.csv", ["situation", "run", "fixes", "margin_on_minus_none", "status", "theta"], rows)

# 7. Sweeps: declared half-width, and the neighbour's length ----------------------------------
rows = []
NS = 600
for w in (2.0, 3.5, 5.0, 7.5):
    for offset in (5, 10, 15, 20, 25, 30, 40, 50):
        solved = 0
        for p in range(NS):
            fixes, d = pass_on(rng, 10, 3.0, offset=offset, w=w)
            if read(fixes, d, 3.0, w=w)[0] == "solved":
                solved += 1
        rows.append(["half-width w (same-length neighbour)", f"w = {w:g} m", offset, "", round(100 * solved / NS, 2), ""])
    on_solved = sum(read(*pass_on(rng, 10, 3.0, w=w), 3.0, w=w)[0] == "solved" for _ in range(NS))
    rows.append(["half-width w (pass on the segment)", f"w = {w:g} m", 0, "", round(100 * on_solved / NS, 2), ""])
for ratio in [0.80 + 0.01 * i for i in range(41)]:
    counts = {"solved": 0, "declined": 0, "undecided": 0}
    for p in range(NS):
        fixes, d = pass_on(rng, 10, 3.0, offset=50, start=(1 - ratio) * L / 2, length=ratio * L)
        counts[read(fixes, d, 3.0)[0]] += 1
    for status, c in counts.items():
        rows.append(["length ratio (neighbour 50 m beside)", status, "", round(ratio, 2), round(100 * c / NS, 2), status])
write("07-sweeps.csv", ["sweep", "series", "offset_m", "length_ratio", "share_pct", "status"], rows)

"""Chapter 01 figures: the kernel's load alarm, the release boundary and one question's path.

1. 01-coherence.csv: the Penultimate State Scheduler's coherence estimator
   (kernel/crates/buhera-kernel/src/law.rs and pss.rs). Each decision class c has the phase
   2 pi frac(c * 0.6180339887); the coherence of a window of classes is R = |<exp(i phi)>|;
   the regime boundaries are 0.3, 0.5, 0.8, 0.95; the relaxation time near the nearest boundary
   is C / |R - R_b| (C = 1 here); the alarm is raised within 0.02 of a boundary. The class
   series are the book's: windows of 256 dispatches over 8 classes, in which a share p of the
   dispatches are of class 0 and the rest uniform over all 8, for p from 0 to 1. Fixed seed.
2. 01-release.csv: the release boundary as the enthalpy reference implements it
   (its release module): a respect of 400 cells (retention factor 0 to 20 in steps
   of 0.05), readings widened to blocks of `coarsen` cells, and the bits an item has disclosed
   computed from the intersection of every act released on it, log2(400 / remaining). An act
   that would take the item past its budget becomes a decline; an act that excludes nothing new
   is declined as already released. The holder, its readings and the four policies are the
   book's illustration: twelve successive readings of one compound's retention factor, each
   computation narrower than the last, centred on the true cell 213 with a fixed-seed jitter.
3. 01-route.csv: one contract's path through six nodes, drawn as rows passing from step to
   step (the route of the reference design's section "How one question travels"). The six
   holders, their chunks and their policies are the book's illustration.
Standard library only.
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


# 1. Coherence ---------------------------------------------------------------------
BOUNDS = [0.3, 0.5, 0.8, 0.95]
REGIMES = ["turbulent", "aperture-dominated", "cascade", "coherent", "phase-locked"]
GOLDEN = 0.6180339887498949


def phase(c):
    return (c * GOLDEN % 1.0) * 2 * math.pi


def coherence(classes):
    cs = sum(math.cos(phase(c)) for c in classes) / len(classes)
    sn = sum(math.sin(phase(c)) for c in classes) / len(classes)
    return math.hypot(cs, sn)


rng = random.Random(64)
rows = []
for j in range(0, 801):
    p = j / 800
    window = [0 if rng.random() < p else rng.randrange(8) for _ in range(256)]
    r = coherence(window)
    rb, dist = min(((b, abs(r - b)) for b in BOUNDS), key=lambda x: x[1])
    tau = 1.0 / max(dist, 1e-9)
    reg = REGIMES[sum(1 for b in BOUNDS if r >= b)]
    rows.append([round(p, 4), round(r, 4), rb, round(dist, 4), round(math.log10(tau), 4), reg,
                 "alarm" if dist < 0.02 else "quiet"])
write("01-coherence.csv", ["share_one_class", "coherence_R", "nearest_boundary", "distance",
                           "log10_relaxation", "regime", "alarm"], rows)

# 2. Release boundary ----------------------------------------------------------------
N = 400
TRUE = 213
rng = random.Random(7)
widths = [160, 120, 90, 64, 48, 32, 24, 16, 10, 6, 3, 1]
readings = []
for w in widths:
    centre = TRUE + rng.randint(-w // 4, w // 4) if w > 1 else TRUE
    a = max(0, centre - w // 2)
    b = min(N - 1, a + w - 1)
    readings.append((a, b))
POLICIES = [("no budget, exact cells", 1, math.inf), ("7 bits, exact cells", 1, 7.0),
            ("6 bits, exact cells", 1, 6.0), ("8 bits, blocks of 20 cells", 20, 8.0)]
rows = []
for name, k, budget in POLICIES:
    lo, hi = 0, N - 1          # what this holder's released acts leave for the item
    released = 0
    for n, (a, b) in enumerate(readings, 1):
        a2 = (a // k) * k
        b2 = min(N - 1, (b // k + 1) * k - 1)
        nlo, nhi = max(lo, a2), min(hi, b2)
        before = math.log2(N / (hi - lo + 1))
        after = math.log2(N / (nhi - nlo + 1))
        if released and (nlo, nhi) == (lo, hi):
            outcome = "decline: excludes nothing new"
            shown = before
        elif after > budget:
            outcome = "decline: over budget"
            shown = before
        else:
            outcome = "within act released"
            lo, hi = nlo, nhi
            released += 1
            shown = after
        rows.append([name, n, b - a + 1, b2 - a2 + 1, round(after - before, 3), round(shown, 3),
                     hi - lo + 1, outcome, "inf" if budget == math.inf else budget])
write("01-release.csv", ["policy", "reading", "reading_cells", "released_cells", "bits_this_act",
                         "bits_disclosed", "cells_left", "outcome", "budget_bits"], rows)
print("3 of 400:", round(math.log2(400 / 3), 2), "1 of 400:", round(math.log2(400), 2))

# 3. Route of one contract -------------------------------------------------------------
# holder: (what it holds for the respect, what its policy says)
HOLDERS = [
    ("holder A", "reader over a held source", "within act"),
    ("holder B", "DSL script", "within act"),
    ("holder C", "portable module", "within act"),
    ("holder D", "reader over a held source", "decline: over budget"),
    ("holder E", "no chunk emits the respect", "rest"),
    ("holder F", "DSL script", "decline: respect not released"),
]
rows = []
for h, chunk, out in HOLDERS:
    path = ["question in words (stays private)", "contract: item, respect, requirement",
            "batch published without sender", "CKG node on this holder: tau = position",
            chunk, "release boundary", out, "standing computed on read"]
    if chunk == "no chunk emits the respect":
        path = path[:4] + [chunk, out, "standing computed on read"]
    for s, t in zip(path, path[1:]):
        leaves = "yes" if s == "release boundary" else "no"
        rows.append([h, s, t, chunk, out, leaves])
write("01-route.csv", ["holder", "source", "target", "chunk", "outcome", "leaves_the_node"], rows)

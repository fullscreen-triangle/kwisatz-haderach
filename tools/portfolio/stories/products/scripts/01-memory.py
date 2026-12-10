"""Chapter 01 figures: how the propagation structure decides a value.

1. 01-thresholds.csv: the threshold rule of mozambique/src/threshold.rs. The i-th node to enter
   a growing memory, with |C_i| - 1 alternatives, is published only when its leader beats the
   runner-up by theta_i = ln((|C_i| - 1) pi^2 i^2 / (6 alpha)); alpha = 0.05 (the default).
   Beside it, the book's counter-example: a fixed-catalogue threshold ln(i (|C|-1) / alpha)
   recomputed as the catalogue grows and frozen for each node when it enters. The allotment of
   node i is (|C|-1) exp(-theta_i); its running sum is the alpha spent. Under the growing rule
   it converges to alpha; under the recomputed rule it grows like alpha ln i.
2. 01-margins.csv: the book's re-computation of the anytime error bound, not a repository
   result. 150 nodes per observer, each with four candidate values (0, 1.5, 3, 4.5) and the
   class "none of these" (a uniform density on [-3, 7.5]). The truth is a candidate for 85 % of
   nodes and the value 6.5 (none of them) otherwise. Each step adds one observation
   y ~ N(truth, 1). A calibrated observer scores each candidate with the correct likelihood
   N(c, 1); an overconfident one uses N(c, 0.4), so its likelihoods are too sharp. Statuses
   follow mozambique/src/margin.rs: assumed (no observation), solved (a candidate class leads by
   theta_i), declined ("none" leads by theta_i), undecided. A third, biased observer uses the
   correct width but its instrument reads 1.0 high, which its model does not know. Thresholds use the growing rule with
   node index i = 1..150 and four alternatives. A node solved at a value other than the truth,
   or solved when the truth is none of them, is a wrong publication. Fixed seed.
Standard library only.
"""
import csv
import math
import random
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent / "data"
ALPHA = 0.05
PI2 = math.pi ** 2


def write(name, header, rows):
    with open(DATA / name, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(rows)
    print(name, len(rows), "rows")


def growing(alts, i):
    return math.log(alts * PI2 * i * i / (6 * ALPHA))


# 1. Thresholds -------------------------------------------------------------------
idx = sorted({max(1, round(10 ** (e / 20))) for e in range(0, 101)})
rows = []
for alts in (1, 4, 9, 335):
    spent_g = spent_r = 0.0
    prev = 0
    for i in idx:
        # sum the allotments of every node from prev+1 to i
        for j in range(prev + 1, i + 1):
            spent_g += alts * math.exp(-growing(alts, j))
            spent_r += alts * math.exp(-math.log(j * alts / ALPHA))
        prev = i
        rows.append(["growing (the memory's rule)", f"{alts} alternatives", i, round(math.log10(i), 4),
                     round(growing(alts, i), 4), round(spent_g, 6)])
        rows.append(["fixed, recomputed as it grows", f"{alts} alternatives", i, round(math.log10(i), 4),
                     round(math.log(i * alts / ALPHA), 4), round(spent_r, 6)])
write("01-thresholds.csv", ["rule", "alternatives", "node", "log10_node", "theta_nats", "alpha_spent"], rows)
print("theta* for A=336 catalogue:", round(math.log(336 / ALPHA), 4))
print("growing theta_1 for 4 alts:", round(growing(4, 1), 3), "theta_200:", round(growing(4, 200), 3))

# 2. Margins ------------------------------------------------------------------------
rng = random.Random(20261209)
CANDS = [0.0, 1.5, 3.0, 4.5]
LO, HI = -3.0, 7.5
NONE_LOGLIK = -math.log(HI - LO)
OUTSIDE = 6.5
STEPS = 30
N = 150


def loglik(y, c, s):
    return -0.5 * ((y - c) / s) ** 2 - math.log(s * math.sqrt(2 * math.pi))


rows = []
summary = {}
for observer, s_model, bias in (("calibrated observer", 1.0, 0.0), ("overconfident observer", 0.4, 0.0),
                                ("biased observer", 1.0, 1.0)):
    wrong = solved = declined = 0
    for i in range(1, N + 1):
        theta = growing(len(CANDS), i)
        truth_is_cand = rng.random() < 0.85
        truth = rng.choice(CANDS) if truth_is_cand else OUTSIDE
        score = [0.0] * (len(CANDS) + 1)   # last class is "none of these"
        published = None
        trace = []
        for step in range(1, STEPS + 1):
            y = rng.gauss(truth + bias, 1.0)
            for k, c in enumerate(CANDS):
                score[k] += loglik(y, c, s_model)
            score[-1] += NONE_LOGLIK
            order = sorted(range(len(score)), key=lambda k: (-score[k], k))
            lead, run = order[0], order[1]
            margin = score[lead] - score[run]
            if margin >= theta:
                status = "declined" if lead == len(CANDS) else "solved"
            else:
                status = "undecided"
            if published is None and status != "undecided":
                published = (status, lead, step)
            trace.append((step, round(margin, 3), status))
        if published is None:
            outcome = "never decided"
        elif published[0] == "declined":
            outcome = "declined rightly" if not truth_is_cand else "declined, though a candidate"
            declined += 1
        else:
            solved += 1
            right = truth_is_cand and CANDS[published[1]] == truth
            outcome = "published right" if right else "published wrong"
            wrong += 0 if right else 1
        first = published[2] if published else ""
        for step, margin, status in trace:
            rows.append([observer, i, step, margin, round(theta, 3), round(min(margin / theta, 3.0), 4),
                         status, outcome, "a candidate" if truth_is_cand else "none of these",
                         first if first != "" else STEPS + 1])
    summary[observer] = (solved, declined, wrong)
write("01-margins.csv", ["observer", "node", "step", "margin_nats", "theta_nats", "margin_over_theta",
                         "status", "outcome", "truth", "first_decided_step"], rows)
print("solved, declined, wrong:", summary)

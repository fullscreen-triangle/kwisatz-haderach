"""Chapter 03 figures, part 3: decide by margin against theta* = ln(A / alpha).

Staged HFQ takes its decision rule from folly search and the decision core it uses
(`catalogue_threshold`, `error_bound`, `assess`): a node is published when the leader's summed
log-likelihood exceeds the runner-up's by theta*. The observation rates are folly's ILLUSTRATIVE
model for an index-ground sentence (positive reading 0.60 if true, 0.05 if not; negated reading
0.05 if true, 0.30 if not), which its own source calls uncalibrated. Everything below is the
book's re-computation of the proposal with those rates, not a search that was run.

  03-threshold.csv   theta* over the number of alternatives A for three alpha; the number of
                     positive index-ground readings needed to reach it
  03-stages.csv      one simulated stage loop: 56 yes/none nodes (the worked plan's 56 isoforms),
                     2 of them true, one new independent source read for every open node per stage,
                     closure after 3 idle stages, 12 stages of budget
  03-runs.csv        2,000 such loops: how many nodes were published wrongly in each
Standard library only; fixed seeds.
"""
import csv
import math
import random
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent / "data"
HIT_T, HIT_F, NEG_T, NEG_F = 0.60, 0.05, 0.05, 0.30
POS = math.log(HIT_T / HIT_F)        # a positive reading: value over NONE, +2.485 nats
NEG = math.log(NEG_T / NEG_F)        # a negated reading: -1.792 nats
SIL = math.log((1 - HIT_T - NEG_T) / (1 - HIT_F - NEG_F))   # a source silent on the node: -0.619 nats
RULES = {"readings only": False, "silence counted": True}
A, ALPHA, CLOSURE_R, STAGES, TRUE_N = 56, 0.05, 3, 12, 2
THETA = math.log(A / ALPHA)


def write(name, header, rows):
    with open(DATA / name, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(rows)
    print(name, len(rows), "rows")


# 1. theta* -------------------------------------------------------------------------------
rows = []
grid = sorted({max(2, round(10 ** (k / 20))) for k in range(0, 81)})
for alpha in (0.01, 0.05, 0.10):
    for a in grid:
        th = math.log(a / alpha)
        rows.append([a, round(math.log10(a), 4), f"alpha = {alpha}", round(th, 4), math.ceil(th / POS),
                     "worked plan (A = 56)" if a == 56 and alpha == 0.05 else "sweep"])
if not any(r[0] == 56 for r in rows):
    th = math.log(56 / 0.05)
    rows.append([56, round(math.log10(56), 4), "alpha = 0.05", round(th, 4), math.ceil(th / POS), "worked plan (A = 56)"])
write("03-threshold.csv", ["alternatives", "log10_alternatives", "alpha", "theta", "readings_needed", "case"], rows)
print(f"  theta*(56, 0.05) = {THETA:.3f} nats; one positive reading = {POS:.3f}; two = {2 * POS:.3f};"
      f" three = {3 * POS:.3f}; negated = {NEG:.3f}")
print(f"  growing catalogue, node 1 with 56 alternatives: {math.log(56 * math.pi ** 2 / (6 * ALPHA)):.3f};"
      f" node 10: {math.log(56 * math.pi ** 2 * 100 / (6 * ALPHA)):.3f}")
print(f"  error bound A e^-theta at theta* = {A * math.exp(-THETA):.3f}")


def loop(rng, silence, record=None, rule=""):
    truth = [i < TRUE_N for i in range(A)]
    margin = [0.0] * A
    status = ["open"] * A
    idle = [0] * A
    letters = [""] * A
    for stage in range(1, STAGES + 1):
        for i in range(A):
            if status[i] != "open":
                continue
            u = rng.random()
            pos, neg = (HIT_T, NEG_T) if truth[i] else (HIT_F, NEG_F)
            if u < pos:
                margin[i] += POS
                letters[i] += "+"
                idle[i] = 0
            elif u < pos + neg:
                margin[i] += NEG
                letters[i] += "-"
                idle[i] = 0
            else:
                idle[i] += 1
                if silence:
                    margin[i] += SIL
            if margin[i] >= THETA:
                status[i] = "solved"
            elif margin[i] <= -THETA:
                status[i] = "declined"
            elif idle[i] >= CLOSURE_R:
                status[i] = "closed undecided" if letters[i] else "closed, nothing read"
        if record is not None:
            for i in range(A):
                record.append([rule, stage, f"node {i + 1:02d}", "true value" if truth[i] else "not a value",
                               round(margin[i], 3), status[i], len(letters[i])])
    final = ["undecided at budget" if s == "open" else s for s in status]
    wrong = sum(1 for t, s in zip(truth, final) if (s == "solved" and not t) or (s == "declined" and t))
    return final, wrong, truth


rec = []
for rule, silence in RULES.items():
    final, wrong, truth = loop(random.Random(11), silence, rec, rule)
    print(f"  one loop, {rule}:", {s: final.count(s) for s in sorted(set(final))}, "wrong:", wrong)
for r in rec:                                   # the last stage's open nodes are undecided at budget
    if r[1] == STAGES and r[5] == "open":
        r[5] = "undecided at budget"
write("03-stages.csv", ["rule", "stage", "node", "truth", "margin", "status", "observations"], rec)

rows = []
for rule, silence in RULES.items():
    rng = random.Random(7)
    for run in range(2000):
        final, wrong, truth = loop(rng, silence)
        true_solved = sum(1 for t, s in zip(truth, final) if t and s == "solved")
        undecided = sum(1 for s in final if s not in ("solved", "declined"))
        rows.append([rule, run + 1, wrong, "any node published wrongly" if wrong else "no node wrong",
                     true_solved, sum(1 for s in final if s == "declined"), undecided])
    sub = [r for r in rows if r[0] == rule]
    bad = sum(1 for r in sub if r[2])
    print(f"  {rule}: runs with any wrong publication {bad}/2000 = {bad / 2000:.4f} (alpha {ALPHA});"
          f" mean true solved {sum(r[4] for r in sub) / 2000:.3f}, declined {sum(r[5] for r in sub) / 2000:.2f},"
          f" undecided {sum(r[6] for r in sub) / 2000:.2f}")
write("03-runs.csv", ["rule", "run", "wrong", "outcome", "true_values_solved", "declined", "undecided"], rows)

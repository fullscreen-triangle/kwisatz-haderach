"""Chapter 01 figures: the causal runtime's two measurable claims.

1. 01-completion.csv: run to completion against halt on error. The sweep of the CKG
   manuscript's validator (docs/publications/long-grass/causal-knowledge-graph-runtime/
   validation/run_to_completion.py): linear chains of length 4..32, anomaly density 0..0.5,
   an anomalous node every round(1/d) nodes starting at that index. This runtime reaches every
   node; a halt-on-error runtime stops at the first anomaly. Re-run here with the same rule.
2. 01-resolution.csv: prefix containment (resolution_control.py, Prop. "prefix containment").
   Uniform address trees of branching b in {2, 3, 4} and depth D = 5. An edit at depth k names
   the length-k prefix of one leaf's address and touches every leaf beneath it: b^(D-k) leaves.
   One row per leaf and edit depth; the edited path is the address 1,1,1,1,1.
Standard library only.
"""
import csv
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent / "data"


def write(name, header, rows):
    with open(DATA / name, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(rows)
    print(name, len(rows), "rows")


# 1. Run to completion -------------------------------------------------------------
lengths = [4, 8, 12, 16, 20, 24, 28, 32]
densities = [0.0, 0.1, 0.2, 0.3, 0.4, 0.5]
rows = []
frac = {}
for d in densities:
    tot_rt = tot_h = 0
    for L in lengths:
        if d == 0.0:
            anoms = set()
        else:
            step = max(1, round(1 / d))
            anoms = set(range(step, L, step))
        reached = L                                # every node is dispatched
        halt = min(anoms) if anoms else L          # stops before the first anomaly
        tot_rt += reached
        tot_h += halt
        for name, n in (("this runtime", reached), ("halt on error", halt)):
            rows.append([name, L, d, len(anoms), n, round(n / L, 4), L - halt])
    frac[d] = tot_h / tot_rt
write("01-completion.csv", ["runtime", "chain_length", "anomaly_density", "anomalies",
                            "nodes_reached", "fraction_completed", "nodes_recovered"], rows)
print("halt-on-error completion by density:", {d: round(v, 2) for d, v in frac.items()})

# 2. Resolution ---------------------------------------------------------------------
D = 5
rows = []
for b in (2, 3, 4):
    n = b ** D
    target = [1] * D
    for leaf in range(n):
        digits = []
        x = leaf
        for _ in range(D):
            digits.append(x % b)
            x //= b
        digits.reverse()
        pos = (leaf + 0.5) / n
        for k in range(1, D + 1):
            touched = digits[:k] == target[:k]
            rows.append([f"b = {b}", k, round(pos, 5), "touched" if touched else "untouched",
                         b ** (D - k), round(b ** (D - k) / n, 5)])
write("01-resolution.csv", ["branching", "edit_depth", "leaf_position", "leaf", "blast_radius",
                            "fraction_touched"], rows)
for b in (2, 3, 4):
    print(b, [b ** (D - k) for k in range(1, D + 1)])

"""Chapter 12 figures: ladders and the kernel's validation record.

1. Ladders (micro-kernel/docs, Papers II and III; validation/exp_sangoma.py and exp_mishima.py).
   A ladder of rungs with powers p_i has composite power 1 - prod(1 - p_i). A target p* is
   reached by repeating the strongest rung p after ceil(log(1 - p*) / log(1 - p)) rungs, the
   depth sangoma's checker names when it refuses a target. Under the reciprocal cost law of the
   validation suite (refinement_cost(t) = 1/t), sharpening one separator to p* costs
   1 / (1 - p*) and a ladder of n rungs of power p costs n / p. The book sweeps both over a
   grid of targets and rung powers and checks its numbers against the validation record
   `sangoma_nesting_beats_sharpening.json` (rung power 0.35, five targets).
2. Run to completion (validation/results/kernel_run_to_completion.json): 48 cells of chain
   length x anomaly density, the kernel against a halt-on-error runtime. Copied, not recomputed.

Reads the validation results from a heihachi checkout (env HEIHACHI, or the default path below), and
writes stories/products/data/12-{ladder,completion}.csv.
"""
import csv
import json
import math
import os
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent / "data"
HEIHACHI = Path(os.environ.get("HEIHACHI", Path.home() / "Documents" / "audio" / "heihachi"))
RESULTS = HEIHACHI / "micro-kernel" / "validation" / "results"


def write(name, rows):
    with open(DATA / name, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    print(f"{name}: {len(rows)} rows")


def depth(target, p):
    return math.ceil(math.log(1 - target) / math.log(1 - p) - 1e-12)


def ladder_rows():
    rows = []
    for p in (0.2, 0.3, 0.35, 0.45, 0.55):
        for j in range(6, 81):
            nines = j / 20  # 0.3 .. 4.0
            target = 1 - 10 ** (-nines)
            n = depth(target, p)
            single = 1 / (1 - target)
            ladder = n / p
            rows.append({
                "rung_power": f"p = {p}",
                "target": round(target, 6),
                "nines": nines,
                "rungs": n,
                "single_cost": round(single, 3),
                "ladder_cost": round(ladder, 3),
                "log10_ratio": round(math.log10(single / ladder), 4),
                "cheaper": "ladder" if ladder < single - 1e-9 else ("tie" if abs(ladder - single) < 1e-9 else "sharpening"),
                "row": "book's grid",
            })
    rec = json.loads((RESULTS / "sangoma_nesting_beats_sharpening.json").read_text())
    for r in rec["rows"]:
        t, p = r["target"], rec["per_rung_power"]
        n = depth(t, p)
        assert n == r["ladder_rungs"], (t, n, r)
        assert abs(round(n / p, 2) - r["ladder_cost"]) < 1e-9, (t, r)
        assert abs(round(1 / (1 - t), 2) - r["single_cost"]) < 1e-6, (t, r)
        rows.append({
            "rung_power": f"p = {p}", "target": t, "nines": round(-math.log10(1 - t), 4),
            "rungs": n, "single_cost": r["single_cost"], "ladder_cost": r["ladder_cost"],
            "log10_ratio": round(math.log10(r["ratio"]), 4),
            "cheaper": "ladder" if r["ratio"] > 1.0001 else ("tie" if abs(r["ratio"] - 1) < 1e-3 else "sharpening"),
            "row": "validation record",
        })
    print("re-computation matches sangoma_nesting_beats_sharpening.json")
    return rows


def completion_rows():
    rec = json.loads((RESULTS / "kernel_run_to_completion.json").read_text())
    rows = []
    for r in rec["rows"]:
        for runtime, key in (("heihachi kernel", "kernel_reached"), ("halt on error", "halting_reached")):
            rows.append({
                "runtime": runtime,
                "length": str(r["length"]),
                "density": r["density"],
                "density_label": f"{int(r['density'] * 100)} %",
                "reached": r[key],
                "share_reached": round(r[key] / r["length"], 4),
                "abandoned": r["length"] - r[key],
            })
    print("worst halting fraction", rec["worst_halting_fraction"], "max recovered", rec["max_nodes_recovered"])
    return rows


if __name__ == "__main__":
    write("12-ladder.csv", ladder_rows())
    write("12-completion.csv", completion_rows())

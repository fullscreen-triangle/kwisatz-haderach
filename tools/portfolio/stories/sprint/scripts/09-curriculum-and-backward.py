"""Chapter 09: the 2025 curriculum rule and the 2026 theory that inverted it.

Writes to ../data/:
  09-curriculum-rule.csv  the fallback difficulty score of purpose's create_curriculum_dataset
                          (main/trainer/enhanced_distillation.py) over a grid of answer lengths and
                          equation-marker counts: computed, not measured
  09-backward.csv         sample ratios of forward over backward training: the two theorems of
                          backward-training-principle.tex against the model factory's exp03 and exp04
  09-lora-rank.csv        exp06 of the model factory: accuracy against LoRA rank per (K, L)

The validation results are read from the purpose repository (read-only). Standard library only.

    python 09-curriculum-and-backward.py PATH/TO/purpose
"""
import csv
import json
import math
import sys
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "data"
RES = "mechanistic-synthesis/publication/purpose-model-factory/validation/results"


def write(name, rows):
    with open(OUT / name, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    print(name, len(rows))


def curriculum_rule():
    rows = []
    for length in range(0, 5001, 100):           # characters in the answer
        for eq in range(0, 9):                    # count of "=" plus "\" in the answer
            ls = min(3, 1 + length // 1000)
            es = min(2, eq // 2)
            d = ls + es
            tier = "Basic" if d <= 2 else "Intermediate" if d == 3 else "Advanced"
            rows.append({"answer_chars": length, "equation_marks": eq, "length_score": ls,
                         "equation_score": es, "score": d, "tier": tier})
    return rows


def backward(repo: Path):
    rows = []
    e3 = json.loads((repo / RES / "exp03_sample_complexity_gap.json").read_text(encoding="utf-8"))
    for r in e3["results_per_depth"]:
        o = r["observed_ratio"]
        rows.append({"series": "exp03 observed, linear cascade", "N": r["cascade_depth_N"],
                     "ratio": o["mean"], "log2_ratio": round(math.log2(o["mean"]), 4), "seeds": o["n"]})
    e4 = json.loads((repo / RES / "exp04_exponential_saving.json").read_text(encoding="utf-8"))
    for r in e4["results_per_depth"]:
        o = r["observed_ratio"]
        rows.append({"series": "exp04 observed, binary cascade", "N": r["cascade_depth_N"],
                     "ratio": o["mean"], "log2_ratio": round(math.log2(o["mean"]), 4), "seeds": o["n"]})
    for n in range(1, 11):
        rows.append({"series": "theorem: N + 1", "N": n, "ratio": n + 1,
                     "log2_ratio": round(math.log2(n + 1), 4), "seeds": ""})
        rows.append({"series": "theorem bound: 2^(N-1)", "N": n, "ratio": 2 ** (n - 1),
                     "log2_ratio": n - 1, "seeds": ""})
    return rows


def lora(repo: Path):
    e6 = json.loads((repo / RES / "exp06_lora_rank_saturation.json").read_text(encoding="utf-8"))
    rows = []
    for c in e6["results_per_config"]:
        for p in c["per_rank"]:
            a = p["accuracy"]
            rows.append({"config": f"K={c['K']}, L={c['L']}", "K": c["K"], "L": c["L"],
                         "bound_K_plus_L": c["theoretical_minimum_rank"], "rank": p["rank"],
                         "rank_over_bound": round(p["rank"] / c["theoretical_minimum_rank"], 4),
                         "accuracy": round(a["mean"], 4), "ci95_lo": round(a["ci95_lo"], 4),
                         "ci95_hi": round(a["ci95_hi"], 4), "seeds": a["n"]})
    return rows


if __name__ == "__main__":
    repo = Path(sys.argv[1])
    write("09-curriculum-rule.csv", curriculum_rule())
    write("09-backward.csv", backward(repo))
    write("09-lora-rank.csv", lora(repo))

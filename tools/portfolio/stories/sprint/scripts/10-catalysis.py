"""Chapter 10: why three sources and not two. The multiplicative law of catalytic power from
publications/federated-retrieval-augmentation (Theorem 8.6, Corollary 8.7) of four-sided-triangle.

  pi(gamma_1 ... gamma_n) = 1 - prod_i (1 - pi_i)

Writes ../data/10-catalysis.csv: the formula for one source repeated n times at four powers and for the
diverse sequence of exp04 (0.5, 0.35, 0.3, 0.25), computed here; and exp04's own randomly drawn chains
with the paper's predicted and simulated composite powers, read from the repository (read-only).

Standard library only.   python 10-catalysis.py PATH/TO/four-sided-triangle
"""
import csv
import json
import sys
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "data" / "10-catalysis.csv"
EXP = "publications/federated-retrieval-augmentation/validation/results/exp04_multiplicative_law.json"


def main(repo: Path):
    rows = []
    for p in (0.2, 0.35, 0.4, 0.6):
        for n in range(0, 13):
            rows.append({"series": f"one source repeated, power {p}", "n_sources": n, "mean_power": p,
                         "composite": round(1 - (1 - p) ** n, 6), "simulated": "", "kind": "formula"})
    acc, diverse = 1.0, [0.5, 0.35, 0.3, 0.25]
    rows.append({"series": "four different sources (exp04)", "n_sources": 0, "mean_power": 0.35,
                 "composite": 0.0, "simulated": "", "kind": "formula"})
    for n, p in enumerate(diverse, 1):
        acc *= 1 - p
        rows.append({"series": "four different sources (exp04)", "n_sources": n,
                     "mean_power": round(sum(diverse[:n]) / n, 4), "composite": round(1 - acc, 6),
                     "simulated": "", "kind": "formula"})
    d = json.loads((repo / EXP).read_text(encoding="utf-8"))
    for c in d["sample_chain_checks"]:
        rows.append({"series": "exp04 random chain", "n_sources": c["n"],
                     "mean_power": round(sum(c["powers"]) / len(c["powers"]), 4),
                     "composite": round(c["predicted"], 6), "simulated": round(c["simulated"], 6),
                     "kind": "experiment"})
    with open(OUT, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    print(len(rows), "rows; chain checks in the file:", d["chain_checks_count"],
          "max error:", d["max_abs_error_predicted_vs_simulated"])


if __name__ == "__main__":
    main(Path(sys.argv[1]))

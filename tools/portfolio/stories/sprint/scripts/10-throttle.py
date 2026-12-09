"""Chapter 10: the decision surface of four-sided-triangle's throttle detector (app/core/throttle_detection.py).

The detector scores a response to a query with three weighted pattern scores and a density factor:
  token limitation (weight 0.4):  +0.3 an indicator phrase ("here's a summary", ...), +0.4 a truncated
                                  ending ("etc."), +0.3 fewer than 0.7 x min(200 x words(query)/10, 2000) words
  depth limitation (weight 0.3):  +0.3 an indicator phrase ("simplified explanation", ...)
  computation limitation (0.3):   +0.3 an indicator phrase ("rough estimate", ...)
  density: rho = 0.5 keyword overlap + 0.3 min(1, numbers/10) + 0.2 min(1, capitalised spans/20);
           expected 0.7 (+0.1 calculate/compute/analyze/quantify/measure, +0.1 specific/detailed/precise/exact,
           -0.2 overview/summary/general/briefly), clipped to [0.4, 1]; if rho < 0.7 x expected the factor
           0.4 (1 - rho / expected) is added.
  Throttling is declared when the sum exceeds 0.5 (the timing factor needs a response time and is 0 here).

The grid fixes the query to the first Berlin sub-query (15 words, expected density 0.8, so the length rule
asks for 210 words) and the capitalised spans to 10, and varies the response's length, count of numbers,
keyword overlap and phrasing. The rules are the repository's; the responses are hypothetical.

Standard library only.   python 10-throttle.py   -> ../data/10-throttle-surface.csv
"""
import csv
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "data" / "10-throttle-surface.csv"
QUERY_WORDS, EXPECTED = 15, 0.8
MIN_WORDS = 0.7 * min(200 * QUERY_WORDS / 10, 2000)  # 210
PHRASES = {  # label: (token indicator, truncated ending, depth indicator, computation indicator)
    "plain": (0, 0, 0, 0),
    "\"here's a summary\"": (1, 0, 0, 0),
    "ends in \"etc.\"": (0, 1, 0, 0),
    "summary and \"etc.\"": (1, 1, 0, 0),
    "\"simplified explanation\"": (0, 0, 1, 0),
    "\"rough estimate\"": (0, 0, 0, 1),
}
STRATEGY = {"token limitation": "partitioning (0.9)", "depth limitation": "component assembly (0.9)",
            "computation limitation": "step by step (0.9)"}


def main():
    rows = []
    for words in range(25, 501, 25):
        for numbers in range(0, 13):
            for overlap in (0.2, 0.6, 1.0):
                for label, (ti, tr, di, ci) in PHRASES.items():
                    token = min(1.0, 0.3 * ti + 0.4 * tr + 0.3 * (words < MIN_WORDS))
                    depth = min(1.0, 0.3 * di)
                    comp = min(1.0, 0.3 * ci)
                    weighted = {"token limitation": 0.4 * token, "depth limitation": 0.3 * depth,
                                "computation limitation": 0.3 * comp}
                    rho = 0.5 * overlap + 0.3 * min(1.0, numbers / 10) + 0.2 * min(1.0, 10 / 20)
                    density = 0.4 * (1 - rho / EXPECTED) if rho < 0.7 * EXPECTED else 0.0
                    total = sum(weighted.values()) + density
                    top = max(weighted.items(), key=lambda kv: kv[1])[0]
                    detected = total > 0.5
                    rows.append({"response_words": words, "numbers": numbers, "keyword_overlap": overlap,
                                 "phrasing": label, "density": round(rho, 4), "density_factor": round(density, 4),
                                 "pattern_score": round(sum(weighted.values()), 4), "total": round(total, 4),
                                 "verdict": "throttled" if detected else "accepted",
                                 "bypass": STRATEGY[top] if detected else "none"})
    with open(OUT, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    print(len(rows), "rows;", sum(r["verdict"] == "throttled" for r in rows), "throttled")


if __name__ == "__main__":
    main()

"""Chapter 10: the eight stages of four-sided-triangle, their quality bar and their time budget.

Constants are copied from the repository (read-only):
  thresholds and maximum refinements  app/orchestrator/process_monitor.py (default_thresholds, max_refinements)
  timeouts                            the SpecializedOrchestrator example of the 2025 README
  models                              docs/specialised.md and the README of 2025-04-30 / 2025-06-12

Writes to ../data/:
  10-stages.csv       one row per (stage, quality dimension): an edge from the previous stage for the
                      pipeline view, with the threshold the process monitor demands
  10-time-budget.csv  one interval per pass of each stage under three scenarios: one pass; every stage
                      refined once (where allowed); every stage refined to its maximum. The refinement
                      scenarios assume each pass may use the stage's whole timeout: an upper bound
                      computed from the constants, not a measurement.

Standard library only.   python 10-pipeline.py
"""
import csv
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "data"

STAGES = [  # id, name, timeout (s), max refinements, models named in the documents
    ("query_processor", "0 Query Processor", 10, 2, "Phi-3-mini-4k-instruct; Mixtral-8x22B for hard queries"),
    ("semantic_atdb", "1 Semantic ATDB", 10, 1, "bge-reranker-base"),
    ("domain_knowledge", "2 Domain Knowledge", 20, 2, "sprint expert gpt2-enhanced + sprint-llm-distilled (PEFT)"),
    ("reasoning_optimization", "3 Reasoning Optimization", 30, 2, "Qwen-2-7B-Instruct / deepseek-math-7b-rl"),
    ("solution_generation", "4 Solution Generation", 45, 2, "phi3 / mixtral / biomedlm at T = 0.7 / 0.3 / 0.9"),
    ("response_scoring", "5 Response Scoring", 15, 1, "reward-model-deberta-v3-large-v2"),
    ("response_comparison", "6 Ensemble Diversification", 15, 1, "bge-reranker-v2-m3 + DPP"),
    ("threshold_verification", "7 Threshold Verification", 10, 1, "bart-large-mnli"),
]
THRESHOLDS = {
    "query_processor": {"completeness": 0.7, "confidence": 0.6, "structure": 0.8},
    "semantic_atdb": {"completeness": 0.7, "relevance": 0.6, "coverage": 0.7},
    "domain_knowledge": {"completeness": 0.8, "accuracy": 0.8, "coverage": 0.7, "relevance": 0.7},
    "reasoning_optimization": {"completeness": 0.7, "consistency": 0.8, "optimization": 0.7},
    "solution_generation": {"completeness": 0.8, "relevance": 0.8, "informativeness": 0.7, "structure": 0.7},
    "response_scoring": {"completeness": 0.7, "accuracy": 0.8, "objectivity": 0.8},
    "response_comparison": {"completeness": 0.7, "comparison_depth": 0.7, "objectivity": 0.8},
    "threshold_verification": {"completeness": 0.8, "accuracy": 0.8, "verification_depth": 0.7},
}


def write(name, rows):
    with open(OUT / name, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    print(name, len(rows))


def stages():
    rows, prev = [], "the question"
    for sid, name, timeout, refs, model in STAGES:
        for dim, thr in THRESHOLDS[sid].items():
            rows.append({"source": prev, "target": name, "stage": name, "dimension": dim.replace("_", " "),
                         "threshold": thr, "critical_below": round(0.8 * thr, 2), "timeout_s": timeout,
                         "max_refinements": str(refs), "models": model})
        prev = name
    return rows


def budget():
    rows = []
    scenarios = [("one pass", lambda r: 0), ("each stage refined once", lambda r: min(r, 1)),
                 ("each stage refined to its maximum", lambda r: r)]
    for label, refinements in scenarios:
        t = 0
        for sid, name, timeout, refs, _ in STAGES:
            for k in range(1 + refinements(refs)):
                rows.append({"scenario": label, "stage": name, "pass": "first pass" if k == 0 else f"refinement {k}",
                             "start_s": t, "end_s": t + timeout, "seconds": timeout, "scenario_total_s": None})
                t += timeout
        for r in rows:
            if r["scenario"] == label:
                r["scenario_total_s"] = t
    return rows


if __name__ == "__main__":
    write("10-stages.csv", stages())
    write("10-time-budget.csv", budget())

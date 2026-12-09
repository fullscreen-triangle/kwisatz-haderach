"""Chapter 09: tables read from the May 2025 distillation run of `purpose`.

Inputs (both read-only):
  LOG   distributed_processing.log from the purpose repository (committed at its root)
  PAPERS a per-paper extraction table with columns run_id, run_started, order_in_run, paper_file,
         topic_guess, extracted_at, seconds_since_previous, venue_guess (topic and venue are guesses
         made from file names alone; personal documents are already replaced by a withheld row)

Writes, next to this script's ../data/:
  09-extraction.csv   one row per paper per successful extraction run (runs 5-8)
  09-papers.csv       one row per distinct paper, with its mean extraction time over the runs
  09-http-calls.csv   one row per call to the teacher's chat-completions endpoint
  09-funnel.csv       one row per unit (paper or question slot) and step it passed between

Only timestamps, status codes, phases and file names of published papers leave the log; no path
and no personal file name is written. Standard library only.

    python 09-distillation-log.py LOG PAPERS
"""
import csv
import re
import sys
from collections import defaultdict
from datetime import datetime
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "data"
DAY0 = datetime(2025, 5, 29)  # hours are counted from midnight of 29 May 2025 on the log's clock
TOPIC = {
    "journal-article-topic-not-in-filename": "article (topic not in file name)",
    "biomechanics-kinematics": "biomechanics and kinematics",
    "physiology-nutrition": "physiology, nutrition, anthropometry",
    "strength-power-training": "strength, power, training",
    "race-analysis-championships": "championship race analysis",
    "physics-preprints": "physics preprints (wind, altitude)",
    "bolt-and-berlin-2009": "Bolt and Berlin 2009",
    "rules-regulations": "World Athletics rules",
    "textbooks": "textbook",
    "personal-document": "withheld",
}


def ts(s: str) -> datetime:
    return datetime.strptime(s[:23], "%Y-%m-%d %H:%M:%S,%f") if "," in s[:23] else datetime.fromisoformat(s)


def hours(t: datetime) -> float:
    return round((t - DAY0).total_seconds() / 3600, 4)


def clean(name: str) -> str:
    return name.replace("\ufffds", "'s").replace(" \ufffd ", " - ").replace("\ufffd", "-")


def read_log(path: Path):
    runs, calls, starts = 0, [], {}
    phase = "start-up"
    line_re = re.compile(r"^(\d{4}-\d\d-\d\d \d\d:\d\d:\d\d,\d{3}) - ([\w.\-]+) - (\w+) - (.*)$")
    for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
        m = line_re.match(line)
        if not m:
            continue
        t, _, _, msg = m.groups()
        t = ts(t)
        if msg.startswith("Starting distillation pipeline"):
            runs += 1
            starts[runs] = t
            phase = "start-up"
        elif msg.startswith("Extracting knowledge from papers"):
            phase = "1 extraction"
        elif msg.startswith("Creating knowledge map"):
            phase = "2 knowledge map"
        elif re.match(r"Generating \d+ QA pairs", msg):
            phase = "3 question generation"
        elif msg.startswith("Generating enhanced responses"):
            phase = "4 answer enhancement"
        elif msg.startswith("HTTP Request: POST"):
            code = re.search(r'"HTTP/1.1 (\d{3})', msg).group(1)
            calls.append({"run": f"run {runs}", "phase": phase, "status": code,
                          "hour": hours(t), "minutes_into_run": round((t - starts[runs]).total_seconds() / 60, 3)})
    return calls, starts


def main(log: Path, papers: Path) -> None:
    calls, starts = read_log(log)
    with open(OUT / "09-http-calls.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, ["run", "phase", "status", "hour", "minutes_into_run"])
        w.writeheader()
        w.writerows(calls)

    rows = list(csv.DictReader(open(papers, encoding="utf-8")))
    ext, per_paper = [], defaultdict(list)
    for r in rows:
        run = int(r["run_id"])
        t = ts(r["extracted_at"])
        paper = clean(r["paper_file"])
        topic = TOPIC.get(r["topic_guess"], r["topic_guess"])
        venue = r["venue_guess"] or "not inferable from the file name"
        gap = float(r["seconds_since_previous"] or 0)
        ext.append({"run": f"run {run}", "order": int(r["order_in_run"]), "paper": paper, "topic": topic,
                    "venue": venue, "minutes_into_run": round((t - starts[run]).total_seconds() / 60, 3),
                    "hour": hours(t), "seconds_for_paper": gap})
        per_paper[paper].append((topic, venue, gap))
    with open(OUT / "09-extraction.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, list(ext[0]))
        w.writeheader()
        w.writerows(ext)
    with open(OUT / "09-papers.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["paper", "topic", "venue", "mean_seconds", "runs"])
        for p, v in sorted(per_paper.items(), key=lambda kv: kv[1][0][0]):
            w.writerow([p, v[0][0], v[0][1], round(sum(g for *_, g in v) / len(v), 1), len(v)])

    # The funnel of the run that finished (run 8, 31 May 2025), as the log records it:
    # 100 PDFs found, 99 extracted; ten chunks of ten papers (the last nine) sent to the map, of which
    # chunks 5, 7 and 10 parsed; 200 question slots requested in ten batches, 87 returned; the 87 cut
    # into thirds. Each row is one unit passing from one step to the next.
    funnel = []
    add = lambda n, s, t, unit: funnel.extend({"source": s, "target": t, "unit": unit} for _ in range(n))
    add(99, "100 PDFs found", "99 extracted", "paper")
    add(1, "100 PDFs found", "no usable text", "paper")
    add(29, "99 extracted", "map chunks parsed (5, 7, 10)", "paper")
    add(70, "99 extracted", "map chunks malformed (7 of 10)", "paper")
    add(29, "map chunks parsed (5, 7, 10)", "knowledge map", "paper")
    add(87, "200 questions requested", "87 question-answer pairs", "question slot")
    add(113, "200 questions requested", "not returned", "question slot")
    for tier in ("Basic", "Intermediate", "Advanced"):
        add(29, "87 question-answer pairs", f"{tier} third", "question slot")
    with open(OUT / "09-funnel.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, ["source", "target", "unit"])
        w.writeheader()
        w.writerows(funnel)
    print(len(calls), "calls;", len(ext), "extractions;", len(per_paper), "papers;", len(funnel), "funnel rows")


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]))

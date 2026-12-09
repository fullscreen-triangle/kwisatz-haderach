"""Chapter 09: the commit histories of purpose and four-sided-triangle on one time axis.

Reads `git log` (read-only) from the two public repositories and writes ../data/09-commits.csv:
one row per commit with its repository, date as a decimal year, and the phase of the work it
belongs to. Phases are assigned by date from the record described in chapters 09 and 10; commit
subjects are not copied. Standard library only.

    python 09-commits.py PATH/TO/purpose PATH/TO/four-sided-triangle
"""
import csv
import subprocess
import sys
from datetime import date
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "data" / "09-commits.csv"

# (first day, phase) per repository, in order; a commit takes the last phase that began on or before it.
PHASES = {
    "purpose": [
        (date(2025, 5, 1), "sprint model, 2025"),
        (date(2025, 8, 1), "host for theory manuscripts"),
        (date(2026, 4, 1), "backward training and model factory"),
        (date(2026, 5, 15), "cascades, Rust binary, code navigation"),
        (date(2026, 9, 1), "accountable compilation and platform"),
    ],
    "four-sided-triangle": [
        (date(2025, 4, 1), "pipeline design, 2025"),
        (date(2025, 5, 25), "sprint experts wired in"),
        (date(2025, 6, 20), "Rust core and Turbulance"),
        (date(2026, 9, 1), "retrieval as individuation, 2026"),
    ],
}


def decimal_year(d: date) -> float:
    start, end = date(d.year, 1, 1), date(d.year + 1, 1, 1)
    return round(d.year + (d - start).days / (end - start).days, 4)


def main(purpose: Path, fst: Path) -> None:
    rows = []
    for name, path in (("purpose", purpose), ("four-sided-triangle", fst)):
        out = subprocess.run(["git", "-C", str(path), "log", "--reverse", "--format=%ad", "--date=short"],
                             capture_output=True, text=True, check=True).stdout.split()
        for i, s in enumerate(out, 1):
            d = date.fromisoformat(s)
            phase = [p for start, p in PHASES[name] if start <= d][-1]
            rows.append({"repository": name, "date": s, "year": decimal_year(d), "commit_no": i, "phase": phase})
    with open(OUT, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    print(len(rows), "commits")


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]))

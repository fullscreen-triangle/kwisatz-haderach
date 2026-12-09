"""Every lab notebook entry (commit) of the book's public repositories, one row each.

Reads the repository readings a portfolio build leaves in its state directory
(story-<repo>.json) and writes data/21-notebook.csv. Usage:
    python scripts/21-notebook.py <state-dir>
"""
import csv
import datetime as dt
import json
import sys
import tomllib
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
state = Path(sys.argv[1])
st = tomllib.loads((HERE / "story.toml").read_text(encoding="utf-8"))
rows = []
for i, x in enumerate(st["experiment"], 1):
    for r in x.get("repo", []):
        f = state / f"story-{r['name']}.json"
        if r.get("private") or not f.exists():
            continue
        for c in json.loads(f.read_text(encoding="utf-8"))["commits"]:
            t = dt.datetime.fromisoformat(c["t"])
            u = t.astimezone(dt.timezone.utc)
            start = dt.datetime(u.year, 1, 1, tzinfo=dt.timezone.utc)
            year = u.year + (u - start).total_seconds() / ((start.replace(year=u.year + 1) - start).total_seconds())
            rows.append({"repo": r["name"], "part": f"{i}. {x['title']}", "lane": x["lane"],
                         "when": round(year, 4), "month": f"{u:%Y-%m}",
                         "hour": t.hour + t.minute / 60, "weekday": f"{t:%u %a}"})
rows.sort(key=lambda r: r["when"])
with open(HERE / "data" / "21-notebook.csv", "w", newline="", encoding="utf-8") as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0]))
    w.writeheader()
    w.writerows(rows)
print(len(rows), "entries")

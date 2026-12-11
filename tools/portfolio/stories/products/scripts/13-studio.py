"""Products page 13 figures: GeoDCAT Studio, from the records the studio itself wrote.

Input: a folder of records, one JSON file per sample file, each written by the released
program as

    geodcat-studio-cli annotate --json --workspace <folder> <file> > <records>/<file>.json

The samples were seven small files: a two-line note (note.txt), one run as FIT and TCX (the
Garmin fixtures of gdc-testkit) and as GPX (its Coros fixture), and a 3 s tone, a 3 s video
and a still frame made with ffmpeg (clip.wav, clip.mp4, frame.png). For clip.mp4 a place and
a time window were supplied by hand, and a radius was not.

Output (no slot values are written, only what each slot is, where it came from and why it is
empty, so no place or time from a sample reaches the site):

    13-slots.csv   one row per slot of each record: reader, state, basis, depth, what it cites,
                   and for an empty slot the kind of reason ("empty slot" and "filled" stand
                   in the columns that do not apply)
    13-bytes.csv   every byte range a slot of clip.mp4 cites
    13-chain.csv   one row per link: what each filled slot rests on, and what the geocoder
                   waits for. A slot that takes part in a chain (it cites another slot, is
                   cited by one, or is a claim) is its own node; the others are grouped under
                   their reader ("media slots"), so the graph stays readable

Standard library only.  python 13-studio.py <records folder>
"""
import csv
import json
import sys
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent / "data"
ORDER = ["note.txt", "run.fit", "run.tcx", "run.gpx", "frame.png", "clip.wav", "clip.mp4"]


def write(name, header, rows):
    with open(DATA / name, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(rows)
    print(name, len(rows), "rows")


def why_empty(reason: str) -> str:
    r = reason.lower()
    if "not installed" in r or "was not found" in r:
        return "a tool is missing"
    if r.startswith("waits for"):
        return "waits for a supplied value"
    if r.startswith("below resolution"):
        return "below resolution"
    if r.startswith("precondition unmet"):
        return "a precondition is unmet"
    if "so no" in r:
        return "an earlier slot is empty"
    return "the file does not hold it"


def origin(src: dict) -> str:
    t = src["type"]
    if t in ("bytes", "part"):
        return "the file's bytes"
    if t == "time":
        return "decoded samples"
    if t == "slot":
        return src["slot"]
    label = src.get("label") or ""
    return "a person" if label.startswith("entered by a person") else label or "outside the file"


def cites(sources: list) -> str:
    kinds = {s["type"] for s in sources}
    if kinds & {"bytes", "part"}:
        return "bytes of the file"
    if "slot" in kinds:
        return "other slots"
    if "time" in kinds:
        return "decoded samples"
    if any((s.get("label") or "").startswith("entered by a person") for s in sources):
        return "a person"
    if sources:
        return "the file system"
    return "no location given"


def main(folder: Path) -> None:
    records = {}
    for p in folder.glob("*.json"):
        rec = json.loads(p.read_text(encoding="utf-8"))[0]
        records[rec["file"]["name"]] = rec
    missing = [n for n in ORDER if n not in records]
    if missing:
        sys.exit(f"missing records: {', '.join(missing)}")

    chained = {"claim.place", "claim.radius_m", "claim.from", "claim.to"}
    for rec in records.values():
        for run in rec["runs"]:
            for v in run["values"]:
                cited = [s["slot"] for s in v.get("sources") or [] if s["type"] == "slot"]
                if cited and v["state"] == "filled":
                    chained.update(cited + [v["slot"]])

    def node(v):
        return v["slot"] if v["slot"] in chained else f'{v["reader"]} slots'

    slots, spans, chain = [], [], []
    for name in ORDER:
        rec = records[name]
        filled = set()
        for run in rec["runs"]:
            for v in run["values"]:
                state = v["state"]
                if state == "filled":
                    filled.add(v["slot"])
                srcs = v.get("sources") or []
                slots.append([name, rec["file"]["kind"], v["reader"], v["slot"], state,
                              v["basis"] if state == "filled" else "empty slot",
                              str(v["depth"]) if state == "filled" else "empty slot",
                              cites(srcs) if state == "filled" else "empty slot",
                              why_empty(v.get("reason", "")) if state != "filled" else "filled"])
                if state != "filled":
                    continue
                for o in sorted({origin(s) for s in srcs} or {"no location given"}):
                    chain.append([name, o, node(v), "rests on"])
                if name == "clip.mp4":
                    for s in srcs:
                        if s["type"] == "bytes":
                            spans.append([v["reader"], v["slot"], s["start"], s["end"], s["end"] - s["start"]])
        for run in rec["runs"]:
            if run["reader"] == "geocode" and run["status"] == "waiting":
                for c in ("claim.place", "claim.radius_m", "claim.from", "claim.to"):
                    chain.append([name, c, "geocode (waiting)", "supplied" if c in filled else "awaited"])
                    if c in filled:
                        continue
                    chain.append([name, "a person", c, "awaited"])

    write("13-slots.csv", ["file", "kind", "reader", "slot", "state", "basis", "depth", "cites", "why_empty"], slots)
    write("13-bytes.csv", ["reader", "slot", "first_byte", "end_byte", "bytes"], spans)
    write("13-chain.csv", ["file", "source", "target", "link"], chain)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(Path(sys.argv[1]))

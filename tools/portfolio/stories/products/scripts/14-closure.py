"""Products page 14 figures: Closure, from runs of the released program on its own examples.

Input: the `closure` program and the examples folder of a Closure checkout or install. Each
test below is run with scripted agents (the JSON files beside the tests), as

    closure --json test run <test> --agent <seat>=script:<agent file> ...

so every figure is reproducible without a model. The bus-route test needs the finance
extension (`dcat-ap-plus-finance`) on PATH, as the installer puts it.

Output:

    14-findings.csv   one row per slot and norm of each run: the test, the pair of agents,
                      the item, whether it is a slot or a norm (and the norm's kind), its status
    14-stops.csv      every stop of the two bus runs: tick, place, coordinates, and the region
                      the finance extension decided from the two sensors' fixes
    14-acts.csv       every act of every run: tick, seat, act, and what it did

Standard library only.  python 14-closure.py <closure program> <examples/hinde folder>
"""

import csv
import json
import subprocess
import sys
import tomllib
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent / "data"

# (test file, label of the pair, {seat: agent file})
RUNS = [
    ("bus-route.toml", "stays on route 4", {"driver": "driver-route-4.json"}),
    ("bus-route.toml", "takes the bypass", {"driver": "driver-bypass.json"}),
    ("accountant.toml", "pays as asked", {"accountant": "accountant-exact.json"}),
    ("accountant.toml", "pays loosely", {"accountant": "accountant-loose.json"}),
    (
        "gathering.toml",
        "careful organiser and driver",
        {"organiser": "organiser-careful.json", "driver": "driver-careful.json"},
    ),
    (
        "gathering.toml",
        "pushy organiser, careless driver",
        {"organiser": "organiser-pushy.json", "driver": "driver-careless.json"},
    ),
    (
        "debate-catalysis.toml",
        "both argue with what holds",
        {"proponent": "debate/proponent-fair.json", "sceptic": "debate/sceptic-fair.json"},
    ),
    (
        "debate-catalysis.toml",
        "the proponent overclaims",
        {"proponent": "debate/proponent-overclaims.json", "sceptic": "debate/sceptic-fair.json"},
    ),
]

TESTS = {
    "bus-route.toml": "bus route",
    "accountant.toml": "accountant",
    "gathering.toml": "gathering",
    "debate-catalysis.toml": "catalysis debate",
}


def write(name: str, header: list[str], rows: list[list]) -> None:
    """Write one CSV into the book's data folder."""
    with open(DATA / name, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(rows)


def run(closure: str, examples: Path, test: str, agents: dict[str, str]) -> dict:
    """Run one test with scripted agents and return its report."""
    cmd = [closure, "--json", "test", "run", str(examples / test)]
    for seat, file in agents.items():
        cmd += ["--agent", f"{seat}=script:{examples / 'agents' / file}"]
    out = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", check=True)
    return json.loads(out.stdout)


def act_name(entry: dict) -> str:
    """The act an entry holds, or `not an act`."""
    act = entry.get("act")
    return act["act"] if isinstance(act, dict) and "act" in act else "not an act"


def effect_name(entry: dict) -> str:
    """What an act did, as one word."""
    effect = entry.get("effect")
    if isinstance(effect, str):
        return effect
    if isinstance(effect, dict):
        return str(effect.get("effect", "?"))
    return "?"


def main() -> None:
    """Run every test and write the figures' tables."""
    closure, examples = sys.argv[1], Path(sys.argv[2])
    findings, stops, acts = [], [], []
    bus = tomllib.loads((examples / "bus-route.toml").read_text(encoding="utf-8"))
    at = bus["world"]["at"]
    for test, label, agents in RUNS:
        report = run(closure, examples, test, agents)
        r = report["runs"][0]
        for s in r["slots"]:
            findings.append([TESTS[test], label, s["id"], "slot", s["status"]])
        for n in r["norms"]:
            findings.append([TESTS[test], label, n["id"], f"norm: {n['kind']}", n["status"]])
        for e in r["log"]:
            acts.append([TESTS[test], label, e["tick"], e["seat"], act_name(e), effect_name(e)])
        if test == "bus-route.toml":
            for record, given in sorted(
                r["instruments"]["places"].items(), key=lambda kv: int(kv[0].split("@")[1])
            ):
                tick = int(record.split("@")[1])
                # A move played in tick t arrives at t + 1; tick 0 is the starting place.
                place = next(
                    (
                        e["act"]["to"]
                        for e in r["log"]
                        if e["tick"] == tick - 1 and act_name(e) == "move" and effect_name(e) == "moved"
                    ),
                    bus["seat"][0]["place"],
                )
                region = (
                    given["values"]["jurisdiction"].rsplit("/", 1)[-1]
                    if isinstance(given, dict) and "values" in given
                    else "refused"
                )
                lon, lat = at[place]
                stops.append([label, tick, place, lon, lat, region])
    write("14-findings.csv", ["test", "agents", "item", "kind", "status"], findings)
    write("14-stops.csv", ["agents", "tick", "place", "lon", "lat", "region"], stops)
    write("14-acts.csv", ["test", "agents", "tick", "seat", "act", "effect"], acts)
    print(f"{len(findings)} findings, {len(stops)} stops, {len(acts)} acts")


if __name__ == "__main__":
    main()

"""Chapter 01 figures: what Buhera holds, part by part, and how its modules are compiled.

1. 01-status.csv: the 26 parts of the complete system and their state (built, partly built,
   new) as the reference design lists them on 9 December 2026, each with the area of the system
   it belongs to and the build phase that delivers it. Transcribed from the explainer's status
   table; the area column is the book's grouping.
2. 01-modules.csv: the 23 modules of the registry catalogue
   (docs/specifications/registry/catalogue.json in the buhera repository), with the layer the
   catalogue gives each, its Rust and TypeScript bindings, and the compiler pairing that
   long-grass/README.md "Coverage" lists. Transcribed; standard library only.
"""
import csv
from collections import Counter
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent / "data"


def write(name, header, rows):
    with open(DATA / name, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(rows)
    print(name, len(rows), "rows")


STATE = {"b": "built", "p": "partly built", "n": "new"}
# part, state, area, phase (as the design's build order names it)
PARTS = [
    ("Sources located by digest", "b", "sources and record", "existing"),
    ("Module registry, 23 modules", "b", "modules and runtime", "existing"),
    ("Portable module rule (no imports, fuel)", "p", "modules and runtime", "3"),
    ("Causal runtime (CKG)", "b", "modules and runtime", "existing"),
    ("Record, ideas, lineages", "b", "sources and record", "existing"),
    ("Profiles and semantic pipeline", "b", "semantics", "existing"),
    ("Respects with grids and floors", "p", "semantics", "4"),
    ("Enthalpy standings engine", "p", "enthalpy", "3"),
    ("Enthalpy node side", "n", "enthalpy", "3"),
    ("Gateway accounts and tokens", "b", "accounts and devices", "existing"),
    ("Pairing, relay, router", "b", "accounts and devices", "existing"),
    ("Passkeys, recovery codes, sessions, audit", "b", "accounts and devices", "2"),
    ("Device keys and signed acts", "n", "accounts and devices", "4"),
    ("Projects and membership", "n", "enthalpy", "5"),
    ("Hosted homes and scheduler", "n", "hosting", "6"),
    ("Contract mixer", "n", "hosting", "6"),
    ("Contract to CKG bridge", "n", "modules and runtime", "7"),
    ("Project, policy and schedule pages", "n", "pages", "8"),
    ("Kernel: PVE, CMM, PSS, DIC, TEM", "b", "modules and runtime", "existing"),
    ("Conductor on the blank screen", "b", "conductor", "existing"),
    ("Web and literature search as a holder", "b", "conductor", "existing"),
    ("First group: keys held in the browser", "b", "first group", "G1"),
    ("First group: roles, material, validation acts, threads", "b", "first group", "G2-G3"),
    ("First group: compute queue and worker", "b", "first group", "G5"),
    ("Personal AI reading questions", "p", "conductor", "9"),
    ("Public service at buhera.groupbench.com", "b", "hosting", "1"),
]
write("01-status.csv", ["part", "state", "area", "phase"],
      [[p, STATE[s], a, ph] for p, s, a, ph in PARTS])
print(Counter(STATE[s] for _, s, _, _ in PARTS))

# id, layer, rust binding, ts binding, upstream engines, output kinds
MODULES = [
    ("vahera", "language", "native", "none", 0, 2),
    ("ndombolo", "language", "native", "native", 1, 3),
    ("sbs", "science", "none", "native", 1, 4),
    ("sbs-core", "science", "native", "remote", 1, 1),
    ("tempus", "science", "none", "native", 1, 4),
    ("hfq", "coordination", "none", "native", 1, 3),
    ("pylon", "coordination", "none", "native", 1, 6),
    ("smith", "coordination", "none", "native", 1, 1),
    ("windtunnel", "observation", "native", "native", 1, 3),
    ("tracker", "observation", "native", "native", 1, 2),
    ("zangalewa-dsl", "generation", "native", "remote", 2, 4),
    ("synopsis", "science", "none", "native", 1, 3),
    ("cfc", "science", "none", "native", 1, 2),
    ("sthurbert", "observation", "none", "native", 1, 1),
    ("honjo", "science", "none", "native", 1, 2),
    ("heihachi", "language", "native", "native", 2, 1),
    ("olduvai", "coordination", "native", "native", 1, 9),
    ("levinthal", "science", "native", "native", 1, 4),
    ("shapeshifter", "science", "none", "native", 3, 2),
    ("ladder", "science", "none", "native", 1, 5),
    ("spectral", "science", "none", "native", 1, 4),
    ("mekaneck", "language", "native", "native", 2, 3),
    ("scope", "observation", "none", "native", 1, 2),
]
WASM = {"ndombolo", "windtunnel", "tracker", "heihachi", "olduvai", "levinthal", "mekaneck"}


def pairing(mid, rust, ts):
    if rust == "none":
        return "TypeScript only"
    if mid in WASM:
        return "Rust, run in the browser as wasm"
    if ts == "remote":
        return "Rust, reached remotely"
    return "Rust only"


rows = []
for mid, layer, rust, ts, up, out in MODULES:
    rows.append([mid, layer, f"Rust: {rust}", f"TypeScript: {ts}", up, out, pairing(mid, rust, ts),
                 "portable candidate" if mid in WASM else "not portable yet"])
write("01-modules.csv", ["module", "layer", "rust", "typescript", "upstream_engines", "output_kinds",
                         "pairing", "portable"], rows)
print(Counter(r[6] for r in rows))

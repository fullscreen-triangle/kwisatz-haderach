"""Chapter 10 figures: graphicalProcessViewer on the first half-reaction of aspartate aminotransferase.

Every table is computed here, standard library only, from the scene the tool writes for its bundled
example (``examples/transaminase/aat-first-half.scene.json``, schema gpv-scene/1, built with the Rust
engine; identical bytes to the scene the explainer page serves). Where the book recomputes a quantity
(cut keys, the contact spectrum, the observation field, distances) it does so from the scene's atoms
and bonds with the formulas stated in ``docs/explainer/notes.md`` and ``src/graphical_process_viewer/
field.py``, and writes the scene's own value beside its result.

  10-site.csv        the 746 atoms of the 1ARS active site (two chains of the assembly) and the 58
                     atoms of each of the seven states, with group and provenance of each position.
  10-keys.csv        cut keys (sigma, depth) recomputed by Dinic max-flow under both depth rules for
                     all 406 atoms of the seven states and for methane, ethanol and acetonitrile.
  10-provenance.csv  one row per atom position and per bond order in each state: stated or supplied.
  10-centre.csv      the reaction centre of each transition, bond by bond, named from the probe's map.
  10-checks.csv      the seven checks of each of the six transitions.
  10-moves.csv       the electron moves of each transition (the scene's `transfer`), one row per arrow,
                     its ends and the atoms it passes named from the probe's map.
  10-alternatives.csv  one row per alternative placement of each state's shared electrons and protons
                     (the scene's `shared`): Kekule structure by proton placement, so a state has W rows.
  10-distances.csv   substrate carboxylate to arginine distances per state (notes section 9).
  10-spectrum.csv    the 58 contact-spectrum modes of each state, scene and book recomputation.
  10-field.csv       the observation field of each state and the cross term of each transition.
"""

import csv
import math
from itertools import combinations
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent / "data"
SCENE = Path.home() / "Documents/bioinformatics/borgia/graphicalProcessViewer/examples/transaminase/aat-first-half.scene.json"

import json

scene = json.loads(SCENE.read_text(encoding="utf-8"))
steps = scene["steps"]
transitions = scene["transitions"]
SHORT = ["1 internal aldimine", "2 gem-diamine", "3 external aldimine", "4 quinonoid",
         "5 ketimine", "6 carbinolamine", "7 PMP + oxaloacetate"]
TSHORT = ["1→2 attack", "2→3 transimination", "3→4 Cα deprotonation", "4→5 C4′ protonation",
          "5→6 water addition", "6→7 collapse"]

# The probe's map table (aat-first-half.gpv.toml, comment above the steps).
MAPNAME = {}
for i, n in enumerate("N1 C2 C2A C3 O3 C4 C4A C5 C5A O4P P O1P O2P O3P C6".split()):
    MAPNAME[i + 1] = n
for i, n in enumerate("NZ CE CD CG CB CA".split()):
    MAPNAME[20 + i] = n + " (Lys258)"
for i, n in enumerate("N CA CB CG OD1 OD2 C O OXT".split()):
    MAPNAME[30 + i] = n + " (Asp)"
MAPNAME[50] = "O (water)"
MAPNAME.update({40: "H40 (Asp Cα H)", 42: "H42 (Asp amine H)", 51: "H51 (water)", 52: "H52 (water)"})


def group_of(m):
    if m is None:
        return "hydrogen (supplied by valence)"
    if 1 <= m <= 15:
        return "PLP cofactor"
    if 20 <= m <= 25:
        return "Lys258 side chain"
    if 30 <= m <= 38:
        return "L-aspartate"
    if m == 50:
        return "water (probe)"
    return "mapped proton"


def names(step):
    out = []
    for a in step["atoms"]:
        if a["map"] is not None:
            out.append(MAPNAME.get(a["map"], f"map {a['map']}"))
        else:
            p = step["atoms"][a["parent"]]
            out.append("H on " + MAPNAME.get(p["map"], "?").split(" (")[0] + (" (" + MAPNAME[p["map"]].split(" (")[1] if " (" in MAPNAME.get(p["map"], "") else ""))
    return out


def write(name, header, rows):
    with open(DATA / name, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(header)
        w.writerows(rows)
    print(name, len(rows))


# --------------------------------------------------------------------------------------------- site
SITE_GROUPS = {"A/ARG/386": "Arg386", "A-2/ARG/292": "Arg292* (other subunit)", "A/ASP/222": "Asp222",
               "A/TYR/225": "Tyr225", "A/LYS/258": "Lys258 backbone"}
rows = []
site = scene["context"]["site"]["atoms"]
for si, st in enumerate(steps):
    for a in site:
        res = a["res"]
        if res in SITE_GROUPS:
            g = SITE_GROUPS[res]
        elif "/HOH/" in res:
            g = "crystal water"
        elif res.startswith("A-2/"):
            g = "site, other subunit"
        else:
            g = "site, chain A"
        x, y, z = a["xyz"]
        rows.append([SHORT[si], g, a["el"], a["name"], res, round(x, 3), round(y, 3), round(z, 3), "stated (1ARS, site)"])
    nm = names(st)
    for i, a in enumerate(st["atoms"]):
        x, y, z = a["xyz"]
        prov = "stated (1ARS, placed)" if a["xyz_prov"] == "stated" else "supplied (embedding)"
        rows.append([SHORT[si], group_of(a["map"]) if a["el"] != "H" or a["map"] else "hydrogen (supplied by valence)",
                     a["el"], nm[i], a["res"] or "", round(x, 3), round(y, 3), round(z, 3), prov])
write("10-site.csv", ["state", "group", "element", "atom", "residue", "x", "y", "z", "position"], rows)

# ---------------------------------------------------------------------------- contact graph and keys


def capacity(z):
    return 2 if z <= 2 else 8  # Madelung outer s/p shell: 2 for n = 1, else 8 (notes section 4)


def contact_graph(zs, bonds, floor=1.0):
    """Items 0..n-1, medium n. bonds: (a, b, cells)."""
    n = len(zs)
    adj = [dict() for _ in range(n + 1)]
    used = [0] * n
    for a, b, c in bonds:
        adj[a][b] = adj[a].get(b, 0) + floor * c
        adj[b][a] = adj[b].get(a, 0) + floor * c
        used[a] += c
        used[b] += c
    for v in range(n):
        cv = capacity(zs[v])
        wm = floor * max(1, (cv - used[v]) // 2) if cv > 2 else floor
        adj[v][n] = wm
        adj[n][v] = wm
    return adj


def dinic(adj, s, t):
    n = len(adj)
    cap = [dict(a) for a in adj]  # each undirected edge = two opposed arcs with full weight
    flow = 0.0
    while True:
        level = [-1] * n
        level[s] = 0
        q = [s]
        for u in q:
            for v, c in cap[u].items():
                if c > 1e-9 and level[v] < 0:
                    level[v] = level[u] + 1
                    q.append(v)
        if level[t] < 0:
            break
        it = {u: list(cap[u].keys()) for u in range(n)}
        ptr = [0] * n

        def dfs(u, f):
            if u == t:
                return f
            while ptr[u] < len(it[u]):
                v = it[u][ptr[u]]
                c = cap[u][v]
                if c > 1e-9 and level[v] == level[u] + 1:
                    d = dfs(v, min(f, c))
                    if d > 0:
                        cap[u][v] -= d
                        cap[v][u] = cap[v].get(u, 0) + d
                        return d
                ptr[u] += 1
            return 0.0

        while True:
            f = dfs(s, math.inf)
            if f <= 0:
                break
            flow += f
    # minimal side: reachable from s in the residual graph
    reach = {s}
    q = [s]
    for u in q:
        for v, c in cap[u].items():
            if c > 1e-9 and v not in reach:
                reach.add(v)
                q.append(v)
    # maximal side: all vertices that cannot reach t in the residual graph
    canreach = {t}
    q = [t]
    for v in q:
        for u in range(n):
            if v in cap[u] and cap[u][v] > 1e-9 and u not in canreach:
                canreach.add(u)
                q.append(u)
    medium = t
    dmin = len([x for x in reach if x != medium])
    dmax = len([x for x in range(n) if x not in canreach and x != medium])
    return flow, dmax, dmin


rows = []
mismatch = 0
differ = 0
local = 0
total = 0
for si, st in enumerate(steps):
    zs = [a["z"] for a in st["atoms"]]
    bonds = [(b["a"], b["b"], 1 if b["arom"] else b["order"]) for b in st["bonds"]]
    adj = contact_graph(zs, bonds)
    n = len(zs)
    nm = names(st)
    for v in range(n):
        sig, dmax, dmin = dinic(adj, v, n)
        inc = sum(adj[v].values())
        ks, kd = st["atoms"][v]["key"]
        ok = abs(sig - ks) < 1e-9 and dmax == kd
        mismatch += not ok
        differ += dmax != dmin
        local += abs(sig - inc) < 1e-9
        total += 1
        rows.append([SHORT[si], nm[v], st["atoms"][v]["el"], round(inc, 6), round(sig, 6), dmax, dmin,
                     ks, kd, f"d = {dmax}", f"d = {dmin}", "same depth" if dmax == dmin else "depths differ",
                     "local (σ = incident weight)" if abs(sig - inc) < 1e-9 else "non-local (σ < incident weight)",
                     "agrees with the scene" if ok else "differs from the scene"])
print(f"AAT keys: {total} atoms, {mismatch} differ from scene, {differ} depth rules differ, {local} local")

SMALL = {
    "methane": (["C", "H", "H", "H", "H"], [(0, 1, 1), (0, 2, 1), (0, 3, 1), (0, 4, 1)]),
    "ethanol": (["C", "C", "O"] + ["H"] * 6,
                [(0, 1, 1), (1, 2, 1), (0, 3, 1), (0, 4, 1), (0, 5, 1), (1, 6, 1), (1, 7, 1), (2, 8, 1)]),
    "acetonitrile": (["C", "C", "N", "H", "H", "H"], [(0, 1, 1), (1, 2, 3), (0, 3, 1), (0, 4, 1), (0, 5, 1)]),
}
SMALLNAMES = {"methane": ["C"] + ["H"] * 4, "ethanol": ["CH3 carbon", "CH2 carbon", "O"] + ["H"] * 6,
              "acetonitrile": ["CH3 carbon", "nitrile C", "N"] + ["H"] * 3}
ZOF = {"H": 1, "C": 6, "N": 7, "O": 8}
for mol, (els, bonds) in SMALL.items():
    adj = contact_graph([ZOF[e] for e in els], bonds)
    n = len(els)
    for v in range(n):
        sig, dmax, dmin = dinic(adj, v, n)
        inc = sum(adj[v].values())
        rows.append([mol, SMALLNAMES[mol][v], els[v], round(inc, 6), round(sig, 6), dmax, dmin, "", "",
                     f"d = {dmax}", f"d = {dmin}", "same depth" if dmax == dmin else "depths differ",
                     "local (σ = incident weight)" if abs(sig - inc) < 1e-9 else "non-local (σ < incident weight)",
                     "small molecule (no scene)"])
        if els[v] != "H":
            print(mol, SMALLNAMES[mol][v], inc, sig, dmax, dmin)
write("10-keys.csv", ["molecule", "atom", "element", "incident", "sigma", "depth_maximal", "depth_minimal",
                      "scene_sigma", "scene_depth", "maximal_rule", "minimal_rule", "rules", "locality", "check"], rows)

# ------------------------------------------------------------------------------------- provenance
rows = []
for si, st in enumerate(steps):
    for a in st["atoms"]:
        rows.append([SHORT[si], "atom position", a["xyz_prov"]])
    for b in st["bonds"]:
        rows.append([SHORT[si], "bond order", b["order_prov"]])
    print(SHORT[si], st["stated"])
write("10-provenance.csv", ["state", "element of the record", "provenance"], rows)

# ---------------------------------------------------------------------------------------- centre
def short(n):
    if n.startswith("H4") or n.startswith("H5"):
        return n.split(" (")[0]
    return n.replace(" (Lys258)", "").replace(" (Asp)", "(Asp)").replace(" (water)", "(w)")


ORD = {1: "single", 2: "double", 3: "triple"}
rows = []
for ti, t in enumerate(transitions):
    src = steps[t["from"]]
    nm = names(src)
    c = t["centre"]

    def bn(a, b):
        return f"{short(nm[a])}–{short(nm[b])}"

    for a, b, o in c["formed"]:
        rows.append([TSHORT[ti], "bond formed", bn(a, b), "none", ORD[o]])
    for a, b, o in c["broken"]:
        rows.append([TSHORT[ti], "bond broken", bn(a, b), ORD[o], "none"])
    for a, b, o1, o2 in c["reordered"]:
        rows.append([TSHORT[ti], "bond reordered", bn(a, b), ORD[o1], ORD[o2]])
    for a in c["key_changed"]:
        rows.append([TSHORT[ti], "cut key changed", nm[a], "", ""])
    for a in c["label_changed"]:
        rows.append([TSHORT[ti], "radius-1 label changed", nm[a], "", ""])
write("10-centre.csv", ["transition", "event", "where", "before", "after"], rows)

# ---------------------------------------------------------------------------------------- checks
rows = []
for ti, t in enumerate(transitions):
    for c in t["checks"]:
        rows.append([TSHORT[ti], c["id"], c["status"]])
write("10-checks.csv", ["transition", "check", "status"], rows)

# ------------------------------------------------------------------- electron moves and alternatives


def aname(st, i):
    """An atom of a state by the probe's map name; an unmapped hydrogen by its parent."""
    a = st["atoms"][i]
    if a["map"] in MAPNAME:
        return MAPNAME[a["map"]]
    if a["parent"] is not None:
        return "H on " + aname(st, a["parent"])
    return f"{a['el']}{i}"


def short(st, i):
    return aname(st, i).replace(" (Lys258)", "").replace(" (Asp)", " Asp")


def sname(st, s):
    if "atom" in s:
        return f"{short(st, s['atom'])} lone pair"
    a, b = s["bond"]
    return f"{short(st, a)}–{short(st, b)}"


rows = []
for ti, t in enumerate(transitions):
    src = steps[t["from"]]
    tr = t["transfer"]
    for k, m in enumerate(tr["moves"]):
        rows.append([TSHORT[ti], k + 1, sname(src, m["from"]), sname(src, m["to"]),
                     "lone pair" if "atom" in m["from"] else "bond", "lone pair" if "atom" in m["to"] else "bond",
                     m["electrons"], " · ".join(short(src, v["atom"]) for v in m["via"])])
    print(TSHORT[ti], tr["status"], tr["electrons"], "electrons", len(tr["moves"]), "arrows",
          "degeneracy", t["degeneracy"]["value"], "items joined", len(t["items"]["joined"]), "split", len(t["items"]["split"]))
write("10-moves.csv", ["transition", "arrow", "from", "to", "from kind", "to kind", "electrons", "passes"], rows)

rows = []
for si, st in enumerate(steps):
    sh = st["shared"]
    kek = sh["kekule"]["count"]
    groups = sh["protons"]
    placements = [["as written"]]
    for g in groups:
        names = {str(st["atoms"][i]["map"]): short(st, i) for i in g["atoms"]}
        labels = []
        for pl in g["placements"]:
            labels.append("as written" if pl["stated"] else "proton on " + ", ".join(
                names[m] for m in sorted(pl["hydrogens"]) if pl["hydrogens"][m] > 0 and m in names))
        placements = [p + [lab] for p in placements for lab in labels]
    for k in range(kek):
        for p in placements:
            label = p[-1] if groups else "no shared proton declared"
            rows.append([SHORT[si], f"Kekulé structure {k + 1}", label])
    print(SHORT[si], "Kekule", kek, "proton groups", [g["count"] for g in groups], "W", sh["W"],
          "items", len(st["items"]), [it["formula"] for it in st["items"]])
    assert len(rows) == sum(s["shared"]["W"] for s in steps[: si + 1])
write("10-alternatives.csv", ["state", "Kekulé structure", "proton placement"], rows)

for tr in scene["history"]["tracks"]:
    if tr["returned"]:
        st = steps[tr["returned"][0]]
        print("returned", short(st, tr["atoms"][tr["returned"][0]]), [SHORT[r] for r in tr["returned"]],
              [tuple(k) if k else None for k in tr["keys"]])

# ------------------------------------------------------------------------------------- distances
arg = {}
for a in site:
    if a["res"] in ("A/ARG/386", "A-2/ARG/292"):
        arg.setdefault(a["res"], {})[a["name"]] = a["xyz"]
rows = []
for si, st in enumerate(steps):
    pos = {a["map"]: a["xyz"] for a in st["atoms"] if a["map"] is not None}
    for res, lab in (("A/ARG/386", "Arg386"), ("A-2/ARG/292", "Arg292*")):
        r = arg[res]
        beta = min(math.dist(pos[m], r[n]) for m in (34, 35) for n in ("NE", "NH1", "NH2"))
        alpha = min(math.dist(pos[m], r[n]) for m in (37, 38) for n in ("NE", "NH1", "NH2"))
        cgcz = math.dist(pos[33], r["CZ"])
        rows.append([SHORT[si], si + 1, f"β-carboxylate O · {lab} N", lab, "β-carboxylate", round(beta, 3)])
        rows.append([SHORT[si], si + 1, f"α-carboxylate O · {lab} N", lab, "α-carboxylate", round(alpha, 3)])
        rows.append([SHORT[si], si + 1, f"Asp CG · {lab} CZ", lab, "β carbon CG", round(cgcz, 3)])
write("10-distances.csv", ["state", "state_index", "pair", "arginine", "substrate group", "distance_A"], rows)
for r in rows[:6]:
    print(r)

# -------------------------------------------------------------------------------------- spectrum
OMEGA_REF, OMEGA_MIN = 4401.0, 218.0


def jacobi_eigenvalues(a, sweeps=64, tol=1e-12):
    n = len(a)
    a = [row[:] for row in a]
    for _ in range(sweeps):
        off = sum(a[i][j] ** 2 for i in range(n) for j in range(n) if i != j)
        if off < tol:
            break
        for p in range(n - 1):
            for q in range(p + 1, n):
                if abs(a[p][q]) < 1e-300:
                    continue
                theta = (a[q][q] - a[p][p]) / (2 * a[p][q])
                t = (1 if theta >= 0 else -1) / (abs(theta) + math.sqrt(theta * theta + 1))
                c = 1 / math.sqrt(t * t + 1)
                s = t * c
                for k in range(n):
                    akp, akq = a[k][p], a[k][q]
                    a[k][p] = c * akp - s * akq
                    a[k][q] = s * akp + c * akq
                for k in range(n):
                    apk, aqk = a[p][k], a[q][k]
                    a[p][k] = c * apk - s * aqk
                    a[q][k] = s * apk + c * aqk
    return sorted(a[i][i] for i in range(n))


rows = []
maxdiff = 0.0
for si, st in enumerate(steps):
    zs = [a["z"] for a in st["atoms"]]
    bonds = [(b["a"], b["b"], 1 if b["arom"] else b["order"]) for b in st["bonds"]]
    adj = contact_graph(zs, bonds)
    n = len(zs)
    lap = [[0.0] * n for _ in range(n)]
    for v in range(n):
        for u, w in adj[v].items():
            lap[v][v] += w
            if u != n:
                lap[v][u] -= w
    lam = jacobi_eigenvalues(lap)
    book = [math.sqrt(max(x, 0)) * OMEGA_REF / 4 for x in lam]
    sc = sorted(st["field"]["modes"])
    for k, (a, b) in enumerate(zip(sc, book)):
        maxdiff = max(maxdiff, abs(a - b))
        kind = "√2 mode: hydrogens against each other" if abs(a - math.sqrt(2) * OMEGA_REF / 4) < 1e-3 else "other mode"
        rows.append([SHORT[si], k + 1, round(a, 4), round(b, 4), kind])
print("spectrum max |scene - book|", maxdiff)
write("10-spectrum.csv", ["state", "mode", "omega_scene", "omega_book", "kind"], rows)

# ----------------------------------------------------------------------------------------- field
SIGMA0, ETA0, ETA1, C0 = 0.05, 0.1, 0.4, 8.0


def harmonic(a, b):
    r = max(a, b) / min(a, b)
    return any(abs(r - p / q) < 0.05 for p in range(1, 9) for q in range(1, p + 1))


def coords(modes):
    n = len(modes)
    tot = sum(modes)
    h = -sum((w / tot) * math.log2(w / tot) for w in modes)
    sk = min(h / math.log2(n), 1.0)
    st_ = min(max(math.log(max(modes) / min(modes)) / math.log(OMEGA_REF / OMEGA_MIN), 0.0), 1.0)
    se = sum(1 for a, b in combinations(modes, 2) if harmonic(a, b)) / (n * (n - 1) // 2)
    return sk, st_, se


def address(c, depth=18):
    rem = list(c)
    out = []
    for j in range(depth):
        d = j % 3
        s = 3 * rem[d]
        t = min(max(int(s), 0), 2)
        rem[d] = s - t
        out.append(str(t))
    return "".join(out)


def observe(modes, c, grid=256):
    sk, st_, se = c
    width = SIGMA0 * (1 - 0.5 * sk) + 1e-6
    env = ETA0 + ETA1 * st_
    amp, ph = [], []
    for g in range(grid):
        u = g / (grid - 1)
        a = sum(math.exp(-((u - om / OMEGA_REF) ** 2) / width ** 2) for om in modes)
        p = 2 * math.pi * se * u * C0 + sum(2 * math.pi * (om / OMEGA_REF) * u for om in modes)
        amp.append(a * math.exp(-((u - 0.5) ** 2) / env ** 2))
        ph.append(p)
    return amp, ph


def vis(fa, fb):
    re = im = 0.0
    for aa, pa, ab, pb in zip(fa[0], fa[1], fb[0], fb[1]):
        re += aa * ab * math.cos(pb - pa)
        im += aa * ab * math.sin(pb - pa)
    ea = sum(x * x for x in fa[0])
    eb = sum(x * x for x in fb[0])
    return math.hypot(re, im) / math.sqrt(ea * eb)


fields = []
for si, st in enumerate(steps):
    m = st["field"]["modes"]
    c = coords(m)
    print(SHORT[si], [round(x, 6) for x in c], st["field"]["coords"], address(c), st["field"]["address"])
    fields.append(observe(m, c))
rows = []
for si, f in enumerate(fields):
    top = max(f[0])
    for g, a in enumerate(f[0]):
        rows.append([SHORT[si], "amplitude of a state", round(g / 255, 5), round(a / top, 6)])
for ti, t in enumerate(transitions):
    fa, fb = fields[t["from"]], fields[t["to"]]
    v = vis(fa, fb)
    print(TSHORT[ti], "1-V book", 1 - v, "scene", t["field"]["change"])
    top = max(max(fa[0]), max(fb[0])) ** 2
    for g in range(256):
        cross = fa[0][g] * fb[0][g] * math.cos(fb[1][g] - fa[1][g])
        rows.append([TSHORT[ti], "cross term of a transition", round(g / 255, 5), round(cross / top, 6)])
write("10-field.csv", ["series", "kind", "u", "value"], rows)

rows = []
for ti, t in enumerate(transitions):
    fa, fb = fields[t["from"]], fields[t["to"]]
    v = vis(fa, fb)
    rows.append([TSHORT[ti], round(1 - v, 9), t["field"]["change"], t["field"]["resolution_residual"], t["field"]["display_residual"]])
for r in rows:
    print(r)

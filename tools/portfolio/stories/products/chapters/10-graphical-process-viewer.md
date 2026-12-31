+++
title = "graphicalProcessViewer"
tagline = "Assembles a molecular process and checks each step for conservation."
division = "research"
label = "Molecular processes"
field = "Molecular processes"
family = "chemistry"
card = "Assembles a molecular process from a description of its states, marks every atom, bond and position as stated or supplied, and checks each step for conservation."
dek = "No single file states a catalytic cycle. graphicalProcessViewer builds one from a probe that names the states and the evidence, individuates every atom by a cut invariant against a medium, reads each step's reaction centre twice, and draws the result in its crystal site. Its example is the first half-reaction of aspartate aminotransferase."
download = { glob = "graphical-process-viewer/graphical-process-viewer-*-windows-x64-setup.exe", platform = "Windows 10 and 11, 64-bit" }
describes = { version = "0.1.0", build = "68898d8a8e26" }
+++

A catalytic cycle is a sequence of states, and every kind of record that chemistry keeps describes at most one of them. A crystal structure states the positions of one state. A spectrum, a list of chemical shifts or a density map observes one state. A kinetic trace observes a transition. A simplified molecular-input line-entry system (SMILES) or InChI string states the constitution of one state and nothing about where its atoms are. The textbook figure of a mechanism, seven structures joined by curly arrows, is therefore a composite. Some of it is read from records, more of it is supplied by the person who drew it, and none of it is marked as one or the other.

graphicalProcessViewer, written in early December 2026 inside the borgia repository, builds such a figure as data. It takes a *probe*, a description of the process naming its states and the evidence files that bear on them, and assembles the process from it. Whatever no record states is supplied by a named convention, and the output says so element by element. For every atom, bond, bond order, position and pairing of atoms across states, the scene the tool writes carries one tag, stated or supplied or absent. Between adjacent states it reads the reaction centre twice, once from the bonds and once from invariants that do not depend on the bonds being paired correctly, and it runs seven conservation checks. It also says where the electrons went, what else each state could have been, and which molecules joined or parted.[^readme]

The design rests on three commitments, each taken from a theory paper in the same repository.[^notes1]

| Commitment | Source | Where it shows |
|---|---|---|
| A translation either states a feature or says why it cannot | Masamune, a verdict-carrying converter for structure representations | verdicts on every record |
| Atoms are individuated by a cut invariant against a medium, refined to a stable partition | the cut-invariant paper on canonical atom ranking | cut keys, classes, labels |
| A state can be observed as a field, and states are compared pairwise by visibility | Meibutsu; the categorical compound database | the field of each state |

The worked example is the first half-reaction of aspartate aminotransferase (Enzyme Commission (EC) 2.6.1.1) from *Escherichia coli*. The enzyme's pyridoxal 5′-phosphate, bound as a Schiff base to Lys258, takes the amino group of L-aspartate and becomes pyridoxamine 5′-phosphate, releasing oxaloacetate. Seven states, six transitions, one crystal structure, Protein Data Bank (PDB) entry [1ARS](https://www.rcsb.org/structure/1ARS) at 1.8 Å.[^okamoto] This page follows that example through every stage of the pipeline and recomputes, independently and with the standard library alone, every invariant the tool reports.

```image
{"src": "media/10-viewer-site.jpg", "alt": "The graphicalProcessViewer window: the internal aldimine of PLP and Lys258 with L-aspartate, drawn as balls and sticks inside the Cα trace and site atoms of 1ARS, with a legend on the left, the state's panels on the right, the timeline of seven states and the field strip below.", "caption": "The viewer on the first state, the internal aldimine, in its site in 1ARS. Grey balls are positions read from the crystal; outlined ones are supplied. Purple bonds change order between the state's Kekulé structures. The cyan halos mark the two sites the Schiff-base proton can occupy. The panel on the right lists the state's three items and the ions each would be caught as."}
```

## The pipeline

```
probe (.gpv.toml)
  → readers: one record and one verdict per evidence file and per state
  → contact graph per state
  → cut keys → refinement → classes, labels
  → pairing of adjacent states → reaction centre → checks
  → placements (stated positions) → embedding in the crystal site
  → field per state → comparison per transition
  → scene (gpv-scene/1 JSON) → viewer
```

The process logic is Python throughout. Four computations carry the cost and pass through one interface, `Kernel`: cut keys, the contact spectrum, the embedding and isosurfaces. The Python implementation of that interface is the specification. A Rust engine implements the same four and is tested against it to the bit.[^notes12]

One ordering decision runs through everything. Contact graphs, cut keys and refinement are computed before any atom has a position, so the invariants never depend on geometry. Positions are a picture laid over the invariants and are never an input to them.

## The probe

A probe is a TOML file. Its `[process]` table names the process, its references, a *floor* that scales every contact weight (default 1.0) and a *depth rule* (maximal or minimal, explained below). Each `[[evidence]]` table names a file, the reader to use, and the features the file must state. Every evidence file is read once, gets a verdict of its own and is recorded in the scene with its SHA-256, whether or not a step uses it.

Each `[[step]]` states one state of the process from exactly one source: a SMILES string, an InChI string, or a selection from an evidence record. It lists the features the source is required to state, by default `element`, `connectivity` and `cellcount`. It may also carry `[[step.place]]` tables that transfer stated positions from a structure record onto the state's atoms. The transfer is either by an explicit map from atom-map numbers to atom names or by an element-preserving subgraph embedding. The embedding's number of solutions is reported, so that an ambiguous match is visible. Each `[[transition]]` names the two states it joins and the checks it is allowed to break. A `[context]` table names a structure whose residues near the placed atoms form the *site*: drawn, and used as obstacles by the embedding.[^notes2]

In the example every state is a Kekulé SMILES with atom maps, and the choice is deliberate. Kekulé form states every bond order; bracket atoms state every charge and hydrogen count; `@` and `@@` state the one stereocentre, at the substrate's Cα. The maps state which atom of one state is which atom of the next. The probe's `require` list then holds the author to all of it: a state that failed to state any of `element, connectivity, cellcount, charge, hcount, stereo, atommap` would be refused, not drawn. The first state reads:

```
[NH+:1]1=[C:2]([CH3:3])[C:4]([O-:5])=[C:6]([CH:7]=[NH+:20][CH2:21][CH2:22][CH2:23][CH2:24][CH3:25])
[C:8]([CH2:9][O:10][P:11](=[O:12])([O-:13])[O-:14])=[CH:15]1.
[NH:30]([H:42])[C@@:31]([H:40])([CH2:32][C:33](=[O:34])[O-:35])[C:36](=[O:37])[O-:38].
[O:50]([H:51])[H:52]
```

Maps 1 to 15 are the cofactor (`N1`, `C2`, `C2A`, `C3`, `O3`, `C4`, `C4A`, `C5`, `C5A`, `O4P`, `P`, `O1P`, `O2P`, `O3P`, `C6`). Maps 20 to 25 are the Lys258 side chain from `NZ` to Cα, the Cα capped as a methyl. Maps 30 to 38 are the aspartate (`N`, `CA`, `CB`, `CG`, `OD1`, `OD2`, `C`, `O`, `OXT`), and 50 is one water oxygen. The four protons that move during the half-reaction carry maps of their own: 42, the aspartate's amine hydrogen; 40, its Cα hydrogen; 51 and 52, the water's. Every state has net charge −3: phosphate 2−, phenolate 1−, two carboxylates 1− each, pyridinium 1+, and whichever amine or imine nitrogen is protonated.[^probe]

## Verdicts and provenance

The tool's vocabulary of features is closed at 17 names, among them element, connectivity, cellcount (the order of every bond), charge, hcount, stereo, coords3d, atommap, density and spectrum. Each of its 15 readers declares a *capability*: the features its format can state at all. An mmCIF file states bond orders only from a `_chem_comp_bond` block in the same file, which most model files lack. A PDB file states connectivity only through `CONECT` records and never bond orders. InChI has no bond orders, so asking an InChI string for cellcount is unsupported before the string is parsed.

The verdict on a record is decided in a fixed clause order:

1. **unsupported**: a requested feature lies outside the reader's capability. Decided from the declaration alone; the file is never opened.
2. **empty**: no bytes, or parsed content with no atoms, values or points.
3. **malformed**: the parser raised, with a position and a detail.
4. **underdetermined**: a requested feature admits several readings in this record, such as SMILES double-bond stereo.
5. **incomplete**: a requested feature lies within the capability but this record does not state it.
6. **translated**: the record, with the list of features it states.

The order is a decision with consequences. A request that the format can never satisfy is reported as such even when the file is also broken. A request that a broken file might have satisfied is reported as malformed rather than incomplete. The notes call this the Masamune capability theorem in operational form: for an honest declaration and a non-empty record, the verdict is translated or incomplete exactly when the request lies inside the capability.[^notes3] A refused state stays in the scene, with its verdict and no atoms, and any transition touching it is marked not evaluated.

Every element of the result carries one provenance tag, and tags compose by maximum under the order

$$
\text{stated} < \text{supplied} < \text{absent},
$$

so a value computed from a supplied value is never reported as stated. The empty composition is *stated*: nothing was supplied. The scene reports, per state, the fraction of atoms, bonds, bond orders and positions that are stated.

```chart
{"caption": "Provenance of every atom position and every bond order in the seven states, one row each, read from the scene. Click **atom position** in the right-hand bars: in the internal aldimine 21 of 58 positions are stated, carried from 1ARS; in every other state only the capped Lys258 Cα is, and the rest are supplied by the restraint embedding. Click **bond order**: just over half the orders are stated. The supplied ones are the bonds to bracket hydrogens, which SMILES writes without a bond symbol and so makes single by convention. The heavy-atom orders are all stated.",
 "spec": {"version": "spectacular/v0", "data": {"url": "10-provenance.csv"},
  "fields": {"state": {"type": "nominal", "domain": ["1 internal aldimine", "2 gem-diamine", "3 external aldimine", "4 quinonoid", "5 ketimine", "6 carbinolamine", "7 PMP + oxaloacetate"]},
             "element of the record": {"type": "nominal", "domain": ["atom position", "bond order"]},
             "provenance": {"type": "nominal", "domain": ["stated", "supplied"], "palette": {"stated": "#2b6cb0", "supplied": "#e08a2c"}}},
  "layout": {"columns": 3},
  "views": [
   {"id": "s", "type": "bars", "title": "Provenance by state", "field": "state", "color": "provenance", "height": 300, "span": 2},
   {"id": "k", "type": "bars", "title": "Element of the record", "field": "element of the record", "color": "provenance", "height": 300}]}}
```

| State | Atoms | Bonds | Bond orders | Positions |
|---|---|---|---|---|
| internal aldimine | 1.0 | 1.0 | 0.536 | 0.362 |
| gem-diamine, carbinolamine | 1.0 | 1.0 | 0.509 | 0.017 |
| the other four | 1.0 | 1.0 | 0.536 | 0.017 |

Averaged over the seven states, 6.7 % of positions are stated. The figure most often drawn of this mechanism is, by this account, more than nine-tenths supplied.

## The contact graph

Each state becomes a *contact graph*: a finite set of items (the atoms) and one distinguished vertex, the *medium* $M$, joined to every item, with strictly positive edge weights. The weights are separation costs, not distances. They add along a cut, and their positivity means that no two items can be separated at no cost.[^notes4] The translation is identical to the one in the reference code of the cut-invariant paper, so that the tool's numbers can be compared with the published ones:

$$
w(u,v) = f\cdot c_{uv},
\qquad
w(v,M) =
\begin{cases}
f\cdot\max\!\bigl(1,\ \lfloor (C_v - \mathrm{used}_v)/2\rfloor\bigr) & C_v > 2,\\
f & \text{otherwise.}
\end{cases}
$$

Here $f$ is the floor, $c_{uv}$ the number of *cells* a bond commits (its order; an aromatic bond commits one), and $\mathrm{used}_v$ the cells committed by all of $v$'s bonds. Finally, $C_v$ is the capacity of $v$'s valence shell from Madelung filling: 2 for the first period, 8 otherwise, with d and f occupancy not treated. The medium weight therefore counts unshared electron pairs, with a floor of one.

| Atom | Bonds (cells) | Used | $C$ | Medium weight | Incident weight |
|---|---|---|---|---|---|
| methane C | 4 × C–H (1) | 4 | 8 | 2 | 6 |
| any H | 1 | 1 | 2 | 1 | 2 |
| ethanol O | C–O, O–H | 2 | 8 | 3 | 5 |
| carbonyl O | C=O (2) | 2 | 8 | 3 | 5 |
| carboxylate O⁻ | C–O (1) | 1 | 8 | 3 | 4 |
| benzene C | 2 aromatic, C–H | 3 | 8 | 2 | 5 |
| ammonium N⁺ | 4 single | 4 | 8 | 2 | 6 |

Charge does not enter the weights directly. It enters through the bonds and hydrogen counts it implies: an O⁻ has one bond, so three unshared pairs. Two consequences follow. An aromatic bond weighs 1, while a Kekulé structure of the same ring gives weights alternating between 2 and 1. The result is a different graph with different keys, which is why the example's states are written in Kekulé form and require `cellcount` rather than `delocalisation`. And the medium is a structural slot. No result depends on what it physically is; it is what makes "the cost of separating $v$" well posed, since a single vertex has no minimum cut without a second terminal.

## Cut keys

For an item $v$, the *separation cost* is the cheapest cut with $v$ on one side and the medium on the other,

$$
\sigma(v) = \min\{\, w(\partial S) : v\in S,\ M\notin S \,\},
$$

and a minimiser $S^\ast$ gives the *burial depth* $d(v) = |S^\ast\cap I|$, the number of items that come away with $v$. The pair $(\sigma(v), d(v))$ is the *cut key*. The cut-invariant paper proves the key invariant under weighted isomorphism, and that $\sigma>0$ and $d\ge1$, since the edge $v$–$M$ lies in every admissible cut.[^cutpaper]

By the max-flow min-cut theorem of Ford and Fulkerson, $\sigma(v)$ equals the maximum flow from $v$ to $M$. The prototype computes it by Dinic's algorithm. A breadth-first search from $v$ over arcs with residual capacity above $10^{-9}$ assigns levels; if $M$ is unreachable the flow is maximal. Otherwise blocking flow is pushed along strictly level-increasing arcs, and the round repeats. Each undirected edge becomes two opposed arcs with the full weight. One flow per atom: an aminotransferase state needs 58.

### Which minimiser

Minimisers of an $s$–$t$ cut form a lattice under inclusion, with a unique smallest and a unique largest member, both read off the final residual graph (Picard and Queyranne, 1980). The *minimal* side is the set of vertices still reachable from $v$ through residual arcs. The *maximal* side is the set of all vertices that cannot reach $M$ through residual arcs. Both are invariants, so either gives a valid key, and they differ whenever a neighbour can join the side at zero net cost. Methane's carbon is the smallest case: isolating C costs $4\times1$ (bonds) $+\,2$ (medium) $=6$, and taking C with its four hydrogens costs $4\times1$ (H–M) $+\,2$ (C–M) $=6$. The minimal side is $\{\mathrm{C}\}$, $d=1$; the maximal side is the whole molecule, $d=5$.

```aside A discrepancy between a paper's text and its numbers
The cut-invariant paper's Definition 2 chooses the inclusion-minimal minimiser, and its proposition on the well-definedness of depth takes the minimum of $|S\cap I|$ over minimisers, which is the same thing. Its reference code called `networkx.minimum_cut`, whose source side is the complement of the vertices that can still reach the sink: the maximal side. The published numbers (methane C, $d=5$) came from that code. graphicalProcessViewer implements both rules and defaults to maximal, so that its test of the invariants reproduces the published values. Its notes recommend that one of the two change: either Definition 2 is restated as the inclusion-maximal minimiser, or the paper's tables are recomputed under the minimal rule. Under the minimal rule every heavy atom of every small molecule tested has $d=1$, so the published discrimination comes from the maximal rule.[^depth]
```

The size of the difference is measurable on the example. Of 406 atom keys across the seven states, 100 have a different depth under the two rules. For ethanol's two carbons and its oxygen the maximal keys are (6, 4), (6, 3) and (5, 2), the minimal keys (6, 1), (6, 1) and (5, 1). Under the maximal rule, $d$ counts the hydrogens and other zero-cost neighbours that come along.

### σ is local here, and need not be

Since $S=\{v\}$ is always admissible, $\sigma(v)$ is at most the incident weight of $v$. In all seven aminotransferase states, and in every small molecule the tool's tests use, $\sigma$ equals the incident weight for every atom. No cut is cheaper than isolating the atom, so $\sigma$ is a sum of local quantities. It need not be. Adding a neighbour $u$ to the side changes the cut weight by

$$
\Delta = \deg_w(u) - 2\,w(u,v),
$$

which is negative when $u$ is bound to $v$ by a heavy bond and has few other contacts. Acetonitrile shows it. The nitrile carbon has incident weight $1+3+2 = 6$, but its cheapest cut takes the nitrogen with it: C–C (1) + C–M (2) + N–M (2) = 5. Its minimal side already has two items. Triple bonds, and in general terminal atoms joined by a bond heavier than half their incident weight, are where $\sigma$ stops being local. The aminotransferase states contain none.[^local]

```chart
{"caption": "The book's recomputation of every cut key, by its own Dinic max-flow over contact graphs rebuilt from the scene's atoms and bonds (406 atoms in seven states), and of three small molecules. All 406 keys agree with the scene's. The matrix crosses the depth under the **maximal** rule with the depth under the **minimal** rule: click a cell off the diagonal to see which atoms the two rules disagree on (100 of 406, mostly carbons carrying hydrogens and nitrogens carrying protons). In the scatter of separation cost against incident weight every point lies on the diagonal except one: click **non-local** in the locality bars to find acetonitrile's nitrile carbon, σ = 5 against an incident weight of 6.",
 "spec": {"version": "spectacular/v0", "data": {"url": "10-keys.csv"},
  "fields": {"molecule": {"type": "nominal", "domain": ["1 internal aldimine", "2 gem-diamine", "3 external aldimine", "4 quinonoid", "5 ketimine", "6 carbinolamine", "7 PMP + oxaloacetate", "methane", "ethanol", "acetonitrile"]},
             "maximal_rule": {"type": "nominal", "title": "depth, maximal rule", "domain": ["d = 1", "d = 2", "d = 3", "d = 4", "d = 5"]},
             "minimal_rule": {"type": "nominal", "title": "depth, minimal rule", "domain": ["d = 1", "d = 2"]},
             "incident": {"type": "quantitative", "title": "incident weight"}, "sigma": {"type": "quantitative", "title": "separation cost σ"},
             "element": {"type": "nominal"},
             "locality": {"type": "nominal", "domain": ["local (σ = incident weight)", "non-local (σ < incident weight)"]},
             "check": {"type": "nominal", "domain": ["agrees with the scene", "differs from the scene", "small molecule (no scene)"]}},
  "layout": {"columns": 3},
  "views": [
   {"id": "m", "type": "matrix", "title": "Depth under the two rules", "x": "maximal_rule", "y": "minimal_rule", "span": 2},
   {"id": "sc", "type": "scatter", "title": "σ against incident weight", "x": "incident", "y": "sigma", "color": "locality", "pointSize": 6, "height": 240},
   {"id": "mol", "type": "bars", "title": "Molecule", "field": "molecule", "height": 260},
   {"id": "el", "type": "bars", "title": "Element", "field": "element", "height": 260},
   {"id": "loc", "type": "bars", "title": "Locality and agreement", "field": "check", "color": "locality", "height": 260}]}}
```

## Refinement and classes

A key alone separates few atoms. The cut-invariant paper's Definition 4 refines it, seeded with the key and run over heavy atoms only:

$$
\lambda_0(v) = \bigl(\operatorname{round}(10^6\sigma(v)),\ d(v)\bigr),
\qquad
\lambda_r(v) = \Bigl(\lambda_{r-1}(v),\ \bigl\{\!\bigl\{\lambda_{r-1}(u) : u \in N_{\text{heavy}}(v)\bigr\}\!\bigr\}\Bigr).
$$

After each round, labels are compressed to ranks by sorting the distinct tuples. Because $\sigma$ in micro-units is an exact integer, sorting gives identical class numbers in every implementation. The iteration stops when the number of classes does not grow, after at most $|I|$ rounds. Every round is an invariant, by induction from the invariance of the key; and atoms in one automorphism orbit stay in one class, so the stable partition is bounded by the orbit partition. It is not a canonical ranking: colour refinement cannot separate all non-isomorphic graphs (Cai, Fürer and Immerman, 1992; Arvind and colleagues, 2015).[^refine]

| Molecule | Heavy atoms | Classes per round | Stable classes |
|---|---|---|---|
| methane | 1 | 1 → 1 | 1 |
| ethanol | 3 | 3 → 3 | 3 |
| acetone | 4 | 3 → 3 | 3 (the two methyls are one orbit) |
| benzene | 6 | 1 → 1 | 1 |
| pyridoxal-like ring | 12 | 5 → 12 → 12 | 12 |
| aminotransferase states | 31 | three rounds | 30 (27 in the quinonoid) |

The pyridoxal-like ring shows refinement working: the key alone gives five classes, and one round of neighbourhood information separates all twelve atoms. In the aminotransferase states, 30 classes among 31 heavy atoms leave one pair together: the phosphate oxygens `O2P` and `O3P`, equivalent in the graph and in reality.

The quinonoid's 27 classes are instructive. In that state Lys258 is a free H₃N⁺–CH₂–CH₂–CH₂–CH₂–CH₃ chain, its Cα capped as a methyl. Under the contact weights an ammonium nitrogen with four single bonds and a methyl carbon with four single bonds both receive medium weight 2. They have the same incident weight, the same key, (6, 4) under the maximal rule, and the same neighbourhood. The chain is symmetric end to end, `NZ` pairing with `CA`, `CE` with `CB` and `CD` with `CG`, and the refinement is right to merge them. They lie in one orbit of the *weighted contact graph*, which carries no element identity. Anything that must tell an ammonium from a methyl, the pairing and the element check among them, holds the element fixed separately. Whether the theory should put element identity into the seed, $\lambda_0 = (Z, \sigma, d)$, is listed in the notes as a decision for the cut-invariant paper.

## Pairing and the reaction centre

For adjacent states $a\to b$ the tool pairs atoms in five stages.[^pairing] Stated pairs come first: map numbers present in both states, with a map naming different elements in the two states an error that marks the transition not evaluated. Unmapped heavy atoms then pair when element and refinement label agree, at radius 2, then 1, then 0, then by element alone, with ties broken by atom order and counted (`map:cut-label-correspondence`). Unmapped hydrogens of two paired heavy atoms pair in order (`map:hydrogen-follows-parent`). Hydrogens left over on one side pair with leftovers on the other, ordered by their parents' map numbers, so that a moving proton is one atom in both states (`map:proton-transfer-pairing`). Anything still unpaired leaves or enters. In the example every transition has 35 stated pairs and 23 supplied, all by hydrogen-follows-parent, with no ties and nothing leaving or entering. Because the moving protons carry maps, the proton-transfer convention is never needed here.

The reaction centre is then read twice. *From the bonds*, which depends on the pairing: bonds of $a$ whose paired atoms are unbonded in $b$ are broken, and bonds of $b$ whose atoms were unbonded in $a$ are formed. Bonds present in both with a different order are reordered. *From the invariants*, which depends only on the two contact graphs: paired atoms whose cut key changed, and paired atoms whose radius-1 label changed. The second reading is an independent witness of the first. A transition in which bonds change but no key or label changes would be suspect, and so would the opposite.

```chart
{"caption": "The reaction centre of each transition, one row per event, named from the probe's map table (H40 is the aspartate's Cα proton, H42 its amine proton, H51 and H52 the water's). Click a transition in the bars to list its events. Click **bond reordered** in the matrix: the Cα deprotonation reorders six bonds at once, the whole N1…C4A–N=CA system turning quinoid, and the C4′ protonation flips four of them back. Click **cut key changed**: the keys move only at the ends of the delocalised system (N1, CA) and at the atoms that gain or lose a partner, never in the middle of the ring.",
 "spec": {"version": "spectacular/v0", "data": {"url": "10-centre.csv"},
  "fields": {"transition": {"type": "nominal", "domain": ["1→2 attack", "2→3 transimination", "3→4 Cα deprotonation", "4→5 C4′ protonation", "5→6 water addition", "6→7 collapse"]},
             "event": {"type": "nominal", "domain": ["bond formed", "bond broken", "bond reordered", "cut key changed", "radius-1 label changed"],
                       "palette": {"bond formed": "#2f855a", "bond broken": "#c53030", "bond reordered": "#d69e2e", "cut key changed": "#2b6cb0", "radius-1 label changed": "#a0aec0"}},
             "where": {"type": "nominal", "title": "bond or atom"}, "before": {"type": "nominal"}, "after": {"type": "nominal"}},
  "layout": {"columns": 3},
  "views": [
   {"id": "m", "type": "matrix", "title": "Events by transition", "x": "event", "y": "transition", "span": 2},
   {"id": "t", "type": "bars", "title": "Transition", "field": "transition", "color": "event", "height": 260},
   {"id": "w", "type": "bars", "title": "Bond or atom", "field": "where", "color": "event", "height": 420, "span": 3}]}}
```

| Step | Formed | Broken | Reordered | Key changed |
|---|---|---|---|---|
| 1→2 attack | C4A–N(Asp) | | C4A–NZ 2→1 | NZ, N(Asp) |
| 2→3 transimination | NZ–H42 | C4A–NZ; N(Asp)–H42 | C4A–N(Asp) 1→2 | NZ, N(Asp) |
| 3→4 Cα deprotonation | NZ–H40 | CA–H40 | N1–C2, C2–C3, C3–C4, C4–C4A, C4A–N, N–CA | N1, CA(Asp), NZ |
| 4→5 C4′ protonation | C4A–H40 | NZ–H40 | N1–C2, C2–C3, C3–C4, C4–C4A | N1, C4A, NZ |
| 5→6 water addition | N(Asp)–H51; CA(Asp)–O(w) | O(w)–H51 | N–CA 2→1 | N(Asp), O(w) |
| 6→7 collapse | N(Asp)–H52 | N–CA(Asp); O(w)–H52 | CA–O(w) 1→2 | N(Asp), O(w) |

The path of proton H40 is the 1,3-prototropic shift, the chemical centre of transamination: Lys258 takes it from the substrate's Cα in step 3→4 and gives it to C4′ in step 4→5. Radius-1 labels change on 7 to 13 atoms per step, the bond-reading centre plus its first shell. Under the contact weights a double bond weighs 2 and a single bond 1. A delocalised change is therefore visible as six reorders and as key changes at the ends of the system, not in its middle.

```aside A modelling choice in the probe
In step 6→7 the water's second proton moves directly from oxygen to the substrate nitrogen. In the enzyme these proton transfers during hydrolysis are mediated, with Lys258 the usual candidate. The probe compresses them into the collapse of the carbinolamine, which is acceptable as a net step but is not a claim about the proton's path.[^chem]
```

## Seven checks

Each transition is checked in a fixed order.[^checks]

| Check | Conserved when | Statuses |
|---|---|---|
| elements | identical formula, hydrogens included | conserved / broken / allowed |
| charge | identical net formal charge | conserved / broken / allowed |
| sigma | $\lvert\Sigma_b-\Sigma_a\rvert<10^{-6}$ | conserved / broken / allowed |
| mapping | nothing leaves or enters | complete / partial |
| stereo | every stated stereocentre is retained | conserved / broken / allowed |
| hydrogens | no hydrogen leaves or enters | conserved / broken / allowed |
| cells | the electron moves below account for every change, and no atom needs electrons it does not own | conserved / broken / allowed |

A broken check that the transition's `allow` list names is reported as *allowed*; it is never dropped. Stereo is classified per centre as retained, inverted (from the permutation parity of the mapped neighbour order against the target's written order, combined with `@` or `@@`), lost, neighbours-changed or created.

```chart
{"caption": "The 42 checks of the six transitions, read from the scene. Click **allowed** in the status bars: the one check that did not hold is stereo in the Cα deprotonation, where the quinonoid's Cα is trigonal and the written handedness has nothing to refer to; the probe allows it. Nothing is broken. Stereo is conserved from 4→5 on with an empty list of centres, because no later state carries a stereocentre at that atom.",
 "spec": {"version": "spectacular/v0", "data": {"url": "10-checks.csv"},
  "fields": {"transition": {"type": "nominal", "domain": ["1→2 attack", "2→3 transimination", "3→4 Cα deprotonation", "4→5 C4′ protonation", "5→6 water addition", "6→7 collapse"]},
             "check": {"type": "nominal", "domain": ["elements", "charge", "sigma", "mapping", "stereo", "hydrogens", "cells"]},
             "status": {"type": "nominal", "domain": ["conserved", "complete", "allowed", "broken"], "palette": {"conserved": "#2f855a", "complete": "#68a37f", "allowed": "#d69e2e", "broken": "#c53030"}}},
  "layout": {"columns": 3},
  "views": [
   {"id": "m", "type": "matrix", "title": "Check by transition", "x": "check", "y": "transition", "span": 2},
   {"id": "s", "type": "bars", "title": "Status", "field": "status", "height": 200}]}}
```

The result: 42 checks, 35 conserved, 6 complete, 1 allowed, 0 broken. The Σ check deserves a remark, because the notes are explicit that it tests less than it seems to. $\Sigma$ is the sum of $\sigma$ over all items. Since every $\sigma$ equals its incident weight in these states,

$$
\Sigma = \sum_v \deg_w(v) = 2\sum_{\text{bonds}} c_{uv} + \sum_v w(v,M),
$$

and bond cells and unshared pairs are both conserved when elements, charge and valence bookkeeping are. $\Sigma = 224$ in every state therefore follows from the element and charge checks plus correct valences. It confirms that each state's SMILES is a valid valence structure; it does not test the mechanism. In a molecule with non-local cuts, such as acetonitrile, $\Sigma$ would carry more.

## Electrons, alternatives and items

The checks say that something is conserved. Four further readings, added in version 0.1.0, say where it went, what else a state could have been, how many equivalent ways a step had, and which molecules joined or parted. Each is computed from the bonds and charges the probe states, and each is labelled by the convention it uses.[^additions]

### Where the electrons go

Every atom owns the electrons of its valence shell that are not in its bonds or lost to its charge, and every bond holds two electrons per contact cell:

$$
n_v = o_v - q_v - \sum_{b \ni v} c_b, \qquad n_b = 2\,c_b ,
$$

where $o_v$ is the occupancy of the atom's valence shell, $q_v$ its formal charge and $c_b$ the cells of bond $b$. Between two paired states the change at every site, atom or bond, is therefore known. What is not known is the route. The tool finds it as a minimum-cost flow on the graph whose vertices are the atoms and bonds of either state, joined where an atom belongs to a bond. Sites that lose electrons are sources, sites that gain them are sinks, and every unit costs one per step. The flow is split into paths of two electrons, and each path is one curly arrow.[^transfer]

The result for the transaminase is the textbook mechanism, which the tool was not given. All six transitions are conserved: 34 electrons move in 17 arrows. The Cα deprotonation moves ten electrons in five arrows. The lone pair of Lys258's side-chain nitrogen (NZ) takes the Cα proton H40. The Cα–H pair becomes the second bond of N=Cα, and the pairs shift along the Schiff-base carbon (C4A), C4 and C3 onto N1, which ends with a lone pair. The pyridine ring is the electron sink of the pyridoxal 5′-phosphate (PLP) mechanism, and here it appears as the route the cheapest flow takes. The C4′ protonation runs the same route back in four arrows.

```image
{"src": "media/10-viewer-moves.jpg", "alt": "The viewer at the start of the Cα deprotonation, with cyan curved arrows along the bonds of the cofactor, yellow rings on atoms whose cut key changes and orange bonds whose order changes.", "caption": "The Cα deprotonation as the viewer draws it, 5% of the way from the external aldimine to the quinonoid. Each cyan arrow is one move of two electrons from the scene's `transfer`. Orange bonds change order, and yellow rings mark atoms whose cut key changes."}
```

```chart
{"caption": "The 17 electron moves of the six transitions, one row per arrow, read from the scene and named from the probe's map table. Click **3→4 Cα deprotonation** in the bars: five arrows, a chain from the lone pair of Lys258 NZ round the ring to a lone pair on N1. Click **lone pair** in the matrix's rows: a lone pair starts the attack, the deprotonation and the C4′ protonation, and no other step. The list of atoms each arrow passes is in the last bars; click **C4A** to see the three arrows that run through it.",
 "spec": {"version": "spectacular/v0", "data": {"url": "10-moves.csv"},
  "fields": {"transition": {"type": "nominal", "domain": ["1→2 attack", "2→3 transimination", "3→4 Cα deprotonation", "4→5 C4′ protonation", "5→6 water addition", "6→7 collapse"]},
             "arrow": {"type": "nominal"}, "from": {"type": "nominal"}, "to": {"type": "nominal"},
             "from kind": {"type": "nominal", "domain": ["lone pair", "bond"]}, "to kind": {"type": "nominal", "domain": ["lone pair", "bond"]},
             "electrons": {"type": "nominal"}, "passes": {"type": "nominal", "title": "atoms passed"}},
  "layout": {"columns": 3},
  "views": [
   {"id": "t", "type": "bars", "title": "Arrows per transition", "field": "transition", "color": "from kind", "height": 240, "span": 2},
   {"id": "m", "type": "matrix", "title": "From → to", "x": "to kind", "y": "from kind"},
   {"id": "f", "type": "bars", "title": "Where an arrow starts", "field": "from", "height": 360},
   {"id": "e", "type": "bars", "title": "Where it ends", "field": "to", "height": 360},
   {"id": "p", "type": "bars", "title": "Atoms it passes", "field": "passes", "height": 360}]}}
```

Equal-cost flows can exist, and the tool reports one decomposition of one of them. The `cells` check fails if the electron counts differ, if a move is left unrouted, or if an atom would need electrons it does not own. It reports *partial* when atoms leave or enter or a bond is written aromatic, since an aromatic bond states no cells.

### What else a state could have been

A structure drawn with alternating double bonds is one of several equally valid drawings. The tool counts them at fixed charge: the Kekulé structures of a state are the perfect matchings of its atoms that carry exactly one double bond. The pyridine ring of PLP has two in every state except the quinonoid, where the ring is quinoid and its double bonds admit one arrangement only.[^shared]

Some protons are shared in the same way. Here the probe declares one, with a `[[step.share]]` entry. In the two aldimines the Schiff-base proton can sit on the imine nitrogen, as written, or on O3′. The two placements are the ketoenamine and enolimine tautomers of PLP Schiff bases. A placement moves up to the declared number of protons between the declared sites. It is kept only when no site is left with a negative hydrogen count and each accepting site has a lone pair to bond the proton with. Each aldimine has two placements.

The state's count $W$ is the product of its Kekulé count and the counts of its proton groups, and $\ln W$ is reported beside it. The groups are counted as independent of each other (`shared:independent-groups`), and the groups are declared, not found.

```chart
{"caption": "The alternatives of each state, one row per combination of a Kekulé structure and a proton placement, so a state's bar is as tall as its W. Click **1 internal aldimine**: two Kekulé structures times two placements of the Schiff-base proton, W = 4. Click **4 quinonoid**: one structure and no shared proton, W = 1. Click **proton on O3** in the placement bars to find the enolimine forms, which only the two aldimines have.",
 "spec": {"version": "spectacular/v0", "data": {"url": "10-alternatives.csv"},
  "fields": {"state": {"type": "nominal", "domain": ["1 internal aldimine", "2 gem-diamine", "3 external aldimine", "4 quinonoid", "5 ketimine", "6 carbinolamine", "7 PMP + oxaloacetate"]},
             "Kekulé structure": {"type": "nominal", "domain": ["Kekulé structure 1", "Kekulé structure 2"]},
             "proton placement": {"type": "nominal"}},
  "layout": {"columns": 3},
  "views": [
   {"id": "s", "type": "bars", "title": "Alternatives per state (W)", "field": "state", "color": "proton placement", "height": 260, "span": 2},
   {"id": "m", "type": "matrix", "title": "Kekulé structure by placement", "x": "proton placement", "y": "Kekulé structure"},
   {"id": "p", "type": "bars", "title": "Proton placement", "field": "proton placement", "height": 200, "span": 3}]}}
```

### Equivalent ways to take a step

A step that removes one of three equivalent protons can happen three ways. The tool counts them by colour refinement over all the atoms of the source state, hydrogens and bond orders included. It then counts the distinct sets of atoms equivalent to the reaction centre. The count is the reaction-path degeneracy, the statistical factor of transition-state theory. Colour refinement can merge atoms that no symmetry exchanges, and stereo is ignored, so the count is an upper bound.[^symmetry]

| Transition | Degeneracy | Equivalent atoms |
|---|---|---|
| 1→2 attack | 1 | |
| 2→3 transimination | 2 | H42 and the other proton on the aspartate nitrogen |
| 3→4 Cα deprotonation | 1 | |
| 4→5 C4′ protonation | 3 | the three protons on Lys258 NZ |
| 5→6 water addition | 2 | the water's two protons, H51 and H52 |
| 6→7 collapse | 1 | |

The C4′ protonation shows what the count is for. The probe writes H40 going back to C4′, the same proton Lys258 took from Cα. The degeneracy says the states cannot tell: in the quinonoid NZ carries three equivalent protons, and any of them would make the same ketimine.

### Items and the ions they are caught as

An *item* is a connected component of a state, one molecule or ion. The states have 3, 2, 3, 3, 3, 2 and 3 items, and each transition records which items joined and which split. The attack joins the cofactor and the aspartate. The transimination splits Lys258 off again. The water's addition joins it, and the collapse releases oxaloacetate.[^items]

A mass spectrometer reads an item only through the ion it is caught as, so each item carries its ions. The tool makes the item neutral by protons (`ions:neutral-by-protons`), takes the monoisotopic mass from the most abundant isotope of each element, and gives each adduct's $m/z = (M - z\,m_e)/\lvert z\rvert$ with its isotope envelope. The last state's items are pyridoxamine 5′-phosphate, neutral monoisotopic mass 248.056208, and oxaloacetate, 132.005873. The command `gpv ions` does the same for any structure.

```image
{"src": "media/10-viewer-items.jpg", "alt": "The viewer on the geminal diamine with a translucent blue hull around the joined cofactor–lysine–aspartate item and a small hull around the water.", "caption": "Items in the geminal diamine. The cofactor, Lys258 and the aspartate form one item, inside the large hull, and the water is the second. The panel lists each item's formula, charge, neutral mass and adduct m/z."}
```

### A key's history

Each atom that keeps its map number can be followed through the process, and its cut key read in every state. The tool marks a key that returns to an earlier value after a different one. Three keys return here. N1's key is (6, 2) in every state but the quinonoid, where it is (5, 2), and it returns at the ketimine as the ring becomes pyridinium again. Lys258 NZ's key returns at the ketimine too, once NZ has given back its proton. The aspartate nitrogen's key returns at the carbinolamine.

```image
{"src": "media/10-viewer-history.jpg", "alt": "The viewer on the ketimine with magenta rings around two nitrogen atoms, N1 of the cofactor and NZ of Lys258.", "caption": "The ketimine, with history on: the magenta rings mark the two atoms whose cut key has returned to an earlier value, N1 of the pyridine ring and NZ of Lys258."}
```

## Geometry

All placements of a probe come from one frame, here 1ARS. The asymmetric unit of 1ARS is one subunit, while aspartate aminotransferase is a homodimer whose active site is formed at the interface: Arg292* comes from the other subunit. The probe asks the mmCIF reader for biological assembly 1. The reader reads the assembly generator and operator tables, expands operator expressions such as `(1,2)`, `(1-3)` and products like `(1,2)(5-6)`, and applies them. A copy under the identity keeps its chain name; a copy under any other operator is named `<chain>-<operators>`, here `A-2` (`mmcif:assembly-operators`).[^geometry]

The site is every residue with an atom within 10 Å of a stated process atom, except residues the probe itself placed. In the example it holds 746 atoms from both chains, among them Arg386, Arg292*, Asp222 (which holds the pyridine N1 protonated) and Tyr225, and 28 crystal waters. Water is drawn but is not an obstacle (`context:crystal-water-is-displaced`), since a bound substrate displaces it. The other 718 site atoms are obstacles.

The embedding starts from the *anchor*: the state with the most stated positions, the internal aldimine with 21. It then walks the transitions outward by breadth-first search, each next state starting from its neighbour's positions for paired atoms, so that the process moves continuously. Stated positions are pinned. Supplied positions minimise the summed squared violation of a set of restraints (`geometry:distance-restraint-embedding`):

| Term | Target | $k$ |
|---|---|---|
| bond | $(r_i+r_j)\,f$; Cordero covalent radii; $f$ = 1, 0.87, 0.78 for orders 1–3, 0.91 aromatic | 1.0 |
| angle | 180° at an atom with a triple or two double bonds; 120° with one double or aromatic bond; 90° at five or more neighbours; else 109.47° | 0.4 |
| planarity | trigonal centres and the substituents of double bonds | 0.3 |
| parity | the stated `@`/`@@` as the sign of a signed volume | 0.3 |
| non-bonded floor | atoms beyond 1–3: at least $\max(1.8,\ 1.6(r_i+r_j))$ Å | 0.5 |
| site floor | to each obstacle: at least $\max(b,\ 1.6(r_i+r_j))$ Å, $b$ = 2.6, or 2.0 if either atom is H | 0.5 |

The start is the carried position where an atom is paired, and otherwise classical multidimensional scaling of graph path distances, mirrored if the mirror image realises more stated parities. The descent takes 400 steps of size 0.02, moving no atom more than 0.25 Å per step. The method is distance geometry in the sense of Crippen and Havel, reduced to what the contact graph states: no force field, no electrostatics, no solvent, no hydrogen bonds.

Two engineering details matter for the result. Testing every supplied atom against every obstacle at every step made the prototype's build take 2 min 15 s. The obstacles are now hashed into cubic cells whose edge is the largest possible floor, so an atom can violate a floor only with obstacles in its own cell and the 26 around it. Because the 27 cells are visited in index order, violations accumulate in the same order as in the all-pairs loop and the result is bit-identical; the build fell to about 20 s. And in the first state the substrate and the water are bonded to nothing placed. Started from scaling alone, they would land wherever the scaling frame put them, often inside the protein. Each such free component instead starts at the nearest open position (`geometry:free-component-at-nearest-open-position`). The position is found by walking out from the centroid of the placed atoms, from 2 to 30 Å in 0.5 Å steps, along 64 fixed directions on a Fibonacci sphere.

| State | Pinned | Violation (Å², summed squares) | Stereo realised |
|---|---|---|---|
| internal aldimine | 21 | 3.303 | yes |
| gem-diamine | 1 | 1.052 | yes |
| external aldimine | 1 | 1.146 | yes |
| quinonoid | 1 | 1.066 | no centre |
| ketimine | 1 | 0.771 | no centre |
| carbinolamine | 1 | 0.770 | no centre |
| PMP + oxaloacetate | 1 | 0.629 | no centre |

The internal aldimine carries the largest residual because 21 of its atoms are held at crystal positions while the restraints ask for ideal lengths and angles. Its residual measures the distance between 1ARS's refined geometry and the convention's ideal, plus the crowding of the free substrate.

```chart
{"caption": "The active site of 1ARS as built (assembly 1: chain A and its partner A-2) with the 58 atoms of each state, from the scene's coordinates in Å. Click one **state** first, since all seven are stacked otherwise; then drag to orbit. Click **L-aspartate** in the group bars and step through the states to watch the substrate's supplied pose move as its bonds change. Click **Arg386** and **Arg292\\*** together to see where the substrate's carboxylates sit against the two arginines. Click **stated (1ARS, placed)** to see the 21 cofactor and lysine atoms carried from the crystal in the first state.",
 "spec": {"version": "spectacular/v0", "data": {"url": "10-site.csv"},
  "fields": {"x": {"type": "quantitative", "title": "x (Å)"}, "y": {"type": "quantitative", "title": "y (Å)"}, "z": {"type": "quantitative", "title": "z (Å)"},
             "state": {"type": "nominal", "domain": ["1 internal aldimine", "2 gem-diamine", "3 external aldimine", "4 quinonoid", "5 ketimine", "6 carbinolamine", "7 PMP + oxaloacetate"]},
             "group": {"type": "nominal", "domain": ["PLP cofactor", "Lys258 side chain", "L-aspartate", "water (probe)", "mapped proton", "hydrogen (supplied by valence)", "Arg386", "Arg292* (other subunit)", "Asp222", "Tyr225", "crystal water", "site, chain A", "site, other subunit"],
                       "palette": {"PLP cofactor": "#d69e2e", "Lys258 side chain": "#2b6cb0", "L-aspartate": "#c53030", "water (probe)": "#0bc5ea", "mapped proton": "#805ad5", "hydrogen (supplied by valence)": "#cbd5e0", "Arg386": "#2f855a", "Arg292* (other subunit)": "#9ae6b4", "Asp222": "#dd6b20", "Tyr225": "#8b5e3c", "crystal water": "#bee3f8", "site, chain A": "#a0aec0", "site, other subunit": "#718096"}},
             "element": {"type": "nominal"}, "atom": {"type": "nominal"}, "residue": {"type": "nominal"},
             "position": {"type": "nominal", "domain": ["stated (1ARS, placed)", "supplied (embedding)", "stated (1ARS, site)"]}},
  "layout": {"columns": 3},
  "views": [
   {"id": "v", "type": "scatter3d", "title": "Site and process atoms", "x": "x", "y": "y", "z": "z", "color": "group", "pointSize": 3, "height": 480, "span": 2},
   {"id": "st", "type": "bars", "title": "State", "field": "state", "height": 220},
   {"id": "g", "type": "bars", "title": "Group", "field": "group", "height": 320},
   {"id": "p", "type": "bars", "title": "Position", "field": "position", "height": 160},
   {"id": "el", "type": "bars", "title": "Element", "field": "element", "height": 160}]}}
```

### The substrate is not docked

In liganded structures of the enzyme the substrate's α-carboxylate binds Arg386 and its distal, β-carboxylate binds Arg292* (Kirsch and colleagues, 1984). The embedding knows floors, not salt bridges or hydrogen bonds, so the supplied pose need not reproduce this. It does not, and the tool's own documentation says so in its list of gaps.[^gaps]

```chart
{"caption": "Distances from the substrate to the two arginines in each state, recomputed by the book from the scene's coordinates (closest carboxylate oxygen to any of NE, NH1, NH2; and the β carbon CG to the guanidinium carbon CZ). Click **Arg386**: the β-carboxylate sits 3.1 to 3.4 Å from it, where the α-carboxylate belongs. Click **Arg292\\***: the β-carboxylate is about 11 Å away, through all seven states. The pose comes from the open-position search in the first state and is carried forward; it reports where there was room, not where aspartate binds.",
 "spec": {"version": "spectacular/v0", "data": {"url": "10-distances.csv"},
  "fields": {"state_index": {"type": "quantitative", "title": "state"}, "distance_A": {"type": "quantitative", "title": "distance (Å)"},
             "pair": {"type": "nominal"}, "arginine": {"type": "nominal", "domain": ["Arg386", "Arg292*"]},
             "substrate group": {"type": "nominal", "domain": ["α-carboxylate", "β-carboxylate", "β carbon CG"]},
             "state": {"type": "nominal", "domain": ["1 internal aldimine", "2 gem-diamine", "3 external aldimine", "4 quinonoid", "5 ketimine", "6 carbinolamine", "7 PMP + oxaloacetate"]}},
  "layout": {"columns": 3},
  "views": [
   {"id": "d", "type": "scatter", "title": "Distance by state", "x": "state_index", "y": "distance_A", "color": "pair", "pointSize": 7, "height": 320, "span": 2},
   {"id": "a", "type": "bars", "title": "Arginine", "field": "arginine", "height": 140},
   {"id": "g", "type": "bars", "title": "Substrate group", "field": "substrate group", "height": 160}]}}
```

| State | β-COO⁻ O · Arg386 N | β-COO⁻ O · Arg292* N | CG · Arg386 CZ | CG · Arg292* CZ | α-COO⁻ O · Arg386 N |
|---|---|---|---|---|---|
| internal aldimine | 3.37 | 11.09 | 4.55 | 12.70 | 5.48 |
| gem-diamine | 3.37 | 11.05 | 4.58 | 12.66 | 5.39 |
| external aldimine | 3.26 | 10.99 | 4.45 | 12.67 | 5.40 |
| quinonoid | 3.14 | 11.07 | 4.24 | 12.79 | 5.42 |
| ketimine | 3.07 | 11.09 | 4.14 | 12.84 | 5.19 |
| carbinolamine | 3.23 | 11.12 | 4.52 | 12.74 | 4.94 |
| PMP + oxaloacetate | 3.20 | 11.13 | 4.41 | 12.75 | 5.00 |

The book's recomputation agrees with the notes' table to the second decimal in every cell. A stated pose would need one of two kinds of evidence. One is a liganded structure of the enzyme with a bound substrate analogue, placed with `[[step.place]]`. The other is contact restraints from the literature in a `[[step.restrain]]` table naming atom pairs, target distances and their reference. The second is designed and not implemented. The first needs multi-structure registration, which the tool does not have: one frame per process.

## The observation field

When a step names a measured vibrational spectrum, its peaks are the state's modes. Otherwise, as for every state here, the convention `field:contact-spectrum` supplies them. Let $L$ be the Laplacian of the contact graph *grounded* at the medium, with the medium's row and column deleted. Its diagonal entry $L_{vv}$ is the full incident weight of $v$ including its medium edge, and $L_{vu} = -w(u,v)$ for item neighbours. Every item touches the medium, so $L$ is strictly diagonally dominant and positive definite, and every eigenvalue $\lambda_i>0$. The modes are

$$
\omega_i = \sqrt{\lambda_i}\cdot\frac{4401}{4}\ \mathrm{cm^{-1}},
$$

four contact units being mapped onto 4401 cm⁻¹, the H₂ stretch and the highest fundamental in the reference database. Physically these are the normal modes of the contact graph as a network of springs anchored to the medium, with spring constants equal to the weights and unit masses. The notes are plain that they are a property of the graph and not a predicted infrared or Raman spectrum. Eigenvalues come from cyclic Jacobi rotations, at most 64 sweeps with an off-diagonal tolerance of $10^{-12}$: slow for large matrices, but deterministic and free of library differences.[^field]

The example's states have 58 modes between about 1,225 and 3,356 cm⁻¹, and twelve of them sit exactly at $\sqrt{2}\times4401/4 = 1555.99$ cm⁻¹ in the internal aldimine. The notes explain the twelve. A heavy atom carrying $k$ hydrogens has $k-1$ modes in which only those hydrogens move, against each other, with the parent still, and each has eigenvalue 2, a hydrogen's own grounded degree. `C2A`, the capped Lys Cα, four lysine CH₂ groups, `C5A`, the aspartate's `CB`, its N and the water give $2+2+4+1+1+1+1 = 12$.

```chart
{"caption": "The 58 contact-spectrum modes of each state. The book recomputed them by its own Jacobi diagonalisation of the grounded Laplacian; the largest difference from the scene's values is 5 × 10⁻⁷ cm⁻¹, the scene's six-decimal rounding. Click **√2 mode** in the kind bars: the stack at 1555.99 cm⁻¹ is the hydrogens moving against each other on a still parent, and its height changes from state to state as protons move between nitrogens and carbons. Brush the histogram's upper end to find which states reach highest.",
 "spec": {"version": "spectacular/v0", "data": {"url": "10-spectrum.csv"},
  "fields": {"omega_scene": {"type": "quantitative", "title": "mode (cm⁻¹)"}, "omega_book": {"type": "quantitative", "title": "mode, book (cm⁻¹)"},
             "state": {"type": "nominal", "domain": ["1 internal aldimine", "2 gem-diamine", "3 external aldimine", "4 quinonoid", "5 ketimine", "6 carbinolamine", "7 PMP + oxaloacetate"]},
             "kind": {"type": "nominal", "domain": ["√2 mode: hydrogens against each other", "other mode"]}},
  "layout": {"columns": 3},
  "views": [
   {"id": "s", "type": "strip", "title": "Modes by state", "x": "omega_scene", "y": "state", "color": "kind", "pointSize": 4, "span": 2},
   {"id": "k", "type": "bars", "title": "Kind", "field": "kind", "height": 160},
   {"id": "h", "type": "histogram", "title": "All modes", "field": "omega_scene", "bins": 60, "span": 3, "height": 200}]}}
```

### Coordinates and the address

From the categorical compound database come three coordinates of a spectrum in the unit cube:

$$
S_k = \frac{-\sum_i p_i\log_2 p_i}{\log_2 n},\quad p_i=\frac{\omega_i}{\sum_j\omega_j};
\qquad
S_t = \frac{\ln(\omega_{\max}/\omega_{\min})}{\ln(4401/218)};
\qquad
S_e = \frac{\#\{\text{pairs with } \lvert\omega_a/\omega_b - p/q\rvert < 0.05\}}{\binom n2},
$$

with $1\le q\le p\le 8$ and 218 cm⁻¹ the lowest CCl₄ mode. Here $S_k$ is the normalised Shannon entropy of the modes, $S_t$ their log span against the reference database's, $S_e$ the harmonic fraction of their pairs. The *address* refines the axes cyclically, $S_k, S_t, S_e, S_k, \dots$, each digit the third of the current interval in which the coordinate falls, to 18 trits, six per axis.

| State | $S_k$ | $S_t$ | $S_e$ | Address |
|---|---|---|---|---|
| internal aldimine | 0.987429 | 0.333701 | 0.782214 | `212201200100201200` |
| gem-diamine | 0.987527 | 0.333123 | 0.761645 | `202220222121222220` |
| external aldimine | 0.987428 | 0.334210 | 0.786449 | `212201200100202200` |
| quinonoid | 0.987439 | 0.333699 | 0.786449 | `212201200100202200` |
| ketimine | 0.987429 | 0.333668 | 0.785239 | `212201200100201202` |
| carbinolamine | 0.987520 | 0.333522 | 0.776770 | `212200202102202202` |
| PMP + oxaloacetate | 0.987434 | 0.333502 | 0.789474 | `212201200100202202` |

The book's recomputation reproduces all seven addresses exactly. Two features of the table are findings, not defects. The coordinate $S_t$ sits on a cell boundary: $1/3$ separates the first third from the second. The gem-diamine's $S_t = 0.333123$ lies just below it and the others just above. Its second trit is therefore 0 where the others have 1, and every later $S_t$ trit differs too. A change of $6\times10^{-4}$ in one coordinate moves a state to another branch of the address tree. Prefix sharing is a screen, as Meibutsu says, not a metric, and this is a concrete case of its discontinuity. And the external aldimine and the quinonoid share an address although their keys, classes (30 against 27) and energies differ. The 18 trits resolve each axis to $3^{-6}\approx0.0014$, and all three of their coordinates differ by less.

### The field and its comparison

Meibutsu's observation field puts one lobe per mode on a grid $u\in[0,1]$ of $G=256$ points:

$$
a(u) = \Bigl[\sum_i e^{-(u-\omega_i/4401)^2/\sigma^2}\Bigr]\, e^{-(u-\frac12)^2/\eta^2},
\qquad
\varphi(u) = 2\pi S_e c_0 u + 2\pi\sum_i \frac{\omega_i}{4401}\,u,
$$

with $\sigma = \sigma_0(1-\tfrac12 S_k)+10^{-6}$, $\eta = \eta_0+\eta_1 S_t$, and $\sigma_0=0.05$, $\eta_0=0.1$, $\eta_1=0.4$, $c_0=8$. The width comes from $S_k$, the envelope from $S_t$, the phase from the modes and $S_e$. With energy $E=\sum a^2$, two states are compared by their *visibility*,

$$
V(A,B) = \frac{\bigl\lvert \sum_u a_A a_B\, e^{i(\varphi_B-\varphi_A)} \bigr\rvert}{\sqrt{E_A E_B}},
$$

which is exactly 1 for a field compared with itself and at most 1 otherwise, with equality only for proportional fields (Cauchy–Schwarz). The cross term $a_Aa_B\cos(\varphi_B-\varphi_A)$ is the real part of the numerator: where the phases drift apart it averages toward zero. Comparison is pairwise only. Meibutsu measured that a superposition of many fields recovers only the sum of pairwise cross terms, not the members.

```chart
{"caption": "The observation field of each state (amplitude, normalised to its maximum) and the cross term of each transition, a_A a_B cos(φ_B − φ_A), normalised to the larger peak squared; recomputed by the book from the scene's modes with the stated formulas. Click **cross term of a transition**, then the transimination in the series bars: its cross term oscillates furthest from the product of the amplitudes, and its 1 − V is the largest, 9.73 × 10⁻³. Click the C4′ protonation: the smallest change, 1.44 × 10⁻³. The book's visibilities agree with the scene's to within 10⁻⁹.",
 "spec": {"version": "spectacular/v0", "data": {"url": "10-field.csv"},
  "fields": {"u": {"type": "quantitative", "title": "u (ω / 4401 cm⁻¹)"}, "value": {"type": "quantitative", "title": "normalised value"},
             "kind": {"type": "nominal", "domain": ["amplitude of a state", "cross term of a transition"]},
             "series": {"type": "nominal", "domain": ["1 internal aldimine", "2 gem-diamine", "3 external aldimine", "4 quinonoid", "5 ketimine", "6 carbinolamine", "7 PMP + oxaloacetate", "1→2 attack", "2→3 transimination", "3→4 Cα deprotonation", "4→5 C4′ protonation", "5→6 water addition", "6→7 collapse"]}},
  "layout": {"columns": 3},
  "views": [
   {"id": "f", "type": "scatter", "title": "Field and cross terms", "x": "u", "y": "value", "color": "series", "pointSize": 2, "height": 340, "span": 2},
   {"id": "k", "type": "bars", "title": "Kind", "field": "kind", "height": 120},
   {"id": "s", "type": "bars", "title": "Series", "field": "series", "height": 340}]}}
```

For each transition the tool reports the visibility, the change $1-V$ and a resolution residual $\lvert V_{256}-V_{64}\rvert$ comparing the grid with a coarse one of 64 points. It also reports a display residual $\lvert V - V_{8\text{-bit}}\rvert$ for the field as an 8-bit display texture would hold it.

| Transition | $1-V$ | Resolution residual | Display residual |
|---|---|---|---|
| 1→2 attack | 6.52 × 10⁻³ | 2.3 × 10⁻⁸ | 8.0 × 10⁻⁵ |
| 2→3 transimination | 9.73 × 10⁻³ | 3.7 × 10⁻⁸ | 8.5 × 10⁻⁵ |
| 3→4 Cα deprotonation | 2.68 × 10⁻³ | 9.5 × 10⁻⁸ | 3.0 × 10⁻⁵ |
| 4→5 C4′ protonation | 1.44 × 10⁻³ | 2.7 × 10⁻⁷ | 3.6 × 10⁻⁵ |
| 5→6 water addition | 1.89 × 10⁻³ | 5.4 × 10⁻⁸ | 3.4 × 10⁻⁵ |
| 6→7 collapse | 6.29 × 10⁻³ | 2.3 × 10⁻⁸ | 5.2 × 10⁻⁵ |

The display residual is 40 to 120 times smaller than the change it would display, so an 8-bit texture keeps the ordering of the steps. The field ranks the steps. The three in which a heavy atom changes partner (attack, transimination, collapse) change it most, from 6 to 10 × 10⁻³. The two proton moves and the water addition change it least, from 1 to 3 × 10⁻³. Its dynamic range on one enzyme's states is small: $S_k\approx0.9875$ and $S_t\approx0.3335$ in every state. The notes name the remedy: a measured spectrum per state, which `[[step]] spectrum = [...]` would attach in place of the convention.

## Three implementations and a fourth

Bit-equality between Python and Rust is possible only because the prototype is written as plain loops in a fixed order, so that every floating-point operation has a defined sequence. The Rust port reproduces that order and three CPython semantics the prototype relies on. The first is `sum()` of floats, which since CPython 3.12 uses Neumaier's compensated summation. The second is `round(x, n)`, which returns the double nearest the correctly rounded decimal, ties to even. The third is `math.dist`, which is more accurate than $\sqrt{\sum d^2}$. On the transaminase probe both kernels give the same scene key for key, except for the field naming the engine. Cut keys, classes and labels are compared exactly; spectra, embeddings and isosurfaces agree to 0.0 on the build machine and are tested at $10^{-9}$, since sine and cosine come from the platform's maths library. The Rust build takes 2.0 s against the prototype's 21.1 s, most of it the shared Python process logic.[^parity]

The explainer page carries a third implementation, in JavaScript, that recomputes everything from the scene's atoms and bonds and compares. It finds 0 differences in 406 + 74 cut keys (the small molecules under both sides and both rules), 0 in classes, and 14 of 14 addresses identical. Mode frequencies agree within $5\times10^{-7}$, coordinates within $5\times10^{-10}$, and visibilities and both residuals with a maximum difference of 0.

The figures on this page are a fourth, written for the book in plain Python with no dependency, from the formulas in the notes and the scene's atoms and bonds alone. It has its own contact graphs, its own Dinic with both minimiser sides, its own Jacobi diagonalisation and its own field. It agrees with the scene on all 406 cut keys and on 100 of 406 as the count of depths that differ between the rules. It agrees on 406 of 406 as the count of local separation costs. It also agrees on the modes to $5\times10^{-7}$ cm⁻¹, on all seven addresses and on the six visibilities to $10^{-9}$.[^book] A result that four implementations in three languages reach is a property of the stated algorithm, not of one program.

## The chemistry, state by state

| # | State | What the SMILES states |
|---|---|---|
| 1 | internal aldimine + L-Asp | C4A=NZ⁺(H), the protonated Schiff base with Lys258; the aspartate's amine neutral, Cα `@@` |
| 2 | geminal diamine | the aspartate N adds to C4A, which is bonded to both NZ (now neutral) and N(Asp)⁺(H); C4A=NZ becomes single |
| 3 | external aldimine | C4A–NZ breaks; Lys258 leaves as a neutral amine carrying H42, the former Asp N–H; C4A=N⁺(H)(Asp) |
| 4 | quinonoid | Lys258 takes H40 from the Asp Cα and becomes NZH₃⁺; the ring turns quinoid, N1 a neutral N–H; Cα trigonal, its stereocentre lost (allowed) |
| 5 | ketimine | Lys258 gives H40 to C4A; the ring returns to pyridinium; N=Cα is now the imine |
| 6 | carbinolamine | the water's O adds to Cα, its H51 to the imine N |
| 7 | PMP + oxaloacetate | N–Cα breaks; the water's H52 moves to N, giving C4A–NH₃⁺ (pyridoxamine phosphate); Cα=O (oxaloacetate) |

The mechanism is the textbook one for pyridoxal-phosphate transaminases (Kirsch and colleagues, 1984; Toney, 2005). What is new is the form in which it is held: seven states whose every bond and charge is stated, and whose correspondence is stated by maps. Their transitions are checked for conservation, and their drawing in the crystal site carries, atom by atom, the record that placed it or the convention that supplied it.

## What it has been tested against

- **Published invariants.** The test of the invariants reproduces the cut-invariant paper's printed keys under the maximal depth rule, including methane's $d=5$.
- **Parity.** Rust against Python on the full example, key for key; numerical quantities at $10^{-9}$.
- **The explainer's recompute.** A JavaScript port reproduces every key, class, address and visibility from the scene alone.
- **The book's recompute.** A dependency-free port reproduces the keys, modes, addresses and visibilities, and the carboxylate–arginine distances in the notes' table.
- **The repository's suite.** 80 test functions over readers, geometry, invariants, parity, the process, electron moves, alternatives and ions, the scene schema, the CLI, the documentation and the loopback server.[^tests]
- **The scene schema.** Each scene validates against a JSON Schema (2020-12), and the example scene is validated in the test suite.

What has not been tested is as important. No measured spectrum, chemical shift list or density map has been attached to any state of a real process. The structure 1ARS has no deposited map at PDBe, whose Electron Density Server returned 404, so the density path has been exercised on synthetic maps only. No second enzyme has been built.

## Limits

The tool's own list of gaps is specific, and the notes rank the findings by their consequence for the theory.[^findings]

- **Depth rule.** The cut-invariant paper's text and its numbers disagree. The tool sides with the numbers, and one of the two must change.
- **σ is local in every molecule tested except one.** Under the current weights a key's discrimination in ordinary organic molecules comes from the depth under the maximal rule and from refinement, not from $\sigma$. The condition under which $\sigma$ is non-local, a neighbour $u$ with $\deg_w(u) < 2w(u,v)$, belongs in the paper.
- **The contact graph is element-blind.** An ammonium nitrogen and a methyl carbon with the same bonds get the same weights, key and class. Classes and labels alone cannot be read as chemical equivalence.
- **Σ conservation follows from valence bookkeeping** when $\sigma$ is local. It is a consistency check on the probe, not evidence about the mechanism.
- **The address is discontinuous** at cell boundaries, and two distinct states share one.
- **The contact spectrum is narrow.** It ranks the steps but its dynamic range on one enzyme's states is small.
- **The substrate is not docked.** The supplied pose is the reverse of the known arginine assignment.
- **Geometry is restraint embedding.** No energy minimum, no force field, no electrostatics, no solvent. Interpolation between states in the viewer is a display convention, labelled as such, and not a reaction path.
- **One frame per process.** Placements from several structures are not registered onto each other.
- **Alternatives are counted narrowly.** Kekulé structures are counted at fixed charge, so resonance forms that move a charge are not; proton groups are declared in the probe and counted as independent.
- **One route per transition.** The electron moves are one decomposition of one minimum-cost flow, not a claim that the mechanism takes that route; degeneracy is an upper bound that ignores stereo.
- **Readers.** Double-bond stereo is underdetermined; molfile wedges are not read as stereo; InChI gives no bond orders; mass-spectrometry formats, nuclear magnetic resonance (NMR) time-domain data, quantum-chemistry outputs and trajectories are not read at all.

## Current state

**Built.** The pipeline from probe to scene: 15 readers with declared capabilities and the six-clause verdict; provenance on every element; contact graphs, cut keys under both depth rules, refinement and labels. Pairing with its four conventions; the reaction centre read from bonds and from invariants; the seven checks; biological assemblies from mmCIF. Electron moves as a minimum-cost flow; Kekulé structures and shared protons counted as W; reaction-path degeneracy; items with their ions and isotope envelopes; and the history of each atom's key. The restraint embedding with obstacles, a spatial hash and the open-position start; marching-tetrahedra isosurfaces; the contact spectrum, coordinates, address, field and comparison. The Rust engine with bindings to Python and WebAssembly, bit-identical to the prototype on the example. A viewer in TypeScript with three.js, served on the loopback interface with a token, with panels, a timeline, a field strip that recomputes each field, and re-verification of every cut key through the WebAssembly build. The viewer draws the electron moves as arrows, the shared sites, the bonds that change between Kekulé structures, a hull around each item and the keys that return. A command-line tool (`gpv formats`, `read`, `keys`, `ions`, `check`, `scene`, `view`). A Windows installer. The work is recorded in five commits of 3 and 4 December 2026 and the additions of 13 December.

**Partial.** Measured spectra, shifts and density can be attached to a step, but the example attaches none and the viewer does not yet draw attached spectra or shifts.

**Proposed.** Literature restraints for a stated substrate pose (`[[step.restrain]]`); multi-structure registration; a decision, for the theory, on the depth rule and on element identity in the refinement seed.

The theory it implements is public in the [borgia](https://github.com/fullscreen-triangle/borgia) and [honjo-masamune](https://github.com/fullscreen-triangle/honjo-masamune) repositories; the sibling page on [Borgia's ladders](09-borgia-ladders.html) follows the same commitment to stated and supplied values into chromatography and compound identity. The source of the tool itself is private.

graphicalProcessViewer 0.1.0 is offered as a Windows installer at the top of this page. It installs for the current user, without administrator rights, and carries its own Python 3.13 and the Rust engine, so it downloads nothing. The Start menu opens the transaminase example in the browser, served on the loopback interface, and a terminal in which `gpv` builds any probe. Feedback on where it breaks is welcome; the author can be contacted through the portfolio.[^installer]

[^readme]: graphicalProcessViewer, `README.md`; `docs/architecture.md`.
[^notes1]: graphicalProcessViewer, `docs/explainer/notes.md` §1, "The problem and the shape of the answer"; the theory papers are listed in §17.
[^okamoto]: Okamoto, A., Higuchi, T., Hirotsu, K., Kuramitsu, S. and Kagamiyama, H. (1994) X-ray crystallographic study of pyridoxal 5′-phosphate-type aspartate aminotransferases from *Escherichia coli* in open and closed form. *J. Biochem.* 116, 95–107; PDB 1ARS.
[^notes12]: `docs/explainer/notes.md` §1 and §12; the interface is `src/graphical_process_viewer/graphical_process_viewer_interface.py:20`; the Rust crate is `crates/gpv-core`.
[^notes2]: `docs/explainer/notes.md` §2, "The probe"; parser in `process/probe.py`; matching in `process/match.py:90`; the site in `Builder._site`, `build.py:609`.
[^probe]: `examples/transaminase/aat-first-half.gpv.toml` (map table and the seven SMILES); `docs/explainer/notes.md` §14.
[^notes3]: `docs/explainer/notes.md` §3; the verdict is decided in `readers/base.py:102`; provenance composition in `core/provenance.py:29`; the generated table of readers is `docs/formats.md`.
[^notes4]: `docs/explainer/notes.md` §4; the translation is `core/graph.py:60`, capacities `core/elements.py:76`.
[^cutpaper]: *A cut invariant for canonical atom ranking: separation cost, burial depth, and refinement to the automorphism partition*, in the honjo-masamune repository (`docs/cannonical-ranking-algorithm/`); `docs/explainer/notes.md` §5. Dinic's algorithm is at `core/graph.py:93`; the two sides at `graph.py:169` and `graph.py:181`. Ford, L. R. and Fulkerson, D. R. (1956) *Can. J. Math.* 8, 399–404; Dinic, E. A. (1970) *Soviet Math. Dokl.* 11, 1277–1280; Picard, J.-C. and Queyranne, M. (1980) *Math. Program. Study* 13, 8–16.
[^depth]: `docs/explainer/notes.md` §5, "The discrepancy with the paper", and §15, finding 1; `GAPS.md`, "Invariants".
[^local]: `docs/explainer/notes.md` §5, "σ is local in every molecule here".
[^refine]: `core/refine.py:42` and `:63`; `docs/explainer/notes.md` §6. Cai, J.-Y., Fürer, M. and Immerman, N. (1992) *Combinatorica* 12, 389–410; Arvind, V., Köbler, J., Rattan, G. and Verbitsky, O. (2015) *Fundamentals of Computation Theory 2015*, Lecture Notes in Computer Science 9210, 339–350.
[^pairing]: `process/mapping.py:81`; reaction centre `process/checks.py:92`; `docs/explainer/notes.md` §7. The bond events on this page are read from the scene's `transitions[].centre` and named by the book from the probe's map table.
[^chem]: `docs/explainer/notes.md` §14, last paragraph.
[^checks]: `process/checks.py:135`, stereo classification `checks.py:64`; `docs/explainer/notes.md` §8.
[^geometry]: `docs/explainer/notes.md` §9; assembly in `readers/cif.py:327`; layout `build.py:376`; embedding `geometry.py:428`; spatial hash `geometry.py:156`; open position `geometry.py:402` and the Fibonacci directions `geometry.py:371`. Cordero, B. and colleagues (2008) Covalent radii revisited, *Dalton Trans.*, 2832–2838.
[^gaps]: `GAPS.md`, "Geometry"; `docs/explainer/notes.md` §9, "The substrate is not docked". Kirsch, J. F. and colleagues (1984) Mechanism of action of aspartate aminotransferase proposed on the basis of its spatial structure, *J. Mol. Biol.* 174, 497–525.
[^field]: `src/graphical_process_viewer/field.py` (constants and `contact_spectrum`, `coordinates`, `address`, `observe`, `visibility`, `quantise`, `compare`); Jacobi rotations in `core/linalg.py:16`; `docs/explainer/notes.md` §10.
[^parity]: `crates/gpv-core/src/py.rs`; `tests/test_parity.py`; `docs/explainer/notes.md` §12. Neumaier, A. (1974) *Z. Angew. Math. Mech.* 54, 39–51.
[^book]: The book's port is `stories/products/scripts/10-gpv.py`; it reads only `examples/transaminase/aat-first-half.scene.json`, the scene the explainer page also serves.
[^tests]: `tests/` (`test_readers.py`, `test_geometry.py`, `test_invariants.py`, `test_parity.py`, `test_process.py`, `test_scene.py`, `test_cli.py`, `test_docs.py`, `test_serve.py`); the schema is `schema/scene.schema.json`.
[^findings]: `docs/explainer/notes.md` §15, findings 1 to 7; `GAPS.md`.
[^additions]: graphicalProcessViewer commit 2e1b554 (13 December 2026); `docs/scene.md`, "A state" and "A transition"; `GAPS.md`, "Alternatives, transfers, symmetry, ions". The tables on this page are read from the scene's `transfer`, `shared`, `degeneracy`, `items` and `history` by `stories/products/scripts/10-gpv.py`.
[^transfer]: `src/graphical_process_viewer/process/transfer.py` (convention `cells:minimal-transfer-flow`): successive shortest paths on the atom–bond incidence graph, then path decomposition.
[^shared]: `src/graphical_process_viewer/process/shared.py` (conventions `shared:kekule-at-fixed-charge` and `shared:independent-groups`); the share groups are in `examples/transaminase/aat-first-half.gpv.toml`.
[^symmetry]: `src/graphical_process_viewer/process/symmetry.py` (convention `symmetry:colour-refinement-orbits`).
[^items]: `src/graphical_process_viewer/process/items.py`; `src/graphical_process_viewer/ions.py` (convention `ions:neutral-by-protons`; isotopes of H, C, N, O, F, Na, Mg, P, S, Cl, K, Ca, Fe, Br and I).
[^installer]: `packaging/windows/` in the graphicalProcessViewer repository: `gpv.iss` (Inno Setup 6), `release.ps1` and the installer's `README.txt`.

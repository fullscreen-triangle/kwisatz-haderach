+++
title = "hinde"
tagline = "Catalogue records that fill their missing values from their own science."
division = "research"
label = "Research data infrastructure"
field = "Research data infrastructure"
family = "chemistry"
card = "The blueprint by which chemistry extensions of a catalogue profile fill a record's missing values from their own science, with a stated bound on error, or say what is missing."
dek = "A catalogue record for a chromatography run, a mass spectrum or a reaction has slots that no file states. hinde is the programme that lets each chemistry extension fill them from its own analysis code and from public databases, through shared engines and fourteen contracts, publishing a value only under an error budget and otherwise naming what would decide it."
+++

A catalogue of research data describes each dataset in a record, and the record follows an application profile: a schema that says which classes and slots a record of this kind has. In the NFDI4Cat consortium, which builds research data infrastructure for catalysis, the base profile extends the application profile of the Data Catalog Vocabulary (DCAT). It is the DCAT Application Profile for Providing Links to Use-case Specific Context (DCAT-AP-PLUS), and the chemistry profile Chem-DCAT-AP sits on top of it. About twenty further extensions are planned or under way, one per kind of record: liquid and gas chromatography, metabolomics, proteomics, cheminformatics, enzymes, cytoplasmic reaction networks, genomics, microbiology.[^charter]

A record written under such an extension has slots that no source states. The retention factor of a peak is not in the vendor file; it follows from two numbers that are. The identity of an unknown peak is not in the file either; it follows, if at all, from evidence that may be in a database. The usual answers are to leave the slot empty, to fill it by hand, or to infer it with a reasoner from axioms. hinde is the author's programme for a fourth answer. Its charter states the long-term goal in one sentence:

```pull
Make any research record machine-readable at the moment someone needs it, with a stated bound on error, without first requiring the world's data to follow one schema.
```

The first concrete form of that goal is narrower: *error-controlled completion of catalogue records*. Each open slot is filled only when the evidence for one value beats every alternative, "none of these" included, by a margin set from an error budget, or when a registered computation gives the value. No reasoner infers values on records.[^readme] The charter lists four tests of whether this works. Any record under any extension gets, for every slot, either a value with its evidence and error bound, or a statement of what is missing. Every output can be read by someone who knows only established vocabularies. A new extension is added by filling entry points only, with no change to engine code, which is the test of domain independence. And a timeout, an empty result and a real absence are never confused in any output.

The programme is held in two documents and one repository. The charter (revision 2, 18 November 2026) gives the goal, the principles and the entry points of an extension. The blueprint (18 November 2026) gives what eight extensions turned out to contain and how the parts fit. The hinde repository holds the contracts, the `hinde` command that checks them, the requests for change, and the notes the programme was derived from. This page takes the system apart in that order.

## Witnessing instead of entailing

A reasoner over an ontology answers the question whether "$x$ is a $C$" is true in every model of a set of axioms. By contrast, hinde answers a different question: did independent sources witness "$x$ is a $C$" at this stage, with error at most $\alpha$? The charter sets the two side by side.[^witness]

| | A reasoner | hinde |
|---|---|---|
| Question answered | Is "$x$ is a $C$" true in every model of these axioms? | Did independent sources witness "$x$ is a $C$" at this stage, with error at most $\alpha$? |
| Where answers come from | deduction from axioms | observations and registered computations, decided by margin |
| A contradiction | makes the ontology inconsistent | gives one node the status *contested* |
| What is not there | unknown, and never reported | counted and reported as residue |

What the system is not is stated as firmly. It is not a description-logic solver, and the charter asks that the name not be used. It does not replace reasoners, which remain the right tool for classifying an ontology's own axioms offline. It is not another converter built for one consortium. And it is not a model that decides: language models propose, and never set a value. To colleagues each part is introduced through the established idea it extends:

- the whole is *metadata completion for DCAT-AP-PLUS catalogues with error control*;
- margins against a threshold are *sequential testing with e-values, with family-wise or false-discovery control*;
- nodes solved by computing, whose provenance is recorded in the Provenance Ontology (PROV-O), are *derived slots computed by registered tools, with PROV-O provenance*;
- compile-back is *conformance to the base profile with published mapping sets*.

Thirteen principles follow from one premise, stated in the charter as "what is held is completed; the whole is not completable". Among them: every answer names its stage, the exact set of inputs named by their digest, and its residue, the count of what was not read (P1). Proposers propose and the record decides (P2). Nothing is stored as a fact, and a cached answer is never served in place of evaluation (P3). Absence is claimed only over a declared stage, so a timeout is never evidence that something is absent (P4). Copies of one text, and two computations over the same input, count once (P5). Candidates are fixed before anything is read (P6). A quantity is an interval (P7). Identity is never merged by label (P8). Compilation to an established schema goes upward only, and its loss is reported (P11). A worse proposer costs more steps and cannot cause a wrong value (P12). And the error budget covers values decided by margin and nothing else (P13), a principle the second revision added after the extensions answered the first.

## Five layers

The blueprint arranges the system in five layers. An extension never calls an engine's internals and no engine holds domain code. Everything that crosses a boundary is a file with a digest.[^layers]

| Layer | Holds | Changes when | State |
|---|---|---|---|
| Contracts | the rules two or more repositories must agree on | a new version is issued after a written request | partial: drafts in the hinde repository |
| Engines | artefact decides; svar reaches online sources; the reader finds values in text | only their author changes them | artefact partial; svar partial; reader first version |
| Shared packages | science several extensions need: the reaction circuit, structure keys, contact graphs, snapshots and maps | the owning lane releases a version | mostly proposed |
| Extensions | one kind of record each, with its package, program, tools and tests | freely, inside the extension's repository | packages built; programs proposed |
| Receivers | the established schemas the output must be readable in: DCAT-AP, Chem-DCAT-AP, PROV-O with QUDT | their maintainers change them | partial |

The engines are three. **artefact** compiles an extension's program and runs its *stage*: one node per record and slot, each with a status, a margin and a requirement, rebuilt from its inputs every time. It converts raw files, computes, decides, lists requirements and lowers the result to LinkML, the Shapes Constraint Language (SHACL) and the Web Ontology Language (OWL). The engine **svar** turns an open node into a plan of questions to online sources, checks the plan before any request is made, and returns one verdict per step beside its rows. To colleagues it is federated querying in the SPARQL Protocol and Resource Description Framework Query Language (SPARQL), with a result status per step. The **reader** finds values in prose that has no query interface, with their location. A fourth engine, hindec, written in Rust, now measures the differences between two runs.

The blueprint's most consequential sentence is about the critical path. The `tool` construct and `artefact compute`, through which every science package enters, existed in November only in artefact's working tree; the installed version 0.2.0 rejects `tool`, and every extension's first step waits on that release. It is decision D1, and on 9 December 2026 it was still open.

## What the extensions turned out to be

Eight extensions described their internals to the blueprint, and their descriptions changed the picture of what the programme must hold.

| Finding | Seen in | Consequence |
|---|---|---|
| An extension is a science package with a schema on top. | Chromatography has 445 passing tests and six validation notebooks. Proteomics reads 34 libraries with 158,058 peaks. The enzyme module has issued 3,371 verdicts. | The program describes the records; the package does the science and enters through tools. |
| Most values are computed, few are compared. | Chromatography fills its slots by closed forms and one integration. The P450 tool computes every slot it has. | The tool entry point carries most of the work. Nodes are kept for identity and for sources that disagree. |
| The usual answer is a refusal with a reason. | Ten chromatography runs: 59 values computed, 130 steps declined. The reaction network: 24 reactions answered, 36 refused. The HPLC catalogue published no peak at 8.81 nats. | The ranked list of what is missing is the product. The form of a refusal is a contract. |
| Every extension already decides for itself. | Chromatography has its own stage, the reaction network an emitter, metabolomics a Python engine, the enzyme module its own statuses. | One decider, the artefact stage; the earlier one is frozen as an agreement test, then retired. |
| The same kernel was built several times. | The reaction circuit exists three times (488, 438 and 88 lines), the composition of step powers five times; one thermodynamics table has two digests. | Shared packages with one owner each, and one registry of snapshots. |
| Linking stands or falls at the first map. | 0 of 5,328 library spectra carry a structure identifier; 548 of 796 cytosolic molecules reach KEGG; 1,262 of 1,271 peptides are located. | Every map reports the share it keeps. |
| Local terms are almost all unanchored. | Chromatography mints 47 classes and 48 slots; apart from one SIO property and the dataset classes, none points at an established term. | Anchoring is counted work per extension. |

Each extension's sheet in the blueprint answers the same eight questions. They ask what it records, what it converts, what it computes, what it decides by margin, and what it concludes by rule. They also ask what it asks online sources, what it offers to other extensions, and what has been measured. The extensions are named after the analysis repositories they sit beside: Borgia for chromatography and compounds, and [Lavoisier](https://github.com/fullscreen-triangle/lavoisier) for metabolomics and proteomics. The others are [levinthal](https://github.com/fullscreen-triangle/levinthal) for the enzyme and P450 extensions, nebuchadnezzar for the human cytoplasmic reaction network, hippodrome for microbiology.[^sheets]

```chart
{"caption": "The eight extension sheets of the blueprint, as the book reads them: each cell is one of the sheet's fields, coloured by whether the sheet states content for it or says it has nothing yet. Click **nothing by margin** in the content bars: four extensions decide nothing by comparing evidence; their values are computed or concluded. Click **P450** in the extension bars: a specified extension that converts, asks and has measured nothing of its own, and owns the composition algebra. Click **in the sheet** and then the **Decides** column of the matrix to see the four that do decide by margin.",
 "spec": {"version": "spectacular/v0", "data": {"url": "08-sheets.csv"},
  "fields": {"extension": {"type": "nominal", "domain": ["chromatography", "compound", "metabolomics", "proteomics", "enzyme", "P450", "reaction network", "microbiology"]},
             "field": {"type": "nominal", "domain": ["Records", "Converts", "Computes", "Decides", "Concludes", "Asks", "Offers", "Measured"]},
             "content": {"type": "nominal", "domain": ["in the sheet", "nothing by margin", "nothing yet", "nothing of its own"], "palette": {"in the sheet": "#2f855a", "nothing by margin": "#d69e2e", "nothing yet": "#a0aec0", "nothing of its own": "#718096"}},
             "detail": {"type": "nominal"}, "state": {"type": "nominal"}},
  "layout": {"columns": 3},
  "views": [
   {"id": "m", "type": "matrix", "title": "Sheet fields by extension", "x": "field", "y": "extension", "span": 2},
   {"id": "c", "type": "bars", "title": "Content", "field": "content", "height": 170},
   {"id": "e", "type": "bars", "title": "Extension", "field": "extension", "color": "content", "height": 260, "span": 2},
   {"id": "s", "type": "bars", "title": "State of the extension", "field": "state", "height": 260}]}}
```

## Anatomy of an extension

Every extension has the same eight parts, and the blueprint gives each the name a colleague already has for it.[^anatomy]

| Part | What it is | Colleagues know it as |
|---|---|---|
| 1 · Science package | the analysis code, in any language, with its own tests; it existed before the charter and stays where it is | an analysis library |
| 2 · Program | `<extension>.art`: profile, record classes, slots with basis and unit, vocabularies, nodes, rules, tool declarations; LinkML, SHACL, OWL and the JSON-LD context are generated from it | an application profile |
| 3 · Conversions | how each raw file is read and its fields become slots; what the file states about its own conventions is recorded, never corrected | a mapping from raw data to RDF |
| 4 · Tools | small commands, `<package> tool <name>`, that expose the science package under the tool contract | a workflow step recorded as a PROV activity |
| 5 · Conventions and commitments | conventions are choices of method (a tolerance, a window, a threshold, an interval level); commitments are signed statements about the world that can be contested | parameters; curated mappings with an author |
| 6 · Snapshots and maps | pinned copies of reference data, each with a digest and a licence, and maps between identifier schemes with the share each keeps | versioned reference datasets; cross-reference tables |
| 7 · Plans and receivers | the questions put to online sources, one per kind of need; one mapping set per established schema the output must be readable in | federated queries; SSSOM mapping sets |
| 8 · Fixtures, reference and gaps | the smallest batch of records covering every slot kind and known failure; the earlier decider's outputs, frozen; a list of what the extension cannot express | a regression suite |

The charter's entry points map onto these parts. An extension plugs in at 23 points in five groups:

- describe the records (E1 to E4: profile and error budget, shapes and slots with a basis each, anchors to established terms, vocabularies with snapshot, digest and licence);
- convert the raw files (E5 to E7);
- decide the open values (E8 to E13 and E23: nodes, rules, tools, the declaration of what counts as measurement against computation, actors, proposals for new slots, conventions and commitments);
- reach outside (E14 to E18: sources with declared and verified capabilities, identifier maps with an expected share, plans, clusters and calibration, text cues);
- and emit and test (E19 to E22: receivers, goals, the fixture batch, gaps).

An extension supplies files at these points and changes no engine code.

## The path of a value

One loop serves every extension. Raw files are converted. The stage gives every slot of every record a status. `artefact requirements` turns each open slot into one need. A need for a computation goes to a tool. A need for evidence goes to an svar plan, checked before any request, and on to an online source or another extension's published dataset. A need for a person or a program goes to an actor. Each hands back a file: an answer file, an observation file, an act file. Nothing writes a value into the stage. The stage is rebuilt over the files, and its key is the digest of all its inputs.[^path]

The blueprint orders the ways a slot can get its value, and asks that the first one that fits be used.

| Way | When | Basis | What bounds its error |
|---|---|---|---|
| stated | the raw file says it | stated | the round trip: every slot reads back |
| supplied | a person or a method sheet says it | supplied | who supplied it |
| computed in place | a closed form over slots of the same record, e.g. `slot k : decimal derived = (t_r - t_0) / t_0` | derived | the intervals of its inputs |
| computed by a tool | it needs code, files or other records | derived | the tool's second computation; the interval level |
| concluded by a rule | a threshold or a case split on published values | derived | the threshold, a convention |
| decided by a node | a frozen candidate set, a likelihood per candidate, independent evidence | derived | the error budget $\alpha$, through $\theta^\ast = \ln(A/\alpha)$ |
| asked for | the evidence is in a database | as the node's | the source's calibration and its cluster |

Only the sixth row is a decision under uncertainty, and the charter's rule for it is strict. A node is used only when all three conditions hold: a candidate set frozen before anything is read, a likelihood for each observation under each candidate, and independent evidence that could have come out otherwise. A computed "no" is the value of a tool slot, not a declined node.

### Deciding by margin

A node over $A$ alternatives, "none of these" among them, publishes its leader when the leader's log-likelihood exceeds every rival's by the threshold

$$
\theta^\ast = \ln\frac{A}{\alpha}.
$$

The charter names this to colleagues as sequential testing with e-values under family-wise control, and the reason it bounds the error can be put in two lines. For a wrong candidate $c$ and the true one $c_0$, the likelihood ratio $\Lambda = p(\text{data}\mid c)/p(\text{data}\mid c_0)$ has expectation at most 1 under $c_0$. Markov's inequality therefore gives $\Pr(\Lambda \ge e^{\theta}) \le e^{-\theta}$, and the same bound holds for the running ratio of evidence arriving in sequence (Ville's inequality). A union over the $A$ ways of publishing a wrong value then gives

$$
\Pr(\text{a wrong value is published}) \;\le\; A\,e^{-\theta^\ast} = \alpha .
$$

The cost is that the threshold grows with the logarithm of the number of alternatives, while one database lookup is worth a few nats. The notes draw the consequence without softening it: most nodes will stay undecided, and the ranked list of what is missing is the main output, to be presented as the result.[^arch] Two numbers make it concrete. The high-performance liquid chromatography (HPLC) catalogue solved no peak at $\theta^\ast = 8.81$ nats. For Lavoisier's metabolomics library, one composition node per record over all formulas gives $A = 5{,}328\times244$, and at $\alpha = 0.05$ the threshold is 17.07 nats. An exact mass alone would have to beat the nearest other formula by a likelihood ratio of about $e^{17}$. Retention and fragments are what make that reachable.[^lav] The notes add that false-discovery control by the e-BH procedure publishes more than family-wise control, at the price of a weaker guarantee.

```chart
{"caption": "The threshold θ* = ln(A/α) against the number of alternatives, for three error budgets (the book's re-computation of the stated formula; log₁₀ axis: 6 is a million alternatives), with the two documented thresholds marked. Click **metabolomics library**: 17.07 nats at A = 5,328 × 244. Click **HPLC catalogue**: 8.81 nats, placed by the book's inversion at about 335 alternatives if α = 0.05, a budget the notes do not state for it. The histogram reads the right-hand column as lookups: if each independent lookup favoured the leader by a likelihood ratio of 10 (2.3 nats), brush it to see how many such lookups each threshold needs.",
 "spec": {"version": "spectacular/v0", "data": {"url": "08-threshold.csv"},
  "fields": {"log10_alternatives": {"type": "quantitative", "title": "log₁₀ alternatives A"}, "theta_nats": {"type": "quantitative", "title": "θ* (nats)"},
             "lookups_at_LR_10": {"type": "quantitative", "title": "lookups at likelihood ratio 10"},
             "budget": {"type": "nominal", "domain": ["α = 0.05", "α = 0.01", "α = 0.001"]},
             "point": {"type": "nominal", "domain": ["curve (book's re-computation)", "metabolomics library: 5,328 x 244 formulas, 17.07 nats", "HPLC catalogue: 8.81 nats, no peak solved"]}},
  "layout": {"columns": 3},
  "views": [
   {"id": "t", "type": "scatter", "title": "Threshold against alternatives", "x": "log10_alternatives", "y": "theta_nats", "color": "budget", "pointSize": 3, "height": 320, "span": 2},
   {"id": "p", "type": "bars", "title": "Point", "field": "point", "height": 160},
   {"id": "b", "type": "bars", "title": "Budget", "field": "budget", "height": 140},
   {"id": "l", "type": "histogram", "title": "Lookups needed at likelihood ratio 10", "field": "lookups_at_LR_10", "bins": 8, "height": 180, "span": 2}]}}
```

### Two budgets

Principle P13 separates two kinds of error. The budget $\alpha$ covers only values a node decided by margin. A value a tool computes, or a rule concludes from an interval, lies outside it, because "being deterministic is not being correct". Every stage report therefore states both numbers: $\alpha$ for the nodes, and the interval level with the count of conclusions drawn from intervals. The blueprint's example is the microbiology extension's 2,241 reaction energies, each an interval at level 0.01. About 22 of them are expected to miss the true value, and a direction concluded from the sign of each interval inherits that expectation.

```chart
{"caption": "How many of 2,241 interval conclusions miss the true value if each interval holds it with probability 1 − level, independently: the binomial distribution, recomputed by the book. Click **interval level 0.01**: centred on 22.4, with 95 % of the mass between about 13 and 32. Click **0.05**: about 112. A stage report that gave only α for its nodes would say nothing about any of these; P13 requires both numbers. Independence is the book's simplification; intervals that share an input are correlated.",
 "spec": {"version": "spectacular/v0", "data": {"url": "08-misses.csv"},
  "fields": {"misses": {"type": "quantitative", "title": "intervals that miss"}, "probability": {"type": "quantitative"},
             "cumulative": {"type": "quantitative", "title": "cumulative probability"}, "expected": {"type": "quantitative"},
             "level": {"type": "nominal", "domain": ["interval level 0.05", "interval level 0.01", "interval level 0.001"]}},
  "layout": {"columns": 3},
  "views": [
   {"id": "p", "type": "scatter", "title": "Probability of each count of misses", "x": "misses", "y": "probability", "color": "level", "pointSize": 4, "height": 300, "span": 2},
   {"id": "l", "type": "bars", "title": "Interval level", "field": "level", "height": 140},
   {"id": "c", "type": "scatter", "title": "Cumulative", "x": "misses", "y": "cumulative", "color": "level", "pointSize": 3, "height": 220, "span": 3}]}}
```

### Checks before any cost

artefact judges a plan before it issues a request. Three refusals are possible there: a source lacks a capability the step needs; the declared evidence cannot reach the power the plan expects; or the declared identifier maps keep less than the plan expects. The blueprint shows the second on the installed version:

```
$ artefact check examples/p450.art
p450.art:316:3: P2 refusal: plan `cyp3a4_cycle_coupling`: ladder `cycle` composes to 0.9475 < 0.95; subfloor, shortfall 0.0025
examples/p450.art: 0 error(s), 1 refusal(s), 0 warning(s)
```

Four declared step powers compose as $1-\prod(1-\pi_i)$, here to 0.9475 against a required 0.95, and the plan is refused as *subfloor* with its shortfall before a single request is sent. The algebra behind it is taken apart on the sibling page on [Borgia's ladders](09-borgia-ladders.html).

## The tool contract

Contract K1 is how every science package enters. artefact sends a request on standard input and files the answer under a name that contains its digest. The blueprint's illustration:[^k1]

```
request   {"tool": "structure", "takes": ["smiles"], "gives": ["inchikey", "monoisotopic_mass"],
           "files": [{"path": "conventions.json", "sha256": "…"}],
           "records": [{"record": "entity/water",      "inputs": {"smiles": "O"}},
                       {"record": "entity/ac-c7-iso1", "inputs": {}}]}

answer    {"answers": [
            {"record": "entity/water",
             "values": {"inchikey": "XLYOFNOQVPJJNP-UHFFFAOYSA-N", "monoisotopic_mass": 18.0106}},
            {"record": "entity/ac-c7-iso1",
             "refused": "absent: stage; needs a stated structure (SMILES, InChI or molfile)"}]}

filed as  answers/r01-structure-<12 hex>.json
```

Nine rules govern it. One command per decision, and a tool answers a record whole or refuses it whole (T1). The same request gives the same bytes: no network, no clock, no unseeded randomness (T2). Every file read is declared, hashed and compared with its declared digest, taken of decompressed content; a mismatch refuses every record (T3). Methods come from `conventions.json`, so a tool never chooses a tolerance silently (T4). A refusal is a sentence in one form, `<label>: <blocker>; needs <remedy>`, and the remedy names the one thing that would change the answer (T5). A status is never a value, and a computed "no" is a value (T6). A quantity is two slots, `x_low` and `x_high`. Where a result is monotone in its inputs its interval is computed exactly from the ends, and where it is not, the tool refuses rather than estimate (T7). Every answer is checked by a second computation that shares no code with the first, each check has a control that must fail, and a failed check turns the answer into a refusal (T8). Basis composes by maximum, so a value computed from a supplied input is derived, never stated (T9).

The nine labels a refusal may carry, with the blueprint's examples:

| Label | When | Example |
|---|---|---|
| `absent` | an input has no value | P450: needs a record of the state Compound I |
| `starved` | a step this one depends on did not answer | metabolomics: no structure key, so no question to ChEBI |
| `unsupported` | this route cannot serve the case | chromatography: the closed form when the analyte elutes after the gradient ends |
| `underdetermined` | the inputs allow more than one answer | compound: full identity when a stereocentre is unassigned |
| `subfloor` | the difference needed is below the floor or the resolution | enzyme: an alignment change under one contact |
| `inert` | the check could not have failed, or nothing can move the result | P450: every step has power 0 |
| `inconsistent` | the inputs contradict each other | a low end above its high end |
| `unparsable` | a value cannot be read under the declared convention | compound: a SMILES that only parses after a silent repair |
| `defect` | a digest does not match, or an internal check failed | any tool: the second computation disagrees |

The blocker is one of svar's six words: `stage`, `corpus`, `plan`, `model`, `budget`, `engine`. The `hinde refusal` command reads a sentence back into its parts. Read that way, "subfloor: corpus; needs a structure resolving the change" is a difference below resolution, blocked because what could be read or supplied is not there, with one named remedy.

### A worked example

The repository ships a tool that is deliberately a toy with no science in it, so that the contract can be seen alone. It computes the interval that covers a set of replicate readings, widened by a tolerance the method declares in `conventions.json`: 0.005 min, "half the last digit the instrument reports for a retention time". Its request carries three records: three readings of one peak (11.39, 11.41, 11.40 min), one reading of a second (14.03), and none for a third. Its whole computation is

```
if not readings:            refuse  absent: stage; needs at least one reading
if any reading not a number: refuse unparsable: stage; needs readings that are numbers
low  = min(readings) - tolerance
high = max(readings) + tolerance
```

so the first peak gets $[11.385, 11.415]$, the second $[14.025, 14.035]$, and the third a refusal naming what would answer it. The shared intake (reading the request, verifying the listed files, reading the conventions, writing the answer) is in `hinde.toolkit`, so an extension's tool is reduced to its computation. The check runs the tool against the request and its controls:

```
$ hinde tool check --request examples/tool/request.json --cwd examples/tool --fill-digests -- uv run python replicates_tool.py
K1  uv run python replicates_tool.py: conforms, 5 checked
```

A faulty variant that refuses with a label outside the list, `outside-domain`, a word the chromatography extension's page had used, fails on every record (`K1-A5 /answers/0 (peak/1): unknown label 'outside-domain'`). It also fails the control that must fail: a wrong file digest has to refuse every record with `defect` (`K1-C3`), and it does not. Six problems, five checks.[^readme2] The blueprint's translation for that label is exact: `outside-domain` becomes `unsupported` where the route does not apply, and `inconsistent` where the inputs contradict.

```chart
{"caption": "Every answer and refusal in the extensions' own measured runs that the blueprint reports with counts, one row each. Click **chromatography, ten RepoRT runs**: 59 computed, 1 stated value checked, 130 declined, each naming its blocker in the reason bars (dwell time and peak width are what the public records lack). Click **reaction network, example**: 24 directions answered, 36 refused. Click **one reporter**: a database whose reported directions agreed with the pooled energies on 45 of 62 reactions, its 17 disagreements systematic, so it is guarded rather than counted.",
 "spec": {"version": "spectacular/v0", "data": {"url": "08-answers.csv"},
  "fields": {"run": {"type": "nominal", "domain": ["chromatography, ten RepoRT runs", "reaction network, example", "reaction network, one reporter"]},
             "outcome": {"type": "nominal", "domain": ["computed", "checked", "answered", "agrees", "declined", "refused", "disagrees (systematic, guarded)"],
                         "palette": {"computed": "#2f855a", "checked": "#68a37f", "answered": "#2f855a", "agrees": "#68a37f", "declined": "#d69e2e", "refused": "#c53030", "disagrees (systematic, guarded)": "#9b2c2c"}},
             "slot": {"type": "nominal"}, "reason": {"type": "nominal"}},
  "layout": {"columns": 3},
  "views": [
   {"id": "r", "type": "bars", "title": "Outcome by run", "field": "run", "color": "outcome", "height": 220, "span": 2},
   {"id": "o", "type": "bars", "title": "Outcome", "field": "outcome", "height": 220},
   {"id": "s", "type": "bars", "title": "Slot", "field": "slot", "color": "outcome", "height": 260, "span": 2},
   {"id": "w", "type": "bars", "title": "Reason", "field": "reason", "height": 260}]}}
```

## What the extensions share

The blueprint found the same kernel built several times and assigns each shared thing one owner. An arrow in its dependency figure means "is consumed by", and each arrow is either a released package that the consumer pins or a published dataset that the consumer reads as a source. A published dataset follows its provenance into clusters, so a value never counts as evidence for the node it came from.[^shared]

| Shared thing | Does | Owner | Consumers | State |
|---|---|---|---|---|
| reaction circuit | energies from pooled measurements, canonical keys, cycle basis, cycle test, directions, completion | lane CIRC | reaction network, microbiology, enzyme | three implementations; the package is proposed |
| structure keys | a stated structure becomes a standard InChI and InChIKey | lane CMP | every chemistry extension | specified |
| contact graphs | the contacts of a structure, with separation by minimum cut | lane ENZ | P450 | built in the module |
| composition algebra | closed forms over a sequence of step powers | the P450 package | P450; four frozen copies agree with it | five copies; one owner proposed |
| snapshot registry | name, version, digest of decompressed content, licence, redistributability | the coordinator | all | proposed |
| identifier maps | KEGG to ChEBI, MetaNetX, PDB to UniProt, structure keys; each reports the share it keeps | the lane owning the source side | all | each repository maps on its own today |

```chart
{"caption": "What one extension consumes from another, from the blueprint's Figure 3. Click a node to select every edge touching it. **compound: structure keys** is consumed by three extensions and itself consumes chromatography's elution positions, the one place where a dataset of one extension tests another's method. Click **package pinned** in the kind bars: the reaction circuit and the snapshot registry are proposed packages that four consumers would pin. Click **built** in the state bars: only two of the twelve edges exist today.",
 "spec": {"version": "spectacular/v0", "data": {"url": "08-shared.csv"},
  "fields": {"source": {"type": "nominal"}, "target": {"type": "nominal"},
             "kind": {"type": "nominal", "domain": ["package pinned", "dataset read"]},
             "state": {"type": "nominal", "domain": ["built", "specified", "proposed"], "palette": {"built": "#2f855a", "specified": "#d69e2e", "proposed": "#a0aec0"}}},
  "layout": {"columns": 3},
  "views": [
   {"id": "a", "type": "arc", "source": "source", "target": "target", "title": "Consumed by", "height": 320, "span": 2},
   {"id": "k", "type": "bars", "title": "Kind", "field": "kind", "height": 140},
   {"id": "s", "type": "bars", "title": "State", "field": "state", "height": 160, "span": 3}]}}
```

```aside One content, one digest
Two extensions keep the same thermodynamics table gzipped and a third keeps it plain. The 3,740 lines are identical and the file digests differ, so stage keys would disagree for the same data. Digests are therefore taken of decompressed content and kept in one registry (decision D6). `hinde snapshots` hashes a repository's copies of reference datasets against the registry, and `hinde shared` reports which contents several repositories keep.
```

## Linking out

A record links to the outside world through an identifier that a database already indexes, and the blueprint distinguishes three kinds of identifier that travel differently. A *vocabulary member*, such as a ChEBI entity, a UniProt accession or a Proteomics Standards Initiative mass spectrometry (PSI-MS) term, is sent unchanged; it is a join key into its source. A *literal that names a thing*, such as a compound name, a Chemical Abstracts Service (CAS) number, an InChIKey or a glycosite number, goes through an identifier map first. The share that survives is recorded; below the expected share, later steps are marked starved. A *stage identifier*, a record or node Internationalized Resource Identifier (IRI) minted by the stage, is never sent, and a plan that would send one is refused (svar rule S12, proposed). A link is therefore an identifier the record already carries, the surviving output of a counted map, or a signed commitment. It is never inferred from a matching label.[^links]

Each domain has a hub key. For small molecules it is the InChIKey, confirmed on the full standard InChI and computed from a stated structure. It reaches PubChem, ChEBI, Wikidata, UniChem, ChEMBL and MassBank, and from ChEBI on to Rhea and through MetaNetX to the Kyoto Encyclopedia of Genes and Genomes (KEGG) and BiGG. For proteins it is a UniProtKB accession and residue number, obtained by locating a peptide by sequence in a pinned reference. For reactions it is a KEGG, Rhea or MetaNetX reaction identifier from the reaction circuit's canonical keys; for structures, a Protein Data Bank (PDB) entry and chain. Glycans have none yet, because a route to GlyTouCan is missing, and the coverage of methods and instruments by PSI-MS, Chemical Methods Ontology (CHMO) and Allotrope terms has not been counted.

```chart
{"caption": "One row per record put through the first identifier map of four chains, rebuilt from the counts in the blueprint's table of maps. Click **lost** outcomes together: all 5,328 metabolomics library spectra stop at the first map, because none carries a structure identifier; every later step there is starved until identities are committed. Click the reaction network's small molecules: 239 reach KEGG by a stated identifier and 309 more only through their conjugate acids and bases. The BiGG-to-KEGG map of the microbiology extension is not counted yet and is absent here.",
 "spec": {"version": "spectacular/v0", "data": {"url": "08-maps.csv"},
  "fields": {"map": {"type": "nominal", "domain": ["library spectrum to structure key (metabolomics)", "small molecule to KEGG (reaction network)", "reaction unblocked by MetaNetX (reaction network)", "peptide to reference protein (proteomics)"]},
             "outcome": {"type": "nominal", "domain": ["kept: KEGG stated", "kept: KEGG through a conjugate acid or base", "kept: unblocked", "kept: located by sequence", "lost: no structure identifier", "lost: no KEGG identifier", "lost: still blocked", "lost: not located"],
                         "palette": {"kept: KEGG stated": "#2f855a", "kept: KEGG through a conjugate acid or base": "#68a37f", "kept: unblocked": "#2f855a", "kept: located by sequence": "#2f855a", "lost: no structure identifier": "#c53030", "lost: no KEGG identifier": "#c53030", "lost: still blocked": "#c53030", "lost: not located": "#c53030"}}},
  "layout": {"columns": 2},
  "views": [
   {"id": "m", "type": "bars", "title": "Records through each map", "field": "map", "color": "outcome", "height": 240, "span": 2},
   {"id": "o", "type": "bars", "title": "Outcome", "field": "outcome", "height": 260, "span": 2}]}}
```

A reference dataset has one of three roles. It *supplies records*, its rows converted into the stage (RepoRT for chromatography; the thermodynamics table for the reaction network). It is *read by a tool*, listed in the tool's files with its digest (a pinned protein reference for peptide location). Or it is *asked for evidence* by svar, per need (ChEBI, PubChem, Rhea). Only an answered step becomes an observation, one per independent cluster, and a certified-empty step becomes an observation for "none of these". Any other verdict becomes an act file with its blocker and remedy. The stage then knows the question was asked and can tell when further asking has stopped helping. A licence stated on a page decides nothing; the licence a snapshot records at retrieval does.

## Compile-back and four levels of outcome

An extension defines its own classes and slots because no application profile exists for its records, but its output must still be readable by someone who knows only established schemas. Readability is reached at two levels. Structurally, always: every record is emitted as PROV-O activities and entities, with units and quantity kinds from Quantities, Units, Dimensions and Types (QUDT), inside a DCAT dataset. A computing step is a data analysis whose links are sub-properties of `prov:used` and `prov:generated`. The charter cites a manuscript in which reading 76 files by provenance alone, with no program, recovered the same 38 records and the same cells under three spellings of the vocabulary. For terms, wherever an established term exists, a local term relates to each receiver as *same*, *exact* or *broader*. It can also be *carried* (a QUDT quantity value on the activity, with the local IRI kept) or *dropped* (listed in the loss report). Six rules govern the projection. It goes upward only, never to a narrower or merely related term (C1). The projected record passes the receiver's own shapes (C2). Nothing is invented (C3). Loss is reported, and a projection that merges two names a declared goal distinguishes is refused (C4). Local IRIs survive beside the established ones (C5). And "exact" is tested by whether two slots draw the same partition of the records, never asserted (C6).[^compile] In the artefact engine *same* and *exact* are built; *broader*, *carried* and *dropped* are a proposed change needed by three extensions.

Outcomes are reported at four levels, and the blueprint fixes which words belong to which, so that none migrates.

| Level | Words | Says | Written by |
|---|---|---|---|
| a slot's value | a number, a term, `true`, `false`, an interval | what is the case; a "no" and a shortfall belong here | a conversion, a tool, a rule, a node |
| a tool's refusal | the nine labels | the tool could not decide, and what would let it | a tool, per record |
| a node's status | solved, declined, undecided, assumed | how the evidence stands against the threshold | the artefact stage |
| a plan step's verdict | svar's ten, from unsupported to answered | whether a question could be asked and what came back | artefact's plan check, then svar |

The charter's status table translates between components by meaning. A published value is *solved* in artefact, *answered* in svar, *grounded* in the individuating retrieval library and T in the status table. An established "none of these" is *declined*, *certified-empty* and F on every candidate. Insufficient evidence is *undecided*, *underdetermined* and N; disagreeing sources are *undecided*, *contested* and B in the table. The table warns that "declined" has three meanings in the components: none of these won; nothing matched; the question is not defined for these inputs. It requires that statuses be translated by meaning when an extension's output enters the stage, never copied by name. Contract K3 makes this checkable: every label an extension emits must have exactly one row.

## Contracts, the command and the programme

The contracts are written as drafts in the repository, each with a check that a lane can run alone through the `hinde` command.[^contracts]

| | Contract | Checked by |
|---|---|---|
| K1 | tool protocol: request, answer, refusal sentence, labels | `hinde tool check`, `hinde tool validate`, `hinde refusal`, `hinde labels` |
| K2 | conventions and commitments | `hinde conventions`, `hinde commitments` |
| K3 | status translation | `hinde status` |
| K4 | snapshot registry | `hinde snapshots`, `hinde digest`, `hinde shared` |
| K5 | slot conventions: intervals as two slots, the interval level, units, basis words | `artefact check` and K1 |
| K6 | extension layout | `hinde layout` |
| K7 | change procedure: a request file and a workaround | `hinde requests`, whose count per lane measures domain independence |
| K8 | view bundle: what a pipeline hands a viewer | `hinde view check`, `hinde view spec` (charts for [spectacular](https://github.com/fullscreen-triangle/spectacular)) |
| K9 | exit tests and reports | `hinde lanes`, `hinde steps`, `hinde brief`, `hinde join run` |
| K10 | reading values from text | `hinde read run`, `hinde read check`, `hinde read tool` |
| K11 | conceptual graph of SciDatS files | `hinde cg build`, `hinde cg ask` (questions in CGIF) |
| K12 | schema register | `hinde schemas list`, `of`, `term`, `validate` |
| K13 | application of an ontology to data | `hinde ontology apply`: the state of every axiom and the grounds of every problem |
| K14 | differences between two runs | `hinde differences run`, measured by hindec and svar against what was declared |

The blueprint knew K1 to K7. The rest came after it: the conceptual graph (K11) and the schema register (K12) on 21 November 2026. The application of an ontology (K13) followed on 29 November, and the differences between runs (K14) on 30 November. All fourteen are drafts: proposed, not decided. Nine decisions that only the author of artefact and svar can take stand in front of them. Among them are releasing artefact's working tree as 0.3.0 (D1), a typed refusal beside the sentence (D2), a fourth basis `estimated` (D3) and making `artefact requirements` read tool answers (D4). Others are the owner and home of the reaction circuit (D5), digests of decompressed content in one registry (D6) and freezing chromatography's own stage as a reference (D7). On 9 December 2026 all nine were open.

The programme's own file, `programme.toml`, lists 13 lanes, 55 steps with their dependencies and exit tests, 9 decisions and 6 joins. The command `hinde steps` reports where each step stands by running the exit tests it can. The lanes of the blueprint are artefact, svar, the reaction circuit, microbiology, enzyme, P450 as steps PX-a to PX-h, chromatography, compound, Lavoisier and the coordinating lane. Three more have joined them beside other analysis repositories: catalysis, transaminases and finance, the last outside chemistry altogether.

```chart
{"caption": "The programme's 55 steps as the hinde command reported them on 9 December 2026, drawn as a directed graph from what each step waits on: an earlier step, an open decision, or nothing. Click **ART1**: fourteen steps across eight lanes wait directly on one release of artefact, itself waiting on decision D1. Click **passed** in the state bars: the coordinating lane's nine steps, whose exit tests pass. Click **ready**: twenty steps that depend on nothing open and could start now, among them svar's first four and the P450 arithmetic.",
 "spec": {"version": "spectacular/v0", "data": {"url": "08-steps.csv"},
  "fields": {"source": {"type": "nominal"}, "target": {"type": "nominal"},
             "edge": {"type": "nominal", "domain": ["nothing to wait on", "waits on a step", "waits on a decision"]},
             "lane": {"type": "nominal"},
             "state": {"type": "nominal", "domain": ["passed", "ready", "waiting"], "palette": {"passed": "#2f855a", "ready": "#2b6cb0", "waiting": "#a0aec0"}}},
  "layout": {"columns": 3},
  "views": [
   {"id": "g", "type": "layers", "source": "source", "target": "target", "title": "What each step waits on", "height": 520, "span": 3},
   {"id": "s", "type": "bars", "title": "State", "field": "state", "height": 140},
   {"id": "e", "type": "bars", "title": "Waits on", "field": "edge", "height": 140},
   {"id": "l", "type": "bars", "title": "Lane", "field": "lane", "color": "state", "height": 300}]}}
```

Each lane is worked in its own session, which sees its own repository and the blueprint. Its brief has seven items:

- the repository and the paths it may change;
- the contract versions it codes against;
- the released versions it consumes;
- its steps, each with an exit test that can fail;
- what it may not do;
- how to ask for a change;
- and what to report at each join.

The exit tests are written so that they can fail. The chromatography lane's first exit test is that every open node is listed with its need. The compound lane's is that a simplified molecular-input line-entry system (SMILES) string with a leading space is refused as unparsable under strict parsing. The P450 lane's is the composite 0.8614 of (0.45, 0.30, 0.55, 0.20) at a target of 0.80, with the third step controlling and steps 2 and 4 expendable. The reaction circuit's is the same 24 reactions answered and 36 refused, with the package's blockers.

## What it has been tested against

- **The coordinating lane.** Nine steps whose exit tests pass (36 tests), and the programme file itself conforms to K9: `hinde` reports "K9 the programme shipped with hinde: conforms, 61 checked".
- **The tool contract.** A conforming example tool and a faulty one, each run through `hinde tool check` with its controls; the faulty one fails on both its labels and its digest control.
- **The plan check.** artefact's refusal of the P450 plan at 0.9475 against 0.95, on the installed version.
- **The extensions' own measurements.** Each extension sheet's numbers are that extension's own report, read on 18 November 2026 and not re-run by the blueprint; the blueprint says so on every sheet. Those that the sibling pages recompute (the chromatography steps, the elution solver) agree.

## Limits

The blueprint and the charter are explicit about what is not yet true, and the list is long because the programme is young.

- **The critical path is one release.** Until artefact 0.3.0 accepts `tool`, no extension's science can enter the stage under the contract.
- **The bridge does not exist.** Nothing yet turns a node's requirement into an svar plan and an answer record back into an observation; where it should live is decision D8.
- **Calibration of sources is not optional, and is not done.** The bound is only as good as the likelihood models. A likelihood model for a database before any calibration data exist is an open question in the charter.
- **Many sources have no versioned snapshot**, and without one two runs cannot be compared; the comparison is refused.
- **Most nodes will stay undecided.** Staying undecided is a property of the threshold, not a defect, but it means the product is mostly a list of what is missing.
- **Anchoring is missing.** Chromatography's 47 classes and 48 slots are unanchored, and the coverage of instrument records by PSI-MS, CHMO and Allotrope has not been counted.
- **Domain independence is a claim under test.** The charter's test, a second extension added with entry-point files only, has not been run; the request count per lane (K7) is the measure that will decide it.

## Current state

**Built.** The hinde repository:

- fourteen draft contracts, each with its checks in the `hinde` command;
- the toolkit that reduces an extension's tool to its computation;
- the reader's first version for plain text and Markdown;
- the conceptual graph, schema register, ontology application and run differences of K11 to K14;
- the programme file and its step reporting.

In the engines: artefact's conversion, stage, refinement, admission, acts and plan check (0.2.0); svar's plan check and verdicts. In the extensions: the science packages of chromatography, metabolomics, enzyme, the reaction network and microbiology.

**Partial.** artefact's tools and `compute` (in its working tree, unreleased); svar's execution; compile-back beyond *same* and *exact*; the extension programs.

**Proposed.** The bridge between artefact and svar; the shared reaction circuit package and snapshot registry; calibrated sources with clusters; anchoring of local terms; the receivers' mapping sets; and all nine decisions.

The chemistry extensions built to this blueprint are taken apart on the sibling pages on [Borgia's ladders and links](09-borgia-ladders.html) and the [graphicalProcessViewer](10-graphical-process-viewer.html). The engines and the hinde repository are private; the analysis repositories [borgia](https://github.com/fullscreen-triangle/borgia), [Lavoisier](https://github.com/fullscreen-triangle/lavoisier) and [levinthal](https://github.com/fullscreen-triangle/levinthal) are public.

hinde is given, for now, to selected people who will use it and say where it breaks. The author can be contacted through the portfolio.

[^charter]: hinde charter, revision 2 (18 November 2026), "Long-term goal" and "The first concrete form".
[^readme]: hinde repository, `README.md`, first section.
[^witness]: hinde charter, "Witnessing instead of entailing", "What it is not", "How to name each part to colleagues" and "Principles every project keeps" (P1–P13).
[^layers]: hinde blueprint, "The system" (Figure 1 and its table) and the callout "The critical path is one release"; decision states from `src/hinde/data/programme.toml` and `hinde steps`, 9 December 2026.
[^sheets]: hinde blueprint, "What the extensions showed" and "Extension catalogue". The book's reading of the sheets into fields is in `stories/products/scripts/08-hinde.py`.
[^anatomy]: hinde blueprint, "Anatomy of an extension"; hinde charter, "Entry points for an extension" (E1–E23) and "Folder layout".
[^path]: hinde blueprint, "The path of a value" (Figure 2 and "Seven ways a slot gets its value"); hinde charter, "Which need goes where" and group C of the entry points.
[^arch]: hinde repository, `docs/notes/architecture.md`, the list of consequences ("Most nodes will stay undecided", "The bound is only as good as the likelihood models", "Many sources have no versioned snapshot"); hinde charter, "Order of work", last paragraph. The two-line bound is the book's statement of the charter's "sequential testing with e-values; family-wise control".
[^lav]: Lavoisier repository, `docs/hinde-response.md` §3.7.
[^k1]: hinde blueprint, "The tool contract" (rules T1–T9, "The nine labels"); contract `contracts/K1-tool-protocol.md`; the shape is artefact's language reference §15.180.
[^readme2]: hinde repository, `README.md`, "Check a tool" and "Read a refusal"; `examples/tool/replicates_tool.py`, `request.json`, `conventions.json`.
[^shared]: hinde blueprint, "What the extensions share" (Figure 3 and its table, and the callout "One content, one digest").
[^links]: hinde blueprint, "Linking out" (identifier kinds, hub keys, "What the maps keep, as measured so far", "A reference dataset has one of three roles", "What comes back"); hinde charter, "Linking through the identifiers".
[^compile]: hinde charter, "Compile-back: local schemas, established output" (rules C1–C6) and "One status vocabulary"; hinde blueprint, "Compile-back today" and "Four levels of outcome".
[^contracts]: hinde repository, `README.md`, the table of `hinde` commands and the section "State"; `contracts/` (K1–K14); `src/hinde/data/programme.toml` (lanes, steps, decisions, joins); hinde blueprint, "Contracts and decisions", "Build order" and "A session's brief".

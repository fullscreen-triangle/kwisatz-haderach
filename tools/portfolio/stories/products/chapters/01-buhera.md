+++
title = "Buhera"
tagline = "A research operating system with one evidence memory."
division = "research"
label = "Research operating system"
field = "Research operating system"
family = "knowledge"
card = "A research operating system whose nodes keep only a record of what they did, and publish a value only when its evidence beats every alternative by a stated margin."
download = { glob = "BuheraOS-*-windows-setup.exe", platform = "Windows 10 and 11, 64-bit" }
dek = "Each person holds one node. It records where data are and how every result was reached, runs work as modules written in the languages of their domains on a runtime that judges nothing, and lets a group answer a question without anyone handing over raw data."
+++

A working scientist spends a large part of each day on operations that are not research. These include choosing the application that can open a file, translating between formats, remembering where a result was saved and under what name, and reconciling two tools that disagree. The overhead grows when work is shared. To combine what two laboratories know, one of them usually has to send the other its data, and the provenance of each number (which file, which version, which script, which person) thins with every copy.

Buhera is an operating system built against that overhead, for research and nothing else. Its foundational document puts the thesis in one sentence. For research computing, where the universe of meaningful operations is far narrower than the universe of all computation, the application layer can be replaced by a blank screen and a cursor.[^thesis]

What sits behind the blank screen is the subject of this page. The system has grown in layers since its first prototype. Its reference design of December 2026, written to hold the whole together, describes it in a paragraph that names domain-specific languages (DSLs):

> Each person has one node. It knows where their data are and how each result was reached. It runs their work as modules written in DSLs on a causal runtime that judges nothing, and it keeps its record as its only memory. Enthalpy joins the nodes: a question leaves as an anonymous contract, each node answers only with the cells it can rule out, and what the project knows is what all the answers leave possible together.[^lead]

Each clause is machinery with a theory behind it. The theories are a decision rule with a proven error bound, a short theorem about exit codes, and kernel conservation laws checked on every operation. The last is a calculus of exclusion that the sibling page [Enthalpy](02-enthalpy.html) takes apart on its own. This page follows them from a single file on a single disk to a question answered by a group.

The names come from the eastern highlands of Zimbabwe. Buhera is a district; its people are the vaHera, who trace their origin to Guruuswa, literally *long grass*, a savannah with no landmarks. In the system, vaHera is the language, long-grass the TypeScript compilers, and the blank screen is Guruuswa.[^names] The code is public at [github.com/fullscreen-triangle/buhera](https://github.com/fullscreen-triangle/buhera).

## Eleven rules

The reference design opens with rules that every part obeys. When a new feature seems to need breaking one of them, the design says, either the feature is wrong or the rule needs the author's decision. They are worth reading first, because each later section is one of them made concrete.

| Rule | What it forbids |
|---|---|
| Buhera stores nothing. It knows where items are and how they were reached. | Copying datasets in. A file is tracked by its SHA-256 digest where it already is. |
| Raw data never leave a node. Only cells leave, within a policy and a budget in bits. | Any endpoint, page or export that carries a raw value of another holder. |
| The runtime judges nothing. Answers are judged where they are used. | Exit codes and verdicts inside dispatch; checking a module on the node that runs it. |
| The record is the only memory: append-only, content-addressed, never rewritten. | Mutable stores of results; caches taken as truth. |
| Standings are computed on every read and never stored. | A stored "answer" field. |
| An answer excludes. What is known is the intersection of everyone's answers. | Averaging or voting on values. |
| There is no coordinator. A contract closes when every member has rested on its current state. | A server-side job that decides an outcome or closes a contract. |
| A contract carries only the gap: item, respect, requirement. | An asker, a time, words, or a request for work. |
| Every module has a Rust and a TypeScript compiler, and the desktop decides which runs. | Features that only one side can run, without a note saying why. |
| Buhera answers its own contents without a model first. A model proposes and never determines. | Pages that fail when the model fails; a model's statement counted as witnessed. |
| Implemented natively. Other tools are specifications and fixtures. | Shelling out to other programs at run time. |

Several rules remove a component most systems treat as essential (stored answers, verdicts, a coordinator); the sections below show what takes its place.[^rules]

## A memory that only grows

### Files stay where they are

The first rule is the simplest to state and the one that shapes everything else. Buhera does not manage storage. A file enters the system's memory as a **document**: the SHA-256 of its bytes and the paths at which those bytes are found. The desktop application, Mozambique, opens a file for reading only, never writes to it and never copies it. Two copies with the same bytes are one document with two locations, and a file that moves keeps its identity. Everything computed about a file is stored beside it in the memory, keyed by the digest.[^track]

Data held elsewhere are declared as **sources**, by persistent identifier, in vaHera:

```aside A source declaration
A source is one line of vaHera: `source syngas-ethanol "Syngas to ethanol (StE): Rh-based catalysts" at hdl:21.11165/4cat/32ke-652w`. The command `resolve` reads what the repository says about the dataset (files, sizes, the checksums it states, the addresses to fetch from) and never the bytes. Five kinds of place are read: a Handle or DOI of a Dataverse dataset, a Zenodo record, a GitHub folder at a commit, any other https address of a file, and a folder on the local machine. `open` streams one file and checks it against the stated checksum as it passes; nothing is kept. `fetch` writes files into a piece of work only because that work asked for them, never overwrites, and deletes a file whose bytes do not match. By 30 November 2026 the author's declarations held 41 sources; 40 resolved, and one, in a repository Buhera does not read, was refused by name.
```

Readers turn held bytes into tables for the formats research datasets arrive in. A format with no native reader is named before any byte is read; a Python pickle is never opened, since opening one runs code.[^readers]

### Acts, not values

What Buhera keeps instead of data is a **record**: a JSON Lines file in which each line is one act, appended and never rewritten. Its module follows three manuscripts on individuation, and its vocabulary is precise.[^record]

- **An act excludes.** It records the values that remain for an item on a respect, two items told apart, an item placed inside or outside a name, an occurrence succeeded by another, or where an item is held. Every act has a holder and a method (recomputed, measured, stated by a source, derived, declared), and the method decides the item's ground.
- **A metadata pair** records content read at a stage by a holder. The content of an information item is its digest at a declared level. At `k0` it is the bytes, at `k1` the Resource Description Framework (RDF) graph up to renaming of blank nodes or a table's values, and at `k2` the ground statements.
- **A commitment** says that two names are the same, that a chain of occurrences is one thing over a set of respects, or that one name is nested in another. Acts can refute a commitment; no act confirms one. Each commitment is reported as refuted, contested, holding, exercised or idle.
- **Nothing is stored about a standing.** Whether two items are apart, which links of a chain an overlap witnesses, what a partition singles out: all are computed from the acts when asked, and can be asked of any earlier stage.

The position of an act in the file is its stage, and it has no decrement path. A correction is a further act. A file whose bytes have changed gives a second information item at the same location; the first is "not wrong, only no longer there", in the module's phrase.

Two runs on public catalysis datasets in the Repo4Cat repository show the record at work. Across six released versions of one dataset, it found a file name, `XPS-Pd-Pd.txt`, that held two different contents. On 92 gas chromatography–mass spectrometry (GC-MS) runs of a peroxygenase screening, `record identify` matched all 92 local files to items of version 1.0 by Message-Digest Algorithm 5 (MD5). The depositor's own table named 55 of them and none of the other 37. That gap was visible only because identity was decided by bytes rather than by file name.[^versions]

### How a value is decided

Above the record sits the structure that the README calls the only memory: the **propagation structure**, defined in the manuscript *Partitioned Ontological Depth Evidence Propagation Knowledge Graph Generation*. It is where the system decides what it may say.[^pds]

Each value is a node $(\text{record}, \text{slot})$ with a finite set of candidates, grouped into classes. One class is always $\bot$, "none of these". Evidence arrives as **observations**, each carrying one log-likelihood per candidate, and observations are never removed. Write $\ell_n(v)$ for the summed log-likelihood of candidate $v$ after $n$ observations, and score each class by its best member:

$$S_n(K) = \max_{v \in K} \ell_n(v), \qquad \ell_n(v) = \sum_{m=1}^{n} \log p_m(y_m \mid v).$$

The class with the largest score is the **leader**; the best other class is the **runner-up**; the **margin** is the difference,

$$\mu_n = S_n(K_\text{lead}) - S_n(K_\text{run}) \quad\text{(in nats)}.$$

A node then has exactly one of four statuses. With no observation it is **assumed**: only a completion value exists, never published. When a class other than $\bot$ leads by at least a threshold $\theta$, it is **solved** and its value is published. When $\bot$ leads by $\theta$, it is **declined**: the evidence favours none of the candidates, and nothing is published. Otherwise it is **undecided**.[^margin]

The whole guarantee lies in the choice of $\theta$. The repository states it as a theorem (the *anytime error bound*). If every observation model is correct, the probability that any node is ever published wrongly is at most $\alpha$, at every time at once. Statuses may therefore be recomputed whenever an observation arrives. The reason is a classical inequality, and the argument is short enough to give.

```aside Why a margin bounds the error at every time at once
Fix a node whose true value lies in class $T$, and one wrong candidate $w$. If the observation models are correct, the likelihood ratio $\Lambda_n = \prod_m p_m(y_m\mid w)/p_m(y_m\mid t)$ against the true candidate $t$ has expectation one at every $n$ and is a non-negative martingale. Ville's inequality bounds the chance that it *ever* reaches a level $c$: $P(\sup_n \Lambda_n \ge c) \le 1/c$. A wrong publication requires the wrong class to lead the true one by $\theta$ at some time, so $\log\Lambda_n \ge \theta$, which has probability at most $e^{-\theta}$. A union over the $|C|-1$ alternatives gives $(|C|-1)e^{-\theta}$ per node, and a union over nodes gives the sum of these allotments. This derivation is the book's reconstruction of the standard argument; the repository's tests check the allotments it implies.
```

For a catalogue that does not grow, with $A$ alternatives in total across all nodes, every node gets the same threshold,

$$\theta^* = \ln\frac{A}{\alpha},$$

and the allotments sum to $\alpha$. The paper's high-performance liquid chromatography (HPLC) experiment had $A = 336$ and $\alpha = 0.05$, which gives $\theta^* = 8.81$ nats; a test in the code checks exactly that value.[^thresh]

A desktop's memory, however, only grows. New nodes keep arriving, and $A$ is never known. The tempting fix, recomputing $\theta^*$ from the current size of the catalogue, does not give the guarantee: a node published early, at a low threshold, stays published. The memory therefore spends its budget on a schedule. The $i$-th node to enter, with $|C_i| - 1$ alternatives, gets

$$\theta_i = \ln\frac{(|C_i|-1)\,\pi^2 i^2}{6\alpha},$$

so that its allotment is $(|C_i|-1)\,e^{-\theta_i} = 6\alpha/(\pi^2 i^2)$, and the allotments of all nodes, ever, sum to

$$\sum_{i=1}^{\infty} \frac{6\alpha}{\pi^2 i^2} = \alpha,$$

by Euler's sum $\sum 1/i^2 = \pi^2/6$. The price of not knowing the future is $2\ln i$ nats on the $i$-th node: about 9.2 nats for the hundredth, 18.4 for the ten-thousandth. The repository's test sums the allotments of 200,000 nodes and finds $\alpha$ to within $10^{-5}$.[^thresh] The default rule is $\alpha = 0.05$ with growing spending.

```chart
{"caption": "The memory's threshold rule against its tempting alternative, for nodes with 1, 4, 9 and 335 alternatives. Top: the threshold $\\theta$ in nats against $\\log_{10}$ of the node's place in the memory. The growing rule climbs as $2\\ln i$; a fixed-catalogue threshold recomputed as the memory grows climbs as $\\ln i$. Bottom: the error budget spent by all nodes so far. Click **growing (the memory's rule)** in the rule bars: every curve flattens at 0.05. Click **fixed, recomputed as it grows**: the spending never stops, rising like $0.05\\ln i$ past any budget. Click an alternatives bar to see that the count of alternatives shifts the thresholds but not the budget.",
 "spec": {"version": "spectacular/v0", "data": {"url": "01-thresholds.csv"},
  "fields": {"log10_node": {"type": "quantitative", "title": "log10 of the node's place i"}, "theta_nats": {"type": "quantitative", "title": "threshold θ (nats)"},
             "alpha_spent": {"type": "quantitative", "title": "error budget spent"}, "node": {"type": "quantitative"},
             "rule": {"type": "nominal", "domain": ["growing (the memory's rule)", "fixed, recomputed as it grows"]},
             "alternatives": {"type": "nominal", "domain": ["1 alternatives", "4 alternatives", "9 alternatives", "335 alternatives"]}},
  "layout": {"columns": 2},
  "views": [
   {"id": "th", "type": "scatter", "title": "Threshold by place in the memory", "x": "log10_node", "y": "theta_nats", "color": "rule", "pointSize": 2.5, "height": 300, "span": 2},
   {"id": "sp", "type": "scatter", "title": "Error budget spent so far", "x": "log10_node", "y": "alpha_spent", "color": "rule", "pointSize": 2.5, "height": 260, "span": 2},
   {"id": "rule", "type": "bars", "title": "Rule", "field": "rule"},
   {"id": "alt", "type": "bars", "title": "Alternatives per node", "field": "alternatives"}]}}
```

The guarantee is conditional, and the README says so: a miscalibrated observation model loses the bound for the nodes it observes. The book's simulation below runs the margin rule with growing thresholds on 150 nodes per observer. Each node has four candidate values (0, 1.5, 3, 4.5) and "none of these"; in 85 % of nodes the truth is a candidate. Each step adds one measurement with unit noise. A calibrated observer uses the correct likelihood; an overconfident one believes its noise is 0.4; a biased one has the right width but reads one unit high without knowing it.

The calibrated observer published 126 values, all correct, declined 20 nodes whose truth lay outside the candidates, and left 4 undecided: no wrong publication. The overconfident observer did not publish wrongly either, but its too-sharp likelihoods let "none of these" win, and it declined 90 nodes whose truth was a candidate. The biased observer published 50 wrong values. A broken model can fail in either direction, and only one direction is caught by refusing.

```chart
{"caption": "The book's re-computation of the margin rule (not a repository result): 150 nodes per observer, 30 measurements each, growing thresholds with $\\alpha = 0.05$. The large view shows each node's margin as a fraction of its threshold after each measurement (capped at 3); a node is decided when it crosses 1. Click **calibrated observer**, then **published wrong** in the outcome bars: nothing remains. Click **biased observer** and **published wrong**: 50 nodes cross the line on a neighbouring value. Click **overconfident observer** and **declined, though a candidate**: margins race past the threshold towards *none of these*. Brush the histogram of the first decided step (31 = never) to compare how fast each observer commits.",
 "spec": {"version": "spectacular/v0", "data": {"url": "01-margins.csv"},
  "fields": {"step": {"type": "quantitative", "title": "measurements so far"}, "margin_over_theta": {"type": "quantitative", "title": "margin / threshold"},
             "margin_nats": {"type": "quantitative"}, "theta_nats": {"type": "quantitative"}, "node": {"type": "quantitative"},
             "first_decided_step": {"type": "quantitative", "title": "first decided at step (31 = never)"},
             "observer": {"type": "nominal", "domain": ["calibrated observer", "overconfident observer", "biased observer"]},
             "status": {"type": "nominal", "domain": ["undecided", "solved", "declined"]},
             "outcome": {"type": "nominal", "domain": ["published right", "published wrong", "declined rightly", "declined, though a candidate", "never decided"]},
             "truth": {"type": "nominal"}},
  "layout": {"columns": 2},
  "views": [
   {"id": "m", "type": "scatter", "title": "Margin as a fraction of the threshold", "x": "step", "y": "margin_over_theta", "color": "status", "pointSize": 1.6, "height": 340, "span": 2},
   {"id": "obs", "type": "bars", "title": "Observer", "field": "observer"},
   {"id": "out", "type": "bars", "title": "Outcome of the node", "field": "outcome"},
   {"id": "first", "type": "histogram", "title": "Step at which the node was first decided", "field": "first_decided_step", "bins": 31},
   {"id": "truth", "type": "bars", "title": "Where the truth lies", "field": "truth"}]}}
```

### Where published values go

A decided value is written into one of eleven named graphs, according to how it was reached. A stated value goes to `stated` if its node is solved with it and to `held` otherwise; a solved leader that no source stated goes to `derived`. The default graph, which a SPARQL Protocol and RDF Query Language (SPARQL) query reads, is the merge of `stated`, `supplied` and `derived`. The graphs `held`, `assumed` and `virtual` are kept but invisible to it. A declined node has no value in any graph.[^graphs] A value typed once into a spreadsheet thus never acquires, by repetition, the authority of a measurement.

### A worked example: one catalytic run

The first dataset read end to end was a run of a syngas-to-ethanol screening on rhodium catalysts, held in Repo4Cat. `mozambique read` reads every file once and builds a graph of what the dataset holds. For run 46 it printed a brief:

> The experimental design is Experiment (1, 2, 3, 4, 5, 6, 7) × Reactor (1, 2, 3, 4, 5): 35 combinations occur. Set once per Experiment: Temperature, Vflow. Set once per Reactor: Cat_loading, Cat_volume, Cat_weight. Under another name: X00MPV800.PV is Reactor; X10TIC500.TargetSP is Temperature.[^dino]

Each statement in that brief is derived by a named rule and its tests. A variable is set once per factor when one of its values goes with each of the factor's levels. A process tag is read by its ISA-5.1 letters. The stream with no catalyst is the bypass. The space velocity is the stream flow over the bed volume. Every node and edge of the reading says how it is known: `stated` by the repository or a document line, `derived` by a rule, or `missing`.

`mozambique describe` then individuates the run as records of NFDI4Cat's CoreMeta4Cat application profile, each value with its witness: the repository's metadata, the workbook (sheet, column, rows), or the documents (page and words). A claim drawn from a document is admitted only when its quoted words are in the document's text. When witnesses state different values for one slot, the slot is not published. It becomes a node of the memory, each value a candidate and each witness an observation, undecided until a further witness decides it. Run 46 left three such nodes open. One is whether the catalyst mass is in milligrams (the slides' table) or grams (their text). Another is whether the carbon monoxide (CO) and H₂ fractions are in volume percent (the documentation) or fractions (the values). The last is which of two flow controllers carries nitrogen and which argon.[^dino] Each is a margin of zero between two candidates. Each stays visible as a question rather than being settled by whichever file was read last.

## Modules, and the languages of their domains

Work in Buhera is written in the languages of the domains it belongs to. Among the registry's modules are a federated plan language from [hegel](https://github.com/fullscreen-triangle/hegel), a cut calculus for chemistry from [borgia](https://github.com/fullscreen-triangle/borgia) and a repository query language from [bloodhound](https://github.com/fullscreen-triangle/bloodhound). Others are the Turbulance runtime of [kwasa-kwasa](https://github.com/fullscreen-triangle/kwasa-kwasa) and languages for genomics, metabolic circuits and virtual mass spectrometry. The registry's catalogue lists 23 modules in five layers. The layers are general languages, domain calculi for the sciences, coordination (federated querying, allocation, scheduling), observation of software and repositories, and generation of DSL source by a model.[^catalogue]

Engines are vendored byte-exact at recorded upstream commits, adapters wrap the real interpreters rather than reimplementing them, and five conformance rules are checked by both the Rust and the TypeScript library.[^vendor]

The rule that every module should have two compilers, one in Rust and one in TypeScript, is stated as a goal and audited as a fact. The long-grass README lists the coverage plainly: apart from vaHera's idea declarations, held to the same fixtures by `buhera_vahera::ideas` and its TypeScript twin, no module has both an independent Rust and an independent TypeScript compiler. Thirteen modules are TypeScript only. Seven are Rust compiled to WebAssembly, so the same Rust code runs in the browser and Mozambique has nothing to choose between. Two are Rust reached remotely; one, vaHera itself, is Rust only.[^coverage]

```chart
{"caption": "The 23 modules of the registry catalogue, by binding. The matrix crosses each module's Rust binding with its TypeScript binding; no cell has two native compilers that are independent of each other, since the seven native-native modules are one Rust code base compiled to WebAssembly. Click **Rust, run in the browser as wasm** in the pairing bars: these seven are the first candidates for the portable-module rule. Click a layer to see how each part of the system is bound, and brush the strip to find the modules that emit the most kinds of output.",
 "spec": {"version": "spectacular/v0", "data": {"url": "01-modules.csv"},
  "fields": {"module": {"type": "nominal"}, "layer": {"type": "nominal", "domain": ["language", "science", "coordination", "observation", "generation"]},
             "rust": {"type": "nominal", "title": "Rust binding"}, "typescript": {"type": "nominal", "title": "TypeScript binding"},
             "pairing": {"type": "nominal", "domain": ["TypeScript only", "Rust, run in the browser as wasm", "Rust, reached remotely", "Rust only"]},
             "portable": {"type": "nominal"}, "upstream_engines": {"type": "quantitative", "title": "upstream engines"},
             "output_kinds": {"type": "quantitative", "title": "kinds of output"}},
  "layout": {"columns": 2},
  "views": [
   {"id": "mx", "type": "matrix", "title": "Rust binding × TypeScript binding", "x": "typescript", "y": "rust", "height": 240},
   {"id": "pair", "type": "bars", "title": "Compiler pairing", "field": "pairing"},
   {"id": "layer", "type": "bars", "title": "Layer", "field": "layer", "color": "pairing"},
   {"id": "out", "type": "strip", "title": "Kinds of output, by layer", "x": "output_kinds", "y": "layer", "color": "pairing", "pointSize": 6}]}}
```

### The portable module

A module that answers a question on someone else's machine raises a harder demand than a module that runs on its owner's. The reference design draws the line sharply. A module that answers a contract on another node must be WebAssembly that imports nothing (no clock, no files, no network), runs under a fuel limit, and is identified by the hash of its bytes. Every result it produces carries that digest. A native program runs only where it is installed and is declined elsewhere, with that reason. Installing is itself an act, and a holder's policy names whose installs it accepts.[^portable]

Three consequences follow for the registry. Every catalogue row gains a field saying whether the module is portable or native. A module's conformance cases are kept with it, so whoever uses a result can rerun them, but nothing runs them before answering, because answering is not judging. And a DSL script used to answer a contract is hashed by its text, so that its digest can travel on the answer exactly as a module's does.

## A runtime that judges nothing

### The node, and the absence of a plan

Conventional operating systems execute programs, and a program carries three assumptions so deeply embedded that they are rarely stated. Its control flow is a plan, fixed in advance by the code. Its termination is adjudicated by an exit code, zero for success and a taxonomy of non-zero values for failure. Its execution is repeatable, and a divergence between two runs is a bug. The manuscript on Buhera's runtime argues that these assumptions serve procedural computation well and computation organised as an *experiment* badly.[^ckg]

At a bench, a protocol is assembled from reusable steps and run to completion; an unexpected reading does not abort it but is written in the notebook, often as the most valuable result. Nobody expects two runs of an assay to give identical numbers; repeatability belongs to the protocol.

The runtime built on that model is a **causal knowledge graph** (CKG). Its unit of work is a node,

$$\nu = \bigl(\tau,\ \mathcal{C}(\nu),\ \mathcal{V}(\nu)\bigr),$$

where $\tau$ is the identity of a subtask, $\mathcal{C}(\nu)$ a finite *bag* of code chunks, each an executable realisation of $\tau$, and $\mathcal{V}(\nu)$ the values the node carries over time. The bag is essential. A subtask can be realised in more than one way (a chunk in one module's DSL, another in a second module's). These realisations are not competing candidates to be selected among: the runtime executes all of them. Two agents that reach the same subtask converge on one node, which accretes chunks and values from every agent that reaches it.[^ckg]

Modules interact with the graph through a closed vocabulary of four verbs: *identify* a node, *read* its values, *transform* internally, *emit* new values. There is no fifth verb. A module cannot ask the graph whether a value is correct, because correctness is not a property the graph represents.

### Edges are made by the run

An edge $u \to v$ in this graph means that a value emitted at $u$ was read by a module that then emitted at $v$. Such a relation exists only once the reading has happened, so the edge set is a product of a run, not an input to it. Two runs over the same nodes may induce different edges (Proposition *edge generation*). From this the manuscript proves its trajectory theorem: the trajectory of a run (the set of nodes across which information actually propagated) is not knowable before the run and not storable as a schedule. Membership at step $t$ depends on values present at $t$, which are the emissions of earlier steps, which depend on the trajectory up to $t-1$. The trajectory is the fixed point of a map that consults run-produced values at every step, so no evaluation is possible without executing the steps it depends on.[^traj]

In the manuscript's executable model, 36 runs over one six-node catalogue discovered 13 distinct trajectories.[^traj]

### No exit code

The central result is stated as a theorem and proved in a paragraph.

> **Theorem (no exit code).** The runtime cannot emit an exit code, because an exit code presupposes a comparison the runtime is structurally unable to make.

An exit code is a verdict, and to issue one the issuer must compare an achieved state with an expected one. The runtime's entire interface with meaning is the value collection $\mathcal{V}$; the graph has no verb for *expected* and stores no expectation. There is therefore no quantity the runtime could compute that would have the meaning of an exit code. Execution is defined as running every chunk in the bag,

$$\operatorname{exec}(\nu) = \bigl\langle \operatorname{exec}(c) : c \in \mathcal{C}(\nu) \bigr\rangle,$$

and nothing in that definition branches on the content of an emission. A chunk that throws produces a value, an error record, emitted onto the graph exactly as a number would be. The corollary is **run to completion**: the runtime does not halt on an unexpected result, and the report, not an exit code, is its output.[^noexit]

```pull
The absence of an exit code is not a missing feature but a deliberate refusal of the runtime to arrogate to itself a judgement that belongs only to a consumer.
```

Errors are not ignored; they are handled by whichever module reads them. The manuscript's validator measures what the refusal is worth. It sweeps linear chains of 4 to 32 nodes against an anomaly density from 0 to 0.5, placing a raising chunk every $\operatorname{round}(1/d)$ nodes, and counts how far each runtime gets. This runtime reaches every node in every cell of the sweep. A halt-on-error runtime completes a fraction that falls from 1.0 through 0.50, 0.27, 0.17 to 0.11 as the density rises. The book re-ran the validator's rule and reproduces those fractions.[^ckgval]

```chart
{"caption": "Run to completion against halt on error, from the rule of the CKG manuscript's validator, re-run here. Top: the fraction of the run completed against anomaly density, one point per chain length. Click **halt on error** in the runtime bars: the fractions fall to about a tenth at density 0.4 and above, where the first anomaly sits at the second node. Click **this runtime**: every point stays at 1. Brush the histogram of nodes recovered to find the long, dense chains where the difference is largest (up to 30 nodes).",
 "spec": {"version": "spectacular/v0", "data": {"url": "01-completion.csv"},
  "fields": {"anomaly_density": {"type": "quantitative", "title": "anomaly density"}, "fraction_completed": {"type": "quantitative", "title": "fraction of the run completed"},
             "chain_length": {"type": "quantitative", "title": "chain length (nodes)"}, "nodes_reached": {"type": "quantitative", "title": "nodes reached"},
             "anomalies": {"type": "quantitative"}, "nodes_recovered": {"type": "quantitative", "title": "nodes recovered over halt on error"},
             "runtime": {"type": "nominal", "domain": ["this runtime", "halt on error"]}},
  "layout": {"columns": 2},
  "views": [
   {"id": "f", "type": "scatter", "title": "Fraction completed against anomaly density", "x": "anomaly_density", "y": "fraction_completed", "color": "runtime", "pointSize": 5, "height": 280, "span": 2},
   {"id": "r", "type": "scatter", "title": "Nodes reached against chain length", "x": "chain_length", "y": "nodes_reached", "color": "runtime", "pointSize": 5, "height": 260},
   {"id": "rt", "type": "bars", "title": "Runtime", "field": "runtime"},
   {"id": "rec", "type": "histogram", "title": "Nodes recovered", "field": "nodes_recovered", "bins": 16, "span": 2}]}}
```

### Control at any depth, and reproducibility relocated

If the trajectory cannot be planned, control comes from an address scheme. Every element (module, node, chunk, value) has a hierarchical address $a = \langle a_1, \dots, a_k\rangle$, coarsest first: a short address names a whole standard setup, a long one a single step inside it. If $a$ is a prefix of $b$, the object named by $b$ lies within the region named by $a$. An edit at depth $k$ touches exactly the subtree beneath its prefix and nothing else (Proposition *prefix containment*). In a uniform tree of branching $b$ and depth $D$, the blast radius of an edit at depth $k$ is

$$r(k) = b^{\,D-k}$$

leaves: for $b = 4$ and $D = 5$, 256, 64, 16, 4 and 1 of the 1,024 leaves. The validator measures exactly these values.[^res] The standard setup that most people import untouched and the surgical design that one specialist rewrites step by step are one address space traversed to different depths.

```chart
{"caption": "Prefix containment, recomputed from the manuscript's model: address trees of depth 5 with branching 2, 3 and 4, and an edit at each depth $k$ along one path. Each point is a leaf, placed along the tree from left to right; its row is the depth of the edit. Click **b = 4** and then **touched**: the edited region narrows from a quarter of the tree at depth 1 to a single leaf at depth 5, and everything outside it is untouched. Click **b = 2** to see the same narrowing from half the tree.",
 "spec": {"version": "spectacular/v0", "data": {"url": "01-resolution.csv"},
  "fields": {"leaf_position": {"type": "quantitative", "title": "leaf, left to right across the tree"}, "edit_depth": {"type": "quantitative", "title": "depth of the edit k"},
             "branching": {"type": "nominal", "domain": ["b = 2", "b = 3", "b = 4"]}, "leaf": {"type": "nominal", "domain": ["touched", "untouched"]},
             "blast_radius": {"type": "quantitative", "title": "leaves touched (b^(D-k))"}, "fraction_touched": {"type": "quantitative"}},
  "layout": {"columns": 2},
  "views": [
   {"id": "t", "type": "scatter", "title": "Leaves touched by an edit at each depth", "x": "leaf_position", "y": "edit_depth", "color": "leaf", "pointSize": 2, "height": 300, "span": 2},
   {"id": "b", "type": "bars", "title": "Branching", "field": "branching"},
   {"id": "l", "type": "bars", "title": "Leaf", "field": "leaf"}]}}
```

Two runs are not expected to produce identical values: chunks may realise measurements that vary, and the trajectory is run-constituted. Reproducibility therefore moves from results to protocol. The runtime computes a **provenance fingerprint**, a SHA-256 hash over each node's address, subtask and sorted chunk names, plus the addresses a person edited; values never enter it. In the manuscript's model, three setups run 600 times each spread their results into distributions while each keeps one fingerprint. A second party reproduces a run by importing the same setups and editing at the same addresses, and expects not the same numbers but the same protocol.[^fp]

The Rust runtime, `buhera-ckg`, is 293 lines. It keeps no state of its own: each emission and each audit entry is a fact in the propagation structure, and the values a chunk reads are recomputed from those facts. Its fingerprint is identical to the browser twin's for the same protocol, which a test checks against a vector computed with the JavaScript code.[^ckgrust]

## The kernel and its conservation laws

Beneath the runtime is the kernel, with five subsystems inherited from the system's first design. They are a Categorical Memory Manager (CMM), a Penultimate State Scheduler (PSS), a Demon I/O Controller (DIC), a Proof Validation Engine (PVE) and a Triple Equivalence Monitor (TEM). Since December 2026 all five carry their theorems on live dispatch.[^kernel] Every operation is measured, checked by the PVE, committed, observed by the transport law and read by the PSS. Every 64 dispatches the TEM audits the log.

### Time as a count of decisions

The commit step carries the kernel's accounting, drawn from the manuscript *Computational Operations Equivalence*. Each operation has a weight $Q \ge 0$, the number of decisions it made. Committing it advances the kernel's count and its clock,

$$M_\text{after} = M_\text{before} + Q, \qquad t_\text{after} = t_\text{before} + \frac{Q}{f},$$

with $f$ a reference frequency (the code fixes $10^6$ decisions per categorical second). The manuscript states the relation $t = M/f$ as an operational definition (the *time-count identity*). Every procedure a kernel has for measuring elapsed time reduces to counting cycles of a reference oscillator. The elapsed time of a kernel operation therefore *is* its count over the frequency. Kernel time is then additive over non-overlapping operations and invariant under a change of oscillator, since the count is preserved.[^coe]

The log of operations is a hash chain. Its head starts at the SHA-256 of a fixed genesis string, and each committed operation replaces it by

$$h_{n} = \operatorname{SHA\text{-}256}\bigl(h_{n-1} \,\|\, \mathrm{id}_n \,\|\, M_n\bigr).$$

The TEM checks four invariants over the dispatch log, and each violation raises exactly one alarm. The invariants are that the count grows by exactly the operation's weight, and that the clock advances by $Q/f$ and continues from the previous event. The remaining invariants are that a replay of a pure operation commits the same $Q$ and the same identity, and that each event continues the log where the last ended, with the head recomputed. A truncated count breaks the chain, and with it the reproducibility of the log. The monitor observes; it never stops the kernel.[^tem]

```aside Three routes to one weight
The PVE measures every operation's weight by three independent routes. Route I is a residue: a counter incremented once per decision. Route II is confinement: the number of distinct partition cells the decisions landed in. Route III is a negation fixed point: each decision that eliminated alternatives extends a hash chain, and a negation operator walks the chain back, one elimination per step, verifying every link, until it reaches the genesis. A categorical operation has $Q_\text{I} = Q_\text{II} = Q_\text{III}$ (the *three-route equivalence*, COE Thm. 5). The routes diverge when an operation re-decides a cell it had already decided ($Q_\text{II} < Q_\text{I}$), counts a decision that had nothing to eliminate ($Q_\text{III} < Q_\text{I}$), or has an altered chain ($Q_\text{III}$ stops short). Such an operation is refused and its result discarded. All three routes run in debug builds; release builds run Route I only.
```

### Throughput, extinction and the load alarm

The second manuscript beneath the kernel, *The Universal Operating-System Transport Law*, treats a kernel as a stream of decisions sorted into classes. Let $\tau^{(ij)}$ be the mean lag of a class-$j$ decision that follows a class-$i$ one and $g^{(ij)}$ the coupling between the two classes, estimated from observed transitions. The law gives the steady-state inverse of the throughput (TP) in closed form,

$$\mathrm{TP}^{-1} = \frac{1}{N^2}\sum_{i,j=1}^{N} \tau^{(ij)}\, g^{(ij)},$$

each class pair contributing its lag weighted by how often it occurs. A content-addressed cache that answers by lookup makes two classes indistinguishable, so their lag is not small but absent and the term leaves the sum (*decision extinction*). The CMM keeps such a cache and records each extinction.[^utl]

The other consequence is a load indicator. The kernel assigns each decision class a phase by golden-angle spacing, $\varphi_c = 2\pi\,\{c \cdot 0.618\ldots\}$, and measures the **phase coherence** of the recent class series,

$$R = \Bigl|\, \tfrac{1}{n}\textstyle\sum_{m} e^{\,i\varphi_{c_m}} \Bigr|,$$

over a window of 256 dispatches. A series spread over many classes has low coherence; a series dominated by one class approaches 1. The transport law places regime boundaries at $R_b \in \{0.3, 0.5, 0.8, 0.95\}$, separating five regimes (turbulent, aperture-dominated, cascade, coherent, phase-locked), and predicts *critical slowing* near each boundary:

$$\tau_\text{relax}(R) = \frac{C_b}{|R - R_b|}.$$

The PSS raises a load alarm when $R$ comes within 0.02 of a boundary. Under its slack policy it dispatches the pending operation whose class keeps the predicted $R$ farthest from every boundary. It follows an aging rule so that nothing starves.[^pss] The kernel's conformance test compares the slack policy with first-in-first-out on a synthetic workload. At a utilisation of 0.57 the slack policy cut the 95th-percentile latency from 29.2 to 14.3 units, by 51 %, where the test requires at least 20 %.[^p95]

```chart
{"caption": "The scheduler's coherence estimator, computed with the kernel's own phases, boundaries and alarm distance on the book's class series: windows of 256 dispatches over 8 classes, in which a share $p$ of dispatches belong to one class and the rest are uniform. Top: coherence $R$ against that share, coloured by regime. Bottom left: the relaxation time $C/|R - R_b|$ on a log scale. Click **alarm**: the points cluster at the four boundaries, where relaxation diverges. Click a regime to see which mixtures of work produce it.",
 "spec": {"version": "spectacular/v0", "data": {"url": "01-coherence.csv"},
  "fields": {"share_one_class": {"type": "quantitative", "title": "share of dispatches in one class"}, "coherence_R": {"type": "quantitative", "title": "phase coherence R"},
             "log10_relaxation": {"type": "quantitative", "title": "log10 relaxation time (C = 1)"}, "distance": {"type": "quantitative"},
             "nearest_boundary": {"type": "nominal"},
             "regime": {"type": "nominal", "domain": ["turbulent", "aperture-dominated", "cascade", "coherent", "phase-locked"]},
             "alarm": {"type": "nominal", "domain": ["quiet", "alarm"]}},
  "layout": {"columns": 2},
  "views": [
   {"id": "rp", "type": "scatter", "title": "Coherence against the share of one class", "x": "share_one_class", "y": "coherence_R", "color": "regime", "pointSize": 2.5, "height": 300, "span": 2},
   {"id": "tau", "type": "scatter", "title": "Critical slowing", "x": "coherence_R", "y": "log10_relaxation", "color": "alarm", "pointSize": 2.5, "height": 260},
   {"id": "reg", "type": "bars", "title": "Regime", "field": "regime"},
   {"id": "al", "type": "bars", "title": "Load alarm", "field": "alarm", "span": 2}]}}
```

The DIC carries the last theorem: a column coupled to a query with strength $g$ behaves as a binary symmetric channel. A minimum coupling $g^*$ therefore implies a threshold $I^* = 1 - H_2\bigl((1-g^*)/2\bigr)$ bits, and only columns whose probed mutual information exceeds it are fetched in full.[^dic]

### What the kernel has not yet shown

The kernel passes 29 unit and 20 conformance tests, which follow the Python oracles' claims (their numbers differ because the random generators differ). The TEM's target of one microsecond per event is not met on the development laptop, which measures 3.6 to 5 µs on a processor without SHA instructions. The server's release figure has not been measured. And the browser's vaHera runs on a JavaScript port of the kernel, not on the Rust kernel.[^kernelopen] The CMM also still keeps its own address store rather than the propagation structure.

```aside The categorical substrate
The oldest layer of Buhera embeds every state in the unit cube $\mathbf{S} = (S_k, S_t, S_e) \in [0,1]^3$ with the product Fisher metric $ds^2 = \sum_i dS_i^2/[S_i(1-S_i)]$. On a ternary hierarchy of $N = 3^k$ leaves, the overview states, backward navigation reaches the root in $\log_3 N$ distance comparisons, against $\Omega(N)$ queries without a metric; its demonstration on 32 NIST compounds reports 100 % property retrieval. The overview predates the Rust workspace; the substrate now lives in the crate `buhera-substrate`, which the CMM's addresses still use.
```

## The conductor at the blank screen

The person's side of all this is a blank screen. Text in a DSL runs as written. Questions about Buhera's own contents are answered from its registries, with no model. Everything else goes to the **conductor**, which works in small steps and reads each result before the next. It has three tools. `run` executes a script in a module's DSL in the browser, laying its line in the causal graph. `ask_around` asks the registries, the person's own sources and the web in parallel and returns each reading with a standing. `read_page` reads a page a holder named.[^conductor]

Every claim in an answer carries a standing (determined, corroborated, contested, unconfirmed or open), and the conductor never fills a gap from memory. The rule that a model proposes and never determines is enforced in the memory itself. There a personal model may *propose* a candidate, which is kept in the `virtual` graph. It may also *observe* a node with likelihoods, which the margin weighs against every other observation. In neither role does it decide a value.[^models]

The web and the literature are asked through folly, the search engine of [graffiti](https://github.com/fullscreen-triangle/graffiti). A test on 9 December 2026 asked for the turnover frequency of rhodium catalysts for syngas to ethanol. The one explicit value in the literature it reached, 493 h⁻¹, was found in two reviews and correctly reported as belonging to CO₂ hydrogenation, not to syngas.[^folly] A search takes one to two minutes.

## From one node to a group

### Enthalpy inside Buhera

Everything so far happens on one person's node. The reference design's second half joins the nodes through **Enthalpy**, the coordinator-free calculus that the [next page](02-enthalpy.html) treats in full. Its vocabulary has eight words. An *item* is an individuated thing with an Internationalized Resource Identifier (IRI); a *respect* is a schema slot with its unit and a grid of cells; a *position* is one item on one respect. A *holder* is an account and its one node; an *act* is a signed record entry (`within`, `decline`, `rest`, `commit`, `apart`, `install`). A *standing* is what all acts on a position leave, computed on read. A *contract* is a file holding an item, a respect and a requirement, named by its hash. A *rest* means "I looked at this state and have nothing to add".[^eight]

The fit with the single node is close. Enthalpy's act file, like Buhera's record, is appended lines identified by the SHA-256 of their canonical JSON and merged as a set; its `commit` and `apart` acts are Buhera's commitments. A contract arriving at a node becomes a CKG node whose subtask is the position and whose bag holds every chunk that emits the respect. And both halves judge nothing where an answer is produced: judgment happens once, where it is used.[^fit]

The schema is the one thing every node must share. A respect is a profile slot with a quantity kind, a unit, a grid of cells and a floor. The reference example is a retention factor from 0 to 20 in steps of 0.05, 400 cells. Buhera reads its application profiles natively, pinned by digest: CoreMeta4Cat, Voc4Cat and two profiles built on the Data Catalog Vocabulary Application Profile (DCAT-AP), Chem-DCAT-AP and DCAT-AP+. The respects of a catalysis project therefore come from NFDI4Cat's own schemas. A respect a node does not know is rejected by every node.[^semantics]

### The release boundary

Raw data never leave a node. What leaves is acts, and every act passes a **release boundary** first. A holder's policy names, for each respect, whether acts on it may leave at all (a respect not named never leaves) and how coarsely. A reading may be widened to blocks of cells, or to named groups. The policy also names a budget in bits per item. The bits an item has disclosed are computed from the intersection of every act the holder has released on it:

$$b = \log_2 \frac{|\text{grid}|}{|\text{cells still possible}|}.$$

Three cells left of 400 is 7.06 bits; one exact cell is 8.64. An act that would take an item past its budget is not released; the holder declines with the reason instead. An act that would exclude nothing new is declined as already released. A budget never comes back, because released acts are never withdrawn.[^release]

The budget makes repeated questions safe: however many slightly different contracts are asked, the intersection of everything released stays bounded.

```chart
{"caption": "One holder's twelve successive readings of a compound's retention factor (400 cells), each computation narrower than the last, passed through the release boundary under four policies; the readings and policies are the book's illustration, the boundary's rules are the reference implementation's. The large view shows the bits disclosed about the item after each reading. Click **6 bits, exact cells**: after the eighth reading every further act is declined as over budget, and the disclosure stops at 5.18 bits. Click **8 bits, blocks of 20 cells**: widening to blocks makes four readings exclude nothing new, and the item never gets below 20 cells. Click a decline in the outcome bars to see which readings each policy stopped.",
 "spec": {"version": "spectacular/v0", "data": {"url": "01-release.csv"},
  "fields": {"reading": {"type": "quantitative", "title": "reading (in order)"}, "bits_disclosed": {"type": "quantitative", "title": "bits disclosed about the item"},
             "reading_cells": {"type": "quantitative", "title": "cells in the reading"}, "released_cells": {"type": "quantitative"},
             "bits_this_act": {"type": "quantitative", "title": "bits the act would add"}, "cells_left": {"type": "quantitative", "title": "cells still possible"},
             "policy": {"type": "nominal", "domain": ["no budget, exact cells", "7 bits, exact cells", "6 bits, exact cells", "8 bits, blocks of 20 cells"]},
             "outcome": {"type": "nominal", "domain": ["within act released", "decline: over budget", "decline: excludes nothing new"]},
             "budget_bits": {"type": "nominal"}},
  "layout": {"columns": 2},
  "views": [
   {"id": "b", "type": "scatter", "title": "Disclosure after each reading", "x": "reading", "y": "bits_disclosed", "color": "outcome", "pointSize": 6, "height": 300, "span": 2},
   {"id": "p", "type": "bars", "title": "Policy", "field": "policy"},
   {"id": "o", "type": "bars", "title": "What left the node", "field": "outcome"},
   {"id": "c", "type": "scatter", "title": "Width of the reading against what remains possible", "x": "reading_cells", "y": "cells_left", "color": "policy", "pointSize": 5, "height": 260, "span": 2}]}}
```

### How one question travels

The reference design follows one question from words to a standing, naming the part of the system that carries each step.[^route]

1. **The asker's AI finds a gap.** It reads the question in words and maps it to positions in the schema. It sees the question, the schema and item names, never data, and it answers what it can from its own node first.
2. **One contract per gap.** Item, respect, requirement, named by its hash. The words stay in the asker's private record.
3. **The service publishes it** in the next batch, in random order, with no sender stored.
4. **Every node dispatches it** as a CKG node whose subtask is the position, with a bag of every chunk that emits the respect. Emissions go to the record.
5. **The boundary decides.** Cells within policy and budget become a signed `within` act carrying the module or script digest and the provenance fingerprint. Otherwise the node writes a `decline` with its reason, or a `rest`.
6. **The asker judges and builds.** The standing is computed from all acts. The asker's AI reruns module cases, compares answers, leaves some out, and builds what it needs; its use is a reader edge in its own causal graph.

```chart
{"caption": "One contract's path through six nodes, as rows passing from step to step (the route of the reference design; the six holders and their policies are the book's illustration). Each holder's row runs from the private question to a standing; the width of a flow is the number of holders on it. Click **release boundary** in the graph: only the flows that leave it cross a node's edge, and only as acts. Click **holder E** in the holder bars: with no chunk that emits the respect, it rests without reaching the boundary. Click a decline in the outcome bars to follow the holders whose policy stopped the answer.",
 "spec": {"version": "spectacular/v0", "data": {"url": "01-route.csv"},
  "fields": {"source": {"type": "nominal"}, "target": {"type": "nominal"}, "holder": {"type": "nominal"},
             "chunk": {"type": "nominal", "title": "chunk on the holder's node"},
             "outcome": {"type": "nominal", "domain": ["within act", "decline: over budget", "decline: respect not released", "rest"]},
             "leaves_the_node": {"type": "nominal", "title": "crosses the node's edge", "domain": ["no", "yes"]}},
  "layout": {"columns": 2},
  "views": [
   {"id": "g", "type": "layers", "title": "From the question to the standing", "source": "source", "target": "target", "height": 380, "span": 2},
   {"id": "h", "type": "bars", "title": "Holder", "field": "holder"},
   {"id": "o", "type": "bars", "title": "What the holder released", "field": "outcome"},
   {"id": "c", "type": "bars", "title": "Chunk that answered", "field": "chunk"},
   {"id": "l", "type": "bars", "title": "Crosses the node's edge", "field": "leaves_the_node"}]}}
```

Closure needs no coordinator. A `rest` names the digest of the state it looked at (the acts on the position and the relevant module installs, not the rests). A new act changes the digest, every rest goes stale, and every member looks again; a rest carries no time, so the same rest written twice is one act. A contract closes when every member has rested on its current state.[^closure]

The reference implementation's evidence, at the commit the design was written against, is a six-node demonstration. It reaches a fixed point in three rounds with all six contracts closed, 47 of 47 tests passing, and identical standings from its Python and Rust code. A synthetic record of 200,000 acts gave its standings in 34 s, from one untuned run.[^ref] That implementation is the oracle. The design rebuilds Enthalpy's node side natively in Buhera's Rust and TypeScript, as a new crate. It keeps the Python package as the reference the rebuild is tested against.

### Witnesses from the physical world

Three of the author's other systems read physical imprints (wearable recordings, audio, video) and report bands. None can prove who is signing in, since a replayed recording carries every imprint, so the design keeps them out of sign-in. It makes them witnesses for Enthalpy: each reading is a band, so it becomes a `within` act directly, and each missing value has a reason that maps onto a `decline`. Each finding also names its chain parts (sensors, microphone, room, mains supply, camera, light), and corroboration should count only holders whose chains are disjoint, the design's proposed remedy for the overconfident holder discussed below.[^witness]

## Accounts, devices and what is trusted

An account is a holder, with one node. Devices are screens onto it and never release anything themselves. The reason is arithmetic: if every device were a node, two offline devices could each stay within an item's budget and together exceed it. Releases happen in one place only, the account's node.[^devices]

A node runs either on the person's own machine, inside the Mozambique desktop, or on the public service at buhera.groupbench.com, for people with only a browser. While the desktop sleeps, the web shows the node's last state read-only and its contracts wait. Hosting means trusting the operator, and the sign-up page must say so. For a hosted holder the service is the one home, encrypted at rest; for a desktop holder it keeps nothing durable, so it never becomes a second, competing home.

```aside The trust model in outline
- **Identity.** Sign-up by invitation: the invited person chooses a password, hashed with argon2id, and may add passkeys (WebAuthn); sessions can be listed and revoked one by one.
- **Signatures.** An account key certifies a key for each device, and every act is signed by a device key with its certificate. Revoking a device is itself an act, and the transport refuses anything that device signs afterwards.
- **What is append-only.** The record on each node and the acts in each project place. Deleting an account removes its hosted home, but acts already released stay in the project places, and the sign-up page says so.
- **What never leaves a node.** Raw data, the words of the holder's own questions, its readings, its causal-graph emissions, its schedule runs and its sign-ins. Only acts that passed the release boundary leave, as signed copies carrying cells instead of values.
- **What the service does not know or decide.** Contracts are published in batches with no sender kept, and intake limits are reset counters, not logs. The service never closes a contract or computes an outcome.
```

The design's threat table ends each row with what remains after the defence. Many fine contracts over related items can reveal more than one item's budget allows, until group budgets exist. A lost device has still released what it signed before revocation. A hosted holder trusts the operator. A module author can produce wrong results, judged where used, but cannot run harmful code elsewhere. And anyone watching traffic learns what no batching hides: that a gap exists, so someone is working on it.[^threats]

A scheduler does the waiting for hosted holders who are not there: after each published batch it dispatches new or changed contracts and releases, declines or rests on their behalf. Each run is its own process confined to one account's home and projects, under quotas, and is itself a record entry. The design keeps this ordinary job scheduler separate from the kernel's PSS; nothing in it depends on the kernel's theorems.[^sched]

## A first group: one works, one validates

The first collaboration designed on the system is a group of two: one member who works and one who validates. An earlier desk for the same pair failed because it had to be installed; in Buhera it is reached from the web. Its one rule: every statement is either witnessed, by a link pinned to a commit, or open, with where the answer would be.[^group]

What is new is validation as an act. On any statement the validator answers **holds**, **does not hold, because …**, or asks a **question**; each answer is a hash-chained act in the group's record, and a dispute appears on the working member's screen. The validator's node reads the group's material and runs nothing on the other member's machine. To rerun code from a repository at the commit a document names, the validator queues a job that runs in the validator's own session on an institutional compute cluster.

At the date of the design, 76 items of material had been published, each linked to its file at a commit. Validation acts, threads and the queue were built, the queue not yet run on the cluster itself, and the validator's sign-in was still to come.

## Gaps the design names

The reference design lists the gaps in its own theory that must close before real data go in. They are reproduced here because they mark where the system's guarantees stop.

| Gap | Why it matters | Remedy proposed |
|---|---|---|
| One overconfident holder | *Contested* shows only when the intersection of answers is empty. An interval that is too narrow can shrink the intersection to a wrong cell that still reads *determined*. | A track record per holder, shown beside each act; projects may require *corroborated*; count only holders with disjoint chains. |
| Budget per item only | Many fine contracts over related items can reveal more than any single budget allows. | Budgets over groups of items (a compound family, a whole project), counted the same way. |
| Flooding | Every node must look at every contract. | Limits at the mixer's intake. |
| A sleeping desktop holder | Closure waits for every member, so one closed laptop holds every contract open. | Undecided: a per-project wait, after which the outcome reads "open, waiting for N" rather than a guess. |
| Node side only in Python | The rule against run-time dependencies on other tools. | A native crate in Rust with a TypeScript twin; Python as oracle. |
| Never run between machines | The demonstration ran six nodes in one folder on one machine. | The tenth build phase runs it with invited people. |

The first gap is the group-scale counterpart of the overconfident observer above. One node's memory has a "none of these" class to fall back on; a group's intersection has none, and a narrow wrong interval is simply intersected with the rest. Calibration of holders is the open problem of the joining calculus.[^gaps]

## Current state

The reference design closes with a status table of 26 parts. Fifteen are built, four partly built, and seven are new: designed, with a test that will say when they pass, and not yet written.

```chart
{"caption": "The 26 parts of the complete system and their state on 9 December 2026, from the reference design's status table; the grouping into areas is the book's. Click **new** in the state bars: the unbuilt parts are the joining machinery (device keys and signed acts, projects, hosted homes, the contract mixer, the bridge from contracts to the causal graph, the project pages, Enthalpy's native node side). Click **built** to see that the single node (sources, record, registry, runtime, kernel, conductor, accounts) is in place. Click an area in the matrix to see one part of the system alone.",
 "spec": {"version": "spectacular/v0", "data": {"url": "01-status.csv"},
  "fields": {"part": {"type": "nominal"}, "state": {"type": "nominal", "domain": ["built", "partly built", "new"]},
             "area": {"type": "nominal", "domain": ["sources and record", "semantics", "modules and runtime", "conductor", "accounts and devices", "hosting", "enthalpy", "pages", "first group"]},
             "phase": {"type": "nominal", "title": "build phase"}},
  "layout": {"columns": 2},
  "views": [
   {"id": "s", "type": "bars", "title": "State", "field": "state"},
   {"id": "a", "type": "bars", "title": "Area of the system", "field": "area", "color": "state"},
   {"id": "m", "type": "matrix", "title": "Area × state", "x": "state", "y": "area", "height": 320, "span": 2},
   {"id": "p", "type": "bars", "title": "Build phase that delivers the part", "field": "phase", "span": 2}]}}
```

The build order runs in ten phases, each finished only when its test passes in the installed desktop with a real home and on the public service. A development server on a scratch home does not count.[^phases]

| Phase | Work | Passes when |
|---|---|---|
| 1 Service | The public name, served over HTTPS | The public name answers, plain HTTP redirects, both services answer behind it |
| 2 Accounts | Invitation sign-up, passkeys, recovery codes, session rows, audit, rate limits | One person signs in on two devices, sees both sessions, and revokes one from the other |
| 3 Native Enthalpy | Acts, policy, release, contracts, rests, standings, outcomes in Rust and TypeScript | The reference demonstration gives the same standings as the Python package, and its 47 tests pass as fixtures |
| 4 Signed acts | Account and device keys, a signature on every act, revocation as an act | An act with a forged holder or a revoked device is refused everywhere |
| 5 Projects | Membership, a schema of respects per project, places served to members only | A non-member is refused a place; a member sees its contracts and acts |
| 6 Hosted nodes | Encrypted homes, scheduler rounds, the contract mixer, quotas | Six hosted accounts reproduce the demonstration's fixed point with nobody signed in, and the mixer holds no sender |
| 7 Runtime bridge | A contract becomes a CKG node; acts carry module digest and fingerprint | A contract on a respect computed from the syngas-ethanol source releases an act whose digest and fingerprint match a rerun |
| 8 Pages | Account, projects, policy and schedule pages | Strips, contract matrix and disclosure meter draw from a live project |
| 9 Personal AI | Words to positions, mechanically first; a model sees schema and item names only | A question maps to a position with no model when its words match the schema |
| 10 First project | Invited people, real data, at least two machines | Contracts close without a coordinator across machines, and no raw value appears in any place |

Phases 1 and 2 are done. The single node is the working system today: sources by digest, the append-only record, the propagation structure, the module registry, the runtime, the kernel and the conductor. The joining of nodes is designed, specified to the test and demonstrated on one machine in its reference implementation, but not yet built into Buhera. It has not yet been put to people with real data on separate machines.

Buhera is given, for now, to selected people who will use it and say where it breaks. The author can be contacted through this portfolio.

## The installer

The download at the top of this page is the Windows installer, an Inno Setup 6 package built by a script in the repository. It is not code-signed, so Windows SmartScreen may stop it with "Windows protected your PC"; choosing **More info** and then **Run anyway** continues. Its script sets out what it does:[^iss]

- It installs for the current user, without administrator rights, into `%LOCALAPPDATA%\Programs\Buhera OS`.
- It carries the desktop already built, the packages the desktop runs on and the Node.js runtime it was built with. The computer needs nothing else: no Node.js, no Rust and no copy of the repository.
- It installs Buhera OS's commands and adds them to the user's `PATH`. `mozambique` follows the lineages of ideas across a person's work, `sweep` shows what takes disk space, and `buhera-pair` pairs the computer with an account. `buhera-repl` runs vaHera interactively on the Rust kernel, and `buhera-demo` is the kernel's end-to-end demonstration.
- It then installs **Mozambique**, the desktop application, with shortcuts in the Start menu and on the desktop. Mozambique starts the desktop's server on the computer itself, on 127.0.0.1 only, and opens it in its own window; closing the last window stops the server.

Before anything is packaged, the build looks for every secret value of the machine that built it, such as model keys and tokens, in every file of the package. It refuses to package if one is found.[^build]

Mozambique signs in to the public service with the account an invitation made. Model keys are added on the blank screen and stay on the computer. Running a newer installer replaces the programs and keeps the settings. To uninstall, remove **Buhera OS** under Settings → Apps; the uninstaller stops Mozambique first and leaves its settings, logs and the window's sign-in in `%LOCALAPPDATA%\Mozambique`. No installer for macOS or Linux is offered yet.

[^thesis]: buhera `docs/overview.md`, §1.2 "The Thesis".
[^lead]: The reference design "Buhera complete" (8–9 December 2026), opening paragraph; written against the repository's `gateway` branch at `2fec90d`.
[^names]: buhera `docs/overview.md`, §1.3 "Buhera, vaHera, Guruuswa"; `long-grass/README.md`.
[^rules]: Reference design, section "Eleven rules every part obeys", with each rule's source and date.
[^track]: buhera `mozambique/README.md`, "Files stay where they are"; `README.md`, "Memory".
[^readers]: buhera `mozambique/README.md`, "Sources: data held elsewhere"; `mozambique/src/source.rs`, `mozambique/src/readers.rs`.
[^record]: buhera `mozambique/src/record/mod.rs`, module documentation, which maps the statements of *Individuation by Exclusion*, *Significant Structured Descriptive References* and *Relational Partitioning Chains* onto its types; `mozambique/README.md`, "The record: what Buhera keeps instead of data".
[^versions]: buhera `mozambique/README.md`, "The record", paragraphs on `record versions` and `record identify` (Repo4Cat datasets `hdl:21.11165/4cat/arp5-s69r` and `hdl:21.11165/4cat/2e4k-8yk1`).
[^pds]: buhera `README.md`, "Memory"; `mozambique/README.md`, "How a value is decided", which maps each definition of the manuscript onto a type.
[^margin]: buhera `mozambique/src/margin.rs` (`assess`, `Status`): a class scores as its best member; ties are broken by class order and give a margin of 0.
[^thresh]: buhera `mozambique/src/threshold.rs`: `catalogue` ($\ln(A/\alpha)$, test `catalogue_threshold_matches_the_paper`, 8.8128 nats for $A = 336$) and `growing` (test `growing_thresholds_spend_alpha_exactly`, 200,000 nodes).
[^graphs]: buhera `mozambique/README.md`, "How a value is decided", last two paragraphs, and "Personal models".
[^dino]: buhera `mozambique/README.md`, "The first reading" and "The description" (Repo4Cat dataset `hdl:21.11165/4cat/32ke-652w`, run 46); the rules are in `mozambique/src/reading.rs`, `catalysis.rs` and `describe.rs`.
[^catalogue]: buhera `docs/specifications/registry/catalogue.json`: 23 modules, 16 DSLs, five layers.
[^vendor]: buhera `README.md`, "Build and test" (`vaHera/scripts/vendor-sync.mjs --check`); reference design, section "Modules and DSLs".
[^coverage]: buhera `long-grass/README.md`, "Coverage".
[^portable]: Reference design, section "Modules and DSLs", "What enthalpy adds: the portable module" and "Consequences for the registry".
[^ckg]: buhera `docs/publications/long-grass/causal-knowledge-graph-runtime/causal-knowledge-graph-runtime.tex`, §1–2, Def. *node*, Remark *convergence, not authorship*, and §3.3 "Node-Module Interface".
[^traj]: Same manuscript, Prop. *edge generation*, Def. *trajectory*, Thm. *trajectory emergence*, and the caption of the figure *panel_trajectory* (validation `trajectory_emergence.py`).
[^noexit]: Same manuscript, Def. *node execution*, Thm. *no exit code*, Cor. *run to completion*, Remark *where errors are handled*.
[^ckgval]: Same manuscript, figure *panel_completion*; `validation/run_to_completion.py` and `validation/results/run_to_completion.json`. Re-run by the book in `stories/products/scripts/01-runtime.py`.
[^res]: Same manuscript, §5, Def. *resolution*, Prop. *prefix containment*, figure *panel_resolution*; `validation/resolution_control.py`.
[^fp]: Same manuscript, §6, Prop. *intended non-determinism* and figure *panel_nondeterminism* (600 runs per setup); `validation/ckg_runtime.py`, `provenance_fingerprint`.
[^ckgrust]: buhera `kernel/README.md`; `kernel/crates/buhera-ckg/src/lib.rs` and `tests/runtime.rs`; reference design, section "The causal runtime".
[^kernel]: buhera `kernel/crates/buhera-kernel/src/lib.rs`, crate documentation; reference design, section "The kernel".
[^coe]: buhera `docs/publications/long-grass/computational-operations-equivalence/computational-operations-equivalence.tex`, Thm. *time-count identity*, Cor. *kernel-time invariance*, Thm. *kernel-time linearity*; `kernel/crates/buhera-kernel/src/tem.rs` (`F_REF`).
[^tem]: buhera `kernel/crates/buhera-kernel/src/tem.rs`, module documentation and `log_head`; `pve.rs`, module documentation (three routes).
[^utl]: buhera `docs/publications/long-grass/os-throughput-law/universal-os-transport-law.tex`, Thm. *Universal OS transport law*, Thm. *decision extinction*, Cor. *cache hit speedup*; `kernel/crates/buhera-kernel/src/law.rs`, `cmm.rs`.
[^pss]: Same manuscript, Thm. *regime boundaries* and Thm. *critical slowing*; buhera `kernel/crates/buhera-kernel/src/law.rs` (`REGIME_BOUNDARIES`, `REGIMES`, `class_phase`, `phase_coherence`, `relaxation_time`) and `pss.rs` (`COHERENCE_WINDOW` = 256, `ALARM_DISTANCE` = 0.02).
[^p95]: Reference design, section "The kernel"; buhera `kernel/crates/buhera-kernel/tests/conformance.rs`, test `phase4_slack_scheduling_cuts_tail_latency_by_20_percent_against_fifo`.
[^dic]: buhera `kernel/crates/buhera-kernel/src/dic.rs`, module documentation.
[^kernelopen]: Reference design, section "The kernel", closing note; buhera `kernel/README.md`, "Memory".
[^conductor]: Reference design, section "The conductor".
[^models]: buhera `mozambique/README.md`, "Personal models".
[^folly]: Reference design, section "The conductor", note on folly (test of 9 December 2026).
[^eight]: Reference design, section "Enthalpy", tables "Eight words" and "Standings and outcomes".
[^fit]: Reference design, sections "The record is the memory", "The causal runtime" and "How one question travels".
[^semantics]: Reference design, section "Semantics"; buhera `mozambique/profile/`.
[^release]: Reference design, section "Enthalpy", box "The release boundary"; the Enthalpy reference implementation's release module, whose rules the figure follows.
[^route]: Reference design, section "How one question travels through the complete system".
[^closure]: Reference design, section "Enthalpy", box "Closure without a coordinator".
[^ref]: Reference design, section "Enthalpy", note on the reference evidence.
[^witness]: Reference design, section "The imprint readers are witnesses for enthalpy, not ways to sign in" (decided 8 December 2026).
[^devices]: Reference design, sections "Devices" and "Accounts and profiles".
[^threats]: Reference design, section "Who could try what, and what stops them".
[^sched]: Reference design, section "The scheduler".
[^group]: Reference design, section "The first group" and its build table (steps G1–G6).
[^gaps]: Reference design, section "Gaps in the theory to close before real data go in".
[^phases]: Reference design, sections "Build order" and "What is built and what is new".
[^iss]: buhera `mozambique/launcher/package/buhera-os.iss`; `mozambique/launcher/src/main.rs` (`install`, `uninstall`).
[^build]: buhera `mozambique/launcher/package/build-installer.ps1` and `check-secrets.mjs`.

+++
title = "Duramazwi"
tagline = "A Shona dictionary written in Shona."
division = "information"
label = "Monolingual lexicography"
field = "Monolingual lexicography"
family = "language"
card = "A Shona dictionary written in Shona: each entry is a concept set apart from its siblings by witnessed features; a model only proposes, the corpus and speakers decide."
dek = "Duramazwi defines every Shona word in Shona, by the smallest set of witnessed contrasts that sets it apart from its neighbours. A language model proposes distinctions and definitions; corpus statistics and native speakers decide them; nothing is published that the evidence of the current build does not carry."
+++

*Duramazwi* is the Shona word for a dictionary, literally a store of words. Most Shona dictionaries in print are bilingual: a headword, a part of speech and an English gloss. A gloss explains a word by pointing at another language, and so it inherits that language's distinctions. Shona sorts animals, kinship, cattle and the verbs of motion differently from English, and its verbs carry their own grammar of causation in a suffix. A monolingual dictionary has to say what a word *is* in Shona's own terms, using only Shona words.

The project behind [duramazwi.groupbench.com](https://duramazwi.groupbench.com) attempts this with a rule taken from classical definition. An entry is a *concept*, and it is defined by the smallest set of features that separates it from its siblings: genus and differentiae. The rule is made strict in two ways. Every feature must be **witnessed**, read from a passage of real Shona text or supplied by a native speaker. And no machine writes a value. A language model may propose a distinction, a definition or a new word, but each proposal is tested again against the corpus on every build. It is kept as a *virtual* proposal until the evidence carries it.

There are two documents to read side by side. The first is a build plan, the *Shona Dictionary Pipeline*: eight stages and some fifty components, a statistical decision rule with error bounds, a human review process and a cost model.[^plan] The second is the repository, which has built a working subset of that plan and replaced several of its central mechanisms with others. This page takes both apart: the plan's theory with its arithmetic, then what runs today on a sample corpus of 844 independent passages, with its numbers, and where the two differ.

## Four principles

The plan opens with four principles, and everything after them is their consequence.

| Principle | What it requires |
|---|---|
| **Proposals, not values** | Model output stays in a *virtual stratum*. A feature's evidence moves only through witnessed passages and human judgments. |
| **Negations need a + letter** | A *chisina* clause ("which has no …") is rendered only where every excluded sibling carries a competing value. Absence is never written as a fact. |
| **One edition, one key** | The edition's key κ is the SHA-256 of the corpus files, the proposals, the program and the threshold rule. Every edit is a new stage. |
| **No foreign word, enforced** | Every token of every definition must lemmatise into the native defining vocabulary, or the build fails. |

The second principle carries the most weight in practice. A definition that says a pig "does not give drinkable milk" is a claim about every sibling it excludes. The plan allows it only where the corpus or a speaker positively attests the competing value for each sibling, so that *not* is witnessed by contact rather than inferred from silence. The same distinction between exclusion by contact and exclusion by absence runs through the author's other systems, among them [Folly](04-folly.html), whose refined layer marks the two with the letters + and −.

## The plan, stage by stage

The plan's flow diagram has eight stages and two loops that run all the time. In the *generation loop* the system steers to the least-determined concept, asks for or reads distinctions, admits them and updates statuses. In the *review loop*, failures, suspect entries and near-threshold features go to human reviewers, whose judgments return as observations. Each component is labelled by who decides at that step: fixed by hand, deterministic computation, the language model (which only proposes), human work, or storage.

```chart
{"caption": "The plan's components, each drawn from its main upstream component, and marked by what the repository holds today (this book's reading of the code: built, built differently, partial, or plan only). Click a stage in the matrix to see its components in the graph; click a status to find which parts of the plan are running. Seventeen of the 51 components are still plan only; eleven run under a different mechanism from the one the plan specifies.",
 "spec": {"version": "spectacular/v0", "data": {"url": "11-plan.csv"},
  "fields": {"source": {"type": "nominal"}, "target": {"type": "nominal"},
             "stage": {"type": "nominal", "domain": ["0 Foundations", "1 Corpus", "2 Lexicon induction", "3 Generation loop", "4 Evidence and status", "5 Definition assembly", "6 Human review", "7 Storage and publishing"]},
             "status": {"type": "nominal", "domain": ["built", "built differently", "partial", "plan only"]},
             "decided_by": {"type": "nominal", "title": "who decides", "domain": ["fixed by hand", "deterministic", "language model", "human work", "storage"]}},
  "layout": {"columns": 2},
  "views": [
   {"id": "flow", "type": "layers", "title": "The plan's components", "source": "source", "target": "target", "span": 2, "height": 560},
   {"id": "mx", "type": "matrix", "title": "Stage by status", "x": "status", "y": "stage"},
   {"id": "who", "type": "bars", "title": "Who decides", "field": "decided_by", "color": "status"}]}}
```

### Stage 0: foundations, fixed before any corpus is read

Five components are written by hand and frozen per program version, because the error bound counts candidates fixed before reading. **F1** is the top of the concept hierarchy as a Simple Knowledge Organization System (SKOS) scheme in Shona, some 40 to 80 nodes in all. Its top concepts are *chisikwa, chipuka, chipfuyo, chirimwa, chinhu, chiito, chiitiko, nzvimbo, nguva, hunhu* (creature, animal, domestic animal, crop, thing, action, event, place, time, quality). A check ensures that every concept reaches a root along *rudzi* ("kind of") edges. **F2** gives each facet a closed set of Shona values, such as the facet *kudya* (feeding) with values {*kufura*, *kudya nyama*, *kudya zvose*}: grazing, eating meat, eating everything. **F3** is the defining vocabulary, 2,000 to 3,000 native roots ranked by frequency times dispersion (Juilland's *D* across sources), and the only lemmas a definition may use. A Tarjan strongly-connected-component check over the defined-by graph requires every definitional cycle to pass through a declared primitive. **F4** holds the grammar tables: noun classes 1 to 21 with their prefixes and concord series, tense–aspect templates and negation. It also holds the verb extensions read as semantic operators (*-is-/-idz-* causative, *-ir-* applicative, *-w-* passive, *-an-* reciprocal, *-ik-* stative, *-ur-/-uk-* reversive). **F5** is the program $P$ itself: shapes per category, facets as slots, rules and the threshold rule, with its hash $h(P)$ entering the edition key.

### Stage 1: the corpus

"The witness is only as good as what it reads", the plan says, and it puts most of the precision risk here. Sources are acquired with a mandatory licence field (**C1**), and the licence decides whether a passage may be quoted as an example or only read. Text is normalised (**C2**): Unicode Normalization Form C (NFC), older orthography mapped to the 1967 standard, a dialect tag (Zezuru, Karanga, Manyika, Korekore, Ndau) and language identification that drops English and Ndebele lines. Duplicates are collapsed (**C3**) by exact hash and then by MinHash with 128 permutations over 5-word shingles, banded 16 × 8 so that pairs with Jaccard similarity of 0.8 or more collide. The cluster, not the passage, is the unit of independence: *at most one observation per node per cluster*. Passages (**C4**) are windows of one to three sentences.

**C5**, morphological analysis, is the component on which everything downstream depends. Shona is written conjunctively: *haazotengi* ("he/she will not buy") is one written word holding a negative subject marker, a tense marker, a root and a final vowel. A matcher on surface strings would therefore "silently cover nothing". The plan specifies a finite-state transducer, written in lexc/xfst and compiled in foma or the Helsinki Finite-State Technology (HFST). It maps a surface form to subject marker and class, tense–aspect, object marker, root, extensions, final vowel and polarity. A disambiguator (**C6**) is trained on a 20,000–30,000-token gold set annotated by speakers. Forms ambiguous only by tone are flagged, never guessed, since the orthography writes no tone.

### Stages 2 and 3: lexicon and generation

Headwords are roots and stems, not inflected forms (**L1**). Verb extensions give a typed derivation graph (**L2**): *-bvar-* → *bvarura* ↔ *bvaruka*, *mhanya* → *mhanyisa* → *mhanyiswa*. Nativised loans such as *bepa*, *fafitera*, *chikoro* and *vhiri* may be headwords but never enter the defining vocabulary (**L3**). Each lemma's contexts are clustered into candidate senses (**L4**), and a sense split stands only if a witnessed facet certifies it.

The generation loop then applies the author's ontological knowledge graph generator per category. **G1** steers to the concept whose separation is least determined. Pairs still *open* ask for more reading (**G3**); pairs *indiscernible* on every admitted facet ask the model for a distinction (**G4**). The model receives the indiscernible cell, the facets its members share and sample passages, and returns a Shona facet label, values and cues as Shona morph patterns. Its own assignment of concepts to values is stored as claims, never used. A cue compiler (**G5**) parses each cue with the analyser and refuses any cue or label that is not native. The witness (**G6**) then reads each passage about a concept and records *carries*, *carries a competing value* or *nothing*, reading negative forms (*ha-*, *-sa-*, *chisi-*, *chisina*) as the competing value.

Admission (**G7**) accepts a facet only if it splits a pair that was indiscernible, its values are witnessed, and its vocabulary was fixed in advance. Its predicate Internationalized Resource Identifier (IRI) is the facet base plus the SHA-256 of the *partition* it induces, so two Shona phrasings of the same distinction merge automatically. A blind audit (**G9**) compares the model's claimed partition with the witnessed one by which pairs each separates, never by words, using the Rand index and the Hubert–Arabie adjusted Rand index. That is how synonyms are told from false friends, and how prompts and models are scored. "Model quality changes throughput, not correctness."

## The plan's evidence: margins, thresholds and a ledger of doubt

Stage 4 is the partitioned depth evidence propagation procedure from the author's manuscript of that name, the same decision rule that Folly imports. A node is a pair (concept, facet). Its candidates are the facet's $k$ values and ⊥, "the true value is not listed, or the facet does not apply". Each observation gives every candidate a log-likelihood, observations from independent clusters add, and the margin $\mu$ is the lead of the best candidate over the runner-up. A node is *solved* when a value leads by at least the threshold, *declined* when ⊥ does, *undecided* otherwise and *assumed* with no observation. Only solved features may be rendered.

**The threshold.** For a frozen edition with $A$ alternatives in all, $\theta^{*} = \ln(A/\alpha)$ bounds the probability that any feature is ever published wrongly by $\alpha$. The bound follows from Ville's inequality applied to each wrong candidate's likelihood ratio and a union bound. A dictionary grows by editions, so the plan prefers the growing-catalogue threshold, which gives node $i$ the share $6\alpha/(\pi^2 i^2)$ of the budget:

$$
\theta_i = \ln\frac{(|C_i| - 1)\,\pi^{2} i^{2}}{6\alpha}.
$$

**What one passage is worth.** A witness reading names the true value with probability $1-\varepsilon$, and the plan spreads its errors evenly, so the likelihood ratio between the value a reading names and any competitor is $(1-\varepsilon)k/\varepsilon$. Each *net* witnessing passage, a supporting passage beyond the opposing ones, therefore adds

$$
c = \ln\frac{(1-\varepsilon)\,k}{\varepsilon}\ \text{nats},
\qquad
n_{\text{net}} = \Big\lceil \frac{\theta^{*}}{c} \Big\rceil .
$$

At the plan's defaults (20,000 concepts, 30 facets each, $k = 3$ values, $\alpha = 0.05$, $\varepsilon = 0.10$) there are $A = 1.8$ million alternatives. Then $\theta^{*} = 17.4$ nats and $c = \ln 27 = 3.30$ nats, so a feature needs **six** more supporting than opposing independent passages. Under the growing threshold the last node needs 31.2 nats, and ten.

**People as observations.** A reviewer's verdict enters the same comparison as a passage, on a speaker channel, weighted by measured reliability. A reviewer right 97 % of the time on a three-valued facet contributes $\ln(0.97 \cdot 3/0.03) \approx 4.6$ nats, worth about one and a half passages. A reviewer can therefore overturn the corpus "only by the margin their track record earns". Reliability is estimated from 10–20 % double annotation with the Dawid–Skene algorithm, and Krippendorff's α is reported per facet type.

```chart
{"caption": "The plan's threshold arithmetic over a grid of its own inputs (book's recomputation of the cost model): net independent passages a feature needs, against the witness error ε, for three dictionary sizes and three facet sizes. Brush the error axis to see which sizes and facet widths stay within reach; click 'plan default' to find the default point (ε = 0.10, k = 3, 20,000 concepts: six passages). The number climbs steeply as ε grows, and only logarithmically with the size of the dictionary.",
 "spec": {"version": "spectacular/v0", "data": {"url": "11-thresholds.csv"},
  "fields": {"witness_error": {"type": "quantitative", "title": "witness error ε"},
             "net_passages_needed": {"type": "quantitative", "title": "net passages needed"},
             "theta_fixed": {"type": "quantitative", "title": "θ* (nats)"},
             "concepts": {"type": "nominal", "domain": ["2,000 concepts", "20,000 concepts", "100,000 concepts"]},
             "values_per_facet": {"type": "nominal", "domain": ["k = 2", "k = 3", "k = 5"]},
             "is_default": {"type": "nominal", "domain": ["plan default", "other"]}},
  "layout": {"columns": 3},
  "views": [
   {"id": "need", "type": "scatter", "title": "Passages needed against witness error", "x": "witness_error", "y": "net_passages_needed", "color": "concepts", "span": 3, "height": 300},
   {"id": "th", "type": "strip", "title": "θ* by dictionary size", "x": "theta_fixed", "y": "concepts", "color": "values_per_facet"},
   {"id": "k", "type": "bars", "title": "Values per facet", "field": "values_per_facet"},
   {"id": "d", "type": "bars", "title": "Default", "field": "is_default"}]}}
```

Three cautions are built in. First, **ε is estimated pessimistically**: a Beta posterior on each facet type's witness error, with the upper credible bound used, because the bound fails when ε is underestimated (the propagation paper's experiment E2c). Second, **⊥ must be modelled**: without a likelihood for "none of these", the plan reports from experiment E3 that the share of wrong solves rises from near zero to 0.83. Third, **dependants raise the bar**: rules let a solved feature of *chipfuyo* (domestic animal) derive an observation for *nguruve* (pig), with the exception rate measured. The propagation budget $b_m \propto 1/(1 + D_m)$ then gives features with many dependants the strictest thresholds and the earliest review. Depth to evidence, the number of rule steps between a feature and an attested passage, is shown on every feature; it is computed with Knuth's generalisation of Dijkstra's algorithm in time linear in the rules.

## The plan's definitions: a nest, rendered

No model writes definition text in the plan. Stage 5 computes it. Within the concept's category, the *canonical nest* (**R1**) applies the most general distinguishing feature first and then finer ones until the concept's cell is a singleton, by partition refinement in $O(m \log n)$ per category. Each step records a letter: **+** where the excluded siblings carry a competing value (exclusion by contact), **−** where they are excluded only by absence, **a** where both occur. Selection (**R2**) keeps strict steps whose node is solved. Positive features render as *chino-* clauses, negations render only on a + step, and repetitions drop. A cell that stays plural marks the entry as *not yet separated*, lists its siblings, and sends it back to the model and to the reviewers.

The realiser (**R3**) writes the class head and then relative clauses in the head's concord, joined with *uye*. The plan's example is

> *nguruve* — chipfuyo chinofura zvine huyanga, chisingazeyi, chisingape mukaka wekumwiwa.

Here *chipfuyo* (a domestic animal) is the genus, and three differentiae follow in class-7 concord, the last a negation (*chisingape mukaka wekumwiwa*: "which does not give milk for drinking"). That negation is allowed only because every sibling it excludes is witnessed giving such milk. Validators (**R4**) then check that every token lemmatises into the defining vocabulary or is a function morpheme. They check that re-parsing the text recovers exactly the selected feature set and that the concords agree. They also check that the headword is not in its own definition, and that the definition graph has no cycle outside the declared primitives. A model verifier (**R6**) runs as a standing adversary, sampling published entries and trying to name a sibling the definition fails to exclude. Its results come back as proposals or flags, never as edits.

## People, costs and cadence

Every entry is to be inspected and signed (stage 6). A priority queue (**H1**) scores entries by

$$
w_1 D_m + w_2\,[\,|\mu - \theta| < 2\,] + w_3\,[\text{status changed}] + w_4\,[\text{model challenge}] + w_5\,[\text{validator failure}] + w_6\,t_{\text{since sign-off}},
$$

and every entry must be signed within one review cycle. A sign-off (**H6**) records the stage key and the SHA-256 of the rendered entry, and it lapses automatically when a later stage changes that hash; the print edition requires it. Tone, which the orthography does not write, is elicited from at least two speakers per headword. Pitch tracking (pYIN, speaker-normalised, a two-state hidden Markov model (HMM) per syllable) proposes a high/low tier for a reviewer to confirm.

The plan's cost model is interactive on its page, with all sizes marked as planning estimates to be replaced by measurements from the first stage build. At its defaults (20,000 concepts, 30 facets, 100 million corpus tokens, three reviewers at ten hours a week signing 30 entries an hour) it comes to about 38 GB of storage. Tone recordings dominate it (16.9 GB). The language model reads about 180 million tokens a month and writes 29 million, or 8.7 GPU-hours on a local node. One full human review pass takes 667 reviewer-hours, 22 weeks of calendar time. The plan's own conclusion: "People, not machines, are the dominant cost."

```chart
{"caption": "The plan's storage model at its defaults and at five times the concepts and ten times the corpus (planning estimates, recomputed from the cost model's formulas, not measurements). Click a scenario to isolate it. Tone recordings, which scale with headwords, dominate the default; at a billion tokens the corpus analyses and the dense index overtake them.",
 "spec": {"version": "spectacular/v0", "data": {"url": "11-storage.csv"},
  "fields": {"low": {"type": "quantitative"}, "gigabytes": {"type": "quantitative", "title": "GB"},
             "item": {"type": "nominal"},
             "scenario": {"type": "nominal", "domain": ["plan default: 20,000 concepts, 100M tokens", "100,000 concepts, 1B tokens"]}},
  "layout": {"columns": 1},
  "views": [
   {"id": "s", "type": "interval", "title": "Storage by item", "low": "low", "high": "gigabytes", "label": "item", "color": "scenario", "height": 360},
   {"id": "sc", "type": "bars", "title": "Scenario", "field": "scenario"}]}}
```

The loops have cadences. Generation and verification run continuously, calibration weekly, the stage build nightly, a blind audit of solved features monthly, and editions quarterly. In the audit reviewers check a random sample of solved features without seeing the evidence; if the measured wrong rate exceeds the bound, ε is raised. The plan lists six places where it can fail. Morphology coverage: a missed form leaves nodes assumed without any error, so coverage per facet is the alarm. Thin evidence for rare concepts. Duplicated Bible and school text, which would inflate margins. Dialect: a feature true in Karanga and not in Zezuru must be a facet with a dialect dimension, not a contradiction. Tone. And licensing.

## What the repository builds

The repository follows the plan's stages, and its README states the scope at the outset: "The dictionary is not written up front: it grows from a small seed lexicon as a knowledge graph." Nothing in the graph is stored as a fact. Each build recomputes it from three inputs: the stage 0 tables in `foundations/`, the corpus passages, and an append-only ledger of proposals. When any input changes, the graph changes, and the build writes the difference as revisions.[^readme]

**Foundations.** Grammar tables for noun classes, concords, verb morphology and closed-class words, and a phonology table of graphemes (*tsv*, *mbv*, *ng'*), glides and vowel sequences. A table of ontological and causal relations with Shona cue words (*rudzi* kind of, *chikamu* part of, *kupesana* opposite of, *kukonzera* causes, *kuitira* done for). Thresholds, and a seed lexicon of 65 verb roots, 71 noun stems and forms and 13 adjective stems. Every table carries `status = "draft"`: written from standard grammatical descriptions, to be reviewed by a Shona-speaking linguist before it is frozen.

**Corpus.** A sample: 150 Shona Wikipedia articles (Creative Commons Attribution-ShareAlike 4.0, quotable) and the Shona translation of the Universal Declaration of Human Rights (readable, not quotable). Of the Wikipedia articles' lines, 776 were identified as Shona, 51 as English and 32 as Ndebele. Deduplication uses exactly the plan's MinHash parameters and removed 47 exact duplicate passages. What remains is 844 independence clusters: 769 from Wikipedia and 75 from the Declaration, about 10,500 tokens counted once per cluster.[^ingest]

**Analyser.** No foma or HFST was installed, so C5 is a table-driven analyser in Rust that searches the same template a lexc grammar would encode, driven entirely by the foundation tables. Of the Wikipedia tokens, 49 % received an analysis through a known lexeme, 28 % through a guessed one, 14 % were names and 9 % received no analysis. Consonant mutation (*dombo/matombo*), passive allomorphy (*rova/rohwa*) and the second-person-plural object suffix are not yet modelled.

### Induction: from seed to graph

Every word is analysed against the tables, and competing analyses are reweighted by expectation–maximisation with a description-length prior. Each morph of an analysis costs 1 nat, and a guessed lemma also costs 1 nat per letter of its lexicon entry. Of two readings with equally probable lexemes, the shorter description therefore wins. A guessed verb root becomes a node when it is the best reading of tokens in at least two clusters under at least two inflectional frames. A guessed noun stem becomes one when it is attested in a singular/plural class pair, or in three clusters with two surface forms. Induction repeats with the promoted nodes in the lexicon, for up to four rounds, and a node that loses support is retired. The build of 8 December 2026 holds 329 lexemes: 127 from the seed and 202 induced, of them 205 verb roots, 112 noun stems and 12 adjective stems. Four guesses were retired along the way, among them two nodes a model had proposed.

### Contact, the medium and a cell

Where the plan gives each concept facets with values, the repository gives each lexeme a place in a *contact graph*. The construction comes from the author's causal-knowledge-graphs manuscript.[^contact] Two lexemes are in contact in a cluster when both occur in it, and $c(u,v)$ counts the clusters where they do. A pair becomes an edge only when it is seen in at least two clusters and more often than chance:

$$
E(u,v) = \frac{n_u\,n_v}{N}, \qquad
w(u,v) = c(u,v) - E(u,v) \quad \text{if } c(u,v) \ge 2 \text{ and } c(u,v) > E(u,v).
$$

Everything else a lexeme touches is contact with the *medium*, the background against which it is separated: $b(v) = T(v) - \sum_u w(u,v)$, with $T(v) = \sum_u c(u,v)$. A lexeme's contact mass is conserved; it is only split between named neighbours and the medium. The **separation cost** of $v$ is the minimum cut between $v$ and the medium, computed by max-flow. Its **cell** is the smallest side of that cut that holds $v$. Two lexemes whose cells hold each other cannot be told apart at this resolution. The build has exactly one such pair: the adjective *-viri* (two) and the noun stem of *chisungo*, the word that heads each article of the Declaration's Shona text. The steering queue hands the pair to the model for a distinction or a merge.

The smallest separation cost of any lexeme in contact with anything is the **floor**, 2.0 in this build. Every contact costs at least the floor, so a contact below it is treated as residue of form rather than meaning. The contacts above it, the edges with weight greater than the floor, are a lexeme's **contrasts**: what the corpus tells it apart from.

## The smallest separating set, computed

The plan's definition of an entry, the smallest set of witnessed features separating a concept from its siblings, can be computed on the built graph if a contrast is read as a feature. For a sibling group $G$ and a member $v$ with contrast set $K(v)$, the minimal distinguishing set is the smallest $F \subseteq K(v)$ such that every sibling lacks at least one member of $F$:

$$
F^{*}(v) = \arg\min_{F \subseteq K(v)} |F| \quad \text{subject to} \quad \forall u \in G\setminus\{v\}:\ F \not\subseteq K(u).
$$

Finding $F^{*}(v)$ is a hitting-set problem, small enough here to solve exactly. Taking the twelve adjective stems as a sibling group gives the following result, which is this book's recomputation over the build's contact edges, not a feature of the repository. The stem *-mwe* (one, some), which has 62 contrasts, is separated from every sibling by one contrast, *mazwi* (words), which no other adjective shares. The stem *-na* is separated by *fa* (die), *-naka* (good) by *kodzero* (rights, from the Declaration) and *-viri* by *chisungo*. The stem *-zhinji* (many) needs two contrasts. The stem *-diki* (small) cannot be separated at all: its two contrasts, *ta* and *vanhu* (people), are both held by *-mwe* and by *-naka*. The stems *-kuru* and *-shanu* are in the same position, and *-refu*, *-shoma*, *-tatu* and *-tsva* have no contrast above the floor. At 844 passages the corpus does not yet distinguish *small* from *good*, and the dictionary says so rather than guessing.

```chart
{"caption": "Every above-floor contrast of the twelve adjective stems, and the minimal set that separates each from its siblings (book's recomputation over the build's contact graph). Click 'not separated' or 'no contrast above the floor' in the state bars to see which adjectives the corpus cannot yet define; click an adjective's dots on the strip to see its contrasts, with those in its minimal set marked. The histogram shows how many sibling adjectives hold each contrast: a contrast held by none separates on its own.",
 "spec": {"version": "spectacular/v0", "data": {"url": "11-contrasts.csv"},
  "fields": {"weight": {"type": "quantitative", "title": "contact weight above chance"},
             "adjective": {"type": "nominal"},
             "in_minimal_set": {"type": "nominal", "domain": ["in the minimal set", "other contrast", "no contrast"]},
             "state": {"type": "nominal", "domain": ["separated", "not separated", "no contrast above the floor"]},
             "held_by_siblings": {"type": "quantitative", "title": "sibling adjectives holding the contrast"},
             "minimal_set_size": {"type": "nominal", "domain": ["1", "2", "none", "0"]}},
  "layout": {"columns": 2},
  "views": [
   {"id": "c", "type": "strip", "title": "Contrasts of each adjective", "x": "weight", "y": "adjective", "color": "in_minimal_set", "span": 2, "height": 380},
   {"id": "st", "type": "bars", "title": "State", "field": "state"},
   {"id": "h", "type": "histogram", "title": "Siblings holding the contrast", "field": "held_by_siblings", "bins": 12}]}}
```

## Commitment by closure, not by count

Here the repository departs most from the plan. The plan publishes a feature when its margin crosses a threshold. The repository commits an *entry* when the search for it is *closed*. The rule follows the author's manuscript *Propagation of Common Closure* in the public [musande](https://github.com/fullscreen-triangle/musande) repository, and the code's comment calls a count-based rule "a confidence condition", which this one is not.[^closure]

For a lexeme $v$, the **catalysts** are every analysis of every attested form of $v$ and every ledger proposal about $v$, such as a retirement or a merge. A form's chosen reading, and an admitted or refused proposal, are *invoked*. The other readings, and proposals still virtual, are *available but uninvoked*. The **regions** are the cells of the graph's lexemes. $v$ is closed when every available catalyst resolves into a region the invoked catalysts already reach. An analysis that names something that is not a lexeme of the graph reaches no region, so it neither reaches nor blocks. Neither the provenance of a catalyst (corpus, model or speaker) nor its correctness enters the condition; only where it resolves.

The second condition is that $v$ be a **genuine region**, after the invariant action-cell of the author's paper *Advertising Coordinate Receivers*. It must be reachable by two edge-disjoint routes, so that no single contact is all that ties it in. The code reads this as lying in a 2-edge-connected component of at least three lexemes, three being the least number that can check each other, counting only contacts at or above the floor. A lexeme held to the graph by one contact is reached by one route; a definition passing through it is a bridge and is not admitted, whatever its demand.

Commitment then fails in exactly three ways: no invoked catalyst reaches $v$, so it has no attested form; an uninvoked catalyst reaches another region, so it is **open**; or $v$ is **not a genuine region**. In the build, 111 lexemes are committed, 16 are open and 202 are not genuine regions. Ambiguity is what keeps lexemes open: *nza* has forms that also read as *nzira* (path). The route test drops the junk induced stems *-ine* and *-nga*, and with them the weakly attested real nouns *mwana* (child) and *musikana* (girl), which the corpus does not yet tie in.

```chart
{"caption": "The 329 lexemes of the build, from where they came to whether they are committed and whether they have a definition. Click a band in the flow to select its lexemes and see them in the scatter; brush the scatter to see where well-attested lexemes end up. Every committed lexeme is in a 2-edge-connected component of at least three; only three of 329 also have a quiescent definition, which is what the repository calls sufficient.",
 "spec": {"version": "spectacular/v0", "data": {"url": "11-closure-flow.csv"},
  "fields": {"source": {"type": "nominal"}, "target": {"type": "nominal"},
             "step": {"type": "nominal", "domain": ["origin → closure", "closure → definition"]}},
  "layout": {"columns": 1},
  "views": [
   {"id": "sk", "type": "sankey", "title": "Origin, closure, definition", "source": "source", "target": "target", "height": 380},
   {"id": "step", "type": "bars", "title": "Step", "field": "step"}]}}
```

```chart
{"caption": "Every lexeme of the build of 8 December 2026: attestation (log2 of tokens) against the number of contrasts above the floor, coloured by commitment. Click a commitment in the bars to find its lexemes; click a kind to see where verb roots, noun stems and adjectives fall; brush the histogram of medium share to find lexemes whose contact is mostly with the background. Lexemes with no contrast above the floor are never genuine regions, however often they occur.",
 "spec": {"version": "spectacular/v0", "data": {"url": "11-lexemes.csv"},
  "fields": {"log2_tokens": {"type": "quantitative", "title": "log2 tokens"},
             "contrasts_above_floor": {"type": "quantitative", "title": "contrasts above the floor"},
             "commitment": {"type": "nominal", "domain": ["committed", "open", "not a genuine region"]},
             "kind": {"type": "nominal", "domain": ["verb root", "noun stem", "adjective stem"]},
             "origin": {"type": "nominal"},
             "medium_share": {"type": "quantitative", "title": "share of contact with the medium"}},
  "layout": {"columns": 3},
  "views": [
   {"id": "sc", "type": "scatter", "title": "Attestation and contrasts", "x": "log2_tokens", "y": "contrasts_above_floor", "color": "commitment", "span": 3, "height": 320},
   {"id": "cm", "type": "bars", "title": "Commitment", "field": "commitment"},
   {"id": "kd", "type": "bars", "title": "Kind", "field": "kind", "color": "commitment"},
   {"id": "md", "type": "histogram", "title": "Medium share", "field": "medium_share", "bins": 20}]}}
```

## A definition as a relaxation to quiescence

The plan renders a definition from solved features. The repository instead *tests* a proposed definition against the graph, after the author's manuscript *Semantic Uncertainty Propagation*.[^meaning] A lexeme's meaning, in this reading, is not a gloss but its **resting cut**: the contrasts by which the contact graph tells it from everything else. A definition is a second column, a Shona phrase whose lexemes form a unit with a resting cut of its own, and it is compared by that cut, never by its words.

Four rules make this computable. **Termination**: every word of a definition must be a node of the graph or a function word. A word that is not has no resting cut, so the definition is *open* and nothing can be compared. **Anchors**: nouns in a definition are names held fixed; its verbs and adjectives, the *residue*, carry the relational structure that is compared. **Cross-demand**, in two directions, with $f$ the floor:

$$
D_{h \to d} = \sum_{\substack{u \in K(h),\ w > f \\ \text{no definition lexeme touches } u}} (w - f),
\qquad
D_{d \to h} = \sum_{\substack{u \in K(\text{residue}),\ w > f \\ \text{the headword does not touch } u}} (w - f).
$$

The first counts what the headword is told apart from that the definition does not carry. The second counts what the definition drags in that the headword does not carry. **Quiescence**: both demands zero admits the definition. The floor is the only tolerance, so there is no similarity threshold to tune. A definition may not contain its headword. After `decline_after = 3` attempts without quiescence, with the latest no better than the best, the lexeme is **declined**: no definition in the graph's present vocabulary carries it.

The ledger holds seven definition attempts, all proposed by a language model and all tested by the build.

| Lexeme | Attempt | Demand to headword | Demand to definition | Status |
|---|---|---|---|---|
| *mhuri* (family) | *vanhu vezita rimwe* "people of one name" | 212.7 (59 foreign contrasts) | 0 | virtual |
| | *vanhu vezita* "people of the name" | 0 | 0 | **admitted** |
| *nzvimbo* (place) | *nyika kana musha* "land or home" | 0 | 0.87 (1 uncarried) | virtual |
| | *nyika kana musha wevanhu* "land or home of people" | 0 | 0 | **admitted** |
| *hupenyu* (life) | *nguva yevanhu vasati vafa* "people's time before they die" | 159.8 (53 foreign) | 0 | virtual |
| | *nguva yevanhu pasi pano* "people's time here on earth" | 0 | 0 | **admitted** |
| *tyora* (break) | *kusateva mutemo* "not following the law" | 0.22 (1 foreign) | 0 | virtual |

The *mhuri* case shows the mechanism at work. In the build, *mhuri* has two contrasts above the floor, *wana* and *zita* (name), because the Wikipedia biographies keep writing *izita remhuri*, the surname. The first attempt added *rimwe* (one), and with it the adjective *-mwe*, whose own resting cut carries 59 contrasts *mhuri* does not: the definition dragged in 212.7 nats of meaning the headword lacks. Dropping one word brought both demands to zero. That is the corpus-relative meaning a definition has to carry at this size, and the README draws the conclusion that it "shows where the corpus needs to grow". An entry is **sufficient** when it is committed and has a quiescent definition; in this build that is *mhuri*, *nzvimbo* and *hupenyu*.

```chart
{"caption": "The seven definition attempts in the ledger, by lexeme and attempt, with the cross-demand the build computed for each (total of both directions). Click a lexeme to follow its attempts; click a status to separate the admitted definitions from the virtual ones. Each admitted definition is a second attempt that removed what the first dragged in or added what it left out.",
 "spec": {"version": "spectacular/v0", "data": {"url": "11-definitions.csv"},
  "fields": {"attempt": {"type": "quantitative", "title": "attempt"},
             "total_demand": {"type": "quantitative", "title": "cross-demand (both directions)"},
             "distance": {"type": "quantitative", "title": "distance (demand / total)"},
             "lexeme": {"type": "nominal"},
             "status": {"type": "nominal", "domain": ["virtual (demand)", "admitted (quiescent)"]}},
  "layout": {"columns": 2},
  "views": [
   {"id": "a", "type": "scatter", "title": "Demand by attempt", "x": "attempt", "y": "total_demand", "color": "lexeme", "span": 2},
   {"id": "d", "type": "strip", "title": "Distance by lexeme", "x": "distance", "y": "lexeme", "color": "status"},
   {"id": "s", "type": "bars", "title": "Status", "field": "status"}]}}
```

## Derivations, predictions and admission

Verb extensions are read as causal operators. Every derived stem the corpus attests becomes an edge from its root, typed by the extension and, where the relation table ties the extension to a relation, by that relation. For example, a causative stem (*famb-is-a*, "cause to walk") is a *kukonzera* edge. The build holds 285 attested derivations: 72 typed *kukonzera*, 76 *kuitira*, 37 *kudzokera* and 100 untyped (passives, statives and other extensions the relation table does not type). The same statistics predict words the corpus has not shown. A root takes an extension at the rate roots with a similar extension profile take it (Jaccard-weighted neighbours). A noun attested in one class of a singular/plural pair takes the other at the rate the pair is completed across all nouns. The 300 predictions in the build, such as *chakadaro* from *akadaro* by class 7, are virtual words. Only a later passage can admit them.

Admission is deterministic and re-run on every build, so the same ledger can admit an edge today that it held virtual yesterday, and the other way round. A relation needs both ends and one of its cue lexemes in one sentence, in at least two clusters. A distinction needs each member to co-occur with its own value more often than with the other's. Every word of both values must also be in the graph's vocabulary, which is the plan's lexical gate in another form. A merge needs the two nodes to share a cell. A proposed node needs the corpus to read tokens with it. The ledger has no delete and no edit; its length is the monotone count of committed acts.

## Steering: where to spend the model's attention

The build lists where the graph is least determined as *foci*. They are lexemes sharing a cell; well-attested lexemes with no ontological edge, to be *placed*; candidate lexemes just below the induction thresholds; predicted words; and lexemes without a quiescent definition. The queue in the build holds 799 foci: 258 candidates, 251 places, 250 definitions and 40 predicted words.

How the model's effort is divided among them follows the author's manuscript *A Field Theory of Sentiment*.[^field] Each focus has a fitness

$$
f = -V + \langle S, g\rangle, \qquad a \propto e^{\beta f},
$$

where $V$ is its cost relative to the best focus and $g$ holds its affordances: *novelty* for candidates and predicted words, *consolidation* for cells, places and definitions. $S$ is the field's prices on those affordances. The allocation $a$ is the Gibbs distribution at $\beta = 4$, the unique minimiser of a free energy, and it sums to one whatever the field. The field is *interoceptive*: its prices relax toward a setpoint read from the reasoner's own recent acts. If the last eight acts were coherent (one kind of focus) and failing, novelty is priced up, to escape a confident dead end; if they were dispersed, consolidation is priced up. Coherence bands from the author's categorical-aperture paper name the regime: turbulent below 0.3, coherent above 0.8, a cascade between. The ledger order is the clock, so the field is replayed from the first event on every build and never stored.

In the build the field stands at a normalised coherence of 0.79, in the cascade regime, with five of the last eight acts not admitted. Placing lexemes receives 66 % of the model's effort and defining them 34 %; candidates and predicted words together receive less than 0.01 %. The most heavily weighted single focus is placing *mhuri*, at 10 %.

```chart
{"caption": "The 799 foci of the steering queue: each focus's priority against its share of the model's effort under the field's Gibbs allocation (log10 of the share). Click a kind of focus to isolate it; brush the priorities to see how steeply the allocation concentrates. At β = 4 a handful of place and define foci take almost all of the effort; candidates and predicted words wait until the field's prices move.",
 "spec": {"version": "spectacular/v0", "data": {"url": "11-steering.csv"},
  "fields": {"priority": {"type": "quantitative", "title": "priority"},
             "log10_share": {"type": "quantitative", "title": "log10 share of effort"},
             "focus_kind": {"type": "nominal", "domain": ["place a lexeme", "define a lexeme", "candidate lexeme", "predicted word"]}},
  "layout": {"columns": 2},
  "views": [
   {"id": "p", "type": "scatter", "title": "Priority and share", "x": "priority", "y": "log10_share", "color": "focus_kind", "span": 2, "height": 320},
   {"id": "k", "type": "bars", "title": "Kind of focus", "field": "focus_kind"},
   {"id": "h", "type": "histogram", "title": "Priority", "field": "priority", "bins": 30}]}}
```

The reasoner (`dz reason`) draws a focus from this allocation with a draw seeded by the stage key. It shows a language model that part of the graph with passages, and appends the model's proposals to the ledger. The repository records why it is not a Shona model. A search of the Hugging Face Hub on 1 November 2026 found no instruction-tuned Shona model, only speech models, a fill-mask encoder and a part-of-speech tagger. The reasoner is therefore a commercial API model, and the two encoders are noted as possible future *witnesses*, not proposers. A local 3-billion-parameter model also runs; "most replies are malformed or wrong, and the admission tests keep them virtual". Model quality changes throughput, not correctness.

## Batches: the smallest set of words that shows every problem

The dictionary is worked in batches, not all at once. A batch is the smallest set of words that exposes every problem the current graph can show. It covers every letter of the alphabet, every kind of lexeme, every noun class, extension, causal relation, vowel sequence and complex onset that occurs, and every frequency band. It also covers the words the graph cannot settle yet: ambiguous readings, shared cells, non-native shapes and predicted words. Choosing it is a set cover, solved greedily: each step takes the word that covers the most problems not yet covered. A written batch is a commitment and never changes. Batch 001 has 40 words covering 103 problems, with at least one word for each of the 23 letters. Several of its words were chosen precisely because the graph gets them wrong: *iine* induced as a noun stem *-ine*, *unga* as *-nga*, *mwana* also read as a verb.[^batch]

```chart
{"caption": "Batch 001: the 40 words chosen by greedy set cover and the 103 problems they cover. Click a kind of problem to see which words were chosen for it; click a word in the matrix to see everything it covers. Complex onsets (mb, ts, bv, dz …), letters and noun classes take most of the cover; single words carry the graph's hard cases, an ambiguous reading, a shared cell, a non-native shape.",
 "spec": {"version": "spectacular/v0", "data": {"url": "11-batch.csv"},
  "fields": {"word": {"type": "nominal"}, "problem_kind": {"type": "nominal", "title": "kind of problem"},
             "lexeme_kind": {"type": "nominal", "domain": ["verb root", "noun stem", "adjective stem"]}},
  "layout": {"columns": 2},
  "views": [
   {"id": "m", "type": "matrix", "title": "Word by kind of problem", "x": "problem_kind", "y": "word", "span": 2, "height": 620},
   {"id": "pk", "type": "bars", "title": "Kind of problem", "field": "problem_kind"},
   {"id": "lk", "type": "bars", "title": "Kind of lexeme", "field": "lexeme_kind"}]}}
```

## The public dictionary and its contributors

The public site at [duramazwi.groupbench.com](https://duramazwi.groupbench.com) is the build's own desk in a light theme. It offers an alphabet whose letters drop down into words, and each word's attested forms cut into prefixes, root and suffixes with competing readings. Each word also shows its path to a definition step by step (form, lexeme, contact, cut, derivation, genus, differentiae, definition), with how far the graph has come on each. It shows the word's contact neighbours, cell and derived stems, and quotable example sentences from licensed sources. The site also has a network of contact and derivation edges, and linked views over every lexeme built with [spectacular](https://github.com/fullscreen-triangle/spectacular).[^server]

Readers need no account. Speakers who want to contribute apply, are approved, and sign in with a link that works once. Signed in, a contributor finds a *propose* panel at the end of every word's schemas. A contributor's definitions, words, relations, distinctions and revisions are checked and appended to the ledger as proposals by a person, and "no editor stands between a proposal and the ledger". The build tests them like any other proposal. Testing a person's proposal like any other is the plan's principle that human judgments are observations, implemented without the plan's reliability weighting. A speaker's proposal is admitted by the same corpus tests as a model's, and is not weighted by a measured track record. Grammar-table reviews and new corpus texts wait for the editor; an accepted text enters the corpus and the corpus is ingested again.

## Where the plan and the repository differ

The differences are deliberate and recorded in the repository's README, which cites a manuscript for each replacement mechanism.

| Concern | the plan | the repository |
|---|---|---|
| a feature | a witnessed value of a facet from a closed vocabulary | a contrast above the floor in the contact graph |
| publication | margin ≥ θ, error bounded by α | commitment by closure and a genuine region; no evidence count |
| definition | rendered from solved features by a realiser | proposed by a model or a person, admitted at quiescence of cross-demand |
| steering | a priority queue on uncertainty | a Gibbs allocation under an interoceptive field |
| morphology | compiled finite-state transducer | table-driven analyser over the same template |
| disambiguation | supervised, on a speakers' gold set | expectation–maximisation with a description-length prior |
| storage | RDF stage datasets (TriG, JSON-LD) in Oxigraph | a JSON graph and revisions under a stage key |
| human review | reviewer queue, sign-off ledger, Dawid–Skene reliability | open contribution; proposals tested like the model's |

The replacement of the margin rule is the most consequential. The plan's arithmetic needs facets, closed value sets and calibrated witness error rates, and at 844 passages no feature would come near six net witnessing passages. Closure asks a different question: not "how much evidence?" but "is every way of reading this word already accounted for?" It can be answered at any corpus size. The price is the plan's explicit error bound, which closure does not supply.

## Built, partial, planned

**Built.** The foundation tables (in draft), corpus ingestion with licences, normalisation, language identification and MinHash deduplication. The table-driven analyser and syllabifier, induction with expectation–maximisation, the contact graph with separation costs, cells and the floor, and derivation edges and predicted words. Deterministic admission of every proposal on every build, the append-only ledger and the revision log, commitment by closure with the genuine-region test, and definitions by quiescence. The steering field and the model reasoner, batch selection by set cover, the desk, and the public dictionary with its contributor service. The workspace is Rust, with the desk in React and the public service in Python.

**Partial.** The corpus is a sample, enough to exercise every stage and not to admit many relations; most proposals stay virtual until it grows. Language identification is a rule-based baseline, and dialect comes from a source's manifest, not from the text. Loans are flagged by non-native shape only. The validators check termination, circularity and bridges, not concord agreement or a round trip through a realiser.

**Planned.** Facet vocabularies, the defining vocabulary as a separate frozen list, sense clustering, the dense passage index and the blind translation audit. Calibrated observation models with the ⊥ model and the threshold budget, depth to evidence, the canonical nest and the Shona realiser, and the model verifier. The review queue, sign-off ledger and reviewer reliability, tone elicitation, and the print edition. Every foundation table awaits review by a Shona-speaking linguist.

Duramazwi is given, for now, to selected people, speakers and linguists above all, who will use it and say where it breaks. The author can be contacted through this portfolio.

[^plan]: Design page *Shona Dictionary Pipeline* (build plan, stages 0–7, cost model and cadences): the principles, the node catalogue F1–S6, the cost model's formulas and defaults, and the risks. Every byte size and throughput there is marked as a planning estimate. The figures of the plan's arithmetic are recomputed by `scripts/11-dictionary.py`.
[^readme]: duramazwi `README.md`, sections "How the graph works", "What is here", "Known limits"; `crates/dz-graph/src/lib.rs` (module documentation); `foundations/*.toml` (`status = "draft"` in each). The duramazwi repository is private; paths are relative to it.
[^ingest]: `build/ingest.json` (pipeline c2–c4/0.1: MinHash with 128 permutations, 5-word shingles, 16 bands of 8 rows, threshold 0.8; per-source lines, passages, clusters and tokens), `build/coverage.json` (analyser coverage per source), `corpus/sources.toml` (licences and quotability). Public sources: Shona Wikipedia and the text of the Declaration from the Universal Declaration of Human Rights (UDHR) in Unicode project.
[^contact]: `crates/dz-graph/src/contact.rs` (module documentation and `cut_of`: contact weight above chance, the medium, minimum cut by max-flow, cells, contrasts); `crates/dz-graph/src/lexicon.rs` (expectation–maximisation); `foundations/thresholds.toml` (`[induction]`, `[em]`, `[contact]`). The floor is computed in `lib.rs` as the least separation of any lexeme in contact.
[^closure]: `crates/dz-graph/src/closure.rs` (module documentation: catalysts, invocation, regions, the three ways commitment fails, invariance by 2-edge-connected components of at least three lexemes). The commitment counts are those of `build/graph/graph.json` (8 December 2026) and agree with the README's "111 of 329 lexemes are committed, 16 are open and 202 are not genuine regions".
[^meaning]: `crates/dz-graph/src/meaning.rs` (module documentation and the demand computation); `foundations/thresholds.toml` (`[definition] decline_after = 3`). The attempts and their demands are the `definitions` of `build/graph/graph.json`; the English renderings of the Shona phrases in the table are this page's.
[^field]: `crates/dz-graph/src/field.rs` and `steer.rs`; `foundations/thresholds.toml` (`[field] beta = 4.0, gamma = 0.3, window = 8`). The field's state and the queue are the `field` and `queue` of `build/graph/graph.json`.
[^batch]: `crates/dz-graph/src/batch.rs`; `batches/001.json` (method, 103 problems, 103 covered, no letter missing).
[^server]: duramazwi `server/README.md` (readers, contributors, the propose panel, the editor's role). No account or contributor data is used on this page.

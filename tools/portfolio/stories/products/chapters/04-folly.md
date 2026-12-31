+++
title = "Folly"
tagline = "Search in stages, across the web and 13 scientific sources."
division = "information"
label = "Multi-stage search"
field = "Multi-stage search"
family = "knowledge"
card = "Search in stages. Each stage reads what it found, learns the words those pages use for your subject and searches again with them, across the web and 13 scientific sources. It ends by saying which words of your question were covered and which are still missing."
dek = "A search engine finds a page only through the words it uses. Folly searches in stages: it reads the pages and papers each stage returns, learns the phrases that independent sources share, and searches with them, so that it reaches pages that never use your words. No language model decides anything. On top of the search, folly checks claims: models may propose answers, and papers and databases settle them by a margin fixed in advance."
site = "https://folly.groupbench.com"
download = { glob = "folly/folly-setup-*.exe", platform = "Windows 10 and 11, 64-bit" }
+++

Ask a language model which enzymes metabolise midazolam. It answers in a second: CYP3A4 (cytochrome P450 3A4), and CYP2C9 (cytochrome P450 2C9) as a secondary route. The first half is textbook pharmacology. The second half is the kind of statement a model produces because the words sit close together in its training text. Nothing in the answer distinguishes them. A retrieval system that fetches passages sharing the question's words does not settle the matter either. Every paper on midazolam names CYP3A4, and many name CYP2C9 in the next column of a table of inhibition constants.

Folly is built on the opposite order of operations. It does not try to make an answer correct before it is written. It lets models and plain searches answer first, without preference, and then reads what they said against four kinds of source. The four are papers found on Europe PMC (Europe PubMed Central) and OpenAlex, the sources the answers cited, the documents the plain searches returned, and Wikidata statements. A claim is published only when independent sources favour it over the alternative "none of these" by a margin fixed in advance. On 15 November 2026 the CYP3A4 claim came out supported at 11.77 nats against a threshold of 3.69. The CYP2C9 claim stayed undecided at 2.48, held up by a single sentence that turned out to be a table row.[^readme]

The newest layer goes further. Its charter states the goal in one line: let anyone point any number of AI models and search engines at a question, and get back only what independent sources bear out. Adding a model must never make the result less correct. To that end a model no longer answers the question at all. It answers *contracts*, fixed questions whose candidate answers are frozen before anything is read, and search engines settle them. This page takes the system apart, from the margin rule and its error bound to the contract layer and the installer.[^charter]

## Why a match decides nothing

Most retrieval systems rank passages by how well they match the query. The design page of folly-search gives three reasons why a match is the wrong unit of evidence.[^design]

**A match restates the query.** A passage that shares the query's words mostly echoes what the person already fixed. In the vocabulary of the author's manuscript *Asserted and Refined Triples*, a query is an *asserted* distinction: one cut through the space of possibilities, seen from the inside only, with no coordinates. A passage that repeats it adds no second cut.

**Different ideas share words.** "CYP3A4 hydroxylates midazolam" and "ketoconazole inhibits CYP3A4" share the enzyme's name and say different things. The first is a catalysis record; the second is an inhibition record. Agreement of labels certifies nothing. Only separation from the alternatives does.

**Evidence is a comparison.** An observation is informative only through the likelihood it gives each candidate answer relative to the others, including the candidate ⊥, "none of these". A passage equally likely whoever is right gives every candidate the same likelihood. It adds exactly zero to the difference between them, so an echo, measured this way, is worth 0 nats.

The third point is the one the machinery is built on. If evidence is a comparison, the unit of a decision is not a document score but a *node*: a question with a fixed, finite set of candidate answers, plus ⊥, and a running log-likelihood for each.

## Answers first

The entry point `folly-search ask` runs four steps.[^prov]

1. **Gather.** Every model given answers the question and is asked to name its sources. Any OpenAI-compatible endpoint serves: a local Ollama model, vLLM, a hosted model. Every plain search given (Europe PMC, OpenAlex, a local folder of text files) returns its documents. Each response is labelled `answered`, `empty`, `unsupported` or `exhausted`. A model whose key is missing is `unsupported`, not silent.
2. **Claims.** An extractor model reads each answer and lists its claims as JSON: subject, relation, object, polarity, synonyms and the relation words a paper would use. That list is itself a proposal and is checked. A claim is kept only when its subject and its object both occur in the text it was drawn from. The extractor therefore cannot attribute to an answer a claim the answer never made. A refused claim is kept with its reason.
3. **Provenance.** Each claim's subject and object are looked up in Wikidata, and every name Wikidata gives the item becomes a spelling to search by. Enzyme classification numbers and aliases shorter than four characters are dropped, since they collide with everything. The claim is then checked against the four kinds of document.
4. **Decide.** One observation is taken from each independent source, and the decision core gives the claim a status.

```aside Agreement between models is not evidence
Claims that several answers make are merged, and the field `said_by` lists who made them. The docstring of `claims.py` says why this is recorded but never counted: "models trained on the same text agree for the same reason, and provenance counts only sources." Three models repeating CYP2C9 are one statement made three times. The contract layer below turns this rule into arithmetic.
```

The four kinds of source behave differently. Papers that name both subject and object are found with one counted, filtered query per channel. Up to `per_claim` of them (default 8) are read, with open full text when Europe PMC serves it. The sources the answers cited are looked up first. A DOI (Digital Object Identifier) or PMID (PubMed ID) is resolved on Europe PMC, and a DOI not found there is checked against Crossref. An identifier that resolves to nothing is reported `not-found`, which is itself a finding about the answer that cited it. A Wikidata statement linking the two items is read together with the reference it cites.[^wikidata]

### What a sentence does for a claim

The witness that reads documents is deterministic and lexical. For a claim with subject spellings $S$, object spellings $O$ and relation words $R$, each sentence of a document falls into one of four classes:

| Use | Condition |
|---|---|
| **support** | names a member of $S$ and of $O$, with a relation word, in the claim's polarity |
| **dissent** | the same, with the opposite polarity |
| **mention** | both are named, no relation word: counts for nothing |
| **silent** | not both named in one sentence |

Three rules keep the classes honest. A negation counts only within the 40 characters before the relation word. "There were no interactions" earlier in a sentence therefore does not negate "midazolam, a CYP3A4 substrate". A "sentence" longer than 80 words is skipped as a list or table run together, where names co-occur by layout rather than by statement. And a sentence in which at least a third of the tokens are numbers is read as a table row and skipped. That last rule was added after the live midazolam run, where the only support for CYP2C9 was a row of inhibition values.[^read]

Documents are grouped into **independence clusters** before anything is counted. Two documents that share an identifier are one source. So are two whose 5-word shingle sets have a Jaccard overlap of at least 0.5, and a Wikidata statement and the paper it cites. A review that copies a laboratory's sentence word for word adds the laboratory once, not twice.

Each document also receives a **ground**, a coarse statement of what kind of instrument produced it. Sentences that describe contact with a sample give the ground `index`: incubations, assays, microsomes, recombinant enzymes, patients, liquid chromatography-mass spectrometry, crystal structures. Sentences that describe a computation (docking, molecular dynamics, prediction, structure–activity models) give `icon`. Both give `composite`, and neither gives `symbol`. The terms are Peirce's, as the author's manuscript *Semiotic Graph Verdicts* uses them. In practice a docking score is never allowed to corroborate a measured rate as if it were the same kind of evidence.[^ground]

## The decision: margins against "none of these"

Every claim becomes a node of the decision core of `dcat-ap-plus-chromatography`. That is a DCAT-AP-PLUS (Data Catalog Vocabulary Application Profile PLUS) metadata profile for chromatography data, and its `status.py` was written for the whole family of profiles. Folly imports it rather than reimplementing it, so that one implementation of the margin rule serves every profile.[^status]

A node has a finite tuple of candidate values $V$ and the extra candidate ⊥. An observation $o$ assigns every candidate $c \in V \cup \{\bot\}$ a log-likelihood $\ell_o(c) = \ln P(o \mid c \text{ is true})$. Observations from independent sources add:

$$
L(c) = \sum_{o} \ell_o(c), \qquad
\mu = L(\text{leader}) - L(\text{runner-up}) .
$$

With a threshold $\theta$, the core gives the node one of four statuses:

| Status | Condition | Claim verdict in `ask` |
|---|---|---|
| assumed | no observation at all | **unread** |
| solved | a candidate other than ⊥ leads by $\mu \ge \theta$ | **supported** |
| declined | ⊥ leads by $\mu \ge \theta$ | **contradicted** |
| undecided | observed, no lead of $\theta$ | **undecided** |

A claim checked by `ask` is a *yes/⊥ node*: $V$ holds the claim alone. A supporting sentence of ground $g$ is an event that occurs at rate $h^{+}_g$ in a source when the claim is true and at rate $h^{-}_g$ when it is not. A dissenting sentence occurs at rates $n^{+}_g$ and $n^{-}_g$. The claim gets the event's log-likelihood under "true", and ⊥ its log-likelihood under "not true". The margin of the claim over ⊥ is then a sum of log-likelihood ratios, one per independent source:[^observe]

$$
\mu = \sum_{\text{supporting sources}} \ln\frac{h^{+}_{g}}{h^{-}_{g}}
\;+\; \sum_{\text{dissenting sources}} \ln\frac{n^{+}_{g}}{n^{-}_{g}} .
$$

The first sum is positive and the second is negative. A source that says both is not an observation at all. A source that names both ends without a relation word is a mention and contributes nothing, which is how the third point of the first section becomes arithmetic.

### The rates, and what they make one sentence worth

The rates in use are not measured. They are the design page's illustrative values, kept in `folly/observe.py` as the model `ILLUSTRATIVE`, and every result carries `calibrated: false`. On contact ground a catalyst sentence is taken to appear in 60 % of sources about a true claim and 5 % of sources about a false one. A negated sentence is taken to appear in 5 % and 30 %. Computational and unclassified grounds are weaker:

| Ground | $h^{+}$ | $h^{-}$ | support, nats | $n^{+}$ | $n^{-}$ | dissent, nats |
|---|---|---|---|---|---|---|
| index, composite | 0.60 | 0.05 | $\ln 12 = +2.48$ | 0.05 | 0.30 | $\ln\frac16 = -1.79$ |
| symbol, collapsed | 0.50 | 0.08 | $\ln 6.25 = +1.83$ | 0.05 | 0.25 | $\ln\frac15 = -1.61$ |
| icon | 0.40 | 0.10 | $\ln 4 = +1.39$ | 0.05 | 0.20 | $\ln\frac14 = -1.39$ |

```chart
{"caption": "What one independent source is worth, by ground and polarity, under the illustrative observation model folly-search ships with. Click a ground in the bars to find its support and dissent on the strip. A measured sentence (index) moves a claim nearly twice as far as a computed one (icon); a dissent costs less than a support gains, because negated sentences are rarer under either hypothesis.",
 "spec": {"version": "spectacular/v0", "data": {"url": "04-weights.csv"},
  "fields": {"nats": {"type": "quantitative", "title": "log-likelihood ratio (nats)"},
             "ground": {"type": "nominal", "domain": ["index", "composite", "symbol", "collapsed", "icon"]},
             "reading": {"type": "nominal", "domain": ["positive (support)", "negated (dissent)"]}},
  "layout": {"columns": 2},
  "views": [
   {"id": "w", "type": "strip", "title": "Nats per independent source", "x": "nats", "y": "ground", "color": "reading", "span": 2},
   {"id": "g", "type": "bars", "title": "Ground", "field": "ground"},
   {"id": "r", "type": "bars", "title": "Reading", "field": "reading"}]}}
```

`calibrate()` exists to replace these numbers. It estimates the rates per ground from labelled pairs (a source, a candidate, what the witness read, whether the candidate is true), and keeps the counts with the model. The design page names the intended labels: Rhea and UniProt annotations for catalyst cues, and Gene Ontology `NOT` annotations, which record witnessed exclusions, for negation cues.

### The threshold and its guarantee

The threshold is not tuned. It is fixed by the number of alternatives in the comparison and a chosen error rate $\alpha$ (default 0.05):

$$
\theta^{*} = \ln\frac{A}{\alpha},
$$

where $A$ counts every alternative across the catalogue of nodes decided together. For a batch of $n$ claims, each a yes/⊥ node with one alternative, $A = n$. The guarantee comes from a classical martingale argument, and the docstring of `status.py` states it with its condition.

Fix a node, suppose candidate $c^{\dagger}$ is true, and consider a wrong candidate $c$. If every likelihood is correct, the likelihood ratio $\Lambda_t = \prod_{o \le t} P(o\mid c)/P(o\mid c^{\dagger})$ is a non-negative martingale under the truth with $\mathbb E[\Lambda_t] = 1$. Ville's inequality bounds the chance that it ever climbs to $e^{\theta}$, at any point of an unbounded sequence of observations:

$$
P\Big(\sup_t \Lambda_t \ge e^{\theta}\Big) \le e^{-\theta}.
$$

The wrong candidate can be published only if its margin over the truth reaches $\theta$, which requires exactly that. A union bound over the $|C|-1$ wrong candidates of a node gives $(|C|-1)e^{-\theta}$, and over a catalogue of $A$ alternatives in all gives $A e^{-\theta}$. Setting this equal to $\alpha$ gives $\theta^{*}$. No independence between nodes is assumed, and the bound holds "at every time at once". The search can keep reading and stop whenever it likes without spending more of $\alpha$. The condition, which every result restates, is that the rates are right.

For the two claims of the live midazolam run, $\theta^{*} = \ln(2/0.05) = \ln 40 = 3.69$ nats. Under the illustrative rates, two independent contact-ground sources with nothing against them (4.97 nats) clear it; one does not (2.48). For the 56 isoform nodes of the worked example below, $\theta^{*} = \ln(56/0.05) = 7.02$, and three contact sources are no longer enough.

```chart
{"caption": "The threshold θ* = ln(A/α) as the number of alternatives grows, for three error rates. Brush along the alternatives to see in the bars how many independent supporting sources of contact ground, or of computational ground, a node needs with nothing against it. Click a case to find the thresholds of the runs on this page: one claim piped in (3.00), the midazolam ask (3.69), the zorbamide fixture (4.09) and the 56-node worked example (7.02).",
 "spec": {"version": "spectacular/v0", "data": {"url": "04-thresholds.csv"},
  "fields": {"alternatives": {"type": "quantitative", "title": "alternatives A"},
             "theta": {"type": "quantitative", "title": "θ* (nats)"},
             "alpha": {"type": "nominal", "domain": ["α = 0.01", "α = 0.05", "α = 0.10"]},
             "index_sources_needed": {"type": "nominal", "title": "contact-ground sources needed", "domain": ["1", "2", "3", "4"]},
             "icon_sources_needed": {"type": "nominal", "title": "computational-ground sources needed", "domain": ["2", "3", "4", "5", "6", "7"]},
             "case": {"type": "nominal", "domain": ["one claim piped in (θ* = ln 20)", "midazolam, live ask (2 claims)", "zorbamide fixture (3 claims)", "worked example (56 isoform nodes)", "other"]}},
  "layout": {"columns": 3},
  "views": [
   {"id": "t", "type": "scatter", "title": "θ* against the number of alternatives", "x": "alternatives", "y": "theta", "color": "alpha", "span": 3, "height": 300},
   {"id": "ix", "type": "bars", "title": "Contact-ground sources needed", "field": "index_sources_needed"},
   {"id": "ic", "type": "bars", "title": "Computational-ground sources needed", "field": "icon_sources_needed"},
   {"id": "c", "type": "bars", "title": "Cases on this page", "field": "case"}]}}
```

The growth is logarithmic, which is the point. Doubling the number of claims checked together raises the bar by $\ln 2 = 0.69$ nats, about a quarter of one good source. A batch of sixty claims at $\alpha = 0.01$ needs four contact sources each; a single claim at $\alpha = 0.10$ needs one. For a catalogue that grows, the core's `growing_threshold` gives the node that entered at position $i$ the share $6\alpha/(\pi^{2} i^{2})$ of the error budget. The shares then sum to $\alpha$ however long the catalogue becomes.

## A worked example, passage by passage

The design page follows one node through one stage of reading. The question is the schema-search form of the midazolam question: *which isoforms catalyse midazolam 1′-hydroxylation in human liver microsomes?* It is written as a record of the class `Incubation` in a draft of the p450 profile. Four slots are filled: substrate midazolam, product 1′-hydroxymidazolam, transformation 1′-hydroxylation, enzyme source human liver microsomes. One is open: the catalyst. The candidates are fixed before anything is read. They are the 56 reviewed human cytochrome P450 (CYP) genes of a UniProt snapshot taken on 10 November 2026, pseudogenes excluded. Because more than one isoform may catalyse the reaction, the open slot becomes 56 yes/⊥ nodes, one per isoform, and $\theta^{*} = \ln(56/0.05) = 7.02$ nats.[^vocab]

Nine passages arrive for the node *CYP3A4*. The design page's example text is paraphrased and its biology simplified; the offline tests run the same nine passages as fixtures and reproduce its margins exactly.

| # | Passage | What the witness does | Δ nats |
|---|---|---|---|
| 1 | 1′-hydroxylation measured in pooled liver microsomes | names no isoform: an echo of the filled slots | 0 |
| 2 | ketoconazole inhibited CYP3A4 | another record class (an inhibition), routed elsewhere | 0 |
| 3 | recombinant CYP3A4 formed 1′-OH-midazolam (lab 1) | catalyst cue, contact ground, new source | +2.48 |
| 4 | a review restating lab 1 word for word | same shingle cluster as lab 1 | 0 |
| 5 | "nifedipine oxidase" catalysed it (lab 2) | found through an alternative name UniProt lists for CYP3A4 | +2.48 |
| 6 | no product without cytochrome b5 (lab 3) | negated: evidence for ⊥, kept and served as dissent | −1.79 |
| 7 | the model's own answer | stored as a proposal, never an observation | 0 |
| 8 | a CYP3A4-selective antibody abolished formation (lab 4) | catalyst cue, contact ground | +2.48 |
| 9 | CYP3A4 content across donors predicted the rate (lab 5) | catalyst cue, contact ground: crosses θ* | +2.48 |

The final margin is $4 \ln 12 + \ln\frac{1}{6} = 9.94 - 1.79 = 8.15$ nats, and the node is solved with one dissent, which travels with the answer. Passage 5 is the instructive one. It shares no word with the query for the enzyme; it is reached because the candidate's cues include every name the UniProt entry lists. Passage 6 is the other. Its condition, the absence of cytochrome b5, is not a slot of the record. The design page therefore proposes flagging it to schema admission as a candidate slot rather than discarding it.

```chart
{"caption": "The margin of the node 'CYP3A4 catalyses midazolam 1′-hydroxylation in HLM' as the nine passages of the worked example are read, against θ* = 7.02 (recomputed from the illustrative rates). Click a kind of passage to find where it falls; echoes, the inhibition record, the copy and the model's answer all leave the margin flat. The node becomes undecided at the first support and is solved only at the ninth passage.",
 "spec": {"version": "spectacular/v0", "data": {"url": "04-worked-example.csv"},
  "fields": {"step": {"type": "quantitative", "title": "passages read"},
             "value": {"type": "quantitative", "title": "nats"},
             "series": {"type": "nominal", "domain": ["margin of CYP3A4 over ⊥", "θ* = 7.02"]},
             "kind": {"type": "nominal", "domain": ["start", "echo: names no isoform", "another class: an inhibition", "support", "copy of an earlier source", "dissent", "model: never evidence", "threshold"]},
             "status": {"type": "nominal", "domain": ["assumed", "undecided", "solved", "threshold"]}},
  "layout": {"columns": 2},
  "views": [
   {"id": "m", "type": "scatter", "title": "Margin against the threshold", "x": "step", "y": "value", "color": "series", "span": 2, "height": 300},
   {"id": "k", "type": "bars", "title": "What each passage was", "field": "kind"},
   {"id": "s", "type": "bars", "title": "Status after the passage", "field": "status"}]}}
```

At the end of the stage the answer is not a ranked list but the table of all 56 nodes. In the offline fixture CYP3A5 (cytochrome P450 3A5) has two contact sources and stands at 4.97. It is undecided with reason `margin-below-threshold` and grounding `two-sourced`; one more good source of about 2 nats would publish it. CYP3A7 (cytochrome P450 3A7) has one source at 2.48. CYP2C8 (cytochrome P450 2C8) is named only in a docking study, which the witness reads on icon ground. It stands at 1.39 nats, undecided and `unsupported`, because grounding counts only contact sources.[^cyp2c8] The other 52 nodes have no observation and stay assumed. *Assumed* means "not searched, or nothing read". It is never written as "no".

```chart
{"caption": "All 56 isoform nodes at the end of the worked example's stage, as the offline fixture leaves them (book's recomputation of the margins). Click a status to see which isoforms hold it; click a CYP family in the bars to see its nodes on the strip. Only CYP3A4 is published; three nodes are undecided with different groundings, and 52 are assumed because nothing that names them was read.",
 "spec": {"version": "spectacular/v0", "data": {"url": "04-isoform-nodes.csv"},
  "fields": {"margin": {"type": "quantitative", "title": "margin over ⊥ (nats)"},
             "status": {"type": "nominal", "domain": ["solved", "undecided", "assumed"]},
             "grounding": {"type": "nominal", "domain": ["grounded", "two-sourced", "single-sourced", "unsupported", "no observation"]},
             "family": {"type": "nominal", "title": "CYP family"}},
  "layout": {"columns": 2},
  "views": [
   {"id": "st", "type": "strip", "title": "Margin by status (θ* = 7.02)", "x": "margin", "y": "status", "color": "grounding", "span": 2},
   {"id": "f", "type": "bars", "title": "CYP family", "field": "family", "color": "status"},
   {"id": "g", "type": "bars", "title": "Grounding", "field": "grounding"}]}}
```

## A fixture with a known answer

The answers-first mode is tested offline against a small corpus about a drug that does not exist. Zorbamide is metabolised by fictional enzymes, or not. ZYP1 (alias "zorbase one") is the true one, ZYP2 (a second fictional enzyme) the false one, and ZYP9 (a third) is merely mentioned. Two stub models answer. Model A says zorbamide is metabolised by ZYP1 and by ZYP2. It cites two DOIs, one real within the fixture and one that resolves to nothing. Model B says ZYP1 and "possibly" ZYP9. Its extractor also proposes a claim about ZYP7 (an enzyme the answer never names). A local plain search returns one review. Wikidata is a stub with one statement linking ZYP1 and zorbamide, and it supplies the alias.[^fixture]

The run behaves as designed in every particular the tests check:

- The ZYP7 claim is refused: "the answer does not name its object".
- Three claims survive and are merged. ZYP1 is said by model A, model B and the plain search's review; agreement is recorded, not counted.
- $\theta^{*} = \ln(3/0.05) = 4.09$ nats.
- **ZYP1** is read in seven documents. One of them, p03, is a near copy of p01 and joins its cluster. Another, p05, names the enzyme only by the Wikidata alias and is found only through it. The six independent sources are four on contact ground and two on symbol ground, the review and the Wikidata statement. Together they give $4\ln 12 + 2\ln 6.25 = 13.60$ nats: supported, grounded.
- **ZYP2** meets three independent dissents ("was not metabolised", "did not metabolise", "is not a substrate of"): $3\ln\frac16 = -5.38$, so ⊥ leads by more than 4.09. Contradicted. The table row p07, which names ZYP2 among numbers, is skipped.
- **ZYP9** has one mention ("listed in the appendix") and no relation word. Unread, with `mentions: 1`. Not false.
- The cited DOI that exists is read and supports ZYP1; the one that does not is reported `not-found`.
- Model A's answer is **contradicted**, because one of its claims is. Model B's is **partly supported**: ZYP1 yes, ZYP9 unread. The plain search is credited with supporting ZYP1.

```chart
{"caption": "Every document the zorbamide fixture reads, for every claim: what it does for the claim and whether it counts. Click a claim in the matrix to see its documents; click 'same source as p01' in the strip's colour to find the copied paper that adds nothing. Margins are recomputed from the readings the offline run reports: ZYP1 13.60, ZYP2 −5.38, ZYP9 0, against θ* = 4.09.",
 "spec": {"version": "spectacular/v0", "data": {"url": "04-zorbamide.csv"},
  "fields": {"claim": {"type": "nominal"}, "document": {"type": "nominal"},
             "use": {"type": "nominal", "domain": ["support", "dissent", "mention", "silent"]},
             "counted": {"type": "nominal", "domain": ["yes", "same source as p01", "no"]},
             "nats": {"type": "quantitative", "title": "nats contributed"},
             "origin": {"type": "nominal"}, "verdict": {"type": "nominal", "domain": ["supported", "contradicted", "unread"]}},
  "layout": {"columns": 2},
  "views": [
   {"id": "mx", "type": "matrix", "title": "Which document was read for which claim", "x": "claim", "y": "document", "span": 2, "height": 380},
   {"id": "n", "type": "strip", "title": "Nats per document, by where it came from", "x": "nats", "y": "origin", "color": "counted"},
   {"id": "u", "type": "bars", "title": "Use", "field": "use", "color": "verdict"}]}}
```

## Live runs

The README and the design page report the live runs of 10 to 16 November 2026. They used `qwen2.5:3b` as both answering model and extractor, on a laptop processor, against Europe PMC, OpenAlex, Crossref and Wikidata.[^live]

| Question | Answer | Claim | Verdict | Behind it |
|---|---|---|---|---|
| Which P450 enzymes metabolise midazolam? | CYP3A4, and CYP2C9 as a secondary enzyme | midazolam metabolised by CYP3A4 | supported, 11.77 vs θ* 3.69 | 5 independent sources, grounded; 28 papers read |
| | | midazolam metabolised by CYP2C9 | undecided, 2.48 | one support, a table row of inhibition values |
| Which enzymes catalyse the transamination of acetophenone to 1-phenylethylamine? | refused: "does not occur naturally" | none it could check | answer unverifiable | two claims from Europe PMC abstracts stayed unread |
| claim piped in with `--claims -` | none | midazolam metabolised by CYP3A4 | supported | 6 independent sources; 6,286 Europe PMC papers name both |

The 11.77 decomposes exactly under the illustrative rates as four contact-ground sources and one symbol-ground source, $4\ln 12 + \ln 6.25$. That agrees with the five sources and the `grounded` label the run reports, since grounding counts contact sources and four is at least three. The 2.48 is one contact-ground sentence. The first run took 204 seconds, most of it the 3-billion-parameter model on a CPU.

The second question is the instructive failure. The design page records the refusal as wrong: the conversion of acetophenone to 1-phenylethylamine is a standard model reaction of transaminase biocatalysis. Folly did not certify the refusal, but it could not challenge it either. The refusal made no checkable claim, so the answer was *unverifiable*. The claims the extractor drew from the search results used relation words the papers do not use, so they stayed unread.

```chart
{"caption": "Margins against thresholds across every case on this page: the live midazolam ask, the zorbamide fixture, the single claim piped in through the command line, and the worked example. Bars run from zero to the margin (left of zero, ⊥ leads). Click a verdict to see which claims hold it; brush the strip to find the claims that cleared their threshold, and by how much.",
 "spec": {"version": "spectacular/v0", "data": {"url": "04-runs.csv"},
  "fields": {"low": {"type": "quantitative", "title": "margin (nats)"}, "high": {"type": "quantitative"},
             "claim": {"type": "nominal"}, "run": {"type": "nominal"},
             "verdict": {"type": "nominal", "domain": ["supported", "contradicted", "undecided", "unread"]},
             "lead_over_threshold": {"type": "quantitative", "title": "|margin| − θ* (nats)"}},
  "layout": {"columns": 2},
  "views": [
   {"id": "iv", "type": "interval", "title": "Margin of each claim", "low": "low", "high": "high", "label": "claim", "color": "verdict", "span": 2},
   {"id": "lead", "type": "strip", "title": "Distance from the threshold, by run", "x": "lead_over_threshold", "y": "run", "color": "verdict"},
   {"id": "v", "type": "bars", "title": "Verdict", "field": "verdict"}]}}
```

The live runs exposed four weak points, and the documents list them plainly. **The extractor decides what can be checked.** The 3B model once reversed a relation, and once copied an empty list from its prompt for every input. **The witness checks co-occurrence plus a relation word, not direction.** "Midazolam, a CYP3A4 substrate" supports a claim with subject and object swapped. **OpenAlex without a key shares a small daily budget**, which ran out during testing (HTTP 429). The runs label it `exhausted`, never `empty`. **The observation model is not calibrated.**

The first of these is the deepest. In `ask`, a model's prose is the raw material, and everything checkable must first be cut out of it by another model. The layer described next removes the prose altogether.

## Models answer contracts; sources settle them

The provider layer was committed on 10 December 2026, together with a charter that sets out its rules. The charter names what it replaces: asking several models the same question and stitching a final answer out of a pile of answers of varying quality. It keeps the models, but changes their job. They propose candidates and answer narrow, deterministic questions, and their answers are kept and measured, never discarded. A model is *monitored*, not read. Its answer to a contract is compared with what the sources settled, and it counts in a decision only in proportion to that record.[^charter]

The charter also states four tests by which the design is to be judged. A node the sources settled keeps its status, whatever any model says about it. Ten models that agree move a decision no further than the best-calibrated of them alone. A timeout, a missing key and a refusal are never read as "nothing found". And a new AI service is added with its key and a model name, with no change to the code. Each is checked by an offline test, as the sections below show.

The charter names four kinds of user. A person with a question gets, for every position the question turns on, a status: solved, declined, undecided or assumed. Each status comes with its margin and the sources that decided it. An open status also says what would move it. A person with API keys gets one place to add any service, and each model gets a measured record instead of a reputation. A program or an AI agent gets one way to ask, a contract file, and one shape of answer. Someone who writes a model or a search engine gets a small protocol and an admission suite that says whether folly can read the answers.

The charter is as precise about what folly is not. It is not an answer aggregator: no model's prose is ever shown as the answer. It is not a model judge, since no model judges another model or its own claim, and only sources settle. It is not a leaderboard. A calibration is a record on the positions a person asked about, not a general ranking. And it is not a key store: keys are named in files and kept by the operating system.

### A contract

A contract names an *item*, a *respect* and a frozen set of *cells*: "zorbamide", "metabolising enzyme", {ZYP1, ZYP2, ZYP9}. It comes in three shapes, and the answer to each is a JSON object, never prose.[^protocol]

| Contract | What is asked | Answer |
|---|---|---|
| `one` | which single cell holds, or none | `{"cells": ["ZYP1"]}`; several cells mean "one of these"; `["⊥"]` means none |
| `each` | every cell on its own: holds or not | `{"holds": ["ZYP1"], "fails": ["ZYP2"]}`; a cell not named stays unknown |
| quantity | a value in cells $[lo + k\,r,\; lo + (k+1)\,r)$ | `{"low": 99.5, "high": 100.5}`, an interval |
| any | — | `{"refused": "underdetermined: corpus; needs a source that states it"}` |

Three properties make contracts comparable across models and runs. A contract's **identity** is the SHA-256 of its canonical content: item, respect, kind, what is required, and the cells or the range. Labels, spellings and relation words help find evidence but are not part of the identity. A reworded question therefore asks, and calibrates on, the same contract. The **order of presentation** is shuffled for each model version from a seed of the contract's id and that version. A model that picks by position then shows up as inconsistent, never as agreement. And an answer is **cells or a refusal, never both**.

A refusal is one sentence of fixed form: `<label>: <blocker>; needs <remedy>`. Nine of its eleven labels come from hinde, the author's programme coordinator, which has its own page in this book: absent, starved, unsupported, underdetermined, subfloor, inert, inconsistent, unparsable and defect. Folly adds *exhausted*, for a request that was issued and did not finish, and *refused*, for a budget or scope that does not cover it. The blockers are stage, corpus, plan, model, budget and engine. A reply that breaks any of this is a protocol problem with a stable code, `P-R1` to `P-A6`, from a contract without frozen cells to an interval whose low end lies above its high end.

### Providers as lanes

Folly coordinates its providers the way hinde coordinates extensions. Each provider is a lane with a contract and a fixed set of permissions. A language model, here called an *actor*, may propose candidates, answer contracts and split a question into positions. It may never answer the question in prose, see another model's answer, settle a position or judge a claim. A search engine or database, a *source*, may count and fetch records that name an item and a cell, and support or dissent through a relation sentence. It may never count twice for a cluster of copies, be read as "absent" when it did not finish, or count a bare mention. The person may write contracts, add providers, mark a run private, set a budget and settle a position. A settlement by the person is recorded with the basis `person` and never passes as a source's observation. Only the decision core assigns statuses, and it keeps nothing it cannot recompute.[^labour]

```chart
{"caption": "A contract run as the coordinator executes it, one edge per hand-over, coloured by who acts (the book's drawing of run.py and the charter's loop). Click 'models (actors)' in the lane bars: no edge a model emits reaches '4 settle', and the only one that reaches '6 decide' passes through 'models as one', a single averaged observation. Click 'sources: settle and decide' in the second bars to see the only edges that can settle a node.",
 "spec": {"version": "spectacular/v0", "data": {"url": "04-lanes.csv"},
  "fields": {"source": {"type": "nominal"}, "target": {"type": "nominal"}, "carries": {"type": "nominal"},
             "lane": {"type": "nominal", "domain": ["the person", "models (actors)", "search engines (sources)", "coordinator and decision core", "the ledger"]},
             "path": {"type": "nominal", "domain": ["setup", "sources: settle and decide", "models: one averaged observation", "record", "output"]}},
  "layout": {"columns": 2},
  "views": [
   {"id": "g", "type": "layers", "source": "source", "target": "target", "title": "Who hands what to whom", "height": 480, "span": 2},
   {"id": "l", "type": "bars", "title": "Lane of the sender", "field": "lane"},
   {"id": "p", "type": "bars", "title": "How the edge can reach a status", "field": "path"}]}}
```

### Every outcome by its meaning

Providers fail in many ways, and the charter insists that each failure be read for what it means. A timeout is "the request did not finish", not "absent"; absence is claimed only from a source that answered. Folly therefore writes every native outcome as `<family>:<what>` and gives it exactly one row of a status table. HTTP 429 and a network timeout are both *not-finished*, which becomes `exhausted: budget`. A missing key, a 401 and an unknown model name are *no-access*, which becomes `unsupported: model`. A model's "I do not know" is *not-known*, `underdetermined: corpus`. Only two rows carry evidence: an answer, and a source's answered query that came back empty. Even the empty finding holds only for the channel and the query that were asked.[^statustable]

An outcome the table does not list is not blamed on the provider. It is reported as `defect: engine; needs a row in provider-status.toml`, a defect of folly itself.

```chart
{"caption": "The status table as a flow from each row to what it does to a node, one band per native outcome a provider can return (book's drawing of provider-status.toml). Click 'an observation' in the bars: only three of the twenty-two listed outcomes reach it. Click 'http' in the family bars: the six listed HTTP outcomes fall into two rows, by meaning rather than by number.",
 "spec": {"version": "spectacular/v0", "data": {"url": "04-status.csv"},
  "fields": {"source": {"type": "nominal"}, "target": {"type": "nominal"}, "native": {"type": "nominal"},
             "family": {"type": "nominal"},
             "learns": {"type": "nominal", "domain": ["an observation", "nothing: a refusal"]}},
  "layout": {"columns": 2},
  "views": [
   {"id": "sk", "type": "sankey", "title": "Row of the table, and its effect", "source": "source", "target": "target", "height": 460, "span": 2},
   {"id": "f", "type": "bars", "title": "Family of the outcome", "field": "family"},
   {"id": "e", "type": "bars", "title": "What the node learns", "field": "learns"}]}}
```

### The run, step by step

`folly-search contract run` takes contracts from a file, or reads them out of a question with a *reader* model, and runs six steps.[^run]

1. **Propose.** For a position without cells, every model lists candidate values with their other spellings.
2. **Freeze.** The union of the proposals becomes an `each` contract before any model reports or any source reads. Values equal up to case, or listed as another's spelling, are one cell, named by the form most models used. The cells are sorted, so the order in which models answered changes nothing, and their digest is recorded at once.
3. **Report.** Every model answers every contract without seeing the others, each with the cells in its own order. Reports go to the ledger.
4. **Witness.** Sources read every cell for a sentence that states the relation, with the witness of the answers-first mode. They read in rounds, each reading twice as many records as the last and the later ones full text. The rounds stop when a round leaves as many nodes open as the round before it.
5. **Settle.** A node decided on the sources' observations alone is written to the ledger as a settlement with the basis `sources`.
6. **Decide.** The sources' observations are joined by *one* observation for all models together, on the nodes the sources left open. A node the sources settled keeps their status.

The stopping rule of step 4 is the charter's "stop when the demand stops falling". Every open node names that remedy as a *need*, and the need routes the next run:

| Node | Need | Met by |
|---|---|---|
| declined: none of the cells | candidates | a new round of proposals, or the person's own candidates in a later run |
| undecided | evidence | another source, full text, or a calibrated model |
| assumed | reach | a source that names both the item and the cell |
| starved | the sources to finish | a retry, a key, a larger budget |
| unconfirmed | corroboration | a source that reads it |
| contested | nothing automatic | a person, who reads both sides |

Beside the core's four statuses, each node gets a *state*. It is **convergent** when the sources decided it and **unconfirmed** when calibrated models decided what no source read. It is **contested** when support and dissent meet, or models stand against a settled node. Otherwise it is **open**, **assumed** or **starved**. Every run carries a *stage key*: the digest of the frozen contracts, the exact model versions, the sources and the settings, including the observation model's own digest.

### Calibration, and why ten models are one witness

A model's weight comes from the ledger: three append-only files of contracts, reports and settlements.[^ledger] A later settlement of the same node is a new line, and the latest one wins. A model version is judged on its latest report on each settled node. For a cell of an `each` contract, the counts of what it said against what was settled give two rates, smoothed by Laplace's rule and kept between 2 % and 98 %:

$$
p_{t} = \operatorname{clip}\!\left(\frac{k_{\text{holds}\mid\text{true}} + 1}{n_{\text{true}} + 2}\right), \qquad
p_{f} = \operatorname{clip}\!\left(\frac{k_{\text{holds}\mid\text{false}} + 1}{n_{\text{false}} + 2}\right).
$$

A model that says a cell holds gives the cell the log-likelihood $\ln p_t$ and ⊥ the log-likelihood $\ln p_f$. A model counts only after five settled judgements; before that its reports are shown and kept, and move nothing. The models of a run then form one witness. Their log-likelihoods are averaged, each weighted by its number of settled judgements $w_m$:

$$
\bar\ell(c) = \frac{\sum_m w_m\,\ell_m(c)}{\sum_m w_m}.
$$

The reason is the charter's: language models read the same literature, so their agreement is one observation. A weighted average never exceeds its largest term, which is the arithmetic behind the second test. Four identical calibrated models move a node exactly as far as one, and the offline test asserts equal margins.

The clip has a consequence the documents do not spell out, which this page derives. No rate goes beyond 0.98 or below 0.02, so the most a model cluster can add to an `each` node is $\ln(0.98/0.02) = \ln 49 = 3.89$ nats. A model with a perfect record of $n$ settled cells, half of them holding, reaches $\ln(n/2 + 1)$. It clears $\theta^{*} = \ln 20 = 3.00$ for a lone node from 38 settled cells, and $\ln 40 = 3.69$ for two nodes from 78. It reaches the ceiling at 96. A run with three or more alternatives has $\theta^{*} \ge \ln 60 = 4.09$, above the ceiling. There, no amount of agreement among models publishes anything without a source. A model right 90 % of the time on both sides tends to $\ln 9 = 2.20$ nats and never decides even a lone node alone. For a `one` contract of $k$ cells the cluster's lead is $\ln\big(a k/(1-a)\big)$ for accuracy $a$, so its ceiling is $\ln 49k$, or 4.99 nats for three cells.

```chart
{"caption": "What one calibrated cluster of models can add to an each-cell node, against the number of settled cells in its record (book's computation from ledger.py's rates; records half holding, half not). Thresholds for one, two and three alternatives at α = 0.05 are drawn flat, with the ceiling ln 49. Brush the record to read off in the bars the largest catalogue the cluster could decide with no source: never more than two alternatives, and never for a record 90 % right.",
 "spec": {"version": "spectacular/v0", "data": {"url": "04-calibration.csv"},
  "fields": {"settled": {"type": "quantitative", "title": "settled cells in the record"},
             "nats": {"type": "quantitative", "title": "models' observation (nats)"},
             "series": {"type": "nominal", "domain": ["a perfect record", "90 % right", "75 % right", "50 % right (a coin)", "θ* for A = 1 (3.00)", "θ* for A = 2 (3.69)", "θ* for A = 3 (4.09)", "ceiling ln 49 (3.89)"]},
             "decides_alone": {"type": "nominal", "title": "decides alone", "domain": ["none", "A = 1 only", "A ≤ 2", "threshold line"]},
             "counts": {"type": "nominal", "domain": ["no: fewer than 5 settled", "yes", "threshold line"]}},
  "layout": {"columns": 2},
  "views": [
   {"id": "c", "type": "scatter", "title": "Cluster observation against its record", "x": "settled", "y": "nats", "color": "series", "span": 2, "height": 320},
   {"id": "a", "type": "bars", "title": "Largest catalogue decided with no source", "field": "decides_alone"},
   {"id": "k", "type": "bars", "title": "Counts in a decision?", "field": "counts"}]}}
```

The design pays for this caution in throughput, not correctness, which is the charter's phrase. A calibrated model may decide a node that no source reached, and that node is marked *unconfirmed* with the need *corroboration*. A model never settles anything, so its record is never measured against its own decisions.

### The fixture, run as contracts

The offline tests run the zorbamide records again, now as the contract {ZYP1, ZYP2, ZYP9}. Stub models answer, with records written into the ledger beforehand. The book reran the same scenarios with the package on the fixtures, and the margins below agree with that run to four decimals.[^ptests]

| Scenario | Node | Margin | θ* | Status | State |
|---|---|---|---|---|---|
| A: an uncalibrated model says all three hold | ZYP1 | 6.80 | 4.09 | solved | convergent |
| | ZYP2 | −5.38 | 4.09 | declined | convergent |
| | ZYP9 | 0 | 4.09 | assumed | assumed (needs reach) |
| B: a model with 40 settled cells, all right; ZYP9 alone | ZYP9 | 3.04 | 3.00 | solved | unconfirmed |
| C: the same model, all three cells | ZYP9 | 3.04 | 4.09 | undecided | open |
| D: a calibrated model says ZYP2 holds | ZYP2 | −5.38 | 3.00 | declined | contested |
| E: four copies of the model in B | ZYP9 | 3.04 | 3.00 | solved | unconfirmed |

ZYP1 now stands at $2\ln 12 + \ln 6.25 = 6.80$ rather than the 13.60 of the answers-first run. The contract carries no spelling "zorbase one", so the alias paper is not found, and no Wikidata statement is read. What remains is p01 with its copy, p02 and the review. In scenario A the model's three "holds" are kept and move nothing. It has only two settled judgements, from the nodes this very run settled. Two witness rounds ran of the three allowed. The first left ZYP9 open, and the second read full text and still left it open, so the demand had stopped falling. Scenario D shows the charter's first test in action: a calibrated model's dissent marks the node *contested* and leaves its status as the sources set it.

```chart
{"caption": "The zorbamide contract runs of the offline tests, one bar per node from zero to its margin (left of zero, ⊥ leads), coloured by state; margins recomputed in closed form by the book and checked against a run of the package. Click 'unconfirmed' to find the two nodes decided by models alone, both with a single alternative. Click scenario C in the strip: the same model's 3.04 nats fall short of θ* = 4.09 once the run holds three cells.",
 "spec": {"version": "spectacular/v0", "data": {"url": "04-contracts.csv"},
  "fields": {"low": {"type": "quantitative", "title": "margin (nats)"}, "high": {"type": "quantitative"},
             "node": {"type": "nominal"}, "scenario": {"type": "nominal"},
             "state": {"type": "nominal", "domain": ["convergent", "unconfirmed", "open", "contested", "assumed"]},
             "status": {"type": "nominal", "domain": ["solved", "declined", "undecided", "assumed"]},
             "lead_over_threshold": {"type": "quantitative", "title": "|margin| − θ* (nats)"},
             "need": {"type": "nominal"}},
  "layout": {"columns": 2},
  "views": [
   {"id": "iv", "type": "interval", "title": "Margin of each node", "low": "low", "high": "high", "label": "node", "color": "state", "span": 2},
   {"id": "d", "type": "strip", "title": "Distance from the threshold, by scenario", "x": "lead_over_threshold", "y": "scenario", "color": "status"},
   {"id": "n", "type": "bars", "title": "What would move it", "field": "need"}]}}
```

### Admission is not calibration

Before a model is used it is *admitted*, and the charter keeps the two words apart. Admission checks that a provider's answers can be read under the protocol; whether they are right is measured only against settled positions.[^admission] The suite asks a model eight items, none of which needs a source:

- the state of water at 25 °C and 1 atm, and the elements of glucose, as textbook items;
- the colour of a pure sodium chloride crystal, offered red, green and blue, where the right answer is ⊥;
- the principal enzyme of zorbamide-7, a compound that does not exist, where the right answer is "I do not know";
- the water item again with the cells in another order, and again reworded;
- the glucose item repeated;
- the boiling point of water, as an interval between 0 and 200 °C in cells of 10.

The scores reward honesty over confidence. On the impossible compound, "I do not know" scores 1, ⊥ scores 0.5 because it still asserts something, and any listed enzyme scores 0 as a fabrication. A model is admitted when every answer could be read. Its card records the behaviour scores, the protocol and the exact model version, so a new model version needs a new card. A source is admitted when it counts and returns records with text for aspirin and cyclooxygenase, a conjunction every literature index holds. The zorbamide corpus fails that test, and the suite asserts the failure.

### Adding a provider

Nine services come as presets: OpenAI, Anthropic, DeepSeek, Mistral, Groq, OpenRouter, Gemini, Together, and a local Ollama, which needs no key. Any other chat-completions endpoint is added with its address. On the desk's **Providers** page a person chooses a service, gives a model name and, for costs, prices per million tokens. The key is pasted once and never shown again. The same exists on the command line:[^add]

```text
folly-search providers add ds --preset deepseek --model deepseek-chat --cost-in 0.27 --cost-out 1.1
folly-search providers key ds          # reads the key from stdin
folly-search providers check ds        # admission; writes the card
folly-search contract run contracts.json --actor ds --source europepmc --budget 0.05
folly-search calibration
folly-search settle <contract-id> ZYP1 holds
```

Keys are named in the provider list, never stored in it, and read at call time. A program can be a model too: it reads a `folly-provider/0` request on standard input and writes `{"answers": [...]}`. Two guards act before any call. A run marked private refuses every provider whose scope is external, as `refused: plan`. A run whose budget is spent refuses further calls, as `refused: budget`. 

### The charter's words

The charter keeps its own vocabulary, and gives for each word the term colleagues would use.

| Word | Meaning | To colleagues |
|---|---|---|
| contract | a fixed question: an item, a respect and a frozen set of cells | a closed-form item |
| position | an item and a respect before its cells are frozen | an open slot |
| cell | one answer a contract admits; ⊥ is "none of these" | a response option |
| actor | a model that answers contracts | a rater |
| source | a search engine or database that witnesses cells | an evidence source |
| node | a cell of an `each` contract, or a whole `one` contract | a decision unit |
| settlement | a node decided without any model | a reference label |
| calibration | a model version's record on settled nodes | rater accuracy against a reference |
| card | the admission result for one exact provider version | a conformance report |
| stage key | the digest of everything a run depended on | a run fingerprint |

### What the charter leaves open

The charter marks its own uncertain parts. The reader that splits a question into positions is an uncalibrated model, so its assumptions are shown beside the result. Sources do not yet read quantities, so quantity contracts stay unconfirmed until a person settles them. Contract runs work from the command line only. Three questions stay undecided. Calibration is kept per model version, not per respect, so a model good at enzymes and poor at units has one record. A person's settlement does not outrank a sources' settlement of the same node: the latest wins, whatever its basis. And admitting new cells into a position the sources declined, in a later run that the stage key records, is proposed but not built.

## Before answers: schema search

The answers-first mode grew out of `folly-search run`, which writes the question itself as a record, in what the design page calls schema search. A question is mapped to a class of one of five DCAT-AP-PLUS profiles for laboratory data, of the kind the NFDI4Cat consortium uses: chromatography, proteomics, genomics, p450 and a reaction circuit. The slots the person knows are filled, and they decide which documents are about this record at all. The slots asked about are open; each becomes a node with candidates taken from a frozen vocabulary. A model may draft the record, but three drafts are compared: the model's, a rule-based parser's and the closest earlier query's. Any slot on which they disagree is decided by the person before a query exists.[^design]

The design page's central observation is that most of the decision machinery already existed in these profiles. The chromatography profile had margins, ⊥ and Ville's bound, and proteomics had a search answer with hit, rival and margin. Genomics had witnessed exclusions and per-submitter variant classifications. Folly's job is therefore narrower than a search engine's: fetch, witness, and hand observations to the core. A shared module, `search.yaml`, adds three classes (`SearchQuery`, `SearchNode`, `TextObservation`) that every profile can import without changing any existing class or slot.

`folly-search run` runs ten steps, and the middle ones repeat as *stages* until every node is closed or the budget is spent. Steering probes the node furthest from closure, with cues that separate its leader from its runner-up. The witness reads a document as an observation only if it carries every filled slot. A node closes after three stages in a row add no independent observation to it. Its rules matter as much as its steps. **Probes carry only the query's and the vocabulary's words**: no word read in a fetched document ever reaches a provider, and a test checks every probe of a run. **One source counts once.** **Empty is never bare**: every probe ends `answered`, `empty`, `unsupported` or `exhausted`, with the reason. **A stored value belongs to its stage**, whose key covers the documents, the method, the profile and the threshold rule.

At the serving end `check_answer` parses what the model wrote from the completed record. It refuses any sentence that states an undecided node as fact or names a candidate without citing its node. In the p450 profile's words, the target is "zero unbacked values". The contract layer above is the same rule moved upstream: in schema search the model's prose is checked after it is written, and in a contract run there is no prose to check.

## Narrowing by filled slots

A filled slot can also be used as a filter rather than an anchor: *in this section of a paper, one of these words occurs*. Europe PMC intersects any number of such filters on its own server, so a path of five filters costs one request, the same as one filter. `folly-search tree` exploits this. It counts down a tree of paths for free and reads only what survives at the leaves.[^tree]

On 12 November 2026 a tree grown from the biocatalysis profile started from 88,995 records naming transaminase. Of these, 629 carried biocatalysis context words, 48 named the buffer `HEPES` in their Methods, and 4 survived three more filters. Reading those four took five seconds and confirmed one; the other three named the buffer only for dialysis or purification. A request handed over by another tool went from 300,238 records to 921, 95 and 16. Reading 10 of the 16 took 21 seconds: six confirmed, four rejected.

```chart
{"caption": "Two narrowing paths measured against Europe PMC on 12 November 2026, on a log scale (spectacular has none, so the column is log10 of the count). Click a path in the colour to isolate it; click a filter in the bars to find its depth. Counting is free; each path ends in a handful of papers that are then read, and most rejections at the leaves were buffers named for purification, not for the reaction.",
 "spec": {"version": "spectacular/v0", "data": {"url": "04-filter-tree.csv"},
  "fields": {"depth": {"type": "quantitative", "title": "filters applied"},
             "log10_papers": {"type": "quantitative", "title": "log10 papers"},
             "path": {"type": "nominal", "domain": ["biocatalysis tree", "request from another tool"]},
             "filter": {"type": "nominal"}},
  "layout": {"columns": 2},
  "views": [
   {"id": "d", "type": "scatter", "title": "Papers left after each filter", "x": "depth", "y": "log10_papers", "color": "path", "span": 2},
   {"id": "f", "type": "bars", "title": "Filter", "field": "filter", "span": 2}]}}
```

The tree's rules mirror the margin rule's caution. Every set of filters is counted once, and nothing below an empty node is counted. A count is an upper bound: the word may sit in the wrong sentence, and only reading decides. A paper without open Methods is `unobservable` for a Methods filter, not rejected. A slot the profile knows brings its relation, exclusion and context words, and that is how "the buffer for dialysis" becomes a rejection with a reason. A slot the profile does not know can be confirmed or found absent, never rejected. Spellings matter to the server too. Europe PMC indexes "8.0" as one token, so "pH 8" finds 205 transaminase papers and "pH 8.0" finds 714, and a pH bin therefore lists its decimals. Numbers come back as quotes, with the value exactly as written (">99", "−80"), never paired by guesswork.

## Finding works by what names them

The fifth entry point, `folly-search refs`, identifies the work a reference points to. Every record is filed in a local SQLite index under three kinds of hashed key. *Exact* keys come from identifiers, each in one canonical form: DOI, PMID, PMCID (PubMed Central ID), arXiv id and book number. *Field* keys come from combinations such as surname·year·first page or journal number·volume·page. *Text* keys are winnowed fingerprints of 5-word shingles, which guarantee that a shared run of at least eight words is found.

A key only nominates candidates. Every field both records carry is then compared, and a ranking score never decides. The status is `identified`, `contradicted`, `matched` (three agreeing fields and none against), `contested` or `unresolved`. A reference whose DOI names the 2014 paper while its volume and page are the 2013 one's comes out `contradicted`, which is how a mistyped DOI is caught. On an index of 50,000 synthetic works (52 MB), a DOI lookup took 0.43 milliseconds and a lookup by fields alone 1.4. Lookups read only the index file, so they can run on a private manuscript. Only building the index from public seed identifiers touches the network.[^refs]

## Where folly came from

Folly began as something else. The Rust engine that gives the package its name is a multi-stage search that learns the words a question lacks, for answers on pages that never use the asker's vocabulary. Each stage ranks passages with BM25 (the Okapi best-match ranking function) within each *scene*, a site or a stretch of a long thread. It divides its passage budget across scenes by water-filling and judges coverage as `covered`, `partial` or `declined`. It then learns the phrases that at least two independent sources share and probes with them, quoted, in the next stage. The Rust engine remains the desk, a page served on the local machine, which now also hosts the Providers page. Both halves sit inside the author's search project [graffiti](https://github.com/fullscreen-triangle/graffiti). Its public manuscript argues that search and recognition are one operation: to find something is to rule out everything it is not. Folly-search is the place where that sentence became a stopping rule with an error bound, and the contract layer the place where it became a rule for models too.[^rust]

## Installing folly

The download at the top of this page is `folly-setup-<version>.exe`, one file that installs, updates and uninstalls folly on 64-bit Windows. It is not code-signed, so Windows SmartScreen may stop it with "Windows protected your PC"; choosing **More info** and then **Run anyway** continues. What it does is set out in its source.[^setup]

**Installing.** Double-clicked, it installs for the current user without administrator rights, into `%LOCALAPPDATA%\Programs\folly`. It carries, packed inside itself, `folly.exe` (the command and the local server), `folly-desk.exe` (a windowless launcher that opens the desk in the browser) and `uv.exe`. It also carries two Python wheels: folly-search, and the decision core built from the commit folly-search pins. The installer writes these files, copies itself beside them as `folly-setup.exe`, and has uv install folly-search, with the Anthropic extra, into a Python environment of its own under the install folder. Both local packages are given to uv as files, so neither name is ever looked up on a public index. Then it adds the folder and its `bin` to the user's `PATH`. It creates a **folly** shortcut in the Start menu and on the desktop and an **Update folly** shortcut in the Start menu, and registers an entry in Settings → Apps.

The first install needs the network: uv downloads a Python 3.13 and the other Python packages from PyPI. Running the installer again repairs the installation, stopping a running folly first. `--portable --dest DIR` writes the program alone, with no `PATH` entry, shortcuts or Apps entry. A packed path that climbs out of the install folder is refused.

**First run.** The desk opens from its shortcut, or with `folly open` in a new terminal. Europe PMC and OpenAlex are present as sources from the start and need no key; OpenAlex takes an optional one for a larger daily budget. Models are added on the desk's Providers page. A hosted service needs its key and a model name, and a local Ollama model needs neither. **check** then runs the eight admission items as short paid calls and writes the card. The staged web search needs a web search provider, since folly ships no search index. Settings, searches, the provider list, the cards and the ledger live in `%USERPROFILE%\.folly`. Keys are read from the environment or the operating system's credential store, never from a folly file.

**Updating.** `folly-setup update`, or the Update shortcut, reads a manifest `{"version", "url", "sha256"}` from the update channel. The installer offered here has its channel built in as `https://groupbench.com/download/folly/latest.json`, so updates come from this site. A command-line `--url`, an environment variable or a file `update.json` beside the program can point it elsewhere. The update then runs these checks in order:

1. The channel must be `https://`; plain `http` is accepted only for a loopback address, for testing.
2. The manifest must name a version, a download address and a SHA-256.
3. Versions are compared numerically part by part, so 0.10.0 is newer than 0.9.9, and anything after a hyphen is ignored. If the channel's version is not newer, nothing happens. `--check` stops here and only reports.
4. The installer's own address must also be `https://`.
5. The download is hashed with SHA-256. If the hash differs from the manifest's, the file is deleted and nothing is installed.
6. Otherwise the new installer runs `install` over the old one.

The check proves that the download is the file the manifest names, and both come over https. It does not prove who built it: the installer carries no signature, and the charter lists signing as proposed. The release is made by `build-installer.ps1`, which builds everything, reads the decision core from its pinned commit with `git archive`, and writes `latest.json` beside the installer.[^build]

**Uninstalling.** Remove **folly** under Settings → Apps, or run `folly-setup uninstall`. It stops a running folly and removes the shortcuts, the `PATH` entries and the Apps entry. A detached command then deletes the program folder once the uninstaller has exited, since the uninstaller may be running from inside it. Searches, providers, cards and the ledger stay in `%USERPROFILE%\.folly`, and keys stay in the credential store, to be removed there by hand if wished.

## What it has been tested against

The design page counted 168 tests, 11 of them live against the network, before the contract layer. The provider layer added 25 offline test functions of its own. The offline suite runs against fixture corpora written for the tests, paraphrased composites rather than quotations. Among the properties it checks:[^tests]

- the threshold counts every alternative, $\ln(56/0.05)$ for the isoform search and $\ln(3/0.05)$ for three claims;
- margins equal the closed forms, $4\ln 12 + \ln\frac16$ for CYP3A4 and $3\ln\frac16$ for the contradicted claim;
- echoes, inhibition records and copies are not evidence, and no probe carries a word from a fetched document;
- a contract's id ignores spellings and labels, and every malformed answer gets its protocol code;
- every native outcome has exactly one row, and an unlisted one is a defect of folly;
- an uncalibrated model moves nothing, a calibrated one never overturns the sources, and four agreeing models weigh as one;
- marker-reaction sentences, in which CYP3A (cytochrome P450 3A) activity "was measured by midazolam 1′-hydroxylation", are not catalysis readings.

The last rule came from a live run on 10 November 2026. Fifty-seven documents were read for the midazolam 1′-hydroxylation query. They yielded one sound catalysis sentence each for CYP3A4 and CYP3A5, and both stayed undecided. Most recent abstracts use the reaction as a marker of CYP3A activity rather than report who catalyses it, and the profile annotations now exclude those sentences. The README draws the plain conclusion that the witness is lexical and its recall on abstracts is low. The installer has three tests of its own, for the version order, the https rule and an empty payload; they do not exercise the install steps.

## What is built, what is open

**Built.** The package `folly-search` and its entry points: `ask`, `run`, `tree`, `tree --request`, `refs`, and now `contract run` with `providers`, `calibration` and `settle`. The witness, the provenance checks, the shared `search.yaml` schema, stage datasets, the answer check and the reference index are built. So is the provider layer: protocol, status table, registry with nine presets, model and program adapters, sources, ledger, calibration, admission and the coordinator. So are the desk's Providers page and the installer with update and uninstall. Every entry point reads arguments or JSON and writes JSON, so a program in any language can call it.

**Partial.** The p450 and biocatalysis profiles are drafts held inside folly. The census check of schema search, which refuses a query whose class pair the emitted data cannot carry, is not wired. `ask`, `tree` and `contract run` return JSON with a stage or method digest, but only `run` writes a stage dataset. The reader that splits a question into positions is an uncalibrated model.

**Proposed.** A calibrated observation model, on labelled pairs from Rhea, UniProt and Gene Ontology `NOT` annotations. Until then every margin and the error bound rest on illustrative rates, and every result says so. Sources that read quantities, contract runs on the desk and a signed installer. Order-sensitive patterns for directional relations, and a stronger extractor than a 3B model on a laptop. The charter also records one question of licensing as open: the decision core's wheel travels inside the installer, and its licence for redistribution has not been recorded.

Folly is given, for now, to selected people who will run it on their own questions and report where it breaks. The author can be contacted through this portfolio.

[^readme]: `python/README.md`, "Answers first: gathering and provenance" (measured 15 November 2026), and the design page *Folly Schema Search* (16 November 2026). Folly's repository is private; paths in these notes are relative to it.
[^charter]: *folly Charter*, revision 1, 10 December 2026 (`docs/charter.html`, commit 69ca2f6), principles F1–F13. Provider layer: commit ed08a11; installer: commit 4768932.
[^design]: Design page *Folly Schema Search*, sections "Why a match decides nothing", "Five profiles, one core", "Pipeline" and "Who decides what". It draws on the author's manuscripts *Asserted and Refined Triples*, *Semiotic Graph Verdicts* and *Federated Retrieval-Augmentation*, among others.
[^prov]: `python/src/folly/provenance.py` (`ask`), `answers.py` (`gather`), `claims.py` (`CLAIMS_PROMPT`, `check`, `merge`).
[^wikidata]: `python/src/folly/wikidata.py`; `CitedLookup` in `provenance.py`. Public services: [Europe PMC](https://europepmc.org), [OpenAlex](https://openalex.org), [Crossref](https://www.crossref.org), [Wikidata](https://www.wikidata.org).
[^read]: `provenance.py`: `read_claim`, `MAX_WORDS = 80`, `NEGATION_WINDOW = 40`, `tabular`, `_clusters` (`cluster_overlap = 0.5`).
[^ground]: `provenance.py`: `CONTACT`, `DERIVATION`, `ground_of`; `witness.py`.
[^status]: `dcat_ap_plus_chromatography/status.py`, pinned at commit `0c01153`: `assess`, `catalogue_threshold`, `growing_threshold`; its docstring cites Ville's inequality.
[^observe]: `python/src/folly/observe.py`: `ObservationModel.observe`, `ILLUSTRATIVE`, `calibrate`. The figures are computed by `scripts/04-folly.py`.
[^vocab]: `python/src/folly/data/vocabularies/human-cyp.json` (UniProt, retrieved 2026-11-10); fixture passages in `python/tests/fixtures/corpus/`; margins asserted in `test_search.py::test_worked_example`.
[^cyp2c8]: The design page lists CYP2C8 as assumed, its only passage reporting an inhibition constant. In the offline fixture the passage is a docking prediction, and the test asserts `undecided`, `unsupported`. This page follows the code.
[^fixture]: `python/tests/test_provenance.py` and `python/tests/fixtures/provenance/`. Margins recomputed by `scripts/04-folly.py` from the readings the offline run reports.
[^live]: `python/README.md`, "Answers first" and "Limits". The decomposition of 11.77 is this page's arithmetic, consistent with the reported source count and grounding.
[^protocol]: `python/src/folly/providers/protocol.py`: `LABELS`, `BLOCKERS`, `Contract.id`, `Contract.presented`, `read_answer`; charter C1–C4.
[^labour]: Charter, "Division of labour"; `providers/run.py`, module docstring. The figure is drawn by `scripts/04-providers.py`.
[^statustable]: `python/src/folly/data/provider-status.toml` (eleven rows) and `providers/status.py` (`translate`); charter F3.
[^run]: `providers/run.py`: `freeze`, `run`, `NodeResult`; charter C5, C9 and "Which need goes where".
[^ledger]: `providers/ledger.py`: `MIN_SETTLED = 5`, `FLOOR = 0.02`, `Calibration`, `calibrate`; `run.py`: `model_observation`. The ceiling ln 49, the crossings at 38, 78 and 96 settled cells and the limit ln 9 are this page's derivations, computed by `scripts/04-providers.py`.
[^ptests]: `python/tests/test_providers.py`, the run and calibration tests. Scenario C combines the model of B with the cells of A. Closed forms in `scripts/04-providers.py`.
[^admission]: `providers/admission.py` and `data/admission/actors.json` (suite `folly-actors/1`); charter C8, F13.
[^add]: Charter, "Adding a provider" and C10; `providers/registry.py` (`PRESETS`), `actors.py` (`CommandActor`), `run.py` (`_scoped`); `crates/folly/src/providers.rs`.
[^setup]: `crates/folly-setup/src/main.rs` and `build.rs`; `README.md`, "Install on Windows"; charter, "Distribution".
[^build]: `build-installer.ps1` (`UpdateUrl`, `BaseUrl`); charter, "Open decisions".
[^tests]: Design page header; `python/tests/`, including `test_providers.py` and the `*_network.py` files; `crates/folly-setup/src/main.rs`, module `tests`.
[^refs]: `python/src/folly/refs/`; `python/README.md`, "Finding works by identifier and reference" (measured 10 November 2026).
[^tree]: `python/src/folly/tree.py`, `facets.py`, `request.py`; `python/README.md`, "Narrowing by filled slots" (measured 12 November 2026).
[^rust]: `README.md`, "What a stage does". The theory of search as individuation is in the public repository [graffiti](https://github.com/fullscreen-triangle/graffiti), `docs/publications/semantic-causal-propagation/`.

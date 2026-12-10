+++
title = "Folly"
label = "Claim verification"
field = "Claim verification"
family = "knowledge"
card = "Any model or search answers first; Folly splits the answers into claims and publishes one only when independent papers, cited sources and Wikidata beat the alternative by a fixed margin."
dek = "Folly lets anything answer a question and checks the answer afterwards. Each claim becomes a two-way comparison against \"none of these\", and the shared DCAT-AP-PLUS decision core publishes it only when independent sources lead by ln(n/α) nats."
+++

Ask a language model which cytochrome P450 enzymes metabolise midazolam and it answers in a second: CYP3A4, and CYP2C9 as a secondary route. The first half is textbook pharmacology. The second half is the kind of statement a model produces because the words sit close together in its training text. Nothing in the answer distinguishes them. A retrieval system that fetches passages sharing the question's words does not settle the matter either. Every paper on midazolam names CYP3A4, and many name CYP2C9 in the next column of a table of inhibition constants.

Folly is built on the opposite order of operations. It does not try to make the answer correct before it is written. It lets any model and any plain search answer first, without preference. It then splits each answer into claims of the form *subject, relation, object*, and reads each claim against four kinds of source: papers found on Europe PMC and OpenAlex, the sources the answers themselves cited, the documents the plain searches returned, and Wikidata statements with the references they carry. A claim is published as *supported* only when independent sources favour it over the alternative "none of these" by a margin fixed in advance. On a laptop, on 15 November 2026, the CYP3A4 claim came out supported at 11.77 nats against a threshold of 3.69. The CYP2C9 claim stayed undecided at 2.48, held up by a single sentence that turned out to be a table row.[^readme]

The system is the Python package `folly-search`. It is one part of a larger search project and shares its decision rule with five DCAT-AP-PLUS metadata profiles for laboratory data. This page takes it apart: the reason a match decides nothing, the margin rule and its error bound, the witness that reads sentences, a worked example step by step, the fixtures the code is tested against, the live runs, the schema search that preceded the answers-first mode, the filter tree, the reference lookup, and what is still open.

## Why a match decides nothing

Most retrieval systems rank passages by how well they match the query. The design page of folly-search gives three reasons why a match is the wrong unit of evidence.[^design]

**A match restates the query.** A passage that shares the query's words mostly echoes what the person already fixed. In the vocabulary of the author's manuscript *Asserted and Refined Triples*, a query is an *asserted* distinction: one cut through the space of possibilities, seen from the inside only, with no coordinates. A passage that repeats it adds no second cut.

**Different ideas share words.** "CYP3A4 hydroxylates midazolam" and "ketoconazole inhibits CYP3A4" share the enzyme's name and say different things. The first is a catalysis record; the second is an inhibition record. Agreement of labels certifies nothing. Only separation from the alternatives does.

**Evidence is a comparison.** An observation is informative only through the likelihood it gives each candidate answer relative to the others, including the candidate ⊥, "none of these". A passage equally likely whoever is right gives every candidate the same likelihood and adds exactly zero to the difference between them. An echo, measured this way, is worth 0 nats.

The third point is the one the machinery is built on. If evidence is a comparison, the unit of a decision is not a document score but a *node*: a question with a fixed, finite set of candidate answers, plus ⊥, and a running log-likelihood for each.

## Answers first

The entry point `folly-search ask` runs four steps.[^prov]

1. **Gather.** Every model given (any OpenAI-compatible endpoint: a local Ollama model, vLLM, a hosted model) answers the question and is asked to name its sources. Every plain search given (Europe PMC, OpenAlex, a local folder of text files) returns its documents. Each response is labelled `answered`, `empty`, `unsupported` or `exhausted`. A model whose key is missing is `unsupported`, not silent.
2. **Claims.** An extractor model reads each answer and lists its claims as JSON: subject, relation, object, polarity, synonyms and the relation words a scientific paper would use. That list is itself a proposal and is checked. A claim is kept only when its subject and its object both occur in the text it was drawn from, so the extractor cannot attribute to an answer a claim the answer never made. A refused claim is kept with its reason. The extractor also lists the claims that the top search results make about the question.
3. **Provenance.** Each claim's subject and object are looked up in Wikidata, and every name Wikidata gives the item becomes a spelling to search by. EC numbers and aliases shorter than four characters are dropped, since they collide with everything. The claim is then checked against four kinds of document.
4. **Decide.** One observation is taken from each independent source, and the decision core gives the claim a status.

```aside Agreement between models is not evidence
Claims that several answers make are merged when subject, object and polarity agree, and the field `said_by` lists who made them. The docstring of `claims.py` states the reason this is recorded but never counted: "models trained on the same text agree for the same reason, and provenance counts only sources." Three models repeating CYP2C9 are one statement made three times. The design page draws the same conclusion against the author's own *Federated Retrieval-Augmentation* paper, which counts a model's inference as one source of a grounded triangle. The p450 profile's rule R1, "the model proposes; the records decide", rules that out, and folly follows R1.
```

The four kinds of source behave differently. Papers that name both subject and object are found with one counted, filtered query per channel, and up to `per_claim` of them (default 8) are read, with open full text when Europe PMC serves it. The sources the answers cited are looked up first: a DOI or PMID is resolved on Europe PMC, and a DOI not found there is checked against Crossref. An identifier that resolves to nothing is reported `not-found`, which is a finding in itself about the answer that cited it. A Wikidata statement linking the two items is read together with the reference it cites.[^wikidata]

### What a sentence does for a claim

The witness that reads documents is deterministic and lexical. For a claim with subject spellings $S$, object spellings $O$ and relation words $R$, each sentence of a document falls into one of four classes:

| Use | Condition |
|---|---|
| **support** | the sentence names a member of $S$ and of $O$, with a relation word, in the claim's polarity |
| **dissent** | the same, with the opposite polarity |
| **mention** | both are named, no relation word: counts for nothing |
| **silent** | not both named in one sentence |

Three rules keep the classes honest. A negation counts only within the 40 characters before the relation word, so "there were no interactions" earlier in a sentence does not negate "midazolam, a CYP3A4 substrate". A "sentence" longer than 80 words is skipped as a list or table run together, where names co-occur by layout rather than by statement. And a sentence in which at least a third of the tokens are numbers is read as a table row and skipped. That last rule was added after the live midazolam run, where the only support for CYP2C9 was a row of IC$_{50}$ values.[^read]

Documents are grouped into **independence clusters** before anything is counted. Two documents that share an identifier, or whose 5-word shingle sets have a Jaccard overlap of at least 0.5, are one source. A Wikidata statement and the paper it cites are one source. A review that copies a laboratory's sentence word for word adds the laboratory once, not twice.

Each document also receives a **ground**, a coarse statement of what kind of instrument produced it. Sentences that describe contact with a sample (incubations, assays, microsomes, recombinant enzymes, patients, LC-MS, crystal structures) give the ground `index`. Sentences that describe a computation (docking, molecular dynamics, prediction, QSAR) give `icon`. Both give `composite`, and neither gives `symbol`. The terms are Peirce's, as the author's manuscript *Semiotic Graph Verdicts* uses them. Their practical meaning is that a docking score is never allowed to corroborate a measured rate as if it were the same kind of evidence.[^ground]

## The decision: margins against "none of these"

Every claim becomes a node of the decision core of `dcat-ap-plus-chromatography`, a metadata profile for chromatography data whose `status.py` the author wrote for the DCAT-AP-PLUS family of profiles. Folly imports it rather than reimplementing it, so that one implementation of the margin rule serves every profile.[^status]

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

A claim checked by `ask` is a *yes/⊥ node*: $V$ holds the claim alone. A supporting sentence of ground $g$ is an event that occurs at rate $h^{+}_g$ in a source when the claim is true and at rate $h^{-}_g$ when it is not; a dissenting sentence occurs at rates $n^{+}_g$ and $n^{-}_g$. The observation model gives the claim the log-likelihood of the event under "true" and gives ⊥ its log-likelihood under "not true".[^observe] The margin of the claim over ⊥ is then a sum of log-likelihood ratios, one per independent source:

$$
\mu = \sum_{\text{supporting sources}} \ln\frac{h^{+}_{g}}{h^{-}_{g}}
\;+\; \sum_{\text{dissenting sources}} \ln\frac{n^{+}_{g}}{n^{-}_{g}} .
$$

The first sum is positive and the second is negative. A source that says both is not an observation at all. A source that names both ends without a relation word is a mention and contributes nothing, which is how the third point of the previous section becomes arithmetic.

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

`calibrate()` exists to replace these numbers. It takes labelled pairs (a source, a candidate, what the witness read, and whether the candidate is in fact true) and estimates the rates per ground with an additive prior over the three outcomes positive, negated and none. A ground with no labelled pair takes the pooled rates, and the counts are kept with the model so that a rate estimated from three pairs is visibly such. The design page names the intended labels: catalyst cues against Rhea and UniProt annotations, and negation cues against Gene Ontology "NOT" annotations, which record witnessed exclusions.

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

The wrong candidate can be published only if its margin over the truth reaches $\theta$, which requires exactly that. A union bound over the $|C|-1$ wrong candidates of a node gives $(|C|-1)e^{-\theta}$, and over a catalogue of $A$ alternatives in all gives $A e^{-\theta}$. Setting this equal to $\alpha$ gives $\theta^{*}$. No independence between nodes is assumed, and the bound holds "at every time at once": the search can keep reading and stop whenever it likes without spending more of $\alpha$. The condition, which every result restates, is that the rates are right.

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

The growth is logarithmic, which is the point. Doubling the number of claims checked together raises the bar by $\ln 2 = 0.69$ nats, about a quarter of one good source. A batch of sixty claims at $\alpha = 0.01$ needs four contact sources each; a single claim at $\alpha = 0.10$ needs one.

```aside Other catalogue shapes in the core
A catalogue that grows cannot simply recompute $\theta^{*}$ as it grows, because nodes published earlier keep their lower thresholds. The core's `growing_threshold` gives the node that entered at position $i$ the share $6\alpha/(\pi^{2} i^{2})$ of the error budget, so that the shares sum to $\alpha$ however long the catalogue becomes: $\theta_i = \ln\big((|C_i|-1)\,\pi^{2} i^{2}/(6\alpha)\big)$. For batch runs over a whole catalogue the design page proposes the e-BH procedure, which bounds the expected *share* of wrong values instead and lowers the threshold by about $\ln R$, with $R$ the number published. When rules derive further values from published ones, `propagation.py` bounds the expected number of wrong publications by $\sum_m b_m(1 + D_m)$, with $b_m$ the bound at node $m$ and $D_m$ the number of nodes that depend on it.
```

## A worked example, passage by passage

The design page follows one node through one stage of reading. The question is the schema-search form of the midazolam question: *which CYP isoforms catalyse midazolam 1′-hydroxylation in human liver microsomes?* It is written as a record of the class `Incubation` in a draft of the p450 profile, with four slots filled (substrate midazolam, product 1′-hydroxymidazolam, transformation 1′-hydroxylation, enzyme source HLM) and one open: the catalyst. The candidates are fixed before anything is read: the 56 reviewed human CYP genes of a UniProt snapshot taken on 10 November 2026, pseudogenes excluded. Because more than one isoform may catalyse the reaction, the open slot becomes 56 yes/⊥ nodes, one per isoform, and $\theta^{*} = \ln(56/0.05) = 7.02$ nats.[^vocab]

Nine passages arrive for the node *CYP3A4*. The design page's example text is paraphrased and its biology simplified; the offline tests run the same nine passages as fixtures and reproduce its margins exactly.

| # | Passage | What the witness does | Δ nats |
|---|---|---|---|
| 1 | 1′-hydroxylation measured in pooled HLM | names no isoform: an echo of the filled slots | 0 |
| 2 | ketoconazole inhibited CYP3A4 | another record class (an inhibition), routed elsewhere | 0 |
| 3 | recombinant CYP3A4 formed 1′-OH-midazolam (lab 1) | catalyst cue, contact ground, new source | +2.48 |
| 4 | a review restating lab 1 word for word | same shingle cluster as lab 1 | 0 |
| 5 | "nifedipine oxidase" catalysed it (lab 2) | found through an alternative name UniProt lists for CYP3A4 | +2.48 |
| 6 | no product without cytochrome b5 (lab 3) | negated: evidence for ⊥, kept and served as dissent | −1.79 |
| 7 | the model's own answer | stored as a proposal, never an observation | 0 |
| 8 | a CYP3A4-selective antibody abolished formation (lab 4) | catalyst cue, contact ground | +2.48 |
| 9 | CYP3A4 content across donors predicted the rate (lab 5) | catalyst cue, contact ground: crosses θ* | +2.48 |

The final margin is $4 \ln 12 + \ln\frac{1}{6} = 9.94 - 1.79 = 8.15$ nats, and the node is solved with one dissent, which travels with the answer. Passage 5 is the instructive one. It shares no word with the query for the enzyme; it is reached because the candidate's cues include every name the UniProt entry lists. Passage 6 is the other. Its condition, the absence of cytochrome b5, is not a slot of the record, so the design page proposes flagging it to schema admission as a candidate slot rather than discarding it.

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

At the end of the stage the answer is not a ranked list but the table of all 56 nodes. In the offline fixture CYP3A5 has two contact sources and stands at 4.97, undecided with reason `margin-below-threshold` and grounding `two-sourced`; one more good source of about 2 nats would publish it. CYP3A7 has one source at 2.48. CYP2C8 is named only in a docking study, which the witness reads on icon ground: 1.39 nats, undecided and `unsupported`, because grounding counts only contact sources.[^cyp2c8] The other 52 nodes have no observation and stay assumed. *Assumed* means "not searched, or nothing read". It is never written as "no".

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

The answers-first mode is tested offline against a small corpus about a drug that does not exist. Zorbamide is metabolised by the fictional enzymes ZYP1 and ZYP2, or not; ZYP9 is merely mentioned. Two stub models answer. Model A says zorbamide is metabolised by ZYP1 and by ZYP2, and cites two DOIs, one real within the fixture and one that resolves to nothing. Model B says ZYP1 and "possibly" ZYP9. Its extractor also proposes a claim about ZYP7, which the answer never names. A local plain search returns one review. Wikidata is a stub with one statement linking ZYP1 and zorbamide, and it supplies the alias "zorbase one".[^fixture]

The run behaves as designed in every particular the tests check:

- The ZYP7 claim is refused: "the answer does not name its object".
- Three claims survive and are merged. ZYP1 is said by model A, model B and the plain search's review; agreement is recorded, not counted.
- $\theta^{*} = \ln(3/0.05) = 4.09$ nats.
- **ZYP1** is read in seven documents. One of them, p03, is a near copy of p01 and joins its cluster. Another, p05, names the enzyme only by the Wikidata alias and is found only through it. The six independent sources are four on contact ground and two on symbol ground (the review and the Wikidata statement): $4\ln 12 + 2\ln 6.25 = 13.60$ nats. Supported, grounded.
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

The fixture also checks the reading rules one sentence at a time. "Although no clinical data exist for this population, zorbamide is metabolised by ZYP1 in vitro" is support: the "no" lies outside the 40-character window and is about the data. "Zorbamide was not metabolised by ZYP2" is dissent for the positive claim and support for the negated one. A table row naming ZYP9 among numbers is silent.

## Live runs

The README and the design page report the live runs of 10 to 16 November 2026, with `qwen2.5:3b` as both answering model and extractor, on a laptop CPU, against Europe PMC, OpenAlex, Crossref and Wikidata.[^live]

| Question | Answer | Claim | Verdict | Behind it |
|---|---|---|---|---|
| Which P450 enzymes metabolise midazolam? | CYP3A4, and CYP2C9 as a secondary enzyme | midazolam metabolised by CYP3A4 | supported, 11.77 vs θ* 3.69 | 5 independent sources, grounded; 28 papers read |
| | | midazolam metabolised by CYP2C9 | undecided, 2.48 | one support, an IC$_{50}$ table row |
| Which enzymes catalyse the transamination of acetophenone to 1-phenylethylamine? | refused: "does not occur naturally" | none it could check | answer unverifiable | two claims from Europe PMC abstracts stayed unread |
| claim piped in with `--claims -` | none | midazolam metabolised by CYP3A4 | supported | 6 independent sources; 6,286 Europe PMC papers name both |

The 11.77 decomposes exactly under the illustrative rates as four contact-ground sources and one symbol-ground source, $4\ln 12 + \ln 6.25$, which agrees with the five sources and the `grounded` label the run reports (grounding counts contact sources, and four is at least three). The 2.48 is one contact-ground sentence. The first run took 204 seconds, most of it the 3-billion-parameter model on a CPU.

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

The live runs exposed four weak points, and the documents list them plainly. **The extractor decides what can be checked.** The 3B model once reversed a relation. When its prompt said that an answer without claims "gives []", it copied the empty list for every input, abstracts included; the line was removed from the prompt and a comment in `claims.py` records why. **The witness checks co-occurrence plus a relation word, not direction.** "Midazolam, a CYP3A4 substrate" supports a claim with subject and object swapped. **OpenAlex without a key shares a small daily budget**, which ran out during testing (HTTP 429). The runs label it `exhausted`, never `empty`. **The observation model is not calibrated.**

## Before answers: schema search

The answers-first mode is the newest of five entry points. The one it grew out of, `folly-search run`, writes the question itself as a record. The design page calls this schema search.[^design]

A question is mapped to a class of one of five DCAT-AP-PLUS profiles, the application profiles of the Data Catalog Vocabulary that the NFDI4Cat consortium and its neighbours use to describe laboratory data. The slots the person knows are filled; they decide which documents are about this record at all. The slots asked about are open; each becomes a node with candidates taken from a frozen, digested vocabulary. A model may draft the record, but it is drafted three ways, by the model, by a rule-based parser over slot names and vocabulary labels, and from the closest earlier query, and any slot on which the drafts disagree must be decided by the person before a query exists.

| Profile | Classes a query would be written in | What folly adds |
|---|---|---|
| chromatography | `ChromatographyRun`, `PeakTableDataset`, `RetentionCorroboration` | literature observations for peak identities; retention and method values reported in papers |
| proteomics | `GlycoformDistribution`, `Glycopeptide`, `SiteMapping`, `SearchAnswer` | site and glycan-class observations from papers and UniProt features |
| genomics | `GeneAnnotation`, `VariantClassification`, `GenotypeCall` | gene-function and variant-significance observations |
| p450 | proposed: `Isoform`, `Incubation`, `CatalystRole`, `KineticMeasurement`, `InhibitionMeasurement`, `DDIAssertion` | the literature channel, and the worked example above |
| circuit | `Node`, `DerivedValue`, `CandidateValue`, `Certificate` | supplied values (concentrations, ΔG°′) read from papers with source and uncertainty |

The design page's central observation about these profiles is that most of the decision machinery already existed in them. The chromatography profile had margins, ⊥ and Ville's bound; proteomics had `SearchAnswer` with hit, rival and margin; genomics had witnessed exclusions in `GeneAnnotation.negated` and per-submitter `VariantClassification`. Folly's job is therefore narrower than a search engine's: fetch, witness, and hand observations to the core. A shared module, `search.yaml`, adds three classes (`SearchQuery`, `SearchNode`, `TextObservation`) that every profile can import without changing any existing class or slot. `SearchNode` generalises proteomics' `SearchAnswer` to any slot of any profile.

The profiles used three status vocabularies that did not mean the same thing, and the design settles them. `declined` meant "⊥ leads" in chromatography and "the computation is undefined" in the circuit profile, so a declined node now carries a reason (`none-leads`, `precondition-false`, `input-unavailable`). Sources that name different values give `undecided` with reason `contested`, and the positions are served.

### Ten steps and who decides each

`folly-search run` runs ten steps; steps 4 to 7 repeat as *stages* until every node is closed or the budget is spent.

1. **Draft** the record (model, rule parser, earlier query).
2. **Confirm and freeze** it (the person), with candidate sets from the profile's frozen vocabularies.
3. **Plan the nodes**: each open slot a node, a multivalued slot one yes/⊥ node per candidate; $\theta^{*} = \ln(A/\alpha)$.
4. **Probe**: steering picks the actionable node furthest from closure and probes with cues that separate its leader from its runner-up.
5. **Witness**: a document is an observation of the record only if it carries every filled slot; a sentence reads a candidate when an anchor cue, a candidate cue and a relation word share a clause and no excluding word does.
6. **Weigh**: observations become log-likelihoods, and the core recomputes margins and statuses.
7. **Close**: a node closes after $r$ stages in a row add no independent observation to it (`closure_r`, default 3).
8. **Refine**: refined values over the published graph.
9. **Store**: a stage dataset in TriG and JSON-LD, validated against the profile's SHACL shapes and keyed by a digest of everything that decides it.
10. **Serve**: the completed record, not a list of passages, goes to the model as its context.

The rules the code enforces are as important as the steps. **Probes carry only the query's and the vocabulary's words**: no word read in a fetched document ever reaches a provider, and a test checks every probe of a run. **One source counts once.** **Empty is never bare**: every probe ends `answered`, `empty`, `unsupported` or `exhausted`, with the reason. **A stored value belongs to its stage**: the stage key covers the documents, folly's own source, the method, the profile and the threshold rule.

| Decision | Made by | Can it put a value in the graph? |
|---|---|---|
| which class and slots the query has | model, rule parser and earlier query, then the person | no |
| which candidates a slot has | the profile's vocabulary snapshot | no |
| which cues a value has | model proposes; vocabulary synonyms | no: only cue sets reach the witness |
| whether a passage carries a value | the witness | only through an observation |
| how much an observation weighs | the observation model | only through the margin |
| whether a value is published | the core, margin against θ* | yes: the only way in |
| the model's own answer | the model | no: its claims become questions for the sources |

At the serving end the model receives a context packet: every observed node with its status, reason, margin, grounding and witnessing sentences, and a count of assumed nodes. It writes the prose. `check_answer` then parses what it wrote and refuses any sentence that states an undecided node as fact or names a candidate without citing its node. In the p450 profile's words, the target is "zero unbacked values".

```aside The refined layer
Statuses say whether a value was compared with its alternatives. Refinement, after *Asserted and Refined Triples*, says how far a published distinction is resolved against everything else in the graph, and the two are stored side by side. Each level of the canonical nest of a record gets a letter: **+** when another record is excluded by *contact*, because it carries a different value on the same predicate; **−** when it is excluded only by absence; **a** when both happen at that level. Exact matching is used exactly where it is safe. Slots marked functional (a UniProt accession, a Rhea or ChEBI identifier) certify non-identity permanently on one contact with a different value; everything else is separated only at the current stage, and its refined value carries the stage. Over a single search, the README notes, refined values are degenerate; they become informative over a stage that holds many searches.
```

## Narrowing by filled slots

A filled slot can also be used as a filter rather than an anchor: *in this section of a paper, one of these words occurs*. Europe PMC intersects any number of such filters on its own server, so a path of five filters costs one request, the same as one filter. `folly-search tree` exploits this. It counts down a tree of paths for free and reads only what survives at the leaves.[^tree]

On 12 November 2026, a tree grown from the biocatalysis profile went from 88,995 records naming transaminase, through 629 with biocatalysis context words (195 of them with full text), to 48 naming HEPES in their Methods, 8 using LC-MS, 6 with electrospray ionisation and 4 with a C18 column. Reading those four took five seconds and confirmed one. The other three named HEPES only for dialysis or purification. A request handed over by another tool, a path of slots with its own spellings, went from 300,238 records with the context words, to 921, 95 and 16. Reading 10 of the 16 took 21 seconds: six confirmed, four rejected for HEPES named only for purification, equilibration or washing.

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

The tree's rules mirror the margin rule's caution. Siblings split only on facets after their own last one, so every set of filters is counted once and nothing below an empty node is counted. A count is an upper bound: the word may sit in the wrong sentence, and only reading, with the slot's relation and exclusion words, decides. A rejection reaches every branch that holds the same filter, read or not. A paper without open Methods is `unobservable` for a Methods filter, not rejected. Context words keep liver-function aminotransferase studies out of a biocatalysis root. And spellings matter to the server: Europe PMC indexes "8.0" as one token, so "pH 8" finds 205 transaminase papers and "pH 8.0" finds 714. A pH bin therefore lists its decimals.

A slot the profile knows brings what the profile learnt (its relation, exclusion and context words), and that is how "HEPES for dialysis" becomes a rejection with a reason. A slot the profile does not know runs on its spellings only; it can be confirmed or found absent, never rejected, because only relation and exclusion words give a reason to reject. Numbers come back as quotes: for a confirmed paper, each sentence stating a conversion, an ee, a yield, a temperature or a pH, with the value exactly as written (">99", "−80"). A sentence that pairs values with "respectively" comes back without a value rather than paired by guesswork.

## Finding works by what names them

The fifth entry point, `folly-search refs`, identifies the work a reference points to. Every record is filed in a local SQLite index under three kinds of hashed key: *exact* keys from identifiers (DOI, PMID, PMCID, arXiv id, ISBN, each in one canonical form); *field* keys from combinations such as surname·year·first page or ISSN·volume·page; and *text* keys, winnowed fingerprints of 5-word shingles, which guarantee that a shared run of at least eight words is found.

A key only nominates candidates. Every field both records carry is then compared, and a ranking score never decides. The status is `identified`, `contradicted`, `matched` (three agreeing fields and none against), `contested` or `unresolved`. Crossref offers five works titled "GenBank" by Benson for one reference; volume and first page pick each reference's own paper. A reference whose DOI names the 2014 paper while its volume and page are the 2013 one's comes out `contradicted`, which is how a mistyped DOI is caught. On an index of 50,000 synthetic works (52 MB) a DOI lookup took 0.43 ms and a lookup by fields alone 1.4 ms. Lookups read only the index file, so they can run on a private manuscript. Only building the index from public seed identifiers touches the network.[^refs]

## Where folly came from

Folly began as something else. The Rust engine that gives the package its name is a multi-stage search that learns the words a question lacks, for questions whose answers sit on pages that never use the asker's vocabulary: a forum's name for a fault, a paper's term of art.[^rust] Each stage probes, fetches, ranks passages with BM25 within each *scene* (a site, or a stretch of a long thread), divides its passage budget across scenes by water-filling at one price, and judges coverage as `covered`, `partial` or `declined`. It then learns the phrases that at least two independent sources share and probes with them, quoted, in the next stage. Models may propose phrasings; every verdict is computed from the saved session.

| Concern | the Rust engine | folly-search |
|---|---|---|
| unit of search | a query string and its learnt vocabulary | a record of one profile class, or the claims of an answer |
| what a passage does | scored by BM25 within its scene | read by a witness and turned into a likelihood over candidates |
| verdict | covered / partial / declined on the query's words | solved / declined / undecided / assumed per node, with a reason |
| stopping | covered and vocabulary stable | per-node closure: $r$ stages add no independent observation |
| the model's role | proposes rephrasings and entities | proposes records, candidates from fixed vocabularies, cues and claims; never a value |

The Rust engine remains the desk and supplies extra channels (`folly probe` reads literature indexes and scientific databases as records). Both sit inside the author's search project [graffiti](https://github.com/fullscreen-triangle/graffiti), whose public manuscript argues that search and recognition are one operation: to find something is to rule out everything it is not. Folly-search is the place where that sentence became a stopping rule with an error bound.

## What it has been tested against

The design page counts 168 tests, 11 of them live against the network.[^tests] The offline suite runs against three fixture corpora written for the tests, paraphrased composites rather than quotations: the nine worked-example passages and four distractors for schema search, the zorbamide records for provenance, and short biocatalysis records for the tree and for requests. Among the properties it checks:

- the threshold counts every alternative, $\ln(56/0.05)$ for the isoform search and $\ln(3/0.05)$ for three claims;
- margins equal the closed forms, $4\ln 12 + \ln\frac16$ for CYP3A4 and $3\ln\frac16$ for the contradicted claim;
- echoes, inhibition records, records about another drug and copies are not evidence;
- stored statuses agree with the core's own recomputation;
- no probe carries a word from a fetched document, and no probe runs twice;
- a channel that cannot answer is labelled `unsupported`, not empty;
- a proposed cue naming another candidate is refused;
- marker-reaction sentences ("CYP3A activity was measured by midazolam 1′-hydroxylation") are not catalysis readings.

The last rule came from a live run on 10 November 2026. Fifty-seven documents were read for the midazolam 1′-hydroxylation query, and they yielded one sound catalysis sentence each for CYP3A4 and CYP3A5; both stayed undecided. Most recent abstracts use the reaction as a *marker* of CYP3A activity rather than report who catalyses it, and the profile annotations now exclude those sentences. The README draws the plain conclusion that the witness is lexical and its recall on abstracts is low.

## What is built, what is open

**Built.** The package `folly-search` with its five entry points (`ask`, `run`, `tree`, `tree --request`, `refs`), the witness, the provenance checks against Europe PMC, OpenAlex, Crossref and Wikidata, the shared `search.yaml` schema (which validates in LinkML), stage datasets written through the core's `StageWriter`, the context packet and the answer check, and the reference index. Every entry point reads arguments or JSON and writes JSON, so a program in any language can call it as a command.

**Partial.** The p450 and biocatalysis profiles are drafts held inside folly; the p450 repository has no LinkML schema of its own yet, and biocatalysis has a placeholder namespace. The census check of step 2, which refuses a query depending on a class pair the emitted RDF cannot carry, is not wired. `ask` and `tree` return JSON with a method digest, but only `run` writes a stage dataset; the design page recommends writing claims as yes/⊥ nodes through the same writer, one format for every entry point.

**Proposed.** A calibrated observation model, on labelled pairs from Rhea, UniProt and Gene Ontology "NOT" annotations; until then every margin and the error bound rest on illustrative rates, and every result says so. A stronger extractor than a 3B model on a laptop, with claim recall measured on a fixed set of answers. Order-sensitive patterns for directional relations. The decision core extracted once as `dcat_ap_plus_core` and imported by all five profiles, which the p450 specification already plans.

Folly is given, for now, to selected people who will run it on their own questions and report where it breaks. The author can be contacted through this portfolio.

[^readme]: `folly/python/README.md`, section "Answers first: gathering and provenance" (measured 15 November 2026, `qwen2.5:3b` on a laptop CPU), and the design page *Folly Schema Search* (updated 16 November 2026), section "Answers first". Folly's repository is private; paths in these notes are relative to it.
[^design]: Design page *Folly Schema Search*, sections "Why a match decides nothing", "Five profiles, one core", "What changed in folly", "One status vocabulary across five profiles", "Pipeline", "Who decides what", "Model interface" and "Still open". The manuscripts it draws on are the author's *Asserted and Refined Triples*, *An Ontological Knowledge Graph Generator*, *Semiotic Graph Verdicts*, *Partitioned Ontological Depth Evidence Propagation Knowledge Graph Generation*, *The Directional Pair Catalogue Resolution Method* and *Federated Retrieval-Augmentation*.
[^prov]: `python/src/folly/provenance.py`, module docstring and `ask`; `python/src/folly/answers.py` (`gather`); `python/src/folly/claims.py` (`CLAIMS_PROMPT`, `check`, `merge`).
[^wikidata]: `python/src/folly/wikidata.py`; `CitedLookup` in `provenance.py` (Europe PMC first, Crossref for whether a DOI exists). Public services: [Europe PMC](https://europepmc.org), [OpenAlex](https://openalex.org), [Crossref](https://www.crossref.org), [Wikidata](https://www.wikidata.org).
[^read]: `provenance.py`: `read_claim`, `MAX_WORDS = 80`, `NEGATION_WINDOW = 40`, `tabular` (eight or more tokens, a third of them numeric), `_clusters` (Jaccard of shingle sets, `cluster_overlap = 0.5`). Negation cues in `python/src/folly/_text.py` (`NEGATION`).
[^ground]: `provenance.py`: `CONTACT`, `DERIVATION` and `ground_of`; `python/src/folly/witness.py` for the schema-search witness and its ground verdicts.
[^status]: `dcat_ap_plus_chromatography/status.py` (in the profile repository `dcat-ap-plus-chromatography`, pinned by folly-search at commit `0c01153`): `Comparison`, `Observation`, `assess`, `error_bound`, `catalogue_threshold`, `growing_threshold`. The docstring cites Ville's inequality and the author's *Partitioned Ontological Depth Evidence Propagation Knowledge Graph Generation*.
[^observe]: `python/src/folly/observe.py`: `Rates`, `ObservationModel.observe`, `ILLUSTRATIVE` ("design page rates … not measured") and `calibrate`. The decision for claims is `decide` in `provenance.py`. The figures are computed by `scripts/04-folly.py`.
[^vocab]: `python/src/folly/data/vocabularies/human-cyp.json` (UniProt REST query for reviewed human CYP genes, retrieved 2026-11-10, pseudogenes excluded, cues naming more than one gene removed); `data/profiles/p450-n1.draft.yaml` and `p450.search.yaml`. Fixture passages in `python/tests/fixtures/corpus/`; margins asserted in `python/tests/test_search.py::test_worked_example`.
[^cyp2c8]: The design page's table lists CYP2C8 as assumed at 0.00, its only passage reporting an inhibition constant. In the offline fixture its passage (`12-docking.txt`) is a docking prediction, read on icon ground, and the test asserts `undecided` with grounding `unsupported`. This page follows the code.
[^fixture]: `python/tests/test_provenance.py` and `python/tests/fixtures/provenance/` (README: "a fictional drug (zorbamide) and fictional enzymes (ZYP1, ZYP2, ZYP9)"). The per-document readings in the figure are those the offline run reports; the margins are recomputed from them by `scripts/04-folly.py` and match the tests.
[^live]: `python/README.md`, "Answers first" and "Limits"; design page, "Answers first" (measured 15 and 16 November 2026). The decomposition of 11.77 into four contact-ground sources and one symbol-ground source is this page's arithmetic, consistent with the reported source count and grounding.
[^tree]: `python/src/folly/tree.py`, `facets.py`, `request.py` and `extract.py`; `python/README.md`, "Narrowing by filled slots" and "Handing folly a search as a request" (measured 12 November 2026); `data/profiles/biocatalysis-n1.draft.yaml`.
[^refs]: `python/src/folly/refs/` (`ids.py`, `keys.py`, `index.py`, `resolve.py`, `bib.py`); `python/README.md`, "Finding works by identifier and reference" (measured 10 November 2026).
[^rust]: `folly/README.md`, "What a stage does"; crates `folly`, `folly-core`, `folly-models`, `folly-sources`. The theory of search as individuation is in the public repository [graffiti](https://github.com/fullscreen-triangle/graffiti), `docs/publications/semantic-causal-propagation/`.
[^tests]: Design page header ("168 tests, 11 of them live"); `python/tests/` (`test_provenance.py`, `test_search.py`, `test_tree.py`, `test_request.py`, `test_refs.py`, `test_stage_serve.py` and the `*_network.py` files marked `network`).

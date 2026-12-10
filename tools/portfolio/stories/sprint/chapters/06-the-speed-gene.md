+++
title = "The speed gene"
dek = "A sprinter's genome was read for the variants of speed, starting with ACTN3, the gene the literature calls the speed gene. The scorer that did it is still in the repository. What grew around it, over eighteen months, was a theory of what any comparison between two sequences, or two plants, can certify."
part = "athlete-data"
repos = ["gospel"]
+++

In the spring of 2025 the question of how Usain Bolt ran 9.58 seconds was put to a third kind of data. The equations of the first chapters described a body in general; the watches of the previous chapter recorded one runner's laps. A genome is a record of a body before it has run at all. Somewhere in it, if the literature on sprint genetics is right, are variants that make fast-twitch muscle fibres more or less effective, and the sprinter behind the programme had his own genome to read.

The repository built to read it is called `gospel`. Its first commit, on 25 April 2025, carries the message "completed framework". Its README begins with a predecessor built on single-nucleotide polymorphism (SNP) analysis: "The original Pollio framework provided valuable insights into sprint performance potential through targeted SNP analysis."[^readme1] Ten days later the README was more direct. Gospel, it said, "is a new and enhanced framework that inherits from the original Pollio framework which involved targeted SNP analysis in human genomes which generated sprinting potential scores for individuals". Pollio's code is not among the programme's repositories. What survives of it is the idea that a genome can be reduced, variant by variant, to a number for speed, and a scorer in `gospel` that does exactly that.

This chapter follows that scorer, explains the genetics it encodes, and then follows what the repository became. It became a metacognitive analysis engine and a theory of sequences as walks in a plane and of life as categorical completion. It also became a programming language for genomic comparison that refuses to say two things are identical, and a reanalysis of a plant experiment under the title "Rescue Is a Relation, Not a Trait". The sprint wording left the README on 20 June 2025. The code that scores the so-called speed gene (*ACTN3*) never left. No genotype of the sprinter appears in this chapter; the method is described with public variants and gene names only.

```repo
gospel
```

## A gene for speed

Skeletal muscle is built from fibres of different types. Slow, type I fibres are rich in mitochondria and resist fatigue; fast, type II fibres contract more quickly and generate more power, and they dominate the muscles of sprinters. In the Z-discs of muscle, the structures that anchor the actin filaments of each contractile unit, sits a family of proteins called α-actinins. One of them, α-actinin-3, is found almost only in fast fibres. The gene that encodes it is *ACTN3*.

A common variant of *ACTN3*, catalogued as rs1815739, is a single-nucleotide polymorphism (SNP): a single change of cytosine to thymine. It turns the codon for arginine at position 577 of the protein into a stop codon, so the protein is cut short and degraded. The variant is named for that change (R577X): R for arginine, X for stop. A person with two copies of the X allele makes no α-actinin-3 at all, and is, as far as anyone has found, otherwise healthy; the related α-actinin-2 takes its place. Gospel's knowledge base records the variant as "R577X polymorphism, T allele results in non-functional protein".[^constants]

The first README cited two papers on it by their PubMed identifiers. One, 12879365, is "ACTN3 genotype is associated with human elite athletic performance". The other, 18043716, is "The ACTN3 R577X polymorphism in East and West African athletes".[^readme1] The first is the study that gave *ACTN3* its popular name. It found the functional R allele enriched among elite sprint and power athletes. Gospel's own description of the gene is "Alpha-actinin-3, the 'speed gene', associated with fast-twitch muscle fibers". Its first worked query, in a commit of the same day, was "What does my ACTN3 variant mean for sprint performance?"

Speed is not one gene. The knowledge base lists the other variants a sprint-and-fitness scorer of the time would reach for:

| SNP | gene | variant | effect allele | effect size in gospel |
|---|---|---|---|---|
| rs1815739 | ACTN3 | R577X | C | 0.85 |
| rs4253778 | PPARA | G/C | G | 0.70 |
| rs1799752 | ACE | insertion/deletion | D | 0.75 |
| rs8192678 | PPARGC1A | Gly482Ser | A | 0.65 |
| rs2228570 | VDR | FokI | C | 0.60 |
| rs12722 | COL5A1 | C/T | C | 0.70 |

*ACE* encodes angiotensin-converting enzyme (ACE); its insertion/deletion polymorphism is described in the table as "I allele with endurance, D with power". The coactivator gene (*PPARGC1A*) encodes PGC-1α, a master regulator of mitochondrial biogenesis. Peroxisome proliferator-activated receptor alpha (*PPARA*) governs the burning of fat. *VDR* is the gene for the vitamin D receptor (VDR). A type V collagen gene (*COL5A1*) encodes a collagen that shapes tendons and ligaments, and enters as a marker of injury risk. The effect sizes are weights on a scale from zero to one that the knowledge base assigns; they are not odds ratios or variances explained, and the code does not say where each comes from.

What a study of this kind establishes is a difference between groups. Sprinters are genotyped, a comparison group is genotyped, and the frequencies of the R and X alleles are compared; the result is an odds ratio and a $p$-value for the population. Turning that into a statement about one person runs Bayes' theorem in the other direction, and the base rate dominates.

```aside From an association to an individual
Let $E$ be the event that a person is an elite sprinter and $G$ a genotype. An association study estimates how $G$ is distributed among sprinters and among others, $P(G\mid E)$ and $P(G\mid\bar E)$. What a person with genotype $G$ would want to know is $P(E\mid G)$:

$$
P(E\mid G) = \frac{P(G\mid E)\,P(E)}{P(G\mid E)\,P(E) + P(G\mid\bar E)\,\big(1-P(E)\big)} \approx \frac{P(G\mid E)}{P(G\mid\bar E)}\,P(E)\qquad (P(E)\ll 1).
$$

The likelihood ratio $P(G\mid E)/P(G\mid\bar E)$ is what the study measures. For a common variant it is a modest number, and it multiplies a prior $P(E)$ that is tiny, because elite sprinters are a vanishing fraction of any population. A genotype can therefore be clearly enriched among sprinters and still say almost nothing about whether its carrier will be one. The reverse inference can be sharper at the extremes: a genotype almost absent among elite sprinters would make its carrier unlikely to be one, without making the other genotypes predictive of membership. Scores built from many such variants add their log likelihood ratios, which is the logic of a polygenic score, and inherit the same arithmetic.
```

## The knowledge base

Beyond the six SNPs, `gospel/domains/fitness/constants.py` organises 28 gene entries into five tables: performance, power, endurance, injury risk and recovery. The tables span twelve traits: sprint, power, endurance, injury risk, recovery, muscle composition, VO₂max, metabolism, tendon strength, joint flexibility, balance and coordination.[^constants] Each gene has a score and one or more trait factors. *ACTN3* appears twice, in the performance and power tables (the comment reads "Duplicated from performance genes for convenience"). Its entries give a score of 0.90, a sprint factor of 0.95, a power factor of 0.9 and a muscle-composition factor of 0.85. It is the only gene with a sprint factor above 0.6.

```chart
{"caption": "Gospel's whole fitness knowledge base: 28 gene entries in five tables, their trait factors, and the six SNPs with their effect sizes. The matrix marks which gene carries which factor. Click a table in the bar chart to see its genes; brush the value strip at 0.9 and above: only ACTN3's entries, MSTN's muscle factor and COL1A1's tendon factor remain; no SNP weight reaches that high.",
 "spec": {"version": "spectacular/v0", "data": {"url": "06-genes.csv"},
  "fields": {"value": {"type": "quantitative", "title": "score, factor or effect size"},
             "table": {"type": "nominal", "domain": ["performance", "power", "endurance", "injury risk", "recovery", "SNP effect size"]},
             "factor": {"type": "nominal", "domain": ["score", "sprint", "power", "muscle comp", "endurance", "metabolism", "vo2 max", "recovery", "tendon strength", "joint flexibility", "effect size"]},
             "gene": {"type": "nominal"}},
  "layout": {"columns": 3},
  "views": [{"id": "mx", "type": "matrix", "title": "Which gene carries which factor", "x": "factor", "y": "gene", "span": 2, "height": 480},
            {"id": "tb", "type": "bars", "title": "Table", "field": "table"},
            {"id": "st", "type": "strip", "title": "Values by factor", "x": "value", "y": "factor", "color": "table", "span": 3}]}}
```

## From a variant to a number

The first README framed scoring as a sum over a variant's lines of evidence,

$$
S_{\text{variant}} = \sum_{i=1}^{n} w_i\,f_i\,g_i\,c_i,
$$

with $w_i$ the weight of the evidence, $f_i$ the predicted functional impact, $g_i$ the genotype's impact (one copy or two) and $c_i$ the conservation of the site across species. The functional impact comes from scores such as Combined Annotation Dependent Depletion (CADD) and PolyPhen. Domains were then combined, with network terms added for genes central to many pathways:

$$
\text{Score}_{\text{integrated}} = \sum_{d=1}^{D}\alpha_d\Big(\sum_{i=1}^{n_d}V_{i,d}\,W_{i,d}\Big) + \sum_{j=1}^{m}\beta_j N_j,\qquad C_{\text{cross}}(v) = \sum_d \gamma_d\,C_d(v).
$$

The code that shipped is simpler and fully deterministic, which makes it possible to run it on every gene in its own tables and see what it believes.

```aside The fitness scorer, as coded
`FitnessDomain.analyze_variant` (`gospel/domains/fitness/models.py`) reads a variant's gene name and its predicted consequence.[^models] For a gene in the POWER table with score $p$:

$$
s_{\text{power}} = p,\qquad s_{\text{sprint}} = \phi_{\text{sprint}}\,p,\qquad s_{\text{muscle}} = \phi_{\text{muscle}}\,p,
$$

with the gene's own factors $\phi$, or 0.8 and 0.7 when it has none. A gene in the ENDURANCE table sets endurance to its score and metabolism to its metabolism factor (default 0.7) times that score; INJURY_RISK and RECOVERY genes set their trait to their score. Every component is then multiplied by a consequence factor:

| consequence | factor |
|---|---|
| stop gained, frameshift | 1.0 |
| missense, splice region | 0.8 |
| in-frame insertion or deletion | 0.7 |
| regulatory region | 0.5 |
| anything else | 0.3 |
| synonymous | 0.1 |

The variant's overall fitness score is the weighted mean of its components, with weights 1.0 for sprint, power, endurance, injury risk and recovery, 0.8 for muscle composition and 0.7 for metabolism. A trait counts as relevant when its component reaches 0.2. Across many variants a trait's profile adds contributions with diminishing returns:

$$
s_{\text{trait}} = \min\!\Big(1,\ \frac{\sum_v c_v}{1 + 0.1\,(n-1)}\Big)
$$

for $n$ contributing variants. For *ACTN3* and a stop-gained variant: $s_{\text{sprint}} = 0.95\times0.90 = 0.855$, $s_{\text{power}} = 0.90$, $s_{\text{muscle}} = 0.765$, and an overall score of 0.364.
```

Figure 2 runs that function on every gene in the knowledge base under each class of consequence: 26 genes, six classes, 156 calls. Three things come out of it that a reader of the tables alone would not see.

The first is that a sprint score comes only from the power table. *ACTN3* reaches 0.855 for a stop-gained variant. Next come myostatin (*MSTN*) at 0.68, an insulin-like growth factor (*IGF1*) at 0.64 and mechanistic target of rapamycin (*MTOR*) at 0.60. None of the three has a sprint factor of its own; they inherit the default of 0.8. An interleukin (*IL6*), with an explicit sprint factor of 0.6, sits lowest at 0.39.

The second is that the performance table is never consulted by this function. *ACE*, angiotensinogen (*AGT*), a nuclear respiratory factor (*NRF1*) and a regulator of the antioxidant response (*NRF2*), whatever their variants, score zero on every trait. *ACE* still enters through the SNP table, which a separate part of the package reads.

The third concerns direction. The consequence factor rewards severity: a stop codon counts for most. In *ACTN3* the stop codon is R577X itself, the allele that removes α-actinin-3, and the allele the sprint literature finds *depleted* among sprinters. The SNP table encodes the direction correctly, naming C (the R allele) as the effect allele for power; the domain scorer works from gene and consequence and so cannot use it. Its sprint score therefore measures how strongly a variant could act on a sprint-related gene, not whether it helps. The generic `FitnessScorer` in `gospel/core/scoring.py` takes the same approach. It assigns a C-to-T variant of *ACTN3* a sprint score of 0.92 and a power score of 0.85 before the consequence factor. For genes outside its short list its comment reads "For demonstration, use simulated associations based on gene name hash", and the scores are digits of a hash of the gene's name.[^scoring]

```chart
{"caption": "The scorer's beliefs, computed: every gene of the knowledge base passed through FitnessDomain.analyze_variant under six consequence classes. Brush the sprint strip above 0.5: only five POWER genes survive, and only for severe consequences. Click ACE in the gene bars: every score is zero, because the PERFORMANCE table is never read by this function. Click synonymous: every gene falls to a tenth of its score.",
 "spec": {"version": "spectacular/v0", "data": {"url": "06-scoring.csv"},
  "fields": {"sprint": {"type": "quantitative", "title": "sprint score"}, "overall": {"type": "quantitative", "title": "overall fitness score"},
             "power": {"type": "quantitative", "title": "power score"},
             "consequence": {"type": "nominal", "domain": ["stop gained", "missense", "inframe deletion", "regulatory region", "other", "synonymous"]},
             "table": {"type": "nominal", "domain": ["performance", "power", "endurance", "injury risk", "recovery"]},
             "gene": {"type": "nominal"}},
  "layout": {"columns": 3},
  "views": [{"id": "sp", "type": "strip", "title": "Sprint score by consequence", "x": "sprint", "y": "consequence", "color": "table", "span": 2},
            {"id": "tb", "type": "bars", "title": "Table the gene is first listed in", "field": "table"},
            {"id": "ov", "type": "strip", "title": "Overall score by consequence", "x": "overall", "y": "consequence", "color": "table", "span": 2},
            {"id": "pw", "type": "histogram", "title": "Power score", "field": "power", "bins": 20},
            {"id": "gn", "type": "bars", "title": "Gene", "field": "gene", "span": 3}]}}
```

None of this makes the arithmetic wrong; it makes it legible. A scorer of this kind compresses three questions into one number. Is the gene relevant to the trait? How strongly does the variant disturb the gene? In which direction does the disturbance move the trait? The first two are in the code. The third is what the sprint question actually asks, and it is the one a population study answers, not a table. The repository's history can be read as a long turn away from compressing those questions, towards a mathematics of keeping them apart.

The fitness domain had two siblings from the start, pharmacogenetics and nutrition, and the integrated score combined all three, with a conservation term:

$$
s = \mathrm{clip}_{[0,1]}\!\left(\frac{\sum_d\omega_d\,s_d}{\sum_d\omega_d}\,\big(1 + (c - 0.5)\,\kappa\big)\right),\qquad \kappa = 0.5,
$$

where $c$ is the site's conservation score. A perfectly conserved site thus raises the score by a quarter and an unconserved one lowers it by a quarter.[^scoring] The white paper added pathway enrichment, $E_p = -\log_{10}\big(\sum_{i\in p}w_i/\sum_jw_j\big)$. It also added transfer learning between domains and an ensemble of predictors, $P_{\text{ens}}(x) = \sum_i\lambda_iP_i(x)$.

## How the framework was built

The package of April 2025 is a command-line tool with the shape of a classic annotation pipeline.[^layout] A variant file goes in. `gospel analyze` annotates each variant with its gene, its predicted consequence and its scores from external predictors. The predictors are CADD for deleteriousness, PolyPhen and Sorting Intolerant From Tolerant (SIFT) for the effect of an amino-acid change, and conservation across species. The three domain modules, fitness, pharmacogenetics and nutrition, each score the variant for their own traits. `gospel score` and the network module combine the domain scores with the centrality of each gene in a protein-interaction network. `gospel llm` answers questions about the result through a language model trained for the purpose. The `llm/` folder holds a distiller and a trainer for that model, which was to learn from a knowledge base of the literature. The programme pursued the same plan for the sprint papers themselves, in a separate repository. Visualisation modules draw the domain results as figures.

In June 2025 the pipeline gained a Rust core. Its modules carry names that recur across the programme's other repositories: `fuzzy_bayesian`, `genomics`, `s_entropy`, `stella_lorraine`, `harare_algorithm`, `mufakose_search`, `honjo_masamune`, `environmental_gradient` and `cellular_information`. The README of the time claims a fortyfold speed-up over Python and $O(n\log n)$ scaling in the number of variants. A second crate, `gospel-rust`, implements fuzzy logic, circuits and an interpreter for Turbulance, a small language in which an analysis is written as a scientific hypothesis before it is run:

```
hypothesis VariantPathogenicityPrediction:
    claim: "Multi-feature genomic variants predict pathogenicity with accuracy >85%"
    requires: "authentic_semantic_comprehension"

funxn main():
    item variant_data = load_vcf("data/variants.vcf")
    delegate_to gospel, task: "variant_analysis", data: { variants: variant_data, ... }
```

The example in the repository declares two hypotheses, each with a claim and a "semantic validation" in biological, temporal and clinical terms, and then delegates the work to gospel and to the reasoning engine Autobahn. The idea that an analysis should state in advance what it is testing, and what would count as understanding, is the seed of the synopsis language. That language, at the end of this chapter, enforces the same demand through a type system.

## The metacognitive turn

On 20 June 2025 a commit called "formalization" rewrote the README from its first line.[^formal] The new title was "Gospel: Metacognitive Genomic Analysis Framework with Bayesian Optimization". Every mention of the sprint, of *ACTN3* and of Pollio was gone. The new abstract described a framework "that transforms variant interpretation from pattern matching to optimization-based reasoning", built on a Rust processing core, fuzzy-Bayesian networks and per-experiment language models. It restated genomic analysis as a constrained optimisation:

$$
\max\ f(G,E,P) = \sum_i w_i\,O_i(G,E,P)\quad\text{s.t.}\quad \text{budget}\le B_{\max},\ \ \text{uncertainty}\le\sigma_{\max},\ \ \text{plausibility}\ge\theta_{\min},\ \ \text{consistency}\ge\rho_{\min},
$$

with $G$ the variants, $E$ an expression matrix, $P$ a protein-interaction network and $O_i$ objectives such as pathogenicity prediction and pathway coherence. The framework's 280 KB manuscript, `docs/gospel.tex`, develops each piece.[^gospeltex]

**Fuzzy evidence.** Instead of classifying a variant as pathogenic or benign, the framework assigns each line of evidence a degree of membership between zero and one, and integrates over those degrees in a Bayesian posterior:

$$
P(\text{pathogenic}\mid e) = \int \mu(e)\,P(e\mid\text{pathogenic})\,P(\text{pathogenic})\,d\mu .
$$

Three membership functions are specified: a trapezoid for pathogenicity in the CADD score, a Gaussian for the significance of an expression change, and a sigmoid for conservation.

```aside The three memberships
Pathogenicity, trapezoidal in the CADD score:

$$
\mu_{\text{path}}(\text{CADD}) = \begin{cases}0 & \text{CADD} < 10\\ (\text{CADD}-10)/5 & 10\le\text{CADD}<15\\ 1 & 15\le\text{CADD}\le25\\ (30-\text{CADD})/5 & 25<\text{CADD}\le30\\ 0 & \text{CADD}>30\end{cases}
$$

Expression significance, Gaussian in the log₂ fold change, centred on a fourfold change: $\mu_{\text{expr}} = \exp\!\big(-(\log_2\text{FC}-2)^2/(2\cdot0.5^2)\big)$.

Conservation, sigmoid in PhyloP: $\mu_{\text{cons}} = 1/\big(1+e^{-2(\text{PhyloP}-3)}\big)$.

CADD scores are scaled so that 10 marks the top 10% of predicted deleteriousness among all possible substitutions, 20 the top 1% and 30 the top 0.1%. Read literally, the trapezoid returns to zero above 30, so it describes membership in a band of scores between 15 and 25 rather than in "pathogenic"; a monotone ramp would keep the most extreme scores at full membership. The Gaussian likewise peaks at a fourfold increase and assigns a sixteenfold increase almost no membership. Both are choices the manuscript states exactly, and figure 3 draws them.
```

```chart
{"caption": "The three fuzzy memberships of docs/gospel.tex, each on its own scale. Brush the membership histogram between 0.4 and 0.6 to see where each function is half-sure: CADD 12.5 and 27.5, a log2 fold change of 1.4 or 2.6, PhyloP 3. Brush its top bin and the trapezoid's flat top, CADD 15 to 25, lights up, with the peak of the Gaussian and the upper tail of the sigmoid.",
 "spec": {"version": "spectacular/v0", "data": {"url": "06-fuzzy.csv"},
  "fields": {"cadd": {"type": "quantitative", "title": "CADD (scaled)"}, "log2fc": {"type": "quantitative", "title": "log2 fold change"},
             "phylop": {"type": "quantitative", "title": "PhyloP"}, "membership": {"type": "quantitative", "title": "membership μ"},
             "evidence": {"type": "nominal", "domain": ["pathogenicity (CADD)", "expression (log2 FC)", "conservation (PhyloP)"], "palette": ["#d62728", "#2ca02c", "#1f77b4"]}},
  "layout": {"columns": 3},
  "views": [{"id": "c", "type": "scatter", "title": "Pathogenicity", "x": "cadd", "y": "membership", "color": "evidence"},
            {"id": "e", "type": "scatter", "title": "Expression", "x": "log2fc", "y": "membership", "color": "evidence"},
            {"id": "p", "type": "scatter", "title": "Conservation", "x": "phylop", "y": "membership", "color": "evidence"},
            {"id": "m", "type": "histogram", "title": "Membership (brush a band)", "field": "membership", "bins": 50, "span": 2},
            {"id": "ev", "type": "bars", "title": "Evidence", "field": "evidence"}]}}
```

**Metacognition.** "Metacognitive" in gospel means an analysis that chooses its own next step. A Bayesian decision network holds state nodes, for context, uncertainty, conflict, evidence and convergence, and action nodes, for querying a database, running a visual test, evaluating fuzzy evidence, probing a language model or seeking consensus. It chooses the action with the highest expected utility, $U = \sum w\cdot\text{Benefit} - \text{Cost} + \text{Noise bonus}$. The actions include calls to the programme's other tools by name: Autobahn for probabilistic reasoning, Hegel for evidence validation, Borgia for molecular representation, Nebuchadnezzar for biological circuits, Lavoisier for mass spectrometry. A "visual understanding verification" step asks the system to reconstruct a genomic circuit diagram and predict the effect of perturbing it, as a test of whether it has understood rather than matched patterns. The manuscript reports a "94.7% ± 2.3% Bayesian convergence rate within 10 iterations" and "91.2% ± 4.1% multi-dimensional coherence across hierarchies".

**Noise as signal.** The manuscript's "environmental gradient search" inverts the usual treatment of variation. The usual definition, $\text{Signal} = \text{Response}/(\text{environmental noise} + \text{technical noise})$, treats the environment as something to suppress. The gradient approach integrates the response across environments,

$$
\text{Signal}(\xi) = \int \text{Response}(\xi)\,\text{Context}(\xi)\,d\xi,\qquad E(\xi) = E_0 + f(\xi) + g(\xi)^2 + h(\xi)^3 + \dots,
$$

on the grounds stated as the "Genomic Signal Emergence Theorem": "Genetic signals emerge from environmental complexity rather than existing independently of it. Noise reduction eliminates signal rather than revealing it." Heat-shock proteins need heat to show what they do. The idea will return, in a more exact form, at the end of this chapter.

**The cell over the genome.** The manuscript opens with a "Cellular Information Content Theorem". It states that the information held in membranes, metabolism, proteins, epigenetic marks and spatial and temporal organisation, about $1.11\times10^{15}$ bits, "exceeds genomic information content by a factor of approximately 170,000". DNA is cast as a reference library, consulted in fewer than 0.1% of cellular operations. For a project that began by reading a genome for speed, this is a striking position to reach: most of what makes a sprinter would lie downstream of the sequence. The sprint left one trace in the manuscript, a figure titled "Athletic Performance Optimization Results showing Gospel framework's application in fitness genomics".

## The aim, by commit

The README's history records the shift precisely. Six versions between 25 April and 31 May 2025 mention the sprint, *ACTN3* and Pollio, growing more insistent. The version of 15 May promises help "identify[ing] chromosomal regions of interest for athletic performance", and the version of 31 May mentions the sprint ten times. The version of 20 June mentions none of them. The titles that follow are "Revolutionary Consciousness-Mimetic Genomic Analysis Framework" (14 August 2025, twelve frameworks), "Self-Aware-Bio-Mimetic" five days later, and fourteen frameworks in September. In February 2026 came a "partition-theoretic genomic analysis framework" of fifteen, in which "DNA is … a charge oscillator". The word "entropy", absent until June 2025, appears 36 times by September.

`sighthound`'s README, plotted beside it, never mentions the sprint at all: its sprint lived in class names. Its S-entropy vocabulary arrives in February 2026, half a year after gospel's.

```chart
{"caption": "Every README version of gospel and sighthound: length, and how often it says 'sprint' and 'entropy'. Click gospel in the bars and brush the sprint panel above zero: six versions, all before 20 June 2025. Brush the entropy panel above ten: every gospel version from 21 June 2025 on, and sighthound's rewrite of February 2026.",
 "spec": {"version": "spectacular/v0", "data": {"url": "06-readme.csv"},
  "fields": {"year": {"type": "quantitative", "title": "date of the version (year)"}, "words": {"type": "quantitative", "title": "words"},
             "sprint": {"type": "quantitative", "title": "mentions of 'sprint'"}, "entropy": {"type": "quantitative", "title": "mentions of 'entropy'"},
             "repo": {"type": "nominal", "domain": ["gospel", "sighthound"], "palette": ["#9467bd", "#ff7f0e"]}},
  "layout": {"columns": 2},
  "views": [{"id": "sp", "type": "scatter", "title": "'sprint'", "x": "year", "y": "sprint", "color": "repo", "pointSize": 6},
            {"id": "en", "type": "scatter", "title": "'entropy'", "x": "year", "y": "entropy", "color": "repo", "pointSize": 6},
            {"id": "wd", "type": "scatter", "title": "Length of the README", "x": "year", "y": "words", "color": "repo", "pointSize": 6},
            {"id": "rp", "type": "bars", "title": "Repository", "field": "repo"}]}}
```

The commits show where the work went. Gospel's first months are in its Python package and its Rust core, and its few commits of late 2025 are mostly manuscripts in `docs/`. In 2026 they land in `new_testament/`, a package and manuscript tree of 1,281 files on the geometry of sequences, and above all in `vivid-symbolism/`, where the synopsis language and the plant reanalysis live. Sighthound's later commits are almost all in `moriarty/`, its positioning website.

```chart
{"caption": "Every commit of both repositories, placed by date and by the top-level folder it touched most. Brush the date histogram over 2026: gospel's work is in vivid-symbolism and new_testament, sighthound's in moriarty. Click a repository to see it alone.",
 "spec": {"version": "spectacular/v0", "data": {"url": "06-commits.csv"},
  "fields": {"year": {"type": "quantitative", "title": "date (year)"}, "files": {"type": "quantitative", "title": "files changed"},
             "repo": {"type": "nominal", "domain": ["gospel", "sighthound"], "palette": ["#9467bd", "#ff7f0e"]}, "area": {"type": "nominal"}},
  "layout": {"columns": 3},
  "views": [{"id": "ar", "type": "strip", "title": "Commits by folder", "x": "year", "y": "area", "color": "repo", "span": 3},
            {"id": "yr", "type": "histogram", "title": "Date", "field": "year", "bins": 80, "span": 2},
            {"id": "rp", "type": "bars", "title": "Repository", "field": "repo"}]}}
```

## Sequences as walks, life as completion

The theory that replaced the scorer arrived in stages. The first, in September 2025, gave sequences a geometry.[^stellas] Each base becomes a unit step in a compass direction: A to the north, T to the south, G to the east, C to the west. A sequence of $n$ bases thus becomes a walk of $n$ steps in the plane, ending at

$$
\mathbf w(s) = \big(\#G - \#C,\ \#A - \#T\big).
$$

Complementary bases point in opposite directions, and that makes a common feature of DNA geometric. The reverse complement of a sequence reverses the order of its steps and negates each one, which is the same walk traversed backwards. A reverse-complement palindrome, such as the recognition site `GAATTC` of the restriction enzyme EcoRI, is its own reverse complement. Its walk is therefore symmetric under a half-turn about its midpoint. It also returns to its starting point, because a palindrome has as many A as T and as many G as C. (`GAATTC` walks east, north, north, south, south, west, and is home.) The manuscript, `st-stellas-sequence.tex`, builds a framework of "S-entropy" coordinates on such walks and claims ten to a thousand times more geometric information from analysing both strands at once.

The second stage, in January 2026, proposed a definition of life.[^categorical] Life, in "On the Consequences of Categorical Completion in Living Systems", is "hierarchical categorical completion". The phrase means a process that completes categories at three or more nested levels, four in bacteria and five to seven in eukaryotes, against one in viruses. The manuscript reports that viral proteins have a "categorical richness" of $1.2\times10^6\pm3.1\times10^5$ states against $287\pm94$ for bacterial toxins ($p<0.001$, 847 viral and 1,203 bacterial proteins). Companion papers apply the same idea to immune recombination as a cascade of categorical filters and to biochemical specificity as phase-locking to oscillations.

A third stage treated the genome physically, as a charge capacitor: about $-6\times10^9$ elementary charges on the phosphate backbone, about $+4.08\times10^9$ from histones, storing about $2\times10^{-12}$ joules. A paper takes up the C-value paradox, the observation that genome size does not track organismal complexity. It proposes that genome size is set instead by the need to stabilise an electromagnetic field, with a capacitance near $10^{-10}$ farads. In May 2026 the line of work was gathered into a monograph, `partition-theory/`. Its first pages state its ambition: "From this principle alone — with zero free parameters — we derive the structure of matter, … the origin of life". The list goes on to "the structure and function of the genome, the basis of disease, and the mathematics of sequence comparison". Its 24 chapters run from bounded phase space and partition depth, through the S-entropy space $\mathcal S = [0,1]^3$ and Maxwell's demon, to DNA capacitance, ternary computing, immunology and viral mimicry.

The unit cube $[0,1]^3$ is the point of contact with the previous chapter. In `sighthound` it held a runner's lap as compositional, temporal and energetic coordinates; in gospel it holds a genome's partition state. Two tools that began with a runner and his genome had converged on the same coordinates.

## Synopsis: a language built on refusals

The last stage is the most exact, and it returns to the question the scorer compressed. In August 2026 gospel gained a manuscript and an implementation of a programming language for genomic experiments. The language is **synopsis**, extension `.syp`.[^synopsis] Its starting claim is that genomic comparison is conducted "almost entirely in the vocabulary of *exact* correspondence: percent identity, edit distance, alignment score". It adds that this vocabulary is "provably unable" to answer the question practitioners actually ask: do these two things do the same thing?

The manuscript proves two separation results. There are pairs of units whose content differs by the theoretical minimum, so that no content-based criterion can tell them apart, yet whose effect on the surrounding network diverges without bound. And there are pairs whose content is arbitrarily expensive to reconcile yet whose effect is identical. Content comparison calls the first pair *same* and the second *different*, and is wrong both times. Content and effect are two axes of a plane, and a single score is a projection of that plane onto a line. The fitness scorer made that projection when it folded relevance, severity and direction into one number.

The theory works in finite weighted graphs whose weights are strictly positive. Its first result is a **contact floor**: a strictly positive lower bound $\beta$ on the cost of any distinction. If $\operatorname{sep}(v)$ is the weight of the cheapest cut that separates an item $v$ from the rest of its structure, then

$$
\operatorname{sep}(v) \ \ge\ \beta \ > \ 0
$$

for every item. Nothing in such a system is separated from its context for free. From this the identity of an item is borne by a minimum cut, a region of edges, never by a vertex or a label. That identity therefore survives any relabelling and is not carried by any name a database can store. The value an item registers is a function of the pair (item, receiver), not of the item alone, and the disagreement between receivers is not measurement error. Two items are compared by **cross-demand**, a bidirectional relaxation that certifies correspondence without reading meaning. The manuscript proves that it terminates in at most

$$
\left\lceil \frac{\text{dem}_0}{\eta} \right\rceil
$$

steps, for an initial demand $\text{dem}_0$ and a step floor $\eta$, or declines: there is no third outcome and no divergence.

The language turns these results into rules of grammar. In synopsis, sequences are opaque and cannot be indexed. Every value carries a residue bounded below by the floor, and no constructor produces zero residue, so `identical` cannot be written. The verdict constructor is four-ary: a comparison needs two central columns, comparing the units, and two response columns, comparing what they do to their networks. Omitting the response columns is an arity error rather than a weaker result. Comparing values made under different receiver frames is a scope error. Thresholds have no defaults. Iteration is bounded by construction, and relaxation type-checks only when its step floor is bounded below, in which case the compiler emits the termination bound as a proof obligation it has discharged.

```aside The four refusal theorems
Each is proved by exhibiting the absence of a typing rule, so it is a theorem about the language's fixed grammar rather than about an implementation.[^synopsis]

1. **Exactness is inexpressible.** No well-typed program denotes "$u$ and $v$ are identical": an equality on sequences has no rule, every comparison carries residue, and no indexing operator exists to rebuild identity from bases.
2. **Arity of verdicts.** No well-typed program derives a verdict from fewer than two central and two response columns.
3. **Scope safety.** No well-typed program compares two values created in distinct `under` blocks, since each block introduces a fresh frame index and no rule relates different indices.
4. **Parameter completeness.** Every numeric parameter capable of changing a verdict appears in the program text and is recoverable by the compiler; a threshold cannot be omitted, because no rule supplies a default.

The validation corrupts valid programs line by line: the rejection rate rises from 0 to 1, while the share of rejections attributable to meaning rather than syntax falls from 0.53 to 0.09; all 16 deliberately invalid programs are rejected, each in its expected class.
```

The language is named after the synoptic gospels, the books "that are read in parallel columns because they *align sufficiently*, not because they agree word for word". It has two independent front ends in the repository, one in TypeScript and one in Rust, checked against a shared corpus of programs.[^synrepo] Its manuscript also reports where the construction is open. The four-column verdict assumes that it does not depend on which admissible measure of response is chosen. On solved biochemical networks that assumption fails: only 28.6% of comparisons fall within threshold, with a maximum discrepancy of 0.307 against $\theta = 0.01$. The language makes the failure visible, because its response operator requires its map to be named. In the manuscript's words: "We regard designing a language that cannot hide its open problems as the point."

Its companion, "Four-Column Alignment", begins from a fact every biologist accepts. The two strands of a double helix read as different codon sequences, yet they carry one message. If the message were a property of a codon string, the strands would carry different messages. They do not, so the message is a property of the relation between the strands.[^fourcol] The same paper names the assumption the whole construction rests on: response independence. It shows that the assumption is empirically decidable, and specifies the experiment that would decide it.

## Rescue is a relation, not a trait

Where the method ended up is a field far from the track. In September and October 2026 gospel's folder of collaborations gained a reanalysis of a plant experiment. That experiment was a natural-variation screen of 247 accessions of *Arabidopsis thaliana*, inoculated with the root bacterium *Pseudomonas simiae* (WCS417) under drought. Its aim was to find which genetic backgrounds the bacterium rescues from drought.[^arabidopsis] The screen had reduced its factorial design to six families of numbers per accession. The six were biomass under inoculation, absolute gain, percentage increase, percentage rescue, drought loss and a binary "rescuer" label. The screen mapped each family separately against the genome. The candidate loci differed by family.

The reanalysis works from the screen's workbook alone, and its first result is an audit. Every derived trait is an exact function of three cell means for each accession: inoculated plants under drought, $W_D$; mock-inoculated plants under drought, $M_D$; and mock-inoculated plants without stress, $M_N$. The paper recovers every trait from those three numbers to $10^{-10}$ for all 235 complete accessions. The recovery exposes that one trait family uses no inoculated plants at all, and that the published "tolerance" table reports loss.

The second result is the one that echoes the scorer. A response construction is a map from the three cell means to a number that vanishes exactly when inoculation has no effect. The constructions in use, absolute gain, percentage increase and rescue, disagree about which accessions rescue best. Their top-20% sets overlap with Jaccard indices of only 0.32 to 0.45 in shoots and 0.18 to 0.27 in roots. The paper shows that they are members of one scale-invariant family,

$$
f_\lambda(W_D, M_D, M_N) = \frac{W_D - M_D}{M_D^{\,\lambda}\,(M_N - M_D)^{1-\lambda}},
$$

in which the exponent $\lambda$ chooses the baseline the gain is measured against. The baseline is the size of the stressed mock plant at $\lambda = 1$ (percentage increase), the size of the drought loss at $\lambda = 0$ (rescue), or a geometric compromise between them.

```aside Why the wrong exponent maps drought sensitivity
Suppose each accession $a$ responds to inoculation according to

$$
W_{D,a} - M_{D,a} = \theta_a\,M_{D,a}^{\lambda^*}\,(M_{N,a} - M_{D,a})^{1-\lambda^*},
$$

with $\theta_a$ its true rescue ability and $\lambda^*$ the exponent nature uses. Then $f_{\lambda^*}(a) = \theta_a$, independent of both baselines. For any other exponent,

$$
f_\lambda(a) = \theta_a\left(\frac{M_{D,a}}{M_{N,a} - M_{D,a}}\right)^{\lambda^* - \lambda},
$$

and the ratio in brackets is a monotone transform of the accession's drought sensitivity. A construction with the wrong $\lambda$ therefore loads the mapped phenotype onto drought sensitivity, with the sign of $\lambda^* - \lambda$ setting the direction. Taking logarithms turns the model into a regression whose slope estimates $\lambda^*$; the paper corrects the slope's downward bias by simulation and obtains $\hat\lambda = -0.26$ $[-0.57, -0.02]$ in shoots and $-0.04$ $[-0.26, 0.11]$ in roots. Percentage increase, $\lambda = 1$, lies far outside both intervals.
```

```chart
{"caption": "The λ family of the Arabidopsis reanalysis. For each exponent, the Spearman correlation of the response f_λ with drought loss and with the vigour of unstressed plants, in shoots and roots. Click 'outside it' to see the exponents the data reject. At λ = 1, percentage increase, the response correlates with drought loss at 0.80 in both organs, so a map of it is largely a map of drought sensitivity. Inside the admissible intervals the loading on drought loss is weaker and changes sign; in roots a negative loading on vigour, about −0.34 near λ = 0, remains, as the paper reports.",
 "spec": {"version": "spectacular/v0", "data": {"url": "06-lambda.csv"},
  "fields": {"lambda": {"type": "quantitative", "title": "exponent λ"}, "rho_drought_loss": {"type": "quantitative", "title": "ρ with drought loss"},
             "rho_vigour": {"type": "quantitative", "title": "ρ with unstressed vigour"},
             "organ": {"type": "nominal", "domain": ["Shoot", "Root"], "palette": ["#2ca02c", "#8c564b"]},
             "admissible": {"type": "nominal", "domain": ["inside the data-admissible interval", "outside it"], "palette": ["#1f77b4", "#bbbbbb"]}},
  "layout": {"columns": 2},
  "views": [{"id": "dl", "type": "scatter", "title": "Loading on drought loss", "x": "lambda", "y": "rho_drought_loss", "color": "organ", "pointSize": 5},
            {"id": "vg", "type": "scatter", "title": "Loading on vigour", "x": "lambda", "y": "rho_vigour", "color": "organ", "pointSize": 5},
            {"id": "ad", "type": "bars", "title": "Is λ admissible?", "field": "admissible"},
            {"id": "or", "type": "bars", "title": "Organ", "field": "organ"}]}}
```

The third result applies four-column comparison to accessions: the two mock baselines as the central columns, the two inoculation responses as the response columns. Its verdict is three-valued, correspond, diverge or decline, and the paper calibrates its error rates. The screen can certify that two accessions differ, but essentially never that they are equivalent. The median pair becomes certifiable only at a margin of 1.7 to 2.8 between-accession standard deviations, and the screen resolves four tiers of rescue in shoots and five in roots. The original mapping reported 28 candidate genes, and none recurs across trait families. Three of them come from the trait that uses no inoculated plants, and twelve come from a trait whose ranking of accessions correlates at 0.80 with drought sensitivity. The paper closes with a replication design, in which independent runs matter more than plants per cell. The title comes from its conclusion. The conclusion reads: "'rescue' is a relation among cells of a factorial, not a property of an accession, and the choice among its admissible readings must be made by the data, before mapping, and reported."

## From a speed gene to a relation

Read against its beginning, the history of `gospel` has a shape. It started with a question in the first person, "What does my ACTN3 variant mean for sprint performance?", and a scorer that answered it with a number. The number folded three things together: whether a gene matters for speed, how hard a variant hits the gene, and in which direction the hit moves the runner. The scorer could compute the first two and had no way to compute the third.

Over eighteen months the repository built, piece by piece, the means of keeping such things apart. Fuzzy memberships replaced yes-or-no. The environmental gradient search argued that a genetic effect exists only against the conditions that reveal it. Synopsis made it impossible to write that two things are identical, impossible to issue a verdict without the response columns, and impossible to compare readings made by different receivers. The plant reanalysis showed, with data and a calibrated noise model, what happens when a relation among cells of an experiment is treated as a trait of an individual. The genes found depend on the arithmetic chosen, and the arithmetic can be estimated rather than assumed.

The sprint question has the same structure. An *ACTN3* genotype is a property of a person, and the effect the literature reports is a difference between groups of athletes. Whether one sprinter's alleles made a tenth of a second's difference to his 10.78, or to anyone's 9.58, is a comparison with a baseline that no single genome contains. Gospel did not answer the question it started with. It ended with a precise account of why that question, as first asked, could not be answered by reading one genome, and of what a comparison would have to look like to answer it.

[^readme1]: The first README, commit [`7c76298`](https://github.com/fullscreen-triangle/gospel/commit/7c76298), 25 April 2025, and the example query of [`818aacd`](https://github.com/fullscreen-triangle/gospel/commit/818aacd) the same day; the Pollio sentence is from [`f93a9d4`](https://github.com/fullscreen-triangle/gospel/commit/f93a9d4), 5 May 2025. The PubMed identifiers 12879365 and 18043716 are given in the README's knowledge-base example.
[^constants]: [`gospel/domains/fitness/constants.py`](https://github.com/fullscreen-triangle/gospel/blob/HEAD/gospel/domains/fitness/constants.py): traits (line 8), gene tables (lines 24–198), `FITNESS_SNPS` (lines 200–248). The book's script `06-gospel.py` parses this file without importing it and writes the tables behind figures 1 and 2.
[^models]: [`gospel/domains/fitness/models.py`](https://github.com/fullscreen-triangle/gospel/blob/HEAD/gospel/domains/fitness/models.py): trait profile with diminishing returns (lines 71–90), weights and thresholds (174–200), `analyze_variant` (203–300), overall score (365–385), consequence factors (387–407).
[^scoring]: [`gospel/core/scoring.py`](https://github.com/fullscreen-triangle/gospel/blob/HEAD/gospel/core/scoring.py): `FitnessScorer` (lines 49–160), consequence factors (162–185), integrated score with conservation (508–544).
[^layout]: [`gospel/cli/main.py`](https://github.com/fullscreen-triangle/gospel/blob/HEAD/gospel/cli/main.py) (subcommands `analyze`, `llm`, `score`), [`gospel/llm/`](https://github.com/fullscreen-triangle/gospel/tree/HEAD/gospel/llm), the Rust core [`core/src/`](https://github.com/fullscreen-triangle/gospel/tree/HEAD/core/src), [`gospel-rust/src/turbulance.rs`](https://github.com/fullscreen-triangle/gospel/blob/HEAD/gospel-rust/src/turbulance.rs) and the example [`examples/turbulance_genomic_analysis.trb`](https://github.com/fullscreen-triangle/gospel/blob/HEAD/examples/turbulance_genomic_analysis.trb), from which the excerpt is shortened.
[^formal]: Commit [`ca0cf91`](https://github.com/fullscreen-triangle/gospel/commit/ca0cf91), 20 June 2025. The fitness code in `gospel/domains/fitness/` was not changed by it.
[^gospeltex]: [`docs/gospel.tex`](https://github.com/fullscreen-triangle/gospel/blob/HEAD/docs/gospel.tex): the Cellular Information Content Theorem (near line 160) and environmental gradient search (near lines 1118–1160). Also the fuzzy-Bayesian definition and membership functions (near lines 1267–1300), the decision-network figures and the convergence figures (near lines 1245–1265), and the fitness figure (near line 2270).
[^stellas]: [`docs/publication/st-stellas-sequence.tex`](https://github.com/fullscreen-triangle/gospel/blob/HEAD/docs/publication/st-stellas-sequence.tex), September 2025. The palindrome argument in the text is the book's derivation from the stated mapping.
[^categorical]: [`docs/oscillations/categorical-definition-of-biology.tex`](https://github.com/fullscreen-triangle/gospel/blob/HEAD/docs/oscillations/categorical-definition-of-biology.tex); the capacitor and C-value papers are under [`new_testament/publication/`](https://github.com/fullscreen-triangle/gospel/tree/HEAD/new_testament/publication); the monograph is [`partition-theory/main.tex`](https://github.com/fullscreen-triangle/gospel/blob/HEAD/partition-theory/main.tex).
[^synopsis]: [`vivid-symbolism/publications/column-synopsis-genomic-script/synopsis-genomic-scripting.tex`](https://github.com/fullscreen-triangle/gospel/blob/HEAD/vivid-symbolism/publications/column-synopsis-genomic-script/synopsis-genomic-scripting.tex), August 2026: abstract, the refusal theorems (section "The refusal theorems") and the validation figure.
[^synrepo]: [`synopsis/`](https://github.com/fullscreen-triangle/gospel/tree/HEAD/synopsis): `ts/`, `rs/` and the shared `corpus/`.
[^fourcol]: [`vivid-symbolism/publications/four-column-alignment/four-column-alignment.tex`](https://github.com/fullscreen-triangle/gospel/blob/HEAD/vivid-symbolism/publications/four-column-alignment/four-column-alignment.tex).
[^arabidopsis]: [`vivid-symbolism/collaboration/arabidopsis-gwas/arabdopsis-drought-gwas-rescue.tex`](https://github.com/fullscreen-triangle/gospel/blob/HEAD/vivid-symbolism/collaboration/arabidopsis-gwas/arabdopsis-drought-gwas-rescue.tex) (abstract; the definition of the λ family and the proposition after it; the estimation of λ). Figure 7 is drawn from [`results/E4_canonical.json`](https://github.com/fullscreen-triangle/gospel/blob/HEAD/vivid-symbolism/collaboration/arabidopsis-gwas/results/E4_canonical.json), which holds summary correlations only, no accession-level data.

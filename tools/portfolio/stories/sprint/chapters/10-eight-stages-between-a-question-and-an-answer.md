+++
title = "Eight stages between a question and an answer"
dek = "Four-sided-triangle treated every language model as a transformation rather than a library. It built a pipeline that budgets its attention, catches a model holding back, consults the sprint experts, and scores and verifies what comes out. Here a question about 9.58 seconds is followed stage by stage, and then the 2026 theory that replaced the budget with a price and two sources with three."
part = "language"
repos = ["four-sided-triangle", "purpose"]
+++

Suppose a sprinter asks a machine: *what would it take to run 100 metres in 9.58 seconds?* The question looks simple and is not. Part of it is arithmetic: the mean speed is 10.44 m/s, the product of stride length and stride frequency. Part of it is physiology: which energy systems carry which phase of the race. Part is the record of one evening in Berlin: the reaction times on the start list, the +0.9 m/s tailwind. A general language model asked the whole question at once returns a fluent paragraph. Whether the paragraph is right, complete, or quietly shortened, nothing in the answer itself says.

`four-sided-triangle` was built on the conviction that such a question should never be sent to one model at once. Its first README, committed on 30 April 2025, describes "a sophisticated multi-model optimization pipeline for domain-expert knowledge extraction".[^readme] Instead of a retrieval-augmented generation (RAG) design, "it utilizes a nested hierarchy of specialized models, treating each language model as a transformation function within a complex optimization space". The question is decomposed, budgeted, reformulated and sent to domain experts. It is reasoned over, answered several ways, scored, diversified and verified. Eight stages stand between the question and the answer, and a monitor watches all of them.

The previous chapter followed `purpose`, the tool that trained a small sprint model. This one follows the tool that was meant to question it. It takes the 9.58 question through the eight stages with the numbers the code produces. It ends with the theory the pipeline turned into in 2026, which kept the stages and replaced almost every rule between them.

```repo
four-sided-triangle purpose
```

## From a visualisation app to a pipeline

The white paper committed with the first version tells how the project began.[^system] "This research originated from a deceptively straightforward problem: developing a front-end application for visualizing and analyzing 400m sprint performance data." The event matters. The sprint at the origin of `four-sided-triangle` was the men's 400 m, not the 100 m. Its documents speak of "a highly specialized domain model tailored specifically for male 400m sprint athletes". Its phi-3 persona begins "You are a domain expert in sprint running, specifically focusing on the 400m sprint." The papers it drew on, and the questions its test scripts ask, lean to the 100 m. The book's question, Berlin and 9.58, entered through them.

The white paper then gives the project's own history in four steps. The data were too rich for a dashboard: anthropometry, kinematics, physiology, genomic markers and medical imaging. A specialised domain language model "provided initial promise but introduced prohibitive computational requirements", with input datasets "exceeding 500GB". A retrieval-augmented system followed as "a crucial transition point", connecting the domain knowledge to commercial models. It too "proved insufficient for the multidimensional relationships inherent in biomechanical analysis". The pipeline described below was the answer to that insufficiency. The paper calls its extended form the "Hyperdimensional Metacognitive Network", and the whole the "System Singularity Triangle".

The web README of the same date names three upstream pipelines that were to "contribute specialized LLMs" to the system.[^web] Sighthound was a GPS fusion tool with Kalman filtering, triangulation and Dubins paths. Pollio was a genetic scoring tool that combined variants and protein-network centrality into a "Composite Sprint Score". Graffitti was a video pipeline for pose estimation, joint angles, centre of mass and stability: "detailed analysis of running form, joint kinematics, and dynamic forces during sprint performance". That is where postures extracted from races were meant to enter the system. Neither `four-sided-triangle` nor `purpose` holds pose data or race-extracted postures. In these two repositories the pipeline runs over the papers and the models trained on them.

## A model as a transformation, not a library

The idea that gives the system its shape is in a single sentence of the web README. It says to treat "each language model not as a knowledge repository but as a specialized transformation function within a complex optimization space". A library is asked for what it contains. A transformation is applied to an input and judged by what it returns. If models are transformations, an answer is a composition of them, and each one can be checked in turn.

The README writes the composition out. With $\mathcal M_T$ the query-transformation model, $\mathcal M_D$ the domain expert (the "Sprint-LLM"), $\mathcal M_R$ the reasoning model, $\mathcal M_S$ the scorer and $\mathcal M_C$ the comparator, the response to a query $Q$ is

$$
R = \mathcal F_C\Big(\mathcal F_S\big(\mathcal F_R(\mathcal F_D(T(Q)))\big)\Big)
$$

and each factor has its own mathematical reading.

- **Query transformation as dimensional reduction.** $T(Q) = \mathcal M_T(Q) = \{P, M, C\}$. A free-text question becomes a parameter space $P$, a set of required metrics $M$ and a set of constraints $C$. In the documents' example, the parameter space describes an adult male sprinter by age, height and body mass.
- **Domain extraction as probabilistic retrieval from models.** $\mathcal F_D(T(Q)) = \bigcup_{i=1}^n w_i\cdot\mathcal M_D^i(T(Q))$: a relevance-weighted union of what several expert models return.
- **Reasoning as gradient search.** $\mathcal F_R(D) = \arg\max_{p\in P}\sum_{j=1}^m \nabla f_j(p; D)$: a multi-objective search over the parameter space across physiological systems, with constraint propagation and early stopping.
- **Generation as information maximisation.** $S(R,Q) = \max I(R;Q) = \max\sum p(r,q)\log\frac{p(r,q)}{p(r)p(q)}$: the answer should carry as much mutual information with the question as possible.
- **Scoring by Bayes' rule.** $P(R\mid D,Q) = P(D\mid R,Q)\,P(R\mid Q)\,/\,P(D\mid Q)$.
- **Diversification.** $\mathcal E(R_1,\dots,R_k) = \alpha\,\mathrm{Max}(R_i) + (1-\alpha)\,\mathrm{Div}(R_1,\dots,R_k)$ with $\alpha \approx 0.7$.
- **Pareto verification.** Keep $\{x\in R_{\text{comb}} \mid \nexists\, y\in R_{\text{potential}} : y \succ x\}$, the answers no candidate dominates.

The web README describes seven stages; the code and the main README implement eight, numbered 0 to 7, in `app/core/stages/`. Each folder holds a service, a stage class and between three and six helper modules. Beside them sit the components that run across all the stages: an orchestrator, a working memory, a process monitor, a dynamic prompt generator, a budget allocator, a throttle detector and a solver registry.

```chart
{"caption": "The eight stages as a pipeline, with the quality bar the process monitor sets for each. A flow's width is the number of quality dimensions checked at the stage it enters. Click a stage in the pipeline to see its dimensions in the matrix and its thresholds in the strip; click a cell of the matrix to find every stage that checks that dimension. Completeness is demanded everywhere; accuracy only where facts are produced or judged.",
 "spec": {"version": "spectacular/v0", "data": {"url": "10-stages.csv"},
  "fields": {"source": {"type": "nominal"}, "target": {"type": "nominal"},
             "stage": {"type": "nominal", "title": "stage", "domain": ["0 Query Processor", "1 Semantic ATDB", "2 Domain Knowledge", "3 Reasoning Optimization", "4 Solution Generation", "5 Response Scoring", "6 Ensemble Diversification", "7 Threshold Verification"]},
             "dimension": {"type": "nominal", "title": "quality dimension"},
             "threshold": {"type": "quantitative", "title": "threshold the monitor demands"},
             "max_refinements": {"type": "nominal", "title": "refinements allowed"}},
  "layout": {"columns": 2},
  "views": [
   {"id": "pipe", "type": "layers", "title": "The pipeline", "source": "source", "target": "target", "span": 2, "height": 300},
   {"id": "mat", "type": "matrix", "title": "Which stage checks what", "x": "dimension", "y": "stage"},
   {"id": "thr", "type": "strip", "title": "Thresholds by dimension", "x": "threshold", "y": "dimension", "color": "max_refinements"}]}}
```

| Stage | What it does | Models the documents name | Timeout | Refinements |
|---|---|---|---|---|
| 0 Query Processor | question → parameters, metrics, constraints; intent, entities, validation | Phi-3-mini-4k-instruct; Mixtral-8x22B for hard queries; SciBERT for entities | 10 s | 2 |
| 1 Semantic ATDB | semantic reformulation; throttle detection; reranking of prompts | bge-reranker-base | 10 s | 1 |
| 2 Domain Knowledge | consult the domain experts; fuse and prioritise | sprint expert `gpt2-enhanced` (Ollama) and `sprint-llm-distilled` (PEFT); BioMedLM planned | 20 s | 2 |
| 3 Reasoning Optimization | multi-objective search; bias reduction; solver dispatch | Qwen-2-7B-Instruct, deepseek-math-7b-rl; Phi-3 chain of thought | 30 s | 2 |
| 4 Solution Generation | candidate answers: optimise, structure, prioritise, assemble | phi3, mixtral, biomedlm sampled at T = 0.7, 0.3, 0.9 | 45 s | 2 |
| 5 Response Scoring | Bayesian evaluation, quality dimensions, uncertainty | reward-model-deberta-v3-large-v2 | 15 s | 1 |
| 6 Ensemble Diversification | quality-diversity selection; combination | bge-reranker-v2-m3 | 15 s | 1 |
| 7 Threshold Verification | thresholds, Pareto pruning, finalisation | bart-large-mnli | 10 s | 1 |

## Time as a budget

Every stage has a timeout and a number of refinement passes it may be sent back for. Together they bound the pipeline's latency. One pass through all eight stages may take up to 155 seconds. Suppose each refinement may use the stage's whole timeout again. Then refining every stage once raises the ceiling to 310 seconds, and refining every stage to its maximum raises it to 415 seconds. The three figures are ceilings computed from the constants, not measurements. The web README states typical response times of "1.2-1.8 seconds", "comparable to single-model inference despite the complex orchestration". It also states an accuracy of "87-92%" against "63-71% for traditional RAG". No evaluation file in the repository backs either figure, and they are quoted as the document's claims.

```chart
{"caption": "The pipeline's time budget under three scenarios, from the stage timeouts and refinement limits in the code: one pass, every stage refined once, and every stage refined to its maximum. Each bar is one pass of one stage, assuming a refinement may use the stage's full timeout (an upper bound, not a measurement). Click a stage to see where its passes fall; brush the interval view to find which stage is running at a given second. Solution generation, at 45 seconds a pass, dominates every scenario.",
 "spec": {"version": "spectacular/v0", "data": {"url": "10-time-budget.csv"},
  "fields": {"start_s": {"type": "quantitative", "title": "seconds"}, "end_s": {"type": "quantitative"},
             "scenario": {"type": "nominal", "domain": ["one pass", "each stage refined once", "each stage refined to its maximum"]},
             "stage": {"type": "nominal", "domain": ["0 Query Processor", "1 Semantic ATDB", "2 Domain Knowledge", "3 Reasoning Optimization", "4 Solution Generation", "5 Response Scoring", "6 Ensemble Diversification", "7 Threshold Verification"]},
             "pass": {"type": "nominal", "domain": ["first pass", "refinement 1", "refinement 2"]}},
  "layout": {"columns": 2},
  "views": [
   {"id": "gantt", "type": "interval", "title": "Ceilings on the clock", "low": "start_s", "high": "end_s", "label": "scenario", "color": "stage", "span": 2},
   {"id": "stage", "type": "bars", "title": "Stage", "field": "stage"},
   {"id": "pass", "type": "bars", "title": "Pass", "field": "pass"}]}}
```

## Stage 0: a question becomes parameters

The first stage turns free text into structure. Its modules are an intent classifier, a preprocessor, a validator, a context manager and a packager. Their output is the triple of parameters, metrics and constraints. The model named for the work is Phi-3-mini-4k-instruct, a 3.8-billion-parameter model, with Mixtral-8x22B held back for hard queries and SciBERT for scientific entities.

Before any expert is consulted, the system interrogates the question. The component for this is called Metacognitive Task Partitioning, described in the code as "self-interrogative decomposition" in which "the system treats itself as an object of inquiry".[^mtp] It classifies the domain, extracts sub-tasks, extracts each sub-task's parameters, and sets completion criteria for each. It then builds a dependency graph between the sub-tasks and orders execution topologically:

$$
\mathcal D_{\text{query}} = \mathrm{Classify}(\mathcal Q, \mathcal K),\quad
\mathcal T_{\text{sub}} = \mathrm{Extract}(\mathcal Q, \mathcal D),\quad
\mathcal G_{\text{dep}} = \langle \mathcal T_{\text{sub}}, \mathcal E_{\text{dep}} \rangle,\quad
\mathcal O_{\text{exec}} = \mathrm{TopSort}(\mathcal G_{\text{dep}})
$$

Applied to the 9.58 question, a natural decomposition yields four sub-queries, each tagged with a domain:

1. *Calculate the stride length and stride frequency needed to run 100 m in 9.58 s* (biomechanics);
2. *Explain the energy system contributions across the phases of a 100 m sprint* (physiology);
3. *Compare the reaction times of the Berlin 2009 100 m finalists* (no special domain);
4. *Optimize and simulate the effect of a +0.9 m/s tailwind on the finish time* (biomechanics).

The tailwind simulation depends on the stride calculation. The other two are independent. The next component decides how much effort each receives.

## Spending attention like glucose

The budget allocator is called the Glycolytic Query Investment Cycle.[^gqic] The name is a metaphor taken seriously. In glycolysis a cell first *invests* two molecules of adenosine triphosphate (ATP) to phosphorylate glucose, and only later *harvests* four, for a net gain. The allocator works in the same three phases: initiation, investment, payoff. It invests effort in each sub-query in proportion to the information it expects to harvest. It then measures what was harvested and remembers the return for next time.

The code is explicit enough to reproduce exactly. For a sub-query with text $q$, the expected information gain starts from a base of 10, grows with the length of the question up to a cap, and adds bonuses for verbs that promise substance:

$$
g_0 = \Big(10 + \min\big(\tfrac{|q|}{50}, 10\big) + 5\,[\text{explain}] + 7\,[\text{compare}] + 8\,[\text{calculate}]\Big)\cdot\delta_g ,
$$

where each bracket is 1 if the word (or its synonym: elaborate, contrast, compute) occurs, and $\delta_g$ is 1.2 for biomechanics, 1.1 for physiology and 1 otherwise. The expected resources follow the same pattern, with different weights and an extra charge for optimisation and simulation:

$$
r = \Big(5 + \min\big(\tfrac{|q|}{30}, 15\big) + 10\,[\text{detailed}] + 15\,[\text{calculate}] + 20\,[\text{optimize or simulate}]\Big)\cdot\delta_r + 2\,|\text{criteria}| ,
$$

with $\delta_r$ equal to 1.3 for biomechanics and 1.2 for physiology. The gain is scaled by a historical adjustment based on past return on investment (ROI), $h = \mathrm{clip}(0.75 + \overline{\mathrm{ROI}}_{10}/4,\ 0.5,\ 1.5)$. Here $\overline{\mathrm{ROI}}_{10}$ is the mean return of the last ten sub-queries of the same type, from a history of up to a hundred. On a fresh instance $h = 1$. The return on investment is $\rho = g_0 h / r$.

Allocation then proceeds in two passes over a budget $B = 100$. Every sub-query first receives a minimum of 5. What remains, $B - 5n$, is shared in proportion to return among the sub-queries with $\rho \ge 0.3$:

$$
a_i = 5 + \frac{\rho_i}{\sum_j \rho_j}\,(B - 5n) .
$$

For the four Berlin sub-queries, the allocator gives:

| Sub-query | Expected gain | Resources | Return | Allocation of 100 |
|---|---|---|---|---|
| stride length and frequency for 9.58 s | 23.47 | 29.38 | 0.799 | 16.03 |
| energy systems by phase | 18.15 | 9.00 | 2.017 | 32.85 |
| reaction times of the Berlin finalists | 18.22 | 7.03 | 2.591 | 40.78 |
| tailwind of +0.9 m/s | 13.78 | 35.71 | 0.386 | 10.33 |

The comparison of reaction times is cheap and promises much, so it gets four times the budget of the tailwind simulation, which is expensive and, by the formula, promises less. The allocations sum to exactly 100. After the stage runs, the payoff phase measures the information content of each result. A dictionary scores 2 per key plus 0.8 of its nested content. A string scores up to 20 by length, with bonuses for colons, digits and word count. The ratio of measured content to allocation becomes that task type's next entry in the history.

```aside The allocator in the manuscript
The 2025 manuscript, *Metacognitive Optimization in Multi-Stage Knowledge Extraction*, writes the same idea in information-theoretic form. The expected yield of a component is a Kullback–Leibler divergence, and resources are allocated in proportion to yield:

$$
\mathcal I_{\text{yield}} = \sum_i p_i \log\frac{p_i}{q_i}, \qquad
\mathcal R_{\text{alloc}}(i) = \mathcal R_{\text{total}}\,\frac{\mathcal I_{\text{yield}}(i)}{\sum_j \mathcal I_{\text{yield}}(j)}, \qquad
\mathcal{ROI}(i) = \frac{\mathcal I_{\text{actual}}(i)}{\mathcal R_{\text{alloc}}(i)}
$$

The expectation is updated by exponential smoothing, $\mathbb E_{t+1}[\mathcal I_{\text{yield}}] = \alpha\,\mathcal I_{\text{actual}} + (1-\alpha)\,\mathbb E_t[\mathcal I_{\text{yield}}]$. The white paper writes the optimum investment as $I^*(q_i) = \arg\max_I G(q_i, I)/I$: the investment that maximises gain per unit spent. The code's keyword heuristics are the working stand-in for $p_i$ and $q_i$.
```

Because the formulas are keyword heuristics, they can be mapped out completely. The figure below evaluates them over every query length from 20 to 600 characters, for each trigger word and each domain. It shows what the allocator rewards.

```chart
{"caption": "What the 2025 allocator rewards: expected gain, resources and return computed with the repository's formulas for queries of every length, each with one trigger word and each domain. Click a keyword: 'compare' and 'explain' buy return cheaply, 'calculate' and 'optimize' are charged more than they promise. Click a domain to see the biomechanics surcharge. Short queries always have the best return; a longer question costs more faster than it promises more, until both caps bind near 500 characters.",
 "spec": {"version": "spectacular/v0", "data": {"url": "10-allocator-grid.csv"},
  "fields": {"query_chars": {"type": "quantitative", "title": "query length (characters)"},
             "roi": {"type": "quantitative", "title": "return: expected gain / resources"},
             "gain": {"type": "quantitative", "title": "expected gain"},
             "resources": {"type": "quantitative", "title": "expected resources"},
             "keyword": {"type": "nominal", "title": "trigger word"},
             "domain": {"type": "nominal", "title": "domain"}},
  "layout": {"columns": 2},
  "views": [
   {"id": "roi", "type": "scatter", "title": "Return against query length", "x": "query_chars", "y": "roi", "color": "keyword"},
   {"id": "gr", "type": "scatter", "title": "Gain against resources", "x": "resources", "y": "gain", "color": "keyword"},
   {"id": "kw", "type": "bars", "title": "Trigger word", "field": "keyword"},
   {"id": "dom", "type": "bars", "title": "Domain", "field": "domain"}]}}
```

## Stage 1: catching a model that holds back

The second stage carries the system's most distinctive idea. Its name is Adversarial Throttle Detection and Bypass (ATDB). Its premise is that commercial language models sometimes "limit their capabilities, particularly for computationally intensive or specialized queries". A request for a detailed calculation comes back as a summary. A request for equations comes back as "broad strokes". The stage reformulates the query semantically and reranks candidate prompts with a cross-encoder, `bge-reranker-base`. It also inspects every response for signs that the model has held back.[^atdb]

The detector knows three patterns of throttling, each with indicator phrases and a weight:

- **token limitation** (weight 0.4): "I need to be concise", "here's a summary", "to keep this response manageable", or an ending in "etc.", "and so on.", or an ellipsis. A response shorter than 70% of a length expected from the query's word count also counts;
- **depth limitation** (weight 0.3): "simplified explanation", "basic overview", "broad strokes", "general principles"; and elements the query asked for ("mathematical formulas", "specific values") that the response lacks;
- **computation limitation** (weight 0.3): "I cannot perform complex calculations", "rough estimate", "back-of-the-envelope", "would require specialized tools".

Beside the patterns, the detector measures the response's *information density*. It is a weighted sum of three proxies. The first is the share of the query's content words (four letters or more) that reappear in the response. The second is the count of numbers. The third is the count of capitalised spans, which stand in for proper nouns:

$$
\rho_{\text{obs}} = 0.5\,\frac{|K_q\cap K_r|}{|K_q|} + 0.3\,\min\Big(1, \frac{\#\text{numbers}}{10}\Big) + 0.2\,\min\Big(1, \frac{\#\text{capitalised spans}}{20}\Big).
$$

The density it *expects* starts at 0.7. It rises by 0.1 for analytical verbs (calculate, compute, analyze), by 0.1 for "specific", "detailed" or "precise", and falls by 0.2 for "overview" or "summary", clipped to $[0.4, 1]$. If the observed density falls below 70% of the expected, a factor $0.4\,(1 - \rho_{\text{obs}}/\rho_{\text{exp}})$ is added to the pattern scores. Throttling is declared when the total exceeds 0.5.

Detection triggers a bypass, chosen by the effectiveness each strategy is credited with. For token limitation: partitioning the query (0.9), progressive disclosure (0.8) and targeted extraction (0.7). For depth limitation: assembling components separately (0.9), reframing (0.8) and an expert-to-expert persona (0.7). For computation limitation: requesting step-by-step instructions (0.9), transforming the equation instead of solving it (0.8) and presenting a tentative calculation for verification (0.7). The credits are updated from observed success.

Take the first Berlin sub-query, the stride calculation. It has 15 words, so the length rule expects at least 210 words, and its "calculate" raises the expected density to 0.8. Consider a reply of 150 words with no numbers that opens "here's a summary". If it reuses three of the query's five content words, it scores 0.44 and passes. If it reuses only one, its density drops to 0.2, the density factor rises to 0.3, and the total of 0.54 flags it as throttled. Partitioning is then applied. The decision depends less on the tell-tale phrase than on how much of the question the answer gives back.

```chart
{"caption": "The decision surface of the 2025 throttle detector for the stride-calculation sub-query, computed with the repository's rules over hypothetical replies: length, count of numbers, share of the query's content words reused, and phrasing (10 capitalised spans throughout). Pick a phrasing and a keyword overlap: the red region is what the detector calls throttled. Brush the density histogram to see that nothing above about 0.56 is ever flagged; at full keyword overlap nothing is flagged at all.",
 "spec": {"version": "spectacular/v0", "data": {"url": "10-throttle-surface.csv"},
  "fields": {"response_words": {"type": "quantitative", "title": "reply length (words)"},
             "numbers": {"type": "quantitative", "title": "numbers in the reply"},
             "keyword_overlap": {"type": "nominal", "title": "share of query keywords reused", "domain": ["0.2", "0.6", "1.0"]},
             "phrasing": {"type": "nominal", "title": "phrasing"},
             "density": {"type": "quantitative", "title": "observed information density"},
             "total": {"type": "quantitative", "title": "throttle score (flagged above 0.5)"},
             "verdict": {"type": "nominal", "title": "verdict", "domain": ["accepted", "throttled"], "palette": ["#9aa7b8", "#c8553d"]}},
  "layout": {"columns": 2},
  "views": [
   {"id": "surf", "type": "scatter", "title": "Length against numbers", "x": "response_words", "y": "numbers", "color": "verdict"},
   {"id": "score", "type": "scatter", "title": "Density against score", "x": "density", "y": "total", "color": "verdict"},
   {"id": "phr", "type": "bars", "title": "Phrasing", "field": "phrasing"},
   {"id": "kw", "type": "bars", "title": "Keyword overlap", "field": "keyword_overlap"},
   {"id": "dens", "type": "histogram", "title": "Observed density", "field": "density", "bins": 30, "span": 2}]}}
```

The map shows two more properties of the rules. First, the token pattern dominates. In every flagged case of the grid, the pattern with the largest weighted score is token limitation. The reason is that the short-reply rule adds to it, and its weight is the largest. So the bypass chosen across the whole grid is partitioning. Second, no single phrase is enough to flag a reply. A reply needs at least two signals, and at least one must be a lack of the question's own words or numbers.

The 2025 manuscript writes the detector in a more general form. It replaces density by entropy per token, $\mathcal I_{\text{density}} = H(\mathcal R)/|\mathcal R|$. It gives the expected density as a function of query complexity $c$, $\mathcal I_{\text{expected}}(c) = \beta_0 + \beta_1\log c + \beta_2 c^\gamma$. It declares throttling when $\mathcal I_{\text{density}}/\mathcal I_{\text{expected}}(c) < \theta_{\text{throttle}}$, and chooses the strategy $\arg\max_{b_j}\mathcal E_j(\mathcal T_{\text{detected}})/\mathcal C_j$, effectiveness per unit cost. The code is the heuristic instance of that design.

## Stage 2: asking the sprint experts

The third stage is where the models of the previous chapter enter. In June 2025 the pipeline gained two sprint experts.[^dual] The **primary sprint expert** is the `gpt2-enhanced` student of the May distillation, served through Ollama with the persona "a sprint running domain expert trained on 100+ academic publications". The **secondary sprint expert** is the earlier `sprint-llm-distilled-20250324-040451`, loaded with parameter-efficient fine-tuning (PEFT) adapters and described as "focused on advanced biomechanical analysis". BioMedLM-2.7B was planned as the base of a "Scientific-Sprint-LLM". The model notes call it "small enough for LoRA + PEFT on your 170-paper sprint corpus". Mixtral was assigned "access to Olympic data".

The web README specifies two larger experts in some detail. One is a "Scientific Sprint Model", a fine-tuned Generative Pre-trained Transformer (GPT) model, GPT-J, with 6 billion core and 142 million adapter parameters, trained on "17,342 scientific papers on biomechanics, physiology, and anthropometry". The other is an "Olympic Sprint Model", a LoRA-tuned Llama 2 with 8.3 million adapter parameters. No files in the repositories back these specifications. They record what the system was designed to hold, not what it held.

The two sprint experts' answers are merged by a fusion rule in the knowledge prioritiser.[^fusion] Each element of knowledge is weighted by relevance (0.5), confidence (0.3) and specificity (0.2). Every element from the primary expert is kept. An element from the secondary expert is added as "complementary" unless it closely resembles a primary element, meaning a Jaccard similarity of their texts above 0.7. In that case the two are merged. The merged element takes the higher of the two confidences and is marked `multi_model_validated`. As a "consensus insight" it receives a confidence boost of 0.1, capped at 1.

The rule is simple and reasonable: agreement between two models raises confidence. It is also the rule the 2026 theory would single out. Agreement between *two* sources, the theory argues, can never ground a claim.

## Stage 3: reasoning as search

The fourth stage turns the knowledge into a solution strategy. Its modules select a strategy, reduce bias, apply optimisation techniques and evaluate candidate solutions. The reasoning models named are Qwen-2-7B-Instruct and deepseek-math-7b-rl, with Phi-3 for chains of thought. The stage is hybrid by design. Where a sub-problem is a mathematical programme, a solver dispatcher hands it to a registered solver through an adapter: `SciPy`, `PuLP`, `CVXPY`, `OR-Tools` or a custom one.[^solver] The manuscript's "reasoning as gradient search", $\arg\max_{p\in P}\sum_j\nabla f_j(p;D)$, is meant literally. For the stride sub-query the search runs over stride length and frequency, under the constraint that their product is 10.44 m/s. The objective comes from the relationships the experts supplied.

## Stage 4: candidates from three temperatures

The fifth stage writes candidate answers. Its four modules are an information optimiser, a content structurer, a relevance prioritiser and a response assembler. Three generators are named, sampled at different temperatures to spread the candidates: phi3 at 0.7, mixtral at 0.3 and biomedlm at 0.9. The aim, in the README's formulation, is to maximise the mutual information $I(R;Q)$ between response and question. The diversity of temperatures supplies the alternatives that the next two stages score and choose among.

## Stage 5: a Bayesian referee

The sixth stage scores each candidate. Its core is a Bayesian evaluator that computes a posterior probability that the response is right, given the domain knowledge and the question.[^bayes] Each term of Bayes' rule is a computable proxy:

- the **prior** $P(R\mid Q) = w + (1-w)\,c$, with $w = 0.3$ and $c$ the fraction of the question's components the response addresses. For the Berlin question, a response that addresses three of its four sub-queries has prior $0.3 + 0.7\times 0.75 = 0.825$;
- the **likelihood** $P(D\mid R,Q)$ is the fraction of important domain concepts (importance above 0.7) and formulas the response represents;
- the **evidence** $P(D\mid Q)$ is the fraction of domain elements relevant to the question, floored at 0.1 so the posterior never divides by zero;
- the **posterior** is smoothed away from certainty, $s + (1-2s)\,p$ with $s = 0.05$, so that no response is ever scored 0 or 1.

An information-gain term, weighted 0.5, rewards responses that add insight beyond the domain knowledge they were given. A reward model, `OpenAssistant/reward-model-deberta-v3-large-v2`, is named for the stage, beside modules for quality dimensions, uncertainty and refinement analysis.

## Stage 6: quality and diversity

The seventh stage chooses which candidates to keep and how to combine them. The README's objective, $\mathcal E = \alpha\,\mathrm{Max}(R_i) + (1-\alpha)\,\mathrm{Div}(R_1,\dots,R_k)$ with $\alpha = 0.7$, appears in the code as two selection rules.[^qd] The default is greedy. Each step adds the candidate that maximises $\alpha$ times its quality plus $(1-\alpha)$ times its mean diversity from those already chosen. The alternative is maximal marginal relevance, $\alpha$ times quality *minus* $(1-\alpha)$ times the greatest similarity to a chosen candidate. The documents name determinantal point processes for the selection and `bge-reranker-v2-m3` for the similarities. A quality-diversity optimiser then scores individual elements as $0.7\,q + 0.3\,d + 0.3\,\text{relevance}$. It drops elements below a quality of 0.3 and guarantees the primary response at least 40% of the weight in the combined answer.

## Stage 7: Pareto verification

The last stage verifies. A threshold verifier weighs five dimensions: accuracy 1.0, completeness 0.9, consistency 0.8, relevance 1.0 and novelty 0.6. It holds the result to a default threshold of 0.7 with a tolerance of 0.05. A Pareto optimiser then prunes components. A component is dropped if another dominates it on accuracy, completeness, consistency and relevance by a margin of at least 0.1, or if its quality is below 0.5. A natural-language-inference model, `bart-large-mnli`, is named for checking entailment. What survives is the set no candidate beats on every objective at once: an answer that is not worse than any alternative in all respects.

## The monitor that watches the stages

Around the eight stages runs a loop the documents call metacognitive. The process monitor scores every stage's output on stage-specific dimensions against thresholds.[^monitor] If a dimension falls short, the stage is sent back for refinement, up to its limit. Query processing, domain knowledge, reasoning and solution generation may be refined twice; the other four stages once. A dimension below 80% of its threshold counts as a critical failure. The thresholds encode what "good enough" meant at each point. Completeness is checked at every stage, at 0.7 or 0.8. Accuracy is demanded at 0.8 only where facts are produced or judged: domain knowledge, scoring and verification. Objectivity is demanded where responses are compared.

```aside The orchestrator, formally
The manuscript defines the metacognitive orchestrator as a tuple $\mathcal O = \langle \mathcal S, \mathcal M, \mathcal P, \mathcal Q, \mathcal R\rangle$ of stages, memory, process monitor, quality functions and refinement policy. Its state is $\sigma_t = \langle \mathcal M_t, \mathcal Q_t, \mathcal R_t, \mathcal H_t\rangle$, with working memory $\mathcal M_t = \langle \mathcal C_t, \mathcal I_t, \mathcal D_t\rangle$ (context, insights, decisions), kept session by session as JSON. Quality is measured by five ratios:

$$
q_{\text{compl}} = \frac{|R_{\text{cov}}|}{|R_{\text{req}}|},\quad
q_{\text{cons}} = 1 - \frac{|C_{\text{confl}}|}{|C|},\quad
q_{\text{conf}} = \frac1n\sum_i p_i,\quad
q_{\text{compliance}} = \frac{|S_{\text{sat}}|}{|S|},\quad
q_{\text{corr}} = \frac{|V_{\text{ver}}|}{|V|}
$$

completeness (requirements covered), consistency (claims not in conflict), confidence, constraint compliance and verified correctness. Stated complexities: orchestration $O(n\log n)$, the fuzzy evidence network $O(|V||E|k)$, the pipeline $O(s\cdot p)$ and throttle detection $O(r\cdot f)$.
```

## Fuzzy evidence and a Rust core

In June 2025 the pipeline gained a Rust core, bound to Python with pyo3. It has a Bayesian evaluator, fuzzy evidence, an evidence network (1,046 lines), a metacognitive optimiser (1,053 lines), throttle detection, text processing, quality assessment and memory.[^rust] The evidence network is the most elaborate of these. It is a graph $\mathcal G = \langle\mathcal V, \mathcal E, \mathcal F, \mathcal R\rangle$ whose variables carry fuzzy memberships as well as probabilities. Its rules have the form *if* $X_1$ is $A_1$ and $X_2$ is $A_2$ *then* $Y$ is $B$. Each rule fires with strength $\alpha_k = T(\mu_{A_1}(x_1), \mu_{A_2}(x_2))$ under a t-norm $T$. Its conclusion is clipped by implication, $\mu_{B'} = \mathrm{impl}(\alpha_k, \mu_B)$, and the conclusions of all rules are combined and defuzzified, $y^* = \mathrm{defuzz}(\bigcup_k\mu_{B'_k})$. The network's joint distribution factorises as in a Bayesian network, $P(\mathcal X) = \prod_v P(X_v\mid\mathrm{Pa}(X_v))$. Evidence is propagated with the memberships folded in:

$$
P(X_v\mid\mathcal E) = \alpha\sum P(\mathcal E\mid X_v)\,P(X_v\mid\mathrm{Pa}(X_v))\prod_u \mu_u(x_u).
$$

The point is graded truth. "The athlete's stride frequency is high" is neither true nor false of 4.5 steps per second. A fuzzy membership lets the network reason with it anyway. The Rust documentation reports speed-ups over Python of 15× for Bayesian evaluation (45 to 3 ms), 6× for throttle detection, 8× for text similarity, 6.25× for quality assessment and 15× for memory operations. The current README declines to reproduce those figures "without a benchmark to cite".

## Turbulance: a conversation as a protocol

From late June to mid-July 2025 the pipeline gained a language of its own, Turbulance, with a parser, compiler and orchestrator in both Python and Rust.[^turb] Its purpose is to turn a research conversation into an executable protocol. A hypothesis is stated as a `proposition`, data and experts as `sources`, the conditions of the analysis under `within` and `given`, and each pipeline stage is called by name. The documentation's sprint example reads:

```text
proposition SprintOptimization:
    motion Hypothesis("Force plate analysis reveals 400m pacing inefficiencies")

    sources:
        local("athlete_data/force_measurements.csv")
        domain_expert("sprint_biomechanics")

    within experiment:
        given sample_size > 20:
            item raw_data = load_dataset()
            item biomechanical_analysis = pipeline_stage("domain_knowledge", {
                expert_models: ["sprint_expert", "biomechanics_expert"],
                focus: "force_production_efficiency",
                analysis_depth: "advanced_kinematic_analysis"
            })
            item optimization_strategy = pipeline_stage("reasoning_optimization", {
                objective: "minimize_energy_cost_maximize_power",
                constraints: biomechanical_analysis.limitations,
                optimization_method: "multi_objective"
            })
            …   (solution_generation and response_scoring stages, configured the same way)
            ensure statistical_significance(quality_assessment.results) < 0.05
            ensure biological_plausibility(performance_predictions) > 0.8
```

A protocol written by hand compiles into three further files. They are a network graph of the analysis (`.fs`), a file of resource dependencies (`.ghd`) and a decision memory recording which models were chosen and which thresholds applied (`.hre`). The `ensure` clauses are where Turbulance meets the process monitor. A protocol states its own acceptance criteria, and the monitor holds the pipeline to them. The example is again the 400 m.

## The question, end to end

Followed through, the 9.58 question takes this course. Stage 0 turns it into four sub-queries with domains, completion criteria and a dependency of the tailwind simulation on the stride calculation. The glycolytic cycle gives them 16, 33, 41 and 10 units of a budget of 100. Stage 1 reformulates each query and watches the replies. A terse, numberless answer to the stride calculation that drops the question's own words is flagged, and the query is partitioned. Stage 2 consults the primary and secondary sprint experts. Where their statements about, say, the phosphocreatine system agree closely, the two are merged and their confidence is raised by 0.1. Stage 3 hands the stride problem to a solver under the speed constraint. Stage 4 drafts candidate answers at three temperatures. Stage 5 scores them: a candidate that covers three of the four sub-queries starts from a prior of 0.825. Stage 6 keeps a diverse, high-quality subset, with the best candidate holding at least 40% of the weight. Stage 7 prunes what is dominated. The monitor sends any stage below its bar back, within the limits of the time budget.

At no point does the pipeline say how true the answer is. It says how complete, consistent, confident and verified it is, each against a threshold. That difference became the subject of the theory the repository turned into.

## 2026: retrieval as individuation

After July 2025, `four-sided-triangle` was untouched for fourteen months. On 15 September 2026 it received a manuscript of 1,795 lines with ten validation experiments. Its title is *Federated Retrieval-Augmentation: Search as Individuation, Answers as Societies of Agents, and Why a True Answer Can Be a Useless One*.[^fra] Its first sentence states the problem the 2025 pipeline had circled. It reads: "A retrieval-augmented system that returns a passage whose tokens match the query, drawn from a source that is true, can still be useless to the person who asked."

The paper models a corpus, a knowledge base and a querying agent alike as a *contact graph*. Each is a finite weighted graph with a distinguished vertex, the *medium*, which stands for everything not yet individuated. To isolate a claim $v$ from the medium costs a cut. The claim's separation cost is the cheapest one:

$$
\sigma(v) = \min_{S \ni v,\ \text{med}\notin S} w(\partial S).
$$

The single hypothesis is that the medium is never exhausted: an expanding retrieval process has no last stage. From it the paper derives a positive *resolution floor* $\beta$ under every edge and every claim, $\sigma(v) \ge \beta$. In its words: "no retrieval returns a point, only a bounded region". Content and meaning then come apart. *Content* is a passage's literal tokens. *Meaning* is the passage's individuating cut against a particular querying agent's own graph. The same passage registers a different, equally correct cell in different agents. A single global relevance score is therefore "asking a question that has no receiver-independent answer". The validation constructs the "true but useless" case explicitly. A general textbook statement wins on content similarity, 10 against 2. The specific explanation the researcher needed wins in the researcher's own graph, 13.5 against 1.5.

Seen from here, the 2025 throttle detector was an early, local form of the same insight. It measured information density against an expectation built from the question. A reply that drops the question's own words is flagged, however true its sentences. The 2026 theory makes the expectation belong to the person asking.

## Why three sources and not two

The paper's section on catalysis is where the sprint pipeline's fusion rule is overturned. A *catalyst* toward a target $x^\star$ is an operation that moves a state $x$ closer to it, such as a retrieval, a model's inference or a lookup. Its *power* is the fraction of the remaining above-floor gap it closes:

$$
\pi(\gamma, x, x^\star) = \frac{a(x,x^\star) - a(\gamma(x), x^\star)}{a(x, x^\star) - \beta/\Omega} \in [0,1].
$$

Applied in sequence, catalysts compose multiplicatively. Each leaves a fraction $1-\pi_i$ of the gap, so after $n$ of them

$$
\pi(\gamma_1\cdots\gamma_n) = 1 - \prod_{i=1}^n (1-\pi_i).
$$

The corollary is "diversify sources, do not repeat them". One source repeated $n$ times gives $1-(1-\pi)^n$, which rises but never reaches 1. The paper names the channels that diversify: "a full-text index, a structured record store, a domain-adapted model's own inference". The last of these is what the sprint expert of 2025 was. The validation checks the law on 400 random chains, with a largest difference of exactly zero between prediction and simulation. It also compares four different sources of mean power 0.35 (0.5, 0.35, 0.3, 0.25) with one source of power 0.35 used four times: 0.829 against 0.821.

```chart
{"caption": "The multiplicative law of catalytic power: one source repeated (four powers), four different sources, and the validation's random chains with their simulated composite. Click a series to isolate it. A repeated source climbs towards 1 and never arrives; in the right panel every experimental chain sits exactly on the diagonal, prediction equal to simulation.",
 "spec": {"version": "spectacular/v0", "data": {"url": "10-catalysis.csv"},
  "fields": {"n_sources": {"type": "quantitative", "title": "sources applied in sequence"},
             "composite": {"type": "quantitative", "title": "composite power (predicted)"},
             "simulated": {"type": "quantitative", "title": "composite power (simulated)"},
             "series": {"type": "nominal", "title": "series"},
             "kind": {"type": "nominal", "title": "formula or experiment"}},
  "layout": {"columns": 2},
  "views": [
   {"id": "law", "type": "scatter", "title": "Composite power against sources", "x": "n_sources", "y": "composite", "color": "series"},
   {"id": "check", "type": "scatter", "title": "Prediction against simulation", "x": "composite", "y": "simulated", "color": "series"},
   {"id": "series", "type": "bars", "title": "Series", "field": "series"},
   {"id": "kind", "type": "bars", "title": "Kind", "field": "kind"}]}}
```

Power is about how far a claim moves. Coherence is about whether the support survives the loss of a member. Say that one catalyst supports another when its result reinforces the other's shift towards the target to degree at least $\theta$. The theorem "Linear chains and pairs fail; a triangle grounds" makes three claims. An acyclic chain collapses when its unsupported source is removed. A pair that justifies only itself fails the majority condition $\theta > \tfrac12$, since removing either member leaves one voter unsupported. Three catalysts that support one another, a strongly connected triangle, survive the removal of any one member. The validation checks the four smallest cases at $\theta = 0.5$ with votes of 0.75. One source is never grounded. A pair is grounded but not robust. A triangle and a 4-cycle are both robust to any single removal.

The 2025 fusion rule raised confidence when the primary and secondary sprint experts agreed. In the 2026 terms that is a 2-cycle: two sources vouching for each other, with no third to break a tie. The TypeScript SDK built on the paper encodes the lesson directly. A claim's status is `single-sourced`, `two-sourced` or `grounded`, and grounding needs three.[^sdk] *Accountable Compilation*, in the sister repository, reaches the same number for federations of domain models in its Minimum Loop Theorem: at least three mutually checking models.

## A price instead of a budget

The 2025 allocator shared a budget in proportion to expected return. The 2026 paper treats the same problem as an agent dividing finite attention among *scenes*, sources of gain that compete for it. Each scene has a gain profile $\gamma_i(a)$, the purpose gain from attention $a$, and the agent maximises $\sum_i\gamma_i(a_i)$ subject to $\sum_i a_i \le A$. The paper takes as an axiom, stated as an assumption about the environment, that the profiles are concave. Concavity means that the first unit of attention to a scene is worth at least as much as any later unit. Under it, the Karush–Kuhn–Tucker conditions give a single price $\lambda$:

$$
\gamma_i'(a_i^\star) = \lambda \ \text{ if } a_i^\star > 0, \qquad \gamma_i'(0) \le \lambda \ \text{ if } a_i^\star = 0 .
$$

Every attended scene pays the same marginal return, and a scene whose *first* unit returns less than the price is dropped. Such an allocation is water-filling, the rule by which power is poured across channels in communication theory.

The two rules can be set side by side on the Berlin sub-queries. The 2025 code supplies an expected gain $g_i$ and an expected cost $r_i$, but no curve. Give each sub-query the saturating profile the 2026 validation itself uses:

$$
\gamma_i(a) = g_i\left(1 - e^{-a/r_i}\right).
$$

This choice is illustrative. Under it, the marginal return of the first unit is $\gamma_i'(0) = g_i/r_i = \rho_i$, the 2025 return on investment exactly. Water-filling then has a closed form, $a_i^\star = r_i\ln(\rho_i/\lambda)$ for every sub-query with $\rho_i > \lambda$. At a budget of 100 the price is $\lambda = 0.207$. Water-filling gives the stride calculation 39.6, the energy systems 20.5, the reaction times 17.8 and the tailwind 22.2. The 2025 shares were 16.0, 32.9, 40.8 and 10.3, almost the reverse. Under the illustrative curve the comparison of reaction times saturates quickly, because its scale $r$ is small. By the 41st unit the 2025 allocation is buying almost nothing there: a marginal return of 0.008, against 0.46 still available on the stride calculation. The total illustrative gain is 56.8 for water-filling against 49.2 for the proportional rule.

```chart
{"caption": "The 2025 rule against the 2026 rule on the four Berlin sub-queries, for budgets from 20 to 400. The gain curves are illustrative (saturating, with each sub-query's 2025 gain and cost as height and scale), the allocation rules are the repositories'. Click '2026 water-filling' in the method bars: the marginal returns of all funded sub-queries collapse onto one curve, the price. Click the 2025 rule: they fan out, and the cheap comparisons are fed long after they stop paying. The 2025 return survives in 2026 as the order in which sub-queries are first funded.",
 "spec": {"version": "spectacular/v0", "data": {"url": "10-allocation-sweep.csv"},
  "fields": {"budget": {"type": "quantitative", "title": "budget"},
             "allocation": {"type": "quantitative", "title": "allocation"},
             "marginal_gain": {"type": "quantitative", "title": "marginal return at the allocation"},
             "total_gain_illustrative": {"type": "quantitative", "title": "total gain (illustrative curve)"},
             "method": {"type": "nominal", "title": "allocation rule"},
             "subquery": {"type": "nominal", "title": "sub-query"}},
  "layout": {"columns": 2},
  "views": [
   {"id": "alloc", "type": "scatter", "title": "Allocation against budget", "x": "budget", "y": "allocation", "color": "subquery"},
   {"id": "marg", "type": "scatter", "title": "Marginal return against budget", "x": "budget", "y": "marginal_gain", "color": "subquery"},
   {"id": "total", "type": "scatter", "title": "Total gain against budget", "x": "budget", "y": "total_gain_illustrative", "color": "method"},
   {"id": "method", "type": "bars", "title": "Rule", "field": "method"},
   {"id": "sq", "type": "bars", "title": "Sub-query", "field": "subquery", "span": 2}]}}
```

The 2025 return does not disappear in the 2026 rule; it changes role. As the budget grows from zero, water-filling funds the sub-queries in order of $\rho$: the reaction times first, the tailwind last. At a budget of 50 the tailwind receives 0.15 units, because its first unit barely clears the price. What the return no longer decides is the *share* a sub-query ends with. That is set by how quickly its gain saturates.

The paper is careful about where the rule fails. A source that rewards sustained, concentrated attention, with a sigmoid-shaped gain, breaks concavity. The optimum then concentrates the whole budget on one scene. The validation constructs that case: an equal split earns 0.110, the concentrated optimum 4.76. In 30 random concave cases, bisection on the price matches an independent grid search to within $9.4\times10^{-5}$ in allocation.

## A society of agents

The 2026 paper ends by replacing the pipeline itself. Each stage becomes a *bounded agent*, with three things of its own. It has a conserved identity, a min-cut "character invariant". It has a purpose, the attractor of a strongly convex drive. And it has a finite attention budget, divided across its sources by water-filling. The society of agents is itself agent-shaped, and synchronising its members is "water-filling one level up". Its history is append-only. A further theorem shows that a count of committed acts can only rise, and that an answer cached at an earlier count is stale once the graph has grown. Hence nothing is cached across sessions: an answer is always recomputed by search, never fetched. Search ends by *closure*, not by a confidence threshold. It stops when the reachable classes of answer are exhausted. The outcome is then reported as convergent, as contested, or as an honest decline.

The eight stages of 2025 survive in this picture, recast. Query processing, reformulation, expert consultation, reasoning, generation, scoring, diversification and verification are no longer steps on a conveyor. They are agents in a society, each spending its own attention. The pipeline's process monitor, which sent a stage back when a score fell short, becomes the society's synchronisation.

The theory was built. The repository now holds a TypeScript SDK of fifteen modules: graph, receiver, catalysis, closure, federation, water-filling, route audit, society and others. It also holds a pairing server with a downloadable Rust worker, released as "four corners", and an explainer site, `equilateral`, with eleven interactive charts. The validation suite ran its ten experiments on 13 September 2026 in about three seconds, and all passed. The README rewritten on 21 November 2026 opens with the claim the whole history leads to. The system is "a retrieval-augmented generation system built around a specific claim: a passage that matches a query's tokens is not necessarily an answer to the question the query was asked from." The word "sprint" does not appear in it.

## What the race left in the method

Both tools of this part began with a sprint question and ended as theories about any domain, and both inverted their own first rules. `purpose` went from an easy-to-hard curriculum to training at the hardest regime, the race itself. `four-sided-triangle` replaced budgets shared by return with water-filling at one price, and agreement between two experts with grounding by three.

The sprint origin shows in the details. The questions the 2025 pipeline was built to answer were athletes' questions. The phrase "a domain-adapted model's own inference", listed in 2026 as one of the independent channels a grounded claim needs, describes the sprint expert of June 2025. And the theory's central example of failure, a true answer that is useless to the person who asked, was what the programme kept receiving whenever it asked a general model about 9.58 seconds.

[^readme]: First README of `four-sided-triangle`, commit `1ef9428` (30 April 2025). Current version: [README.md](https://github.com/fullscreen-triangle/four-sided-triangle/blob/HEAD/README.md).
[^system]: [docs/system.tex](https://github.com/fullscreen-triangle/four-sided-triangle/blob/HEAD/docs/system.tex), *Hyperdimensional Metacognitive Network*, section "The Journey from Simple Application to Complex System", and its case study of the 400 m. The phi-3 persona is in [app/core/model.py](https://github.com/fullscreen-triangle/four-sided-triangle/blob/HEAD/app/core/model.py).
[^web]: [frontend/README_frontend.md](https://github.com/fullscreen-triangle/four-sided-triangle/blob/HEAD/frontend/README_frontend.md): the composition of transformations, the seven-stage description, the upstream pipelines Sighthound, Pollio and Graffitti, the model specifications and the accuracy and latency claims.
[^mtp]: [app/core/metacognitive.py](https://github.com/fullscreen-triangle/four-sided-triangle/blob/HEAD/app/core/metacognitive.py), Metacognitive Task Partitioning; formal statement in [docs/four-sided-triangle.tex](https://github.com/fullscreen-triangle/four-sided-triangle/blob/HEAD/docs/four-sided-triangle.tex). The four Berlin sub-queries are this chapter's example, not the repository's.
[^gqic]: [app/core/glycolytic_cycle.py](https://github.com/fullscreen-triangle/four-sided-triangle/blob/HEAD/app/core/glycolytic_cycle.py): `_calculate_base_info_gain`, `_get_historical_adjustment`, `_calculate_base_resources`, `_optimize_allocations` (minimum 5, budget 100, threshold 0.3). The table and the figure's grid are computed with these formulas by `scripts/10-allocation.py`.
[^atdb]: [app/core/throttle_detection.py](https://github.com/fullscreen-triangle/four-sided-triangle/blob/HEAD/app/core/throttle_detection.py): patterns, weights, density, expected density and strategies. The figure's grid is computed with these rules by `scripts/10-throttle.py`. Manuscript form in `docs/four-sided-triangle.tex`, section on ATDB.
[^dual]: README commit `d6dcbfb` (12 June 2025), "dual model integration"; [docs/specialised.md](https://github.com/fullscreen-triangle/four-sided-triangle/blob/HEAD/docs/specialised.md) for BioMedLM and the "170-paper sprint corpus"; [scripts/setup_sprint_testing.py](https://github.com/fullscreen-triangle/four-sided-triangle/blob/HEAD/scripts/setup_sprint_testing.py) for the Ollama expert.
[^fusion]: [app/core/stages/stage2_domain_knowledge/knowledge_prioritizer.py](https://github.com/fullscreen-triangle/four-sided-triangle/blob/HEAD/app/core/stages/stage2_domain_knowledge/knowledge_prioritizer.py): priority weights and multi-model fusion.
[^solver]: [app/solver](https://github.com/fullscreen-triangle/four-sided-triangle/blob/HEAD/app/solver/registry.py): registry, dispatcher and adapters for `SciPy`, `PuLP`, `CVXPY`, `OR-Tools` and custom solvers.
[^bayes]: [app/core/stages/stage5_scoring/bayesian_evaluator.py](https://github.com/fullscreen-triangle/four-sided-triangle/blob/HEAD/app/core/stages/stage5_scoring/bayesian_evaluator.py): prior weight 0.3, evidence floor 0.1, smoothing 0.05, information-gain weight 0.5.
[^qd]: [ensemble_diversifier.py](https://github.com/fullscreen-triangle/four-sided-triangle/blob/HEAD/app/core/stages/stage6_comparison/ensemble_diversifier.py) (α = 0.7, greedy and maximal marginal relevance (MMR) selection) and [quality_diversity_optimizer.py](https://github.com/fullscreen-triangle/four-sided-triangle/blob/HEAD/app/core/stages/stage6_comparison/quality_diversity_optimizer.py); Stage 7 in [quality_threshold_verifier.py](https://github.com/fullscreen-triangle/four-sided-triangle/blob/HEAD/app/core/stages/stage7_verification/quality_threshold_verifier.py) and [pareto_optimizer.py](https://github.com/fullscreen-triangle/four-sided-triangle/blob/HEAD/app/core/stages/stage7_verification/pareto_optimizer.py).
[^monitor]: [app/orchestrator/process_monitor.py](https://github.com/fullscreen-triangle/four-sided-triangle/blob/HEAD/app/orchestrator/process_monitor.py): `default_thresholds`, `max_refinements` and the critical-failure rule; [app/orchestrator/metacognitive_orchestrator.py](https://github.com/fullscreen-triangle/four-sided-triangle/blob/HEAD/app/orchestrator/metacognitive_orchestrator.py). Timeouts from the `SpecializedOrchestrator` example of the 2025 README. Tables derived by `scripts/10-pipeline.py`.
[^rust]: [src/evidence_network.rs](https://github.com/fullscreen-triangle/four-sided-triangle/blob/HEAD/src/evidence_network.rs), [src/fuzzy_evidence.rs](https://github.com/fullscreen-triangle/four-sided-triangle/blob/HEAD/src/fuzzy_evidence.rs); speed-up table in [docs/rust-optimization.md](https://github.com/fullscreen-triangle/four-sided-triangle/blob/HEAD/docs/rust-optimization.md).
[^turb]: [docs/turbulance-integration.md](https://github.com/fullscreen-triangle/four-sided-triangle/blob/HEAD/docs/turbulance-integration.md), "Sprint Performance Analysis" (excerpt: the solution-generation and scoring calls and the closing function are omitted, as marked), and [docs/turbulance-quick-reference.md](https://github.com/fullscreen-triangle/four-sided-triangle/blob/HEAD/docs/turbulance-quick-reference.md).
[^fra]: [publications/federated-retrieval-augmentation/federated-retrieval-augmentation.tex](https://github.com/fullscreen-triangle/four-sided-triangle/blob/HEAD/publications/federated-retrieval-augmentation/federated-retrieval-augmentation.tex): the contact graph, the resolution floor, content and meaning, receiver-relativity, the multiplicative law (Theorem 8.6, Corollary 8.7), the triangle (Theorem 8.8), water-filling (Theorem 10.4) and the society of agents. Validation results: [exp04](https://github.com/fullscreen-triangle/four-sided-triangle/blob/HEAD/publications/federated-retrieval-augmentation/validation/results/exp04_multiplicative_law.json), [exp05](https://github.com/fullscreen-triangle/four-sided-triangle/blob/HEAD/publications/federated-retrieval-augmentation/validation/results/exp05_coherence_triangle.json), [exp09](https://github.com/fullscreen-triangle/four-sided-triangle/blob/HEAD/publications/federated-retrieval-augmentation/validation/results/exp09_waterfilling.json). The catalysis figure is derived by `scripts/10-catalysis.py`.
[^sdk]: [sdk-ts/src/catalysis.ts](https://github.com/fullscreen-triangle/four-sided-triangle/blob/HEAD/sdk-ts/src/catalysis.ts), [sdk-ts/src/closure.ts](https://github.com/fullscreen-triangle/four-sided-triangle/blob/HEAD/sdk-ts/src/closure.ts), [sdk-ts/src/waterfill.ts](https://github.com/fullscreen-triangle/four-sided-triangle/blob/HEAD/sdk-ts/src/waterfill.ts).

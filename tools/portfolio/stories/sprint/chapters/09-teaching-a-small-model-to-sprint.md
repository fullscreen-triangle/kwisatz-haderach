+++
title = "Teaching a small model to sprint"
dek = "A folder of sprint papers, a large model as teacher and a small one as student. Over two days at the end of May 2025, ninety-nine documents became eighty-seven questions. A year later the curriculum built from them was turned upside down, with the sprint as the reason."
part = "language"
repos = ["purpose", "four-sided-triangle"]
+++

The literature on the 100 metres is large, scattered and uneven. Biomechanists measure ground contact in milliseconds, physiologists measure phosphocreatine in millimoles, and physicists argue over a tailwind of a few tenths of a metre per second. The International Association of Athletics Federations (IAAF) publishes a biomechanics report after each championship. Coaches publish essays with titles like "You Can't Teach Speed". By the spring of 2025 the programme behind this book had collected much of that literature into a single folder of PDFs. Its next question was whether the folder could be made to answer questions.

Two repositories took up that question. One, `purpose`, set out to *train* a small language model on the sprint papers, so that the knowledge would live in the model's weights rather than in a database beside it. The other, `four-sided-triangle`, set out to *interrogate* such models, routing a question through eight stages that budget, question, score and verify what the models return. This chapter follows the first. The next follows the second.

The record of `purpose` is unusually complete for a project of this kind. Its repository holds the framework's code and its design notes. It also holds the full log of the distillation run of 29 to 31 May 2025, 3,655 lines long. The log names every paper the run read, every call it made to the teacher model and every way those calls failed. The log is the backbone of what follows. It shows a pipeline meeting the limits of the service it depended on, and adapting between attempts. Most of all it shows how far a folder of papers had to be reduced before a small model could learn from it.

```repo
purpose four-sided-triangle
```

## The case for a small model

The first README of `purpose`, committed on 7 May 2025, opens with an argument against the default architecture of the day.[^readme1] In a retrieval-augmented generation (RAG) system, a general-purpose model is connected to a store of documents. At query time, passages are retrieved and pasted into the model's context. The README lists four limitations of that design.

- **Knowledge-representation mismatch.** Databases and documents are organised for human readers and human query patterns, not for a model's comprehension.
- **Context-window limits.** However good the retrieval, only so many passages fit into one prompt.
- **Dependence on retrieval quality.** The answer can be no better than the passages the retriever chose.
- **Per-query overhead.** Every question pays for a search.

The proposed alternative was to train specialised models "that encapsulate domain knowledge in their parameters". A model that has *read* the sprint literature, the argument goes, does not need to look it up. The README gives the idea a quantity, an "information density ratio":

$$
\eta = \frac{\text{domain knowledge captured}}{\text{parameter count}} \propto \frac{1}{\text{perplexity on domain text}}
$$

Perplexity is the exponential of the average negative log-likelihood a model assigns to text: a model that is rarely surprised by sprint papers has low perplexity on them. The README states that domain models "typically achieve 2-5x higher $\eta$" than general models with retrieval. It also reports an internal benchmark: domain accuracy rising from 76.3% to 91.7% and factual consistency from 82.1% to 94.2%. Latency falls from 780 ms to 320 ms in the same benchmark. The same table appears on the project's documentation site.[^index] The repository holds no evaluation script and no result file behind these numbers, so they stand as the document's claims.

The practical ambition was stated plainly. The distilled sprint model should be "small enough to run in a browser or mobile app", should hold "domain-specific knowledge distilled from large LLMs", and should answer "questions about sprint running, biomechanics, training, etc." A coach on a training ground, without a network connection, would carry the literature in a phone.

```aside The objective, as the first README writes it
Domain adaptation minimises the negative log-likelihood of domain text $D_d$ under the model's parameters $\theta_d$:

$$
L(\theta_d) = \mathbb{E}_{x\sim D_d}\left[-\log P(x\mid\theta_d)\right]
$$

starting from pretrained weights $\theta_0$, with the gradient step $\theta_d = \theta_0 - \alpha\nabla_{\theta_0}L(\theta_0)$. Under low-rank adaptation (LoRA) the weights stay frozen and only a low-rank update is learned: $\theta_d = \theta_0 + \Delta\theta_{\text{LoRA}}$ with $\Delta W = BA$, $B\in\mathbb{R}^{d\times r}$, $A\in\mathbb{R}^{r\times k}$ and $r \ll \min(d,k)$.

The learning rate follows a cosine decay after warm-up, written in the README as

$$
\eta_t = \eta_{\min} + \tfrac12(\eta_{\max}-\eta_{\min})\left(1+\cos\frac{t-t_{\text{warmup}}}{t_{\max}}\pi\right)
$$

The default configuration (`main/configs/default.yaml`): batch size 4, learning rate $5\times10^{-5}$, 3 epochs, 100 warm-up steps. LoRA is off by default; when on, rank $r = 8$ and scaling $\alpha = 16$. Generation: maximum length 512, temperature 0.7, top-p 0.9, top-k 50, repetition penalty 1.1. The sprint trainer's default student is `gpt2` (`DEFAULT_BASE_MODEL` in `main/examples/sprint/train_sprint_llm.py`).
```

The README also wrote down what the model should *know*, as a small theory of the sprint in three parts. The first is a pair of biomechanical identities: stride length × stride frequency = velocity, and force × velocity = power. The second is a decomposition of the race into phases: reaction, block clearance, acceleration from 0 to 30 m, maximum velocity from 30 to 60 m, and deceleration from 60 to 100 m. The third is an athlete profile of anthropometrics, performance metrics and technical parameters. None of this is new to sprint science. Its role was different: it was the skeleton the distilled knowledge was meant to hang on. Even the first identity frames the target race. At 9.58 s for 100 m, the mean speed is 10.44 m/s. A model asked to "calculate the stride length and stride frequency needed to run 100 m in 9.58 s" has to know that only the product is fixed. It also has to know that the split between the two factors is the question.

## Two repositories, one programme

The two tools were built side by side, and their commit histories interleave. `four-sided-triangle` was first committed on 30 April 2025, a week before `purpose`. Both were most active in the late spring and early summer of 2025, then fell quiet. Both came back in 2026 as something else.

```chart
{"caption": "Every commit to the two repositories, from April 2025 to November 2026, coloured by the phase of the work it belongs to. Brush the histogram over May and June 2025 to see the sprint months of the two tools interleave; click a phase to isolate it. The long gap is the year in which neither tool was touched; both came back in 2026 as general theories.",
 "spec": {"version": "spectacular/v0", "data": {"url": "09-commits.csv"},
  "fields": {"year": {"type": "quantitative", "title": "date (decimal year)"},
             "repository": {"type": "nominal", "title": "repository"},
             "phase": {"type": "nominal", "title": "phase of the work"},
             "commit_no": {"type": "quantitative", "title": "commit number in its repository"}},
  "layout": {"columns": 2},
  "views": [
   {"id": "when", "type": "strip", "title": "Commits by repository", "x": "year", "y": "repository", "color": "phase", "span": 2},
   {"id": "hist", "type": "histogram", "title": "Commits over time", "field": "year", "bins": 120},
   {"id": "phase", "type": "bars", "title": "Phase", "field": "phase"}]}}
```

A third date lies before either repository. In `four-sided-triangle`, the code that loads the sprint models names a directory `sprint-llm-distilled-20250324-040451`.[^model] The suffix reads as a timestamp: 24 March 2025, 04:04:51. A distilled sprint model therefore existed five weeks before the first commit of either tool. The repositories do not say how it was made. The framework described in this chapter is the second, documented attempt at a model the programme had already tried to build.

## What the folder held

How many papers did the sprint model learn from? The documents give five different answers. It is worth setting them side by side, because the differences are themselves part of the record.

| Count | Where it is written | Date | What kind of statement |
|---|---|---|---|
| 250 | `purpose` design note and first README: a box labelled "Domain Papers (250 papers)" | 7 May 2025 | label in a design diagram |
| 170 | `four-sided-triangle` web README and model notes: "170 academic papers from peer-reviewed journals on sprint running" | 30 Apr 2025 | prose about what `purpose` "has processed" |
| 100+ | the system prompt of the Ollama sprint expert: "trained on 100+ academic publications" | 6 Jun 2025 | a model persona |
| 100 found, 99 extracted | `distributed_processing.log` | 29–31 May 2025 | machine log of the run |
| 7 | `purpose/docs/results.md`: "7 papers → 87 QA pairs" | 31 May 2025 | results page |
| 17,342 | `four-sided-triangle` web README: training corpus of a "Scientific Sprint Model" | 30 Apr 2025 | specification without files behind it |

Only one of these numbers was written by a machine. The extraction function caps its input at `max_papers = 100` and truncates the file list *before* it logs the count.[^cap] So the log's "Found 100 PDF files" means the folder held at least a hundred. Of those hundred, 99 yielded knowledge; one, a scientific report on the second World Championships, gave no extractable text. Read together, the documents agree on a modest statement. The folder held somewhere between 170 and 250 sprint papers, depending on the document. The one run that is evidenced read the first hundred and learned from 99. The 250 in the design note was a round figure for a plan, and the 170 was the count quoted a week earlier.

The folder itself was never committed, so no bibliography exists. The log is the only list. Every extraction line names its file, and file names are a weak but honest guide to content. Some are DOI-style names that identify a journal (`s40279-…` is Sports Medicine; `12970_…` is the Journal of the International Society of Sports Nutrition). Others are truncated titles. A few are arXiv identifiers from 1997 and 2000. By those numbers they match the physics preprints on wind and altitude effects in sprinting, though the identification rests on the numbers alone. Five documents concern Bolt and Berlin directly. They are the IAAF biomechanics reports of the 2009 World Championships for the men's sprints and hurdles, an evaluation of Bolt's run, and a preprint addendum on Bolt. A paper on the effect of mass gain, tailwind and age on his performances from Beijing 2008 to Rio 2016 completes them. A kinematic analysis of the three best 100 m performances sits among the biomechanics papers. Two of the 99 extracted files were personal documents, not literature. They are withheld here and in the figures.

```chart
{"caption": "The 98 distinct files of the folder, classified from their file names alone (a guess, not a reading). Click a topic to see where its papers were published, where the venue can be inferred; brush the histogram of extraction time to find the long documents, among them the 2009 Berlin sprint report and a review in Sports Medicine, each at two and a half to three times the median of 17 seconds. Two personal documents are merged into one withheld row.",
 "spec": {"version": "spectacular/v0", "data": {"url": "09-papers.csv"},
  "fields": {"topic": {"type": "nominal", "title": "topic (from the file name)"},
             "venue": {"type": "nominal", "title": "venue (from the file name)"},
             "mean_seconds": {"type": "quantitative", "title": "mean seconds to extract (runs 5 to 8)"}},
  "layout": {"columns": 2},
  "views": [
   {"id": "topic", "type": "bars", "title": "What the folder was about", "field": "topic"},
   {"id": "secs", "type": "histogram", "title": "Time the teacher spent on each paper", "field": "mean_seconds", "bins": 40},
   {"id": "venue", "type": "matrix", "title": "Topic against venue", "x": "topic", "y": "venue", "span": 2}]}}
```

The shape of the folder says something about the programme's question at that time. Biomechanics and kinematics form the largest identifiable group, with eighteen files. Physiology, nutrition and anthropometry follow with fifteen; strength, power and training with fourteen. Championship race analysis is a small group of seven, and it is not centred on the 100 m. It includes 400 m pacing, 400 m hurdles pacing, the 200 m, the men's 60 m of the 2018 indoor championships and, oddly, the men's 5000 m of 2017. Twenty-nine files carry DOI-style names that hide their subject. The folder is a sprinter's library more than a 100 m library. That fits a detail of the companion tool: its sprint persona was "a domain expert in sprint running, specifically focusing on the 400m sprint". The next chapter takes that up.

## A pipeline built for two weaknesses

The design note behind the distillation, `main/knowledge/knowledge.md`, is written as a reply to the author. It begins "The process you described follows a typical distillation pattern" and names "two key weaknesses you've correctly identified".[^design] The standard recipe takes domain papers, has a large model generate question-and-answer (QA) pairs, and fine-tunes a small model on the pairs. That recipe has a **query-quality problem**: the generated questions "may not effectively target the most important domain knowledge", favour the superficial and miss specialised terms. It also has a **knowledge-coverage problem**: without processing the source deeply, nothing ensures the questions "actually cover the knowledge in the papers".

Both weaknesses have the same root. A teacher model asked for questions about a folder of PDFs answers from its own priors as much as from the folder. The note's remedy is to put structure between the papers and the questions: extract each paper into a fixed schema, merge the extractions into a map of the field, and generate questions *from the map*. Questions are then steered towards the concepts the papers actually contain, and coverage can be checked against the map. The module that implements this, `enhanced_distillation.py`, is 1,392 lines long and was the one actually run.[^ed] It has six steps.

### Step 1: structured extraction

Each PDF is read with PyPDF2 and cut into slices of 12,000 characters. Each slice goes to the teacher, `gpt-4-turbo` by default, at temperature 0.2. The low temperature matters: extraction should be repeatable, not creative. The prompt demands a JSON object with a fixed schema.

```aside The extraction schema
Each slice of a paper is returned as JSON with these fields (`extract_knowledge` in `main/trainer/enhanced_distillation.py`):

- `title`, `authors`
- `key_concepts`: list of `{concept, definition, importance}`
- `methodologies`: list of `{name, description, key_steps}`
- `findings`: list of `{finding, implications, confidence}`
- `theoretical_models`: list of `{name, description, equations}`
- `relationships`: list of `{concept_a, relationship, concept_b}`

Temperature 0.2, at most 4,000 completion tokens per call in the committed code. A slice whose reply contains no parsable JSON is logged ("Could not find JSON in response") and skipped; the rest of the paper is kept.
```

The schema is a small ontology of a scientific paper: concepts with definitions, methods with steps, findings with confidence, models with equations, and typed relations between concepts. It is the step that turns prose into data.

### Step 2: a map of the field

All extractions are merged into one knowledge graph: `concepts`; `relationships`, typed as *includes*, *influences*, *contradicts* or *extends*, each with a strength of Strong, Medium or Weak; `frameworks`; `models` with their equations; and `findings`. The prompt asks the teacher to merge duplicates and to note contradictions. Merging is the step where the field is supposed to become more than the sum of its papers. Two studies of stride frequency that disagree should appear as one concept with a *contradicts* edge, not as two unrelated summaries.

Ninety-nine papers of extractions do not fit into one prompt. The code estimates the size of the merged input as its character count divided by four, a rough rule of thumb for English text. Above 100,000 estimated tokens, it splits the extractions into chunks of ten papers. Each chunk is mapped separately, and the partial maps are merged by a further call to the teacher.

### Step 3: questions steered by the map

Questions are generated in batches of at most twenty. Each batch prompt carries the whole map and is steered towards one concept, one framework and one model, chosen at random from the map. The prompt asks for questions that "test understanding of core concepts", "explore relationships", "apply theoretical models to new situations", "analyze methodological approaches" and "evaluate findings". It insists that each question "should be complex and require deep understanding, not just fact recall". Every pair is labelled with a `difficulty` of Basic, Intermediate or Advanced. It also gets a `question_type`: Understanding, Application, Analysis, Evaluation or Creation. Those five types match the levels of Bloom's taxonomy, though the file does not name it. The teacher's temperature rises to 0.7 for this step, so that questions vary.

### Step 4: answers rewritten against the whole map

Each answer is then rewritten in batches of ten at temperature 0.3, with the whole map in context. The rewrite adds terminology, equations, links to frameworks, examples and limitations. The idea is that the student should learn not a fact but a fact *in its place*. An example is the reaction-time model together with the start information system (SIS) that measures it and the false-start rule that depends on it.

### Step 5: a curriculum in thirds

The pairs are ordered into a curriculum. If the teacher labelled difficulty, the pairs are sorted Basic, Intermediate, Advanced and cut into three equal slices. If not, a fallback rule estimates difficulty from the answer alone:

$$
d = \min\left(3,\ 1+\left\lfloor \frac{|a|}{1000} \right\rfloor\right) + \min\left(2,\ \left\lfloor \frac{e}{2} \right\rfloor\right)
$$

Here $|a|$ is the answer's length in characters and $e$ the number of equals signs and backslashes in it, a proxy for equations. A score of 2 or less is Basic, exactly 3 is Intermediate, and anything higher is Advanced.

```chart
{"caption": "The fallback difficulty rule of the 2025 curriculum, computed over a grid of answer lengths and equation marks (illustrative: no answers are plotted, only the rule). Click a tier to see the region of answers it claims. Length alone never makes an answer Advanced; equations alone never lift a short answer above Intermediate. Note also that the curriculum is cut into thirds after sorting, so in the logged run the tiers were 29, 29 and 29 whatever the labels.",
 "spec": {"version": "spectacular/v0", "data": {"url": "09-curriculum-rule.csv"},
  "fields": {"answer_chars": {"type": "quantitative", "title": "answer length (characters)"},
             "equation_marks": {"type": "quantitative", "title": "count of = and \\ in the answer"},
             "score": {"type": "nominal", "title": "difficulty score d", "domain": ["1", "2", "3", "4", "5"]},
             "tier": {"type": "nominal", "title": "tier", "domain": ["Basic", "Intermediate", "Advanced"], "palette": ["#7fb685", "#e0b04a", "#c8553d"]}},
  "layout": {"columns": 2},
  "views": [
   {"id": "rule", "type": "scatter", "title": "Answer length against equation marks", "x": "answer_chars", "y": "equation_marks", "color": "tier", "span": 2, "height": 300},
   {"id": "tier", "type": "bars", "title": "Tier", "field": "tier"},
   {"id": "score", "type": "bars", "title": "Score d", "field": "score"}]}}
```

The curriculum embodies the oldest idea in pedagogy: easy things first. The README describes the student's training as curriculum learning "starting with basic factual knowledge", with "knowledge consistency training" and "contrastive learning" on top. It is worth holding on to that ordering. A year later the same repository would prove a theorem against it.

### Step 6: the student

The driver function ends by loading the curriculum and returning the path `models_dir/<student>-enhanced`. Its own comment says that training the student "would be defined in the main enhanced_training.py file".[^driver] Training is a separate step, carried out by the sprint scripts `enhanced_training.py` and `train_sprint_llm.py`, with `gpt2` as the default student. The log of May 2025 records the distillation up to the curriculum and the returned path. It does not record the fine-tuning itself.

## Thirty-eight hours in the log

The log covers 29 to 31 May 2025 and records eight starts of the pipeline, each beginning with the line "Starting distillation pipeline with model: gpt2".[^log] It is a record of a pipeline meeting the limits of the service it called, and of the code being changed between attempts.

The first four starts, on the afternoon of 29 May, ended within a second of beginning. The first found no API key in the environment. The next three failed on a version mismatch: the OpenAI client passed a `proxies` argument that the installed HTTP library no longer accepted. Each start still logged "Found 100 PDF files" before failing. By the fifth start the client problem had been resolved, and the log shows the API clients initialising for the first time.

The fifth start, at 17:57, is the first real run. It read the folder in 57 minutes, one paper every 25 to 35 seconds on average, and extracted knowledge from 99 of the 100. Then it tried to build the map in a single call. The teacher refused: "This model's maximum context length is 128000 tokens. However, your messages resulted in 379261 tokens." Three retries, the same answer, and the run stopped.

By the sixth start, at 23:18 the same evening, the chunking rule described above was in place. Extraction ran again; at 23:42 the service answered 24 calls with HTTP 429, "You exceeded your current quota", and the client's retries carried the run through. Then the map was attempted in ten chunks of ten papers. Every chunk failed in the same way: the code asked for 8,000 completion tokens, and the model supports at most 4,096. No partial map was made. The seventh start, at 00:36 on 30 May, repeated the extraction and failed on the same limit.

The eighth start came on 31 May at 04:37, with the completion limit lowered to 4,000, the value in the committed code. It extracted the 99 papers in 40 minutes. It estimated the merged knowledge at 456,170 tokens, about 1.8 million characters of JSON. That amounts to roughly 18,000 characters of structured extraction per paper. Ten chunk calls followed. Seven came back with JSON the parser rejected: "Expecting ',' delimiter", each at around line 410 of the reply, about 19,000 characters in. The likeliest reading is that the replies were cut off at the completion limit in the middle of an object. Chunks 5, 7 and 10 parsed. The final call, merging the three partial maps, also failed to parse. The code then fell back to concatenating the three maps' lists. The knowledge map the questions were drawn from was built from 29 of the 99 papers.

Question generation asked for 200 pairs in ten batches and received 87. The answers were enhanced in nine batches over 23 minutes. The curriculum was written with 29 pairs in each third. At 06:07:47 the log's last line reads: "Distillation completed successfully. Model saved to: models/domain_llm/gpt2-enhanced."

```chart
{"caption": "Every paper extraction of the four runs that got that far. Each dot is one paper finishing; its height is its place in the queue, so a steep run is a fast one. Click a run to isolate it; brush the histogram of gaps to find the slow papers (long documents, and around minute 25 of run 6 the stall when the service answered with its quota error); click a topic to see where those papers sat in every run. The queue order is the same each time.",
 "spec": {"version": "spectacular/v0", "data": {"url": "09-extraction.csv"},
  "fields": {"minutes_into_run": {"type": "quantitative", "title": "minutes since the run started"},
             "order": {"type": "quantitative", "title": "paper's place in the queue"},
             "seconds_for_paper": {"type": "quantitative", "title": "seconds since the previous paper finished"},
             "run": {"type": "nominal", "title": "run", "domain": ["run 5", "run 6", "run 7", "run 8"]},
             "topic": {"type": "nominal", "title": "topic (from the file name)"}},
  "layout": {"columns": 2},
  "views": [
   {"id": "queue", "type": "scatter", "title": "Ninety-nine papers, four times", "x": "minutes_into_run", "y": "order", "color": "run", "span": 2},
   {"id": "gap", "type": "histogram", "title": "Time per paper", "field": "seconds_for_paper", "bins": 80},
   {"id": "run", "type": "bars", "title": "Run", "field": "run"},
   {"id": "topic", "type": "bars", "title": "Topic", "field": "topic", "span": 2}]}}
```

The log also records every HTTP request the pipeline made to the teacher: 2,770 in all. Of these, 2,668 succeeded, 63 were refused as bad requests (HTTP 400), 38 hit the rate or quota limit (HTTP 429) and one met a server error (HTTP 500). The extraction phase of each successful run made exactly 640 successful calls. With one call per 12,000-character slice, the 99 papers amounted to 640 slices: at most 7.7 million characters of text, or some 78,000 characters per paper on average. The final run then needed only 108 calls for everything else: 11 for the map, 10 for the questions and 87 for the answers, one per pair.

```chart
{"caption": "All 2,770 calls the pipeline made to the teacher model, on the log's clock. Click the 400 bar to see the failed attempts at the knowledge map in runs 5, 6 and 7 (a request too large for the context, then a request for too many tokens); click 429 for the quota stalls; brush the histogram to isolate one night. Only run 8 reaches the question and answer phases.",
 "spec": {"version": "spectacular/v0", "data": {"url": "09-http-calls.csv"},
  "fields": {"hour": {"type": "quantitative", "title": "hours after midnight, 29 May 2025 (log clock)"},
             "minutes_into_run": {"type": "quantitative", "title": "minutes since the run started"},
             "status": {"type": "nominal", "title": "HTTP status", "domain": ["200", "400", "429", "500"], "palette": ["#6c8ebf", "#c8553d", "#e0b04a", "#7b4f9d"]},
             "phase": {"type": "nominal", "title": "pipeline phase", "domain": ["1 extraction", "2 knowledge map", "3 question generation", "4 answer enhancement"]},
             "run": {"type": "nominal", "title": "run", "domain": ["run 5", "run 6", "run 7", "run 8"]}},
  "layout": {"columns": 2},
  "views": [
   {"id": "time", "type": "histogram", "title": "Calls over the forty hours", "field": "hour", "bins": 300, "span": 2},
   {"id": "phase", "type": "strip", "title": "Calls within each run, by phase", "x": "minutes_into_run", "y": "phase", "color": "status", "span": 2},
   {"id": "status", "type": "bars", "title": "Status", "field": "status"},
   {"id": "run", "type": "bars", "title": "Run", "field": "run"}]}}
```

## The funnel

Put the log's counts end to end and the run becomes a funnel. One hundred PDFs went in. Ninety-nine were extracted into roughly 1.8 million characters of structured JSON. Twenty-nine papers' worth of that JSON reached the knowledge map. Two hundred questions were requested from the map and 87 came back, enhanced and cut into three tiers of 29.

```chart
{"caption": "The run of 31 May 2025 as a funnel. The left half counts papers, the right half question slots; they meet at the knowledge map, from which every question was drawn. Click a flow to follow it; click a node on either side. Seventy of the 99 extracted papers did not reach the map, because seven of its ten chunks came back as malformed JSON.",
 "spec": {"version": "spectacular/v0", "data": {"url": "09-funnel.csv"},
  "fields": {"source": {"type": "nominal"}, "target": {"type": "nominal"}, "unit": {"type": "nominal", "title": "what a row counts"}},
  "layout": {"columns": 3},
  "views": [
   {"id": "flow", "type": "sankey", "title": "From papers to a curriculum", "source": "source", "target": "target", "span": 2, "height": 420},
   {"id": "unit", "type": "bars", "title": "Unit", "field": "unit"}]}}
```

The results page committed the same day describes the run differently.[^results] It gives a "Processing Time" of 2 minutes 2 seconds, a "Success Rate" of 100% and "7 papers → 87 QA pairs". The log shows a final run of 90 minutes, preceded by seven failed or partial starts, with 99 papers extracted and 29 represented in the map. The page's description of the content is more specific. The map held 13 concepts and 3 frameworks. Among the concepts were reaction times and sprint starts, start information systems, high-speed video analysis, segment-time analysis, sex differences, asymmetry, sensory stimulus processing, linear and asymptotic progression models, world-record progression, and "Microarray-based Epigenetic Technology". The equations it surfaced include a decomposition of reaction time (RT),

$$
RT = t_{\text{signal delivery}} + t_{\text{neurophysiological delay}} + t_{\text{SIS processing}}
$$

and an exponential approach of the world record (WR) to a limit,

$$
WR_t = WR_0 + (WR_{\max}-WR_0)\left(1-e^{-kt}\right)
$$

The first is close to the question of the start in Berlin, where reaction times were measured by the start information system, the SIS of the equation. The second is the kind of model a programme asking "how far below 9.58 can a human go?" would want. The epigenetics concept shows the risk the design note feared, from the other side. A map built from a third of the papers, merged by concatenation, steers questions towards whatever it happens to contain. The page's own example of an enhanced answer starts from that concept and connects it to hurdle clearance times.

## What the model was asked to know

The distillation run is the documented part of a larger plan, and the plan shows what the programme wanted a sprint model to be able to do. The standard distillation script, `knowledge_distill.py`, generates questions from parameterised templates.[^kd] They read like a sprinter's notebook:

- "What are the optimal biomechanical parameters for a {height}cm, {weight}kg sprinter to maximize acceleration in the first 30 meters?"
- "What is the impact of a tailwind of {wind_speed}m/s on 100m sprint performance at {altitude}m altitude?"
- "How does block angle and positioning affect reaction time and the first 10m of a sprint?"

Each of these is a question this book asks elsewhere, with instruments instead of a language model. The wind in Berlin was +0.9 m/s, and the reaction times of the finalists are on the start list. The templates are filled with numbers and sent to the teacher, so the student learns not one answer but a family of answers parameterised by the athlete and the conditions.

A second script, `model_optimization.py`, goes further.[^mo] It asks the teacher not for question-and-answer pairs but for *formal mathematical models*. Each must come with its equations, parameter definitions and units, boundary conditions, a validation approach, implementation code and references. The templates name the structure each model should take:

| Model template | Mathematical structure |
|---|---|
| sprint velocity | differential equation |
| wind effect | algebraic |
| stride parameters | system of equations |
| ground reaction force | time series |
| energy expenditure (ATP-PC, glycolytic, aerobic) | compartmental |
| sprint start | optimisation problem |
| performance prediction | regression |
| race strategy | optimal control |
| biomechanical efficiency | energy efficiency |

This list is a map of the rest of this book. The velocity model, the wind correction, the force-velocity profile of the start and the energetics of the three systems each became, in other parts of the programme, a tool built from first principles. Here, in May 2025, they were prompts: requests to a teacher model to write down what the literature knows.

The repository also contains a generator of synthetic sprint data: fifty athletes and twenty races. Its columns hold stride length and frequency, ground contact and flight times, vertical oscillation, leg stiffness, hip, knee and ankle angles, peak force, horizontal velocity and power output.[^synth] The names are drawn from real sprinters, Bolt among them, but every value is generated, not measured. It existed to test the processors, which turn CSV, JSON, text and PDF records into training text. It is not data about any race.

## From a student model to a sprint expert

The path the log returns, `models/domain_llm/gpt2-enhanced`, appears again a week later in the other repository. On 6 June 2025, `four-sided-triangle` gained a script that writes an Ollama model file for the sprint expert. Its `FROM` line points at `models/domain_llm/gpt2-enhanced`.[^ollama] The persona it gives the model reads:

> You are a sprint running domain expert trained on 100+ academic publications. Provide evidence-based, technical responses about sprint biomechanics, training methodologies, and performance optimization.

The sampling settings are conservative: temperature 0.1, at most 1,024 new tokens, top-k 40, top-p 0.9. A companion script holds ten test questions. Among them: "What are the key biomechanical factors that determine sprint speed?", "How does force production change throughout a 100m sprint race?" and "What energy systems are primary during different phases of a 100m sprint?"[^tests]

The shared path is the material link between the two tools. `purpose` was meant to build the sprint expert; `four-sided-triangle` was meant to consult it, alongside the earlier March model, as the domain knowledge of its third stage. The web README of `four-sided-triangle` says the models `purpose` trains "serve as the fundamental knowledge engines" of its pipeline. In its words, they provide the domain knowledge of Stage 2, inform the objectives of Stage 3, generate the candidates scored in Stages 4 to 6 and "establish the quality thresholds verified in Stage 7".[^fstreadme] How the pipeline used them is the subject of the next chapter.

## The curriculum, inverted

After May 2025 the sprint went quiet in `purpose`. On 21 May the sprint-specific scripts had already been renamed to generic ones (`run_distillation.py`). Through August and September the repository became a host for theory manuscripts that do not mention running. When the sprint came back, on 21 April 2026, it came back as an example in a theorem, and the theorem overturned the pipeline's own curriculum.

The manuscript is *The Backward Training Principle: Inverted Curriculum as Trajectory Completion in Skill Space and Its Unification with Backward Navigation*.[^btp] It starts from a *skill domain* $\mathcal D = (\mathcal X, \mathcal U, \mathcal E, J)$: states, controls, environments and an objective. The *feasibility region* $\mathcal F(\mathcal D)$ is the set of state-control pairs some trajectory can reach in some environment. A regime $\mathcal D^\star$ is called *pure-intent* when three conditions hold:

1. **(P1) a scalar objective**: one number decides success;
2. **(P2) a full envelope**: every degree of freedom is exercised;
3. **(P3) unambiguous feedback**: the sign of the gradient of the objective with respect to the trajectory is fixed by physics.

Three examples follow. Formula 1 is the pure-intent regime of driving; emergency trauma response that of surgery. The second example is labelled `ex:bolt`:

> For humanoid motor control, maximal 100-metre sprinting is a pure-intent regime: (P1) objective reduces to finish time; (P2) every degree of freedom of the musculoskeletal system is exercised near peak (ankle: 4–5× body weight; hip: 6–8×); (P3) time is deterministic given kinematics.

A *constrained regime* $\mathcal D_c$ is obtained from $\mathcal D^\star$ by adding constraints: drive within the speed limit, grip an egg without breaking it. The paper's first theorem is an inclusion. Every state-control pair feasible under constraints is feasible in the pure-intent regime, and strictly so when the constraints are not empty:

$$
\mathcal F(\mathcal D_c) \subseteq \mathcal F(\mathcal D^\star)
$$

The main theorem draws the consequence for learning. A policy that is $\epsilon$-competent on $\mathcal D^\star$ is $\epsilon$-competent on every constrained $\mathcal D_c$ without modification. The proof uses the projection $P_c$ onto the constraint-feasible actions. If the constrained optimum is the projection of the unconstrained one, $\pi^\star_{\mathcal D_c}(x) = P_c(\pi^\star_{\mathcal D^\star}(x))$, then because projection onto a convex set does not expand distances,

$$
\left\|\pi_\theta(x) - \pi^\star_{\mathcal D_c}(x)\right\| = \left\|\pi_\theta(x) - P_c(\pi^\star_{\mathcal D^\star}(x))\right\| \le \left\|\pi_\theta(x) - \pi^\star_{\mathcal D^\star}(x)\right\| \le \epsilon .
$$

The converse fails. A policy trained only under constraints has never visited the part of the envelope the constraints exclude. On that part its behaviour is set by the inductive bias of its model class, not by data. The failure of the converse is the *Forward Training Collapse* theorem, and the asymmetry between the two directions is the paper's point. Training at the extreme and deploying under constraint is guaranteed. Training under constraint and deploying at the extreme is not.

```pull
For humanoid motor control, maximal 100-metre sprinting is a pure-intent regime.
```

The sample-complexity theorem puts a number on the asymmetry. Let a cascade of constraints $\mathcal C_1,\dots,\mathcal C_N$ produce regimes $\mathcal D_1,\dots,\mathcal D_N$, and let the policy class have Vapnik–Chervonenkis dimension $d$. Backward training needs the single-regime probably approximately correct (PAC) bound,

$$
m_{\text{back}} = \frac{c_1}{\epsilon^2}\left(d\log\frac1\epsilon + \log\frac1\delta\right),
$$

because competence at $\mathcal D^\star$ carries to every $\mathcal D_i$. Forward training must earn competence on each of the $N+1$ regimes separately:

$$
m_{\text{fwd}} = (N+1)\,m_{\text{back}}, \qquad \frac{m_{\text{fwd}}}{m_{\text{back}}} = N+1 .
$$

When the constraints nest as a binary tree, each level doubling the sub-regimes a forward curriculum must cover, a depth-$N$ cascade has $2^N - 1$ distinct forward targets. The saving is then exponential: $m_{\text{fwd}}/m_{\text{back}} \ge 2^{N-1}$.

```chart
{"caption": "The sample saving of training at the pure-intent regime, as the 2026 theorems state it and as the model factory's experiments count it (30 seeds each). Click a series to isolate it. The linear experiment lands exactly on N + 1; the binary-cascade experiment counts the 2^N − 1 forward targets, above the theorem's lower bound 2^(N−1). The right panel shows the same on a log scale, where the exponential case is a straight line.",
 "spec": {"version": "spectacular/v0", "data": {"url": "09-backward.csv"},
  "fields": {"N": {"type": "quantitative", "title": "cascade depth N"},
             "ratio": {"type": "quantitative", "title": "forward samples / backward samples"},
             "log2_ratio": {"type": "quantitative", "title": "log2 of the ratio"},
             "series": {"type": "nominal", "title": "series"}},
  "layout": {"columns": 2},
  "views": [
   {"id": "ratio", "type": "scatter", "title": "Sample ratio", "x": "N", "y": "ratio", "color": "series"},
   {"id": "log", "type": "scatter", "title": "Sample ratio, log2", "x": "N", "y": "log2_ratio", "color": "series"},
   {"id": "series", "type": "bars", "title": "Series", "field": "series", "span": 2}]}}
```

The experiments behind the figure, exp03 and exp04 of the model factory's validation suite, simulate the counting argument over 30 seeds. Their ratios are exact, with zero spread, because they count the regimes a forward curriculum must cover rather than measure a learning curve.[^exp] The backward sample count in exp03 averages 151,236 per run. The forward count is that number times $N+1$ at every depth tested between 1 and 10.

The paper then returns to the body. Its proposition "Sprint Envelope Contains Manipulation" states the following. A humanoid trained to run 100 metres at 12 m/s exercises every sensorimotor degree of freedom that precision manipulation needs, including gripping an egg. It does so with feedback loops faster than 100 ms and with force outputs spanning four orders of magnitude, from 0.1 N to 4 kN. The egg needs less than a newton; the sprint stride needs thousands. Prediction 5 turns this into a test: a sprint-trained humanoid robot will outperform a manipulation-trained one on a subset of precision tasks. A stated falsifier comes with it.

Set beside the run of May 2025, the principle reads as a verdict on the curriculum that run produced. The 2025 pipeline sorted 87 questions from Basic to Advanced and fed them to the student in that order, easy things first. The 2026 principle says the opposite: train where the objective is cleanest and the envelope fullest, at the extreme, and the constrained cases come free. The extreme it names is the race the programme started from.

## A factory for domain models

The principle became an architecture in *Purpose: A Model Factory for Domain-Specific Neural Compilation via the Backward Training Principle*.[^factory] The factory has four components:

1. an **Aperture Foundation Model**, shared by every domain;
2. a **Domain Connector** per domain, holding the operation vocabulary, a coordinate embedding, the theoretical corpus, a sampler for the pure-intent regime and a verifier;
3. a **Training Pipeline**;
4. a **Resolver Registry** of LoRA adapters, one per domain.

The training corpus is generated backwards. The pipeline samples from the pure-intent regime, lets a teacher propose a compilation, and admits it only if three checks pass: a type check, a conservation check and the domain's verifier. That is the 2025 extraction schema grown into a gate. In May 2025 a malformed reply was skipped; in the factory, a reply that does not verify never enters the corpus. The training loss carries the gates as penalties:

$$
\mathcal L = \mathcal L_{\text{gen}} + \lambda_1\mathcal L_{\text{type}} + \lambda_2\mathcal L_{\text{cons}} + \lambda_3\mathcal L_{\text{ver}}, \qquad (\lambda_1,\lambda_2,\lambda_3) = (1.0,\ 0.5,\ 0.1),
$$

with the generative term the usual autoregressive likelihood of the compiled output $\Phi$ given the task $t$, $\mathcal L_{\text{gen}} = -\sum\sum_j \log p_{\theta_S}\left(\Phi^{(j)}\mid t,\Phi^{(<j)}\right)$.

The factory keeps a curriculum, but moves it. Its four stages run from syntactic, to single-operation, to multi-operation, to full compilation. The paper calls this a curriculum "on the loss landscape, not on the task distribution". The task is always drawn from the pure-intent regime; what grows is the structure of the output the student must produce. The paper claims this needs at most a quarter of the samples of uniform training, $m_{\mathcal Q} \le \tfrac14 m_{\text{uniform}}$. It also claims that a LoRA adapter of rank $r \ge K + L$ suffices for a domain with $K$ operations and chains of length $L$.

```chart
{"caption": "The model factory's LoRA rank experiment (exp06): accuracy of compilation against adapter rank for nine domains of K operations and chain length L, 15 seeds each. Click a configuration to isolate it; the right panel divides the rank by the bound K + L. Accuracy saturates well below the bound, at a rank close to K, so the bound is sufficient rather than tight.",
 "spec": {"version": "spectacular/v0", "data": {"url": "09-lora-rank.csv"},
  "fields": {"rank": {"type": "quantitative", "title": "LoRA rank r"},
             "rank_over_bound": {"type": "quantitative", "title": "rank / (K + L)"},
             "accuracy": {"type": "quantitative", "title": "mean accuracy (15 seeds)"},
             "config": {"type": "nominal", "title": "domain (K operations, chain length L)"}},
  "layout": {"columns": 2},
  "views": [
   {"id": "rank", "type": "scatter", "title": "Accuracy against rank", "x": "rank", "y": "accuracy", "color": "config"},
   {"id": "norm", "type": "scatter", "title": "Accuracy against rank / bound", "x": "rank_over_bound", "y": "accuracy", "color": "config"},
   {"id": "cfg", "type": "bars", "title": "Configuration", "field": "config", "span": 2}]}}
```

The validation suite runs ten experiments over 30 seeds in 213 seconds, and its summary marks all ten "SUPPORTED". The suite's own records show where the margins lie. In the curriculum experiment, exp09, the observed advantage of the four-stage curriculum over uniform training is 2.0 against a predicted 4.0; the file labels the result SUPPORTED. In the LoRA experiment, accuracy saturates at a rank close to $K$, below the bound $K+L$.

The factory was then built. The Rust crate `purpose-factory`, in the workspace `mechanistic-synthesis/implementation`, ingests LaTeX, PDF, Markdown, text, CSV and JSON files, mailboxes and web pages. Every prompt-and-completion pair passes a `Verifier`. It trains in one of two ways. It can train a GPT-2-style model from scratch, with a word-level tokenizer built from the theme's own text. Or it can fit LoRA adapters on the `q_proj`, `v_proj` and `gate_proj` matrices of a LLaMA-family checkpoint; Qwen2 checkpoints were added in September 2026. It exports `model.safetensors`, `config.json` and `tokenizer.json`. The first knowledge pack outside the sprint is the cytochrome P450 enzyme. A third manuscript, *Accountable Compilation* (September 2026), carries the idea to federations of domain models.[^ac] Its "Minimum Loop Theorem" requires three or more mutually checking models before a federation can verify itself. The next chapter arrives at the same number three from the other repository.

The same binary also carries a set of commands with no connection to language-model training: `purpose index`, `purpose ask`, `purpose ckg` and `purpose ledger`. They navigate codebases. They index symbol definitions, answer "where is this defined?", find which modules a goal concerns and which past turns of a conversation still matter. They are the part of `purpose` in daily use at the end of 2026. The current README is titled "Purpose: Accountable Compilation for Domain-Specific Language Models". The word "sprint" does not appear in it.

## What the sprint left behind

The arc of the repository is short to state. It began as a sprint language model in May 2025, then became a generic domain-distillation framework. Next it hosted theory papers. Then it proved a curriculum theorem with the sprint as its example. Finally it became a Rust model factory and a code-search tool. At each step, something of the first aim survived in changed form.

The extraction schema of May 2025 forced papers into concepts, methods, findings, models and relations. It became the factory's verifier, which admits nothing it cannot check. The knowledge map that came back as malformed JSON taught the cost of trusting a teacher's output format. The 2026 corpus generator admits a compilation only after it passes three checks. The 2025 curriculum ran from easy to hard. The 2026 principle starts at the hardest, cleanest regime and lets the easier cases follow from inclusion. The race at the centre of the programme became the paper's example of that regime: an objective reduced to a finish time, every joint near its peak load, and feedback that cannot be argued with.

The small model itself, the `gpt2-enhanced` student of 31 May 2025, did not answer the question of the 9.58. What the run left is a precise record of what a field's literature looks like when it is pushed through a teacher model. The record holds 640 slices, 1.8 million characters of extraction, a map that held a third of the papers, and 87 questions. It also left the argument, worked out a year later, that the right thing to train on was the race itself.

[^readme1]: First README of `purpose`, commit `24873be` (7 May 2025): "Traditional RAG systems face several fundamental limitations", the information density ratio, the internal-benchmark table and "The Resulting Model". Current version: [README.md](https://github.com/fullscreen-triangle/purpose/blob/HEAD/README.md).
[^index]: [docs/index.md](https://github.com/fullscreen-triangle/purpose/blob/HEAD/docs/index.md), the project's documentation home page, repeats the 76.3 → 91.7% table.
[^model]: [app/core/model.py](https://github.com/fullscreen-triangle/four-sided-triangle/blob/HEAD/app/core/model.py) in `four-sided-triangle`, class `MultiModelSprintLLM`: the registry entry `sprint-llm-distilled` at `./sprint-llm-distilled-20250324-040451`, "Distilled domain expert model for sprint biomechanics", loaded with parameter-efficient fine-tuning (PEFT) adapters when an adapter configuration exists. Reading the suffix as a date is an inference from its format.
[^cap]: [main/trainer/enhanced_distillation.py](https://github.com/fullscreen-triangle/purpose/blob/HEAD/main/trainer/enhanced_distillation.py), `extract_knowledge`: the file list is cut to `max_papers` before "Found N PDF files" is logged; the driver passes `max_papers=100`.
[^design]: [main/knowledge/knowledge.md](https://github.com/fullscreen-triangle/purpose/blob/HEAD/main/knowledge/knowledge.md), the design note for the enhanced distillation, including the diagram box "Domain Papers (250 papers)".
[^ed]: [main/trainer/enhanced_distillation.py](https://github.com/fullscreen-triangle/purpose/blob/HEAD/main/trainer/enhanced_distillation.py): `extract_knowledge`, `create_knowledge_map` (chunks of ten above 100,000 estimated tokens), `merge_knowledge_maps` (fallback: concatenation), `generate_qa_pairs`, `generate_enhanced_responses`, `create_curriculum_dataset`.
[^driver]: The end of `run_enhanced_distillation` in the same file: "Step 6: Train the student model using the curriculum (This function would be defined in the main enhanced_training.py file)", followed by the returned path `models_dir/<student>-enhanced`. Training scripts: [main/examples/sprint/enhanced_training.py](https://github.com/fullscreen-triangle/purpose/blob/HEAD/main/examples/sprint/enhanced_training.py), [main/examples/sprint/train_sprint_llm.py](https://github.com/fullscreen-triangle/purpose/blob/HEAD/main/examples/sprint/train_sprint_llm.py).
[^log]: `distributed_processing.log` at the root of the `purpose` repository, 3,655 lines, 29–31 May 2025, committed with `8f337ba` ("sprint running publications distillation"). All counts in this section are read from it; the figures' tables are derived by `scripts/09-distillation-log.py`, which keeps only timestamps, status codes, phases and the file names of published papers.
[^results]: [docs/results.md](https://github.com/fullscreen-triangle/purpose/blob/HEAD/docs/results.md), "Latest Distillation Success", 31 May 2025.
[^kd]: [main/examples/sprint/knowledge_distill.py](https://github.com/fullscreen-triangle/purpose/blob/HEAD/main/examples/sprint/knowledge_distill.py), the sprint question templates.
[^mo]: [main/examples/sprint/model_optimization.py](https://github.com/fullscreen-triangle/purpose/blob/HEAD/main/examples/sprint/model_optimization.py), the model templates with their `structure` fields.
[^synth]: [main/examples/sprint/data/generate_sample_data.py](https://github.com/fullscreen-triangle/purpose/blob/HEAD/main/examples/sprint/data/generate_sample_data.py): fifty synthetic athletes and twenty synthetic races.
[^ollama]: [scripts/setup_sprint_testing.py](https://github.com/fullscreen-triangle/four-sided-triangle/blob/HEAD/scripts/setup_sprint_testing.py) in `four-sided-triangle`, commit `5e5d920` (6 June 2025): the Modelfile's `FROM …/models/domain_llm/gpt2-enhanced`, its parameters and its system prompt.
[^tests]: [scripts/test_sprint_expert.py](https://github.com/fullscreen-triangle/four-sided-triangle/blob/HEAD/scripts/test_sprint_expert.py), `TEST_QUERIES`.
[^fstreadme]: [frontend/README_frontend.md](https://github.com/fullscreen-triangle/four-sided-triangle/blob/HEAD/frontend/README_frontend.md) of `four-sided-triangle`, the section on Purpose as "the larger industrial system".
[^btp]: [mechanistic-synthesis/docs/backward/backward-training-principle.tex](https://github.com/fullscreen-triangle/purpose/blob/HEAD/mechanistic-synthesis/docs/backward/backward-training-principle.tex): Definition of the pure-intent regime, Example `ex:bolt`, the Envelope, Backward Training Inclusion, Forward Training Collapse and sample-complexity theorems, the proposition "Sprint Envelope Contains Manipulation" and Prediction 5.
[^exp]: [validation/results](https://github.com/fullscreen-triangle/purpose/blob/HEAD/mechanistic-synthesis/publication/purpose-model-factory/validation/results/summary.json) of the model factory: `exp03_sample_complexity_gap.json`, `exp04_exponential_saving.json`, `exp06_lora_rank_saturation.json`, `exp09_curriculum_convergence.json`. Tables derived by `scripts/09-curriculum-and-backward.py`.
[^factory]: [mechanistic-synthesis/publication/purpose-model-factory/purpose-model-factory.tex](https://github.com/fullscreen-triangle/purpose/blob/HEAD/mechanistic-synthesis/publication/purpose-model-factory/purpose-model-factory.tex): the four components, backward-biased corpus generation, the composite loss, the four-stage curriculum and the LoRA rank bound.
[^ac]: [absicht/docs/research-domain-specific-models/research-domain-specific-models.tex](https://github.com/fullscreen-triangle/purpose/blob/HEAD/absicht/docs/research-domain-specific-models/research-domain-specific-models.tex), *Accountable Compilation*: the Inclusion, Federation, Cascade and Minimum Loop theorems.

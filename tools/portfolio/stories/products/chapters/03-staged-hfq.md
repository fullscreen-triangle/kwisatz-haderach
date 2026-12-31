+++
title = "Staged HFQ"
tagline = "A plan language for federated knowledge graphs."
division = "research"
label = "Plan language for federated knowledge graphs"
field = "Federated knowledge graphs"
family = "knowledge"
card = "A proposed plan language for federated knowledge graphs in which every answer that depends on absence names its stage, and every step returns one verdict from an ordered list."
dek = "A design proposal that extends Hegel Federated Query, a plan language whose queries are leaves nobody writes, with stages, frozen expectations, witnessing and decisions by margin, so that databases, a graph and a language model can be asked one question without any of them being trusted to answer it. Nothing in it is implemented yet."
+++

A question that a biochemist asks in one sentence rarely lives in one database. *Which cytochrome P450 isoforms hydroxylate midazolam?* touches a reaction database for the transformation and a protein database for the isoforms. It also touches the literature for the incubations that showed it, and a chemical ontology for what counts as midazolam. Each of these resources answers a different kind of request. One speaks SPARQL Protocol and Resource Description Framework Query Language (SPARQL), and one exposes a fixed family of Representational State Transfer (REST) calls. One returns abstracts to a keyword search, and one is a file to load. The usual way to cross them is a script that pastes identifiers into query strings, sends them, parses what comes back and pastes again.

A fifth participant has since joined the script: a language model that answers the question at once, fluently, and without saying which of its sentences rest on anything. A knowledge graph assembled from the same sources is incomplete by construction, so the absence of an edge in it says as little as the model's confidence.

Staged HFQ is a proposal for the language in which such a question would be written instead, named for Hegel Federated Query (HFQ). It is dated 17 November 2026, it builds on a published design called Hegel Federated Query (HFQ), and its explainer states plainly that the syntax is a sketch for discussion and that no parser exists.[^status]

This page sets out the problem, the theory HFQ established and the proposal keeps, the constructs the proposal adds, a worked plan, and what is decided and what is still open. The figures are the book's re-computations of the rules the documents state, run on their own parameters; none of them is a measurement of a system, because there is no system yet.

## The script and its five defects

The HFQ manuscript opens with the script every practitioner writes, eight lines long. It argues that its defects are structural rather than a matter of care.[^script] The interpolation is textual. A query is assembled by string concatenation, so what it means depends on a parse its author never sees. Failure is one bit wide. An empty list from the first request cannot say whether the class had no members, the endpoint timed out and returned nothing, the construct was unsupported and silently degraded, or the identifier was misspelt. The failure of step $n$ is attributed to step $n$. When a cross-reference function silently drops two fifths of its input, the pathway step that follows comes back thin, and the analyst debugs the pathway database. The budget is unstated: rate limits and timeouts appear nowhere in the program and are discovered by failing. And the control flow is invisible to the data layer: a batching constant of 50 encodes an unstated belief about a service the script does not name.

The two standard repairs fail for reasons the manuscript also states. Making the query language large enough to hold the whole computation, through SPARQL's federated `SERVICE` clause, does not reach a resource that has no SPARQL endpoint at all. Where it does reach, it concentrates the defects into one query whose failure is still one bit wide. A workflow system supplies control flow but leaves the query strings, and with them the first four defects, untouched.

The manuscript records one instance of the first defect that drives much of what follows. On 10 August 2026 two requests were sent to a public reaction database's SPARQL endpoint. They were identical except that one wrote a shared property path with an object list (`?r path ?a , ?o`) and the other as two separate patterns. They returned counts of 2 and 397. The SPARQL grammar expands the abbreviation before evaluation, so a conforming engine must return the same count for both. Two local engines did, on a hand-checkable miniature of the same data.[^two397] A companion manuscript reads the pair as a measurement of how much of the network each route resolved rather than as a bug. It does so on the condition that both routes converge to the same fixed point, which could not be checked from outside.[^divergence]

## What HFQ settled

HFQ's answer is to stop being a query language. A *plan* is a sequence of steps; a step names a source, an abstract request and the variable that receives its result. The plan language supplies the control flow, and the source adapters produce the concrete requests. The manuscript states the rule as a principle: *queries are leaves*. No construct of the plan denotes a triple pattern, a relational clause or a URL. Every such object is produced by lowering an abstract step against a source declaration and is not addressable by the plan's author.[^leaves]

```
plan enzymes_in_shared_pathways {
  budget 400 requests
  let acids = from CHEBI ask descendants_of("CHEBI:35238") within 20
  let rxns  = from RHEA  ask reactions_consuming(?c) with ?c in acids within 120
              else fail unresolved
  let ecs   = from RHEA  ask enzyme_of(?r) with ?r in rxns within 60
  let kids  = map ecs via ec_to_kegg expect partial 0.6
  let paths = from KEGG  ask link("pathway", ?k) with ?k in kids within 200
              when starved emit partial
  emit paths with provenance
}
```

### Sources differ in kind, not in dialect

The resources a biological question crosses do not share a query model, and the manuscript does not pretend they do. It fixes a finite vocabulary of capabilities,

$$\mathcal{F} = \{\textsf{pattern}, \textsf{path}, \textsf{bind}, \textsf{agg}, \textsf{filter}, \textsf{neg}, \textsf{order}, \textsf{lookup}, \textsf{link}, \textsf{batch}, \textsf{regex}\},$$

and models a source as a quadruple $\mathcal{S} = (\eta, \mathrm{Cap}(\mathcal{S}), \mathrm{Ext}, c)$. Its parts are an opaque endpoint, the declared set of capabilities and an extraction function from a raw response to a result set. The last is a cost as a function of input size.[^source] A reaction database with a SPARQL endpoint declares most of $\mathcal{F}$. A flat-file pathway interface declares $\{\textsf{lookup}, \textsf{link}\}$ and nothing else, so a plan that wants a filtered pathway result must fetch and filter locally, at a cost the plan can see. A resource with both a SPARQL and a REST interface is two sources, not one with the union of their capabilities, because no single request can use a path expression and a REST link together.

What the sources do share is a *result* model: finite sets of identifiers carrying attributes. The manuscript proves that every one of the four source kinds admits an extraction into that shape, which is the whole of the portability argument.

Each abstract request $\rho$ carries the set $\mathrm{Req}(\rho) \subseteq \mathcal{F}$ of capabilities its pattern uses, computed by structural recursion rather than annotated by the author. A declaration is *honest* when it lists exactly the capabilities the adapter lowers faithfully. Under honesty and an assumption that capabilities occupy independent syntactic positions in the concrete language, the central theorem of the source model reads

$$\mathrm{Low}_\mathcal{S}(\rho)\ \text{is defined and faithful} \iff \mathrm{Req}(\rho) \subseteq \mathrm{Cap}(\mathcal{S}).$$

Applied step by step, it gives a static check that decides whether a plan can be compiled in $O(m\,|\mathcal{F}|)$ subset tests for $m$ steps, without issuing a request. When the check fails, it names the offending step and capability. The check is not conservative in the useless direction: with honest declarations it refuses exactly the plans that cannot work.[^static] The prototype's figure counts $2m - 1$ operations against a declared bound of $11m$. It pins the requests issued by a refused plan at zero for every plan length from 1 to 12.

The weak point is stated with equal clarity. Honesty is asserted by whoever writes the adapter, not verified against the service. Under-declaration is safe: it refuses plans that could have been answered. Over-declaration is unsound and invisible: the adapter claims a capability, the service accepts the request and evaluates it under different semantics, and a wrong answer comes back with every check passed. The 2-versus-397 pair is such a case. The manuscript therefore treats a capability set as a claim to be minimised, and knows of no mechanical check for it short of differential testing.[^honesty] Staged HFQ answers the weakness with one new keyword. A source may carry a `verified` set beside its `declares` set.

```chart
{"caption": "The static check, recomputed from HFQ's own table of required capabilities (13 abstract predicates) against the three sources the Staged HFQ worked plan declares, once by what each source **declares** and once by what has been **verified**. Click **declared** in the basis bars: RHEA admits 7 of 13 predicates, UNIPROT 2, EPMC 1. Then click **verified**: RHEA drops to 5, because `path` was declared but not verified, and the other two admit nothing, since nothing has been verified for them. Click **refused before contact** and brush the histogram at 2 to see the predicates two capabilities short.",
 "spec": {"version": "spectacular/v0", "data": {"url": "03-capabilities.csv"},
  "fields": {"source": {"type": "nominal", "domain": ["RHEA", "UNIPROT", "EPMC"]}, "basis": {"type": "nominal", "domain": ["declared", "verified"]},
             "predicate": {"type": "nominal"}, "missing_n": {"type": "quantitative", "title": "capabilities missing"},
             "missing": {"type": "nominal"}, "check": {"type": "nominal", "domain": ["admitted", "refused before contact"]}},
  "layout": {"columns": 2},
  "views": [
   {"id": "m", "type": "matrix", "title": "Source against abstract predicate", "x": "predicate", "y": "source", "height": 240, "span": 2},
   {"id": "b", "type": "bars", "title": "Basis", "field": "basis"},
   {"id": "c", "type": "bars", "title": "Static check", "field": "check"},
   {"id": "h", "type": "histogram", "title": "Capabilities missing", "field": "missing_n", "bins": 3},
   {"id": "w", "type": "bars", "title": "Which are missing", "field": "missing"}]}}
```

One discrepancy shows in the figure. The worked plan's literature source declares `count`, which is not a member of HFQ's vocabulary $\mathcal{F}$; HFQ's nearest capability is `agg`. The proposal does not yet say whether `count` is a new capability or a renaming.

### Three predicates, six verdicts

A step can fail in more ways than a boolean can carry. The manuscript isolates three predicates of a step and proves them logically independent, so that all eight truth assignments occur:

- $\mathrm{Exp}$: the request is expressible against the source, $\mathrm{Req}(\rho) \subseteq \mathrm{Cap}(\mathcal{S})$;
- $\mathrm{Der}$: its denotation on the data the source holds is non-empty;
- $\mathrm{Ans}_b$: the concrete request completes within the step's budget $b$.

Only the third mentions a clock. A practitioner who reruns a failing step with more time is betting that the failure lies in the third predicate. The manuscript points out that the bet is unfounded for the other two.[^three] HFQ coarsens the eight-element space into six verdicts assigned by rules applied in a fixed order. The first is `starved`: an input was not answered, or its retention fell below what the plan declared. Next come `unsupported` (a capability is missing) and `refused` (the remaining budget is below the cost at this input size). Last come `exhausted` (issued but not finished), `empty`, and `answered`, the only verdict that carries a payload.

The order is what makes the verdicts *attributive*. A step reporting `empty` has passed every earlier rule, so its inputs were adequate, its capabilities sufficient, its budget available and its request completed. The emptiness is a fact about the data, not about the machinery. Each non-answer carries a blocker, `blocked-by-corpus`, `-model`, `-budget` or `-engine`, and `empty` deliberately carries none, because nothing obstructed it. An interface that returns rows and signals failure with zero rows cannot tell `empty`, `exhausted`, `unsupported` and `starved` apart in any of the configurations that separate them. No discipline imposed on its callers can repair that.[^six]

`starved` is the verdict federation creates. In a single-step plan against a fixed corpus it is unreachable. In a plan of two or more steps, deleting the witnesses at one predecessor's source makes a downstream step starve while its own source, capabilities and budget are untouched. Following the blame from a starved step to the predecessor it names terminates, because every named predecessor is strictly earlier in the plan. It terminates at a step whose failure is one of the four things that can be acted on.[^blame]

## Translation, where the losses are

Every federated plan that crosses a database crosses a namespace, and the crossing is a cross-reference map. Real maps are partial (a compound has no counterpart in a pathway database) and not functional (one ontology class corresponds to several protonation states). They are also not injective (several classes map to one compound that does not resolve them). HFQ makes them first-class objects with two separate measures. For a map $\mu$ from namespace $n$ to $n'$ and an input set $S$,

$$r_\mu(S) = \frac{|S \cap \operatorname{dom}\mu|}{|S|}, \qquad a_\mu(S) = \frac{|\mu(S)|}{|S \cap \operatorname{dom}\mu|},$$

the *retention* and the *amplification*. Output size sees only their product, $|\mu(S)|/|S| = r\,a$. The manuscript proves that for any output size two maps exist that produce it while one retains everything and the other a single input. Cardinality alone is uninformative.[^retention] The prototype's executed counterexample has two maps over eight inputs both emitting eight identifiers, one at $r = 1$, $a = 1$ and the other at $r = 0.25$, $a = 4$.

Along a chain $S_i = \mu_i(S_{i-1})$ the product factorises exactly,

$$\frac{|S_k|}{|S_0|} = \prod_{i=1}^{k} r_{\mu_i}(S_{i-1})\; a_{\mu_i}(S_{i-1}),$$

with no hypothesis. The quantity a plan actually needs, the *surviving fraction* $\rho$ of the original inputs that still reach the end, is harder. The manuscript states an upper bound $\rho \le \min_i r_{\mu_i}$ and a lower bound $\rho \ge 1 - \sum_i (1 - r_{\mu_i})$, both under the hypothesis that each map is injective on the realised sets. It shows by example that without injectivity both fail. Two inputs riding on one merged identifier are lost together.[^bounds] In its sampling of two-stage chains over eight identifiers, non-injective draws broke the upper bound 33.9 % of the time.

```chart
{"caption": "Two-stage translation chains over 8 identifiers, each kept by a map with probability 0.8: surviving fraction against the smaller of the two stage retentions. Points above the diagonal break the upper bound $\\rho \\le \\min_i r_i$. Click **injective and functional** in the chain bars: no point lies above the line, and none below the lower bound. Click **non-injective**: 34 % lie above it, close to the manuscript's 33.9 %. Then click **injective, amplifying**: maps that never merge two inputs but give one input up to three images break the bound 32 % of the time. Brush the histogram above 0 to see only the breaking chains. The book's re-computation, 1,000 chains per population.",
 "spec": {"version": "spectacular/v0", "data": {"url": "03-chains.csv"},
  "fields": {"min_r": {"type": "quantitative", "title": "smaller stage retention"}, "surviving": {"type": "quantitative", "title": "surviving fraction ρ"},
             "surviving_minus_min_r": {"type": "quantitative", "title": "ρ − min r"}, "lower_bound": {"type": "quantitative"},
             "chain": {"type": "nominal", "domain": ["injective and functional", "injective, amplifying", "non-injective"]},
             "bounds": {"type": "nominal", "domain": ["within both bounds", "above the upper bound", "below the lower bound"]},
             "drawn_as": {"type": "nominal"}},
  "layout": {"columns": 2},
  "views": [
   {"id": "s", "type": "scatter", "title": "Surviving fraction against the smaller retention", "x": "min_r", "y": "surviving", "color": "chain", "pointSize": 3, "height": 340, "span": 2},
   {"id": "c", "type": "bars", "title": "Chain", "field": "chain"},
   {"id": "b", "type": "bars", "title": "Against the bounds", "field": "bounds"},
   {"id": "h", "type": "histogram", "title": "ρ − min r", "field": "surviving_minus_min_r", "bins": 40, "span": 2}]}}
```

The middle population is the book's addition, and it locates a gap in the hypothesis. The manuscript's proof of the upper bound constructs an injection from the survivors into $S_{i-1} \cap \operatorname{dom}\mu_i$, which gives $|A| \le r_i\,|S_{i-1}|$, and then uses $|S_{i-1}| \le |S_0|$. That last inequality holds when no map amplifies, but an injective map that sends one input to three images makes $S_1$ larger than $S_0$. In the simplest case, two inputs of which one maps to three identifiers, a second map that keeps only one of those three has retention $1/4$ while half the original inputs survive. The bounds hold when the maps are injective *and* functional, which is the population the manuscript's own control constructs (one image per element). Its conclusion survives intact and is, if anything, strengthened: a plan that needs to know its coverage must measure $\rho$, not compute it from per-map figures. Two chains with identical pairwise retentions can end with different surviving fractions, and the manuscript proves that too.[^pairwise]

### Starvation becomes the expected failure

Once a translation of retention $r < 1$ feeds a step whose per-input chance of a hit is $p$, the chance that the downstream step returns anything from $N$ inputs is

$$P(\text{non-empty}) = 1 - (1-p)^{rN},$$

against $1 - (1-p)^N$ without the loss. The ratio of the two failure probabilities is $(1-p)^{-N(1-r)} \approx e^{pN(1-r)}$, exponential in the lost fraction times the input size.[^starvecommon] The manuscript adds that the independence assumption flatters the result. Identifiers that fail to translate tend to be the poorly annotated ones downstream as well, so the true excess is larger.

HFQ's answer is the annotation `expect partial 0.6` on a translation step. The step computes its retention on its actual input; below the declared fraction it returns `starved` to its successors and names the map, the expectation and the observed value. A decimation that would have surfaced as an empty pathway result two steps later is caught where it happens.

```chart
{"caption": "The chance that a step downstream of a translation gets a non-empty payload, $1-(1-p)^{rN}$, over the translation's retention $r$, for five input sizes and three per-input hit rates. Click **p = 0.01** and then **10** in the input bars: at ten inputs and a 1 % hit rate the step is empty most of the time whatever the retention. Click **200** with **p = 0.05**: the curve saturates, and losing half the inputs costs less than one per cent of the chance of an answer. Click **below 0.6: starved** to see what the worked plan's `expect partial 0.6` would stop before it reached the next source. Brush the histogram of excess failure (log₁₀ of the failure ratio) above 1 to find where translation multiplies the failure rate tenfold.",
 "spec": {"version": "spectacular/v0", "data": {"url": "03-starvation.csv"},
  "fields": {"retention": {"type": "quantitative", "title": "retention r"}, "p_nonempty": {"type": "quantitative", "title": "P(non-empty payload)"},
             "inputs_N": {"type": "nominal", "title": "inputs N", "domain": ["10", "20", "50", "100", "200"]},
             "hit_p": {"type": "nominal", "title": "hit rate per input", "domain": ["p = 0.01", "p = 0.02", "p = 0.05"]},
             "log10_excess_failure": {"type": "quantitative", "title": "log₁₀ failure ratio"},
             "retention_check": {"type": "nominal", "domain": ["passes expect partial 0.6", "below 0.6: starved"]}},
  "layout": {"columns": 2},
  "views": [
   {"id": "s", "type": "scatter", "title": "Non-empty payload against retention", "x": "retention", "y": "p_nonempty", "color": "inputs_N", "pointSize": 2.5, "height": 320, "span": 2},
   {"id": "n", "type": "bars", "title": "Inputs", "field": "inputs_N"},
   {"id": "p", "type": "bars", "title": "Hit rate", "field": "hit_p"},
   {"id": "r", "type": "bars", "title": "Retention check", "field": "retention_check"},
   {"id": "x", "type": "histogram", "title": "Excess failure from translation", "field": "log10_excess_failure", "bins": 40}]}}
```

### Two routes that disagree without either being wrong

A namespace can often be reached by more than one chain of maps: from a chemical ontology to a pathway database directly, or through structure keys. HFQ proves that two such routes, built from maps that are *sound* (every pair they assert is a true correspondence), cannot contradict each other. It also proves that their symmetric difference counts correspondences one route resolved and the other did not, and so is a lower bound on what at least one route misses. It proves too that the divergence vanishes when every map is total, and that the union is sound and at least as complete as either route.[^routes] The language therefore offers `union` over routes. It also offers an `emit divergence(direct, indirect) as resolved_extent` that reports the difference as a coverage statistic rather than as an error.

If each of $T$ true correspondences is resolved independently by the two routes with coverages $c_1$ and $c_2$, the expected divergence and union are

$$\mathbb{E}\,|R \,\triangle\, R'| = T\,(c_1 + c_2 - 2c_1c_2), \qquad \mathbb{E}\,|R \cup R'| = T\,\bigl(1 - (1-c_1)(1-c_2)\bigr).$$

The divergence is small when both routes see little, small again when both see everything, and largest in between: at $T = 40$ and equal coverage it peaks at 20 when $c = 0.5$. The manuscript's executed sweep of equal coverage peaked at 20.3 identifiers near coverage 0.4, sampling noise around the same maximum, and fell to exactly zero when both maps were made total.

```chart
{"caption": "Expected divergence of two sound routes over 40 true correspondences, by the coverage of each route. Divergence is zero only where the routes agree trivially, both empty or both total, and largest, 40, where one route resolves everything and the other nothing. Click **equal coverage** to see the diagonal alone: divergence rises to 20 at half coverage and falls back to exactly 0 at full coverage (**both total**). Brush the lower view at high divergence share: those are the cells where most of what the two routes found together was found by only one of them. The book's re-computation under independent resolution.",
 "spec": {"version": "spectacular/v0", "data": {"url": "03-routes.csv"},
  "fields": {"coverage_direct": {"type": "quantitative", "title": "coverage, direct route"}, "coverage_indirect": {"type": "quantitative", "title": "coverage, indirect route"},
             "divergence": {"type": "quantitative", "title": "expected divergence"}, "union": {"type": "quantitative", "title": "expected union"},
             "divergence_share": {"type": "quantitative", "title": "divergence / union"},
             "case": {"type": "nominal", "domain": ["equal coverage", "unequal coverage", "both total"]}},
  "layout": {"columns": 2},
  "views": [
   {"id": "g", "type": "scatter", "title": "Divergence over the two coverages", "x": "coverage_direct", "y": "coverage_indirect", "color": "divergence", "pointSize": 3, "height": 340, "span": 2},
   {"id": "c", "type": "bars", "title": "Case", "field": "case"},
   {"id": "u", "type": "scatter", "title": "Divergence against union", "x": "union", "y": "divergence", "color": "case", "pointSize": 2},
   {"id": "h", "type": "histogram", "title": "Divergence as a share of the union", "field": "divergence_share", "bins": 40, "span": 2}]}}
```

Reordering does not help coverage. The manuscript proves that exchanging a translation and a selection never retains an element outside the map's domain, so both orders share the upper bound $r_\mu(S)$. What reordering changes is cost, and the planner is free to use it for that alone.[^reorder]

## A budget with one price

The sources differ in cost by orders of magnitude and in the kind of limit they impose. A loaded file is free, an endpoint has a timeout and an unadvertised fair-use policy, and a REST interface has a request rate. HFQ treats the request budget $B$ as a resource to allocate. Each step $i$ has a yield $\gamma_i(e_i)$ in the effort $e_i$ spent on it, non-decreasing and strictly concave because the first requests find the common cases and later ones the rare. The allocation maximises $\sum_i \gamma_i(e_i)$ subject to $\sum_i e_i \le B$. The Karush–Kuhn–Tucker conditions give a single *shadow price* $p^\ast$ of a request:

$$e_i^\ast > 0 \implies \gamma_i'(e_i^\ast) = p^\ast, \qquad e_i^\ast = 0 \implies \gamma_i'(0) \le p^\ast,$$

with $p^\ast$ the unique root of $\sum_i \max\bigl(0, (\gamma_i')^{-1}(p)\bigr) = B$. This allocation is water-filling: every funded step is pushed to the same marginal yield, and a step receives nothing exactly when its first request is worth less than the price. No step is dropped by a priority list.[^alloc] With the prototype's default yield $\gamma_i(e) = w_i \ln(1+e)$, the inverse is closed-form, $e_i = w_i/p - 1$, and the price follows by bisection.

```chart
{"caption": "Water-filling over four steps of weight 1, 2, 4 and 8, the HFQ prototype's default yield $w\\ln(1+e)$, at 45 budgets from 1 to 2,048 requests. Brush the budget axis of the upper view from 0 to 4 (budgets 1 to 16): the steps enter one at a time, heaviest first, and all four are funded once the budget passes 11 requests (from 11.3 on this grid; the manuscript's grid reports 16). Click **unfunded** to see which steps the price excludes at small budgets. The price falls from 4.00 at one request to $7.31\\times10^{-3}$ at 2,048, the values the manuscript reports; the book's re-computation reproduces both.",
 "spec": {"version": "spectacular/v0", "data": {"url": "03-allocation.csv"},
  "fields": {"log2_budget": {"type": "quantitative", "title": "log₂ budget (requests)"}, "effort": {"type": "quantitative", "title": "effort allotted (requests)"},
             "log10_price": {"type": "quantitative", "title": "log₁₀ shadow price"}, "step": {"type": "nominal", "domain": ["weight 1", "weight 2", "weight 4", "weight 8"]},
             "funded": {"type": "nominal", "domain": ["funded", "unfunded (marginal yield below the price)"]}, "support": {"type": "quantitative"},
             "total_yield": {"type": "quantitative"}, "budget": {"type": "quantitative"}, "price": {"type": "quantitative"}},
  "layout": {"columns": 2},
  "views": [
   {"id": "e", "type": "scatter", "title": "Effort per step against budget", "x": "log2_budget", "y": "effort", "color": "step", "pointSize": 3, "height": 300, "span": 2},
   {"id": "p", "type": "scatter", "title": "Shadow price against budget", "x": "log2_budget", "y": "log10_price", "color": "funded", "pointSize": 3},
   {"id": "s", "type": "bars", "title": "Step", "field": "step"},
   {"id": "f", "type": "bars", "title": "Funded", "field": "funded", "span": 2}]}}
```

Two refinements matter in practice. A step whose yield is all-or-nothing, a single lookup, is not concave; its cost is charged before the optimisation and the price governs only the steps that have a real choice. And a total budget at least the sum of each step's minimum cost is necessary for a plan to complete but not sufficient. The minimum is over inputs, and the input a step actually receives is known only after its predecessor runs. The manuscript's two-step counterexample has a budget of 2 with minimum costs of 1 and 1. It ends in `refused` because the first step returns three identifiers.[^budgettrap] The prototype therefore re-solves the allocation after each step with the remaining budget.

### What the prototype established, and what it did not

HFQ's prototype is a Python compiler and executor: parse, resolve, check, allocate, execute, emit a JSON document per step. Its sixteen validation checks, from "the static check decides without contact" to "re-execution is stable", are each recorded as holding, against local fixtures only. No request leaves the machine.[^proto] A TypeScript port of the interpreter runs in the browser in the hegel repository's web tool. That placement makes "no request leaves the machine" a property of the page rather than of its configuration.[^ts] The manuscript lists what is not established. There has been no run against a live public endpoint, and no claim that plans return biologically correct answers. Capability declarations are asserted rather than verified, and the retention laws are unmeasured on real cross-reference tables. The source is public at [github.com/fullscreen-triangle/hegel](https://github.com/fullscreen-triangle/hegel).

## What the staged version adds

HFQ's skeleton is what Staged HFQ keeps: queries are leaves, a step returns a verdict and a payload, refusal happens before contact, translation reports retention and amplification. The proposal's opening paragraph lists what it adds, drawn from a dozen of the author's manuscripts. It adds a *stage* that every absence-dependent quantity must name, and an *expectation* generated and frozen before anything is read. It adds *witnessing* with the letters $+$, $-$ and $a$, and *resolution* of node values by record, convention, solver or model with the basis composed by maximum. It adds *decisions* by margin against $\theta^\ast = \ln(A/\alpha)$ and *brackets* for cut quantities. Last come *views* that change the graph type with declared fibres, and *addresses* that turn subsumption into prefix comparison. Its last sentence is the design in four words: *a reasoner appears nowhere*.[^idea]

The reason for the additions is the target. HFQ federates databases, each of which is complete about what it holds. Staged HFQ is meant for knowledge graphs and for unions of a language model with a graph, where incompleteness is the expected state and where a fluent participant proposes answers that nothing has checked.

```
plan midazolam_catalysts {
  budget 300 requests
  alpha  0.05

  source   RHEA    declares {pattern, path, bind, filter, batch}  verified {pattern, bind, filter}
  source   UNIPROT declares {lookup, link, batch}
  source   EPMC    declares {lookup, count}  ground {incubation: contact, docking: derivation}
  proposer MODEL   proposes {candidates, cues, claims}

  vocab     cyp = snapshot "uniprot-human-cyp/2026-11-12" sha256:…        # 56 isoforms
  hierarchy role facet catalysis : participant < catalyst < used_catalyst
  receiver  out to dcat-ap-plus fibres {used_catalyst, catalyst} -> prov:used

  expect g = [Incubation:*]-(substrate)->[CHEBI:midazolam]
             [Incubation:*]-(used_catalyst)->[Isoform:* in cyp]

  stage s1 = candidates of g at exact depth 2 snapshot "rhea-2026-11"

  let rxns = from RHEA ask reactions_consuming("CHEBI:midazolam") within 40
  let iso  = map rxns via rhea_to_uniprot expect partial 0.6
  let obs  = from EPMC witness g with ?i in iso within 120 else fail unresolved

  rule      catalyst_to_ddi as fresh slot ddi_isoform
  constrain prefix catalysis/used_catalyst range Isoform

  decide    used_catalyst over s1 by margin                 # theta* = ln(56 / 0.05)
  resolve   km by record > convention > solver > model
  let n  =  count used_catalyst over s1                      # without 'over': refused statically
  view      obs as provenance

  emit used_catalyst relax to out with provenance, residue, controls, ground
}
```

The plan above is the explainer's worked example, with identifiers abbreviated as there.[^worked] It reads top to bottom as the language's whole pipeline. Everything above the first `let` is declaration and runs without contacting a source. The static checker then either refuses the plan, naming step, required, declared and missing capabilities, or passes it on to generate and freeze the expected graph, its candidate sets and $\theta^\ast$. The budget is allocated with lookups charged first, and only then does the stage loop begin.

### The stage, and why counting needs one

A *stage* fixes what a pass may read: its candidate set, its resolution, its depth and the snapshot of each source. Its key is a hash,

$$\kappa = H(\text{stage}, \text{plan}, \text{snapshot}, \text{resolution}, \text{receiver chain}),$$

and two answers are comparable only when their keys match. Widening or deepening produces a new key.[^stagekey]

The grammar makes the stage mandatory exactly where it is needed. The aggregates `count`, `all`, `none`, `max` and `unique` take an `over` clause, and an aggregate without one is refused before contact. The reason is a proposition from the incompleteness manuscript that the proposal adopts. Under open-world semantics without a unique-name assumption, "$x$ has at least $n$ $r$-successors" is derivable only if the counted successors are known to be pairwise distinct. The bound "at most $n$" is derivable only if the successor set is closed, and "exactly $n$" requires both.[^counting] A graph assembled from literature asserts neither. A count over the whole graph is therefore not a number about the world. A count over a declared stage is a number about that stage, with its residue (unread channels, open pairs, unresolved contacts) reported beside it.

The same reasoning removes an operator. HFQ already had no plan-level `minus`, and Staged HFQ states why: $A \setminus \varnothing = A$, so subtracting a starved step's empty result would turn a failure into a confident answer. Negation runs only where a source declares `neg`, or as `none … over` a stage.

### Generate and freeze before reading

The `expect` statement writes what an answer would look like before anything is read: a pattern with *generic referents* only, `[Incubation:*]` and `[Isoform:* in cyp]`, no individuals. The candidate set it ranges over is a `vocab` frozen as a snapshot with a digest, here the 56 human cytochrome P450 (CYP) isoforms of one protein-database release.

Two things depend on the freeze. The error bound of the decision rule below needs the number of alternatives fixed before the evidence is seen; a candidate set that grows with what is read has no such bound. And the language model is confined to it. The proposal's `proposer` declaration admits candidates, cues, claims and drafts, never values, and the static checker refuses a proposer used where a value is required. Whatever the model proposes outside a frozen vocabulary goes into a *virtual stratum* that is never an observation.[^proposer]

### Witnessing and its three letters

A `from … witness` step reads only what the step anchors, and records how each exclusion was made. It writes $+$ for an exclusion that was witnessed (a source said no), $-$ for an exclusion by absence (nothing said yes), and $a$ for both. The distinction is the one the verdict list needs later: `certified-empty` is a positive claim about a stage only when its exclusions were witnessed or a closure was declared.

Each witnessing source also carries a *ground*: what kind of sign its evidence is. The worked plan declares that an incubation in the literature is `contact` and a docking score is `derivation`. The record's ground field takes the values `symbol`, `collapsed`, `index`, `icon` and `composite`, computed once on a provenance view and then carried. The proposal also takes, from folly search, the rule that one source counts once: documents sharing an identifier or most of their text form one cluster, and a node takes one reading per cluster.[^folly]

### Resolution, and the basis composed by maximum

A value a step needs, a Michaelis constant for instance, is resolved in a declared order: `resolve km by record > convention > solver > model`. The value carries a *basis*, ordered

$$\textsf{stated} < \textsf{supplied} < \textsf{derived} < \textsf{estimated},$$

and a value computed from inputs takes the maximum of their bases. A derived quantity resting on one estimated input is estimated; absent absorbs, so a computation with an absent input yields absent rather than a number. The rule is borrowed from the circuit knowledge-graph work, where the same composition marks every node of a solved graph.[^basis]

## Deciding by margin

A discrete slot such as `used_catalyst` is decided over its stage by *margin*. Every candidate accumulates the log-likelihood its independent observations give it; the leader is published when it exceeds the runner-up by at least

$$\theta^\ast = \ln\frac{A}{\alpha},$$

where $A$ counts every alternative in the frozen catalogue and $\alpha$ is the plan's declared error rate. For the worked plan, $A = 56$ and $\alpha = 0.05$ give $\theta^\ast = \ln 1120 = 7.02$ nats.

The threshold comes from the decision core folly search uses, and its source states the guarantee. The probability that any node is ever published wrongly is at most $\alpha$, without any assumption of independence between nodes.[^core] The derivation is short. Under the true value, the likelihood ratio of a wrong alternative against the truth, accumulated one independent observation at a time, has expectation one at every step: it is a martingale. Ville's inequality bounds the probability that such a martingale *ever* reaches $e^{\theta}$ by $e^{-\theta}$, however long the reading goes on and whenever it stops. A union bound over the $A$ alternatives gives

$$P(\text{any wrong publication}) \le A\,e^{-\theta^\ast} = \alpha .$$

The word *ever* matters: the bound survives the loop's habit of stopping as soon as a margin is reached, which a fixed-sample test would not.

```aside A catalogue that grows
$\theta^\ast$ assumes the catalogue is fixed before reading. For a catalogue that grows, the same core allots node $i$ (in order of entry) an error share of $6\alpha/(\pi^2 i^2)$, whose sum over all $i$ is $\alpha$ because $\sum 1/i^2 = \pi^2/6$. Node $i$ with $A_i$ alternatives then needs $\theta_i = \ln\bigl(A_i \pi^2 i^2 / 6\alpha\bigr)$: for 56 alternatives at $\alpha = 0.05$, 7.52 nats for the first node and 12.12 for the tenth. Recomputing $\theta^\ast$ from the current size each time would not keep the guarantee, because nodes published early keep their lower thresholds.
```

The explainer's answer record shows the rule at work on one node, `used_catalyst = CYP3A5`: margin 4.97, threshold 7.02, verdict `underdetermined`, reason `margin-below-threshold`, payload `null`. It also gives an unblocker that changes the corpus: "one more independent observation of about +2 nats". The explainer calls the record's numbers illustrative. They are consistent with folly's illustrative observation model, under which a positive index-ground sentence occurs at rate 0.60 when the candidate is a true value and 0.05 when it is not. One such sentence moves the candidate against "none" by $\ln(0.60/0.05) = \ln 12 = 2.485$ nats; two give exactly 4.97; a third would give 7.46 and cross the threshold. The record's letters, `++a`, say the same in another notation.

```chart
{"caption": "The publication threshold $\\theta^\\ast = \\ln(A/\\alpha)$ against the number of alternatives in the frozen catalogue, for three error rates, and the number of positive index-ground sentences (2.485 nats each under folly's illustrative rates) needed to reach it. Click **worked plan (A = 56)**: 7.02 nats, three sentences. Brush the readings histogram at 4: a fourth independent sentence is needed from about 87 alternatives at $\\alpha = 0.05$, and from about 18 at $\\alpha = 0.01$. Click **alpha = 0.1** and **alpha = 0.01** in turn to see that the error rate shifts the line by $\\ln 10 = 2.3$ nats, less than one sentence.",
 "spec": {"version": "spectacular/v0", "data": {"url": "03-threshold.csv"},
  "fields": {"log10_alternatives": {"type": "quantitative", "title": "log₁₀ alternatives A"}, "theta": {"type": "quantitative", "title": "θ* (nats)"},
             "alpha": {"type": "nominal", "domain": ["alpha = 0.01", "alpha = 0.05", "alpha = 0.1"]}, "readings_needed": {"type": "quantitative", "title": "positive sentences needed"},
             "case": {"type": "nominal", "domain": ["sweep", "worked plan (A = 56)"]}, "alternatives": {"type": "quantitative"}},
  "layout": {"columns": 2},
  "views": [
   {"id": "t", "type": "scatter", "title": "Threshold against catalogue size", "x": "log10_alternatives", "y": "theta", "color": "alpha", "pointSize": 3, "height": 300, "span": 2},
   {"id": "a", "type": "bars", "title": "Error rate", "field": "alpha"},
   {"id": "c", "type": "bars", "title": "Case", "field": "case"},
   {"id": "r", "type": "histogram", "title": "Sentences needed", "field": "readings_needed", "bins": 4, "span": 2}]}}
```

### The stage loop, simulated

One pass of the loop runs six operations in order.[^loop] It *anchors* by predicate, restricting to the predicates the step names; counts per address prefix come free as upper bounds. It *eliminates and joins*, dropping candidates that a functional field certifies as different, so that pairs become certified, open or indiscernible. It *maps across namespaces*, recording retention and amplification and starving successors when retention falls below expectation. It *witnesses*, reading only what the step anchors. It *resolves* the values it needs. And it *decides*: by margin for a discrete slot, by bracket for a cut quantity, by an aggregate over the declared stage for anything absence-dependent. A node that is decided leaves the loop; one that has gone $r$ stages without a new independent observation closes with its status, undecided included; and when the budget is spent, the loop ends. Otherwise the stage is *widened*, with more candidates or a larger radius, or *deepened* to the next resolution inside the current cell only, so that deeper precision reads less, not more.

The book simulated the loop for the worked plan's slot: 56 yes/none nodes, two of them true values, with one new independent source read per open node per stage. It used folly's illustrative index-ground rates (positive sentence 0.60 if true and 0.05 if not; negated sentence 0.05 if true and 0.30 if not). Closure came after three idle stages as in folly's default, and the budget was twelve stages. The rates are folly's design-page figures, which its own source marks as uncalibrated; the simulation shows how the rule behaves under them, not what any literature search would find.

```chart
{"caption": "One simulated stage loop over the 56 isoform nodes: each node's margin (value over 'none', in nats) after each stage, with the thresholds at ±7.02. Click **true value** in the truth bars: the two true nodes climb by 2.485 nats per positive sentence, and one of them crosses within the budget. Click **declined**: false nodes descend by 1.79 nats per negated sentence. Click **closed undecided** to see the majority, nodes that went three stages without a new sentence and closed where they stood. Switch the rule between **readings only** (folly's rule) and **silence counted**, in which a source that says nothing about a node moves it by −0.62 nats. The book's simulation under uncalibrated illustrative rates.",
 "spec": {"version": "spectacular/v0", "data": {"url": "03-stages.csv"},
  "fields": {"stage": {"type": "quantitative"}, "margin": {"type": "quantitative", "title": "margin over 'none' (nats)"},
             "status": {"type": "nominal", "domain": ["open", "solved", "declined", "closed undecided", "closed, nothing read", "undecided at budget"]},
             "truth": {"type": "nominal", "domain": ["true value", "not a value"]}, "rule": {"type": "nominal", "domain": ["readings only", "silence counted"]},
             "observations": {"type": "quantitative", "title": "sentences read"}, "node": {"type": "nominal"}},
  "layout": {"columns": 2},
  "views": [
   {"id": "m", "type": "scatter", "title": "Margin per node and stage", "x": "stage", "y": "margin", "color": "status", "pointSize": 3, "height": 340, "span": 2},
   {"id": "r", "type": "bars", "title": "Rule", "field": "rule"},
   {"id": "t", "type": "bars", "title": "Truth", "field": "truth"},
   {"id": "s", "type": "bars", "title": "Status", "field": "status", "span": 2},
   {"id": "o", "type": "histogram", "title": "Sentences read", "field": "observations", "bins": 12, "span": 2}]}}
```

Repeated 2,000 times, the simulation gives a number the proposal's guarantee can be checked against.

| Rule | Runs with any node published wrongly | True values solved (mean of 2) | Declined | Undecided |
|---|---|---|---|---|
| readings only | 130 of 2,000 (6.5 %) | 1.72 | 9.0 | 45.2 |
| silence counted | 25 of 2,000 (1.25 %) | 1.63 | 17.0 | 37.4 |

With only positive and negated sentences entering the likelihood, the rate of wrong publications, 6.5 %, exceeds the declared $\alpha$ of 5 %. The reason is in the derivation above. Under these rates a source that names a node without reading it either way is itself evidence: it happens with probability 0.35 for a true value and 0.65 for a false one. Leaving that outcome out of the likelihood breaks the martingale on which Ville's inequality rests. For a false node the expected likelihood ratio per stage becomes $0.05 \cdot 12 + 0.30 \cdot \tfrac16 + 0.65 = 1.30$, not 1. Counting silence restores it ($0.05 \cdot 12 + 0.30 \cdot \tfrac16 + 0.65 \cdot \tfrac{0.35}{0.65} = 1$), and the wrong-publication rate falls to 1.25 %, inside the bound. The proposal's separation of witnessed exclusion ($+$) from exclusion by absence ($-$) is the place where this choice would be written down. The simulation's assumption that every open node is read by every new source is the book's simplification. Folly reads only the documents its probes return. Whether silence carries information there depends on how often a source that mentions the anchors also mentions each candidate. The calibration routine folly already has, which estimates rates per ground from labelled pairs including the `none` outcome, is the measurement that would settle it.

```chart
{"caption": "2,000 simulated stage loops per rule. Click **any node published wrongly**, then compare the two rule bars: 130 runs under **readings only**, above the 100 that $\\alpha = 0.05$ permits, against 25 under **silence counted**. Brush the undecided histogram: most nodes close undecided under both rules, which is the language reporting what twelve stages could not settle rather than guessing. The book's simulation under uncalibrated illustrative rates.",
 "spec": {"version": "spectacular/v0", "data": {"url": "03-runs.csv"},
  "fields": {"rule": {"type": "nominal", "domain": ["readings only", "silence counted"]}, "outcome": {"type": "nominal", "domain": ["no node wrong", "any node published wrongly"]},
             "wrong": {"type": "quantitative", "title": "nodes published wrongly"}, "true_values_solved": {"type": "quantitative", "title": "true values solved"},
             "declined": {"type": "quantitative", "title": "nodes declined"}, "undecided": {"type": "quantitative", "title": "nodes undecided"}, "run": {"type": "quantitative"}},
  "layout": {"columns": 2},
  "views": [
   {"id": "r", "type": "bars", "title": "Rule", "field": "rule"},
   {"id": "o", "type": "bars", "title": "Outcome", "field": "outcome"},
   {"id": "u", "type": "histogram", "title": "Undecided nodes per run", "field": "undecided", "bins": 30},
   {"id": "d", "type": "histogram", "title": "Declined nodes per run", "field": "declined", "bins": 30},
   {"id": "s", "type": "histogram", "title": "True values solved per run", "field": "true_values_solved", "bins": 3, "span": 2}]}}
```

### Brackets for quantities that are cuts

Some quantities are not chosen from a catalogue at all. A *separation* between two parts of a network, the weight that must be removed to cut one from the other, is a cut, and the proposal decides it with a bracket,

$$\sigma_{\text{low}} \le \sigma \le \sigma_{\text{up}}, \qquad \sigma_{\text{up}} - \sigma_{\text{low}} \le w(\partial),$$

where $w(\partial)$ is the weight on the stage's boundary: the edges the stage has not read. A `circuit` view merges everything outside the stage into a medium and returns the bracket, not a value. Widening the stage moves edges from the boundary into the interior and can only narrow the bracket; `bracket CUT until decided` widens until the bracket no longer straddles the decision. The explainer's lineage table is explicit that this construct was derived in the design discussion and that its proof is still to be written.[^bracket]

### Views, addresses and fibres

A `view` changes the graph type a step runs on, and each view declares what it collapses, so that the static checker can compare it with what the step distinguishes.[^views]

| View | Cheap question in it | Collapses | Check against the step |
|---|---|---|---|
| `expected` | what an answer would look like | all individuals; only generic referents | may match only as types |
| `restricted` | the candidate set | predicates the step does not name | faithful when the step has no `*` or `?` paths |
| `cells` | certified, open, indiscernible | individuals within a cell | results carry the stage key |
| `provenance` | ground verdicts | nothing on PROV predicates | refused if it drops a PROV predicate |
| `circuit` | the separation bracket | the outside, merged into the medium | returns a bracket, not a value |
| `receiver` | the published schema's view | its declared fibres | refused if the step distinguishes inside a fibre |

Hierarchies are compiled to *addresses*. The declaration `hierarchy role facet catalysis : participant < catalyst < used_catalyst` gives each class a string of digits, one per level, so that "$a$ is subsumed by $b$" becomes "$b$'s address is a prefix of $a$'s". A `constrain prefix catalysis/used_catalyst range Isoform` then runs only on the bucket that prefix selects. The construction comes from the contact-propagation manuscript. There, addresses in base 3 put a node's antecedents at $\lceil \log_3 N \rceil$ symbol operations with no traversal and no index.[^address]

The last step of the worked plan relaxes the answer to a *receiver*, the published schema it will be emitted in. The receiver `out` maps both `used_catalyst` and `catalyst` to one term of the provenance (PROV) vocabulary, `prov:used`; the two classes form a *fibre*. Relaxing truncates the address to the receiver's resolution and declares what merged. A step that distinguishes two classes inside one fibre cannot be emitted to that receiver, and the checker refuses it before contact.

```chart
{"caption": "Subsumption as prefix comparison, on the worked plan's role facet (participant < catalyst < used_catalyst) with two sibling roles, one digit per level. Each cell is an ordered pair of roles. Click **below (a under b)**: exactly the pairs where b's address is a prefix of a's. Click **merged by the receiver**: the one fibre the receiver declares, catalyst and used_catalyst, both emitted as `prov:used`; a step that tells them apart is refused for that receiver. Brush shared-prefix length to see how far apart two roles sit. The facet's two siblings are the book's illustration.",
 "spec": {"version": "spectacular/v0", "data": {"url": "03-addresses.csv"},
  "fields": {"a": {"type": "nominal", "domain": ["participant", "catalyst", "used_catalyst", "substrate", "product"]},
             "b": {"type": "nominal", "domain": ["participant", "catalyst", "used_catalyst", "substrate", "product"]},
             "relation": {"type": "nominal", "domain": ["same", "below (a under b)", "above (b under a)", "unrelated"]},
             "receiver": {"type": "nominal", "domain": ["same", "kept apart", "merged by the receiver"]},
             "relax": {"type": "nominal"}, "shared_prefix": {"type": "quantitative", "title": "shared address prefix (digits)"},
             "address_a": {"type": "nominal"}, "address_b": {"type": "nominal"}},
  "layout": {"columns": 2},
  "views": [
   {"id": "m", "type": "matrix", "title": "Role a against role b", "x": "a", "y": "b", "height": 260, "span": 2},
   {"id": "r", "type": "bars", "title": "Relation", "field": "relation"},
   {"id": "v", "type": "bars", "title": "Receiver", "field": "receiver"},
   {"id": "p", "type": "histogram", "title": "Shared prefix", "field": "shared_prefix", "bins": 4, "span": 2}]}}
```

## One ordered list of verdicts

Staged HFQ merges three verdict vocabularies into one ordered list. The first two are HFQ's six and the seven of the incompleteness manuscript (among them `control-vacuous` and `constraint-inert`, for a constraint that compiled but did no work). The second comes with the requirement that a control be able to fail. The third is the labels of the circuit knowledge graph.[^merge] The first test that holds decides:

1. The plan failed the static check: **unsupported**, naming the missing capability; blocked by the model.
2. An input is non-answered, or retention is below expectation: **starved**, naming the predecessor or the map; blocked by the corpus.
3. The budget is below the cost at this input size: **refused**, naming the shortfall; blocked by the budget.
4. Issued but not finished within budget: **exhausted**; blocked by the engine.
5. A constraint is inert, or a control cannot fail: **inert**, naming the constraint and its control.
6. A difference below the declared floor: **subfloor**.
7. Observed, but no margin reaches $\theta^\ast$, or the sources disagree: **underdetermined**, naming leader, runner-up and margin; **contested** when positions differ.
8. Nothing observed at this stage: **absent**, open, residue counted, no claim about the world.
9. Empty, with exclusions witnessed or closure declared: **certified-empty**, a positive claim at this stage.
10. Otherwise: **answered**, the only verdict with a payload.

Two rules hold over the whole list. A non-answer never carries a payload. And a non-answer names what would unblock it, changing exactly one of model, corpus, engine or budget. The incompleteness manuscript defines an unblocker in exactly those terms. It calls a blocker record actionable only if it names one.[^unblock] The blocker map is partial on purpose: `certified-empty` and `answered` have none, because nothing obstructed them.

```chart
{"caption": "All $2^9 = 512$ truth assignments of the nine ordered tests, each with the verdict the Staged HFQ order assigns. Half the space is **unsupported** and one assignment in 512 is **answered**: it requires every earlier test to fail. Click **answered** or **certified-empty** in the verdict bars and read the masked histogram: zero, since nothing else held. Click **unsupported** and brush masked conditions at 8: a plan that failed the static check while everything else was also wrong is still reported only as unsupported, because that is what must change first. The matrix crosses each verdict with what HFQ's order would say; click **differ** to see where the orders part.",
 "spec": {"version": "spectacular/v0", "data": {"url": "03-verdicts.csv"},
  "fields": {"verdict": {"type": "nominal", "domain": ["unsupported", "starved", "refused", "exhausted", "inert", "subfloor", "underdetermined", "absent", "certified-empty", "answered"]},
             "hfq_verdict": {"type": "nominal", "title": "HFQ verdict", "domain": ["starved", "unsupported", "refused", "exhausted", "empty", "answered"]},
             "blocker": {"type": "nominal", "domain": ["model", "corpus", "budget", "engine", "not fixed", "none"]},
             "orders": {"type": "nominal", "domain": ["agree", "differ"]}, "masked": {"type": "quantitative", "title": "conditions also true, masked"},
             "conditions_true": {"type": "quantitative"}, "conditions_true_n": {"type": "nominal"}, "payload": {"type": "nominal"},
             "rule": {"type": "nominal"}, "assignment": {"type": "nominal"}},
  "layout": {"columns": 2},
  "views": [
   {"id": "v", "type": "bars", "title": "Staged HFQ verdict", "field": "verdict", "span": 2},
   {"id": "b", "type": "bars", "title": "Blocker", "field": "blocker"},
   {"id": "o", "type": "bars", "title": "HFQ order", "field": "orders"},
   {"id": "m", "type": "matrix", "title": "Staged verdict against HFQ verdict", "x": "verdict", "y": "hfq_verdict", "height": 260, "span": 2},
   {"id": "h", "type": "histogram", "title": "Conditions masked by the first", "field": "masked", "bins": 9, "span": 2}]}}
```

The figure shows one change of order the proposal makes without comment in its verdict figure and returns to in its open decisions. HFQ tests starvation first and capability second; Staged HFQ tests capability first. In the 128 assignments where both hold, HFQ blames the predecessor and Staged HFQ the missing capability. Since Staged HFQ refuses an ill-capable plan statically before any step runs, a step can only be starved after the plan has passed the check. In practice the reordering therefore changes which report the plan receives rather than which step is blamed. The remaining 28 differences are the three verdicts HFQ does not have: `inert`, `subfloor` and `underdetermined`, which HFQ would report as answered or empty.

## The answer record

Every step and every decided node returns the same shape, and fields that were not measured are absent, never zero. The explainer's example, with its numbers marked as illustrative:

```
{ "node": "used_catalyst = CYP3A5",
  "verdict": "underdetermined",  "reason": "margin-below-threshold",
  "margin": 4.97, "theta": 7.02, "leader": "yes", "runner_up": "⊥",
  "payload": null,
  "unblocker": { "changes": "corpus", "need": "one more independent observation of about +2 nats" },
  "basis": "stated",  "ground": "index",  "letters": "++a",
  "address": { "p": "participant/catalyst/used_catalyst", "s": "c4f…/91a…", "o": "e07…" },
  "stage": { "key": "sha256:9f2c…", "candidates": 56, "resolution": "exact", "depth": 2,
             "snapshot": "rhea-2026-11", "receivers": ["dcat-ap-plus"] },
  "residue": { "unread_channels": 14, "open_pairs": 3, "unresolved_contacts": 2 },
  "translation": { "map": "rhea_to_uniprot", "retention": 0.82, "amplification": 1.10 },
  "route": { "id": "direct", "resolved_extent": 41 },
  "budget": { "allocated": 40, "spent": 31, "price": 0.014 },
  "controls": { "catalyst_cue": "discriminating", "range_check": "enforced" },
  "provenance": { "lowered_form": "canonical", "requests": 31 } }
```

Read field by field, the record is the whole theory of this page in one object. `verdict`, `reason` and `unblocker` are the ordered list. `margin`, `theta`, `leader` and `runner_up` are the decision rule; the runner-up `⊥` is "none". `basis`, `ground` and `letters` say what kind of evidence stands behind the value. `stage` is the key that makes the answer comparable, `residue` what the stage did not read, and `translation` and `route` HFQ's arithmetic. `budget` is the water-filling with its shadow price. `controls` is the incompleteness manuscript's requirement that a droppable constraint be accompanied by a control that could have failed. `provenance` is the canonical lowering that removes the 2-versus-397 class of defect by construction.

### Claim checking, when an answer comes first

The worked plan builds an answer from the sources. A second mode starts from an answer someone else gave, a model's or a plain search's, and checks it:

```
let ans    = from MODEL ask answer("Which CYP isoforms hydroxylate midazolam?")
let checks = check claims of ans against {EPMC, WIKIDATA, RHEA} by margin
emit checks with provenance                 # sound, not complete: no 'over' stage, so no counts
```

The model's answer supplies claims to check and nothing more. Each claim becomes a node decided by margin against the listed sources. The explainer's comment names the price of the mode: without an `over` stage there are no counts, so the result is sound but not complete. The second mode is folly search's "answers first" mode written as a plan step.[^folly]

## What is refused before contact

The static checker of HFQ refused one thing, a capability a source does not declare. The proposal's list is longer, and every item on it is decided from declarations alone:[^static2]

- a step whose required capabilities exceed what its source declares, with step, source, required, declared and missing capabilities named;
- an absence-dependent aggregate (`count`, `all`, `none`, `max`, `unique`) with no `over` stage;
- a `decide` whose candidate set is not a frozen `vocab` or an `expect`, since the error bound needs candidates fixed before reading;
- a `view` or `relax to` whose fibre merges two things the step distinguishes;
- a constraint no path carries to the emitted step, and a droppable constraint with no control that can fail (controls are generated, not written);
- a proposer used where a value is required;
- a comparison of two answers whose stage keys or snapshots differ.

```pull
A system with no refusals declines nothing, and therefore claims everything it is asked.
```

The sentence is HFQ's, from its statement of the refusal principle.[^leaves] Staged HFQ extends the list of things that can be refused. The list of claims a plan is in a position not to make grows with it.

## Where each construct comes from

The explainer traces every construct to a source document.[^lineage] HFQ supplies the plan, `let`, `from … ask`, `within`, `map via`, `expect partial` and `emit with provenance`. It also supplies static refusal, the six verdicts, blame along predecessors and the water-filling budget. Its companion on chemical catalogue querying supplies the absence of plan-level `minus` and the observation that materialising a closure launders an assumption. The incompleteness manuscript supplies the three independent predicates, `inert` and controls, blockers with unblockers, null-not-zero, `certified-empty` as a positive claim and counting's need for scoped closure. The divergence manuscript supplies routes, resolved extent and snapshots in the key. The contact-propagation manuscript and the causal knowledge graphs of the P450 work supply the query as an operator at a process, exclusion only by non-convergence, cache-free answers and addresses with prefix arithmetic. The circuit knowledge graph supplies the verdict tuple and basis by maximum. Work on asserted and refined triples supplies the letters and cells; schema admission supplies fresh and demanded slots and elimination before ranking. The propagation structure supplies the stage key, and semiotic graph verdicts supply grounds and fibres. The ontological graph generator supplies the proposer and the virtual stratum. Folly search supplies answers-first claim checking, the margin against $\theta^\ast$, frozen vocabularies and counts over filter trees. The hinde work supplies residue, purpose-driven reading and closure commitments. Subproperty chains as nests and partition and category as one come from an occupation-propagation paper. The separation bracket alone is new to the discussion that produced the proposal.

## Open decisions

The explainer lists four decisions it has not made.[^open]

**Model output: a separate stratum, or deposited into the graph?** The schematic follows the knowledge-graph generator and folly search and keeps what the model writes in a virtual stratum that is never an observation. The manuscript on models with causal knowledge graphs argues for "one graph, one record", which points the other way.

**Where `unsupported` lives.** HFQ both refuses ill-capable plans statically and keeps `unsupported` as a step verdict. The proposal does both: the plan is refused, and each offending step is reported as `unsupported`. The reordering shown in the verdict figure follows from that choice.

**Hierarchies that are not trees.** Prefix subsumption needs a tree. The grammar gives each super-chain its own facet, so a class with two parents has two addresses, and subsumption by prefix holds per facet only.

**Declared versus verified capabilities.** Over-declaration is the silent failure HFQ names. The grammar now separates the two sets, but nothing yet produces `verified` except differential testing against a reference implementation.

To these the book's re-computations add two observations, offered as questions for the design rather than as findings about a system. The retention bounds HFQ carries forward need the maps to be functional as well as injective when amplification is allowed, or they should be stated for the non-amplifying case. And the error guarantee of the margin rule holds when every outcome a source can produce enters the likelihood. Whether silence is such an outcome is a modelling decision that the letters $+$ and $-$ already give the language a place to record.

## Current state

Staged HFQ is a design proposal. The explainer is dated 17 November 2026, written from the manuscripts it names and a design discussion of 15 to 17 November. Its grammar is a sketch for discussion, and no parser, checker or executor exists. The numbers in its answer record are illustrative.[^status] Nothing on this page was run against a source, and every figure is the book's re-computation of a rule the documents state.

Its foundations are further along. HFQ itself has a manuscript with proofs, a Python compiler and executor whose sixteen validation checks hold on offline fixtures, and a browser interpreter in the [hegel](https://github.com/fullscreen-triangle/hegel) repository. It has not been run against a live endpoint, and its capability declarations are asserted rather than verified. The decision rule by margin is implemented in folly search, with observation rates its source marks as illustrative until calibrated. The incompleteness manuscript reports seventeen computational experiments of its own, and the divergence manuscript a confirmation on two local engines. What is proposed is the language that joins them. Sibling pages in this book describe [Folly](04-folly.html), the claim checker whose decision rule the proposal adopts, and two other systems in the same family, [Buhera](01-buhera.html) and [Enthalpy](02-enthalpy.html).

Like the other systems in this book, Staged HFQ is given to selected people who will use it and say where it breaks; the author can be contacted through the portfolio.

[^status]: Staged HFQ explainer (design proposal, 17 Nov 2026), header and footer: "Syntax is a sketch; nothing here is implemented"; "The answer record's numbers are illustrative. Syntax is a sketch for discussion; no parser exists."
[^script]: hegel `ckg/docs/hegel-federated-querying/hegel-federated-query.tex`, Introduction, "The script that everybody writes" (defects D1–D5) and "Why the obvious repair fails".
[^two397]: hegel-federated-query.tex, section "Structural interpolation", Observation "Two spellings, two answers" and the remark on the control and the snapshot confound (204,585 against 237,672 classes).
[^divergence]: hegel `ckg/docs/database-divergence/database-divergence.tex`, abstract and theorems on non-contradiction and extent.
[^leaves]: hegel-federated-query.tex, Introduction, "What we build instead": principles "Queries are leaves", "A step returns a verdict, not rows" and "Refusal is a first-class outcome".
[^source]: hegel-federated-query.tex, section "The source model": Observation "Heterogeneity of kind", Definitions "Capability vocabulary" and "Source", and Example "Four sources". The section also holds Remark "A dual-interface resource is two sources" and Proposition "The result model is common where the query model is not".
[^static]: hegel-federated-query.tex, Theorem "Lowering is total and faithful exactly on contained requests", Theorem "Static decidability of compilability" and Corollary "Refusal before contact". Also Proposition "The check is not conservative in the useless direction", and the caption of the capability panel.
[^honesty]: hegel-federated-query.tex, the remark on the honesty assumption in "Lowering, faithfulness, and honesty".
[^three]: hegel-federated-query.tex, "Three independent predicates", Proposition "Independence" and Remark "Only one predicate carries a clock".
[^six]: hegel-federated-query.tex, "Six verdicts" (rules R1–R6, Definition "Blocker") and "Distinguishability, and the one-bit interface": Theorem "Six-way distinguishability" and Corollary "A row-returning interface conflates at least four verdicts".
[^blame]: hegel-federated-query.tex, Proposition "Starvation is unreachable in the closed setting and reachable in the federated one"; Proposition "Blame is well defined and terminates at a non-starved step".
[^retention]: hegel-federated-query.tex, Definitions "Translation map" and "Retention", Proposition "Cardinality alone is uninformative", and the caption of the retention panel.
[^bounds]: hegel-federated-query.tex, Theorem "Retention of a chain" and Remark "Injectivity is a hypothesis of (b) and (c), not a nicety" (33.9 % and 2.0 %, $n = 5000$); the bounds panel caption describes the control as constructed injective chains.
[^pairwise]: hegel-federated-query.tex, Remark "The two bounds are far apart, and the gap is the point" and Proposition "Pairwise coverage does not determine chain coverage".
[^starvecommon]: hegel-federated-query.tex, Proposition "Starvation dominates once translation enters" and Definition "Retention check".
[^routes]: hegel-federated-query.tex, subsection "Routes may disagree without either being wrong": Theorem "Route divergence measures resolved extent", Example "Two routes, written down", and the routes panel caption (peak 20.3, collapse to 0 under totality).
[^reorder]: hegel-federated-query.tex, Theorem "Reordering does not recover translation loss" and Remark "What reordering does change".
[^alloc]: hegel-federated-query.tex, section "Budget allocation across heterogeneous sources", Definitions "Yield" and "Allocation problem", Theorem "Water-filling allocation", Corollary "Nothing is dropped by a rule", and the allocation panel caption (price 4.00 to $7.31\times10^{-3}$).
[^budgettrap]: hegel-federated-query.tex, Proposition "Sufficient total budget is not sufficient", Remarks "The consequence for planning" and "Where concavity fails"; hegel `ckg/validation-federated/plans/budget_trap.hfq`.
[^proto]: hegel-federated-query.tex, sections "A prototype" and "Validation design"; hegel `ckg/validation-federated/results/00_summary.json` (16 checks, all holding).
[^ts]: hegel commit "hfq: TypeScript interpreter in the web tool, and the page rebuilt from the paper" (4 Sep 2026).
[^idea]: Staged HFQ explainer, "The idea in one paragraph".
[^worked]: Staged HFQ explainer, "Worked plan" and Figure 1 ("The whole language").
[^stagekey]: Staged HFQ explainer, "The stage loop" and Figure 1 (stage key).
[^counting]: hegel `ckg/docs/graph-incompleteness-expectation/graph-incompleteness-expectation.tex`, Proposition "Two requirements, one aggregate" and Remark "The tempting check is wrong in the hiding direction".
[^proposer]: Staged HFQ explainer, "Grammar" (`proposer … proposes`, "never values"; `vocab … snapshot`; `expect`, "generic referents only") and "What is refused before contact".
[^folly]: folly search, `python/README.md`, "What a search does" and "Rules the code keeps"; `python/src/folly/provenance.py`, module docstring; `python/src/folly/observe.py`, the `ILLUSTRATIVE` rates and their note "not calibrated".
[^basis]: Staged HFQ explainer, "The answer record" (basis order, "composed by max") and Figure 2 ("Basis = max over inputs; absent absorbs"); lineage table, row "circuit_kg".
[^core]: The decision core folly search calls, `status.py`: `assess` (margin of leader over runner-up against the threshold) and `growing_threshold`. Also `error_bound` and `catalogue_threshold` ("the probability that any node is ever published wrongly is at most alpha, without any assumption of independence between nodes").
[^loop]: Staged HFQ explainer, Figure 2 ("One stage") and its caption.
[^bracket]: Staged HFQ explainer, Figure 2 (cut quantity), "Graph types per stage" (`circuit`), and the lineage table's last row: "derived in this discussion; proof still to be written".
[^views]: Staged HFQ explainer, "Graph types per stage".
[^address]: hegel `ckg/docs/circuit-ckg-contact-propagation/circuit-ckg-contact-propagation.tex`, abstract (base-3 addresses, ancestry as prefix, $\lceil \log_3 N \rceil$ symbol operations).
[^merge]: Staged HFQ explainer, "Verdicts, in order", Figure 3 and its caption; graph-incompleteness-expectation.tex, Definition "Verdict" (seven labels) and section "Vacuity".
[^unblock]: graph-incompleteness-expectation.tex, Definitions "Blocker" and "Unblocking".
[^static2]: Staged HFQ explainer, "What is refused before contact".
[^lineage]: Staged HFQ explainer, "Where each construct comes from".
[^open]: Staged HFQ explainer, "Open decisions".

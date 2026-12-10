+++
title = "The rule travels"
dek = "Within two days of the geocoder, two older catalogues took its rule: one publishes the grip of a road only where a probe vehicle used all of it, the other computes the cost a firm's ledger cannot see. The race stayed undecided; the way of deciding spread."
part = "outgrew"
repos = ["mobility-dcat-ap-plus-road", "dcat-ap-plus-finance", "geodcat-ap-plus-consumer"]
+++

The geocoder was never really about a race. Its decision rule is to publish a value only when two sources that share nothing agree, and to name every other state with its reason. The rule had been written in October for the distance a runner covers in ten seconds, and was applied in December to the instant a camera started recording. In the early hours of 8 December 2026 it was applied twice more, to questions that have nothing to do with sprinting.

At 02:52 that morning a catalogue of road-surface conditions learned by probe vehicles gained a part called *placement*, which decides whether a vehicle's pass was on the road it says it was on. Its specification names its source: this is the corroboration rule of geodcat-ap-plus-consumer, written for a node with a candidate set and `none`.[^pl] At 03:11 a catalogue that computes the cost of firms from a provenance record of an economy gained a section on *where and when* an activity took place. The place is checked against position fixes and against shadow bearings tested with the same solar ephemeris as the geocoder. That catalogue does not name the geocoder. The dependence is one of content and timing: the same ephemeris, the same shadow test, the same counting of independent sensors, on the same night.[^fplaces]

Both catalogues existed before the geocoder. Both had already built their own ways of deciding under uncertainty. What they took from the race work was a specific discipline about *independence*. This chapter follows both, because each shows the rule in a setting where its consequences are sharper than in a stadium.

```chart
{"caption": "The repositories of this part on one calendar (days from 1 October 2026). Long bars are each repository's active span, from first to last commit; short ones are single events. Click **event** in the bars: the geocoding schema on 2 December, the engine and the two readers on 6 December, star clocks on the 7th, and on the 8th the road's placement and finance's places within twenty minutes of each other. Click a **repository** to see its own history.",
 "spec": {"version": "spectacular/v0", "data": {"url": "20-timeline.csv"},
  "fields": {"start_day": {"type": "quantitative", "title": "days from 1 October 2026"}, "end_day": {"type": "quantitative", "title": "end"},
             "repository": {"type": "nominal"}, "kind": {"type": "nominal", "domain": ["active span", "event"]}, "event": {"type": "nominal"}},
  "layout": {"columns": 2},
  "views": [
   {"id": "iv", "type": "interval", "title": "Spans and events", "low": "start_day", "high": "end_day", "label": "repository", "color": "kind", "height": 300, "span": 2},
   {"id": "k", "type": "bars", "title": "Kind", "field": "kind"},
   {"id": "e", "type": "bars", "title": "Event", "field": "event"}]}}
```

```chart
{"caption": "Who took what from whom. Each arc is one relation recorded in the repositories (a citation, a reuse, a shared design); the finance edge is inferred from shared content and timing, since that catalogue does not cite the geocoder. Click **geodcat-ap-plus-consumer** to see every arc that touches it: everything in this part of the book either feeds it or takes from it. Click a relation in the bars to read it.",
 "spec": {"version": "spectacular/v0", "data": {"url": "20-lineage.csv"},
  "fields": {"source": {"type": "nominal"}, "target": {"type": "nominal"}, "relation": {"type": "nominal"}, "date": {"type": "nominal"}},
  "layout": {"columns": 2},
  "views": [
   {"id": "arc", "type": "arc", "title": "One idea, several repositories", "source": "source", "target": "target", "height": 320, "span": 2},
   {"id": "rel", "type": "bars", "title": "Relation", "field": "relation"},
   {"id": "d", "type": "bars", "title": "Date", "field": "date"}]}}
```

## A vehicle measures friction only where it uses all of it

**mobility-dcat-ap-plus-road** was begun in the programme's work on autonomous vehicles on 22 October 2026. It publishes road-surface condition (the band of tyre–road friction a segment lies in, and the surface it carries) learned by vehicles that drive over it. The condition is described as a release in the mobilityDCAT-AP vocabulary.[^road] Its central idea is a sentence from its README: a vehicle measures the friction of a road only where it uses all of it.

The friction coefficient $\mu$ of a road is the largest ratio of horizontal to vertical force a tyre can transmit before it slides. A car's accelerometers measure the force it is *using*: the used friction is

$$\mu_\text{used} = \frac{\sqrt{a_x^2 + a_y^2}}{g_\text{eff}},$$

with $a_x$ and $a_y$ the longitudinal and lateral accelerations and $g_\text{eff}$ the effective gravity (plain $g$ for a road car; with aerodynamic downforce added for a racing car). Driving gently on dry asphalt, a car uses a friction of 0.1 or 0.2 on a road that offers 0.9. The reading says nothing about the road except that it offers *at least* 0.2.

At every instant some limit binds the vehicle's motion. The catalogue names five. They are **power** (the engine is at full output), **drag** (air resistance has absorbed the power) and **grip** (the tyres are at the peak of their force curve). The others are a **mechanical** limit of an actuator such as the brakes, and **intent**, the commanded motion itself, which is what binds almost all the time on public roads. A sixth candidate, `none`, covers an interval that no declared limit explains, such as full throttle with full brake. The catalogue decides, interval by interval, which limit bound, from per-sample features. The features are throttle and brake fractions, the tyre slip as a fraction of the slip at peak friction, and the share of rated power going into acceleration. Only where **grip** is shown to bind does the used friction *equal* the road's friction. Everywhere else it is a lower bound.[^bc]

The physics of the tyre shows why the slip feature carries the decision. A tyre transmits force by deforming and slipping slightly against the road. Force rises with slip, peaks, and then falls as the contact patch begins to slide. A widely used empirical description, the "magic formula", writes the force coefficient as $\mu(s) = D\sin\{C\arctan[Bs - E(Bs - \arctan Bs)]\}$, with $D$ the peak. The book's figure uses it to generate synthetic samples on three surfaces, under the three limits that matter here.

```chart
{"caption": "Synthetic probe-vehicle samples on three surfaces (peak friction 0.95, 0.55, 0.25), generated from a magic-formula tyre curve: used friction against slip as a fraction of the slip at peak. Click **grip** in the limit bars: the samples sit at each surface's peak, and used friction reads the road. Click **commanded motion**: small slips, used friction far below the peak on every surface, a lower bound only. Click **packed snow** and then **dry asphalt** with **power** selected: on snow the engine reaches the limit, on asphalt it does not. Model, not vehicle data.",
 "spec": {"version": "spectacular/v0", "data": {"url": "20-friction.csv"},
  "fields": {"slip_over_peak": {"type": "quantitative", "title": "slip / slip at peak"}, "used_friction": {"type": "quantitative", "title": "used friction"},
             "binding_limit": {"type": "nominal", "title": "binding limit", "domain": ["commanded motion", "power", "grip"]},
             "surface": {"type": "nominal", "domain": ["dry asphalt", "wet asphalt", "packed snow"]}},
  "layout": {"columns": 2},
  "views": [
   {"id": "curve", "type": "scatter", "title": "Used friction against slip", "x": "slip_over_peak", "y": "used_friction", "color": "surface", "pointSize": 2.5, "height": 340, "span": 2},
   {"id": "lim", "type": "bars", "title": "Binding limit", "field": "binding_limit"},
   {"id": "surf", "type": "bars", "title": "Surface", "field": "surface"},
   {"id": "mu", "type": "histogram", "title": "Used friction", "field": "used_friction", "bins": 60, "span": 2}]}}
```

Each at-limit reading becomes a friction estimate with an uncertainty that never falls to zero. The uncertainty combines the acceleration noise averaged over the interval with a declared spread of 0.02 for how closely the friction in use at the limit approaches the true peak. Readings from other limits become lower bounds. The catalogue then decides a segment's **grip level** among five bands, whose boundaries it declares as schema annotations and does not take from any standard. The bands are very low (below 0.15: ice), low (0.15 to 0.30: packed snow, deep mud) and reduced (0.30 to 0.45: wet earth, sand, loose gravel). Above them lie fair (0.45 to 0.60: wet asphalt, gravel) and good (0.60 and above: dry paved surfaces).[^grip]

## Deciding against "none of these"

The road catalogue's decision rule predates the geocoder's arrival and is worth stating on its own, because it answers a question the geocoder's rule leaves implicit: how much evidence is *enough*?[^nodes]

Every node, such as a segment's grip level, has a finite set of candidates, and the set always includes `none`. Each candidate has a log-likelihood given the observations. The **leader** is the candidate with the highest; the **margin** is its lead in log-likelihood over the best alternative. A node is published only when its margin reaches a threshold $\theta$:

| Status | When | Publishes |
|---|---|---|
| assumed | no observations | nothing |
| undecided | observations, margin below $\theta$ | nothing; the leader is kept in a status cube |
| declined | margin at least $\theta$, leader `none` | nothing |
| solved | margin at least $\theta$, leader a candidate | the leader |

The threshold comes from a theorem about gambling. Suppose the observations really follow the true candidate's likelihood. Then the ratio of the true candidate's likelihood to any other's, updated observation by observation, is a non-negative martingale with expected value one: a fair game. **Ville's inequality** says that a non-negative martingale starting at one ever rises to $1/\epsilon$ with probability at most $\epsilon$. Turned round, the probability that the truth *ever* falls behind a particular alternative by $\theta$ nats is at most $e^{-\theta}$, however long the observations go on and however often the node is checked. A wrong decision needs the truth to fall that far behind *some* alternative. With $A$ alternatives across a whole release (the sum over nodes of the number of candidates less one), the union bound gives

$$P(\text{any wrong decision in the release}) \le A\,e^{-\theta}, \qquad \theta = \ln\frac{A}{\alpha} \ \Rightarrow\ P \le \alpha.$$

The README's example release has 1016 alternatives; at $\alpha = 0.05$ the threshold is $\ln(1016/0.05) = 9.92$ nats. A leader must be about twenty thousand times likelier than its best rival.

```chart
{"caption": "The threshold $\\theta = \\ln(A/\\alpha)$ against the number of alternatives in a release, for three error budgets. It grows only logarithmically: a release ten times larger needs 2.3 nats more. Brush the number of alternatives around 1000 (log₁₀ ≈ 3): the README's release of 1016 at α = 0.05 needs 9.92 nats. Click **alpha = 0.01**: every threshold rises by ln 5 ≈ 1.6 nats.",
 "spec": {"version": "spectacular/v0", "data": {"url": "20-threshold.csv"},
  "fields": {"log10_alternatives": {"type": "quantitative", "title": "log₁₀ alternatives"}, "theta_nats": {"type": "quantitative", "title": "threshold (nats)"},
             "alpha": {"type": "nominal", "title": "error budget"}},
  "layout": {"columns": 2},
  "views": [
   {"id": "th", "type": "scatter", "title": "Threshold against release size", "x": "log10_alternatives", "y": "theta_nats", "color": "alpha", "pointSize": 3, "height": 300, "span": 2},
   {"id": "a", "type": "bars", "title": "Error budget", "field": "alpha"},
   {"id": "lg", "type": "histogram", "title": "Release size", "field": "log10_alternatives", "bins": 30}]}}
```

Two refinements complete the rule. A release is a **closed** catalogue, so that $A$ is fixed; a growing stream with a spending rule would, the specification notes, eventually stop publishing anything. And one source that reports adaptively, a faulty or hostile vehicle, can make a margin as large as it likes. With $f$ faulty sources tolerated, a node needs $3f + 1$ independent sources and uses a **robust margin**: the leader must lead on every subset that omits up to $f$ of them.

### Boundaries stay undecided, and bounds are one-sided

Under a grip band from $a$ to $b$, the segment's friction is taken as uniform on the band, and the readings are integrated over it. The product of the readings' normal densities reduces exactly to a constant times a normal density in the pooled mean. The likelihood of a band is therefore, up to that constant, the probability mass the pooled estimate puts inside the band, divided by the band's width.[^grip] Three properties follow, and the catalogue states each.

**Unbounded evidence.** As readings accumulate, the pooled estimate narrows as $1/\sqrt n$ and the likelihood of every band that does not contain the true friction falls without limit. A segment whose friction is not on a boundary is eventually solved.

**Boundaries stay undecided.** A friction sitting exactly on a boundary splits its likelihood between two bands, and the margin hovers near zero for ever. The specification calls this the correct outcome, not a defect. A road with friction 0.60 is neither "fair" nor "good", and no number of readings should make it one.

**Bounds are one-sided.** Lower bounds can exclude the bands below them and so solve "good", but never "very low". A vehicle that never reaches the limit can show a road is not slippery; it cannot show that it is.

```chart
{"caption": "A segment's grip-level margin as at-limit readings accumulate (each with uncertainty 0.06), for four true frictions and three random runs each; the threshold is 9.92 nats. Click **0.80, inside 'good'**: every run crosses the threshold within 7–9 readings. **0.52, inside 'fair'**: 9–15. **0.63, near a boundary**: 31 to 82 readings, depending on luck. **0.60, on the boundary**: the margin never leaves the floor, and the node is never solved. Synthetic readings; the book's computation of the stated likelihood.",
 "spec": {"version": "spectacular/v0", "data": {"url": "20-grip.csv"},
  "fields": {"readings": {"type": "quantitative", "title": "at-limit readings"}, "margin_nats": {"type": "quantitative", "title": "margin (nats)"},
             "true_friction": {"type": "nominal", "title": "true friction", "domain": ["0.80, inside 'good'", "0.52, inside 'fair'", "0.63, near a boundary", "0.60, on the boundary"]},
             "run": {"type": "nominal"}, "leader": {"type": "nominal"}},
  "layout": {"columns": 2},
  "views": [
   {"id": "m", "type": "scatter", "title": "Margin against readings", "x": "readings", "y": "margin_nats", "color": "true_friction", "pointSize": 2, "height": 340, "span": 2},
   {"id": "tf", "type": "bars", "title": "True friction", "field": "true_friction"},
   {"id": "ld", "type": "bars", "title": "Leader", "field": "leader"}]}}
```

## Placement: the geocoder's rule on the road

Everything above assumes that a vehicle's readings belong to the segment it says it drove. That is itself a claim, and on 8 December it became a node.[^pl]

A traversal states the segment it used, and its readings become friction readings of that segment. A pass cut to the wrong segment puts one road's friction on another. The traversal may carry two observations of where it was, from two sensors that share nothing: the **satellite receiver**, giving positions, and the **wheel odometer**, giving the distance travelled. Each can be wrong in a way it cannot see itself. A receiver in multipath, its signals bouncing off buildings, reports a confident position on the next road. An odometer reports the right length on *any* road of that length.

The placement node has two candidates, `on` (the pass was on the segment it names) and `none` (it was near, within a few corridors, but not on it). Under `on`, a fix lies across the centreline with a spread set by its accuracy and the road's half-width, anywhere along the segment. The odometer's distance matches the segment's length within its uncertainty plus a per cent. Under `none`, fixes spread over a corridor of hundreds of metres and the distance is unrelated to the segment's length. The parameters (a half-width of 5 m, a corridor of 500 m, a length uncertainty of 1 %) are declared and marked provisional until calibrated.

The decision is where the geocoder enters. A lead that reaches the threshold is accepted only when *both* sensors observed the node and *each one's own lead* names the same leader with a positive margin; otherwise the node is undecided. The specification labels the rule `PL1`. Corroboration only ever withholds a status the plain rule would give, so the release's error bound still holds. Readings from a traversal whose placement is declined or undecided reach no segment: the vehicle's intervals are still decided, because the binding limit is the vehicle's, but none of its friction bears on any road.

The specification ends with the case the rule cannot settle. Consider a segment that runs beside another of the same length within a fix's accuracy, such as a dual carriageway or the two directions of a motorway. These two sensors cannot place it, because both sensors give the same answer on both roads. A third sensor that shares nothing with the other two, a heading or a lane camera, would be needed. It is the same situation as the race: two sensors that agree are not enough when they cannot tell the alternatives apart.

## Where and when an activity happened

**dcat-ap-plus-finance** was begun on 10 November 2026 in the programme's economics work. It extends the European data-catalogue profile to *compute* what it catalogues: the cost of every firm in every dimension (money, emissions, the time of persons) from a provenance record of the economy's activities.[^fin] Records of an economy say where and when activities took place: a market licence names a square and a day, an invoice a venue and an afternoon. A cost or a levy rarely depends on the point itself, but on the region the point lies in, such as the district whose rate applies. So the extension decides regions, not points. Its section on places, written on the night the road catalogue took the geocoder's rule, carries the rule furthest from its origin.[^fplaces]

The candidates are the **declared regions** and **outside** all of them. A record's **place claim** is a point, a radius and a window. The evidence is rows from declared sensors: a satellite-navigation log or a card terminal's site gives a position with an accuracy $\sigma$; a photograph gives a shadow bearing. A position row **excludes** every region that its cap of radius $k\sigma$ misses, with $k = 3$ by default.

Then comes the step that makes the counting honest. Rows are not independent merely because they are many: two fixes from one phone, or from a phone and a tractor logged by the same account, fail together. Each sensor may declare what it depends on (a clock, a device, an account), and two rows are **linked** when the ancestries of their sensors meet. A **source** is a class of rows under the closure of linkage. Many rows that share an ancestor are one source.

A region is **ruled out** when at least $m$ independent sources exclude it, with $m$ the least integer for which

$$\binom{N}{m}\,u^m \le \alpha, \qquad u = p + e^{-k^2/2},$$

where $N$ is the number of working sources (at least a declared $N_0 = 4$) and $p$ bounds the probability that a source is faulty. The term $e^{-k^2/2}$ is the probability that a working source's error exceeds $k\sigma$ (for an isotropic normal error, about 1.1 % at $k = 3$). The proof is one line of the union bound. The true region is ruled out only if some $m$ of the sources all wrongly exclude it, and there are $\binom{N}{m}$ such sets, each with probability at most $u^m$. With the defaults ($k = 3$, $p = 0.01$, $\alpha = 0.01$) $u$ is 2.1 % and $m = 2$: two independent sources must agree that a region is impossible. A single source can never rule anything out.

```chart
{"caption": "The least number of independent sources $m$ that must exclude a region before it is ruled out, $\\binom{N}{m}u^m \\le 0.01$, against the number of sources $N$, for five cap multiples $k$ and four fault bounds $p$. Click **p = 0.01** and **k = 3**, the defaults: $m = 2$ for 2 to 7 sources, 3 from 8 sources on, and no margin at all for a single source. Click **p = 0.05**: the margin rises to 3 and more as sources multiply, because more sources give more chances for faults to coincide. Click **no margin** to see when a decision is impossible.",
 "spec": {"version": "spectacular/v0", "data": {"url": "20-margin.csv"},
  "fields": {"sources": {"type": "quantitative", "title": "sources N"}, "margin_m": {"type": "quantitative", "title": "margin m"},
             "radius_multiple": {"type": "nominal", "title": "cap multiple k"}, "fault_bound": {"type": "nominal", "title": "fault bound p"},
             "decidable": {"type": "nominal"}, "u": {"type": "quantitative", "title": "u = p + exp(−k²/2)"}},
  "layout": {"columns": 2},
  "views": [
   {"id": "m", "type": "scatter", "title": "Margin against sources", "x": "sources", "y": "margin_m", "color": "radius_multiple", "pointSize": 6, "height": 300, "span": 2},
   {"id": "p", "type": "bars", "title": "Fault bound", "field": "fault_bound"},
   {"id": "k", "type": "bars", "title": "Cap multiple", "field": "radius_multiple"},
   {"id": "d", "type": "bars", "title": "Decidable?", "field": "decidable"},
   {"id": "u", "type": "histogram", "title": "u", "field": "u", "bins": 30}]}}
```

The extension proves the properties that make this usable. The chance that the true region is ruled out, and so the chance that a decided region is wrong, is at most $\alpha$, whatever a faulty source reports. Adding an independent source never brings a ruled-out region back: evidence only rules out, and a decided region either stays decided or becomes contested, but is never replaced by another. The **standing** of the claim is then *corroborated* (the region is decided and the claim names it), *refuted* or *assumed*. A claim is refuted when the region is decided and the claim does not name it, or when no candidate the claim names is left.

Shadows enter through the same solar ephemeris and the same test as the geocoder's. A bearing is consistent when some instant of the window puts the sun at least 2° up with its azimuth plus 180° inside the bearing band widened by 1°. The extension evaluates the sun every 60 s and lets the shadow sweep the shorter arc between consecutive instants, and proves that no shadow the sun actually cast is ever judged inconsistent. It adds the remark quoted in Chapter 18, that a shadow never corroborates a window, and draws its consequence. The window can be refuted, by shadows from $m$ independent cameras that no instant of it could cast, but never confirmed.

In the extension's synthetic validation, activities half a kilometre inside a border were placed in the right region in 98.5 % of cases with two sources and in all cases with four.[^e9]

## The cost a ledger cannot see

The region matters to the finance extension because it sets a rate, and rates set costs. The cost model is the part of the extension that the place check serves, and it shows why the decision discipline matters in economics as much as in a stadium.

The input is a provenance record: activities, the firms and persons who carried them out, and the qualified usages by which one activity drew on another's output. Write $v(a)$ for the **direct** cost of activity $a$ in one dimension (euros, kilograms of emissions, hours), and $M[a, b]$ for the share of $b$'s output that $a$ used. The **embodied** cost of an activity is its direct cost plus the embodied cost of the shares it used:

$$E = v + M E.$$

When the matrix is **productive** (its spectral radius below one, which the extension tests component by component of the activity graph), the solution is the Neumann series

$$E = \sum_{k \ge 0} M^k v = v + Mv + M^2 v + \cdots,$$

each term one tier further up the supply chain. Embodied cost is conserved: the cost embodied in everything that leaves the recorded economy equals the sum of all direct costs, an identity every run checks first.[^fcost]

A firm's statement has five figures. **Own** is the direct cost of its activities. **Upstream** is the cost embodied in what it used from other firms, through every tier. **Gate** is their sum, and equals the cost embodied in what the firm hands on. **Downstream** is the direct cost of activities of persons and public bodies, attributed to the firm by a kernel. **True** is gate plus downstream: what the firm's existence costs.

A real firm does not see its true cost. It sees what its suppliers tell it, and its suppliers see what theirs tell them, to some depth. The extension defines **ledger**$_r$, what a firm sees if it traces its suppliers $r$ tiers deep, by truncating the series after $r$ terms, and **hidden**$_r$ = true − ledger$_r$. It then proves an exact expression for the hidden part:

$$\mathrm{hidden}_r(f) = \sum_{a \in S} \sum_{b \notin S} M[a, b]\,\bigl(M^r E\bigr)(b) + \mathrm{downstream}(f),$$

with $S$ the firm's activities. Because every term is non-decreasing in the inputs, the interval of the hidden cost is computed from the two endpoint systems directly, never as the difference of two intervals, which would overstate its width.

Two results delimit what supplier questionnaires can achieve. If the economy's matrix has a certificate $\theta < 1$ (a bound on how much each tier passes on), the hidden part decays geometrically, as $\theta^r$. But the **non-locality theorem** shows that no fixed depth suffices for every economy. For every depth $r$ there is a well-formed, productive economy in which a firm's true cost is positive and its ledger at depth $r$ is zero. The construction is a chain of firms, each using the whole output of the next, with the only direct cost $r + 1$ tiers up. True cost, the manuscript concludes, is a property of the whole graph.

```chart
{"caption": "The share of a firm's true cost that a ledger $r$ tiers deep cannot see, for twelve firms in each of three random synthetic economies (40 activities, each output used by three others, spectral radius 0.3, 0.6 and 0.85) and for the non-locality chain. Click **spectral radius 0.3**: by two tiers nearly everything is visible. Click **0.85**: a fifth of the cost is still hidden eight tiers deep. Click a **chain** economy: the ledger sees nothing at all until it reaches the tier where the cost sits, then everything. Synthetic economies; the Neumann series computed exactly.",
 "spec": {"version": "spectacular/v0", "data": {"url": "20-hidden.csv"},
  "fields": {"ledger_depth": {"type": "quantitative", "title": "ledger depth r (tiers)"}, "hidden_share": {"type": "quantitative", "title": "hidden share of true cost"},
             "economy": {"type": "nominal", "domain": ["spectral radius 0.3", "spectral radius 0.6", "spectral radius 0.85", "chain, all cost 3 tiers up", "chain, all cost 6 tiers up", "chain, all cost 9 tiers up"]},
             "firm": {"type": "nominal"}},
  "layout": {"columns": 2},
  "views": [
   {"id": "h", "type": "scatter", "title": "Hidden share against ledger depth", "x": "ledger_depth", "y": "hidden_share", "color": "economy", "pointSize": 4, "height": 340, "span": 2},
   {"id": "e", "type": "bars", "title": "Economy", "field": "economy"},
   {"id": "s", "type": "histogram", "title": "Hidden share", "field": "hidden_share", "bins": 40}]}}
```

The extension's synthetic billboard economy shows the result at the scale of one firm. Its firms are a power utility, a steel mill, paint, lighting and sign makers, an advertising operator, a television manufacturer, a data centre and a social-media platform. For the sign maker, own emissions are 60 tonnes and upstream emissions between 159 and 188 tonnes. A ledger at the default depth sees 209 to 236 tonnes of a true 219 to 248. The hidden part is 10.3 to 12.3 tonnes, computed directly as an interval.[^bill] Every figure carries its interval, its status, the assumed inputs it rests on and the provenance of the run that produced it. No reasoner is involved. Cost is not monotone in the evidence, since one more supplier changes every figure downstream of it, so it is computed by a certified solver and the output validated against constraint shapes.

## One family of rules

Set side by side, the repositories of this part decide in one family of ways.

| Repository | What is decided | The rule | States |
|---|---|---|---|
| geodcat-ap-plus-consumer | a distance run; the instant a recording began | a maximal clique of overlapping bands containing two members with disjoint sensor sets; the value is their intersection | solved, undecided, assumed; corroborating, declined, open |
| geocoder verdict | a claimed place and time | consistent if solved within the window; contradicted if solved outside it, or excluded by two disjoint systems that each searched it all | consistent, contradicted, undecided |
| kage | a physical constraint on one recording | three independent instruments to corroborate; any conflicting reading contests | corroborated, contested, undetermined |
| mobility-dcat-ap-plus-road | a segment's grip; a pass's placement | a margin of $\ln(A/\alpha)$ against every alternative, `none` included; placement also needs two sensor-disjoint leads | solved, undecided, declined, assumed |
| dcat-ap-plus-finance | the region of an activity; a claimed window | a region ruled out by $m$ independent sources; shadows only refute | corroborated, refuted, assumed |

What they share is more than a technique. Each publishes a value only when independent evidence supports it, with independence defined physically, by sensors that share nothing, rather than counted from the number of rows. Each gives every other state a name and a reason, so that "not decided" carries information instead of hiding it. Each keeps its outliers, declined with a margin, rather than deleting them. And each is candid about the same blind spot: an error common to every source is invisible to a rule that looks for disagreement. The geocoder's manuscript proves it as a property; the finance extension builds the ancestry of sensors precisely so that sources which would fail together count once.

The race that started this is still undecided. Its verdict waits, as Chapter 18 set out, for a frequency record of the Continental European grid for ten minutes of an August evening in 2009. It also waits for a broadcast's sound that was never re-encoded, for a flight track over the Olympiastadion, for one camera whose frame rate and shutter are known. Those requests close the book. The attempt to answer them left behind a way of saying exactly how much a recording, a road or a ledger can be trusted to tell, and of declining, with reasons, to say more.

```pull
The race is still undecided. What outgrew it is a way of declining, with reasons, to say more than the evidence allows.
```

[^pl]: mobility-dcat-ap-plus-road `docs/specification/16-placement.md` ("This is the corroboration rule of geodcat-ap-plus-consumer…"); commit of 8 December 2026, 02:52.
[^fplaces]: dcat-ap-plus-finance `docs/dcat-ap-plus-finance/dcat-ap-plus-finance.tex`, subsection "Where and when: the region of an activity"; commit of 8 December 2026, 03:11. The link to the geocoder is inferred from shared content and timing; the manuscript does not cite it.
[^road]: mobility-dcat-ap-plus-road `README.md` and `docs/idea.md`.
[^bc]: mobility-dcat-ap-plus-road `docs/specification/04-constraint.md`. The tyre curve in the figure is the book's illustration, not the catalogue's model.
[^grip]: mobility-dcat-ap-plus-road `docs/specification/05-grip.md` (bands, likelihood, properties).
[^nodes]: mobility-dcat-ap-plus-road `docs/specification/03-nodes.md` (statuses, the bound, fault tolerance, rules `ND1`–`ND8`); `README.md` example (1016 alternatives, threshold 9.92 nats).
[^fin]: dcat-ap-plus-finance `README.md`.
[^e9]: dcat-ap-plus-finance, validation experiment E9 (`validation/results/`), synthetic.
[^fcost]: dcat-ap-plus-finance `docs/dcat-ap-plus-finance/dcat-ap-plus-finance.tex`: Definition "Productivity, embodied cost, upstream closure"; Theorems "Component criterion", "Neumann series and support", "Conservation"; Definition "Cost statement"; Theorem "Hidden cost", Corollary "Geometric decay", Theorem "Non-locality".
[^bill]: dcat-ap-plus-finance `README.md`, quick start (the synthetic billboard economy, firm `screens`, dimension emissions).

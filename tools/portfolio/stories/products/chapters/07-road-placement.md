+++
title = "Road placement"
tagline = "Decides whether a vehicle's pass was on the road segment it names."
division = "industry"
label = "Road-condition data"
field = "Road-condition data"
family = "recordings"
card = "Decides whether a vehicle's pass was on the road segment it names, publishing a placement only when satellite fixes and the wheel odometer, which share nothing, each favour it."
dek = "A road-condition catalogue learns friction from cars that drive over a segment, and a pass cut to the wrong segment puts one road's grip on another. Its placement node checks the cut with two sensors that cannot see their own errors, and withholds the pass when they disagree."
+++

A probe vehicle drives over a road, and its accelerometers, wheel speeds and engine data say how much friction it used. A catalogue that publishes road-surface condition from such passes rests on an assumption it rarely states: that each pass happened on the road it is filed under. Map matching, the step that cuts a vehicle's track into passes over named segments, is done by the vehicle's software before the catalogue sees anything. If it is wrong, the friction of a wet slip road is published as the friction of the dry motorway beside it.

**mobility-dcat-ap-plus-road**, the catalogue of road-surface condition in the programme's work on autonomous vehicles, made that assumption checkable on 8 December 2026. A traversal may now carry two observations of where it was: position fixes from the satellite receiver, and the distance travelled by the wheel odometer. Its **placement** is a node with two candidates, decided like every other node of a release against a threshold that bounds the probability of any wrong value. And it is decided by a rule that came from a different catalogue: a placement is published only when the two sensors, which share nothing, *each* favour the same answer.[^spec]

The sprint book tells how that rule travelled from the geocoder of a sprinter's recordings to this catalogue in one night, in [The rule travels](../sprint/20-the-rule-travels.html), and explains the catalogue's friction model and its threshold there. This page takes the placement node apart. It covers its likelihoods, what each sensor can and cannot see, how often it decides correctly and wrongly in simulation, and the one situation in which it decides wrongly with confidence.

| Result | Value | Source |
|---|---|---|
| Passes on the segment solved with 3 fixes and the odometer | 99.9 %, none declined | explainer simulation; book re-computation 99.9 % |
| Passes on a parallel road of another length declined | 100 % | explainer simulation; book re-computation 100 % |
| Decisions from one sensor alone | 0: always undecided | rule PL1; simulation |
| Passes on a same-length road 10 m away solved, wrongly | 99.9 % | explainer simulation; book re-computation 99.75 % |

## Why the reader cannot simply trust the cut

The catalogue's README states its central idea in one sentence: a vehicle measures the friction of a road only where it uses all of it. It decides, interval by interval, which limit bound the vehicle (power, drag, grip, an actuator, or the commanded motion). It reads friction only where grip is shown to bind, and decides each segment's grip level among five bands. Every value is published only when it leads every alternative, `none` included, by a threshold.[^readme] The decisions are careful about everything except where the readings came from. A rule of the vehicle specification (VE3) asks the writer of a traversal to cut it to one segment by map matching; a pass that matches no segment is not a traversal. Until placement existed, the reader could not check that obligation, only rely on it.[^ve]

Two sensors are available to check it, and each fails in a way it cannot detect itself. The specification names the failures. A receiver in multipath, its signals reflected off buildings or a cutting, reports a confident position on the next road. An odometer reports the right length on any road of that length. The two share nothing: one listens to satellites, the other counts wheel revolutions. Each can be wrong in a way the other can see, and the placement rule is built on exactly that.

## The node and its likelihoods

The placement node of a traversal has the candidates `on`, the pass was on the segment it names, and `none`, the pass was near the segment, within a few corridors, but not on it.[^spec] Every fix is converted into two numbers relative to the segment's centreline: its distance **across** the centreline, $y \ge 0$, and its distance **along** it, $x$. The along distance is measured from the first vertex and continued past either end along the first or last edge. It is therefore negative before the start and exceeds the length $L$ past the end. The odometer gives a distance $D$ with a standard uncertainty $u$.

| Sensor | Observation | Under `on` | Under `none` |
|---|---|---|---|
| `gnss` | a fix's distance across the centreline | half-normal, sd $\sqrt{a^2 + w^2}$ | half-normal, sd $\sqrt{a^2 + C^2}$ |
| `gnss` | the fix's distance along the centreline | uniform on $[0, L]$ blurred by $N(0, a^2)$ | $N\bigl(L/2,\ a^2 + (L/2)^2 + C^2\bigr)$ |
| `odometer` | the distance travelled $D$ | $N\bigl(L,\ u^2 + (\varepsilon L)^2\bigr)$ | exponential, mean $kL$ |

Here $a$ is the fix's accuracy (the standard uncertainty of each horizontal axis). The program declares four parameters in a `[placement]` table, marked provisional until calibrated:

- the road half-width $w = 5$ m, the standard deviation of a vehicle's position across the centreline;
- the corridor $C = 500$ m, the spread of a fix under `none`;
- the relative length uncertainty $\varepsilon = 0.01$, how closely a driven distance follows the map's length;
- the travel scale $k = 3$, the mean distance travelled under `none`, in segment lengths.

Written out, a fix at $(x, y)$ contributes

$$\ell_\text{on} = \ln 2 + \ln\varphi\!\left(\frac{y}{s_w}\right) - \ln s_w + \ln\frac{\Phi\!\left(\frac{L-x}{a}\right) - \Phi\!\left(\frac{-x}{a}\right)}{L}, \qquad s_w = \sqrt{a^2 + w^2},$$

$$\ell_\text{none} = \ln 2 + \ln\varphi\!\left(\frac{y}{s_C}\right) - \ln s_C + \ln\varphi\!\left(\frac{x - L/2}{s_x}\right) - \ln s_x, \qquad s_C = \sqrt{a^2 + C^2},\ s_x = \sqrt{a^2 + (L/2)^2 + C^2},$$

where $\varphi$ and $\Phi$ are the standard normal density and distribution function. The odometer contributes

$$\ell_\text{on}(D) = \ln\varphi\!\left(\frac{D - L}{s_D}\right) - \ln s_D, \quad s_D = \sqrt{u^2 + (\varepsilon L)^2}; \qquad \ell_\text{none}(D) = -\ln(kL) - \frac{D}{kL}.$$

Three details of the implementation are worth stating, because each is the difference between a model that works and one that fails at the edges.[^code]

- **The distance across is a half-normal.** The vehicle's signed offset is normal and centred on the centreline; the distance is its absolute value, whose density is twice the normal's on $y \ge 0$. The factor 2 appears in both columns and cancels in the ratio, but keeping it makes each column a proper density.
- **The along term has a tail.** Far outside the segment's ends the probability mass of the blurred uniform underflows to zero in floating point. The code then uses the tail of the nearer end through the Mills ratio, $Q(z) \approx \varphi(z)/z$, with $z$ the distance beyond the end over $a$. A fix 200 m past the end therefore has a large negative log-likelihood rather than an impossible one.
- **Geometry is local.** Distances are computed in the plane tangent to the Earth at the centreline's first vertex (east and north in metres from a sphere of radius 6,371,008.8 m). Over a segment of a few kilometres this differs from the geodesic by far less than a fix's accuracy.

Both columns are proper densities. That is the condition under which the catalogue's error bound, stated below, applies to the placement node exactly as it applies to a grip level.

```chart
{"caption": "What a single observation says, as the log-likelihood ratio ln p(on) − ln p(none) in nats; positive favours on (the book's computation of the stated model, segment 400 m). Click **one fix, across the centreline**: a fix on the centreline is worth about 5.7 nats for on at 3 m accuracy, and the curve crosses zero near 20 m, the edge of the band a vehicle on the segment can occupy. Click **one fix, along the centreline**: inside the segment the along term is flat; past either end it falls steeply. Click **odometer distance travelled**: the right length is worth 5 nats for on, and a distance 4 % off already favours none.",
 "spec": {"version": "spectacular/v0", "data": {"url": "07-loglik.csv"},
  "fields": {"metres": {"type": "quantitative", "title": "distance (m): across, along, or travelled"},
             "llr_on_minus_none": {"type": "quantitative", "title": "ln p(on) − ln p(none) (nats)"},
             "observation": {"type": "nominal", "domain": ["one fix, across the centreline (at mid-segment)", "one fix, along the centreline (on it)", "odometer distance travelled"]},
             "setting": {"type": "nominal", "domain": ["fix accuracy 3 m", "fix accuracy 10 m", "u = 2 m, ε = 1 %"]}},
  "layout": {"columns": 2},
  "views": [
   {"id": "l", "type": "scatter", "title": "Log-likelihood ratio of one observation", "x": "metres", "y": "llr_on_minus_none", "color": "setting", "pointSize": 1.8, "height": 340, "span": 2},
   {"id": "o", "type": "bars", "title": "Observation", "field": "observation"},
   {"id": "s", "type": "bars", "title": "Setting", "field": "setting"}]}}
```

### What each sensor can see

The likelihoods encode the asymmetry between the two sensors precisely.

A fix sees **position**. Under `on` it must lie within a few metres of the centreline (a spread $s_w = \sqrt{a^2 + w^2}$, 5.8 m for a 3 m fix) and between the ends. Under `none` it may lie anywhere within hundreds of metres. A fix on the centreline therefore favours `on` by about $\ln(s_C/s_w)$ plus the along term, roughly 5.7 nats for a 3 m fix in the middle of a 400 m segment. A fix 30 m off the centreline favours `none` by 7.6 nats. What a fix cannot see is *which* road it is on when two roads lie within its spread.

The odometer sees **length**. Under `on` the distance travelled must match the segment's length within $s_D = \sqrt{u^2 + (\varepsilon L)^2}$, 4.5 m for a 400 m segment with $u = 2$ m. Under `none` it is exponential with a mean of three segment lengths, a deliberately vague prior on where a pass elsewhere might have gone. A distance equal to the length favours `on` by about 5 nats. What the odometer cannot see is anything except length.

A useful quantity follows from the fix likelihoods, and the book derives it here because it explains every result below. Ignoring the small terms, the across part of a fix's log-likelihood ratio is $\ln(s_C/s_w) - y^2/(2 s_w^2)$, and inside the segment the along part adds about $\ln(s_x\sqrt{2\pi}/L)$, 1.2 nats for the packaged values. The ratio changes sign at

$$y^\ast \approx s_w\sqrt{2\left(\ln\frac{s_C}{s_w} + \ln\frac{s_x\sqrt{2\pi}}{L}\right)} ,$$

which is 19.6 m for a 3 m fix, $w = 5$ m and $L = 400$ m: about 3.4 lateral spreads. For a 10 m fix it is about 35 m. Inside $y^\ast$ the average fix favours `on`; outside it, `none`. Nothing in the model knows whether the fix came from this road or from another one inside that band.

## Deciding the node: threshold, lead and corroboration

The catalogue decides every node the same way. Each candidate has a log-likelihood, the sum over its observations. The **leader** is the candidate with the highest; the **margin** is its lead in nats over the best other candidate. With threshold $\theta$, a node is **solved** when the margin reaches $\theta$ and the leader is a candidate, and **declined** when the margin reaches $\theta$ and the leader is `none`. It is **undecided** when it has observations and the margin is below $\theta$, and **assumed** when it has no observations. Only a solved node publishes a value.[^nodes]

The threshold is set for a whole release:

$$\theta = \ln\frac{A}{\alpha},$$

where $A$ is the number of alternatives over every node of the release (each node contributes its number of candidates less one) and $\alpha$ is the declared error budget. Suppose the observations of the true candidate follow its declared likelihood. Then the probability that a node is *ever* solved or declined wrongly, however many observations arrive and however often it is checked, is at most $(|C| - 1)\,e^{-\theta}$. The bound follows from Ville's inequality applied to the likelihood ratio of the true candidate against each other. Summed over the release, the bound is $\alpha$. The sprint book's chapter 20 derives the inequality and plots $\theta$ against $A$. The catalogue's own example release has 1016 alternatives and, at $\alpha = 0.05$, a threshold of 9.92 nats. The simulations on this page use $\theta = \ln(100/0.05) = 7.60$ nats, the value of a release of 100 alternatives, as the explainer's simulation did.[^expl]

An observed placement is a node of the release and adds one alternative to $A$. A traversal with no fixes and no distance has an assumed placement and adds nothing, so a release of such traversals is unchanged by the placement part (PL3).

### The corroboration rule

The plain decision would add the two sensors' log-likelihoods and compare the sum with $\theta$. Placement adds one condition, implemented in `nodes.corroborated` and stated as the corroboration rule (PL1):[^nodes]

> A lead that reaches the threshold is accepted when at least two sensors observed the node and each one's own lead names the same leader with a positive margin; otherwise the node is undecided.

Writing $\Delta_g = \ell^{g}_\text{on} - \ell^{g}_\text{none}$ for the satellite fixes and $\Delta_o$ for the odometer, a placement is

$$\text{solved} \iff \Delta_g + \Delta_o \ge \theta,\ \Delta_g > 0,\ \Delta_o > 0; \qquad \text{declined} \iff \Delta_g + \Delta_o \le -\theta,\ \Delta_g < 0,\ \Delta_o < 0,$$

and undecided otherwise, whenever at least one sensor observed it. The rule only ever *withholds* a status the plain decision would give; it never creates one. The set of wrong decisions under the rule is therefore a subset of the wrong decisions without it, and the bound of the node holds unchanged. The repository checks this with a property test.

The consequence for one sensor is absolute: a traversal with fixes and no distance, or a distance and no fixes, is never solved or declined, however strong its evidence. Ten 3 m fixes on the centreline of the segment give a margin far above $\theta$, and the node stays undecided. The specification's explanation is short: a receiver cannot vouch for its own error, nor an odometer for the road it drove.

```aside Where the rule comes from
The specification names its source: this is the corroboration rule of geodcat-ap-plus-consumer, where a value is published only when two members with disjoint sensor sets agree, written for a node with a candidate set and `none`. In the geocoder the rule acts on intervals: bands of a recording's first frame, each labelled with the sensors it consumed, and a value is their intersection when two members with disjoint sensor sets overlap. Here it acts on log-likelihoods: each sensor's own lead must point the same way. The common idea is that agreement between two things that cannot share an error is the only evidence that their common answer is not an artefact of one of them. The [geocoding page](05-geocoding-recordings.html) shows the interval form and its five properties; kage, on the [sibling page](06-kage.html), raises the bar to three instruments for a physical constraint.
```

## Passes on the segment

The explainer reports a simulation run with the package's own generators: a straight 400 m segment at a synthetic place, 2,000 passes per condition, odometer uncertainty 2 m, $\theta = 7.60$.[^expl] The generators draw a pass as follows. With $n$ fixes of accuracy $a$, the $k$-th fix lies at $L(k + \tfrac12)/n$ along the segment plus $N(0, a)$, and at $N(0, w) + N(0, a)$ across it. The odometer reads $L + N\bigl(0, \sqrt{u^2 + (\varepsilon L)^2}\bigr)$. The fixes are drawn from the same model the decision uses, a point the explainer states as a limit.[^sim]

The book re-implemented the node and the generators in the standard library and repeated the simulation with its own random draws. It used a straight segment in a local plane with no place on the Earth attached. The two runs agree to within the sampling error of 2,000 passes.

| Condition (with the odometer) | Solved, explainer | Solved, book | Declined |
|---|---|---|---|
| 1 fix, 3 m | 95.2 % | 95.0 % | 0 |
| 1 fix, 10 m | 90.85 % | 91.9 % | 0 |
| 3 fixes, 3 m | 99.9 % | 99.9 % | 0 |
| 3 fixes, 10 m | 99.95 % | 99.9 % | 0 |
| 10 fixes, 3 m | 99.8 % | 99.75 % | 0 |
| 10 fixes, 10 m | 99.9 % | 99.85 % | 0 |
| 10 fixes, no odometer | 0 | 0 | 0 (all undecided) |
| odometer only | 0 | 0 | 0 (all undecided) |

No pass on the segment was declined in either run. The undecided remainder is a pass whose evidence falls short of $\theta$, or in which one sensor's own lead points the wrong way. Evidence falls short with one fix far to the side of a wide road, or with an odometer reading several standard deviations off. With a single fix the node depends on the fix being typical: a fix at 15 m across contributes about 2.4 nats, and with the odometer's 5 the sum falls just short of 7.6. Three fixes are enough for 99.9 %, and from three fixes on, 10 m fixes do as well as 3 m ones.

```chart
{"caption": "Passes on the segment, 2,000 per condition (the book's re-computation). Click **undecided** in the status bars: the undecided passes concentrate in the single-fix conditions and in the two one-sensor conditions, which are undecided every time. Click **a sensor favours none**: these passes are the ones the corroboration rule withholds, and none of them is solved. Brush the margin histogram below 7.6 nats (the threshold) to see which conditions fall short on evidence rather than on agreement.",
 "spec": {"version": "spectacular/v0", "data": {"url": "07-on-segment.csv"},
  "fields": {"condition": {"type": "nominal", "domain": ["1 fix, 3 m", "1 fix, 10 m", "3 fixes, 3 m", "3 fixes, 10 m", "10 fixes, 3 m", "10 fixes, 10 m", "10 fixes, 3 m, no odometer", "odometer only"]},
             "status": {"type": "nominal", "domain": ["solved", "declined", "undecided"]},
             "margin_on_minus_none": {"type": "quantitative", "title": "ln p(on) − ln p(none), both sensors (nats)"},
             "gnss_llr": {"type": "quantitative", "title": "fixes alone (nats)"}, "odometer_llr": {"type": "quantitative", "title": "odometer alone (nats)"},
             "sensors": {"type": "nominal", "domain": ["both favour on", "a sensor favours none"]}},
  "layout": {"columns": 2},
  "views": [
   {"id": "c", "type": "bars", "title": "Condition", "field": "condition", "color": "status", "height": 300, "span": 2},
   {"id": "s", "type": "bars", "title": "Status", "field": "status"},
   {"id": "a", "type": "bars", "title": "Sensors", "field": "sensors"},
   {"id": "m", "type": "histogram", "title": "Margin, both sensors", "field": "margin_on_minus_none", "bins": 60, "span": 2}]}}
```

### Evidence arriving one fix at a time

Ville's inequality makes the threshold valid *anytime*: a node may be re-decided after every fix, and the bound does not grow with the number of looks. The figure below follows single passes as their fixes arrive in random order, starting from the odometer alone. On the segment with 3 m fixes, the margin starts at about 5 nats from the odometer and crosses $\theta$ with the first or second fix. It then climbs by roughly 4 to 6 nats per fix. With 10 m fixes it climbs more slowly, because each fix's lateral spread is wider. On a same-length road 20 m to the side, each fix sits near $y^\ast$, the sign of its contribution is a coin toss, and the margin wanders around the odometer's 5 nats. The node is solved only when enough fixes happen to fall on the near side.

```chart
{"caption": "The node's margin, ln p(on) − ln p(none), as the fixes of one pass arrive one by one after the odometer (fixes = 0), five passes per situation (the book's re-computation); the dashed level of 7.6 nats is θ. Click **on the segment, 3 m fixes**: every run crosses θ within one or two fixes. Click **same length, 20 m beside**: the runs drift and stay near the threshold, and those that cross it are wrong solves. Click **solved** in the status bars to see when each run was first published.",
 "spec": {"version": "spectacular/v0", "data": {"url": "07-margins.csv"},
  "fields": {"fixes": {"type": "quantitative", "title": "fixes received"}, "margin_on_minus_none": {"type": "quantitative", "title": "margin (nats)"},
             "theta": {"type": "quantitative"}, "run": {"type": "nominal"},
             "situation": {"type": "nominal", "domain": ["on the segment, 3 m fixes", "on the segment, 10 m fixes", "same length, 20 m beside, 3 m fixes"]},
             "status": {"type": "nominal", "domain": ["solved", "declined", "undecided"]}},
  "layout": {"columns": 2},
  "views": [
   {"id": "m", "type": "scatter", "title": "Margin as fixes arrive", "x": "fixes", "y": "margin_on_minus_none", "color": "situation", "pointSize": 3, "height": 330, "span": 2},
   {"id": "s", "type": "bars", "title": "Situation", "field": "situation"},
   {"id": "st", "type": "bars", "title": "Status", "field": "status"}]}}
```

## Passes on another road

The harder test is a pass that was *not* on the segment it names: the map matcher put a pass on a neighbouring road. The explainer simulated ten 3 m fixes and the odometer on a road parallel to the segment, at offsets from 10 to 200 m. It did so for a neighbour of the same length and for one 1.5 times as long. The right answer is declined; undecided is safe, because nothing is published; solved is wrong.[^expl]

The book repeated the sweep at more offsets. The neighbour of another length is declined at every offset, in both runs. Its fixes run past the segment's ends, which the along term punishes heavily, and its odometer reads 600 m against a segment of 400 m, about 45 standard deviations off. Both sensors favour `none`, and the node is declined with an enormous margin.

| Same-length neighbour at | Solved (wrong), explainer | Solved (wrong), book | Declined, book | Undecided, book |
|---|---|---|---|---|
| 5 m | | 100 % | 0 | 0 |
| 10 m | 99.9 % | 99.75 % | 0 | 0.25 % |
| 15 m | | 95.55 % | 0 | 4.45 % |
| 20 m | 19.8 % | 18.75 % | 0.05 % | 81.2 % |
| 25 m | | 0.1 % | 0.05 % | 99.85 % |
| 30 m | 0 | 0 | 0.05 % | 99.95 % |
| 50 m | 0 | 0 | 0.05 % | 99.95 % |
| 100 m | 0 | 0 | 0.1 % | 99.9 % |
| 200 m | 0 | 0 | 0.2 % | 99.8 % |

The neighbour of the same length is where the node fails, and the failure is the one the specification predicts. Within about 20 m, the band $y^\ast$ derived above, the fixes of a pass on the neighbour lie inside the lateral spread a pass on the segment would have. The odometer, meanwhile, reads the right length. Both sensors favour `on`, each with a positive margin, and the corroboration rule has nothing to withhold. At 10 m, 99.75 % of such passes are solved, wrongly. Beyond about 25 m the fixes favour `none` and the odometer `on`; the sensors disagree, and the node stays undecided. It is almost never declined, because the odometer sees the right length. A decline needs the odometer to read more than about 3.2 of its standard deviations from the length, which happens to one pass in a thousand.

```chart
{"caption": "Passes on a road parallel to the segment, ten 3 m fixes and the odometer, 2,000 passes per point (the book's re-computation). Click **1 × the segment's length** in the neighbour bars, then **wrong** in the outcome bars: the share solved wrongly is near 100 % up to 15 m and falls to zero between 20 and 25 m. Click **withheld**: beyond 25 m the node is undecided almost every time, because the fixes say none and the odometer says on. Click **1.5 × the segment's length**: declined, the right answer, at every offset.",
 "spec": {"version": "spectacular/v0", "data": {"url": "07-neighbours.csv"},
  "fields": {"offset_m": {"type": "quantitative", "title": "neighbour's offset from the centreline (m)"}, "share_pct": {"type": "quantitative", "title": "share of passes (%)"},
             "neighbour": {"type": "nominal", "domain": ["1 × the segment's length", "1.5 × the segment's length"]},
             "status": {"type": "nominal", "domain": ["solved", "declined", "undecided"]},
             "outcome": {"type": "nominal", "domain": ["right", "withheld", "wrong"]}},
  "layout": {"columns": 2},
  "views": [
   {"id": "s", "type": "scatter", "title": "Share of passes against offset", "x": "offset_m", "y": "share_pct", "color": "status", "pointSize": 6, "height": 320, "span": 2},
   {"id": "n", "type": "bars", "title": "Neighbour", "field": "neighbour"},
   {"id": "o", "type": "bars", "title": "Outcome", "field": "outcome"}]}}
```

### Two sensors, four quadrants

The corroboration rule is easiest to see as a plane. Each pass is a point whose horizontal coordinate is the fixes' own log-likelihood ratio $\Delta_g$ and whose vertical coordinate is the odometer's $\Delta_o$. A placement can be solved only in the upper-right quadrant, where both favour `on`, and declined only in the lower-left, where both favour `none`. The other two quadrants are withheld whatever the sum. The figure plots 500 passes in each of four situations. Passes on the segment fill the upper right, far beyond the threshold. Passes on a longer neighbour fill the lower left. Passes on a same-length neighbour at 40 m sit in the upper left: the fixes say no, the odometer says yes, and nothing is published. At 20 m the cloud straddles the vertical axis, and the part of it in the upper-right quadrant that also clears the threshold is the wrong solves.

```chart
{"caption": "Each sensor's own evidence, pass by pass: fixes on the horizontal axis, odometer on the vertical, both as signed log₁₀(1 + |nats|) so that the large margins fit (0 is no evidence, 1 is 9 nats, 2 is 99 nats). The book's re-computation, 500 passes per situation. Click **on the segment**: the upper-right quadrant, both favour on. Click **1.5 × as long, 20 m beside**: the lower left, both favour none, declined. Click **same length, 40 m beside**: the upper left, the sensors disagree and the node is withheld. Click **same length, 20 m beside** and then **solved** in the status bars: the wrong solves, where both sensors were fooled together.",
 "spec": {"version": "spectacular/v0", "data": {"url": "07-quadrant.csv"},
  "fields": {"gnss_signed_log": {"type": "quantitative", "title": "fixes: signed log₁₀(1 + |Δg|)"}, "odometer_signed_log": {"type": "quantitative", "title": "odometer: signed log₁₀(1 + |Δo|)"},
             "gnss_llr": {"type": "quantitative"}, "odometer_llr": {"type": "quantitative"}, "total": {"type": "quantitative", "title": "both sensors (nats)"},
             "situation": {"type": "nominal", "domain": ["on the segment", "same length, 20 m beside", "same length, 40 m beside", "1.5 × as long, 20 m beside"]},
             "status": {"type": "nominal", "domain": ["solved", "declined", "undecided"]}},
  "layout": {"columns": 2},
  "views": [
   {"id": "q", "type": "scatter", "title": "Fixes against odometer", "x": "gnss_signed_log", "y": "odometer_signed_log", "color": "situation", "pointSize": 2.6, "height": 360, "span": 2},
   {"id": "s", "type": "bars", "title": "Situation", "field": "situation"},
   {"id": "st", "type": "bars", "title": "Status", "field": "status"}]}}
```

## Why the error bound does not cover the close neighbour

The release's bound says that the probability of any wrong decision is at most $\alpha$. A same-length road 10 m away produces wrong decisions almost every time. These two statements do not contradict each other, and the reason is the most important thing to understand about the node.

Ville's inequality bounds wrong decisions *if the observations of the true candidate follow its declared likelihood*. On a neighbouring road the true candidate is `none`, and `none` was declared as a pass spread over a corridor of 500 m with a distance exponential in three segment lengths. A pass 10 m to the side with exactly the segment's length is not a typical draw from that model; it is an extremely unlikely one. Under the declared `none`, the chance of ten fixes all landing within 20 m of the centreline is tiny, and so is the chance that the distance matches the length within a few metres. The bound holds for the model as declared. The world contains a configuration the model calls nearly impossible, and the bound says nothing about it.

The explainer and the specification both state this plainly. The error bound does not cover the case, because `none` describes a pass spread over a corridor, not a road beside the segment. The specification's open list names the configuration (a dual carriageway, the two directions of a motorway) and the remedy. A segment that runs beside another of the same length within a fix's accuracy cannot be placed by these two sensors; a third sensor, such as heading or a lane camera, would be needed.[^spec] Heading would separate the two carriageways of a motorway, which run in opposite directions; a lane camera would separate a road from a parallel service road.

A model-level remedy is also visible in the equations. Suppose the program declared the neighbouring roads of a segment as candidates of their own. A pass 10 m to the side would then be compared with the road it was actually on, rather than with a 500 m smear. The specification asks for something nearer: that `road_half_width` and `corridor` come from the deployment's network, from lane widths and the spacing of parallel roads. The present node does neither.

### How the declared half-width moves the danger zone

The band of wrong solves is set by the lateral spread $s_w = \sqrt{a^2 + w^2}$, so the declared half-width $w$ moves it. The book swept $w$ from 2 to 7.5 m, drawing each pass with the same $w$ the model declares (a correctly specified road width), with ten 3 m fixes and the odometer. A narrow declared road shrinks the band: at $w = 2$ m the wrong solves stop between 10 and 15 m. A wide one extends it: at $w = 7.5$ m they persist to 25 m and only vanish at 40 m. The formula for $y^\ast$ predicts 12.6, 19.6 and 26.4 m for $w$ of 2, 5 and 7.5 m, close to where the share of wrong solves crosses one half. Passes on the segment are solved 99.8 % to 100 % of the time at every $w$. Declaring the true lane width therefore costs nothing on the segment and narrows the failure band, but no value of $w$ removes it.

```chart
{"caption": "The share of passes on a same-length neighbour solved wrongly, against the neighbour's offset, for four declared road half-widths (the book's re-computation, 600 passes per point; ten 3 m fixes and the odometer). Click **w = 2 m**: wrong solves end by 15 m. Click **w = 7.5 m**: they reach 25 m. Click **half-width w (pass on the segment)** in the sweep bars: passes on the segment itself are solved about 100 % of the time at every width, plotted at offset 0.",
 "spec": {"version": "spectacular/v0", "data": {"url": "07-sweeps.csv"},
  "fields": {"offset_m": {"type": "quantitative", "title": "neighbour's offset (m)"}, "share_pct": {"type": "quantitative", "title": "solved (%)"},
             "series": {"type": "nominal", "title": "declared half-width"}, "sweep": {"type": "nominal"},
             "length_ratio": {"type": "quantitative"}, "status": {"type": "nominal"}},
  "layout": {"columns": 2},
  "views": [
   {"id": "w", "type": "scatter", "title": "Wrong solves against offset", "x": "offset_m", "y": "share_pct", "color": "series", "pointSize": 6, "height": 320, "span": 2},
   {"id": "s", "type": "bars", "title": "Declared half-width", "field": "series"},
   {"id": "sw", "type": "bars", "title": "Sweep", "field": "sweep"}]}}
```

### How different a length the odometer can see

The other side of the neighbour problem is how close in length a neighbour must be before the odometer stops seeing the difference. The book placed a neighbour 50 m to the side, where the fixes always favour `none`, and varied its length from 0.80 to 1.20 times the segment's. When the lengths differ enough, both sensors say `none` and the node is declined, the right answer. When they are close, the odometer says `on`, the sensors disagree, and the node is withheld. The transition sits at about 4 % in either direction, 16 m on a 400 m segment, which is about 3.6 odometer standard deviations ($s_D = 4.5$ m). Within 2 % the neighbour is rarely declined; beyond 6 % it almost always is. In this geometry nothing is ever solved: at 50 m the fixes always favour `none`. A neighbour that is both closer than about 20 m and within about 3 % of the length is the one that defeats the node.

```chart
{"caption": "A neighbour 50 m to the side, ten 3 m fixes and the odometer, as its length varies from 0.8 to 1.2 times the segment's (the book's re-computation, 600 passes per point). Click **declined** in the status bars: the right answer whenever the lengths differ by more than about 5 %. Click **undecided**: a dip around equal length about ±4 % wide, where the odometer cannot tell the roads apart and the rule withholds the pass. Nothing is solved: the fixes alone already rule the road out.",
 "spec": {"version": "spectacular/v0", "data": {"url": "07-sweeps.csv"},
  "fields": {"length_ratio": {"type": "quantitative", "title": "neighbour's length ÷ segment's length"}, "share_pct": {"type": "quantitative", "title": "share of passes (%)"},
             "status": {"type": "nominal", "domain": ["solved", "declined", "undecided"]}, "sweep": {"type": "nominal"},
             "series": {"type": "nominal"}, "offset_m": {"type": "quantitative"}},
  "layout": {"columns": 2},
  "views": [
   {"id": "r", "type": "scatter", "title": "Outcome against length ratio", "x": "length_ratio", "y": "share_pct", "color": "status", "pointSize": 5, "height": 320, "span": 2},
   {"id": "s", "type": "bars", "title": "Status", "field": "status"},
   {"id": "sw", "type": "bars", "title": "Sweep", "field": "sweep"}]}}
```

## A picture of the problem

The plan view below draws what the node sees, at the scale of the road. The segment's centreline and its declared half-width sit at the centre. Passes on the segment scatter their fixes within a few metres of it. A same-length road 10 m to one side scatters its fixes in an overlapping band, and most of them individually favour `on`. A road 30 m away is visibly separate, and at 3 m accuracy almost all its fixes favour `none`. At 10 m accuracy two in three of them favour `on`, because 30 m is inside that receiver's $y^\ast$. A road 1.5 times as long, 50 m away, runs past both ends of the segment. Each fix is coloured by the sign of its own log-likelihood ratio.

```chart
{"caption": "Plan view in a local plane (metres along and across the segment; no real place): fixes of six passes on each of four roads, at 3 m and 10 m accuracy, each coloured by whether it alone favours on or none (the book's re-computation). Click **same length, 10 m beside** in the road bars: nearly every fix favours on, although the pass was on the other road. Click **same length, 30 m beside**: the fixes favour none. Click **10 m** in the accuracy bars to see how a poorer receiver blurs the two near roads into one band. The grey lines are the segment's centreline and its declared half-width of ±5 m.",
 "spec": {"version": "spectacular/v0", "data": {"url": "07-plan.csv"},
  "fields": {"along_m": {"type": "quantitative", "title": "along the segment (m)"}, "across_m": {"type": "quantitative", "title": "across (m)"},
             "road": {"type": "nominal", "domain": ["the segment", "same length, 10 m beside", "same length, 30 m beside", "1.5 × as long, 50 m beside", "centreline", "half-width w"]},
             "fix_favours": {"type": "nominal", "domain": ["favours on", "favours none"]},
             "accuracy": {"type": "nominal", "domain": ["3 m", "10 m"]},
             "fix_llr": {"type": "quantitative", "title": "one fix: ln p(on) − ln p(none)"}, "pass": {"type": "nominal"}},
  "layout": {"columns": 3},
  "views": [
   {"id": "p", "type": "scatter", "title": "Fixes in the plane", "x": "along_m", "y": "across_m", "color": "road", "pointSize": 3, "height": 340, "span": 3},
   {"id": "r", "type": "bars", "title": "Road", "field": "road"},
   {"id": "f", "type": "bars", "title": "Fix favours", "field": "fix_favours"},
   {"id": "a", "type": "bars", "title": "Accuracy", "field": "accuracy"}]}}
```

## Placement in the release

A release of the catalogue is computed from a **stage**: the documents its records are read from, the program that declares the deployment's models, and the error budget, together named by one SHA-256 key. The placement model's four parameters enter the program, and so every stage key changes when they do.[^release]

Inside the release, an observed placement becomes a premise of every rule that carries one of the traversal's intervals to its segment. The rules of the placement part are:

| Rule | Statement |
|---|---|
| PL1 | A placement is solved or declined only when both sensors observed it and each alone favours the leader. |
| PL2 | The readings of a traversal whose placement is declined or undecided reach no segment node. |
| PL3 | A traversal without fixes and without a distance has an assumed placement and adds no alternative; a release of such traversals is unchanged by this part. |
| PL4 | Fixes are thinned to the decorrelation time of the receiver before they become observations (as VE2). Independence across fixes is assumed, not checked. |
| PL5 | The stage writes the placement, not the fixes. |

The rule for unplaced traversals (PL2) deserves a closer reading. A traversal whose placement is declined or undecided is **unplaced**. Its intervals (which limit bound the vehicle in each stretch of time) are still decided, because the binding limit is a fact about the vehicle, not about the road. But none of its friction or texture readings bears on any segment. A pass the node cannot place still teaches the catalogue about the car; it teaches nothing about the road.

The rule on thinning fixes (PL4) states an assumption the reader cannot check. Successive fixes of a receiver are correlated: a receiver's error drifts slowly, and fixes a fraction of a second apart share most of it. Treating them as independent would multiply evidence that is really one observation. The writer is asked to thin fixes to the receiver's decorrelation time, as it thins every other channel to its own (VE2). If it does not, the node's margins are overstated, and the specification says the reader cannot detect it. The unchecked independence is also why the explainer's simulation, which draws independent fixes from the declared model, is an optimistic test: it simulates neither multipath nor the receiver's filtering.

### What is written

A solved placement is written to the release's `derived` graph as `road:placement road:on` on the traversal. An undecided or assumed one goes to the `assumed` graph. Every observed placement has an observation in the release's Data Cube of node statuses. Fixes and distances stay in the input documents, which the stage lists by checksum; the stage never republishes a vehicle's track (PL5). The catalogue's dataset description gained a spatial coverage in GeoDCAT-AP's form: a `dct:Location` whose `dcat:bbox` is the longitude–latitude envelope of the segments' centrelines.[^emission]

In the input documents a fix is a `road:positionFix` with a `locn:geometry` and a `road:horizontalAccuracy` in metres. The geometry is a point in well-known text (WKT), with coordinates in the World Geodetic System (WGS) 84, longitude first. The distance is a `road:distanceTravelled` with a `prov:value` and a `road:standardUncertainty`. Fixes are a set and are read in ascending order, so a reordering of the same fixes cannot change a decision. A traversal has at most one distance.

## The tests

The repository's `tests/test_placement.py` holds 19 cases.[^tests] They check:

- the tangent-plane geometry and its inverse;
- corroboration with one sensor, with disagreement and with agreement, and a property test that corroboration only withholds statuses;
- a pass on its segment solved; one sensor undecided;
- the neighbouring road of the same length undecided and of another length declined; no observation assumed;
- the alternatives and decisions of a release; a release without observations unchanged (PL3);
- a traversal naming the wrong segment unplaced, with its intervals still decided (PL2);
- the documents' round trip; the program table and the stage key;
- and the emission of placements and `dct:spatial`.

The Shapes Constraint Language (SHACL) conformance tests of measured and simulated releases pass with the new terms.

One test case deserves comment against the simulations above: "the neighbouring road of the same length undecided". The test's two parallel segments are 196 m long and 111 m apart, far enough that the fixes and the odometer disagree, which is the behaviour the simulations show from about 25 m on. The simulations show that the same configuration at 10 m is solved wrongly. Both are true, and the specification's open list is where the second is recorded.

## Limits

- **A close parallel road of the same length is taken for the segment.** Within about 20 m (with the packaged parameters and 3 m fixes; about 35 m with 10 m fixes, by the formula for $y^\ast$), both sensors favour `on`. The rule then has nothing to withhold, and almost every such pass is solved wrongly. The error bound does not cover it, because the declared `none` does not describe a road beside the segment. A third sensor (heading, a lane camera) or neighbouring roads as candidates of their own would be needed.
- **The parameters are provisional.** `road_half_width` and `corridor` should come from the deployment's network (lane widths, the spacing of parallel roads); `length_uncertainty` and `travel_scale` from calibration.
- **Independence of fixes is assumed** (PL4). Correlated fixes overstate the evidence, and the reader cannot detect it.
- **The simulations are of the model.** Fixes are drawn from the same likelihood the decision uses; multipath, urban canyons, tunnels and receiver filtering are not simulated. The vehicle kernel does not yet write traversals with fixes; simulations do.
- **Placement checks the cut; it does not make it.** Map matching remains the writer's (VE3). A pass the matcher could not attach to any segment never reaches the node.

## Current state

**Built.** The `placement` module (fixes, the tangent-plane geometry of a centreline, the log-likelihoods of a fix and of the distance travelled, and the decision), and `nodes.corroborated`. Placement nodes in the release, with unplaced traversals withheld from their segments. The `[placement]` table of the program and its entry in every stage key. Document classes for position fixes and distances travelled, and a `Placement` enumeration in the LinkML schema. Emission of placements and of the catalogue's spatial coverage; simulated tracks and odometer readings; 19 tests and chapter 16 of the specification. The work landed in one commit on 8 December 2026, followed the same day by a commit that renamed the evidence, refinement and provenance terms as the field names them. The decision function was then called `nodes.licensed` and is now `nodes.corroborated`.[^commits]

**Partial.** The parameters are packaged values awaiting calibration. Fixes and distances are read from documents, but the vehicle kernel that will write them does not do so yet.

**Proposed.** A third, independent sensor for segments that run beside another of the same length (the specification names heading and a lane camera); parameters taken from the deployment's network.

The catalogue belongs to the programme's work on autonomous vehicles, whose public repository is [github.com/fullscreen-triangle/verum](https://github.com/fullscreen-triangle/verum); the catalogue itself is private. Its friction model, grip bands and threshold are told in the sprint book's [The rule travels](../sprint/20-the-rule-travels.html), and the rule it borrowed is shown in its first form on the [geocoding page](05-geocoding-recordings.html).

The system is given, for now, to selected people who will use it and say where it breaks. The author can be contacted through the portfolio.

[^spec]: mobility-dcat-ap-plus-road `docs/specification/16-placement.md`: introduction, sections "The node", "Independent corroboration", "Rules" and "Open"; the explainer "Road placement" (December 2026).
[^readme]: mobility-dcat-ap-plus-road `README.md`, opening paragraphs.
[^ve]: `docs/specification/12-vehicle.md`, rules VE2 and VE3 and the note that follows them.
[^code]: `src/mobility_dcat_ap_plus_road/placement.py`: module docstring, `Model`, `Line.station`, `_between`, `fix_loglik`, `odometer_loglik`, `decide`. The book's port is in `scripts/07-road.py`.
[^nodes]: `src/mobility_dcat_ap_plus_road/nodes.py`: module docstring, `threshold`, `lead`, `status_of`, `corroborated`; `docs/specification/16-placement.md`, section "Independent corroboration".
[^expl]: The explainer "Road placement", sections "Independent corroboration", "Validation" and "Limits". Its simulation script is not in the repository; the book's re-computation is in `scripts/07-road.py`.
[^sim]: `src/mobility_dcat_ap_plus_road/simulation.py`, functions `track` and `odometer`.
[^release]: `README.md`, paragraph on stages; `docs/specification/16-placement.md`, sections "In the release" and "Rules"; `src/mobility_dcat_ap_plus_road/release.py` (`placements`, `unplaced`).
[^emission]: `docs/specification/16-placement.md`, sections "Emission" and "Documents".
[^tests]: `docs/specification/16-placement.md`, section "Checks"; `tests/test_placement.py`; the explainer, section "Validation".
[^commits]: mobility-dcat-ap-plus-road commits `6da8e41` (placement, 8 December 2026) and `a67608c` (terms, the same day).

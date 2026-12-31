+++
title = "Borgia's ladders and links"
tagline = "One composition law for sequences of steps."
division = "research"
label = "Chemical computation"
field = "Chemical computation"
family = "chemistry"
card = "One composition law for sequences of steps, used four ways: to refuse a plan before it costs anything, to read a circuit, to predict elution at untested flow rates, and to describe a ring."
dek = "Borgia describes a process as a ladder: a sequence of contacts, each closing a fraction of what remains. The same algebra decides whether a plan of evidence can reach its target, carries a chromatographic analyte through a gradient without naming the column, and gives a ring two invariants. The links that let its records reach public databases are built on the same refusal to guess."
+++

A process that proceeds by steps can be described in two ways. One describes the apparatus: the column's length and particle size, the membrane around a transport chain, the instrument's field geometry. The other describes only what happens to the item that passes through: the sequence of contacts at which its state changes. Borgia, the author's framework for chemistry from first principles, takes the second description wherever a theorem allows it, and calls the result a *ladder*.[^borgia]

The word covers four uses in the repositories, and the difference between them is where each step's number comes from.

| Ladder | Where | A step's number is | State |
|---|---|---|---|
| evidence | artefact's plan check | declared by the plan's author | built |
| circuit | the reaction-network package (`ladder.py`) | derived from resistances | built |
| contact | the chromatography extension | fitted to retention times | built |
| categorical | the categorical-ladder paper | an input, assigned per bond | specified; the powers are inputs (gap L1) |

The blueprint for the chemistry extensions, hinde, records this as a naming note. In it, "ladder" is a working name that one method carries through several extensions, doing a different job in each. Each use must state what its step number means and whether it is declared, measured, derived or fitted.[^n1] This page takes the four apart in that spirit, and then follows the identifiers that let a ladder's records leave Borgia. They are the compound chain from a stated structure to an InChIKey, and the public databases that key reaches.

## One law of composition

Let $A$ be the ambiguity before a contact and $\mathcal R(A)$ after it, with a floor $\beta/\Omega$ below which no contact can reduce ambiguity, $\beta$ the floor and $\Omega$ the total categorical measure available. The *power* of the rung is the fraction of the remaining gap above the floor that it closes,

$$
\pi(\mathcal R, A) = \frac{A - \mathcal R(A)}{A - \beta/\Omega} \in [0,1],
$$

and a rung with $\pi=0$ is *inert*. Write $r_i$ for the gap above the floor after contact $i$. By the definition, $r_i = r_{i-1}(1-\pi_i)$, so $r_n = r_0\prod_i(1-\pi_i)$ and the fraction of the initial gap closed by the whole ladder is

$$
P = 1 - \prod_{i=1}^{n}(1-\pi_i).
$$

That is the paper's Theorem *multiplicative composition*, and it is the only algebra on this page.[^paper] Two ladders with the same power sequence, initial ambiguity, floor and total agree on every observable that is a function of those quantities and the contact count (Theorem *inertness*). That theorem is true relative to its class of observables, which is a stipulation. Its force, the paper says, comes from a second theorem that is not a stipulation.

### Carrier elimination

An *item* is the entity whose state a process transforms. A *carrier* is any structure the item passes through or is composed of. A *contact* is an interaction at which the item's state changes, and a carrier *realises* a contact sequence $(c_1,\dots,c_n)$ if the item undergoes exactly those contacts in that order. A sequence is *order-determined* if the identity of $c_{i+1}$ depends only on $i$ and the item's state after $c_i$, not on its continuous position, its arrival time or the presence of other items. A contact has *local effect* if the change it induces is a function $f_c$ of the incoming state alone.

> **Theorem (carrier elimination).** Let carriers $K$ and $K'$ realise the same contact sequence, with the sequence order-determined and every contact of local effect. Then for every item $\xi_0$ and every readout $\rho$ of the item's terminal state, $\rho(K(\xi_0)) = \rho(K'(\xi_0))$.

The proof is an induction. By locality $\xi_i = f_{c_i}(\xi_{i-1})$; by order-determinedness both carriers apply the same functions in the same order; so $\xi_n$ agrees, and the readout consults only $\xi_n$. The paper states the hypothesis that fails in practice. It is locality, and it fails the same way under two names. One is space charge in a mass spectrometer, where the force on an ion depends on where the other ions are. The other is cooperative or allosteric coupling in catalysis, where one site's effect depends on which others are occupied. The diagnostic is the same in both: the readout acquires a dependence on population density that vanishes as density goes to zero. The paper is careful about what it does not claim. Determining which contact sequence a given geometry realises is a question about the carrier and needs it; the claim concerns prediction once the sequence is known.

## The evidence ladder: refusing a plan before it costs anything

In artefact, the engine that decides values in the chemistry extensions' catalogues, a plan of evidence is a ladder. Each step is a source or a test whose power the plan's author declares, and the plan states the composite it must reach. artefact checks the arithmetic before it issues a single request. The blueprint records the check on the P450 example as run on the installed version on 18 November 2026:[^p450]

```
$ artefact check examples/p450.art
p450.art:316:3: P2 refusal: plan `cyp3a4_cycle_coupling`: ladder `cycle` composes to 0.9475 < 0.95; subfloor, shortfall 0.0025
examples/p450.art: 0 error(s), 1 refusal(s), 0 warning(s)
```

The four declared powers are 0.62, 0.55, 0.48 and 0.41: $1 - 0.38\times0.45\times0.52\times0.59 = 0.94754$. The plan falls short of 0.95 by 0.0025, and it is refused as *subfloor* without a request being made. Passing the check would publish nothing: it would only say that the route is worth its requests.

```chart
{"caption": "The composite power after each rung, for the explainer's presets and the P450 lane's exit test (PX-a). Click **subfloor** in the verdict bars: only the P450 coupling plan, 0.9475 against a target of 0.95. Click **one inert rung**: the second rung has power 0 and the curve is flat across it, yet the ladder still meets 0.85. Click a **circuit** preset: its powers are derived from resistances, and the composite equals 1 − R_M/R_tot exactly. Computed from the stated composition law.",
 "spec": {"version": "spectacular/v0", "data": {"url": "09-ladders.csv"},
  "fields": {"rung": {"type": "quantitative", "title": "rung"}, "composite_so_far": {"type": "quantitative", "title": "composite power so far"},
             "power": {"type": "quantitative", "title": "power of the rung"}, "target": {"type": "quantitative"},
             "ladder": {"type": "nominal", "domain": ["P450 cycle, linear (artefact plan)", "two strong rungs", "one inert rung", "PX-a, four steps", "circuit R = 2, 1, 1; R_M = 1", "circuit R = 8, 1, 1; R_M = 1"]},
             "kind": {"type": "nominal", "domain": ["linear", "derived"]},
             "verdict": {"type": "nominal", "domain": ["meets the target", "subfloor"], "palette": {"meets the target": "#2f855a", "subfloor": "#c53030"}}},
  "layout": {"columns": 3},
  "views": [
   {"id": "c", "type": "scatter", "title": "Composite after each rung", "x": "rung", "y": "composite_so_far", "color": "ladder", "pointSize": 8, "height": 320, "span": 2},
   {"id": "v", "type": "bars", "title": "Verdict", "field": "verdict", "height": 120},
   {"id": "l", "type": "bars", "title": "Ladder", "field": "ladder", "height": 220, "span": 2},
   {"id": "k", "type": "bars", "title": "Kind of power", "field": "kind", "height": 120}]}}
```

The P450 lane's first step, PX-a, is a set of arithmetic tools with a published exit test. Powers (0.45, 0.30, 0.55, 0.20) at a target of 0.80 compose to 0.8614, the third step controls, and steps 2 and 4 can be lost.[^pxa] Each part of that sentence is a property of the composition law. The composite is $1-0.55\times0.70\times0.45\times0.80 = 0.8614$. Without step 2 it is $1-0.55\times0.45\times0.80 = 0.802$, and without step 4 it is $1-0.55\times0.70\times0.45 = 0.827$, both above 0.80. Without step 1 or step 3 the target is lost (0.748 and 0.692). Which step "controls" is the subject of a correction.

## Sensitivity: a correction

Both earlier developments of the ladder made the same prediction and called it their sharpest: control over a ladder lies at the rung of *highest* power, against the intuition that one should improve the bottleneck. Differentiating the composition law gives

$$
\frac{\partial P}{\partial \pi_j} = \frac{Q}{1-\pi_j},\qquad Q = \prod_i (1-\pi_i),
$$

which increases with $\pi_j$ and is largest at the strongest rung. The categorical-ladder paper reproduces this: over 5,000 random ladders the analytic and numerical derivatives agree to $1.6\times10^{-10}$, and the argmax is the highest-power rung in 5,000 of 5,000 cases.[^sens]

But the derivative prices an *additive* increment, the same $\delta$ at every rung. If improvement is proportional to a rung's remaining headroom, rung $j$ improved by $\delta(1-\pi_j)$, which is what "improve this catalyst by ten per cent" ordinarily means, then the gain is

$$
\delta(1-\pi_j)\cdot\frac{Q}{1-\pi_j} = \delta\,Q,
$$

independent of $j$. Over the same 5,000 ladders the spread across rungs was $1.1\times10^{-16}$, machine zero. The counter-intuitive direction is real under one parametrisation and absent under the other, and which applies is an empirical question about how improvements are actually purchased. The paper also notes why the earlier validations could not have caught this: they compared the analytic derivative with a numerical one, and both are the same additive derivative.

```chart
{"caption": "The gain in composite power from improving one rung, for each rung of each preset: by 0.01 in power (additive), or by 1 % of the rung's own headroom (proportional). Click **additive** in the improvement bars: the gain rises with the rung's power, so the strongest rung looks like the control point. Click **proportional**: each ladder's points line up horizontally, every rung worth the same. Click **target lost without it** to see which rungs a ladder cannot spare; in PX-a they are steps 1 and 3. Computed from the stated formulas.",
 "spec": {"version": "spectacular/v0", "data": {"url": "09-sensitivity.csv"},
  "fields": {"power": {"type": "quantitative", "title": "power of the rung"}, "gain": {"type": "quantitative", "title": "gain in composite power"},
             "rung": {"type": "quantitative"}, "composite_without_rung": {"type": "quantitative", "title": "composite without the rung"},
             "ladder": {"type": "nominal", "domain": ["P450 cycle, linear (artefact plan)", "two strong rungs", "one inert rung", "PX-a, four steps", "circuit R = 2, 1, 1; R_M = 1", "circuit R = 8, 1, 1; R_M = 1"]},
             "improvement": {"type": "nominal", "domain": ["additive: +0.01 to the rung", "proportional: +1 % of the rung's headroom"]},
             "if_removed": {"type": "nominal", "domain": ["target still met without it", "target lost without it"]}},
  "layout": {"columns": 3},
  "views": [
   {"id": "g", "type": "scatter", "title": "Gain against the rung's power", "x": "power", "y": "gain", "color": "ladder", "pointSize": 8, "height": 330, "span": 2},
   {"id": "i", "type": "bars", "title": "Improvement", "field": "improvement", "height": 130},
   {"id": "r", "type": "bars", "title": "If the rung is removed", "field": "if_removed", "height": 130},
   {"id": "l", "type": "bars", "title": "Ladder", "field": "ladder", "height": 220, "span": 2}]}}
```

## The circuit ladder: powers from resistances

In the reaction-network package a ladder's powers are not declared but derived. A linear pathway of resistances $R_1,\dots,R_n$ discharging into a medium of resistance $R_M$ has rung powers

$$
\pi_k = \frac{R_k}{R_k + R_{k+1} + \dots + R_n + R_M},
$$

and the composite telescopes: $\prod_k(1-\pi_k) = R_M/R_{\text{tot}}$, so $P = 1 - R_M/R_{\text{tot}}$. Each $R_k/R_{\text{tot}}$ is the step's flux control coefficient in the sense of metabolic control analysis, and the coefficients sum with $R_M/R_{\text{tot}}$ to one.[^circuit]

| Resistances | $R_M$ | Powers | Composite | Control coefficients |
|---|---|---|---|---|
| 2, 1, 1 | 1 | 0.400, 0.333, 0.500 | 0.800 | 0.40, 0.20, 0.20 |
| 8, 1, 1 | 1 | 0.727, 0.333, 0.500 | 0.909 | 0.73, 0.09, 0.09 |

The explainer's two presets ask for 0.80 and 0.90: the first meets its target exactly, the second with a margin. Here the counter-intuitive claim of the previous section takes a concrete form. The rung with the highest power is the one with the largest resistance, which is also the one with the largest control coefficient, the classical rate-limiting step. In this ladder the two readings coincide, because power is derived from the same resistances that define control.

## Closed ladders and rings

A cycle has no target, so the power of a whole cycle has no denominator and the composition law has nothing to compose toward. The paper supplies two invariants of a closed ladder with profile $(\pi_1,\dots,\pi_n)$, taken up to rotation:

$$
\rho = -\sum_{i=1}^{n}\log(1-\pi_i),
\qquad
u = \max\!\Bigl(0,\ 1 - \frac{\operatorname{sd}(\pi)}{\operatorname{mean}(\pi)}\Bigr).
$$

$\rho$ is the *circulation* and $u$ the *uniformity*; $\rho/n$ is the circulation per rung. Both are functions of the multiset of powers, so both are rotation invariants. $\rho$ is additive over arcs and vanishes exactly when every rung is inert. The paper says plainly where $\rho$ adds nothing: for a linear ladder $\rho = -\log(1-P)$ exactly, a monotone reparametrisation of the composite. Its content is that it is defined without a target and is additive around a cycle. The invariant that carries information beyond composite power is $u$: of 4,000 pairs of ladders constructed to share a composite power exactly, 2,755 differed in uniformity.[^closed] The book drew its own 4,000 equal-composite pairs of four-rung ladders and found 2,744 that differ, a construction of its own that need not match the paper's.

A molecule, in the paper's account, is the ladder of its bond commitments ordered by the vacancy they close, with the closed-shell condition as target. Composite power one is shell closure, so the octet and duet rules are the ladder's termination criterion rather than a separate rule, and a ring is a closed sub-ladder. Each commitment carries a letter from an alphabet of graded invariants, depth, articulation, orientation and parity $(n,\ell,m,s)$, whose count at depth $n$ is $C(n) = 2\sum_{\ell=0}^{n-1}(2\ell+1) = 2n^2$.

The paper wrote one expectation into its experiment before running it: *a ring is aromatic exactly when its power profile is invariant under rotation*. It was refuted at once.

| Ring | $n$ | $\rho$ | $\rho/n$ | $u$ | Class |
|---|---|---|---|---|---|
| benzene | 6 | 4.159 | 0.693 | 1.000 | aromatic |
| naphthalene | 10 | 6.931 | 0.693 | 1.000 | aromatic |
| pyridine | 6 | 4.433 | 0.739 | 0.914 | aromatic |
| pyrimidine | 6 | 4.708 | 0.785 | 0.895 | aromatic |
| pyrazine | 6 | 4.708 | 0.785 | 0.895 | aromatic |
| cyclohexane | 6 | 2.403 | 0.400 | 1.000 | saturated |
| cyclopentane | 5 | 2.002 | 0.400 | 1.000 | saturated |
| cyclobutane | 4 | 1.427 | 0.357 | 1.000 | saturated |

Cyclohexane is perfectly uniform and not aromatic. The corrected statement uses both invariants. Circulation per rung separates aromatic from saturated rings with a margin of $+0.293$ (minimum aromatic 0.693, maximum saturated 0.400), and does not separate substituted from unsubstituted aromatics. Uniformity separates pyridine from benzene (0.914 against 1.000), and does not separate benzene from cyclohexane. Neither classifies alone; the pair does. A second registered expectation was refuted too. Uniformity was predicted to be non-monotone in the number of ring letters substituted, a symmetric trisubstitution restoring the pattern's symmetry. It is monotone, $\Delta u = 0.086 \to 0.105 \to 0.107$, because $u$ measures dispersion of the values, and symmetry of a pattern is not sameness of values. A peripheral substitution, by contrast, leaves $u$ exactly unchanged, $\Delta u = 0.000$, since a letter outside the cycle contributes no term: the positional asymmetry an earlier element-free matcher measured without explaining.

```chart
{"caption": "Circulation per rung against uniformity for the paper's rings and the triazine of its substitution series (computed by the book from their stated powers: aromatic C–C 0.5, ring nitrogen 0.62, saturated 0.33, cyclobutane 0.3), over 3,000 random six-rung cycles drawn by the book for context. Click **saturated** and **aromatic** together: no single axis separates them all, but the pair does. Brush the uniformity histogram at 1.0: benzene, naphthalene and the three saturated rings share it. The ring powers are inputs assigned in the paper, not measurements.",
 "spec": {"version": "spectacular/v0", "data": {"url": "09-rings.csv"},
  "fields": {"rho_per_rung": {"type": "quantitative", "title": "circulation per rung ρ/n"}, "uniformity": {"type": "quantitative", "title": "uniformity u"},
             "rho": {"type": "quantitative", "title": "circulation ρ"}, "n": {"type": "quantitative"},
             "ring": {"type": "nominal"},
             "class": {"type": "nominal", "domain": ["aromatic", "saturated", "random (book)"], "palette": {"aromatic": "#c53030", "saturated": "#2b6cb0", "random (book)": "#cbd5e0"}}},
  "layout": {"columns": 3},
  "views": [
   {"id": "s", "type": "scatter", "title": "Two invariants of a closed ladder", "x": "rho_per_rung", "y": "uniformity", "color": "class", "pointSize": 4, "height": 340, "span": 2},
   {"id": "c", "type": "bars", "title": "Class", "field": "class", "height": 130},
   {"id": "u", "type": "histogram", "title": "Uniformity", "field": "uniformity", "bins": 40, "height": 180}]}}
```

The paper lists one more result about inert rungs. A rung is inert exactly when its step-pair has already been traversed (Theorem *inert exactly at repetitions*). The set of individuations a history has determined grows by a union that admits no deletion, and a repeated step adds nothing to it. Termination is then a property of the history, not a declared threshold. Over 2,061 steps of random histories on a seven-state set there were no violations in either direction, with 1,716 fresh steps and 345 inert repetitions, so both branches were populated. Of its 21 checks all pass, two of them by refuting the formulation registered in advance, which is why the paper reports the content rather than the count.

## The contact ladder: gradient elution without the column

The chromatography extension, dcat-ap-plus-chromatography, applies carrier elimination to liquid chromatography. The analyte's stays in the stationary phase are its contacts; the bed, the column geometry and the flow are the carrier. In the dilute, linear regime, two carriers that realise the same contacts give the same readout.[^spec21]

The contact strength follows the composition of the mobile phase reaching the analyte, by the linear-solvent-strength law with two *contact numbers* per analyte for one stationary phase, modifier and temperature:

$$
\ln k(\varphi) = \ln k_{\text{ref}} - S\,(\varphi - \varphi_{\text{ref}}),
$$

with $S$ per natural logarithm (the literature often states it per decimal logarithm, smaller by $\ln 10$). Measure time in column volumes, $\nu = t/t_0$, and let $\xi\in[0,1]$ be the analyte's position along the column. The band moves at the mobile phase's speed divided by $1+k$, and the composition at the band is what the pump delivered a dwell time and a transit earlier:

$$
\frac{d\xi}{d\nu} = \frac{1}{1 + k\bigl(\varphi_p(\nu - \nu_D - \xi)\bigr)}.
$$

The equation contains no column length, diameter, particle size or flow rate. The dwell volume $\nu_D$ belongs to the instrument and is not removed. Substitute $y = \nu - \xi$, the pumped volume whose composition is at the analyte. Then $dy/d\nu = k/(1+k)$ and

$$
\frac{d\xi}{dy} = \frac{1}{k\bigl(\varphi_p(y-\nu_D)\bigr)} = e^{-\ln k_{\text{ref}} + S(\varphi_p - \varphi_{\text{ref}})},
\qquad
\int_0^{y_R}\frac{dy}{k(\varphi_p(y-\nu_D))} = 1,
\qquad \nu_R = y_R + 1.
$$

For a program that is piecewise linear in time, $1/k$ is an exponential of a linear function on every segment, $\int e^{a+by}dy = e^a(e^{b\Delta}-1)/b$. The crossing of 1 is therefore found exactly segment by segment: the package's `elute` has no step size. Its implementation caps exponents where a double overflows and works in log space where the ratio can exceed the largest double. A contact strength too large to move therefore gives an infinite retention time rather than an overflow. The elution composition is what the pump delivered one dead volume before elution, $\varphi_e = \varphi_p(t_R - t_0 - t_D)$. For a linear gradient $\varphi_p = \varphi_0 + G\nu$ from the inlet, with $G$ per column volume, $b = S G$ and $k_0 = k(\varphi_0)$,

$$
\nu_R = 1 + \frac{\ln(1 + b\,k_0)}{b},
\qquad
\varphi_e = \varphi_0 + \frac{\ln(1 + S\,G\,k_0)}{S},
$$

the linear-solvent-strength result. A steeper gradient raises the elution composition by at most $\ln 2/S$ per doubling. The explainer's check, 5 to 95 % in 15 minutes with $t_0 = 0.735$ min and contacts (3.0, 12.0), gives $\varphi_e = 0.6970029985$ at 15.6713 column volumes. The book's port of the code reproduces both to the last printed digit.

```chart
{"caption": "Four analytes moving through a column under the explainer's program: 5 % organic held for 2 min, a linear rise to 99.9 % at 17 min, held to 20 min; t₀ = 0.735 min, dwell 1 min. Each row is a moment of one analyte's passage, integrated by the book from the ladder equation; the endpoints are the exact retention times of the ported elute (A 11.391, B 14.030, C 15.384, D 16.665 min, equal to the explainer's to nine digits). Click **A** and **B**: the same sensitivity S = 12, two units of ln k apart, elute 2.6 min apart. Click **B** and **C**: the same ln k, half the sensitivity, and C waits for a stronger eluent. In the composition panel each analyte leaves when the eluent at its band reaches φ_e.",
 "spec": {"version": "spectacular/v0", "data": {"url": "09-elution.csv"},
  "fields": {"t_min": {"type": "quantitative", "title": "time since injection (min)"}, "position": {"type": "quantitative", "title": "position along the column ξ"},
             "phi_at_band": {"type": "quantitative", "title": "organic fraction at the band"}, "log10_k": {"type": "quantitative", "title": "log₁₀ k at the band"},
             "speed": {"type": "quantitative", "title": "band speed 1/(1+k)"}, "t_R": {"type": "quantitative"},
             "analyte": {"type": "nominal", "domain": ["A: ln k(0.5) = 1, S = 12", "B: ln k(0.5) = 3, S = 12", "C: ln k(0.5) = 3, S = 6", "D: ln k(0.5) = 5, S = 12"]}},
  "layout": {"columns": 3},
  "views": [
   {"id": "p", "type": "scatter", "title": "Position along the column", "x": "t_min", "y": "position", "color": "analyte", "pointSize": 2.5, "height": 320, "span": 2},
   {"id": "a", "type": "bars", "title": "Analyte", "field": "analyte", "height": 160},
   {"id": "f", "type": "scatter", "title": "Composition reaching the band", "x": "t_min", "y": "phi_at_band", "color": "analyte", "pointSize": 2.5, "height": 240},
   {"id": "k", "type": "scatter", "title": "Contact strength at the band", "x": "t_min", "y": "log10_k", "color": "analyte", "pointSize": 2.5, "height": 240, "span": 2}]}}
```

### Transit is free: retention at untested flow rates

The test of the description uses public retention data from RepoRT: ten datasets (0187 to 0196) measured on one C18 column under one program. They cover five flow rates from 0.20 to 0.40 mL/min, in positive and negative ionisation.[^report] The dead volume $V_0 = 0.2205$ mL is the stated hold-up time at 0.3 mL/min times that flow; at flow $F$, $t_0 = V_0/F$ and the dwell time is $V_D/F$. Per compound, the two contact numbers $(\ln k_{0.5}, S)$ are fitted at the training flows, by a grid search and Levenberg–Marquardt steps with central differences, and the retention time is predicted at the others. The baseline with the same number of parameters is $t_R$ affine in $1/F$. The replicate floor is the difference between the two ionisation modes: median 1.0 s, mean 2.0 s over 1,577 pairs.

The full analysis reports, over 360 compounds measured at all five flows:[^flow]

| Design | Test flow | Ladder, mean (median) | Affine in $1/F$ | Affine in $F$ | Same time | Same volume |
|---|---|---|---|---|---|---|
| interpolation (fit 0.20, 0.30, 0.40) | 0.25 | 3.38 (0.90) s | 3.44 s | 7.35 s | 11.04 s | 19.47 s |
| | 0.35 | 4.14 (1.03) s | 4.12 s | 5.77 s | 19.05 s | 15.50 s |
| extrapolation (fit 0.20, 0.25, 0.30) | 0.35 | 4.21 (1.21) s | 6.35 s | 13.05 s | 30.59 s | 27.51 s |
| | 0.40 | 5.04 (1.59) s | 8.10 s | 23.72 s | 40.12 s | 36.60 s |

In interpolation, two contact numbers and the affine law in $1/F$ do equally well, as they should: within the training range any smooth two-parameter curve can follow the data. In extrapolation they part. The ladder's error grows from 4.2 to 5.0 s; the affine law's from 6.3 to 8.1 s. The difference is the content of carrier elimination. The ladder's two numbers belong to the compound and the stationary phase, and the flow enters only through $t_0$, $t_D$ and the program expressed in column volumes. A flow outside the training range therefore asks for nothing the fit did not already determine.

```chart
{"caption": "The book's refit of the flow-rate test: for each of 360 compounds, contact numbers fitted at three flows by a port of the package's fit, retention predicted at the held-out flows, against the affine-in-1/F baseline fitted to the same three points. Signed errors in seconds. Click **extrapolation** in the design bars: the points lean below the diagonal, the ladder's error smaller than the baseline's; click **0.40 mL/min** for the furthest flow. Brush the histogram of absolute ladder errors above 10 s to find the compounds both models miss. The book's means (3.29, 4.02 s in interpolation; 3.84, 4.56 s in extrapolation) are close to, not equal to, the full analysis's, which used a finer grid.",
 "spec": {"version": "spectacular/v0", "data": {"url": "09-flow.csv"},
  "fields": {"affine_error_s": {"type": "quantitative", "title": "affine in 1/F: error (s)"}, "ladder_error_s": {"type": "quantitative", "title": "contact ladder: error (s)"},
             "ladder_abs_s": {"type": "quantitative", "title": "ladder |error| (s)"}, "affine_abs_s": {"type": "quantitative"},
             "lnk_05": {"type": "quantitative", "title": "ln k at φ = 0.5"}, "S": {"type": "quantitative", "title": "sensitivity S"},
             "observed_min": {"type": "quantitative", "title": "observed t_R (min)"}, "phi_e": {"type": "quantitative"},
             "design": {"type": "nominal", "domain": ["interpolation (fit 0.20, 0.30, 0.40)", "extrapolation (fit 0.20, 0.25, 0.30)"]},
             "test_flow": {"type": "nominal", "title": "held-out flow", "domain": ["0.25 mL/min", "0.35 mL/min", "0.40 mL/min"]},
             "compound": {"type": "nominal"}},
  "layout": {"columns": 3},
  "views": [
   {"id": "e", "type": "scatter", "title": "Error of the two models", "x": "affine_error_s", "y": "ladder_error_s", "color": "test_flow", "pointSize": 3, "height": 340, "span": 2},
   {"id": "d", "type": "bars", "title": "Design", "field": "design", "height": 120},
   {"id": "f", "type": "bars", "title": "Held-out flow", "field": "test_flow", "height": 150},
   {"id": "h", "type": "histogram", "title": "Ladder |error| (s)", "field": "ladder_abs_s", "bins": 60, "height": 200},
   {"id": "c", "type": "scatter", "title": "Fitted contact numbers", "x": "lnk_05", "y": "S", "color": "design", "pointSize": 2.5, "height": 200, "span": 2}]}}
```

```chart
{"caption": "Every error the full analysis stored for the flow-rate test, three designs and five models, read from its results file. Click **contact ladder** in the model bars and compare with **affine in 1/F** across designs: equal in interpolation, apart in extrapolation and far extrapolation. Click **same volume as nearest flow**: its medians are small and its means large, a model right for most compounds and badly wrong for some.",
 "spec": {"version": "spectacular/v0", "data": {"url": "09-baselines.csv"},
  "fields": {"mae_s": {"type": "quantitative", "title": "mean absolute error (s)"}, "median_s": {"type": "quantitative", "title": "median absolute error (s)"}, "n": {"type": "quantitative"},
             "model": {"type": "nominal", "domain": ["contact ladder (2 numbers)", "affine in 1/F (2 numbers)", "affine in F (2 numbers)", "same time as nearest flow", "same volume as nearest flow"]},
             "design": {"type": "nominal", "domain": ["interpolation", "extrapolation", "far extrapolation"]},
             "test_flow": {"type": "nominal", "domain": ["0.25 mL/min", "0.30 mL/min", "0.35 mL/min", "0.40 mL/min"]}},
  "layout": {"columns": 3},
  "views": [
   {"id": "s", "type": "strip", "title": "Mean error by model", "x": "mae_s", "y": "model", "color": "design", "pointSize": 7, "span": 2},
   {"id": "m", "type": "bars", "title": "Model", "field": "model", "height": 200},
   {"id": "d", "type": "bars", "title": "Design", "field": "design", "height": 140},
   {"id": "md", "type": "scatter", "title": "Mean against median", "x": "median_s", "y": "mae_s", "color": "model", "pointSize": 6, "height": 220, "span": 2}]}}
```

The second half of the test asks whether shared contacts order compounds as replicates do, whatever the column dimensions, particle size, flow rate or program. Two datasets share contacts when they have the same stationary phase, organic modifier and additives and temperatures within 5 °C. The full analysis compares pairs of datasets with at least 20 shared compounds by the rank correlation of their elution compositions:[^carrier]

| Relation of the two datasets | Pairs | Median rank correlation of $\varphi_e$ |
|---|---|---|
| replicate: same contacts, same carrier | 172 | 0.9974 |
| same contacts, different carrier | 405 | 0.9947 |
| different column, same mobile phase | 2,069 | 0.9533 |
| different organic modifier | 5,090 | 0.9260 |

Changing the carrier costs almost nothing; changing the contacts costs a great deal. The specification quotes an earlier, smaller version of the same analysis over 177 datasets: 0.989 for shared contacts, 0.958 for another column, 0.934 for another modifier.

One transfer the extension refuses. Predicting a column's contacts from tabulated column descriptors, the hydrophobic-subtraction parameters, would let an elution order move to a column never measured. The inverse map from elution to descriptors has negative cross-validated $R^2$ (−0.33 for H, −0.53 for S\*) and a permutation $p$ of about 0.9, so transfer through tabulated descriptors is refused rather than attempted.[^hsm]

```aside The same algebra for a gas
For gas chromatography the carrier is an ideal gas in viscous, isothermal, laminar flow. Mass conservation makes $Pu$ constant along the column, so $P(x)^2$ falls linearly from $P_i^2$ to $P_o^2$, and the hold-up time of an open tube is $t_M = 4\eta L^2(P_i^3-P_o^3)/\bigl(3B_0(P_i^2-P_o^2)^2\bigr)$ with $B_0 = d_c^2/32$. The mean velocity is the outlet velocity times the James–Martin factor $j = \tfrac32(p^2-1)/(p^3-1)$, $p = P_i/P_o$. The closed form agrees with numerical integration of $\int dx/u(x)$ to 0.01 s for inlet pressures of 130 to 450 kPa; a 30 m × 0.25 mm tube at 200 kPa gives $t_M = 106.4$ s and $j = 0.649$. A simulation of the two-state transport process with 4,000 molecules gives a mean elution time of 7,999 against the predicted 8,000.[^spec21b]
```

## Computing steps: what a record lets the catalogue compute

A catalogue record of a chromatography run states some quantities and omits others. The extension's specification 20 declares eight *computing steps*, each a closed form over slots of the same record or a tool. Each comes with its inputs, its output, its unit and the hypotheses under which it holds:

- column volume from flow rate and hold-up time;
- dwell time from dwell volume and flow;
- mean linear velocity from column length and hold-up time;
- the compressibility factor from inlet and outlet pressure;
- the open-tube hold-up time for a gas;
- the retention factor $k = (t_R - t_0)/t_0$;
- the plate number from retention time and peak width;
- and the elution composition by the ladder.

A step whose inputs are not all stated *declines*, naming the missing input. A stated value is never overwritten: where a value is both stated and computable, it is checked, within two combined standard uncertainties.[^spec20]

Notebook 17 runs the steps on ten RepoRT runs (datasets 0187 to 0196) with five compounds each. The compounds are chosen by a fixed rule: present in all ten datasets, eluting between 6 and 14 min in 0187, sorted, five evenly spaced. From 1,644 stated triples it computes 59 values (9 column volumes and 50 retention factors) and declines 130 steps. It checks 1 stated value, the column volume of run 0187: stated 0.2210 ± 0.0020 mL, computed 0.2205 ± 0.0037 mL, consistent. RepoRT states no dwell volume, so no elution composition can be computed from the record. A separate stage applies the convention `dwell:zero` and computes the 50 elution compositions there. Each carries the convention's name and the three hypotheses of the ladder: the analyte is dilute, the contact strength follows the composition reaching it, gradient times are measured from injection.

```chart
{"caption": "Notebook 17's computing steps on ten RepoRT runs, one row per attempted step, rebuilt by the book from the notebook's counts and the RepoRT extracts (the book re-selected the same five compounds and recomputed their retention factors and dwell-zero compositions; run 0189 matches the notebook's printed values). Click a **step** on the left of the flow to see where it ends: the retention factor is always computed, the plate number always declined for want of peak widths. Click **elution composition**: declined in the record's own stage, computed only in the stage that names the dwell:zero convention. The reason bars name each blocker.",
 "spec": {"version": "spectacular/v0", "data": {"url": "09-completion.csv"},
  "fields": {"step": {"type": "nominal"}, "outcome": {"type": "nominal", "domain": ["computed", "checked against the stated value", "declined", "computed under dwell:zero (separate stage)"]},
             "reason": {"type": "nominal"}, "run": {"type": "nominal"}, "value": {"type": "quantitative"}},
  "layout": {"columns": 3},
  "views": [
   {"id": "s", "type": "sankey", "source": "step", "target": "outcome", "title": "Step to outcome", "height": 380, "span": 2},
   {"id": "o", "type": "bars", "title": "Outcome", "field": "outcome", "height": 180},
   {"id": "r", "type": "bars", "title": "Reason for declining", "field": "reason", "height": 200},
   {"id": "u", "type": "bars", "title": "Run", "field": "run", "height": 220, "span": 3}]}}
```

| Run 0189, compound | Retention factor $k$ | $\varphi_e$ under `dwell:zero` |
|---|---|---|
| 1047 | 5.2676 | 0.2909 |
| 310 | 5.4792 | 0.3056 |
| 29 | 6.4316 | 0.3721 |
| 142 | 8.0189 | 0.4828 |
| 645 | 12.2941 | 0.7810 |

The book's recomputation from the RepoRT extracts gives the same five retention factors and compositions to four decimals.

Every computed value is an entity of the Provenance Ontology (PROV-O) generated by a computing step. The step is itself a PROV-O activity whose links are sub-properties of `prov:used` and `prov:generated`. The value's quantity kind and unit are given in Quantities, Units, Dimensions and Types (QUDT). The step's definition is an Internationalized Resource Identifier (IRI) in the extension's namespace, and the convention it applied is a literal on the step. A reader who knows only PROV-O, QUDT and the Data Catalog Vocabulary (DCAT) recovers the records. The extension mints 47 classes and 48 slots of its own. Apart from one property of the Semanticscience Integrated Ontology (SIO) and the dataset classes, none is yet anchored to an established term such as the Chemical Methods Ontology (CHMO) or Allotrope. The blueprint counts that anchoring as work still to do.[^anchor]

## Links: from a stated structure to the public databases

The compound extension, dcat-ap-plus-compound, gives every chemistry extension its join key. Its chain is short and strict. A structure is *stated*, as a simplified molecular-input line-entry system (SMILES) string, an InChI or a molfile. It is *parsed* under a named convention. It is *standardised* under another named convention, `standardise:rdkit-cleanup@1`. The standard InChI and the InChIKey are then computed from the structure, never copied from a stated key, and the computed formula is *checked* against any formula the record states.[^compound]

Identity is reported per level, the skeleton (the first block of the InChIKey) and the full stereochemistry, each as same, different or underdetermined. The explainer computes four keys for glucose with RDKit, all C₆H₁₂O₆ and 180.0634 Da:

| Stated structure | InChIKey | Against D-glucopyranose |
|---|---|---|
| D-glucopyranose | WQZGKKKJIJFFOK-GASJEMHNSA-N | the reference |
| β-D-glucopyranose | WQZGKKKJIJFFOK-VFUOTHLCSA-N | skeleton same; full underdetermined |
| D-galactopyranose | WQZGKKKJIJFFOK-SVZMEOIVSA-N | skeleton same; full different |
| glucose, no stereochemistry | WQZGKKKJIJFFOK-UHFFFAOYSA-N | skeleton same; full underdetermined |

Equal keys are evidence of sameness and never a merge. A structure that only parses after a silent repair is refused. The exit test of the compound lane is that a SMILES string with a leading space, `" CCO"`, is refused as *unparsable* with the sentence "SMILES at position 0: leading whitespace". The remedy given is `parse:trim-whitespace@1`, a named convention that would repair it in the open. On RepoRT's 445 analytes the properties tool agrees with the stated formula for 420 and finds the neutral parent of a stated salt or ion for 21. It differs for 4, one of them a wrong structure in RepoRT itself.

The key reaches outward through identifiers that databases already index. The blueprint distinguishes three kinds. A vocabulary member, such as a ChEBI entity or a UniProt accession, is sent unchanged. A literal that names a thing, such as a compound name, a Chemical Abstracts Service (CAS) number or an InChIKey, goes through an identifier map first, and the share that survives is recorded. A stage identifier is never sent. A link is therefore an identifier the record already carries, the surviving output of a counted map, or a signed commitment. It is never inferred from a matching label.

```chart
{"caption": "The compound chain and the public resources its keys reach, with the licence each states, from the explainer's resource table. Click **InChIKey** to see everything one computed key opens: ChEBI, PubChem, Wikidata, ChEMBL, MassBank and RepoRT under open licences; KEGG restricted; HMDB and UniChem with licences still to confirm. Click **to confirm** in the status bars: a licence stated on a page decides nothing; the licence a snapshot records at retrieval does.",
 "spec": {"version": "spectacular/v0", "data": {"url": "09-links.csv"},
  "fields": {"source": {"type": "nominal"}, "target": {"type": "nominal"},
             "edge": {"type": "nominal", "domain": ["chain", "link out", "consumer"]},
             "status": {"type": "nominal", "domain": ["built", "specified", "open", "restricted", "to confirm"]}},
  "layout": {"columns": 3},
  "views": [
   {"id": "g", "type": "layers", "source": "source", "target": "target", "title": "Chain and links", "height": 420, "span": 2},
   {"id": "s", "type": "bars", "title": "Status", "field": "status", "height": 200},
   {"id": "e", "type": "bars", "title": "Edge", "field": "edge", "height": 140}]}}
```

The maps are where linking stands or falls, and the blueprint reports what each keeps where it has been measured. None of 5,328 metabolomics library spectra carries a structure identifier, so every later step there is starved until identities are committed. Of 796 cytosolic molecules in the reaction network, 548 reach the Kyoto Encyclopedia of Genes and Genomes (KEGG), 239 by a stated identifier and 309 through their conjugate acids and bases. The terms in a record follow the same discipline: a chemical entity is typed as `CHEBI:23367` (molecular entity), its descriptors as terms of the Chemical Information Ontology (CHEMINF), time units as QUDT's `unit:MIN`. Local terms stay in the extension's own namespace until an anchor is found. Water, for instance, is CHEBI_15377 in ChEBI, compound identifier (CID) 962 in [PubChem](https://pubchem.ncbi.nlm.nih.gov/compound/962), Q283 in Wikidata and C00001 in KEGG.[^iri]

The compound extension also carries the two composition laws as tools, `linear-ladder` and `closed-ladder`. It carries one drafted prediction too, which joins the threads of this page. The prediction asks whether a typed word of ladder letters, representing a molecule, predicts the universal elution positions the chromatography extension offers better than a Morgan fingerprint of radius 2. The test is drafted and not run; the blueprint asks that a hydrophobicity baseline be added to it.

## What it has been tested against

- **The composition law and its invariants.** 21 registered checks in the categorical-ladder paper's validation script, two of them passing by refutation. Rotation deviations of $3.6\times10^{-15}$ for $\rho$ and $4.4\times10^{-16}$ for $u$ over 2,000 random cycles, and the identity $\rho = -\log(1-P)$ over 500 linear ladders.
- **The plan check.** artefact's refusal of the P450 plan at 0.9475 against 0.95, on the installed version.
- **The elution solver.** Agreement with the linear-gradient closed form, with explicit Euler integration as the step shrinks, with and without dwell, for steps and ramps, and at extreme contact numbers without overflow. The explainer's four retention times, reproduced by the book's port to nine digits.
- **Public retention data.** 360 compounds at five flow rates; 177 and later about 290 datasets for elution order under shared contacts.
- **The computing steps.** 59 computed, 1 checked and 130 declined on ten RepoRT runs, recomputed here.
- **The compound tools.** Properties checked against RDKit; 445 RepoRT analytes against their stated formulas.

## Limits

- **The categorical ladder's powers are inputs.** The ring profiles (0.5, 0.62, 0.33) are assigned, not measured or derived, and the paper records this as the principal limitation of its chemical part. Its aromaticity result is a statement about the invariants of profiles it chose, not an improvement on the electronic account of aromaticity.
- **Which sensitivity is physical is open.** Additive and proportional improvement give opposite answers about where control lies; the paper narrows its earlier claim rather than choosing.
- **The contact ladder assumes dilution and locality.** Overloaded columns and analyte–analyte interactions violate it, and the dwell volume, which belongs to the instrument, must be stated or supplied by a named convention.
- **Two numbers per compound per phase system.** A new stationary phase needs new measurements; transfer through tabulated column descriptors is refused.
- **Anchoring is missing.** The chromatography terms are not yet mapped to CHMO or Allotrope, so they compile back to receivers as carried local terms.
- **The compound chain is partly built.** Standardisation, the InChI and InChIKey computation, microspecies, substructure search, similarity and estimates are specified and not yet in the Rust core. The glucose keys above were computed with RDKit, not by the extension.

## Current state

**Built.** The composition law, circulation and uniformity, with the paper's validation; artefact's plan check on declared powers; the circuit ladder in the reaction-network package. The chromatography extension's contact ladder, transport and carrier-gas formulas, eight computing steps, its own stage and the validation notebooks on RepoRT, with a Rust core in progress on a separate branch. The compound extension's Rust core for properties (Hill formula with charge, element counts, ring count, monoisotopic and molar mass) and the two ladder tools.

**Partial.** The compound chain: SMILES parsing under named conventions, kekulization and implicit hydrogens are built in the Rust core, with exact properties checked against RDKit in Rust, Python and TypeScript tests. Standardisation, the standard InChI and InChIKey, protonation at a medium, substructure search, similarity and model estimates are specified.

**Proposed.** The chromatography program for the 38 high-performance liquid chromatography (HPLC) runs and the elution tool under artefact's tool contract, waiting on artefact's next release. Anchoring of the local terms; the drafted test of ladder words against fingerprints on elution positions.

The categorical-ladder paper is public in the [borgia](https://github.com/fullscreen-triangle/borgia) repository, and the views on this page are drawn with [spectacular](https://github.com/fullscreen-triangle/spectacular). The chromatography and compound extensions are private. The sibling pages on [hinde](08-hinde.html), the blueprint these extensions are built to, and on the [graphicalProcessViewer](10-graphical-process-viewer.html), which applies the same stated-or-supplied discipline to a catalytic mechanism, carry the threads further.

Borgia's ladders and links are given, for now, to selected people who will use them and say where they break. The author can be contacted through the portfolio.

[^borgia]: The borgia repository, `README.md`; the explainer *Ladders and links*, part 1.
[^n1]: hinde blueprint, "Raised by the extension pages", item N1.
[^paper]: *Categorical ladders*, `docs/publications/categorical-ladder/categorical-ladder.tex` in the borgia repository, Definitions *floor*, *rung, power, ladder*; Theorems *multiplicative composition*, *inertness*, *carrier elimination*; Remarks *one failure mode, two names* and *what is not claimed*.
[^p450]: hinde blueprint, "The path of a value", section "Checks before any cost".
[^pxa]: hinde blueprint, "Build order", the P450 lane (PX); the P450 extension sheet, "Measured".
[^sens]: `categorical-ladder.tex`, section "Sensitivity: a correction", Propositions *additive sensitivity* and *proportional sensitivity is flat*, Remark *what this does to the prior claim*.
[^circuit]: The explainer *Ladders and links*, the circuit ladder and its presets; the reaction-network package `ladder.py` in the homo-sapien extension.
[^closed]: `categorical-ladder.tex`, sections "Closed ladders", "The inert rung is the repeated step", "Molecules as closed ladders", "Aromaticity: a refuted formulation" (Table *rings*, Theorem *corrected statement*), and "Validation" (Table *subst*, Remark *a second registered expectation refuted*). The book's own draw is in `stories/products/scripts/09-ladders.py`.
[^spec21]: dcat-ap-plus-chromatography, `docs/specification/21-elution.md`, sections "The contact ladder" and "Rules" (`EL1`–`EL5`); `src/dcat_ap_plus_chromatography/ladder.py` (module docstring, `elute`, `_segment_crossing`, `linear_gradient`, `fit_contact_numbers`). The book's line-for-line port is `stories/products/scripts/09-ladders.py`.
[^report]: RepoRT, under the Creative Commons Attribution-ShareAlike 4.0 licence: Kretschmer, F., Harrieder, E.-M., Hoffmann, M. A., Böcker, S. and Witting, M. (2024) RepoRT: a comprehensive repository for small molecule retention times, *Nature Methods* 21, 153–155. Extracts committed at `docs/notebooks/data/report/` (`flow-series.csv`, `datasets.csv`, `programs.csv`, `compounds.csv`); RepoRT states no dwell volume.
[^flow]: `docs/notebooks/data/report/results/flow-rates.json`; method in `docs/notebooks/src/14-contact-ladder.py`. The specification quotes the notebook's coarser rerun (means 3.2–5.1 s, replicate mean 1.8 s); the results file and the book's recount give a replicate mean of 2.0 s.
[^carrier]: `docs/notebooks/data/report/results/contacts-and-carrier.json`; the smaller analysis is quoted in `21-elution.md`, "Measured".
[^hsm]: `docs/notebooks/data/report/results/hsm-transfer.json`; the chromatography extension sheet in the hinde blueprint, "Open".
[^spec21b]: `21-elution.md`, sections "The carrier gas" and "Measured" (notebooks 12 and 13).
[^spec20]: dcat-ap-plus-chromatography, `docs/specification/20-computing-steps.md` (rules `CS1`–`CS8`); notebook `docs/notebooks/src/17-computing-steps.py` and its printed outputs.
[^anchor]: hinde blueprint, "What the extensions showed" and "Compile-back today"; dcat-ap-plus-chromatography `README.md`.
[^compound]: dcat-ap-plus-compound, `README.md`; the explainer *Ladders and links*, the compound chain and the glucose keys; the compound extension sheet and the exit test of the compound lane (CMP) in the hinde blueprint.
[^iri]: The explainer *Ladders and links*, the tables of IRIs, resources and licences, and of maps retained; hinde blueprint, "Linking out".

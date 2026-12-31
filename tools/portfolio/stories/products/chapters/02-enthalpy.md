+++
title = "Enthalpy"
tagline = "Distributed knowledge with no coordinator."
division = "research"
label = "Coordinator-free distributed knowledge"
field = "Distributed knowledge"
family = "knowledge"
card = "Each holder answers anonymous questions only with the values its own data rule out; what is known is what all answers together leave possible, with no one in charge."
dek = "A research project run as one computer in which every person keeps their own AI and their own data. A question goes out as a file that names no one, each node answers with the cells it can exclude, and a value is settled when the exclusions, taken together, leave one cell."
+++

A research group rarely holds its knowledge in one place. One member has chromatography runs on a laboratory computer, another a notebook of measured values, a third a stack of papers with tabulated constants, a fourth a script that converts one quantity into another. Each of them now also works with an AI model of their own, under their own account. When one of them needs a number, the usual routes are poor. A shared database requires someone to own it and everyone to surrender their data to it. A message to the group reveals what the asker is working on and why. A coordinating server, or a coordinating agent, becomes the single place where everything is known and everything can fail.

Enthalpy is a small system built to remove the coordinator. Its README describes it in one sentence: "A project as one computer."[^readme] Every person keeps working with their own AI and their own data. A question goes out as a **contract**, a file that names no one. Every node answers from what its holder can witness, and what leaves a node is never data but **acts**: statements of which values the holder can rule out. What the project knows is what all those acts, taken together, leave possible. No one computes it on behalf of the others. Anyone holding the shared folder can compute it, and every node does.

This page takes the system apart in the order its explainer does. It starts with the vocabulary, the arithmetic of exclusion and the standings computed from it, then the release boundary that keeps raw data at home. Next come the contracts that carry only a gap and the rule by which a contract closes with no one to close it. Last come the modules that compute values and the two engines that compute the same answers. It then examines a synthetic record of 200,000 acts and states what the design does not hide and what is not yet built. Every figure is computed by the book from the system's own rules and published numbers; where the book re-implements a rule to make a figure, it checks the re-implementation against the system's own output.

## Eight words

The design rests on a short vocabulary, and the explainer gives it as a table.[^explainer-words] The examples come from the system's demonstration, a six-holder project with small invented data. It concerns the retention of caffeine and related compounds on a reversed-phase column.

| Word | Meaning | Example from the demonstration |
|---|---|---|
| **item** | The thing a value belongs to | `caffeine@C18-A` |
| **respect** | The kind of value, with its own grid of cells | retention factor: 0 to 20 in steps of 0.05, so 400 cells |
| **position** | One item on one respect | caffeine × retention factor |
| **holder** | A node: one person, their AI, their private data | ana, ben, chi, dan, eve, fay |
| **act** | An appended line in the holder's file, identified by the hash of its content | `within`, `decline`, `rest`, `commit`, `apart`, `install` |
| **standing** | What all acts on a position leave, computed every time it is read | determined, contested, open, assumed … |
| **contract** | A question as a file: item, respect, and what must hold | `{"item":"caffeine@C18-A","requires":"determined","respect":"retention_factor"}` |
| **rest** | "I looked at this state and have nothing to add" | each node rested on all six contracts |

Two of the words carry most of the weight. A **respect** fixes, once and for all, what the project can tell apart. A respect once used is never redefined, because "the meaning of every cell would otherwise change under the acts that already name it". A new resolution is a new respect.[^schema] An **act** is the only thing the system keeps. Everything else, including the answer to every question, is recomputed from the acts whenever it is read.

## An answer is what it rules out

The central idea is stated in the explainer as a claim. An answer is not a value but the set of cells it leaves possible, and answers from different holders intersect, so "a value can be settled by people who each know only part of it."[^explainer-exclusion]

### Cells instead of numbers

A quantity respect is an interval $[\ell, h)$ read at a resolution $\rho$. It has

$$N = \left\lceil \frac{h - \ell}{\rho} \right\rceil$$

cells, and cell $c$ stands for $[\ell + c\rho,\ \ell + (c+1)\rho)$. The retention factor of the demonstration runs from 0 to 20 at $\rho = 0.05$, so $N = 400$. A listed respect is a finite set of named cells; the peak shape of the demonstration has three, `symmetric`, `tailing` and `fronting`.

A measured value is never a point. A reading $v \pm u$ becomes the cells its interval touches,

$$C(v, u) = \bigl[\,c(v - u),\ c(v + u)\,\bigr], \qquad c(x) = \left\lfloor \frac{x - \ell}{\rho} + 10^{-9} \right\rfloor,$$

clipped to the range. The small constant keeps a value printed as 0.3 from falling into the cell below through binary rounding.[^schema] The act that carries the reading is a `within` act. It names the cells, and every other cell is excluded.

The choice has a consequence the specification makes explicit. Floating-point numbers never enter an act's identity, "because two languages print them differently". A measured value is kept as the cells it excludes to.[^acts] Two implementations, one in Python and one in Rust, can therefore hash the same act to the same identity.

### Intersection

For a position $\pi$, let $A(\pi)$ be the set of witnessing `within` acts on it, from all holders, and $C(a)$ the cells act $a$ names. What remains possible is

$$P(\pi) \;=\; \bigcap_{a \in A(\pi)} C(a).$$

Split by holder, $A(\pi) = \bigcup_h A_h(\pi)$, and the intersection regroups:

$$P(\pi) \;=\; \bigcap_h P_h(\pi), \qquad P_h(\pi) = \bigcap_{a \in A_h(\pi)} C(a).$$

The union of everyone's acts is the intersection of what each holder left possible. Nothing in this requires any holder to see another holder's data, only their cells. And it allows the case the system "exists for", in the words of its standings module: a position determined by several holders together although none of them determines it alone.[^standing]

### The worked case: caffeine

The demonstration was built so that this case occurs once. Four holders say something about the retention factor of caffeine. Ana and ben compute it with a shared module from retention and hold-up times they measured; chi and eve state it from literature tables. What each of them released, in cells of 0.05:

| Holder | How | Cells released | Interval | Bits disclosed |
|---|---|---|---|---|
| ana | computed with the module | 89 – 91 | [4.45, 4.60) | $\log_2(400/3) = 7.06$ |
| ben | computed, released in blocks of 2 cells | 88 – 91 | [4.40, 4.60) | $\log_2(400/4) = 6.64$ |
| chi | stated | 90 – 91 | [4.50, 4.60) | $\log_2(400/2) = 7.64$ |
| eve | stated | 88 – 90 | [4.40, 4.55) | $\log_2(400/3) = 7.06$ |
| all four | intersection | 90 | [4.50, 4.55) | $\log_2 400 = 8.64$ |

No row leaves one cell. All four together leave only cell 90, the interval [4.50, 4.55). The standing is **determined**, and the system records how: "from ana, ben, chi, eve; only jointly."[^explainer-exclusion] The last column anticipates the disclosure arithmetic below. No holder gave away more than 7.64 bits about caffeine, yet the project as a whole knows 8.64 bits, everything a 400-cell respect can say.

```chart
{"caption": "The cells each holder of the demonstration left possible for the retention factor, on the respect's 0.05 grid (the book's re-computation of the demonstration's released acts). Click **caffeine** in the compound bars: four rows of two to four cells, and the row *all together* holding only 4.50. Click **theobromine**: ana's computed cells (1.55–1.60) and dan's measured cells (2.05–2.10) share nothing, and there is no row *all together*. Brush the strip to keep a range of retention factors; click **stated** or **computed** to see which holders came by their value how.",
 "spec": {"version": "spectacular/v0", "data": {"url": "02-demo-cells.csv"},
  "fields": {"cell": {"type": "nominal", "title": "cell (lower edge of k)", "domain": ["1.40", "1.45", "1.50", "1.55", "1.60", "1.65", "1.70", "1.75", "1.80", "1.85", "1.90", "1.95", "2.00", "2.05", "2.10", "2.15", "2.20", "2.25", "4.20", "4.25", "4.30", "4.35", "4.40", "4.45", "4.50", "4.55", "4.60", "4.65", "4.70", "4.75"]},
             "holder": {"type": "nominal", "domain": ["ana", "ben", "chi", "dan", "eve", "all together"]},
             "compound": {"type": "nominal"}, "method": {"type": "nominal", "domain": ["computed", "measured", "stated", "intersection"]},
             "k_low": {"type": "quantitative", "title": "retention factor k (cell's lower edge)"}},
  "layout": {"columns": 2},
  "views": [
   {"id": "m", "type": "matrix", "title": "Cells left possible, by holder", "x": "cell", "y": "holder", "height": 260, "span": 2},
   {"id": "c", "type": "bars", "title": "Compound", "field": "compound"},
   {"id": "me", "type": "bars", "title": "How the holder came by it", "field": "method"},
   {"id": "s", "type": "strip", "title": "The same cells on one axis", "x": "k_low", "y": "holder", "color": "method", "pointSize": 5, "span": 2}]}}
```

### Merging is a set union

An act is identified by the SHA-256 hash of its canonical JSON: sorted keys, no spaces, raw UTF-8, no floats. The same act written twice is one act. Merging two records is a set union, which is commutative, associative and idempotent.[^acts] Each node appends only to its own file, so no two nodes ever write the same file. Reading the project's state is the union of the files. The shared place can be any synchronised folder.

```aside Why a union is enough
In the language of distributed systems, a record of acts is a *grow-only set*, the simplest conflict-free replicated data type. Two replicas that have seen the same acts, in any order and with any repetitions, hold the same set. Because every standing is a function of the set alone, two nodes that hold the same acts compute the same standings, with no protocol for agreeing on them. The price is that nothing can be deleted: an act once released stays released, and a mistaken one can only be outweighed, contradicted or left out by whoever uses it. A tampered act shows itself, because its content no longer hashes to its identity; where two copies claim one identity, the one whose content hashes to it is kept, "so a forged copy cannot shadow the act it imitates."[^standing]
```

A consequence follows directly from the intersection. Adding acts can only shrink $P(\pi)$. A position can move from open to narrowed to determined, and from determined to contested, but nothing can widen it again. The test suite checks the corresponding property of the whole system: running the six nodes in the reverse order settles every position and every contract the same way.[^tests-order]

## Standings, and the weakest premise

Nothing stores "the answer." Every read recomputes what the acts allow and records how the value was reached. The explainer's claim is that a derived answer is only as strong as its weakest premise.[^explainer-standing] The machinery distinguishes three grounds. Acts made by `measured`, `computed` or `stated` methods **witness**: they rest on something the holder read, computed or measured. A model's statement is `model`: unconfirmed until something witnesses it. A **commitment** that two names are one thing (for instance, that `1,3,7-trimethylxanthine` is caffeine) is the holder's declared choice.

The standing of a position follows a fixed order of tests. Write $W$ for what the witnessing acts leave, $U$ for what remains once unrefuted model statements are added, and $S$ for what the class of names held the same leaves:

| Standing | Condition | Meaning |
|---|---|---|
| **contested** | $\lvert W\rvert = 0$ | witnessed acts exclude every cell: a clash of facts, someone erred |
| **determined** | $\lvert W\rvert = 1$ | witnessed acts leave one cell |
| **unconfirmed** | $\lvert W\rvert > 1,\ \lvert U\rvert = 1$ | one cell remains only once a model's statements count |
| **assumed** | $\lvert U\rvert > 1,\ \lvert S\rvert = 1$ | one cell remains only under a commitment |
| **narrowed** | $1 < \lvert W\rvert < N$ | some cells excluded, more than one left |
| **open** | $\lvert W\rvert = N$ | nothing excluded |

A model statement never makes a position determined, and a commitment never does either.[^standing] A model statement that witnessed acts exclude is reported as **refuted**. A determined position is **corroborated** when at least three holders force it alone:

$$F(\pi) = \{\,h : \lvert P_h(\pi)\rvert = 1\,\}, \qquad \text{corroborated} \iff \lvert F(\pi)\rvert \ge 3.$$

The demonstration contains each case once.[^explainer-standing] Caffeine's retention factor is determined, but $F$ is empty: it is known only jointly. Caffeine's peak shape is determined and corroborated, since ana, ben and chi each name `tailing` alone. Theobromine is contested. And 1,3,7-trimethylxanthine, which no one has measured, is **assumed** to have caffeine's value, through ben's commitment that the two names are one compound.

### Commitments

A commitment is an act of kind `commit` asserting that two names denote the same thing. The standings module joins the commitments that stand into classes of names by union–find, and for each class intersects the witnessed sets of its members, respect by respect. No act confirms a commitment; the record can only test it. Each commitment has one of four statuses:[^standing]

- **refuted**: on some shared respect the two names' witnessed sets are disjoint, or a witnessed `apart` act says they differ;
- **contested**: the class's members leave nothing in common on some respect, although no two of them are disjoint;
- **exercised**: a value of either name is witnessed, so the commitment carries it to the other;
- **idle**: no act touches either name.

A refuted commitment leaves the class, and the name it carried a value to falls back to what is witnessed of it. The tests show both directions: a commitment carries a value as assumed and is refuted by a difference; three commitments can be contested together while none is refuted alone.[^tests-core]

### Why clashes are pairwise on a line and not on a list

The test suite contains a pair of tests that look like a technicality and rest on a theorem. The theorem reads: "a clash of intervals is pairwise; listed cells clash as a set only."[^tests-core] When witnessed acts on a quantity leave nothing, the standings module names the acts that clash. It finds them by looking for disjoint pairs, and on a quantity it always finds one.

The reason is Helly's theorem in one dimension, which has a two-line proof. Let the acts name intervals $[a_i, b_i]$. Their intersection is $[\max_i a_i,\ \min_j b_j]$, which is empty exactly when $\max_i a_i > \min_j b_j$. Take $i^*$ attaining the maximum left end and $j^*$ attaining the minimum right end: then $a_{i^*} > b_{j^*}$, so intervals $i^*$ and $j^*$ are themselves disjoint. Any empty intersection of intervals contains a disjoint pair, and that pair identifies two holders of whom at least one erred.

On a listed respect no such pair need exist. Three acts naming $\{a, b\}$, $\{b, c\}$ and $\{a, c\}$ meet two at a time but have nothing in common. The standings then report the clash as a set (`pairwise: false`) and name all the acts involved. The figure below shows how often each case arises when acts are drawn at random.

```chart
{"caption": "Why a clash on a quantity always has a culprit pair. The book's Monte Carlo: 800 draws for each number of acts (2 to 6) of random intervals on a 54-cell line, and of random two- or three-cell subsets of a four-cell listed respect. Click **quantity: intervals** in the respect bars: every contested draw has a disjoint pair, and *clash only as a set* stays empty, as Helly's theorem requires. Click **listed: four cells**: about half of the contested draws clash only as a set. Click a cell of the matrix to see one number of acts.",
 "spec": {"version": "spectacular/v0", "data": {"url": "02-clash.csv"},
  "fields": {"respect": {"type": "nominal"}, "acts": {"type": "nominal", "title": "acts on the position", "domain": ["2 acts", "3 acts", "4 acts", "5 acts", "6 acts"]},
             "outcome": {"type": "nominal", "domain": ["not contested", "clash with a disjoint pair", "clash only as a set"]}},
  "layout": {"columns": 2},
  "views": [
   {"id": "r", "type": "bars", "title": "Respect", "field": "respect"},
   {"id": "o", "type": "bars", "title": "Outcome", "field": "outcome", "color": "respect"},
   {"id": "m", "type": "matrix", "title": "Outcome by number of acts", "x": "acts", "y": "outcome", "height": 220, "span": 2}]}}
```

## Only cells leave a node

The demonstration's holders keep their raw retention and hold-up times on their own machines. The explainer states the rule as a claim. Raw data never leave, and a holder's policy names which respects may leave, how coarsely, and a budget in bits per item. Because every released act stays in the record, disclosure is always computable, and an act that would pass the budget becomes a decline.[^explainer-release]

### The boundary

Every act passes the holder's release boundary before it is appended. A holder's policy names, per respect:[^release]

- whether acts on it may leave at all; a respect not named never leaves;
- `coarsen`: a quantity is released in blocks of $k$ cells, so a reading $[a, b]$ is widened to $\bigl[\,k\lfloor a/k\rfloor,\ k(\lfloor b/k\rfloor + 1) - 1\,\bigr]$;
- `groups`: a listed respect is released by groups of cells;
- `budget_bits`: how much the holder's released acts may exclude, in total, for one item on this respect.

Only the cells leave. The reading as written, which can carry more precision than a cell, is stripped, and so is the name of the private table it came from. The one source that may leave is the digest of a module, which any node can fetch and rerun.[^release] The test suite checks the strongest form of the claim on the demonstration's files. None of the raw numbers of the holders' private tables, and none of their file or column names, appears anywhere in the shared record.[^tests-field]

### Bits

Disclosure is measured as the information the holder's acts have excluded:

$$I_h(\pi) \;=\; \log_2 \frac{N}{\lvert P_h(\pi)\rvert}.$$

The measure is zero when nothing is excluded and $\log_2 N$ when one cell remains; for the 400-cell retention factor, 8.64 bits is everything. An interval of three cells discloses $\log_2(400/3) = 7.06$ bits; on the three-cell peak shape, naming one shape discloses $\log_2 3 = 1.58$ bits. The budget counts the holder's own acts on the position together, because the record keeps them all:

$$\text{release } a \iff \log_2 \frac{N}{\bigl\lvert P_h(\pi) \cap C(a)\bigr\rvert} \;\le\; B_h(\text{respect}).$$

An act that fails the test becomes a `decline` naming the reason. A budget never comes back, because released acts are never withdrawn.[^release] An act that would exclude nothing new is declined as well ("already released"), so a holder cannot be made to repeat itself.

In the demonstration, fay is the only holder with data on paraxanthine. Her node computes its retention factor with the module and arrives at two cells; releasing them would disclose $\log_2(400/2) = 7.64$ bits against fay's budget of 3. Fay's node releases a decline instead: "budget: releasing would exclude 7.64 bits of 3 for this item." When dan asks for caffeine's raw retention time, ana and ben, who hold it, decline because no policy names the respect, and the contract closes as **declined**.[^explainer-release]

```chart
{"caption": "Disclosure, $\\log_2(N/n)$, against the number of cells $n$ an act leaves, for the demonstration's two respects, with every act the demonstration released marked on it. Click **released by a holder** in the series bars: the ten points sit between 6.6 and 7.6 bits on the retention factor and at 1.58 bits on the peak shape. Click **declined: over budget** in the outcome bars: fay's paraxanthine value, which would have disclosed 7.64 bits against a 3-bit budget. Brush the bits histogram to find which holders gave away the most.",
 "spec": {"version": "spectacular/v0", "data": {"url": "02-disclosure.csv"},
  "fields": {"cells_left": {"type": "quantitative", "title": "cells the act leaves possible"}, "bits": {"type": "quantitative", "title": "bits disclosed"},
             "series": {"type": "nominal", "domain": ["retention factor, 400 cells", "peak shape, 3 cells", "released by a holder"]},
             "holder": {"type": "nominal"}, "outcome": {"type": "nominal"}, "budget": {"type": "nominal", "title": "holder's budget"}},
  "layout": {"columns": 2},
  "views": [
   {"id": "curve", "type": "scatter", "title": "Bits against cells left", "x": "cells_left", "y": "bits", "color": "series", "pointSize": 3, "height": 320, "span": 2},
   {"id": "s", "type": "bars", "title": "Series", "field": "series"},
   {"id": "o", "type": "bars", "title": "Outcome", "field": "outcome"},
   {"id": "h", "type": "bars", "title": "Holder", "field": "holder"},
   {"id": "b", "type": "histogram", "title": "Bits", "field": "bits", "bins": 40}]}}
```

### What a budget allows

The boundary never widens a reading to fit the budget; it releases it as the policy coarsens it, or declines. The holder's lever is therefore the coarsening. Inverting the disclosure measure gives the smallest block a reading must occupy to pass a budget $B$:

$$n \;\ge\; \frac{N}{2^{B}}.$$

On the 400-cell retention factor, a budget of 8 bits forbids only a single cell ($n \ge 1.56$, so two cells suffice). A budget of 3 bits requires $n \ge 50$ cells, an interval 2.5 wide in $k$. Fay's 3-bit budget is in effect a policy that paraxanthine's retention factor is released, if at all, only to within an interval 2.5 wide, an eighth of the respect's range. Her node coarsens nothing, so no reading she holds can pass. The book's sweep below makes the trade visible for one reading at $k = 4.52$.

```chart
{"caption": "The release boundary for one reading at k = 4.52 on the 400-cell retention factor (the book's sweep, by the specification's rules), for uncertainties from 0.0025 to 0.5, six coarsenings and three budgets. Click **3 bits** in the budget bars and then **released** in the outcome bars: nothing gets through but readings coarsened to 32-cell blocks that straddle a block edge and so leave 64 cells; an uncoarsened reading would need an uncertainty above 1.2 to touch 50 cells. Click **8 bits** and **declined**: only the narrowest uncoarsened readings, which touch a single cell. Brush the scatter's upper left to see which coarsenings keep the most information.",
 "spec": {"version": "spectacular/v0", "data": {"url": "02-boundary.csv"},
  "fields": {"uncertainty": {"type": "quantitative", "title": "reading's uncertainty u (in k)"}, "bits": {"type": "quantitative", "title": "bits the released act would disclose"},
             "coarsen": {"type": "nominal", "title": "coarsen (cells per block)", "domain": ["1", "2", "4", "8", "16", "32"]},
             "budget": {"type": "nominal", "domain": ["3 bits", "5 bits", "8 bits"]},
             "outcome": {"type": "nominal", "domain": ["released", "declined"]},
             "cells_released": {"type": "quantitative", "title": "cells released"}},
  "layout": {"columns": 2},
  "views": [
   {"id": "sc", "type": "scatter", "title": "Bits against the reading's uncertainty", "x": "uncertainty", "y": "bits", "color": "coarsen", "pointSize": 2.5, "height": 320, "span": 2},
   {"id": "b", "type": "bars", "title": "Budget", "field": "budget"},
   {"id": "o", "type": "bars", "title": "Outcome", "field": "outcome"},
   {"id": "c", "type": "bars", "title": "Coarsening", "field": "coarsen"},
   {"id": "n", "type": "histogram", "title": "Cells released", "field": "cells_released", "bins": 50}]}}
```

```aside What the budget counts, and what it does not
The budget is kept per item and per respect, which is what the specification defines. It does not follow information across respects. A retention factor is a function of a retention time and a hold-up time, $k = (t_R - t_0)/t_0$, so releasing $k$ narrows the pair $(t_R, t_0)$ to a band in the plane even when neither respect may leave. In the demonstration the pair never leaves in any form, and a band in two dimensions does not determine either coordinate, so no raw time is recoverable from the record. The observation is the book's, not the specification's: a budget measured respect by respect bounds what each respect discloses, not what the respects disclose about each other.
```

## Modules, and judgment where answers are used

Ana and ben do not hold retention factors. They hold retention and hold-up times, and compute the factor with a **module**. A module computes one respect from others, for one item at a time. It is installed by an act that names the digest of its bytes and of its manifest. The manifest holds the respects it reads and writes, and its cases, inputs with the outputs its author expects.[^modules]

### Portable and bounded

A portable module is WebAssembly that imports nothing: no clock, no files, no network. The host checks this before the first run, so a module can only return its output, and the output still has to pass the release boundary. It runs under a fuel limit of fifty million units, which stops a module that never returns. It exports exactly three things: its memory, an `alloc` function and a `run` function. The `run` function takes JSON input and returns JSON output packed into a 64-bit pointer and length.[^modules] A **native** module, by contrast, runs only where a node's configuration maps its name to a local command. Elsewhere it is declined with that reason "instead of pretending to run."[^modules]

### The retention factor

The demonstration's only module computes the chromatographic retention factor and propagates its uncertainty to first order for independent inputs.[^module] With $t_R$ the retention time and $t_0$ the hold-up time,

$$k = \frac{t_R - t_0}{t_0}, \qquad \frac{\partial k}{\partial t_R} = \frac{1}{t_0}, \qquad \frac{\partial k}{\partial t_0} = -\frac{t_R}{t_0^{2}},$$

so that

$$u_k^{2} \;=\; \left(\frac{u_{t_R}}{t_0}\right)^{2} + \left(\frac{t_R\, u_{t_0}}{t_0^{2}}\right)^{2}.$$

The module declines when the hold-up time is not positive and when a peak elutes before the hold-up time ("it is not retained"). Its manifest carries three cases.[^module-json] The first is a worked example of the whole chain: $t_R = 5.0$, $t_0 = 1.0$, each $\pm 0.01$ min, gives $k = 4.0$ and

$$u_k = \sqrt{0.01^2 + (5.0 \times 0.01)^2} = \sqrt{0.0026} = 0.05099.$$

The reading $4.0 \pm 0.051$ touches cells 78 to 81, four cells, and a node that released it uncoarsened would disclose $\log_2(400/4) = 6.64$ bits. The second case, $t_R = 2.5$, $t_0 = 1.25$ with no uncertainty, gives exactly $k = 1.0$, a single cell. Under ana's policy (a budget of 8 bits, no coarsening) that act would be declined, because one cell is 8.64 bits; under ben's (blocks of two cells) it would leave as two cells, 7.64 bits. The third case is the decline for a peak eluting at 0.5 min against a hold-up time of 1.0.

The second derivative term is the one that matters in practice. Because $u_k$ carries $t_R/t_0^{2}$, a late peak on a short column turns a small hold-up uncertainty into a wide interval, and so into fewer bits disclosed. The figure sweeps the module over a grid of times.

```chart
{"caption": "The retention-factor module over a grid of retention times (1.5–15 min) and hold-up times (0.6–2.0 min), both read to ±0.01 min, or the retention time to ±0.02 min (the book's grid; the module's own two numerical cases are marked). Click **1** in the cells-touched bars: these readings are so narrow that a holder with ana's policy (8 bits, no coarsening) declines them; click **declined** to confirm. Click **8 or more** and see where they sit: late peaks at short hold-up times. Click **module case** in the last bars to find the manifest's cases on the scatter.",
 "spec": {"version": "spectacular/v0", "data": {"url": "02-module.csv"},
  "fields": {"k": {"type": "quantitative", "title": "retention factor k"}, "u_k": {"type": "quantitative", "title": "propagated uncertainty u_k"},
             "tR_min": {"type": "quantitative", "title": "retention time (min)"}, "t0_min": {"type": "quantitative", "title": "hold-up time (min)"},
             "cells_touched": {"type": "nominal", "title": "cells the reading touches", "domain": ["1", "2", "3", "4", "5", "6", "7", "8 or more"]},
             "u_tR": {"type": "nominal", "title": "uncertainty of the retention time"},
             "budget_8_coarsen_1": {"type": "nominal", "title": "under 8 bits, no coarsening", "domain": ["released", "declined"]},
             "bits_coarsen_2": {"type": "quantitative", "title": "bits after coarsening to 2-cell blocks"},
             "row": {"type": "nominal", "domain": ["grid", "module case"]}},
  "layout": {"columns": 2},
  "views": [
   {"id": "ku", "type": "scatter", "title": "Uncertainty against value", "x": "k", "y": "u_k", "color": "cells_touched", "pointSize": 2.5, "height": 300},
   {"id": "tt", "type": "scatter", "title": "Where in the times", "x": "t0_min", "y": "tR_min", "color": "cells_touched", "pointSize": 2.5, "height": 300},
   {"id": "c", "type": "bars", "title": "Cells touched", "field": "cells_touched"},
   {"id": "rel", "type": "bars", "title": "Released under ana's policy", "field": "budget_8_coarsen_1"},
   {"id": "u", "type": "bars", "title": "Retention-time uncertainty", "field": "u_tR"},
   {"id": "r", "type": "bars", "title": "Row", "field": "row"},
   {"id": "b2", "type": "histogram", "title": "Bits under ben's coarsening", "field": "bits_coarsen_2", "bins": 30, "span": 2}]}}
```

### No check where the answer is produced

The most unusual decision in the design concerns who checks a module. An earlier version had nodes verify a module's conformance cases before running it. The current one does not. The explainer states the position as a claim. No node checks anything before it answers, not even a module someone else wrote, and a result computed with a module carries the module's digest. The AI that asked "chooses what helps its task and leaves out the rest, right or wrong."[^explainer-judgment]

The reasoning in the node's documentation is that a module someone else's AI wrote is that holder's own tool, and nobody has to run it. A node runs it only if its policy allows it (from holders it trusts to install, or by digest), and only to answer a contract. "A wrong result is still information; against other answers it shows as a clash."[^node] The function that reruns a module's cases, `conformance()`, remains. It serves as a tool for whoever judges a result, not as a gate on the producing side.[^modules]

Theobromine is the demonstration's case. Ana computes its retention factor with the module from her times and gets [1.55, 1.65); dan measured it in his notebook as [2.05, 2.15). The two do not overlap. One of them is wrong, and the record shows it as **contested**, with both sources named, instead of hiding it behind a check. Whoever asked can rerun the module's cases, compare ana's inputs (which never left her node) with dan's method, ask a third holder, or leave theobromine out.

## A contract carries only the gap

The explainer's claim about contracts is the one that gives the system its shape. The asker's AI knows what it already has and why it needs the rest; only the missing piece goes out, and it names no one. "Each contract is an isolated subtask: another AI can answer it, but cannot know why it was needed or how it will be used."[^explainer-contracts]

A contract is a file in the shared place whose content is exactly three keys and whose name is the SHA-256 of that content:

```
contracts/f7c0ab9e2dfc….json
{"item":"caffeine@C18-A","requires":"determined","respect":"retention_factor"}
```

There is no asker, no time and no words in it. The asker's own node keeps the question in words, its time and its reason in a private file in its home, which never leaves. Only the browser view served from that node marks those contracts as the holder's own. Two people asking the same thing write the same file, "so the shared place cannot even count how often a gap was asked."[^contracts] The requirement is one of two values, `determined` or `corroborated`. A file that is anything else is rejected with one of three fixed reasons, worded identically in Python and Rust: "not a contract", "id does not match content", "unknown respect".[^contracts]

What a holder can answer is never written by the holder. A **profile**, the system's account of what each holder is, is derived from the released acts alone. It holds the respects a holder has witnessed values on, what it computed and declined, the modules it installed and how many contracts it looked at.[^standing] "Nothing here is a description someone gave of themselves."

## Closing a contract with no one to close it

A contract has no owner who could declare it answered, and no server that could time it out. The specification's answer is the `rest` act. Every node looks at every contract. If it can add something, it does; if not, it appends a rest naming the exact state it looked at. A contract is closed when every member has rested on the current state, and its outcome is computed like everything else.[^explainer-closure]

### The state a node looked at

The state of a position is a digest:

$$\text{seen}(\pi) \;=\; \mathrm{SHA\text{-}256}\bigl(\operatorname{sorted}\ \{\,\text{ids of acts on }\pi,\ \text{commitments on its item},\ \text{installs writing its respect}\,\}\bigr).$$

Rests themselves are left out, so resting does not reopen anything. A rest is timeless: its `at` field is empty, so the same rest written twice is one act.[^acts] When any act bearing on the position is added, the digest changes. Every rest on it then goes stale, and every member is waiting again. "Nobody schedules this."[^explainer-closure] A node skips every contract on which it has already rested at the current digest. A project in which nothing changes therefore costs nothing. The test suite checks that a node stepping again after the fixed point appends nothing and does not even log a probe.[^tests-contracts]

The members are the holders with acts in the shared place. A contract is closed when every member's rests include the current digest:

$$\text{closed}(c) \iff \forall m \in \text{members}:\ \ \text{rest}\bigl(m, c, \text{seen}(\pi_c)\bigr) \in A.$$

Its outcome is then read off the position's standing, in a fixed order:[^standing]

| Outcome | When |
|---|---|
| **convergent** | determined, as required (corroborated, if that was required) |
| **contested** | witnessed acts on the position leave nothing (reported at once) |
| **open** | some member has not looked since the position last changed |
| **assumed** | every member has looked; one cell only under a commitment |
| **unconfirmed** | every member has looked; one cell only with model statements |
| **declined** | every member has looked; none released a value, and some said why not |
| **starved** | every member has looked, and no one had anything on the position |
| **uncorroborated** | determined, but fewer than three holders force it alone |
| **underdetermined** | every member has looked, and more than one cell remains |

### The demonstration, act by act

The demonstration's set-up appends two acts: ana installs the module, and ben commits that 1,3,7-trimethylxanthine is caffeine. Four holders post six contracts. Then a loop steps every node in turn until a full round adds nothing. The source describes the loop as standing in "for nodes running on their own machines."[^demo] The book re-implemented the step rule from the specification and ran it on what each holder can say. It reaches the demonstration's published end state exactly: a fixed point after three rounds, 58 acts, six contracts closed with nobody waiting.[^explainer-closure]

Round 1 holds 36 acts: nine `within` acts, three declines and 24 rests. Round 2 holds 20 acts, all of them rests. Round 3 adds nothing. The rests of round 2 are the cost of having no coordinator: they are the nodes that had looked at a position before a later node in the round changed it, looking again.

```chart
{"caption": "Every act of the demonstration in order, from the book's re-implementation of the step rule (it reproduces the published 3 rounds and 58 acts). The strip runs left to right through the sequence; each row is a holder. Click **round 2** in the round bars: only rests remain, and the matrix shows which holders had to look again at which contract. Click **paraxanthine / retention factor** in the matrix's columns: five rests in round 1, fay's decline, and six rests at the new state. Click **within** in the kind bars to see who answered what.",
 "spec": {"version": "spectacular/v0", "data": {"url": "02-trace.csv"},
  "fields": {"seq": {"type": "quantitative", "title": "order in the record"},
             "round": {"type": "nominal", "domain": ["set-up", "round 1", "round 2"]},
             "holder": {"type": "nominal", "domain": ["ana", "ben", "chi", "dan", "eve", "fay"]},
             "kind": {"type": "nominal", "domain": ["install", "commit", "within", "decline", "rest"]},
             "method": {"type": "nominal"}, "on": {"type": "nominal", "title": "contract or position"}},
  "layout": {"columns": 2},
  "views": [
   {"id": "s", "type": "strip", "title": "The record, act by act", "x": "seq", "y": "holder", "color": "kind", "pointSize": 7, "span": 2},
   {"id": "r", "type": "bars", "title": "Round", "field": "round", "color": "kind"},
   {"id": "k", "type": "bars", "title": "Kind of act", "field": "kind"},
   {"id": "m", "type": "matrix", "title": "Holder by contract", "x": "on", "y": "holder", "height": 260, "span": 2}]}}
```

The end state, as both the demonstration and the re-implementation compute it:

| Contract | Outcome | Why |
|---|---|---|
| caffeine / retention factor | convergent | determined jointly by ana, ben, chi and eve |
| caffeine / peak shape | convergent | corroborated: ana, ben and chi each force `tailing` |
| theobromine / retention factor | contested | ana's computed [1.55, 1.65) against dan's measured [2.05, 2.15) |
| paraxanthine / retention factor | declined | fay holds it; her budget forbids releasing it |
| caffeine / retention time | declined | ana and ben hold it; no policy names the respect |
| 1,3,7-trimethylxanthine / retention factor | assumed | only ben's commitment gives it a value |

The test suite adds the cases the demonstration does not contain. A gap no one holds closes as **starved**; when a holder then measures it, the position's digest changes, all six nodes are waiting again, and after another run the contract settles as **underdetermined**. A contract on caffeine's retention factor that requires corroboration closes as **uncorroborated**, because no single holder forces the value.[^tests-contracts]

### What closure costs

The book's derivation of the cost of closure, from the step rule, is short. Take one contract, $N$ members and $a$ holders who answer it (with a value or a decline). Each answerer answers once and rests once the position has stopped changing. A member with nothing to add rests once on the state it sees, and must rest again if an answer arrives after it looked. With nodes stepping one after another, as in the demonstration, the number of rests is

$$R_{\text{seq}} \;=\; N + \#\{\text{members with nothing to add that step before the last answerer}\},$$

and with every node reading the same state at the start of a round,

$$R_{\text{sync}} \;=\; 2N - a.$$

With no answer at all, $R = N$. Applied to the demonstration's six contracts in its order of nodes, the first formula gives $7 + 6 + 8 + 11 + 6 + 6 = 44$ rests. The total is the demonstration's count (24 in round 1, 20 in round 2). Paraxanthine is the expensive contract: fay, the only holder, steps last, so the five nodes before her rest once on the empty state and once on her decline.

Two consequences follow. First, closure costs between one and two rests per member per contract, for any number of members, and the bound does not depend on how many answer. Second, the order matters for the count but not for the result. Running the demonstration's nodes in reverse order, the book's re-implementation reaches the same six outcomes in the same three rounds with 63 acts instead of 58. The extra acts arise because fay, stepping first, now forces four other contracts to be looked at again. The test suite checks the result's independence of order; it does not compare the counts.[^tests-order]

The three rounds are not specific to six holders. In the demonstration no answer depends on another holder's answer: modules read only the holder's own sources. Every answerer therefore answers in round 1, the position stops changing within that round, everyone rests on the final state in round 2, and round 3 is empty. The bound holds for any number of nodes under that premise. A project in which one contract's answer became the input of another node's module would need one more round for each link of such a chain.

```chart
{"caption": "The book's simulation of the step rule at scale: 2 to 100 members, 20 contracts, each member holding something on each contract with probability p, nodes stepping in a random order (sequential) or all reading the same state (synchronous); three runs per setting. The simulated rest counts match the two formulas in the text exactly. Brush the scatter: rests per member per contract never leave the band between 1 and 2. Click **synchronous** to see the band's top, $2 - a/N$; click **0.05** in the p bars to see the cost fall when few members hold anything. Click **2** in the rounds bars: the runs in which no member held anything.",
 "spec": {"version": "spectacular/v0", "data": {"url": "02-closure.csv"},
  "fields": {"holders": {"type": "quantitative", "title": "members N"}, "rests_per_member_per_contract": {"type": "quantitative", "title": "rests per member per contract"},
             "schedule": {"type": "nominal", "domain": ["sequential", "synchronous"]}, "p_holds": {"type": "nominal", "title": "p (member holds the position)", "domain": ["0.05", "0.2", "0.5"]},
             "rounds": {"type": "nominal", "title": "rounds to the fixed point", "domain": ["2", "3"]},
             "answers": {"type": "quantitative"}, "rests": {"type": "quantitative"}},
  "layout": {"columns": 2},
  "views": [
   {"id": "c", "type": "scatter", "title": "Cost of closure", "x": "holders", "y": "rests_per_member_per_contract", "color": "schedule", "pointSize": 3, "height": 320, "span": 2},
   {"id": "s", "type": "bars", "title": "Schedule", "field": "schedule"},
   {"id": "p", "type": "bars", "title": "Probability of holding", "field": "p_holds"},
   {"id": "r", "type": "bars", "title": "Rounds", "field": "rounds"},
   {"id": "a", "type": "scatter", "title": "Rests against answers", "x": "answers", "y": "rests", "color": "p_holds", "pointSize": 2.5}]}}
```

## The holder's own AI does the work

A second design position concerns what contracts may ask for. The explainer puts it bluntly: the personal AI handles "about nine tasks in ten" on its own. When it meets something search does not resolve, it asks other AIs for the specific information it lacks, "never for a module or other work". It then builds what it needs from the answers. "If it asked others to do the work, there would be no reason to have it."[^explainer-work]

The mechanism enforces the first half of the position and leaves the second as a claim. There is no field in which to ask for work: a contract has exactly three keys, and anything else is rejected as "not a contract". The holder's model sits at the two ends of the system and never in the middle.[^agent] At one end it **reads**: it turns a question in words into positions of the schema. It is shown only the schema and the item names the record already holds, never any data. A model's reading is held to the schema, so an unknown respect becomes a stated assumption, not a position. At the other end it may **answer**, if the holder's policy allows it and the holder's sources and modules have nothing. It then states what it believes as a `within` act with method `model`. Such an act never makes a position determined and is marked refuted when witnessed acts exclude it. Everything between, the intersection, the standings, the release boundary, is computed without a model. The configured provider may be a commercial API, any endpoint that speaks the chat-completions protocol, or none, in which case questions are read by matching words and nothing is answered.

The explainer is explicit about the status of the second half: "This is a design position, not a measured result. The tests show that contracts can only ask for information. Whether nine tasks in ten need no contract has not been measured."[^explainer-work]

## Two engines, and a record of 200,000 acts

The Python package is the reference implementation and the prototype. A Rust crate, `enthalpy-engine`, computes the same standings for large records. Parity tests compare whole outputs between the two, except for a human-readable text field, with bits equal to within $10^{-6}$. They run on the demonstration, on a synthetic record, on contracts and their states, and on a tampered and a malformed act, which both engines reject alike.[^engine]

For timing, the engine ships a deterministic generator of synthetic records. It uses a linear congruential generator, so that a synthetic record is the same on every machine, and writes acts by fixed proportions. Of every hundred acts, 80 are intervals one to forty cells wide on a quantity respect $k$ of 10,000 cells, around each item's true cell. One in fifty of those intervals is centred 3,000 cells away so that some positions are contested. Of the rest, 12 are readings of a four-cell listed respect and six are contracts, each with a rest on a state that never existed. The last two are commitments between two random items.[^synth] The explainer reports one measurement on a record of 200,000 acts over 10,001 items and 50 holders. Writing it took 84 s, and computing its standings 34 s, including verifying every act's hash. The explainer calls the measurement "one run … not tuned and not repeated, so treat it as an order of magnitude."[^explainer-engines]

The book regenerated the same record with the engine's own generator and default seed, and computed its standings with the engine: 92 s to write and 16 s to compute, again in one untuned run. It then re-implemented the generator and the standing rules in standard-library Python and obtained the engine's counts exactly. There are 19,074 positions. On $k$, 3,276 are determined, 3,656 narrowed, 2,212 contested and 857 unconfirmed; on the shape respect, 6,810 are determined and 2,263 narrowed.

```chart
{"caption": "The standing of every position in the engine's synthetic record of 200,000 acts (the book's standard-library re-computation, which matches the engine's own output count for count). Click **contested** in the status bars: 2,212 positions on k, about 22 % of items, from a generator in which only one act in fifty is wrong. Click **determined** and then **yes** in the corroborated bars: 226 positions, all on the shape respect, none on k. Brush the acts histogram to see how the share of contested positions grows with the number of acts on a position.",
 "spec": {"version": "spectacular/v0", "data": {"url": "02-synth.csv"},
  "fields": {"status": {"type": "nominal", "domain": ["determined", "unconfirmed", "narrowed", "contested"]},
             "respect": {"type": "nominal"}, "corroborated": {"type": "nominal", "domain": ["yes", "no"]},
             "acts": {"type": "quantitative", "title": "acts on the position"}, "witnesses": {"type": "quantitative", "title": "holders witnessing"},
             "bits": {"type": "quantitative", "title": "bits excluded"}, "contract": {"type": "nominal", "title": "a contract asks for it"}},
  "layout": {"columns": 2},
  "views": [
   {"id": "st", "type": "bars", "title": "Standing", "field": "status", "color": "respect"},
   {"id": "rs", "type": "bars", "title": "Respect", "field": "respect"},
   {"id": "a", "type": "histogram", "title": "Acts on the position", "field": "acts", "bins": 40},
   {"id": "cr", "type": "bars", "title": "Corroborated", "field": "corroborated"},
   {"id": "b", "type": "scatter", "title": "Bits excluded against holders witnessing", "x": "witnesses", "y": "bits", "color": "status", "pointSize": 2, "height": 300, "span": 2}]}}
```

Three features of the record follow from the rules, and the book checks each against the counts.

**Contested positions are many because wrong acts are few but intersections are strict.** Each item carries on average $200{,}000 \times 0.80 / 10{,}001 \approx 16$ acts on $k$, of which four in five are witnessing, about 12.8. A wrong witnessed act lies 3,000 cells from the truth and contests the position by itself. With wrong acts independent at rate $q = 0.02$ and the number of witnessed acts approximately Poisson,

$$\Pr(\text{contested}) \;\approx\; 1 - e^{-12.8\,q} \;=\; 1 - e^{-0.256} \;=\; 0.226,$$

against the record's $2{,}212 / 10{,}001 = 0.221$. One wrong act in fifty becomes one contested position in four or five. That is the intended behaviour, not a defect: the system refuses to average a clash away, and the standings name the disjoint pair for whoever wants to resolve it.

**No value of $k$ is corroborated.** The generator's intervals run from `lo` to `lo + width` with a width of at least one, so every act on $k$ names at least two cells. A holder forces a cell alone only by intersecting two of its own acts on the same item, which is rare with 50 holders and 16 acts per item. All 3,276 determined values of $k$ are determined jointly, the case the system exists for.

**Every commitment is refuted.** All 4,017 commitments pair two random items whose true values differ, and the first shared respect on which their witnessed sets are disjoint refutes them. No position in the record is therefore assumed.

## The browser view

The command `enthalpy serve` draws, per position, one row per holder with what that holder's released acts leave possible and a band for what all of them leave together. It also shows the contracts, who narrowed what, the bits each holder released, the modules with the holders who answered with them, and the commitments. Started from a node's home, it adds that holder's budgets and the words of the holder's own contracts; started from the shared folder alone, it shows what anyone holding that folder could compute.[^serve]

Its security design is narrow by intent. The server listens on the loopback interface only. A random token is made for each process and handed to the browser in the URL fragment, which browsers never send to a server; the page then sends it in a header. The token is never written to disk. Requests without it are refused. So are requests whose Host header names anything other than the loopback address, so that a page on another site cannot reach the server by rebinding a domain name to the local machine. The served state carries cells, never raw values. Four tests check each of these properties.[^serve]

## What a contract does not hide

A contract carries no asker, so nothing in it links two contracts to one person. The specification lists three things that still can, and says so in the same document that describes the contracts:[^readme-limits]

- **The gap itself.** A contract about one compound says that someone works with it. How finely the asker's model splits a problem decides how much each piece shows.
- **The transport.** A shared folder synchronised by a version-control system puts an author on every commit, and some synchronisation tools record which device wrote a file. Contracts need a channel that carries no author, or the name returns one layer down.
- **Timing.** Files appear when they are written. A contract that appears shortly before one node's acts start can point at that node. Rests carry no time, and the asker's node treats its own contracts like everyone else's, but the synchronisation can still show who wrote first.

There is a fourth limit, which the explainer records under what is not shown. The demonstration runs all nodes against one folder on one machine, and synchronisation between machines "is assumed to deliver files and has not been run."[^explainer-exclusion]

## Where the ideas come from

The explainer names three sources.[^explainer-open] One is the constraint view, in which an answer is an exclusion and a derived answer carries the weakest standing of its premises. It comes from the author's ontology papers on individuation by exclusion and relational partitioning chains. Error-budgeted contracts come from an earlier system of the author's. The principle of having no orchestrator comes from a composition argument. Items that are each constrained give results constrained in the same way. A result assembled from constrained answers therefore needs no further authority to be trusted as far as its parts are.

Two neighbouring pages describe related systems in the same family: [Buhera](01-buhera.html), a research operating system, and [Staged Hegel Federated Query (HFQ)](03-staged-hfq.html), a plan language for questions answered across federated knowledge graphs.

## Current state

The explainer reports the system as run on 8 December 2026. In that run 47 of 47 tests passed in 57 s, and a six-node demonstration reached its fixed point in three rounds with every contract closed. The shared place held 58 acts, no node released a raw time, and the Python and Rust engines agreed on every standing.[^explainer-top]

| Part | State |
|---|---|
| Acts, identities, merge by union, tamper detection | built and tested |
| Standings: determined, corroborated, contested, unconfirmed, assumed, narrowed, open; commitments | built and tested |
| Release boundary: named respects, coarsening, groups, budgets in bits | built and tested |
| Contracts with no asker; rests; nine contract outcomes; closure with no coordinator | built and tested, on one machine |
| Portable WebAssembly modules under fuel; native modules where installed | built and tested (one real module) |
| Rust engine with the same standings; synthetic generator | built; parity tested; timed once |
| Browser view, loopback only, token-paired | built and tested |
| Holder's model reading questions and stating unconfirmed values | built; tested with a stub model, not with a live model answering contracts |
| Synchronisation between machines | assumed, not run |
| "Nine tasks in ten need no contract" | a design position, not measured |

The explainer also lists open items found while it was written, and the book's reading of the repository adds two. The README's opening paragraph still says that modules "run on every node that reproduces their conformance cases". Its paragraph on the view still mentions "the hosts that checked them"; both predate the removal of producing-side checks. The demonstration's docstring says three holders compute with the module. The record shows two, ana and ben: fay ran it too, but her budget turned the result into a decline.[^explainer-open] The command-line help for the demonstration describes "a five-holder project". The demonstration has six holders.[^cli] And the test that the order of nodes does not change what is settled compares outcomes only. In the book's re-implementation, the reverse order reaches the same outcomes with five more rests.

Enthalpy is given, for now, to selected people who will run it on a real project and say where it breaks. The author can be contacted through this portfolio.

[^readme]: enthalpy `README.md`, opening paragraph and "The idea in six rules".
[^explainer-words]: Explainer "Enthalpy, theory and evidence", section "Eight words carry the whole design".
[^schema]: enthalpy `python/src/enthalpy/schema.py`, module docstring and `Respect.cells_for_value`, `Respect._cell`.
[^acts]: enthalpy `python/src/enthalpy/acts.py`, module docstring; `canonical`, `_no_floats`; `rest` ("It carries no time: looking twice at one state is one act").
[^explainer-exclusion]: Explainer, section "Answers exclude, and exclusions from different holders intersect", including the paragraph "What this does not show"; the hero figure gives the four holders' cells.
[^standing]: enthalpy `python/src/enthalpy/standing.py`: module docstring (status table), `dedupe`, `compute`, `_contract_state`, `profiles`, `_clash`, `_commitments`.
[^tests-order]: enthalpy `python/tests/test_field.py`, `test_the_order_nodes_run_in_does_not_change_what_is_settled`.
[^explainer-standing]: Explainer, section "Standings are computed, and a derived answer is only as strong as its weakest premise".
[^tests-core]: enthalpy `python/tests/test_core.py`: `test_clash_of_intervals_is_pairwise`, `test_listed_cells_can_clash_as_a_set_only`, `test_commitment_carries_a_value_as_assumed_and_is_refuted_by_a_difference`, `test_commitments_can_be_contested_together_and_none_refuted`.
[^explainer-release]: Explainer, section "Only cells leave a node, and what each holder has given away is a number", with its disclosure meter.
[^release]: enthalpy `python/src/enthalpy/release.py`, module docstring, `coarsen` and `release`.
[^tests-field]: enthalpy `python/tests/test_field.py`, `test_raw_data_never_leave_a_node`.
[^modules]: enthalpy `python/src/enthalpy/modules.py`, module docstring, `FUEL`, `check_portable`, `conformance`.
[^module]: enthalpy `modules/retention-factor/src/lib.rs`, module comment and `compute`.
[^module-json]: enthalpy `modules/retention-factor/module.json`, `cases`.
[^explainer-judgment]: Explainer, section "Answers are judged where they are used, not where they are produced".
[^node]: enthalpy `python/src/enthalpy/node.py`, module docstring and `Node.step`, `Node.runnable`.
[^explainer-contracts]: Explainer, section "A contract carries only the gap; why it was asked stays with the asker".
[^contracts]: enthalpy `python/src/enthalpy/contracts.py`, module docstring, `_check_shape`, `parse`, `write`; the three reasons are shared with `engine/src/lib.rs`.
[^explainer-closure]: Explainer, section "Every contract closes without a coordinator", and the figures row at the top of the page (3 rounds, 6 of 6 contracts closed, 58 acts).
[^tests-contracts]: enthalpy `python/tests/test_contracts.py`: `test_a_node_does_not_look_again_at_what_has_not_changed`, `test_a_gap_no_one_holds_is_starved_and_a_new_act_reopens_it`, `test_corroboration_can_be_required`.
[^demo]: enthalpy `python/src/enthalpy/demo.py`, module docstring, `build` and `run`. The book's re-implementation is `stories/products/scripts/02-demo.py`; its inputs are the released cells, declines and budgets the explainer publishes, not the holders' private tables.
[^explainer-work]: Explainer, section "Your own AI does the work; contracts ask only for information".
[^agent]: enthalpy `python/src/enthalpy/agent.py`, module docstring ("at the two ends and never in the middle").
[^engine]: enthalpy `engine/src/lib.rs`, crate comment; `python/tests/test_engine.py`.
[^synth]: enthalpy `engine/src/main.rs`, `Lcg` and `synth`. The book's re-run used the engine's defaults (seed 7, 50 holders, items = acts / 20 + 1) on 10 December 2026; its standard-library re-implementation is `stories/products/scripts/02-synth.py`.
[^explainer-engines]: Explainer, section "Two engines compute the same standings".
[^serve]: enthalpy `python/src/enthalpy/serve.py`, module docstring; `python/tests/test_serve.py`; explainer, section "The browser view shows what anyone holding the shared folder could compute".
[^readme-limits]: enthalpy `README.md`, "What a contract does not hide"; the explainer repeats the list in its section "What a contract does not hide".
[^explainer-open]: Explainer, section "Open items found while writing this page", including "Where the ideas come from".
[^explainer-top]: Explainer, opening figures row.
[^cli]: enthalpy `python/src/enthalpy/cli.py`, the help text of the `demo` subcommand.

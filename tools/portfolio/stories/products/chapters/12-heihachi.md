+++
title = "Heihachi Studio"
label = "Music production"
field = "Music production"
family = "sound"
card = "A one-click studio whose every bounce is measured and recorded, whose sounds are declared as targets with resolutions, and whose live sets several people play through one record."
dek = "A digital audio workstation built on a runtime that keeps the relation between what was decided and what it produced, with three small languages, a trackpad played as an effects pad, live sets shared between studios, and a sibling reader of the imprints a recording chain leaves in audio."
download = { glob = "HeihachiStudio-*-windows-setup.exe", platform = "Windows 10 and 11, 64-bit" }
+++

A finished mix is the end of a long argument that leaves almost no record. A session file stores state: which devices sit on which channels with which parameters. A bounce stores output: the samples those devices produced. Neither stores the relation between them, which is what a later question is usually about. Why does the second version of the bass sit better than the fourth? What did the saturator actually do to the snare? Which of twenty rejected takes was the one that sounded like this and not like those? The relation cannot be recovered afterwards, because the two directions are not symmetric: a bounce can be regenerated from a session, but a session cannot be regenerated from a bounce. If the relation is to exist, it has to be recorded while it is being made.[^explainer-gap]

Heihachi is a system built around that observation. At its centre is a micro-kernel, a runtime graph that records every value emitted into it, with the resolution at which the value was obtained. Three small languages write into it: **mishima** (`.mma`) asks questions of the record, **sangoma** (`.sgn`) declares what a sound must satisfy and now renders it, and **machtig** (`.mix`) describes live sets of whole tracks played on decks. **Heihachi Studio** is a digital audio workstation built on the kernel and packaged as a Windows installer. **tsuchi** is a sibling program that reads the physical imprints a recording chain leaves in audio. The repository is public as [heihachi](https://github.com/fullscreen-triangle/heihachi).

The figures are computed by the book from the system's own code and parameters; each port is named with its checks.

## Six parts and one rule

| Part | What it is |
|---|---|
| **heihachi** | The runtime: a graph of production subtasks and a monotone record of every value emitted into it |
| **mishima** `.mma` | Asks questions of the record. A search must say what it excludes, and ends in closure or an honest decline |
| **sangoma** `.sgn` | Builds sounds by declaring what the result must satisfy, at stated resolutions; refused before rendering when that is unreachable |
| **Heihachi Studio** | A one-click DAW on the kernel: stems, mixer, reference master, arrangement, tags, plans, a pad and an assistant that writes checked text |
| **machtig** `.mix` | Live sets of whole tracks on decks, played by several people from their own machines through one shared record |
| **tsuchi** | Reads recording-chain imprints and reports present, absent, incoherent or open |

Every part follows one rule, which the design document for the newest parts states as its first principle: the assistant never changes audio, a session or a mix directly.[^design-rule] A request in plain words, from the person or from the assistant, becomes **text** in one of the languages (`.sgn`, `.mma`, `.mix`, or a `.plan`). A **checker** accepts the text or refuses it, naming the line, the rule and a remedy. Only accepted text changes **values in the record**, each written as `value#floor`. **Engines** (the offline renderer, the decks, the pad, MIDI out) read those values and project them onto audio and MIDI. Every change is therefore readable, diffable and refusable.

## The runtime records relations and cannot fail

### One operation

The kernel's nodes are **subtasks of production**: "the transient of this bass", "the width of this pad". A node is identified by its subtask, so two analyses that reach the same question land on the same node. Each node carries a **bag of chunks**, executable realisations such as a spectral measurement, an annotation lookup or a model's reading, and a growing collection of **values**. The kernel's entire semantic content is one operation: execute every chunk in a node's bag and advance the record once per emission, without selecting, ordering or inspecting. A chunk that raises an error does not stop the run; its message becomes a value of kind `anomaly` on that node, and the next chunk runs.[^explainer-kernel]

### Every value states its resolution

A value carries a channel, a magnitude, a unit, a kind, the channels it was computed from, and a **floor**. The floor is never optional and never zero: the constructor refuses a non-positive floor, so a claim of exact measurement cannot be written down at all.[^graph-floor] Floors are derived from the instrument, not asserted. For a spectral centroid computed from a 4096-point transform at 44.1 kHz, the floor is the bin width,

$$\Delta f = \frac{f_s}{N} = \frac{44\,100}{4096} = 10.77\ \text{Hz};$$

for a correlation estimated from $n$ samples it is $1/\sqrt{n}$; for a level it is the quantisation step near that level; and for a true peak measured by an $L$-times oversampler it is the oversampler's worst-case under-read,

$$\epsilon_{\text{TP}} = -20\log_{10}\cos\!\left(\frac{\pi}{2L}\right), \qquad \epsilon_{\text{TP}}(L{=}4) = 0.688\ \text{dB}.$$

The explainer's table shows real readings of a synthesised bass:[^explainer-kernel]

| Channel | Value | Floor | Where the floor comes from |
|---|---|---|---|
| `level.peak` | −3.075 dBFS | 0.00038 | the quantisation step |
| `level.crest` | 6.874 dB | 0.00076 | two levels differenced |
| `spectrum.centroid` | 221.006 Hz | 10.767 | 44100/4096, the bin width |
| `spectrum.low_ratio` | 0.806 | 0.00049 | one bin of the band |
| `stereo.correlation` | 1.000 | 0.00389 | $1/\sqrt{n}$ |
| `loudness.true_peak` | dBTP | 0.688 dB | the 4× oversampler's worst under-read |

A centroid of 221 Hz therefore means 221 ± 10.77 Hz; anything claimed more finely is a claim about an artefact.[^tutorial-measure]

### Why there is no exit code

A verdict presupposes a comparison of an achieved value with an expected one. The graph provides no vocabulary in which an expectation can be written, so no quantity the runtime computes can carry the meaning of a verdict (Paper I, Theorem 4.2).[^readme-results] Runs therefore complete, because nothing branches on what an emission contains, and the trajectory is not a schedule: over one six-node catalogue, 36 runs induced 6 distinct causal edge relations. The completion experiment runs chains of 4 to 32 nodes in which every $\operatorname{round}(1/d)$-th node raises an error, for anomaly densities $d$ from 0 to 0.5, through the kernel and through a runtime that halts on the first error.[^exp-completion]

```chart
{"caption": "The validation record of the run-to-completion experiment: 48 cells of chain length × anomaly density, each run by the heihachi kernel and by a runtime that halts on its first error (copied from the experiment's JSON, not recomputed). Click **heihachi kernel** in the runtime bars: every point sits at 1, the whole chain. Click **halt on error** and then **32** in the length bars: at a density of 40 % the halting runtime reaches 3 nodes of 32, the 9.4 % the papers quote, and abandons 29. Brush the abandoned histogram to find the cells that lost most.",
 "spec": {"version": "spectacular/v0", "data": {"url": "12-completion.csv"},
  "fields": {"runtime": {"type": "nominal", "domain": ["heihachi kernel", "halt on error"]},
             "length": {"type": "nominal", "title": "chain length (nodes)", "domain": ["4", "8", "12", "16", "20", "24", "28", "32"]},
             "density": {"type": "quantitative", "title": "anomaly density"},
             "density_label": {"type": "nominal", "title": "anomaly density", "domain": ["0 %", "10 %", "20 %", "30 %", "40 %", "50 %"]},
             "reached": {"type": "quantitative", "title": "nodes reached"},
             "share_reached": {"type": "quantitative", "title": "share of the chain reached"},
             "abandoned": {"type": "quantitative", "title": "nodes abandoned"}},
  "layout": {"columns": 2},
  "views": [
   {"id": "sc", "type": "scatter", "title": "Share of the chain reached", "x": "density", "y": "share_reached", "color": "runtime", "pointSize": 5, "height": 300, "span": 2},
   {"id": "rt", "type": "bars", "title": "Runtime", "field": "runtime"},
   {"id": "ln", "type": "bars", "title": "Chain length", "field": "length"},
   {"id": "dl", "type": "bars", "title": "Anomaly density", "field": "density_label"},
   {"id": "ab", "type": "histogram", "title": "Nodes abandoned", "field": "abandoned", "bins": 30}]}}
```

### "Why did this happen?" is a minimum cut

Every emission records the channels it read, so the record is a provenance graph, and accountability for an outcome is answered after the fact as a minimum cut: the set of emissions jointly necessary for it. Writing $w(u,v) \ge \varepsilon > 0$ for the weight of a contact, with $\varepsilon$ the declared floor, the accountable set for an outcome $t$ traced back to sources $s$ is

$$C^{*} = \arg\min_{S \ni s,\ t \notin S}\ \sum_{u \in S,\ v \notin S} w(u,v),$$

which max-flow computes. It is checked against a brute-force minimum over every source–sink bipartition of 300 random graphs; the largest difference is $8.9 \times 10^{-16}$.[^exp-mincut] The record only advances: re-running an identical measurement three times gives records 401, 402 and 403. In the studio one record spans every project and is written to disk atomically, so it survives a restart.[^persist]

## Ladders: fine distinctions are composed, not sharpened

The two older languages rest on one quantitative idea. A single distinction cannot be sharpened without bound: the cost of thinning a separator diverges while its return is bounded. Fine resolution is reached instead by composing ordinary distinctions in series, a **ladder**. If the rungs have powers $p_i$ (the share of the remaining uncertainty each closes), the composite power is

$$P = 1 - \prod_{i}(1 - p_i),$$

and a ladder saturates, $P \to 1$, exactly when $\sum_i p_i$ diverges, since $\prod(1-p_i) \to 0$ if and only if $\sum p_i = \infty$ for $p_i \in [0,1)$. Over four thousand rungs the validation suite drove the residual gap to $2.5 \times 10^{-4}$ with a divergent sequence of powers and left it at 0.29 with a convergent one.[^exp-saturation]

To reach a target $p^{*}$ by repeating the strongest available rung $p$ takes

$$n^{*} = \left\lceil \frac{\log(1 - p^{*})}{\log(1 - p)} \right\rceil$$

rungs, and this is the depth sangoma's checker names when it refuses a target. Under the validation suite's reciprocal cost law, sharpening one separator to $p^{*}$ costs $1/(1-p^{*})$, while a ladder of $n$ rungs of power $p$ costs $n/p$. The first grows without bound as $p^{*} \to 1$; the second grows only logarithmically. The suite's experiment uses rungs of 0.35: at a target of 0.9 sharpening is cheaper (10 against 17.14); at 0.95 the two tie exactly (20 and $7/0.35 = 20$); at 0.9999 the ladder is 159 times cheaper.[^exp-nesting]

```chart
{"caption": "Ladder depth and the cost of composing against sharpening, by the formulas above (the book's grid of targets and five rung powers, with the validation record's five rows for p = 0.35, which the book's recomputation matches). The x axis counts nines: 1 is a target of 0.9, 2 is 0.99, 4 is 0.9999. Click **validation record**: the tie at 0.95 sits on the zero line of the cost ratio, and the ratio climbs to log₁₀ 159 ≈ 2.2. Click **sharpening** in the cheaper bars to see where a single sharpened separator still wins: low targets and weak rungs. The depth is a staircase because rungs come whole.",
 "spec": {"version": "spectacular/v0", "data": {"url": "12-ladder.csv"},
  "fields": {"rung_power": {"type": "nominal", "title": "rung power", "domain": ["p = 0.2", "p = 0.3", "p = 0.35", "p = 0.45", "p = 0.55"]},
             "nines": {"type": "quantitative", "title": "target, in nines: −log₁₀(1 − p*)"},
             "rungs": {"type": "quantitative", "title": "rungs needed"},
             "log10_ratio": {"type": "quantitative", "title": "log₁₀ (sharpening cost / ladder cost)"},
             "cheaper": {"type": "nominal", "domain": ["ladder", "tie", "sharpening"]},
             "row": {"type": "nominal", "domain": ["book's grid", "validation record"]},
             "target": {"type": "quantitative"}, "single_cost": {"type": "quantitative"}, "ladder_cost": {"type": "quantitative"}},
  "layout": {"columns": 2},
  "views": [
   {"id": "d", "type": "scatter", "title": "Rungs needed", "x": "nines", "y": "rungs", "color": "rung_power", "pointSize": 3, "height": 280},
   {"id": "r", "type": "scatter", "title": "How much cheaper the ladder is", "x": "nines", "y": "log10_ratio", "color": "rung_power", "pointSize": 3, "height": 280},
   {"id": "p", "type": "bars", "title": "Rung power", "field": "rung_power"},
   {"id": "c", "type": "bars", "title": "Cheaper", "field": "cheaper"},
   {"id": "w", "type": "bars", "title": "Row", "field": "row", "span": 2}]}}
```

```aside Two claims withdrawn
The natural strong form of the diversification result is false. Its experiment compares a ladder of three distinct rungs (0.30, 0.45, 0.55; composite 0.8267) with three repetitions of each: three of the strongest rung give 0.9089 and beat the mixed ladder, three of the weakest give 0.657. What survives is weaker: a mixed ladder beats every repetition of a rung below the mean power. And the comparison of ladder against sharpening is an exact tie at 0.95 under the reciprocal law, an artefact of that particular law. Both counterexamples are kept in the experiment records and the papers rather than dropped (Paper II, Remark 4.9; Paper III, Remark 10.1).[^readme-results]
```

Rungs must also fail in unrelated ways. In mishima the three kinds are `spectral` (measures the material), `annotation` (recalls what was written at the time) and `model` (reads the accumulated graph). Three prompts to one model are one rung, and a ladder of fewer than three rungs under `until closure` is refused, because "a support structure of fewer than three is not robust to the loss of one".[^tutorial-mishima]

### mishima: a search must say what it excludes

mishima asks for the thing made before, the one that sounded like this and not like those. That request is not vague; it is negatively specified, and the language makes the negation compulsory. A `seek` without a `not` clause is a parse error, not a type error, because a region individuated against nothing is not a region (Paper II, Proposition 3.2).[^readme-results]

```
-- recall.mma: finding work already made. Twenty versions
-- were rejected; what they were rejected FOR is the only
-- precise description of the survivor.
floor 0.02

seek reese_growl
  not    { thin, undistorted, mono }
  toward { region(that_2019_growl) }
  via    { rung spectral   at 0.45
        >> rung annotation at 0.30
        >> rung model      at 0.55 }
  until  closure
  otherwise decline
  yield  found
```

Its ladder composes to $1 - (0.55)(0.70)(0.45) = 0.827$. A search ends at **closure**, when every probe not yet invoked would land where the search has already been, which is strictly stronger than any confidence threshold: over five registries of 3 to 8 probes, a fixed threshold was met after a single probe every time, while closure needed the whole registry, and every registry ended contested.[^exp-closure] A contested end is a typed value carrying the irreconcilable classes, drawn as information, not as an error.

## sangoma: a sound declared by what it must satisfy

A procedure both over-determines and under-determines a sound. Many chains reach the same sound, so naming one excludes the rest; and a chain that cannot reach its intended sound gives no warning until it is rendered. A sangoma program states instead the properties required and the resolution at which each is asserted, written `value#resolution`, and its checker answers a question no procedure asks: is this reachable at this resolution?[^explainer-sangoma]

```
-- reese.sgn: a sound by what it must satisfy
floor 0.02
medium air { ceiling: -1.0 }

species reese {
  source { operators: 2, ratio: 1.0, index: 3.5 }
  motion { rate: 0.3, depth: 0.8 }
}

construct bass {
  stage fm_source
  stage resample
  stage saturate
  target {
    crest    >= 6.0#0.5
    midrange >= 0.40#0.05
    width    <= 0.85#0.02
  }
  via { rung fm_source at 0.40
     >> rung resample  at 0.35
     >> rung saturate  at 0.55 }
}
```

The ladder's composite is $1 - (0.60)(0.65)(0.45) = 0.8245$. The studio checks constructs against a required power of 0.8, so this one passes; a target of `crest >= 6.0#0.001` would be refused as an over-claim.[^sangoma-check] The checker's rules fall into families:

| Family | Rules (`rule:…`) | What is refused |
|---|---|---|
| Resolution | `floor-declared`, `over-claim`, `floor-negotiation`, `param-resolution` and two more | a target finer than the ambient floor; a parameter written finer than the operator can make audible |
| Reachability | `reachability`, `target-required` | a ladder whose composite falls short; the refusal names $n^{*}$ |
| Physics of the chain | `headroom`, `latency` | declared gains that breach the ceiling; latency that accumulates past its budget |
| The operator catalogue | `operator-known`, `operator-unrendered`, `param-range`, `signal-kind` and three more | an unknown operator or parameter, a value outside its range, audio fed where pitch-and-level is expected |
| Structure | `stage-ref`, `set-bar`, `pad-*` and others | a missing stage; a take's `set` line outside the construct's bars; a pad mapping that cannot move |

The grouping is the book's; the names are the checker's.[^sangoma-rules] Every refusal carries a remedy. On a snare with rungs of 0.40, 0.35 and 0.30 the composite, 0.727, falls short of 0.8, and the checker answers "4 rungs at the strongest available power (0.4) would reach it", which is $\lceil \log 0.2 / \log 0.6 \rceil = 4$. The checker is deliberately silent above physics and reachability: it will not say that the compressor belongs before the saturator, because "a checker that refused on those grounds would be enforcing somebody's opinions."[^tutorial-sangoma]

```aside What the over-claim rule does not catch
The tutorial is explicit about a gap. The over-claim rule compares a target's resolution with the single ambient `floor` and nothing else. It does not know that a spectral target needs the transform's bin width: `centroid >= 8000.0#0.5` under `floor 0.02` passes the checker although no analysis in the system resolves half a hertz. The remedy is procedural: measure the material first and copy each floor from the measurement's right-hand column.[^tutorial-sangoma]
```

### The operators are one catalogue

Since early December `stage x := op(…)` is a real operator, not only a name. The operators' parameters, units, ranges, defaults and resolutions are one table in the `sangoma-dsp` crate, and the checker, the renderer and the assistant's prompts all read it.[^catalogue] Eight operators render today: `filter`, `delay`, `reverb`, `flanger`, `repeat`, `slice`, `crush` and `ring`. Six more, `follow`, `species`, `drive`, `width`, `pitch` and `formant`, are checked against the catalogue but have no renderer yet; for a construct that uses one, the checker warns that it "does not make sound yet" (`rule:operator-unrendered`) and a render is refused. Every operator's last parameter is `on`, from 0 to 1, which is what the pad's touch drives.

```chart
{"caption": "The operator catalogue of sangoma-dsp (`catalogue.rs`, one row per parameter), each parameter's range drawn in bands by unit, each band on its own scale. Click **checked, not yet rendered** in the renders bars: drive, width, pitch and formant remain, and the Hz band empties. Click **log** in the scale bars: cutoff, q, rate, hold and frequency, the parameters a pad sweep moves through in even ratios. Click **on the pad** and then a cell of the matrix to see which operators the ten pad programs use. follow and species take no numeric parameters and do not appear.",
 "spec": {"version": "spectacular/v0", "data": {"url": "12-catalogue.csv"},
  "fields": {"operator": {"type": "nominal"}, "parameter": {"type": "nominal"}, "unit": {"type": "nominal"},
             "min": {"type": "quantitative"}, "max": {"type": "quantitative"}, "default": {"type": "quantitative"},
             "resolution": {"type": "quantitative"}, "log10_steps": {"type": "quantitative", "title": "log₁₀ distinct values at the catalogue's resolution"},
             "scale": {"type": "nominal", "domain": ["linear", "log", "step"]},
             "renders": {"type": "nominal", "domain": ["renders", "checked, not yet rendered"]},
             "pad": {"type": "nominal", "domain": ["on the pad", "not on the pad"]}, "signal": {"type": "nominal"}},
  "layout": {"columns": 2},
  "views": [
   {"id": "iv", "type": "interval", "title": "Parameter ranges, by unit", "low": "min", "high": "max", "label": "unit", "color": "operator", "scale": "label", "height": 340, "span": 2},
   {"id": "rd", "type": "bars", "title": "Renders", "field": "renders"},
   {"id": "pd", "type": "bars", "title": "Pad", "field": "pad"},
   {"id": "sc", "type": "bars", "title": "Scale", "field": "scale"},
   {"id": "st", "type": "histogram", "title": "Distinct values a parameter admits", "field": "log10_steps", "bins": 20},
   {"id": "mx", "type": "matrix", "title": "Operator by scale", "x": "scale", "y": "operator", "height": 300, "span": 2}]}}
```

## The pad and its DSP

### One implementation in two places

The pad began as ten effect programs in JavaScript for an AudioWorklet. They were ported line for line into Rust as the `sangoma-dsp` crate, which compiles to WebAssembly for the pad and natively into the kernel for renders. Every transcendental function comes from `libm` in both builds, so the two give the same samples bit for bit; even rounding follows JavaScript's convention.[^dsp-lib] A parity test checks native against WebAssembly bit for bit and both against the frozen original within a tolerance, and a browser test checks Chromium's AudioWorklet against native bit for bit. So a print is what was heard, and a render of the `.sgn` sounds like the pad.[^design-order]

### The pad is the trackpad

A browser sees only relative pointer movement, so the kernel reads the touchpad itself: on Windows it registers for the Precision Touchpad (HID digitizer page 0x0D, usage 0x05) through Raw Input, drops contacts the device marks as palms, and streams contacts to the page over the token-paired local connection. Where the finger rests is X and Y, finger down is `touch`, lifting lets go. Without a precision touchpad the pad falls back to relative movement and says so.[^design-touchpad]

### Ten programs

Each program maps X and Y onto two parameters of one operator, in the operator's own units. Frequencies and rates move exponentially, $v(x) = v_{\text{lo}}\,(v_{\text{hi}}/v_{\text{lo}})^{x}$: the low-pass cutoff runs from 40 Hz to 18 kHz and resonance $Q$ from 0.5 to 14. Note values move in steps: the delay picks one of six note values from a sixteenth to a half note, the repeat one of six slice lengths. The crusher's Y removes bits from 16 down to 2.[^pad]

```chart
{"caption": "Where the ten pad programs put X and Y, as a share of each parameter's range in the operator catalogue, measured in the parameter's own scale (the book's evaluation of `params_of`, X swept with Y at 0.5 and the reverse). Click **Delay** and then **X**: a staircase of six note values covering less than half of the catalogue's 1/16 to 4 beats. Click **Low-pass** and **X**: the sweep runs from 0.10 to 0.98 of the catalogue's logarithmic 20 Hz to 20 kHz. Click **Crush** and **Y**: bits fall linearly as the finger rises. Click **send** to keep only delay and reverb.",
 "spec": {"version": "spectacular/v0", "data": {"url": "12-pad.csv"},
  "fields": {"program": {"type": "nominal", "domain": ["Low-pass", "High-pass", "Band-pass", "Delay", "Reverb", "Flanger", "Repeat", "Slicer", "Crush", "Ring mod"]},
             "axis": {"type": "nominal", "domain": ["X", "Y"]}, "drives": {"type": "nominal"},
             "position": {"type": "quantitative", "title": "finger position on the axis (0 to 1)"},
             "value": {"type": "quantitative", "title": "value in the operator's units"},
             "unit": {"type": "nominal"},
             "range_fraction": {"type": "quantitative", "title": "share of the catalogue's range"},
             "kind": {"type": "nominal", "domain": ["insert", "send"]}},
  "layout": {"columns": 2},
  "views": [
   {"id": "s", "type": "scatter", "title": "Position against share of range", "x": "position", "y": "range_fraction", "color": "program", "pointSize": 3, "height": 320, "span": 2},
   {"id": "p", "type": "bars", "title": "Program", "field": "program"},
   {"id": "a", "type": "bars", "title": "Axis", "field": "axis"},
   {"id": "k", "type": "bars", "title": "Insert or send", "field": "kind"},
   {"id": "u", "type": "bars", "title": "Unit", "field": "unit"}]}}
```

Two kinds of program mix differently. **Inserts** cross-fade from the dry signal to the processed one as the finger touches; **sends** (delay and reverb) are fed only while touched, and their tails ring on over the dry signal after the finger lifts. With $\tau$ the smoothed touch and $W$ the operator,

$$y_{\text{insert}} = (1-\tau)\,x + \tau\,W(x), \qquad y_{\text{send}} = x + W(\tau x).$$

Position is smoothed with a 20 ms time constant, touch with 6 ms. Tempo-synced programs follow the song's beat grid, not the loop's, so "a repeat caught on beat 3 of bar 50 is on beat 3 of bar 50 in the print too."[^pad]

### The filter

The three filter programs share a two-pole state-variable filter in its trapezoidal (topology-preserving) form, after Simper. With $g = \tan(\pi f_c / f_s)$, the cutoff held below $0.45 f_s$, and damping $k = 1/Q$, each sample updates two integrator states $s_1, s_2$:

$$a_1 = \frac{1}{1 + g(g+k)},\quad v_1 = a_1 s_1 + g a_1 (x - s_2),\quad v_2 = s_2 + g a_1 s_1 + g^{2} a_1 (x - s_2),$$

$$s_1 \leftarrow 2v_1 - s_1,\qquad s_2 \leftarrow 2v_2 - s_2,$$

and the outputs are $v_2$ (low-pass), $x - k v_1 - v_2$ (high-pass) and $k v_1$ (band-pass, normalised to unit gain at the centre).[^ops] The structure is the bilinear transform of the analogue prototype with the cutoff pre-warped, so its responses are exactly

$$H_{\text{LP}} = \frac{1}{s^{2} + ks + 1},\quad H_{\text{HP}} = \frac{s^{2}}{s^{2} + ks + 1},\quad H_{\text{BP}} = \frac{ks}{s^{2} + ks + 1},\qquad s = \frac{1}{g}\,\frac{z-1}{z+1}.$$

The book checked these closed forms against a sample-by-sample port of the crate's filter; the worst difference is $1.1 \times 10^{-14}$. At resonance the low- and high-pass gains approach $Q$, so $Q = 14$ lifts the cutoff region by 22.9 dB; the band-pass keeps 0 dB at its centre and narrows instead.

```chart
{"caption": "Magnitude responses of the pad's state-variable filter at 48 kHz (the book's closed form, checked against a port of `Svf::run`), for X at 0.2, 0.5 and 0.8 and four Y positions. Frequency is on a log axis: 2 is 100 Hz, 3 is 1 kHz, 4 is 10 kHz; gains below −60 dB are drawn at −60. Click **low-pass** and **x = 0.5**: four curves around a cutoff of 848.5 Hz, from a gentle roll-off at q = 0.50 to a peak 22.9 dB above the passband at q = 14. Click **band-pass**: every curve peaks at 0 dB and only the width changes with q. Click **high-pass** and **x = 0.2** for a high-pass corner at 69.3 Hz.",
 "spec": {"version": "spectacular/v0", "data": {"url": "12-filter.csv"},
  "fields": {"mode": {"type": "nominal", "domain": ["low-pass", "high-pass", "band-pass"]},
             "pad_x": {"type": "nominal", "title": "pad X", "domain": ["x = 0.2", "x = 0.5", "x = 0.8"]},
             "q": {"type": "nominal", "title": "q from pad Y"},
             "cutoff_hz": {"type": "quantitative", "title": "cutoff (Hz)"},
             "log10_hz": {"type": "quantitative", "title": "frequency, log₁₀ Hz"},
             "hz": {"type": "quantitative"},
             "gain_db": {"type": "quantitative", "title": "gain (dB)"}},
  "layout": {"columns": 2},
  "views": [
   {"id": "r", "type": "scatter", "title": "Response", "x": "log10_hz", "y": "gain_db", "color": "q", "pointSize": 2, "height": 340, "span": 2},
   {"id": "m", "type": "bars", "title": "Mode", "field": "mode"},
   {"id": "x", "type": "bars", "title": "Pad X", "field": "pad_x"},
   {"id": "q", "type": "bars", "title": "q", "field": "q", "span": 2}]}}
```

### Delay, reverb and the rest

The **delay** is a ping-pong line with damped feedback. Its time glides towards the target, so changing the note value bends the echoes instead of clicking. Each repeat passes through a one-pole low-pass $y \leftarrow y + 0.35\,(x - y)$, whose corner is about 3.0 kHz at 44.1 kHz, and crosses to the other channel. A dotted eighth at 174 BPM is $0.75 \times 60/174 = 0.2586$ s.[^ops]

The **reverb** follows the Freeverb pattern: eight damped feedback combs and four allpasses per side, comb lengths 25 to 37 ms. At low frequencies each comb's loop gain is the `size` parameter $g$, so a comb of length $N$ decays by 60 dB in

$$T_{60} = \frac{-3N}{f_s \log_{10} g}.$$

Over the pad's sizes, 0.70 to 0.98, the mean comb gives 0.61 s to 10.7 s. Fitting the first three seconds of a ported reverb's impulse response gives 0.56 s to 7.58 s: damping removes high frequencies faster, and at the largest size three seconds see only the early part of the tail.

```chart
{"caption": "Impulse tails of the pad's two sends, ported from `ops.rs` and run at 44.1 kHz (the book's simulation), as energy in 10 ms windows relative to the loudest window. Click **reverb**: five nearly straight lines whose slopes set the decay time, from 0.56 s at size 0.70 to more than 7 s at 0.98. Click **delay** and **feedback 0.92**, then **right**: the echoes of a left-only impulse arrive every 0.259 s, alternating sides, losing about 1 dB each once the damping has taken the highs. Click **feedback 0.35** for repeats that fall about 10 dB each.",
 "spec": {"version": "spectacular/v0", "data": {"url": "12-tails.csv"},
  "fields": {"operator": {"type": "nominal", "domain": ["reverb", "delay"]},
             "setting": {"type": "nominal", "domain": ["size 0.70", "size 0.77", "size 0.84", "size 0.91", "size 0.98", "feedback 0.35", "feedback 0.60", "feedback 0.92"]},
             "channel": {"type": "nominal", "domain": ["both", "left", "right"]},
             "t_s": {"type": "quantitative", "title": "time after the impulse (s)"},
             "level_db": {"type": "quantitative", "title": "energy per 10 ms (dB)"},
             "t60_comb_theory_s": {"type": "quantitative"}},
  "layout": {"columns": 2},
  "views": [
   {"id": "t", "type": "scatter", "title": "Tails", "x": "t_s", "y": "level_db", "color": "setting", "pointSize": 2, "height": 340, "span": 2},
   {"id": "o", "type": "bars", "title": "Operator", "field": "operator"},
   {"id": "c", "type": "bars", "title": "Channel", "field": "channel"},
   {"id": "s", "type": "bars", "title": "Setting", "field": "setting", "span": 2}]}}
```

The **repeat** replays a slice caught from the last grid line; the **ring modulator** gives $y = x\,[(1-w) + w\sin 2\pi f t]$; the **crusher** quantises to steps of $2^{-(b-1)}$.[^ops]

### A take is code

A pad performance is stored neither as audio nor as hidden automation. The kernel writes the take as a `.sgn` file, `sangoma/takes/<track>-<n>.sgn`, with one stage per program used and one `set` line per change, and printing renders that file.[^take] A change takes effect at the first 128-frame block on or after it, as the AudioWorklet takes it at its next render quantum. Written values keep six significant figures, because "an oscillator's rate rounded to its resolution drifts in phase over a pass." Against the live pad engine on the same take, all ten programs agree within $10^{-6}$ of the peak before rounding; as written they stay within −60 dB, except the crusher at −34.5 dB, because any change in the written bit depth moves some samples by a whole step.[^design-order]

```
construct lead from track(top-synth) into new {
  stage follow := follow(pitch, envelope)
  stage voice  := species(reese)
  stage cut    := filter(low, cutoff: 1800#10, q: 2.0#0.01)
  stage dirt   := drive(amount: 0.3#0.01) gain -2.0
  stage space  := delay(beats: 0.75, feedback: 0.35#0.01, mix: 0.2#0.01)
  set cut.cutoff 1200#10 at bar 50.25       -- a pad take
  target { centroid <= 2500.0#10.77   correlation >= 0.70#0.01 }
}
pad lead {
  x     -> cut.cutoff  from 200 to 8000 exp
  y     -> dirt.amount from 0 to 0.9
  touch -> space.mix   from 0 to 0.35
}
```

The explainer's example shows where the grammar is going: follow a track's pitch and level, resynthesise it with a declared species, and bind the pad's axes to named parameters. Three of its five stages do not yet sound.[^explainer-sangoma]

## The studio

### One double-click

`Heihachi Studio.exe` with no arguments is the whole studio. A launch finds the home folder (`Documents\Heihachi Studio`), restores the record, binds the loopback interface, generates a token and opens the default browser with the token in the URL fragment, which browsers never send to a server. The web application is embedded in the binary.[^impl-launch] Its window has three columns: files on the left; the chat in the middle, with opened files as editor tabs showing the kernel's diagnostics as the text is typed; the DAW on the right, with Arrange, Mixer and Charts, the last drawn by [spectacular](https://github.com/fullscreen-triangle/spectacular), the library behind the figures on this page.[^readme-studio]

### The mix as data

Stems are imported at the positions their DAW stamped on them (the Broadcast Wave `TimeReference`). Tracks route to buses by role, then to a master. Every strip has gain, pan, mute, solo and inserts: equaliser, compressor, saturation, delay, reverb, mid/side width and a look-ahead limiter. Renders are offline and threaded; a 50-stem session of 177 s renders and measures master and buses in 28 s on the development machine.[^impl-daw] Each render is a revision holding the measurements and the margins. There is deliberately no live mixing in the browser: a change is heard by rendering it, which leaves a measured revision behind.

### Loudness in the units delivery uses

Programme loudness follows ITU-R BS.1770-4. Each channel is K-weighted by two biquads computed for the file's rate (a high-frequency shelf and a high-pass near 38 Hz), mean squares $z_i$ are taken over 400 ms blocks, and the loudness of a set of blocks is

$$L_K = -0.691 + 10\log_{10}\sum_{i} G_i\, \bar z_i \quad \text{LUFS},$$

with channel weights $G_i$. Integrated loudness is gated absolutely at −70 LUFS and relatively 10 LU below the ungated level; loudness range follows EBU Tech 3342; true peak is read through a 4× polyphase interpolator, whose floor is the 0.688 dB above.[^loudness] It is verified against EBU Tech 3341 cases 1–3 and Tech 3342 case 1, and against ffmpeg's `ebur128` filter on a released master: both read −6.5 LUFS, 5.3 LU and +2.1 dBTP.

### Margins, never pass or fail

A `.sgn` construct named `master`, a bus or a track is bound to that bounce. Each target yields a signed margin and a floor,

$$\text{floor} = \max(\text{target resolution},\ \text{measurement floor}),$$

and a state: `inside`, `outside`, `unresolved` (the margin lies within the floor), `unmeasured` (no instrument for that name) or `unbound`. Margins are values in the graph like everything else, and nothing in the interface turns them into a verdict.[^impl-margins]

### A reference, and arranging as the record

A project can name a finished record to compare against, measured with the same instruments and played A/B with the render. Arranging measures every bar of every stem; clips are runs of sounding bars, and sections begin where the set of sounding stems changes. Past the stems' end, each bar $r$ of the record is fitted by non-negative least squares on the stems sounding in each candidate source bar,

$$\hat a = \arg\min_{a \ge 0}\ \Bigl\lVert r - \sum_{s} a_s x_s \Bigr\rVert^{2}, \qquad \text{fit} = \frac{\langle r, \hat y\rangle}{\lVert r\rVert\,\lVert \hat y\rVert},\quad \hat y = \sum_s \hat a_s x_s,$$

A Viterbi path then picks one source bar, or "unexplained", per record bar. A stem is *present* in a repeat when dropping it costs fit, *absent* when detectable but missing, and *undetermined* otherwise. On the worked project of the development checkout, a remix of the drum-and-bass track *Sprech Funk*, 50 stems cover 2:57 of a 4:33 record and align with the released remaster at lag 0 within 0.25 ms. Arranging rebuilds the song to bar 176 (4:03); the last 21 bars, a pad outro in no stem, fit at 0.05–0.16 against a threshold of 0.25 and are marked reference only.[^impl-arrange]

### Tags, examples, plans and the assistant

Every bus, track, clip and section becomes a short document of words (name, role, sections, and words read off its bars such as `sub` or `wide`), which a bundled tool, okgg, individuates into witnessed values and concepts. A phrase such as "the hats in the intro" is resolved by probes of distinct kinds: the **pointer**, the **words**, **time** (`bar 85`) and the **model**. The answer is the class every reaching probe agrees on; when probes reach parts that do not meet, the resolution is **contested** and declines rather than choosing.[^impl-tags]

**Examples** let a reference track say what words cannot. A marked region ("drums alone") is profiled as the relative power in 29 third-octave bands, a crest and a width. **Match my mix to this** fits an equaliser, proposes a compressor when the reference's crest is more than 2 dB lower, and renders before and after: a drums bus matched against a mono drum-and-bass loop went from 9.5 to 4.6 dB of shape distance. Nothing is applied until it is approved.[^impl-examples] A **plan** names a stretch of the song and a sequence of passes, each rendered and looped; quoted phrases are resolved by the tags, and plans never change the mix.

```
range 0:15 to 0:20
pass a delay on the hats
  "the hats": delay beats 0.75 feedback 0.35 mix 0.3
  play 4
pass the drum loop drops out
  keep
  old-funk-drum-loop-drums: mute from 0:17
  play 4
```

The second pass matches the first bit for bit up to 0:17 and differs by exactly the muted loop after.[^impl-plans]

The **assistant** (OpenAI or DeepSeek models, called through the kernel, which holds the key; no route returns one) works through tools: read the session and its measurements, check a program, render, play a passage, resolve a phrase. Every write shows an Approve card first unless "apply changes without asking" is ticked. After every render a model is also asked, as a **constructor rung**, for the distinctions the master draws (`sub_heavy`, `short_decay`). A wrong distinction adds a contact to the graph, so the cut over it is still correct and only coarser: in testing a model called a correlation of 1.000 "wide_stereo", which cost resolution, not validity.[^impl-assist]

## machtig: live sets through one record

A **set** is the second kind of project. Where a song has stems, a set has whole finished tracks, each analysed on import into what a DJ reads off a master: tempo, beat grid, key and markers.[^design-machtig]

### Tempo, in two steps

machtig computes a log spectral-flux onset envelope $e[n]$ at $f_s/512$ frames a second (86.13 at 44.1 kHz). The coarse step scores every tempo $b$ from 60 to 200 BPM in steps of 0.05 by the envelope's autocorrelation $A$ combed over four multiples of the beat lag $\ell(b) = 60\,F/b$,

$$S_{\text{comb}}(b) = \sum_{h=1}^{4} A\bigl(h\,\ell(b)\bigr),$$

and folds the best into 100–200 BPM by doubling or halving. The fine step scans ±1 % around it at 0.01 BPM by the summed magnitude of the envelope's Fourier components at the beat, its eighths and its sixteenths,

$$S_{\text{fine}}(b) = \sum_{h \in \{1,2,4\}} \Bigl|\sum_{n} e[n]\, e^{-2\pi i\, h (b/60)\, n/F}\Bigr|,$$

then refines the peak by golden section to a thousandth of a BPM; the phase of the beat component places the first beat.[^analysis] The higher components' peaks are two and four times narrower, which is what pins the tempo down.

On the book's synthetic envelope, one minute of a two-step drum pattern at 174 BPM with noise, the coarse comb's maximum lies at 86.90 BPM, half the true tempo; folding takes it to 173.80, and the fine search lands at 174.0007.

```chart
{"caption": "The coarse step on the book's synthetic envelope: the autocorrelation comb for every tempo from 60 to 200 BPM, normalised to its maximum. Click **the comb's maximum** in the peak bars: it sits at 86.90 BPM, half of 174, and only the fold into 100–200 BPM turns it into 173.80. Click **100-200 BPM (kept)** to see the second peak near 174 within 3 % of the first. Brush the histogram of folded tempi to find which raw tempi fold onto the same value.",
 "spec": {"version": "spectacular/v0", "data": {"url": "12-tempo.csv"},
  "fields": {"bpm": {"type": "quantitative", "title": "tempo tried (BPM)"},
             "comb_score": {"type": "quantitative", "title": "comb score (share of maximum)"},
             "folds_to": {"type": "quantitative", "title": "folded into 100–200 BPM"},
             "range": {"type": "nominal", "domain": ["below 100 BPM (folded up)", "100-200 BPM (kept)"]},
             "peak": {"type": "nominal", "domain": ["the comb's maximum", "other tempi"]}},
  "layout": {"columns": 2},
  "views": [
   {"id": "c", "type": "scatter", "title": "Comb score", "x": "bpm", "y": "comb_score", "color": "range", "pointSize": 2, "height": 300, "span": 2},
   {"id": "r", "type": "bars", "title": "Range", "field": "range"},
   {"id": "p", "type": "bars", "title": "Peak", "field": "peak"},
   {"id": "f", "type": "histogram", "title": "Folded tempo", "field": "folds_to", "bins": 50, "span": 2}]}}
```

```chart
{"caption": "The fine step on the same envelope: the magnitude of the beat, eighth and sixteenth components across ±1 % of the coarse estimate, each normalised to its own maximum, and their sum, which machtig maximises. Click **beat (174 BPM component)**: a broad hill. Click **sixteenths (x4)**: a peak four times narrower, with side lobes. Click **sum, as machtig scores it**: the maximum lies at 174.00, and golden section takes it to 174.0007.",
 "spec": {"version": "spectacular/v0", "data": {"url": "12-tempo-fine.csv"},
  "fields": {"bpm": {"type": "quantitative", "title": "tempo tried (BPM)"},
             "offset_bpm": {"type": "quantitative", "title": "offset from 174 BPM"},
             "component": {"type": "nominal", "domain": ["beat (174 BPM component)", "eighths (x2)", "sixteenths (x4)", "sum, as machtig scores it"]},
             "strength": {"type": "quantitative", "title": "strength (share of its maximum)"}},
  "layout": {"columns": 2},
  "views": [
   {"id": "s", "type": "scatter", "title": "Strength near the coarse estimate", "x": "offset_bpm", "y": "strength", "color": "component", "pointSize": 2, "height": 300, "span": 2},
   {"id": "c", "type": "bars", "title": "Component", "field": "component", "span": 2}]}}
```

On real tracks, the design document reports 173.998 BPM for the *Sprech Funk* remix (true tempo 174) and four other released tracks read to three decimals, 2.6–3.7 s per track.[^design-machtig]

### Markers and key

Markers are peaks of novelty over 4- and 8-bar windows of normalised features, snapped to a 4-bar phrase grid and named as DJs name them (`drop1`, `drop1b`). On the remix they land at drop 50, break 98, drop 114 and outro 178. The key is the Krumhansl–Kessler profile, rotated to each of twelve tonics, that correlates best with the track's chroma vector, reported with its Camelot code.[^analysis] All of it can be corrected by hand.

### The `.mix` language

```
set "friday"
tempo 174
deck a = "Sprech Funk (remix).wav"
deck b = "Next Track.wav"

-- "bring B in over the end of A's first drop, bass swap at the break"
at a.drop1b.end - 16 bars {
  b: start at b.intro, sync a
  b.low: -inf, swap with a.low at a.break1
  a.high: 0 to -6 over 8 bars
}
at a.drop2 {
  a: hold a.drop2 for 4 bars
  a: sangoma "pads/stab.sgn"
  a: pad repeat x 0.6 y 0.3 for 4 bars
}
at a.drop2 + 4 bars {
  a: release
}
```

Times are `bar N` or `deck.marker[.end] ± bars/beats`. Statements start, stop, hold and release decks; load a sangoma chain or a pad program; and set gain, three bands and a one-knob filter, with ramps and swaps. Twenty-eight rules refuse the impossible with a remedy: a swap after the other deck has ended, a hold longer than its section, a sync beyond ±8 %.[^design-machtig] The mixer reads each deck through a 4-point Hermite interpolator, splits it with a zero-phase three-band isolator, adds the filter and sangoma's operators, and limits at −1 dBFS. A 6.5-minute two-deck set renders in 49 s.

### MIDI out on the audio's clock

MIDI is planned from the same timeline the mixer reads, so MIDI and audio cannot disagree. A deck is a channel; its controls are control changes, with decibels mapped linearly,

$$\text{CC}(L) = \operatorname{round}\!\left(127\,\frac{L + 60}{66}\right),$$

so 0 dB is 115, −6 dB is 104 and −60 dB or `-inf` is 0; the filter runs from 0 through 64 (open) to 127.[^midi]

| Sent | As |
|---|---|
| gain, high, mid, low, filter | CC 7, 16–19 |
| section reached | notes 36–40, so lights can follow the drops |
| tempo | MIDI clock, 24 per beat, with start and stop |

Timing has been counted over seconds (222 messages in 3.0 s against 210 clocks expected), not measured against a second device.[^design-midi]

### One master, local instances

A set can be played by several people at once, each in their own installed studio. One instance is the **master**; the others join it. What travels is code, not audio: a contribution is `.mix` text, checked by the guest against its copy and then by the master against the set as it stands, which gives it the next position in the record or refuses it with a remedy. Every instance replays the same accepted entries in the same order and renders the same mix locally.[^design-live]

Network delay is absorbed by the bar grid. A change acts at a bar or a marker, never "now", and while the clock runs it must act at least two bars ahead, 2.76 s at 174 BPM, or it is refused with "next possible: bar N". Guests estimate their clock offset from five round trips and keep the quickest, as NTP does: with a request sent at $t_0$, received at $t_1$, answered at $t_2$ and back at $t_3$,

$$\theta = \tfrac12\bigl[(t_1 - t_0) + (t_2 - t_3)\bigr], \qquad \delta = (t_3 - t_0) - (t_2 - t_1),$$

and the estimate with the smallest round trip $\delta$ is the least contaminated by queueing. Tracks travel by hash, checked against their SHA-256.

Since 9 December the studios reach each other over the internet through the iroh library: QUIC connections, end-to-end encrypted, direct where the routers allow and otherwise through public relays that cannot read the stream. Each friend gets a revocable invite, of which the master keeps only a hash; the studio's own interface stays on loopback. With two studios on one machine, a direct path delivered both tracks (74 MB) in 6.1 s with a clock offset of 1 ms, and the same bars rendered to the same bytes on both. Forced through the rate-limited public relays, tracks arrived at 0.12 MB/s, about ten minutes for a 72 MB WAV. Two machines in two homes have not yet been measured.[^design-live]

## A session, worked through

What follows strings the pieces together on the worked project of the development checkout. The installed studio does not ship those stems ("those stems are not ours to hand out", in the words of the code), so on a fresh install the session starts from a folder of the user's own WAV stems.[^seed]

**Measure before targeting.** A first render measures master and buses. On the worked project the released remaster, measured as reference, reads a peak of −0.200 dBFS, crest 8.798 dB, centroid 5264.8 ± 10.77 Hz, low-band share 0.130 and correlation 0.853.[^project] Those numbers are what a released track in the genre measures, and the project's `master.sgn` sets a band around them rather than chasing them:

```
floor 0.0001
medium air { ceiling: -1.0 }
construct master {
  stage glue_bus
  stage tonal_balance
  stage limiter
  target {
    crest      >= 8.0#0.02
    crest      <= 10.0#0.02
    peak       <= -1.0#0.01
    centroid   >= 4200.0#10.77
    centroid   <= 6300.0#10.77
    correlation >= 0.75#0.0003
  }
  via { rung glue_bus at 0.35 >> rung tonal_balance at 0.45 >> rung limiter at 0.55 }
}
```

Its ladder composes to $1 - (0.65)(0.55)(0.45) = 0.839$, so it is accepted. Read against the reference's own numbers, as the book does here for illustration, the targets would give margins of +0.80 and +1.20 dB on crest, +1064.8 and +1035.2 Hz on centroid (each far outside its 10.77 Hz floor), +0.103 on correlation, and −0.8 dB on peak: the release peaks above the ceiling the remix was asked to leave, a state the studio reports as `outside` and does not call a failure.

**Change something and hear it.** The plan above loops 0:15–0:20 with a delay on "the hats", which the tags resolve to the hats sounding in that range, and again with the drum loop muted. A low-pass swept with the trackpad over the same bars is printed into a `.sgn` take whose `set` lines can be edited and re-rendered.

**Play it out.** As a set, the finished remix becomes deck a, and the `.mix` program above brings deck b in over it. Two friends who join by invite hear the same render on their own machines; a change one of them proposes at bar 2.47 for bar 3 comes back "next possible: bar 5".

## tsuchi: the imprints a recording carries

tsuchi (土, earth) is a separate command-line program in the same repository. It reads the physical imprints that a recording chain and its surroundings leave in audio, or in the audio track of a video, and reports for each whether it is **present** (there, and behaving as its cause does), **absent**, **incoherent** (there, but not behaving as its cause does) or **open**. Every absence lists the processing that would also produce it.[^tsuchi]

It grew out of the work on [geocoding recordings](05-geocoding-recordings.html) described elsewhere in this book, and is written for two readers: someone **checking** a recording sees which imprints of a microphone, a converter and a place it carries; someone **making** audio or video sees which recorded-world elements the material lacks. tsuchi reuses the geocoding project's schema: bands rather than points, outcomes that say why a system has no value, and the rule that a finding is licensed only by members with disjoint sensor chains. Its vocabulary is a LinkML schema mapped to SOSA/SSN and PROV-O.

```
imprint
├── chain_imprint
│   ├── noise_floor            [read]
│   └── bandwidth              [read]
└── environment_imprint
    ├── periodic_tonal
    │   ├── mains_hum          [read]
    │   └── blade_passing
    │       └── tonal_doppler
    ├── spatial_field          [read]
    ├── reverberation
    ├── propagated_impulse
    ├── known_recording_content
    └── enf_flicker            (image)
```

A subclass inherits its parent's chain parts (microphone, converter, processing, room, mains supply) and the processing that mimics its absence. Four classes have a system that runs; the others are declared and not yet run. Because all four read the same microphone and converter, none licenses another: "a report with every imprint present does not show the audio was recorded, and one with imprints absent does not show it was generated."[^tsuchi]

### Mains hum, and why one grid moves every harmonic

The hum system tracks each harmonic $k f_0$ ($f_0$ of 50 or 60 Hz, $k \le 4$) in 4 s frames on a 0.005 Hz grid. A frame is read when its peak stands 10 dB above the median and 6 dB above any other component more than 0.5 Hz away, which rejects a loop's line spectrum. A harmonic forms a track when at least half the frames are read and most adjacent pairs move by 20 mHz or less, with frequencies referred to the fundamental.[^hum]

A real grid wanders by millihertz as load and generation shift, and it moves every harmonic together: if the fundamental deviates by $\delta(t)$, harmonic $k$ deviates by $k\,\delta(t)$, so referred to the fundamental all tracks share one curve and differ only by estimation noise. When two tracks differ by more than 10 mHz RMS and the steadier varies by at least 5 mHz, tsuchi regresses the noisier on the steadier,

$$\beta = r\,\frac{\sigma_{\text{noisier}}}{\sigma_{\text{steadier}}},$$

which stays near 1 for one grid however noisy the weaker harmonic, because noise in the dependent variable does not bias a regression slope; it is near 0 for unrelated tones and −1 for opposite motion. A slope below 0.5 reads **incoherent**: the harmonics move independently. A track of 30 s or more that spans less than 1 mHz is incoherent too, because a grid rarely holds that still.[^hum] The nominal frequency also lets a claimed country be checked as consistent, contradicted or undecided.

```chart
{"caption": "tsuchi's harmonic test applied to the book's synthetic hum tracks: 150 trials each of one grid (a shared random-walk wander plus estimation noise that grows up to twelvefold for weaker harmonics), four independently wandering tones, and a tone held constant; 60 one-second frames, three comparisons per trial. Slopes are clipped to −1.5…2.5. Click **one grid**: almost every pair agrees within 10 mHz or moves with a slope near 1; 2 trials of 150 cross below 0.5 when a very noisy harmonic meets a weak wander. Click **independent tones** and **moves independently**: 131 trials read incoherent; the rest escape through small wanders or chance correlation of random walks. Click **held constant**: every pair agrees, and the wander test alone makes all 150 incoherent.",
 "spec": {"version": "spectacular/v0", "data": {"url": "12-hum.csv"},
  "fields": {"case": {"type": "nominal", "domain": ["one grid", "independent tones", "held constant"]},
             "pair": {"type": "nominal"},
             "rms_mhz": {"type": "quantitative", "title": "RMS difference of the two tracks (mHz)"},
             "slope": {"type": "quantitative", "title": "slope, noisier on steadier"},
             "steadier_sd_mhz": {"type": "quantitative", "title": "variation of the steadier track (mHz)"},
             "weaker_noise_mhz": {"type": "quantitative", "title": "estimation noise of the weaker harmonic (mHz)"},
             "outcome": {"type": "nominal", "domain": ["agrees (RMS within 10 mHz)", "moves with it (noise in the weaker)", "untested (steadier varies < 5 mHz)", "moves independently"]},
             "wander": {"type": "nominal"},
             "reading": {"type": "nominal", "domain": ["present", "incoherent"]},
             "trial": {"type": "quantitative"}},
  "layout": {"columns": 2},
  "views": [
   {"id": "s", "type": "scatter", "title": "Disagreement against slope", "x": "rms_mhz", "y": "slope", "color": "outcome", "pointSize": 3, "height": 320, "span": 2},
   {"id": "c", "type": "bars", "title": "Case", "field": "case"},
   {"id": "o", "type": "bars", "title": "Outcome of the comparison", "field": "outcome"},
   {"id": "r", "type": "bars", "title": "Reading of the hum", "field": "reading"},
   {"id": "n", "type": "histogram", "title": "Noise of the weaker harmonic", "field": "weaker_noise_mhz", "bins": 30}]}}
```

The figure isolates the comparison step and assumes every harmonic formed a track; its wander model is the book's. Its false alarms come from very noisy weak harmonics, a case the default thresholds trade against catching independent tones.

### Noise floor, bandwidth and stereo field

| System | Absent when | Open when | Incoherent when |
|---|---|---|---|
| **Noise floor**, `floor:block-quantile`: the 10th percentile of 20 ms block levels | an interior run of exact digital silence of 5 ms or more, or a floor below −120 dBFS | the quietest blocks are above −50 dBFS, so the floor lies under the programme | |
| **Bandwidth**, `bandwidth:welch-edge`: a 4096-point Welch spectrum smoothed over 150 Hz; an edge is a drop of 30 dB across 1 kHz above 3 kHz | the edge lies within 2 % of half a lower standard rate (8, 11.025, 12, 16, 22.05, 24 kHz): the audio passed through that rate | an edge elsewhere below $0.9 f_s/2$, where codec low-pass filters sit | |
| **Stereo field**, `stereo:coherence`: coherence in 100–500 Hz, 500–2000 Hz and 2–8 kHz | identical channels, or coherence ≥ 0.995 in every band: one source copied or panned | | coherence below 0.1 under 500 Hz: two microphones in one space share sound there |

An edge at 12 kHz in a 48 kHz file therefore says the audio once lived at 24 kHz, and the test suite checks exactly that case.[^tsuchi-tests] The explainer runs tsuchi on a 413-second MP3 of an electronic studio production by a published artist: noise floor **open** (quietest blocks at −22.4 dBFS); bandwidth **open** (an edge at 16,691 Hz, where codec filters sit); mains hum **absent**, listed as also arising from battery-powered equipment, hum removal, filtering or close-miking; stereo field **present**. Hum is absent, as it should be for music made inside a computer, and the report lists the ordinary reasons rather than drawing a conclusion.[^explainer-tsuchi]

Elements compare the audio with physics, never with records of a particular place and time. tsuchi makes no network requests, decodes WAV, FLAC, MP3, AAC, Ogg and the audio of MP4 and MOV files, and writes a text or JSON report. Planned next are flicker of lighting in the image (`enf_flicker`, the first finding with a disjoint chain; the page on [kage](06-kage.html) explains how hard that is at broadcast frame rates), reverberation, dating by recognisable music, and aircraft tones.

## What it has been tested against

The theory has three self-contained papers, one each for the runtime, mishima and sangoma, every notion defined inside the paper that uses it and citations to external literature only. A validation suite of 40 experiments in standard-library Python, with fixed seeds and bit-identical re-runs, backs them: 11 for the kernel, 16 for mishima, 13 for sangoma. A checker compares every figure quoted in a manuscript with the JSON record of the experiment it is attributed to, which catches a number edited in prose but never re-derived. The current status is 40 run, 40 passed, and 39 quoted figures, 39 confirmed.[^readme-validation]

The machinery added since the papers is tested against references outside itself where one exists:

| What | Against | Result |
|---|---|---|
| Loudness meter | EBU Tech 3341 and 3342 cases; ffmpeg `ebur128` | agreement |
| Pad DSP | WebAssembly; Chromium's AudioWorklet; the original JavaScript | bit for bit, bit for bit, within tolerance |
| Takes as code | the live pad engine | within −60 dB written, crusher −34.5 dB |
| Stem alignment | the released remaster | lag 0 within 0.25 ms |
| Tempo | five released tracks | 173.998 for a true 174 |
| Live sets | two studios on one machine | identical bytes |
| tsuchi | synthetic recordings, loops, hums, upsampled audio | each reading as its test specifies |

The limits are stated in the same documents. The reference implementation shows that the definitions are coherent and behave as the theorems predict; it does not show that the model suits every studio or that the floors chosen for audio are right. Rung powers in sangoma are declared, not calibrated, and measuring what a given saturator closes on given material is a problem nothing here solves yet.[^impl-status]

## Installing

The download at the top of this page is the Windows installer built by the project's release workflow, an Inno Setup 6 package. It is not code-signed, so Windows SmartScreen may stop it with "Windows protected your PC"; choosing **More info** and then **Run anyway** continues. What the installer does is set out in its script:[^iss]

- It installs **for the current user only** and asks for no administrator rights. There is no choice of folder: the program goes to `%LOCALAPPDATA%\Programs\Heihachi Studio`.
- It installs one program, `Heihachi Studio.exe`, and, when the build found it, `okgg.exe` beside it, the individuator the tags use. Without okgg, tags work without witnessed values.[^build]
- It adds a Start-menu entry, offers a desktop icon as an optional task, and registers an entry in **Apps & features**. It runs on 64-bit Windows only.
- At the end it offers to start the studio, which opens in the default web browser.

At first start the studio creates its home in `Documents\Heihachi Studio`, with an empty project, and shows a welcome with two steps: **import a folder of WAV stems**, each of which becomes a track, and **add an assistant key**, because the chat needs an OpenAI or DeepSeek API key. The key is checked with the provider and kept by the kernel on the local machine. Everything else, from rendering to plans, the pad and live sets, works without a key.[^welcome] Hosting a live set may make Windows ask once whether the studio may use the network; friends cannot connect unless it is allowed. The studio is stopped with the power button at the top right of its window.

To uninstall, remove **Heihachi Studio** under Apps & features. The uninstaller stops a running studio first. It leaves the home folder in Documents, with its projects, record and settings, in place; deleting that folder by hand removes them.

The release workflow also builds a macOS disk image; it is not offered here yet. tsuchi is not part of the installer: it is built from the repository with Cargo. Inno Setup is at [jrsoftware.org](https://jrsoftware.org/isinfo.php).

## Current state

| Part | State |
|---|---|
| Runtime graph and its persistent record | built |
| mishima | built; `seek` reaches classes by name matching, not the papers' full computation |
| sangoma checker | built; rung powers declared, not calibrated |
| sangoma rendering: filter, delay, reverb, flanger, repeat, slice, crush, ring | built; native and WebAssembly bit for bit |
| sangoma `follow`, `species`, `drive`, `width`, `pitch`, `formant` | checked, not rendered |
| Targets measured after a construct's render | not yet |
| Pad on the Windows Precision Touchpad; takes as code | built; macOS reader and a second-finger gesture planned |
| Studio: mixer, renders, loudness, margins, arrangement, tags, plans, assistant | built |
| Third-party plug-ins in session inserts | not yet |
| machtig: analysis, `.mix` and its 28 rules, deck mixer, MIDI out | built; MIDI timing counted, not measured against a device; MIDI in, tempo changes within a set and runtime-graph channels for decks planned |
| Live sets over the internet | built; measured with two studios on one machine, not between two homes; guests cannot yet add tracks |
| tsuchi: hum, noise floor, bandwidth, stereo field | built, as a separate command-line program; flicker, reverberation, dating by content and aircraft tones planned |
| Installers | Windows offered here; macOS built by the workflow, not offered yet |

Some of the repository's documents lag behind its code. The tutorial and the closing sections of the implementation notes still describe an earlier daemon with no audio processing and a graph only in memory. The design document opens with "Nothing here is built yet" above steps each marked done. The explainer describes direct internet connections for live sets as "under way"; the code has made them the default since 9 December.[^design-live]

Heihachi Studio is offered as a download for Windows. It is given, like the other systems in this book, to people who will use it and say where it breaks; the author can be reached through this portfolio for feedback.

[^explainer-gap]: Paths in these notes are in the heihachi repository, under `micro-kernel/` unless they begin with `tsuchi/`, `projects/` or `.github/`. Explainer "Heihachi and tsuchi", opening section "Production tools forget the one thing a later question is about"; `README.md`, "The idea in one paragraph".
[^design-rule]: `docs/machtig/design.md`, "The rule both phases follow"; the explainer's opening diagram.
[^explainer-kernel]: Explainer, section "The runtime graph has one operation, and no way to say 'failed'", including its table of readings and the panel "Why 'no exit code' is a theorem".
[^graph-floor]: `daemon/src/graph/mod.rs`, `Value::new`; the true-peak floor in `daemon/src/integrations/loudness.rs`.
[^tutorial-measure]: `TUTORIAL.md`, §3 "Measure your one-shots", including "A caution about `stereo.correlation`".
[^readme-results]: `README.md`, "Some results worth knowing about"; the papers are under `docs/`.
[^exp-completion]: `validation/results/kernel_run_to_completion.json` and `kernel_trajectory_emergence.json`; the figure's script is the book's `12-record.py`.
[^exp-mincut]: `validation/results/kernel_mincut_brute_force.json`; `daemon/src/graph/cut.rs`.
[^persist]: `daemon/src/persist.rs`; `README.md`, "Notable checks".
[^exp-saturation]: `validation/results/mishima_saturation_dichotomy.json`.
[^exp-nesting]: `validation/results/sangoma_nesting_beats_sharpening.json`; the book's grid and its check against that record are in `12-record.py`.
[^tutorial-mishima]: `TUTORIAL.md`, §7 "Ask a question with `mishima`", including the `rule:coherence` refusal; `results/mishima_diversify.json` gives the figures in the aside.
[^exp-closure]: `validation/results/mishima_closure_beats_threshold.json`.
[^explainer-sangoma]: Explainer, section "sangoma: declare what the sound must satisfy, and learn before rendering whether it can", and its subsection "Sangoma now makes sound".
[^sangoma-check]: `daemon/src/lang/sangoma.rs`, `check` (rule `reachability`); the studio calls it with a required power of 0.8 in `daemon/src/app.rs` and `server.rs`. Rendering a construct (`daw/construct.rs`) checks with no required power.
[^sangoma-rules]: The `"rule:…"` literals in `daemon/src/lang/sangoma.rs`.
[^tutorial-sangoma]: `TUTORIAL.md`, §5 "Write a target with `sangoma`", including "What the over-claim rule does not catch" and "What `sangoma` will not do".
[^catalogue]: `sangoma-dsp/src/catalogue.rs`; `docs/machtig/design.md`, "Order of work", step 2; the figure's table is written by the book's `12-pad.py`.
[^dsp-lib]: `sangoma-dsp/src/lib.rs` and `src/m.rs` (`round` "as JavaScript's `Math.round` does it"); `sangoma-dsp/Cargo.toml`.
[^design-order]: `docs/machtig/design.md`, "Order of work", steps 1 and 3; `sangoma-dsp/tests/`.
[^design-touchpad]: `docs/machtig/design.md`, "The pad is the trackpad" and "Order of work", step 4; `daemon/src/touchpad/`.
[^pad]: `sangoma-dsp/src/pad.rs`, `params_of` and `Pad::process`; the book's evaluation is `12-pad.py`.
[^ops]: `sangoma-dsp/src/ops.rs`; the book's ports and closed-form check are in `12-pad.py`.
[^take]: `sangoma-dsp/src/take.rs` and `src/chain.rs`.
[^impl-launch]: `IMPLEMENTATION.md`, "Heihachi Studio", "What a launch does"; `daemon/src/app.rs`, `launch`.
[^readme-studio]: `README.md`, "Heihachi Studio: the one-click application".
[^impl-daw]: `IMPLEMENTATION.md`, "The DAW"; `daemon/src/daw/`.
[^loudness]: `daemon/src/integrations/loudness.rs` and its tests; `IMPLEMENTATION.md`, "Programme loudness".
[^impl-margins]: `IMPLEMENTATION.md`, "Margins"; `daemon/src/daw/targets.rs`.
[^impl-arrange]: `IMPLEMENTATION.md`, "Arranging as the record"; `daemon/src/daw/arrange.rs`.
[^impl-tags]: `IMPLEMENTATION.md`, "Tags" and "Resolution"; `daemon/src/daw/tags.rs`.
[^impl-examples]: `IMPLEMENTATION.md`, "Examples"; `daemon/src/daw/examples.rs`.
[^impl-plans]: `IMPLEMENTATION.md`, "Plans"; `daemon/src/daw/plan.rs`.
[^impl-assist]: `IMPLEMENTATION.md`, "The assistants" and "What Ollama is allowed to do"; `daemon/src/assist.rs`.
[^design-machtig]: `docs/machtig/design.md`, "Order of work", step 5; `daemon/src/lang/mix.rs`.
[^analysis]: `daemon/src/machtig/analysis.rs`; the book's synthetic envelope and both search steps are in `12-listen.py`.
[^midi]: `daemon/src/machtig/midi.rs`, `cc_value` and its test (0 dB is 115).
[^design-midi]: `docs/machtig/design.md`, "Order of work", step 7.
[^design-live]: `docs/machtig/design.md`, "One master, local instances" and steps 6 and 8; `daemon/src/app/p2p.rs`; commit 014458f. The explainer's machtig section predates step 8.
[^seed]: `daemon/src/app.rs`, `seed`.
[^project]: `projects/sprechfunk-remix/README.md`, "The reference, measured", and `projects/sprechfunk-remix/workspace/sangoma/master.sgn`. The margins in the text are the book's reading of those numbers against those targets, not a render report.
[^tsuchi]: `tsuchi/README.md`, §1–§2 and §5; explainer, section "tsuchi: which imprints of a real recording chain does this audio carry?".
[^hum]: `tsuchi/README.md`, §3.1; `tsuchi/src/hum.rs` and `systems.rs`; the book's synthetic tracks are in `12-listen.py`.
[^tsuchi-tests]: `tsuchi/README.md`, §3.2–§3.4; `tsuchi/tests/imprints.rs`.
[^explainer-tsuchi]: Explainer, section on tsuchi, "A real report" (lines shortened there to fit).
[^readme-validation]: `README.md`, "Validation"; `validation/results/_summary.json` (40 run, 40 passed).
[^impl-status]: Explainer, section "Where it must not be trusted"; `README.md`, "Status"; `IMPLEMENTATION.md`, "Status".
[^iss]: `packaging/windows/heihachi-studio.iss`; `.github/workflows/studio-release.yml`.
[^build]: `packaging/build-windows.ps1` ("okgg not found: the installer leaves it out (tags then work without witnessed values)").
[^welcome]: `web/src/studio/views/settings.ts`, `welcomeDialog` and `settingsDialog`; `docs/machtig/design.md`, step 6 ("Windows asks once whether the studio may listen on the network").

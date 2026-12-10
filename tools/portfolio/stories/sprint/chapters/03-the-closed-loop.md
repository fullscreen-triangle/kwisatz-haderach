+++
title = "The closed loop"
dek = "Ten months after its first Berlin manuscript, the framework's front page led with a programming language whose primitive is not a muscle or a joint but a circulation: an outbound path and its return, declared as one object. By then Bolt was gone from the page."
part = "equations"
repos = ["hehahe"]
assets = [{ name = "03-stretch-reflex.png", repo = "hehahe", path = "olduvai-gorge/publications/musculo-skeletal-derivation/figures/panel2_stretch_reflex.png" }]
+++

Almost every tool for simulating the human body starts from an open object. A muscle takes an activation and produces a force. A joint takes torques and produces a rotation. A rigid segment takes forces and produces motion. Each has an input and an output. Real bodies are full of loops: the stretch reflex, the postural sway that never quite stops, the constant traffic of signals from the spinal cord to a muscle and back. The modeller builds those loops afterwards, by wiring outputs back into inputs.

In August 2026 the framework that had derived 9.57 s for the 100 metres acquired a language built the other way round. It is called Vitruvius, after the Roman architect whose proportions Leonardo drew inside a circle and a square, and its files end in `.vvs`. Its primitive is the **circulation**: an outbound path and a return path, declared together, as one indivisible object. A circulation that does not close is not a smaller or weaker circulation. In Vitruvius it is a different kind of thing, an *aperture*, and the compiler names it as such.

When the repository's README was brought up to date on 23 August 2026, the language was its first section. The README explains the reasoning in one sentence: a neuromuscular loop that does not close "does not merely perform worse, it fails in a different way". The limit of human performance over 100 metres, which had been the repository's question ten months earlier, was no longer on the front page. The only sprint left at the top was a 94-second training run of the author's, used to show what a shoe pod and a watch can and cannot recover about force.

This chapter follows that turn: where the language came from, what its theory says, what it decides without running anything, and the part of it that comes back to the track.

## From a paradox to a primitive

The language's physics was worked out first in a paper, written in April 2026 for the repository's Olduvai Gorge site. Its title is "Motor Commands and Proprioceptive Return as Phases of a Single Charge Circulation: Resolving the Deafferentation Paradox".[^deaff] The paradox is a classic of motor neuroscience. Patients who lose the sensory nerves from their limbs, so that nothing about the position or stretch of their muscles reaches the spinal cord, keep their strength. Their motor nerves are intact; their muscles contract on command. And yet without vision they cannot reliably perform even simple movements, cannot hold a posture, cannot complete a reach. If movement were a command sent outward to a muscle, losing the return signal should make it less accurate, not impossible.

The paper's answer is that movement is not a command sent outward. It starts from the Hodgkin–Huxley equations of the nerve membrane, the sliding-filament mechanics of muscle and Kirchhoff's laws of circuits. From them it derives a picture of the neuromuscular system as a closed electrical circuit with no connection to an outside ground. In such a circuit a motor command and the sensory return are two phases of one circulation of charge. Remove the return, and the command does not arrive at a weaker result; the circulation cannot complete at all. "Deafferentation does not degrade movement," the paper concludes, "it prevents movement completion, because the circuit cannot close."

The paper's figures are computed from its equations, not from recordings. One of them builds up the latency of the stretch reflex, the fastest closed loop in the body, from the delay of each stage. The language later uses the same budget to define its fastest time scale.

```image
{"src": "03-stretch-reflex.png", "alt": "Four panels: bar charts of the delays that make up the stretch reflex in the upper and lower limb, a stretch pulse followed by a delayed reflex force, and reflex latency rising linearly with limb length.", "caption": "The stretch-reflex budget from the deafferentation paper (computed figure, hehahe olduvai-gorge publications): the delays of mechanotransduction, afferent conduction, spinal synapse, motor conduction, the neuromuscular junction and excitation–contraction coupling, stacked for the upper and lower limb; a stretch and the reflex force that answers it; and latency against limb length, inside the measured bands."}
```

A companion paper on "rambling and trembling" applies the same picture to standing still.[^ramble] Quiet standing is not stillness. The centre of pressure under the feet wanders slowly and also shivers quickly. The paper reads the two components (named rambling and trembling in the posture literature) as two levels of one closed postural circuit. A slow supraspinal loop moves the reference point, and a fast spinal loop holds the body to it. The paper accounts for the changes seen with dual tasks, with ageing and in disease, and for the complete loss of postural control in deafferented patients with their eyes closed. Both topics, "rambling–trembling" and muscle modelling, had appeared in *huygens* the year before as empty files.

## The physics in four statements

The language specification, "Vitruvius: A Language for Musculoskeletal Circuit Experiments — Grammar, Type System, and Operational Semantics of .vvs", runs to 2,574 lines of LaTeX.[^spec] Its physical premise can be stated in four steps.

**Every compartment obeys Kirchhoff.** The neuromuscular system is a graph whose vertices are compartments (a pool of interneurons, a motor neuron, a neuromuscular junction, a muscle fibre, a spindle) and whose edges are conductive pathways. At each vertex, the current arriving equals the rate at which charge builds up on the membrane plus the current through its ion channels:

$$
\sum_{u:(u,v)\in E} I_{uv} = C_m^{(v)}\frac{dV^{(v)}}{dt} + I_{\text{ion}}^{(v)},\qquad
C_m\dot V = -\sum_k g_k(V,t)\,(V - E_k) + I_{\text{ext}}.
$$

**The body is ungrounded.** An electrical ground is an unbounded reservoir of charge, a place current can flow into without changing its potential. The specification proves that the intact neuromuscular graph has none. Every charge crossing a membrane ends up in a fluid compartment of finite volume, and ion pumps redistribute charge rather than supplying it from outside. The reversal potentials $E_k$ are fixed by concentrations inside the body, not by any external reference. The ground in an electrophysiology recording is "an artefact of measurement", a property of the apparatus, and Vitruvius refuses to type-check a model that contains one.

**So the body cannot be at rest.** With charge conserved, metabolism maintaining the ionic gradients, and vertices differing in their conductances, there is no voltage that silences every ionic current at once. Any non-uniform state drives currents along edges that have nowhere to go but round. The theorem's corollary has a striking name, "bounded perpetual motion": rest is "the centre of a limit cycle rather than a fixed point". The empirical signatures it points to are the tonic discharge of muscle spindles at 5–30 Hz in a muscle at rest and the continuous sway of the centre of pressure in a person standing still. The corollary is the *huygens* picture again, the body as a set of limit cycles, now derived from circuit laws rather than assumed.

**Charge closes along the cheapest loop.** If a perturbation is introduced at one vertex, where does it go? The specification's central theorem answers: along the closed path through that vertex that minimises the Joule dissipation,

$$
\Phi[\gamma] = \sum_{k\in\gamma}\frac{J_k^2}{g_k},
$$

subject to current conservation at every vertex. Minimising a positive quadratic form over a linear constraint set has a unique solution, and its stationarity conditions are exactly Kirchhoff's laws on the loop. The physics is classical; the consequence is the language's design. Because the graph is ungrounded, the only admissible ways for a perturbation to resolve are closed paths. If there is no closed path through a vertex, the constraint set is empty and no redistribution satisfies the conditions at all.

```pull
Reducing a gain leaves the constraint set nonempty and changes the minimiser; severing empties the constraint set.
```

That sentence, from the corollary the specification calls the closure obligation, is the whole argument for the primitive. Turning down the strength of a pathway, however far, is a *parametric* change: the circulation still exists, and only its solution moves. Cutting a pathway is a *structural* change: the circulation ceases to exist. The specification states it as a principle, "Structural manipulation is not parametric manipulation", and the language enforces it in its syntax.

## Writing a circulation

A Vitruvius program declares compartments, each with a capacitance and a time-scale stratum, and circuits built from them. Every circuit must give both an outbound and a return path. The README's first example is a postural loop:

```
circuit postural_loop {
  floor    : derived(resting_cut(spinal_in));

  outbound : cortex -> spinal_in -> alpha_mn -> nmj -> fibre;
  return   : fibre -> spindle -> ia_afferent -> spinal_in -> cortex;

  element descend  conducts cortex      -> spinal_in   delay 12.0 ms;
  element ia_axon  conducts ia_afferent -> spinal_in   delay  8.0 ms gain 1.0;
}

experiment deafferentation {
  intact  : postural_loop;

  lesion attenuated : postural_loop with ia_axon scaling 0.1;
  lesion severed    : postural_loop without element(ia_axon);

  observe : closure_index, divergence_time, band_power(reflex);
}
```

The two lesions are the language's design commitment in miniature. `with ia_axon scaling 0.1` reduces the sensory pathway's gain to a tenth; the circuit remains closed, and stays closed at every positive factor, which the implementation checks exhaustively over twelve decades of scaling. `without element(ia_axon)` removes the pathway; the circuit opens, the compiler reports an aperture, and the simulation reports a divergence time rather than raising an error. `scaling 0` is rejected outright, because it would let a parametric operator do a structural thing. In a conventional signal-and-gain model the two lesions are the same limit of one continuum. In Vitruvius they are different operators, and the difference is visible before anything is run.

### Three strata, and why they are separable

Every compartment belongs to one of three time-scale strata. The reflex stratum holds loops that close in 30–100 ms; the spinal stratum, 0.2–1 s; the supraspinal stratum, 1–5 s. The specification insists that the boundaries are measured rather than conventional, and derives the fastest one from its parts. Spindle mechanotransduction (1–5 ms), afferent conduction at about 80 m/s (5–15 ms) and the spinal synapse (0.5–1 ms) start the loop. Efferent conduction (5–15 ms), neuromuscular transmission (0.5–1 ms) and excitation–contraction coupling (10–20 ms) complete it. Together they sum to 22–57 ms for the upper limb and 32–72 ms for the lower, against measured reflex latencies of 30–40 ms and 40–50 ms.

```chart
{"caption": "The reflex loop's latency budget and the three strata, as the Vitruvius specification states them. Each band has its own scale: the components of the upper-limb loop, the summed and measured latencies, and the strata in milliseconds. Click a group to compare it alone.",
 "spec": {"version": "spectacular/v0", "data": {"url": "03-latency.csv"},
  "fields": {"group": {"type": "nominal", "domain": ["reflex loop, upper limb", "reflex loop, lower limb", "strata (ms)"]}, "component": {"type": "nominal"},
   "low_ms": {"type": "quantitative", "title": "latency (ms)"}, "high_ms": {"type": "quantitative"}},
  "layout": {"columns": 3},
  "views": [
   {"id": "lat", "type": "interval", "title": "Latency budget and strata", "low": "low_ms", "high": "high_ms", "label": "group", "color": "component", "scale": "label", "span": 2, "height": 380},
   {"id": "grp", "type": "bars", "title": "Group", "field": "group"}]}}
```

The strata matter because of a proposition about spectra. When oscillating loops with well-separated time constants are weakly coupled, the spectrum of the whole is, to first order, the sum of the parts, with coupling adding a little power at sum and difference frequencies. The separation counts as good when the time constants differ by a factor of five or more. The three strata clear that bar, so their activity can be read apart in a recording, the basis of the rambling–trembling decomposition. The language turns the strata into an effect system: an element at the reflex level may not read supraspinal state directly. "Influence must traverse intervening strata." A model that wants a shortcut has to declare it, `with noise across`, so that cross-stratum coupling is always a deliberate lesion and never an oversight.

### The floor

The last physical idea is a lower bound. Several of the language's observables are fractions of the distance between a current value and an irreducible floor, and the floor has to be strictly positive or the fractions are undefined. Vitruvius defines it as a separation cost. For each element, that cost is the minimum total weight of connections that would have to be cut to isolate it from the rest of the organism. The quantity is the minimum cut of a weighted graph, which by the max-flow–min-cut theorem equals the maximum flow between the element and the rest. A closed, connected circuit with positive edge weights always has a positive floor; a typing rule, T-Floor, refuses any circuit whose floor is declared or derived as zero.

The specification is unusually careful about how a floor is estimated. A floor taken as the smallest value seen in a sample is always positive and so can never falsify a positivity claim, and it is biased upward. A floor estimated as the asymptote of separation cost can come out indistinguishable from zero, which would be a falsification. The program must say which it used. And it quantifies the stakes: if a floor $F$ is misestimated by $\epsilon$, a quantity reported as a fraction of the gap, $\kappa = (S_b - S_a)/(S_b - F)$, becomes

$$
\kappa' = \kappa\left(1 + \frac{\epsilon}{S_b - F}\right) + O(\epsilon^2),
$$

so the error falls almost entirely on effects that act near the floor and leaves those far from it nearly untouched.

## Decided without running anything

The language's central claim is that several properties usually discovered by simulation can be decided from the program text. The Python reference implementation makes the claim concrete: the checker computes them "without consulting a backend". A model can therefore be checked at the cost of parsing, and the diagnostics do not change when the numerical backend does.

| Analysis | Question | How it is decided |
|---|---|---|
| Closure | do the declared outbound and return paths match? | linear in the number of elements |
| Coherence | do alternative routes between two compartments *agree* on delay? | signed transport over declared delays |
| Compartment | are capacitances mixed across anatomy? | units-of-measure typing |
| Stratum | does an element skip a time scale? | an effect system |
| Floor | is the resting separation positive? | graph connectivity |

Two of these deserve a closer look, because they show what a language can see that a simulator cannot easily see.

### Compartments as units

A charge computed against one compartment's capacitance carries that compartment with it, and mixing charges computed against different capacitances is a type error. The specification describes this as working "in the manner of dimensional analysis but over anatomical rather than metric units". A physicist checks that metres are not added to seconds. Vitruvius checks that the charge on a muscle fibre is not added to the charge on a spindle as if they were the same kind of quantity. In the shipped programs the capacitances are 1.41 × 10⁻⁴ F for the fibre and 2 × 10⁻⁹ F for the spindle.

### Closure is not coherence

The most interesting analysis was added late, on 19 August 2026, and it answers a question closure cannot. A circuit can offer two routes between the same pair of compartments: a fast and a slow motor pathway converging on one junction, say. If both routes are declared, the circuit is closed, and closure has nothing more to say. But if the two routes take different times, the circulation no longer has one well-defined loop delay, and every quantity computed from that delay is ambiguous.

Coherence asks whether the routes *agree*. Each hop is given a signed transport, its declared delay counted positive when the hop is traversed along the element's direction and negative when traversed against it. Around a cycle made of one route forward and the other backward, the transports sum to zero exactly when the routes agree. The coherence margin of a circuit is minus the largest such disagreement over every pair of compartments:

$$
\kappa(C) = -\max_{a\neq b}\Big(\max_{p}\,\ell(p) - \min_{p}\,\ell(p)\Big),
$$

where $p$ runs over the directed routes from $a$ to $b$ and $\ell(p)$ is the sum of declared delays along $p$. A margin of zero means perfect agreement; a negative margin measures the worst disagreement. Because it reads declared delays only, it can be computed before any integration, which is what makes it possible to *refuse* a lesion that would break agreement rather than discover the damage afterwards.

The repository's validation suite tests the independence of the two properties on 200 random circulations, each a five-compartment loop with one parallel route whose delay may differ from the route it parallels. Its results file is not committed, so this book regenerated the test with a short, independent reimplementation and the suite's own random seed, 20260819. It reproduces the README's numbers exactly: all 200 circuits closed, 76 of them carry a strictly negative margin, and the disagreements run from 4.9 to 29.4 ms.

```chart
{"caption": "Closure is not coherence: 200 random circulations, every one of them closed, regenerated from the validation suite's construction and seed (20260819) by an independent stdlib script. Click 'incoherent' to isolate the 76 whose parallel routes disagree; brush the histogram to compare the size of the disagreement with each circuit's own loop delay.",
 "spec": {"version": "spectacular/v0", "data": {"url": "03-coherence.csv"},
  "fields": {"coherence": {"type": "nominal", "domain": ["coherent", "incoherent"], "palette": ["#4e79a7", "#e15759"]}, "closure": {"type": "nominal"},
   "disagreement_ms": {"type": "quantitative", "title": "worst route disagreement (ms)"}, "loop_ms": {"type": "quantitative", "title": "loop delay (ms)"}, "circuit": {"type": "quantitative", "title": "circuit"}},
  "layout": {"columns": 2},
  "views": [
   {"id": "sc", "type": "scatter", "title": "Disagreement against loop delay", "x": "loop_ms", "y": "disagreement_ms", "color": "coherence", "pointSize": 5},
   {"id": "hi", "type": "histogram", "title": "Worst disagreement", "field": "disagreement_ms", "bins": 40},
   {"id": "co", "type": "bars", "title": "Coherence", "field": "coherence"},
   {"id": "cl", "type": "bars", "title": "Closure", "field": "closure"}]}}
```

The disagreements are not small. They are comparable to the loop delays themselves, about 22 to 53 ms in this construction. A shipped program, `11_coherence_holonomy.vvs`, makes the point with anatomy instead of random numbers. Three circuits share a closure index *and* the same loop latency of 33.8 ms (2.0 + 5.0 + 0.8 + 15.0 + 3.0 + 8.0 ms), and only coherence separates them. In one the parallel pathway costs the same and the circuit is coherent; in another the routes disagree by 16 ms of delay. A further check runs the other way: removing the disagreeing route with `without element` restores agreement, while turning it down with `with … scaling` leaves the disagreement exactly where it was, "120/120 in both directions". Coherence reads delays; scaling alters a gain. The structural–parametric distinction shows up again, this time in time rather than in topology.

```aside How the coherence sweep is built
Each random circuit has compartments $c_0,\dots,c_4$ joined forward by elements with delays drawn uniformly from 2–12 ms, a return element $c_4\to c_0$ of 4–10 ms, and a parallel route $c_0\to p_0\to c_2$ whose two hops each take half of the $c_0\to c_1\to c_2$ delay, the second plus a mismatch. The mismatch is 0 with probability two-thirds and uniform on 4–30 ms otherwise. The margin is computed by enumerating all simple directed paths between every ordered pair of compartments and taking the largest spread of path delays. With the suite's seed and draw order, the regenerated sweep (`scripts/03-vitruvius.py`) gives 76 incoherent circuits, a worst disagreement of 29.425 ms and a smallest non-zero one of 4.859 ms, matching `coherence_validation.json` as the README reports it (`closed_and_incoherent: 76`, `worst_margin_s: -0.029425`).
```

### An estimator that cannot be written

One more rule shows the language's attitude to statistics. Experiment 7 of the shipped programs demonstrates a "telescoping" estimator. Estimating the power of an event from the same data that measures the outcome is an algebraic identity, which agrees with itself on every possible dataset and so tests nothing. Vitruvius makes it unwritable. An untyped `kappa` is rejected; the estimator must declare an event type, and an analysis, `type_separation`, reports whether that typing separates anything at all. It is a small rule with a large reach. The programme's earlier work had leaned on agreement between a model and the data it was built from. The comparison of Bolt's parameters with optima taken from Bolt's parameters, in Chapter 2, is an example. Here the language forbids the degenerate case by construction.

## Twelve experiments and a second witness

The repository ships twelve experiments, each a program in the language with a stated purpose.[^exp] The first derives the difference between spasticity and flaccidity after a stroke from closure alone. Damage above the spinal motor neuron leaves the reflex loop closed and unopposed; damage to the motor neuron itself opens it. The second builds a level-dependent picture of spinal-cord injury from templates. The third, a nerve block in phases, produces what the README calls "coordination loss with intact strength", the deafferentation paradox from the opening of this chapter, now as the output of a program. Others treat targeted muscle reinnervation and mirror therapy as repairs of closure. The only operator that can carry a circuit from open back to closed is `reroute`. Others cover four types of tremor from one anatomy and joint stiffness emerging from co-contraction of an antagonist pair sharing compartments. Others again treat the fatigable weakness of myasthenia as a trajectory through phases, and the asymmetry of gait with a prosthesis as a change of capacitance.

Two implementations run them: a Python reference of about 5,100 lines across 19 modules, and a TypeScript engine with a browser-based editor of about 10,100 lines. The README counts 209 tests, 116 in TypeScript and 93 in Python. It states that the two implementations agree exactly on every shipped program's arm and closure counts, "which makes backend-independence a checked property rather than a claim". The specification proves progress and preservation for the type system, a join-semilattice structure for composing lesions, termination, and backend independence.

The editor adds a check of a different kind: anatomy as a second witness. A program can bind its compartments to the joints of a three-dimensional rig authored by someone who never saw the program. The rig carries information the program does not: an adjacency and a tissue index. The shipped rig, an animated arm, has 32 joints in three co-registered chains (bone, vein and muscle) whose rest positions agree to four decimal places. Two of the four binding checks fired on circuits written without them in mind. One found an element conducting between joints two hops apart. The other found two independent elements declaring delays 5.5 times longer than conduction over their measured distance would predict, "the same ratio for both, as expected when synaptic delay dominates".

## Back to the track

The last part of the language comes back to the sprinter, and to the question the prologue raised: what can consumer instruments actually say about the force under the foot?

### What a shoe pod can know

A foot pod and a watch record, for every step, the contact time, the step frequency, the vertical oscillation and the speed. They do not record force. But the Python module `gait_dynamics.py` starts from a conservation law that makes one force quantity exact.[^gait] Over a steady run the body's vertical momentum returns to where it started every step. The upward impulse the ground delivers during one contact must therefore equal the downward impulse of gravity over the whole step:

$$
\bar F_v\,t_c = m g\,t_{\text{step}}\qquad\Longrightarrow\qquad \frac{\bar F_v}{mg} = \frac{t_{\text{step}}}{t_c}.
$$

The identity is not a model fit. It is impulse–momentum, and it holds whatever the shape of the force within the contact. Everything beyond the mean needs an assumption, and the module names each one where it is used. The peak force needs a waveform: for a half-sine contact, $F(t) = F_{\text{peak}}\sin(\pi t/t_c)$, the mean is $2/\pi$ of the peak, so $F_{\text{peak}} = \tfrac{\pi}{2}\bar F_v$. The rise of the body during flight is ballistic, $h = g t_f^2/8$. And the compression of the leg needs the spring-mass geometry of McMahon and Cheng. The leg sweeps a half-angle $\theta = \arcsin\big(v\,t_c/(2L_0)\big)$ while the foot is planted, so it shortens by the vertical drop of the body plus the geometric term,

$$
\Delta L = \Delta y + L_0(1 - \cos\theta),
$$

and the leg's stiffness is the peak force divided by that compression. The vertical stiffness divides by $\Delta y$ alone; the difference between the two is exactly the sweep.

```chart
{"caption": "What contact time and step frequency determine, computed for a nominal runner (75 kg, leg length 0.95 m) over a grid of speeds and contact times. Mean vertical force follows exactly from impulse–momentum (t_step / t_c body weights); peak force, stance drop and stiffness add the half-sine waveform and the spring-mass geometry. Brush a band of contact times in the first panel and see where those steps sit in speed and stiffness; note how fast leg stiffness climbs as contact shortens.",
 "spec": {"version": "spectacular/v0", "data": {"url": "03-podforce.csv"},
  "fields": {"speed_ms": {"type": "quantitative", "title": "speed (m/s)"}, "contact_ms": {"type": "quantitative", "title": "contact time (ms)"},
   "contact_fraction": {"type": "quantitative", "title": "contact / step period"}, "fmean_bw": {"type": "quantitative", "title": "mean vertical force (body weights)"},
   "fpeak_bw": {"type": "quantitative", "title": "peak vertical force, half-sine (BW)"}, "k_leg_kn_m": {"type": "quantitative", "title": "leg stiffness (kN/m)"},
   "k_vert_kn_m": {"type": "quantitative", "title": "vertical stiffness (kN/m)"}, "leg_compression_cm": {"type": "quantitative", "title": "leg compression (cm)"}},
  "layout": {"columns": 2},
  "views": [
   {"id": "exact", "type": "scatter", "title": "The exact part: mean force against contact fraction", "x": "contact_fraction", "y": "fmean_bw", "color": "speed_ms", "pointSize": 4},
   {"id": "cube", "type": "scatter3d", "title": "Speed, contact and leg stiffness", "x": "speed_ms", "y": "contact_ms", "z": "k_leg_kn_m", "color": "fpeak_bw"},
   {"id": "tc", "type": "histogram", "title": "Contact time", "field": "contact_ms", "bins": 15},
   {"id": "kk", "type": "scatter", "title": "Vertical against leg stiffness", "x": "k_vert_kn_m", "y": "k_leg_kn_m", "color": "speed_ms", "pointSize": 4}]}}
```

Every point in the first panel lies on one curve, the hyperbola $\bar F/mg = 1/(\text{contact fraction})$, because that panel holds only the exact part. The other panels spread out, because they depend on the assumptions. The figure makes concrete what the README's scope paragraph says in words: "Peak forces require a contact waveform the sensors do not record, joint moments are quasi-static, and moment arms are population values. Each is a parameter rather than a constant, surfaced next to the number it conditions."

```aside Duty factor, step and stride
The module's docstring states the conservation law over a *stride*, $\bar F\,t_c = mg\,t_{\text{stride}}$, and defines the duty factor as contact time over stride time for one leg, so that $\bar F/mg = 1/\text{duty}$. A stride holds two steps and therefore two contacts, one per foot, which share the stride's vertical impulse; per contact the identity reads $\bar F\,t_c = mg\,t_{\text{step}}$, giving $\bar F/mg = t_{\text{step}}/t_c = 1/(2\,\text{duty})$. The figure above uses the per-step form. The same factor carries into the peak force, the stiffnesses and every downstream number, so a reader comparing figures across the repository and this book should check which convention a value was computed under.
```

The README's demonstration runs this pipeline on the author's own 94-second sprint, 42 strides at 4.3 to 5.6 m/s, and two of its lessons are general enough to state without the numbers. The first is about units. Speed, step length and cadence are redundant, since speed must equal length times cadence divided by a convention factor. Testing that identity on the data showed that the watch and the shoe pod use different conventions for cadence, a factor of two apart. It also showed that assuming one for both produced an impossible peak force. The units were, in the README's phrase, "discovered, not assumed". The second is about what a device means by vertical oscillation. A pod's figure is the total excursion of the body per step, which is the dip during stance plus the arc of flight. The spring-mass model needs the stance dip alone, and passing it the total understates the stiffness by about a third. The book does not reproduce the session's values.

### Could this muscle do it?

The force that inverse dynamics finds at a joint is a net moment, the sum of every muscle pulling one way minus every muscle pulling the other. Splitting it between them is indeterminate without electromyography, and the module refuses to pretend otherwise. What it does instead is ask a forward question: given a muscle model and an activation, *can* the muscle produce the tendon force the joint moment implies?

The muscle is a Thelen (2003) Hill-type unit, implemented from the paper. It carries the guards that the OpenSim simulator adds and the paper does not state.[^hill] Its fibre force is the sum of an active contractile element and a passive elastic one. The force is carried through a pennation angle to a tendon in series. The state integrated is the fibre length, and activation follows its own first-order dynamics with a time constant of 15 ms rising and 50 ms falling. Four constitutive curves define it.

```chart
{"caption": "The four constitutive curves of the Thelen (2003) muscle as implemented in Vitruvius' hill.py, computed with its default parameters (a generic unit, not a named muscle): active and passive force–length against normalised fibre length, force–velocity at three activation levels (negative velocity is shortening), and the tendon's exponential toe and linear region. Click a curve in the list to isolate it; brush the force axis near 1 to see which curves reach maximum isometric force and where.",
 "spec": {"version": "spectacular/v0", "data": {"url": "03-thelen.csv"},
  "fields": {"curve": {"type": "nominal", "domain": ["active force–length", "passive force–length", "force–velocity, a = 1.0", "force–velocity, a = 0.5", "force–velocity, a = 0.2", "tendon toe and linear region"]},
   "axis": {"type": "nominal"}, "x": {"type": "quantitative", "title": "normalised length, velocity or strain (see curve)"}, "force_norm": {"type": "quantitative", "title": "force / maximum isometric force"}},
  "layout": {"columns": 2},
  "views": [
   {"id": "cv", "type": "scatter", "title": "Constitutive curves", "x": "x", "y": "force_norm", "color": "curve", "pointSize": 2, "span": 2, "height": 340},
   {"id": "cl", "type": "bars", "title": "Curve", "field": "curve"},
   {"id": "fh", "type": "histogram", "title": "Force", "field": "force_norm", "bins": 50}]}}
```

The active force–length curve is a Gaussian in normalised fibre length, $f_{l} = \exp[-(\bar l_M - 1)^2/\gamma]$ with $\gamma = 0.45$, peaking at the optimal length. The passive curve is zero up to the optimal length and exponential beyond it. The force–velocity curve is Hill's hyperbola. Force falls as the fibre shortens faster, reaching zero at a maximum shortening velocity of ten optimal lengths per second at full activation. It rises above isometric when the fibre is stretched, to a plateau of 1.4 times. The tendon is soft at first (the "toe") and then linear, reaching maximum isometric force at 4 % strain.

The code records three places where the published equations and a working simulator differ. Without a cap on the eccentric asymptote, which OpenSim adds and Thelen's paper lacks, the inverse of the force–velocity relation is singular at the eccentric plateau and an integrator "walks straight into it". The tendon constants use exact expressions rather than the paper's rounded ones. And Thelen's force–velocity expression already contains activation and force–length, so multiplying by them again, as is correct in models where force–velocity is a pure multiplier, double-counts. The default parameters, a maximum isometric force of 7,400 N and an optimal fibre length of 9.3 cm, come from a textbook exercise, and the docstring is explicit that they are "NOT a named muscle". Driven over one stance phase of the author's run, the unit could produce comfortably more than the force the Achilles tendon was required to carry. The README frames the result exactly: the model answers "could this muscle do it", not "did it".

### Minimum jerk

The last model concerns the swinging leg. A classical hypothesis in motor control holds that the nervous system plans point-to-point movements to minimise jerk, the rate of change of acceleration, integrated over the movement. The solution, for a movement of distance $\Delta x$ in time $D$, is a fifth-order polynomial in the normalised time $s = t/D$:

$$
x(s) = x_i + \Delta x\,(10s^3 - 15s^4 + 6s^5),
$$

whose speed profile is a symmetric bell with a peak exactly 15/8 of the mean.

```chart
{"caption": "The minimum-jerk trajectory, computed: position, speed, acceleration and jerk over a normalised movement. The three-dimensional view is the movement's phase portrait (position, speed, acceleration), coloured by time. Brush the middle of the movement in the speed panel to see where the peak lies in the other views; the peak-to-mean speed ratio is exactly 1.875.",
 "spec": {"version": "spectacular/v0", "data": {"url": "03-minjerk.csv"},
  "fields": {"s": {"type": "quantitative", "title": "normalised time t/D"}, "position": {"type": "quantitative", "title": "position (Δx = 1)"},
   "speed": {"type": "quantitative", "title": "speed"}, "acceleration": {"type": "quantitative", "title": "acceleration"}, "jerk": {"type": "quantitative", "title": "jerk"}},
  "layout": {"columns": 2},
  "views": [
   {"id": "sp", "type": "scatter", "title": "Speed", "x": "s", "y": "speed", "color": "jerk", "pointSize": 3},
   {"id": "pp", "type": "scatter3d", "title": "Phase portrait", "x": "position", "y": "speed", "z": "acceleration", "color": "s"},
   {"id": "ac", "type": "scatter", "title": "Acceleration", "x": "s", "y": "acceleration", "pointSize": 3},
   {"id": "jk", "type": "scatter", "title": "Jerk", "x": "s", "y": "jerk", "pointSize": 3}]}}
```

The polynomial follows from a short calculation. Minimising the integral of the squared jerk, $\int_0^D \dddot x^{\,2}\,dt$, gives by the calculus of variations the Euler–Lagrange equation $x^{(6)} = 0$, so the trajectory is a polynomial of degree five. Its six coefficients are fixed by six boundary conditions: the movement starts and ends at rest, with zero speed and zero acceleration at both ends, and covers the distance $\Delta x$. The conditions leave exactly the combination $10s^3 - 15s^4 + 6s^5$.

Differentiating gives the speed, $\dot x = (\Delta x/D)\,30s^2(1 - s)^2$, which is symmetric about the midpoint and largest there. At $s = 1/2$ it equals $30/16 = 1.875$ times the mean speed $\Delta x/D$, which is where the ratio of 15/8 comes from. The acceleration, $(\Delta x/D^2)(60s - 180s^2 + 120s^3)$, peaks at $s = 1/2 - \sqrt3/6 \approx 0.21$ with a value of $10/\sqrt3 \approx 5.77$ in the same units. The jerk is largest at the two ends, where it reaches 60. The ratio of peak to mean speed depends on nothing but the shape of the solution: no mass, no distance and no duration enters it. That is what makes it a clean test. A single measured stride, from any runner at any speed, either has a bell of that proportion or it does not.

Applied to the swing of a sprinter's leg, the model gives a ratio of exactly 1.875; studies of reaching movements report about 1.75. The README notes the difference, a 7.1 % overshoot, and reports it "rather than smoothed over". The swinging leg in sprinting is not a reaching arm, and the hypothesis may simply not apply to it at full speed, which is itself a finding.

## What changed, and what did not

Read as a sequence, the three repositories of Part I look like a programme moving away from its question. In September 2025 it asked what limits human speed over 100 metres and answered 9.18 s. In January 2026 it built 9.57 ± 0.03 s from four constraints. In August 2026 it wrote a language in which the question cannot even be asked directly. Vitruvius has no observable called "race time", and its README's only sprint is a training run at less than half of Bolt's top speed.

Read for its ideas, the sequence is more continuous. The limit cycle of *huygens*, rest as a rhythm rather than a fixed point, becomes a theorem about ungrounded circuits. The critical coupling below which oscillators cannot stay in step becomes the closure obligation, below which a circulation cannot exist. The coupling that decays during a race becomes the distinction between attenuation, which changes a solution, and severance, which removes it. What changed is the standard of proof. The earlier manuscripts state numbers; the language decides properties from text, ships two implementations that must agree, regenerates its own validation with a fixed seed, and writes the scope of every result beside it.

The other change is in what counts as evidence about a body. The 100-metre derivation drew on a population, the 25,244 athletes who have run the 400 metres since the first modern Olympics, held outside the repositories. The language works from a single recording of one runner and says precisely which of its outputs are exact, which rest on an assumption, and which it refuses to compute. That attitude, to the athlete as a source of data that has to be accounted for line by line, is where the second part of the book begins.

```repo
hehahe
```

[^deaff]: `olduvai-gorge/publications/musculo-skeletal-derivation/derivation-of-musculo-skeletal-system.tex` in [hehahe](https://github.com/fullscreen-triangle/hehahe), 1,752 lines, with its five computed panels in `figures/` and a validation record in `validation/paper1_validation_results.json`.
[^ramble]: `olduvai-gorge/publications/rambling-trembling-wearable-sensors/rambling-trembling-wearable-sensors.tex`, 1,096 lines, with five panels in `figures/`.
[^spec]: [`musculo-skeletal/docs/musculo-skeletal-syntax/musculo-skeletal-syntax.tex`](https://github.com/fullscreen-triangle/hehahe/blob/HEAD/musculo-skeletal/docs/musculo-skeletal-syntax/musculo-skeletal-syntax.tex), 2,574 lines. Kirchhoff and the membrane are at lines 361–370, the ungrounded proposition at line 386, no static equilibrium at line 425, and circulation and aperture at lines 490–499. Minimum-dissipation closure is at lines 510–517, strata at line 572, spectral separability at line 589 and the floor at lines 930–946. Floor sensitivity is at line 989, the static analyses run from line 1050, and the metatheory is at lines 1170–1589.
[^exp]: [`musculo-skeletal/python/`](https://github.com/fullscreen-triangle/hehahe/tree/HEAD/musculo-skeletal/python): `README.md`, `experiments/*.vvs`, `validate_coherence.py` and the `vitruvius/` package. The `results/` folder is gitignored and regenerated by `run_all.py` and `validate_coherence.py`.
[^gait]: [`musculo-skeletal/python/vitruvius/gait_dynamics.py`](https://github.com/fullscreen-triangle/hehahe/blob/HEAD/musculo-skeletal/python/vitruvius/gait_dynamics.py): the conservation statement in the module docstring, the peak force near line 123, flight and rise at lines 144–153, leg compression at lines 169–193.
[^hill]: [`musculo-skeletal/python/vitruvius/hill.py`](https://github.com/fullscreen-triangle/hehahe/blob/HEAD/musculo-skeletal/python/vitruvius/hill.py): parameters from line 37, the constitutive curves at lines 104–185, activation at line 204, minimum jerk at line 370.

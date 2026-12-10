+++
title = "ATP is the clock"
dek = "Nebuchadnezzar began by rewriting the cell's equations so that they ran on fuel instead of seconds. Seventeen months later it had become a graph of the human cytosol that refuses to answer what its data cannot decide, and the reactions it could not decide were the ones a sprint runs on."
part = "inside"
repos = ["nebuchadnezzar"]
+++

The sprinter behind this programme had been measured many times from the outside. Electrocardiograms traced the heart's timing, respiration tests read the gas going in and out, blood tests sampled what the circulation carried, scans imaged the legs, and ultrasound was applied to them as therapy. Every one of those instruments stops at the skin, or at a vein, or at the resolution of a tissue. None of them sees where the work of running is actually paid for: inside muscle fibres, in reactions that turn one molecule into another a few million times a second per cell.

The first second of a sprint is a chemical event before it is a mechanical one. As textbook background, and not as a result of any repository in this book: a muscle fibre holds only enough adenosine triphosphate (ATP) for a very short burst of maximal contraction. It keeps that store nearly constant by transferring phosphate from phosphocreatine to adenosine diphosphate (ADP), a reaction catalysed by creatine kinase. Within seconds, glycolysis supplies a growing share, and much of its pyruvate is reduced to lactate by lactate dehydrogenase. Oxidative metabolism contributes from the start, but over 10 seconds its share is the smallest of the three. The 9.58 in Berlin and the 10.78 behind this programme were both paid for, almost entirely, by those three systems.

Nebuchadnezzar was the programme's attempt to write that chemistry down. It is a long-lived repository, with 72 commits from 18 June 2025 to 23 November 2026, and it changed its mind about what a model of the cell should be more than once.[^history] It is worth saying at the outset what it did not do. No version of its README mentions sprinting, athletes, Bolt or lactate; a search of the whole history for "sprint" finds nothing.[^nosprint] The repository never computed the ATP turnover of a 100 m or the depletion of phosphocreatine in one. The sprint enters it from the side, through a single finding in its most recent and most careful component, which is where this chapter ends.

## A clock measured in fuel

The founding idea fits in one sentence of the first README, committed on the day the repository was created:

```pull
Nebuchadnezzar is a revolutionary systems biology framework that models intracellular processes through hierarchical probabilistic electrical circuits, using ATP as the fundamental rate unit instead of time.
```

Ordinary chemical kinetics writes every rate against the clock: a substrate $S$ consumed by an enzyme $E$ disappears at $dS/dt = -k[S][E]$. The README proposed to write it against fuel spent instead.[^readme1] For a process that consumes ATP at a rate $v_{\mathrm{ATP}}$, the same reaction becomes

$$
\frac{dS}{d[\mathrm{ATP}]} = -\frac{k[S][E]}{v_{\mathrm{ATP}}[\mathrm{ATP}]},
$$

the change in substrate per unit of ATP consumed. Nothing about the chemistry is lost by the change of variable. The manuscript that formalised the engine in August 2025 states the identity that links the two descriptions, which is the chain rule:[^chain]

$$
\frac{dx}{d[\mathrm{ATP}]} = \frac{dx/dt}{d[\mathrm{ATP}]/dt}, \qquad \frac{dx}{dt} = \frac{dx}{d[\mathrm{ATP}]}\cdot\frac{d[\mathrm{ATP}]}{dt}.
$$

The analogy is a car trip measured in litres of petrol rather than in minutes. The distance covered per litre is a property of the engine and the road; the distance covered per minute also depends on how hard the driver presses the pedal. Separating the two is the point. A process that stalls when fuel runs short stalls automatically in equations written per unit of fuel, because its rate per molecule of ATP is the quantity being integrated. The clock time it takes is recovered afterwards by multiplying by the rate at which fuel is being spent.

For a sprinter's muscle this is a natural way to think. The question "how many cross-bridge cycles per second" depends on how fast ATP is being regenerated, and that depends on phosphocreatine, glycolysis and oxygen, which are themselves ATP-dependent. A description in which ATP is the independent variable puts the shared currency at the centre of every equation.

## The adenylate pool

The Rust engine written in the first week of the repository, between 18 and 26 June 2025, makes the idea concrete. Its unit of state is the adenylate pool: ATP, ADP and adenosine monophosphate (AMP). The "physiological" pool it starts from is 5.0 mM ATP, 0.5 mM ADP and 0.05 mM AMP.[^pool] From those three numbers the engine computes Atkinson's energy charge (EC), the fraction of the pool's phosphoanhydride bonds that are full:

$$
EC = \frac{[\mathrm{ATP}] + \tfrac12[\mathrm{ADP}]}{[\mathrm{ATP}]+[\mathrm{ADP}]+[\mathrm{AMP}]}.
$$

For the default pool $EC = 5.25/5.55 \approx 0.946$. The engine sorts energy charge into four bands: high above 0.85, moderate from 0.75 to 0.85, low from 0.60 to 0.75 and critical below 0.60. It assigns target values by metabolic state: 0.85 at rest, 0.90 when active, 0.95 at high activity and 0.80 under stress.[^bands]

The second quantity is the free energy released when one ATP is hydrolysed. The code writes it in the standard form, in which the gas constant times the temperature (RT) multiplies the logarithm

$$
\Delta G = \Delta G^{\circ\prime} + RT\ln\frac{[\mathrm{ADP}][\mathrm{P_i}]}{[\mathrm{ATP}]},
$$

with $\Delta G^{\circ\prime} = -30.5$ kJ/mol at pH 7 and 25 °C, a temperature correction of $-50\,(T-298)$ J/mol and a pH correction of $2300\,(7-\mathrm{pH})$ J/mol. The code takes body temperature as $T = 310$ K and the cytosolic pH as 7.4.[^dg] At those conditions the corrected standard value is $-32.0$ kJ/mol. The logarithm is where the pool enters: the further the ratio of products to ATP is held below one, the more energy each hydrolysis releases.

```aside The pool in the engine, exactly
Concentrations in mM: ATP 5.0, ADP 0.5, AMP 0.05, inorganic phosphate 5.0. Synthesis rate 1.0, degradation rate 0.1. Admissible energy charge 0.70 to 0.95.

$\Delta G^{\circ\prime}(T,\mathrm{pH}) = -30\,500 - 50\,(T-298) + 2300\,(7-\mathrm{pH})$ J/mol.

The code passes millimolar values straight into the logarithm, which gives $-33.8$ kJ/mol for the default pool. Converted to molar, as the figures in this chapter do, the same pool gives $-51.6$ kJ/mol, the magnitude usually quoted for working muscle. The two differ by $RT\ln 10^{-3}$, about 17.8 kJ/mol at 310 K: a choice of standard state, not of chemistry.

Turnover is defined as consumption divided by [ATP]; the phosphorylation potential as $[\mathrm{ATP}]/([\mathrm{ADP}][\mathrm{P_i}])$.
```

## Integrating in ATP steps

The engine's solver carries the three concentrations forward with a fourth-order Runge–Kutta scheme, but its step is a quantity of ATP rather than an interval of time. In each step it first estimates how much ATP the cell consumes in a clock interval $\Delta t$: a base rate of 0.1 times [ATP] times the energy charge, capped at 0.1 mM per step. It then integrates the pool across that much consumption with the derivatives[^solver]

$$
\begin{aligned}
c &= s\,[\mathrm{ADP}]\max(L,0.1),\\
\frac{d[\mathrm{ATP}]}{d\mathrm{ATP}_{\mathrm{used}}} &= -1 + \frac{s[\mathrm{ADP}]}{c} - \frac{d[\mathrm{ATP}]}{c},\\
\frac{d[\mathrm{ADP}]}{d\mathrm{ATP}_{\mathrm{used}}} &= 1 - \frac{s[\mathrm{ADP}]}{c},\\
\frac{d[\mathrm{AMP}]}{d\mathrm{ATP}_{\mathrm{used}}} &= \frac{d[\mathrm{ATP}]}{c},
\end{aligned}
$$

where $s = 1.0$ is the synthesis rate, $d = 0.1$ the degradation rate and $L$ the ATP level at which the step is evaluated. The three derivatives sum to zero, so the total adenylate pool is conserved exactly, as it should be: phosphate moves between the three forms, and adenosine is neither made nor destroyed.

The figure below runs that solver as written, from the physiological pool, and asks what happens when the demand is raised. Demand enters only through the size of each ATP step per second. The coded base rate is one of the three runs; the other two multiply it by 3 and by 10, which are illustrative choices, not repository values.

```chart
{"caption": "The engine's adenylate integrator, run as coded from 5 mM ATP (computed from nebuchadnezzar's solver). Left: plotted against ATP spent, the three demand levels lie on one curve; that is the point of writing the equations per unit of fuel. Right: against the clock, the same curve is traversed faster as demand rises. Brush the energy-charge histogram between 0.6 and 0.75 (the 'low' band) and see that it is crossed at the same ATP spent but at very different times. Click a band to isolate it.",
 "spec": {"version": "spectacular/v0", "data": {"url": "11-adenylate.csv"},
  "fields": {"demand": {"type": "nominal", "domain": ["1x coded demand", "3x", "10x"]},
             "band": {"type": "nominal", "domain": ["high (>0.85)", "moderate (0.75-0.85)", "low (0.60-0.75)", "critical (<0.60)"], "palette": ["#2a9d8f", "#8ab17d", "#e9c46a", "#e76f51"]},
             "atp_used_mM": {"type": "quantitative", "title": "ATP spent (mM)"},
             "energy_charge": {"type": "quantitative", "title": "energy charge"},
             "t_s": {"type": "quantitative", "title": "clock time (s)"},
             "ATP_mM": {"type": "quantitative", "title": "[ATP] (mM)"},
             "dG_hydrolysis_kJ": {"type": "quantitative", "title": "ΔG of hydrolysis (kJ/mol, molar)"}},
  "layout": {"columns": 2},
  "views": [{"id": "used", "type": "scatter", "title": "Energy charge against ATP spent", "x": "atp_used_mM", "y": "energy_charge", "color": "demand"},
            {"id": "clock", "type": "scatter", "title": "[ATP] against clock time", "x": "t_s", "y": "ATP_mM", "color": "demand"},
            {"id": "ec", "type": "histogram", "title": "Energy charge", "field": "energy_charge", "bins": 50},
            {"id": "band", "type": "bars", "title": "Band (engine's classes)", "field": "band"},
            {"id": "dg", "type": "scatter", "title": "Free energy of hydrolysis along the way", "x": "atp_used_mM", "y": "dG_hydrolysis_kJ", "color": "band", "span": 2}]}}
```

Two features of the run deserve a sentence each. First, the pool drains. Within the first five millimolar of ATP spent, [ATP] falls from 5 to about 1.5 mM and the energy charge drops from 0.95 into the low band. Thereafter ADP slowly converts to AMP and the charge sinks through the critical band. The solver contains a synthesis term, but as coded it cannot keep pace with a sustained demand. Second, the hydrolysis energy depends on the ratio of ADP to ATP. Every millimolar spent therefore makes the next molecule of ATP release less energy, from about $-52$ kJ/mol at the start to about $-43$ kJ/mol once the pool has run down. A cell running on this pool would feel its fuel weakening as well as running out, which is the qualitative picture physiologists give of fatigue in a maximal effort.

## Regulation by energy charge

A second module of the same June 2025 code lets the turnover rates themselves respond to the energy charge. Synthesis rises as charge falls, and hydrolysis falls with it:[^feedback]

$$
v_{\mathrm{synth}} = 10\,(1-EC)^2,\qquad v_{\mathrm{hydro}} = 5\,EC^2\quad(\mathrm{mM\,s^{-1}}).
$$

The two laws are a feedback loop with a single balance point. Setting them equal, $\sqrt{2}\,(1-EC) = EC$, gives $EC^\ast = \sqrt2/(1+\sqrt2) \approx 0.586$. Taken alone, then, these two laws settle the cell just inside the band the same engine labels critical; the state targets of 0.85 to 0.95 live in a different part of the code. The laws fix the direction of regulation (low charge speeds synthesis and slows spending) rather than the level a resting cell holds.

The same module gives the rate laws that make individual processes ATP-dependent. A Michaelis–Menten process with an ATP-dependent maximal rate, and a cooperative Hill process, are written[^laws]

$$
v=\frac{V_{\max}[\mathrm{ATP}][S]}{(K_m+[S])(K_{\mathrm{ATP}}+[\mathrm{ATP}])},\qquad v=\frac{V_{\max}[\mathrm{ATP}]^n}{K_{\mathrm{ATP}}^n+[\mathrm{ATP}]^n}[S],
$$

with linear, threshold and exponential dependences as alternatives. A cooperative law with $n$ near 2 behaves like a switch: the rate barely moves while ATP is plentiful and collapses over a narrow range once it is not.

## The membrane as a circuit

The repository's name for its second organising idea is the "hierarchical probabilistic electrical circuit". The cell membrane is the obvious place to start, because it already is a circuit: a lipid bilayer is a capacitor, ion channels are conductances, and the concentration differences across the membrane are batteries. The README of June 2025 writes the membrane equation in both clocks:[^readmemem]

$$
C_m\frac{dV}{dt} = -I_{\mathrm{total}},\qquad C_m\frac{dV}{d[\mathrm{ATP}]} = -\frac{I_{\mathrm{total}}}{d[\mathrm{ATP}]/dt}.
$$

The engine's channel library, committed on the first day under the message "ion channels", defines four channels by conductance, reversal potential and gating.[^channels]

| Channel | Conductance | Reversal | Gating |
|---|---|---|---|
| Na$_v$1.1 | 20 pS | +50 mV | $m^3h$, activation −55 mV, inactivation −30 mV |
| K$_v$1.1 | 36 pS | −77 mV | $n^4$ |
| K$_{\mathrm{ATP}}$ | 80 pS | −85 mV | closed by ATP, $K_m$ 10 µM, Hill 1 |
| Ca$_v$1.2 | 25 pS | +120 mV | voltage |

The ATP-sensitive potassium channel is the most interesting entry for a model in which ATP is the clock. Its open probability is multiplied by $1 - f([\mathrm{ATP}])$, so it shuts as ATP rises and opens as ATP falls: an electrical readout of the metabolic state. The library also charges each channel for its gating, 0.001 ATP units for a voltage-gated channel, 0.005 for a ligand-gated one, 0.002 for a mechanosensitive one and nothing for the passive K$_{\mathrm{ATP}}$ channel.

When the engine resolves a channel into its detailed circuit, it uses the gating rates of Hodgkin and Huxley's 1952 squid-axon model. They are written in the modern convention with rest near −65 mV, with $V$ in millivolts and rates per millisecond:[^hh]

$$
\alpha_m=\frac{0.1(V+40)}{1-e^{-0.1(V+40)}},\quad \beta_m=4e^{-(V+65)/18},\quad \alpha_h=0.07e^{-(V+65)/20},\quad \beta_h=\frac{1}{1+e^{-(V+35)/10}},
$$

$$
\alpha_n=\frac{0.01(V+55)}{1-e^{-0.1(V+55)}},\quad \beta_n=0.125e^{-(V+65)/80},\qquad \frac{dx}{dt}=\alpha_x(1-x)-\beta_x x.
$$

These rates are enough to make an action potential, and an action potential has an ATP price that the engine's own logic invites one to compute. Every sodium ion that enters during a spike must be pumped back out by the Na⁺/K⁺-ATPase, which, as textbook background, moves three sodium ions per ATP hydrolysed. The figure integrates a membrane patch with the repository's gating rates and reversal potentials under a 50 ms current step of 10 µA/cm². Its conductances, capacitance and leak are the classic 1952 values (background values, not repository numbers).

```chart
{"caption": "A Hodgkin–Huxley spike train with nebuchadnezzar's gating rates (ion_channel.rs) and the classic 1952 membrane constants, and its ATP bill: sodium charge that has entered, divided by Faraday's constant and by the pump's three Na⁺ per ATP. The bill climbs in steps, one per spike, about 4 pmol of ATP per cm² of membrane each. Brush the voltage trace around one spike and watch the phase portrait (V against the potassium gate n) light up one loop.",
 "spec": {"version": "spectacular/v0", "data": {"url": "11-hh.csv"},
  "fields": {"phase": {"type": "nominal", "domain": ["before the stimulus", "between spikes", "spike, rising", "spike, falling", "after the stimulus"]},
             "t_ms": {"type": "quantitative", "title": "time (ms)"}, "V_mV": {"type": "quantitative", "title": "membrane potential (mV)"},
             "n": {"type": "quantitative", "title": "K⁺ activation n"}, "ATP_pmol_cm2": {"type": "quantitative", "title": "ATP owed to the pump (pmol/cm²)"},
             "spike_index": {"type": "nominal", "title": "spikes so far"}},
  "layout": {"columns": 2},
  "views": [{"id": "v", "type": "scatter", "title": "Membrane potential", "x": "t_ms", "y": "V_mV", "color": "phase", "span": 2, "height": 260},
            {"id": "pp", "type": "scatter", "title": "Phase portrait", "x": "V_mV", "y": "n", "color": "phase"},
            {"id": "atp", "type": "scatter", "title": "ATP owed", "x": "t_ms", "y": "ATP_pmol_cm2", "color": "spike_index"},
            {"id": "ph", "type": "bars", "title": "Phase", "field": "phase"}]}}
```

The number matters less than the bookkeeping. In clock time, a muscle fibre's electrical activity is a sequence of spikes. In the currency nebuchadnezzar proposed, it is a sequence of debts, each settled by the pump at a price set by the free energy of hydrolysis computed in the previous section. When that free energy falls, the same pump does less work per ATP.

## Ion gradients as batteries

The batteries behind those currents are concentration differences, and the repository's 2026 site carries a table of them. The site also gives a body temperature of 310.15 K and an electrical term of −6,754 J/mol per unit charge, equivalent to a resting potential of −70 mV.[^ions] The Nernst equation, $E = \frac{RT}{zF}\ln\frac{[\mathrm{out}]}{[\mathrm{in}]}$ with $RT/F = 26.7$ mV at that temperature, turns each pair of concentrations into a battery voltage. The voltages in the right-hand column are computed here from the repository's concentrations.

| Ion | Inside (mM) | Outside (mM) | Nernst potential |
|---|---|---|---|
| Na⁺ | 10 | 145 | +71.5 mV |
| K⁺ | 140 | 5 | −89.1 mV |
| Ca²⁺ | 0.0001 | 1.8 | +130.9 mV |
| Mg²⁺ | 0.5 | 0.8 | +6.3 mV |
| Cl⁻ | 10 | 110 | −64.1 mV |

A resting potential of −70 mV sits between the potassium and sodium batteries, closer to potassium because more potassium channels are open at rest. Every one of these gradients is maintained by ATP-driven pumps, so in nebuchadnezzar's picture they are capacitors charged by the cell's fuel, and the membrane potential is a voltage the cell pays to keep.

## Enzymes as resistors, pathways as circuits

Inside the cell the circuit analogy is less literal and more ambitious. The first README treats an enzyme as a variable resistor whose resistance falls as it works faster,

$$
R_{\mathrm{enzyme}} = \frac{1}{k_{\mathrm{cat}}[E]\,f([\mathrm{ATP}])},
$$

and a pathway as resistors in series obeying Ohm's law, $V_{\mathrm{pathway}} = \sum_i I_iR_i$, with the power drawn by the pathway written $P_{\mathrm{ATP}} = V_{\mathrm{pathway}}I_{\mathrm{total}}$.[^ohm] The sixth commit, "oxygen uptake circuit elements", wrote Fick's law of diffusion the same way: oxygen flux as a conductance times a concentration difference, throttled by ATP,

$$
J_{\mathrm{O_2}} = P_{\mathrm{O_2}}\,\Delta C_{\mathrm{O_2}}\,\frac{[\mathrm{ATP}]}{0.5+[\mathrm{ATP}]},\qquad k(T) = k_0\exp\Big[-\frac{E_a}{R}\Big(\frac1T-\frac1{310}\Big)\Big],\quad E_a = 20\ \mathrm{kJ/mol}.
$$

The worked example that carries the idea furthest is glycolysis, the pathway that supplies the second phase of a sprint's energy. The example file builds ten reactions, each with an ATP cost and a rate law.[^glyc]

| Step | ATP | Rate law | Parameters |
|---|---|---|---|
| Hexokinase | invests 1 | Michaelis | $V_{\max}$ 100, $K$ 0.1 |
| Phosphoglucose isomerase | 0 | linear | 50 |
| Phosphofructokinase | invests 1 | cooperative | 80, 0.2, $n = 2.0$ |
| Aldolase | 0 | linear | 60 |
| Triose phosphate isomerase | 0 | linear | 200 |
| Glyceraldehyde-3-phosphate dehydrogenase | 0 | Michaelis | 120, 0.05 |
| Phosphoglycerate kinase | yields 1 | linear | 150 |
| Phosphoglycerate mutase | 0 | linear | 90 |
| Enolase | 0 | linear | 70 |
| Pyruvate kinase | yields 1 | cooperative | 110, 0.3, $n = 1.8$ |

The ledger in the example nets zero: two ATP invested at hexokinase and phosphofructokinase, two returned at phosphoglycerate kinase and pyruvate kinase. Textbook glycolysis nets two ATP per glucose, because the lower half of the pathway runs twice, once for each triose that aldolase produces; the example models a single triose branch. It also stops at pyruvate. The step that matters most to a sprinter is the reduction of pyruvate to lactate by lactate dehydrogenase. It regenerates the oxidised form of nicotinamide adenine dinucleotide (NAD), NAD⁺, that glyceraldehyde-3-phosphate dehydrogenase consumes, and it is not among the example's reactions. It returns later in this chapter in a different form.

```chart
{"caption": "Glycolysis as nebuchadnezzar's example circuit builds it: ten enzymes, eleven edges (aldolase splits one sugar into two trioses). Click a rate law to see which steps carry it; click 'invests 1 ATP' or 'yields 1 ATP' to see the ledger that nets to zero per triose branch.",
 "spec": {"version": "spectacular/v0", "data": {"url": "11-glycolysis-steps.csv"},
  "fields": {"rate_law": {"type": "nominal", "palette": {"Michaelis": "#457b9d", "linear": "#a8dadc", "cooperative": "#e63946"}},
             "atp": {"type": "nominal", "domain": ["invests 1 ATP", "no ATP", "yields 1 ATP"], "palette": ["#e76f51", "#cccccc", "#2a9d8f"]},
             "enzyme": {"type": "nominal"}},
  "layout": {"columns": 3},
  "views": [{"id": "path", "type": "layers", "title": "Glucose to pyruvate", "source": "source", "target": "target", "span": 3, "height": 300},
            {"id": "law", "type": "bars", "title": "Rate law", "field": "rate_law"},
            {"id": "atp", "type": "bars", "title": "ATP ledger", "field": "atp"},
            {"id": "enz", "type": "bars", "title": "Enzyme", "field": "enzyme"}]}}
```

How do the four enzymes that carry an explicit constant respond to ATP? The next figure evaluates their laws over three decades of ATP concentration. It reads the example's second parameter as the ATP constant and applies the Michaelis and Hill dependences of the kinetics module, which is an interpretation of the example, labelled as such.

```chart
{"caption": "Rate against ATP for the four steps of the example that carry a constant, evaluated by the Michaelis and Hill dependences of atp_kinetics.rs (the example's second parameter read as the ATP constant). The cooperative kinases are the switches: phosphofructokinase (n = 2) goes from a tenth to nine tenths of its maximum across a single decade of ATP. Brush the low-ATP end of the left panel to see which enzymes are already throttled there.",
 "spec": {"version": "spectacular/v0", "data": {"url": "11-glycolysis-rates.csv"},
  "fields": {"enzyme": {"type": "nominal"}, "rate_law": {"type": "nominal"},
             "log10_ATP_mM": {"type": "quantitative", "title": "log₁₀ [ATP] (mM)"},
             "fraction_of_vmax": {"type": "quantitative", "title": "fraction of Vmax"},
             "rate": {"type": "quantitative", "title": "rate (example units)"}},
  "layout": {"columns": 2},
  "views": [{"id": "frac", "type": "scatter", "title": "Fraction of maximal rate", "x": "log10_ATP_mM", "y": "fraction_of_vmax", "color": "enzyme"},
            {"id": "rate", "type": "scatter", "title": "Absolute rate", "x": "log10_ATP_mM", "y": "rate", "color": "enzyme"},
            {"id": "enz", "type": "bars", "title": "Enzyme", "field": "enzyme"},
            {"id": "law", "type": "bars", "title": "Rate law", "field": "rate_law"}]}}
```

The engine's ambition in 2025 went further than glycolysis. Biological Maxwell demons, quantum membrane transport, oscillatory hierarchies and a domain-specific language all arrived within its first week. The August 2025 manuscript describes seven subsystems in 1,485 lines.[^seven] What it did not have was data. Every rate constant in the glycolysis example is a round number chosen to make the circuit run. The engine has no way to say which of its outputs rest on measurement and which on choice. That absence is what the repository's last phase was built to fix.

## One axiom, 2026

In April 2026 the README was rewritten around a single postulate, which the repository calls the Bounded Phase Space Law. It reads: "All persistent dynamical systems occupy bounded regions of phase space with finite Liouville measure, and these bounded regions admit hierarchical partitioning into distinguishable subregions."[^bpsl] From it the corpus under `crown-prince/` derives partition coordinates with capacity $C(n) = 2n^2$, an "S-entropy" space, and an engine that stores no drug data at all, which the papers call the empty dictionary. Six papers apply the axiom to pharmacology and metabolism, with validation suites committed beside them; the README counts 267 tests, of which 264 pass.

Two of those papers bear on the running body. The pharmacokinetics paper rederives the classical toolkit of drug disposition, including the observation that clearance of a flow-limited drug follows the blood flow to the organ that clears it. It also tabulates how hepatic and renal flow change between rest and maximal exercise. That table is the subject of the next chapter. The metabolism paper models the body as a closed, non-grounded circuit with a five-level cascade of time scales. The cascade runs from glucose transport (about 0.01 h) through glycolysis (0.1 h), the citric acid cycle (1 h) and oxidative phosphorylation (10 h, about 23 % free-energy efficiency) to gene expression (100 h). The paper defines a hierarchical depth that counts how many of those levels still carry more than a tenth of their baseline flux.[^pme] Its disease table assigns a depth of 1.0 to health, 0.6 to type 2 diabetes and to neurodegeneration, and 0.4 to the metabolic syndrome and to Warburg-type cancer.

## The circuit knowledge graph

The last phase of nebuchadnezzar lives on a branch, `circuit-kg`, created on 10 November 2026. Its README calls it "an experimental kernel that turns Reactome's purely cytosolic reactions into a circuit knowledge graph". Its first sentence about outputs sets the tone for everything after: "Each answer is a verdict."[^ckgreadme] The kernel extracts from the complete human Reactome every reaction whose participants and modifiers all sit in the cytosol, 2,914 of them. It joins them to measured thermodynamics, measured kinetics, protein abundances, AlphaFold structures and thirteen further resources.

The circuit is no longer an analogy. A circuit knowledge graph is a graph $G = (V, E, w)$ whose vertices are species $S$, junctions $R$ (the reactions) and a single medium vertex $M$.[^def] A species carries a chemical potential, $\mu_s = \mu_s^\circ + RT\ln c_s$; a junction carries an affinity $A_r = -\sum_s\nu_{sr}\mu_s$ and a flux $J_r$. The edges carry the differential equations. Each junction obeys mass action written in flux–force form, and each species obeys Kirchhoff's current law, which for chemistry is mass balance:

$$
J_r = k_r\prod_{s:\,\nu_{sr}<0}c_s^{|\nu_{sr}|}\Big(1-e^{-A_r/RT}\Big),\qquad \frac{c_s}{RT}\frac{d\mu_s}{dt} = \sum_r\nu_{sr}J_r.
$$

The second equation says that a node's potential rises when more current flows in than out, at a rate set by the node's capacitance $c_s/RT$. Near equilibrium the first becomes linear, $J_r = G_rA_r$: a reaction is a conductance, the affinity is the voltage across it.

The medium is ground. Fourteen small molecules are declared ambient and folded into $M$. They are water, the proton, orthophosphate, pyrophosphate, carbon dioxide, oxygen, coenzyme A, ATP, ADP and AMP, and the oxidised and reduced forms of NAD and of nicotinamide adenine dinucleotide phosphate (NADP). Those forms are NAD⁺, reduced NAD (NADH), NADP⁺ and reduced NADP (NADPH).[^ground] The paper is explicit that this is "a declaration, not a finding". In the language of the 2025 engine, the change is profound. ATP is no longer the clock; it is the battery whose voltage the cytosol holds fixed, the reference every other potential is measured against.

```aside The kernel's exact model
**Graph.** $V = S\cup R\cup\{M\}$. Edges: stoichiometric $\{s,r\}$ with weight $|\nu_{sr}|$; modifier (catalyst, stimulator, inhibitor) with $\nu_{sr} = 0$, carrying no current; junction–medium of weight $1+\sum_{a\in A_r}|\nu_{ar}|$; species–medium of unit weight, so every item is connected to ground.

**Blocked junctions.** With the medium held fixed, junction $r$ carries zero flux in every steady state if and only if $e_r^\top v = 0$ for every $v\in\ker N$, where $N$ is the stoichiometric matrix over internal species. Computed by singular value decomposition, with the rank cut required to fall inside a spectral gap: a size-scaled default once "invented null vectors", and a regression test now forbids it.

**Verdicts.** Seven labels: answered, certified-empty, absent, underdetermined, undecidable, refused, subfloor. (V1) a non-answer carries no payload; (V2) a non-answer names its blocker.

**Provenance.** Bases ordered stated < supplied < derived < estimated, composed by maximum, with absent absorbing: a derived value can never be reported as measured.

**Medium.** Legendre transform of each compound over pH 6.8–7.6, ionic strength 0.1–0.25 M and pMg 2.8–3.5 (45 conditions), concentrations 1 µM–10 mM, crowding $a\in[0.7,1]$ with $\mu = \mu^\circ+RT\ln(c/a)$.
```

Before any parameter is supplied, the graph already says a great deal. After the ambient species are folded away it has 5,330 internal species and 2,914 junctions. Its stoichiometric matrix has rank 2,667, so the node laws carry 2,663 conservation laws and 247 independent steady flux modes. With only the medium open, 2,364 of the 2,914 junctions are blocked: they carry zero flux in every steady state, whatever the rate constants.[^structure] Opening the 4,002 boundary species, those only produced or only consumed, leaves 95 blocked. The difference is a structural statement about the curated corpus. Most cytosolic reactions are fragments of pathways whose other steps lie outside the cytosol, and they can carry flux only if something outside supplies or removes their ends. No node value is solved, and the paper calls that "the expected result for a kernel that refuses to supply parameters".

## Answers that name what is missing

The kernel's central design decision is that every computation returns a verdict with one of seven labels, and that two invariants are enforced at construction so that a violating verdict cannot exist. If the label is anything other than *answered*, the payload is empty. If it is anything other than *answered* or *certified-empty*, the verdict must name its blocker.[^verdicts] The first invariant stops a missing value from travelling downstream disguised as a number. The second makes every non-answer actionable, because the blocker says what is missing and an attached remedy says what would supply it.

The labels refine the "unknown" of Kleene's three-valued logic by cause. *Absent* means a datum is missing and asks for a new measurement. *Undecidable* means the data exist but cannot resolve the answer within tolerance and asks for a more precise one. *Refused* means the question lies outside what the source can state at all. A further letter says why an empty answer is empty: witnessed absent, not recorded, a name the source never uses, or undecided. The distinction is practical. "No measurement of this reaction" can only be closed by an experiment. A missing identifier in the Kyoto Encyclopedia of Genes and Genomes (KEGG), "participant without a KEGG identifier", can be closed by a cross-reference.

The thermodynamic layer shows how much of the cytosol these labels cover. The Thermodynamics of Enzyme-Catalyzed Reactions Database (TECRDB), the curated database of measured equilibrium constants, matches 75 kernel reactions directly. Of the rest, 2,244 are refused because a participant is a protein, which TECRDB by construction does not describe. Another 595 are absent: 398 for want of any measurement and 197 because a participant has no KEGG identifier.[^coverage] Hess's law, combining measured reactions linearly, recovers 30 of the unmeasured ones. A decomposition of protein phosphorylations into an inert carrier and a changed side chain, the "carrier and slot", gives values for 96 of the refused. In all, 201 reactions acquire a chemical-reference free energy, and those 201 are the only ones whose direction can even be asked about.

```chart
{"caption": "Every one of the 2,914 purely cytosolic human reactions, followed through the kernel's thermodynamic stages (counts from circuit_kg's results section). Each row is one reaction on one edge. Click a node to follow its reactions; click 'stage 5' in the bars to see where the 201 reactions with a chemical free energy end up, and how few of them get a direction.",
 "spec": {"version": "spectacular/v0", "data": {"url": "11-coverage.csv"},
  "fields": {"stage": {"type": "nominal", "domain": ["stage 1", "stage 2", "stage 3", "stage 4", "stage 5"]}},
  "layout": {"columns": 3},
  "views": [{"id": "flow", "type": "layers", "title": "Thermodynamic verdicts, stage by stage", "source": "source", "target": "target", "span": 3, "height": 460},
            {"id": "stage", "type": "bars", "title": "Stage", "field": "stage"},
            {"id": "tgt", "type": "bars", "title": "Verdict reached", "field": "target", "span": 2}]}}
```

## The medium cannot decide

Whether a reaction runs forward or backward in a living cell depends on its standard free energy and on the conditions: pH, ionic strength, free magnesium, and the concentrations of everything taking part. The kernel separates the two. It computes each compound's transformed free energy by a Legendre transform over its protonation and magnesium-bound microspecies, after Alberty and as implemented in eQuilibrator,[^legendre]

$$
t_i=-RT\ln\sum_j\exp\Big(-\frac{\Delta\Delta G_{ij}+\tau_{ij}}{RT}\Big),
$$

$$
\tau_{ij}=n^{\mathrm H}_{ij}RT\ln10\,\mathrm{pH}+n^{\mathrm{Mg}}_{ij}\big(RT\ln10\,\mathrm{pMg}-\Delta_fG_{\mathrm{Mg}}\big)-\alpha(T)\frac{\sqrt I}{1+1.6\sqrt I}\big(z_{ij}^2-n^{\mathrm H}_{ij}-4n^{\mathrm{Mg}}_{ij}\big),
$$

and checks it row by row against eQuilibrator's own. Across 3,276 measured rows the largest difference is $6.8\times10^{-13}$ kJ/mol. Shifting the pH by 0.1 or dropping the Debye–Hückel term makes almost every row fail, so the comparison can fail.[^m1] Then, for each reaction, it sweeps the transformed free energy over the cytosolic window of pH, ionic strength and magnesium and the reaction quotient over concentrations from 1 µM to 10 mM. The verdict is *forward* if even the least favourable corner of that box gives $\Delta G < 0$, *reverse* if even the most favourable gives $\Delta G > 0$, and *undecidable* otherwise, with a blocker. The blocker is *concentration* when the sign of the free energy with every participant at 1 mM is fixed across the medium window, so that only concentrations leave the question open. It is *medium* when the medium window alone admits both signs.

The kernel's builders wrote down in advance what they expected: more than three reactions would get a direction, and for most of the rest the blocker would be concentration, not the medium. The first half failed. Of the 201 reactions with a chemical value, two are answered forward, both pyrophosphate hydrolysis by the two cytosolic pyrophosphatases, and they clear zero by only 0.28 kJ/mol.[^m2] The second half held: of the 199 undecided reactions, 156, or 78 %, have a fixed sign at 1 mM across the whole medium window, so what remains to be measured is the concentrations. When crowding is added to the medium, the margin of 0.28 kJ/mol is smaller than the 0.92 kJ/mol shift that crowding to 70 % accessible volume produces. No reaction in the kernel then has a decided direction at all.

## Uphill at one millimolar

The kernel then turned the question around. If the sign at 1 mM is fixed for 156 reactions, does it agree with the direction biochemists have curated? Rhea, the expert-curated reaction database, maps to 460 kernel reactions. For the 62 whose sign is fixed across the medium window, the 1 mM sign agrees with the curated direction in 45, or 72.6 %, below the 80 % the kernel had predicted.[^r1] The paper's account of the 17 disagreements is the sentence in this repository that touches a sprint most directly:

```pull
They include triose-phosphate isomerase, glyceraldehyde-3-phosphate dehydrogenase, lactate oxidation by lactate dehydrogenase, ethanol oxidation, creatine kinase forming phosphocreatine and the thiolase condensation of two acetyl-CoA. All of them run uphill at 1 mM and proceed in the cell because product is drawn away. The 1 mM sign is not a direction; the concentration ratio is.
```

Creatine kinase and lactate dehydrogenase are the two enzymes of the first seconds of a sprint. Creatine kinase moves phosphate between phosphocreatine and ADP, in one direction to rebuild phosphocreatine at rest and in the other to defend ATP during effort. Lactate dehydrogenase converts pyruvate to lactate in a muscle that is producing pyruvate faster than its mitochondria take it up, and lactate back to pyruvate in tissues that burn it. The kernel's finding is that a table of standard free energies cannot say which way either runs. Both are reactions whose direction is set by the concentrations of their participants, which is to say by the physiological state. The measurements that decide them are exactly those a sprinter's blood and muscle would have to supply. Two of the other disagreements, triose-phosphate isomerase and glyceraldehyde-3-phosphate dehydrogenase, are steps of the glycolysis circuit the repository drew in its first week.

The redox ladder that the kernel derives from Hess's law makes the lactate case quantitative. It places the pyruvate/lactate couple 138.7 mV above the NADP⁺/NADPH reference and the NAD⁺/NADH couple 1.6 mV above it.[^redox] Two electrons cross the difference, so the oxidation of lactate by NAD⁺ has a standard free energy of $2F\times137.1$ mV, or $+26.5$ kJ/mol. The reaction has two participants on each side, so its value with all four at 1 mM is the same: uphill, as the paper says. The free energy in the cell is

$$
\Delta G = +26.5\ \mathrm{kJ/mol} + RT\ln\frac{[\mathrm{pyruvate}]\,[\mathrm{NADH}]}{[\mathrm{lactate}]\,[\mathrm{NAD^+}]},
$$

and the figure below sweeps both concentration ratios over the range the kernel's window allows.

```chart
{"caption": "Which way lactate dehydrogenase runs, computed from the kernel's own couple potentials (pyruvate/lactate +138.7 mV, NAD⁺/NADH +1.6 mV) over every ratio the 1 µM–10 mM window allows. Both colours fill large parts of the square: the window admits both directions, so the verdict is undecidable with the blocker 'concentration'. Brush the free-energy histogram around zero to see the boundary, a straight line where the two ratios trade off one decade for one decade.",
 "spec": {"version": "spectacular/v0", "data": {"url": "11-ldh.csv"},
  "fields": {"runs": {"type": "nominal", "palette": {"lactate -> pyruvate (oxidation)": "#2a9d8f", "pyruvate -> lactate": "#e63946"}},
             "log10_lactate_over_pyruvate": {"type": "quantitative", "title": "log₁₀ [lactate]/[pyruvate]"},
             "log10_NAD_over_NADH": {"type": "quantitative", "title": "log₁₀ [NAD⁺]/[NADH]"},
             "dG_oxidation_kJ": {"type": "quantitative", "title": "ΔG of lactate oxidation (kJ/mol)"}},
  "layout": {"columns": 2},
  "views": [{"id": "grid", "type": "scatter", "title": "Direction over the concentration window", "x": "log10_lactate_over_pyruvate", "y": "log10_NAD_over_NADH", "color": "runs", "pointSize": 4, "height": 380},
            {"id": "dg", "type": "histogram", "title": "Free energy", "field": "dG_oxidation_kJ", "bins": 60},
            {"id": "runs", "type": "bars", "title": "Direction", "field": "runs"}]}}
```

The diagonal boundary is the content of the paper's sentence. A cell in which lactate is high relative to pyruvate and NAD⁺ is high relative to NADH oxidises lactate; a cell in which the ratios are reversed reduces pyruvate. As textbook background, a muscle in a maximal sprint moves toward the second corner, accumulating lactate, and tissues that clear lactate afterwards sit in the first. The kernel does not know which corner any particular cell occupies, and it says so with a typed verdict instead of a guess. "Measured concentration windows would decide exactly these reactions," the results section concludes.

## Enzymes are not dilute

The kinetic layer reached a conclusion of the same shape. Textbook kinetics treats an enzyme as if each substrate met it alone, in dilute solution. The kernel tested that assumption with the language of chromatography. A metabolite that alternates between free diffusion and stays bound to proteins moves, on long scales, at its free velocity divided by $1+k$, where the retention factor is[^chrom]

$$
k_S=\sum_E\frac{[E]_{\mathrm{free}}}{K_d(E,S)}\ \ge\ \sum_E\frac{[E]_{\mathrm{free}}}{K_m(E,S)},
$$

and binding raises the metabolite's capacitance in the circuit from $c/RT$ to $(1+k)c/RT$. From 5,682 Michaelis constants in the System for the Analysis of Biochemical Pathways – Reaction Kinetics database (SABIO-RK) and protein abundances from PaxDb, the median metabolite's retention at total enzyme is only 0.001 to 0.003. Metabolites are almost entirely free. Enzymes are a different matter. An enzyme's site is shared by all its substrates, so the readout for one departs from its dilute limit by the factor $1/(1+\sum_S c_S/K_S)$, which reaches 10 % at $c^\ast = 0.1/\sum_SK_S^{-1}$. Over 223 enzymes the median $c^\ast$ is 2.4 µM. Of them, 76 depart below 1 µM, none stays dilute across the window, and 221 depart by more than 10 % at 1 mM.[^dilute] "In chromatographic terms the cytosolic column is overloaded." As textbook background, lactate in a muscle at maximal effort reaches concentrations of several millimolar. At 1 mM, by the kernel's count, all but two of the 223 enzymes it could assess have already left the regime that a Michaelis–Menten description assumes. Enzyme–substrate states, the paper concludes, "must stay explicit with conserved enzyme totals".

## Ladders and control

One more piece of the kernel connects it to the next chapter. A chain of reactions in series, from a reservoir through rungs $r_1,\dots,r_n$ to the medium, behaves near equilibrium like resistors in series. The kernel defines the power of rung $k$ as the fraction of the remaining drop that it closes,

$$
\pi_k=\frac{R_k}{R_k+R_{k+1}+\cdots+R_n+R_M},
$$

and proves that the powers compose by a product and that each rung's share of the total resistance is exactly its flux control coefficient from metabolic control analysis:[^ladder]

$$
1-\prod_k(1-\pi_k) = 1-\frac{R_M}{R_{\mathrm{tot}}},\qquad \frac{R_k}{R_{\mathrm{tot}}} = \frac{\partial\ln J}{\partial\ln G_k}.
$$

The identity says that the question "which step limits the flux" has a circuit answer: the step with the largest share of resistance. The graph contains 17 maximal unbranched chains, the longest with ten rungs (retroviral reverse transcription). For every one of them the rung powers are absent, with the blocker "rung power needs junction conductances". The same product law, $1-(1-\kappa_1)(1-\kappa_2)$, is the composition rule of the residual algebra built in mekaneck in August 2026, which the next chapter describes.

## Twenty-three claims, written first

The most unusual feature of `circuit_kg` is procedural. Its predictions were committed to the repository before the code that tested them was run, each with a statement of what would count against it, and the outcomes were recorded in a separate file.[^prereg] The first predictions file says so in its opening lines: "This file is committed before the code that tests it is run; results go in `results/`, never back into this file." The ideas being tested came from elsewhere in the programme, from chromatography and ideal-gas papers in another repository and from a monograph on cytochrome P450.

Of 23 claims, fourteen held, eight failed and one could not be tested.

```chart
{"caption": "The 23 pre-registered claims of circuit_kg and how each came out (results.tex). Click a cell of the matrix to isolate a family's outcomes; click 'fails' to see the eight failures together. The folding claims (F2, F3) tested a coupled-oscillator account of protein folding and lost to the simplest baselines.",
 "spec": {"version": "spectacular/v0", "data": {"url": "11-claims.csv"}, "key": "id",
  "fields": {"outcome": {"type": "nominal", "domain": ["holds", "holds (weak)", "fails", "untestable"], "palette": ["#2a9d8f", "#8ab17d", "#e63946", "#adb5bd"]},
             "family": {"type": "nominal", "domain": ["medium", "kinetics", "folding", "extensions", "databases"]}},
  "layout": {"columns": 2},
  "views": [{"id": "m", "type": "matrix", "title": "Family × outcome", "x": "outcome", "y": "family"},
            {"id": "o", "type": "bars", "title": "Outcome", "field": "outcome"},
            {"id": "c", "type": "bars", "title": "Claim", "field": "id", "span": 2}]}}
```

The failures are as informative as the successes. Crowding changed both decided directions (M3a), and the dilute-solution bound exceeded its limit for a 1,873 Da compound at the top of the concentration window (M3b). A coupled-oscillator account of protein folding, in which residues are phase oscillators and secondary-structure elements emerge as phase-locked groups, failed every test it was given. The number of large coupling eigenvalues did not count secondary-structure elements (F2). Phase-locked groups scored an adjusted Rand index of 0.067 against 0.486 for equal contiguous blocks (F3), even when the coupling was built from the real AlphaFold structure.[^folding] The idea of the cell as coupled oscillators, which recurs through the rest of this part of the book, met its hardest test here and did not pass it.

The successes are checks of the data the kernel stands on. AlphaFold contact sets agree with crystal structures at a median Jaccard index of 0.90, against 0.14 when one numbering is shifted by three residues (A1). Phosphorylation sites are more exposed than residues of the same type (one-sided Mann–Whitney $p = 0.0049$). Catalytic residues are contact hubs ($p = 2.7\times10^{-18}$). The couple potentials derived from Hess's law reproduce the textbook within their uncertainties.

```chart
{"caption": "The redox ladder derived from Hess's law at pH 7, I = 0.25 M, 298.15 K, relative to NADP⁺/NADPH, against approximate textbook differences (results.tex, Table 'redox'). Bars are ± one standard deviation. Brush near 140 mV to isolate the pyruvate/lactate couple that sets the direction of lactate dehydrogenase.",
 "spec": {"version": "spectacular/v0", "data": {"url": "11-redox.csv"},
  "fields": {"couple": {"type": "nominal", "domain": ["NADP+/NADPH (reference)", "NAD+/NADH", "lipoamide", "thioredoxin", "GSSG/GSH", "pyruvate/lactate", "oxaloacetate/malate"]},
             "source": {"type": "nominal", "palette": ["#457b9d", "#f4a261"]},
             "low_mV": {"type": "quantitative", "title": "mV"}, "high_mV": {"type": "quantitative", "title": "mV"}},
  "layout": {"columns": 2},
  "views": [{"id": "lad", "type": "interval", "title": "Couple potential relative to NADP⁺/NADPH", "low": "low_mV", "high": "high_mV", "label": "couple", "color": "source", "span": 2, "height": 300},
            {"id": "src", "type": "bars", "title": "Source", "field": "source"},
            {"id": "cpl", "type": "bars", "title": "Couple", "field": "couple"}]}}
```

## What changed

Read end to end, nebuchadnezzar records a reversal of attitude toward its own outputs. The June 2025 engine could produce a number for anything, because every constant it needed was supplied by the person writing the example. The November 2026 kernel produces numbers for very little, because it supplies nothing. Of 2,914 reactions it gives a direction to two, and with crowding to none; every other reaction gets a label saying what is missing. The paper that accompanies it states the reason in its title: "typed verdicts in place of inference".[^title] A journal version is written as an extension of a metadata standard built on the Data Catalog Vocabulary application profile (DCAT-AP): DCAT-AP Providing additional Links to Use-case Specific context (DCAT-AP-PLUS). It uses a LinkML schema, Shapes Constraint Language (SHACL) shapes and provenance ontology (PROV-O) provenance, reproduces the kernel's counts exactly and reports that 78 % of open directions are blocked by missing metabolite concentrations.[^journal] Its packaged successor, `dcat-ap-plus-homo-sapien`, lives in a separate repository on the University of Greifswald's forge.

For the question this book is about, the result is sobering and useful. The engine began by proposing to measure the cell's progress in ATP rather than seconds, which is how a sprint is paid for. It ended by showing that the reactions that pay for a sprint's first seconds, the creatine kinase shuttle and lactate formation, are precisely those whose direction cannot be read from any table of thermodynamics. Only measured concentrations decide them. The tests the sprinter had, of blood and breath and heart, stop short of those concentrations inside a working fibre. The next chapter follows the programme's other route below the skin, through what happens to a substance once it is in a running body, and through the rhythms that the body keeps while it runs.

```repo
nebuchadnezzar
```

[^history]: Commit history of [nebuchadnezzar](https://github.com/fullscreen-triangle/nebuchadnezzar): first commit `cf0525e` ("initial", 2025-06-18), latest on branch `circuit-kg` `ffd396b` (2026-11-23). Phases: the Rust engine, June 2025; manuscripts, August 2025; a Reactome demo and drug-dynamics prototypes, September–October 2025; the `crown-prince` papers and site, April–May 2026; `circuit_kg`, November 2026.
[^nosprint]: Nine versions of README.md between 2025-06-18 and 2026-04-16 (`git log -p -- README.md`), and `git log -S sprint --all`, contain none of the words "sprint", "athlete", "Bolt" or "lactate".
[^readme1]: First README, commit [`cf0525e`](https://github.com/fullscreen-triangle/nebuchadnezzar/blob/cf0525e/README.md), lines 5, 71–99.
[^chain]: [docs/fundamentals/nebuchadnezzar.tex](https://github.com/fullscreen-triangle/nebuchadnezzar/blob/HEAD/docs/fundamentals/nebuchadnezzar.tex), lines 193–201; the manuscript is titled *Nebuchadnezzar: A Comprehensive Framework for ATP-Constrained Intracellular Dynamics Simulation*.
[^pool]: [src/atp_system/atp_pool.rs](https://github.com/fullscreen-triangle/nebuchadnezzar/blob/HEAD/src/atp_system/atp_pool.rs#L43-L71), lines 43–71 (`new_physiological`, `energy_charge`).
[^bands]: [src/atp_system/energy_charge.rs](https://github.com/fullscreen-triangle/nebuchadnezzar/blob/HEAD/src/atp_system/energy_charge.rs#L94-L115), lines 94–115.
[^dg]: The free energy of hydrolysis is computed in the same file, [lines 50–82](https://github.com/fullscreen-triangle/nebuchadnezzar/blob/HEAD/src/atp_system/energy_charge.rs#L50-L82).
[^solver]: [src/atp_system/differential_solver.rs](https://github.com/fullscreen-triangle/nebuchadnezzar/blob/HEAD/src/atp_system/differential_solver.rs#L178-L205), lines 178–205 (derivatives), 36–38 (step limits: at most 0.1, at least $10^{-6}$, tolerance $10^{-5}$), 166–175 (ATP step per clock interval). The figure's script is `stories/sprint/scripts/11-cell.py`.
[^feedback]: [src/systems_biology/atp_kinetics.rs](https://github.com/fullscreen-triangle/nebuchadnezzar/blob/HEAD/src/systems_biology/atp_kinetics.rs#L175-L184), lines 175–184.
[^laws]: atp_kinetics.rs, lines 206–235; manuscript docs/fundamentals/nebuchadnezzar.tex, lines 171–191.
[^readmemem]: First README, commit `cf0525e`, lines 112–127.
[^channels]: [src/circuits/ion_channel.rs](https://github.com/fullscreen-triangle/nebuchadnezzar/blob/HEAD/src/circuits/ion_channel.rs), lines 108–175 and 370–376 (parameters), 200–210 (ATP factor), 257–264 (gating costs). Commit `a8b6e61`, "ion channels", 2025-06-18.
[^hh]: ion_channel.rs, lines 277–299. The 1952 constants used for the figure (maximal conductances 120 and 36 mS/cm², leak 0.3 mS/cm² at −54.4 mV, capacitance 1 µF/cm²) and the pump's stoichiometry are textbook values, not repository numbers.
[^ions]: [crown-prince/data/maxwell-demon.json](https://github.com/fullscreen-triangle/nebuchadnezzar/blob/HEAD/crown-prince/data/maxwell-demon.json), `physical_parameters`. The Nernst potentials are computed for this chapter.
[^ohm]: First README, commit `cf0525e`, lines 114–127; oxygen uptake in commit [`6cb684c`](https://github.com/fullscreen-triangle/nebuchadnezzar/commit/6cb684c) ("oxygen uptake circuit elements"), `src/solvers/advanced_solvers.rs`.
[^glyc]: [examples/glycolysis_circuit.rs](https://github.com/fullscreen-triangle/nebuchadnezzar/blob/HEAD/examples/glycolysis_circuit.rs#L81-L185), lines 81–185; the parameter tuple is read as (Vmax, K, n) in src/circuits/hierarchical_framework.rs, lines 823–826.
[^seven]: docs/fundamentals/nebuchadnezzar.tex (1,485 lines, 2025-08-13): ATP-constrained solver, biological Maxwell demons, quantum membrane transport, oscillatory hierarchy, virtual circulation, temporal precision, atmospheric processing.
[^bpsl]: [README.md](https://github.com/fullscreen-triangle/nebuchadnezzar/blob/HEAD/README.md), lines 30–32 (rewrite of 2026-04-16).
[^pme]: [crown-prince/publication/partitioned-metabolism-engine/partitioned-metabolism-engine.tex](https://github.com/fullscreen-triangle/nebuchadnezzar/blob/HEAD/crown-prince/publication/partitioned-metabolism-engine/partitioned-metabolism-engine.tex) (1,854 lines, 2026-05-07); the same content is chapter 8 of mekaneck's monograph.
[^ckgreadme]: [circuit_kg/README.md](https://github.com/fullscreen-triangle/nebuchadnezzar/blob/circuit-kg/circuit_kg/README.md), lines 1–7, branch `circuit-kg`.
[^def]: [circuit_kg/paper/sections/model.tex](https://github.com/fullscreen-triangle/nebuchadnezzar/blob/circuit-kg/circuit_kg/paper/sections/model.tex#L8-L35), lines 8–35.
[^ground]: model.tex, lines 74–84.
[^structure]: [circuit_kg/paper/sections/results.tex](https://github.com/fullscreen-triangle/nebuchadnezzar/blob/circuit-kg/circuit_kg/paper/sections/results.tex#L8-L21), lines 8–21; the blocked-junction proposition and the spectral-gap rule are model.tex, lines 92–106.
[^verdicts]: model.tex, lines 111–135 (verdicts), 148–158 (provenance), 160–170 (gate letters).
[^coverage]: results.tex, lines 45–86.
[^legendre]: [circuit_kg/paper/sections/construction.tex](https://github.com/fullscreen-triangle/nebuchadnezzar/blob/circuit-kg/circuit_kg/paper/sections/construction.tex#L128-L163), lines 128–163 (transform, window, direction verdict).
[^m1]: results.tex, lines 108–122.
[^m2]: results.tex, lines 133–146.
[^r1]: results.tex, lines 314–321; also the journal manuscript, circuit_kg/paper/journal/manuscript.tex, line 624.
[^redox]: results.tex, lines 270–297. The lactate free energy and the figure are computed for this chapter from the table's two potentials ($F = 96.485$ kJ mol⁻¹ V⁻¹, $RT$ at 298.15 K).
[^chrom]: construction.tex, lines 221–238; results.tex, lines 152–171.
[^dilute]: results.tex, lines 163–171. Per-enzyme values are in the kernel's output of `python -m circuit_kg kinetics`, which is regenerated locally and not committed; this chapter uses only the counts the paper reports.
[^ladder]: model.tex, lines 265–284; the 17 chains are results.tex, lines 40–43.
[^prereg]: [circuit_kg/predictions/PREDICTIONS.md](https://github.com/fullscreen-triangle/nebuchadnezzar/blob/circuit-kg/circuit_kg/predictions/PREDICTIONS.md), committed in `de6f210`, `d77d09c` and `cddf153` (10–11 November 2026) ahead of the analyses; outcomes in predictions/OUTCOMES.md; summary table results.tex, lines 376–416.
[^folding]: results.tex, lines 202–233.
[^title]: circuit_kg/paper/circuit_kg.tex: *Circuit knowledge graphs: reactions as element laws, typed verdicts in place of inference, and a pre-registered audit of human cytosolic biochemistry*.
[^journal]: circuit_kg/paper/journal/manuscript.tex (2026-11-23), *Typed results instead of inference: a DCAT-AP-PLUS extension for thermodynamically grounded reaction networks of the human cytosol*; counts in circuit_kg/paper/journal/data/numbers.tex (11,557 verdicts, 246,834 triples).

+++
title = "The sympathy of clocks"
dek = "The programme's first tool was a general solver for biological rhythms. Its first account of Berlin put the human limit at 9.18 seconds, twice in one day, by two different arguments."
part = "equations"
repos = ["huygens"]
assets = [{ name = "01-huygens-portrait.jpeg", repo = "huygens", path = "assets/img/Christiaan_Huygens-painting.jpeg" }]
+++

In 1665 Christiaan Huygens noticed that two of the pendulum clocks he had built, hanging from a common beam, had fallen into step. Whatever their starting positions, their pendulums came to swing in opposition and stayed that way. He described it as a kind of sympathy between the clocks. The explanation, that tiny vibrations passing through the shared support push each clock toward the other's rhythm, was formalised much later. Today it is the founding example of a whole branch of mathematics: the synchronisation of coupled oscillators.

A repository named after Huygens is where the sprint programme began. Its README carries his portrait. Its subject is rhythms, and the body is full of them: the heartbeat, the breath, the firing of motor neurons, the cycle of each stride, the slower tides of glycolysis and sleep. The bet the repository makes is that a body performing at its limit is a body whose rhythms are all in sympathy, and that the limit itself is the moment the sympathy breaks.

```image
{"src": "01-huygens-portrait.jpeg", "alt": "Painted portrait of Christiaan Huygens in a long dark wig and a lace collar.", "caption": "Christiaan Huygens, the logo of the repository that bears his name. The painting is the README's only image."}
```

This chapter follows *huygens* from its general theory to its two derivations of the Berlin race, both written on 26 September 2025, both arriving at 9.18 seconds. One reaches that number by asking how fast muscle can make energy; the other by asking how long the body's oscillators can stay locked together. The second argument is the one the programme carried forward. The number did not survive the next four months, but the vocabulary did: phase coherence, critical coupling, the decay of synchrony under load. They are the language of the next two chapters.

## A solver for every rhythm

The repository was written in nine days, from 25 September to 3 October 2025, in 21 commits.[^repo] It holds 233 files. They comprise a Rust core of type definitions, a Python analysis package, about 22,000 lines of demonstration scripts and 87 LaTeX manuscripts. Its ambitions changed in that short time, and the README records the change. The first README was empty. Two days later it was titled "Technological-Biological Meta-Oscillatory Coupling Framework" and opened with a claim of "quantitative coupling between human biological rhythms and technological oscillatory infrastructure". By 3 October it was "Universal Oscillatory Framework: A Solver for Multi-Domain Problem Expression", a framework "that demonstrates how any problem across any domain can be expressed and solved through multi-scale oscillatory dynamics".

No version of the README mentions sprinting, Bolt or the 100 metres. The sprint aim lives in the manuscripts. That pattern, in which the front page describes the general method while the specific question sits in the documents underneath, recurs throughout the programme. It is one reason the repositories have to be read in full to see what they were for.

The general method is set out in a manuscript titled "A Unified Mathematical Framework for Biological Oscillatory Systems Analysis: The Huygens Solver".[^solver] It assembles standard dynamical-systems theory with care. It applies that theory as a single toolkit to biological rhythms. It is worth walking through because every later chapter leans on it.

### Periodic orbits and their stability

Any oscillator, from a cardiac cell to a running gait, can be written as a system of ordinary differential equations,

$$
\frac{d\mathbf x}{dt} = \mathbf f(\mathbf x, \boldsymbol\mu, t),
$$

where $\mathbf x$ is the state (membrane voltages, concentrations, joint angles) and $\boldsymbol\mu$ the parameters. A rhythm is a periodic solution, $\mathbf x(t+T) = \mathbf x(t)$, a closed loop in state space that the system goes round once every period $T$.

Whether a rhythm is robust depends on what happens to small disturbances. Linearise the system around the orbit: a small deviation $\delta\mathbf x$ obeys $\dot{\delta\mathbf x} = \mathbf J(t)\,\delta\mathbf x$, where $J_{ij} = \partial f_i/\partial x_j$ is the Jacobian evaluated along the orbit. The matrix that carries a deviation once round the loop, $\mathbf M = \boldsymbol\Phi(T)$, is called the monodromy matrix, and its eigenvalues, the Floquet multipliers, decide everything. One of them is always exactly 1, corresponding to a nudge along the orbit, which neither grows nor shrinks; the rhythm is just shifted in phase. If all the others are smaller than 1 in magnitude, every other kind of disturbance dies away and the orbit is a stable limit cycle.

That single fact about limit cycles underlies everything that follows. A stable rhythm forgets its amplitude disturbances but remembers its phase disturbances, because phase is the one direction in which the orbit is neutral. That neutrality is why two oscillators can pull each other into step at all: phase is the soft direction, and coupling works on it.

```aside Floquet stability, as the solver states it
For $\dot{\mathbf x} = \mathbf f(\mathbf x)$ with a $T$-periodic solution $\mathbf x_0(t)$, the fundamental matrix solves the variational equation
$$\dot{\boldsymbol\Phi} = \mathbf J(\mathbf x_0(t))\,\boldsymbol\Phi, \qquad \boldsymbol\Phi(0) = \mathbf I,$$
and the monodromy matrix is $\mathbf M = \boldsymbol\Phi(T)$. Its eigenvalues $\lambda_i$ are the characteristic multipliers. One is $\lambda = 1$ (the tangent direction). The orbit is asymptotically stable if $|\lambda_i| < 1$ for every other $i$. Onset of oscillation in a fixed point is the Hopf condition $\operatorname{tr}\mathbf J = 0,\ \det\mathbf J > 0$ in two dimensions. The solver also implements adaptive Runge–Kutta stepping, $h_{n+1} = h_n(\mathrm{tol}/|e_n|)^{1/(p+1)}$, and detects periods from the autocorrelation $R(\tau) = \frac{1}{T-\tau}\int_0^{T-\tau} x(t)\,x(t+\tau)\,dt$.
```

### Fast and slow

Biological rhythms come in wildly different speeds. An action potential lasts a millisecond; a breath, four seconds; a sleep cycle, ninety minutes. When a fast rhythm $u$ and a slow one $v$ interact, the solver writes them in fast–slow form,

$$
\dot u = \epsilon^{-1} F(u, v, \epsilon), \qquad \dot v = G(u, v, \epsilon),
$$

with $\epsilon$ small. The fast variable races round its own cycle while the slow one barely moves, so the slow variable feels only the fast one's average:

$$
\dot{\bar v} = \frac{1}{T_0}\int_0^{T_0} G\big(u_0(t;\bar v), \bar v, 0\big)\,dt .
$$

This replacement is the method of averaging, and it is the mathematical licence for treating a body as a stack of layers, each seeing only the smoothed output of the layer below. It is also, as the sprint manuscripts will show, the assumption that later becomes hardest to hold: in a ten-second race, the slow layers are not slow enough to average.

### The catalogue of canonical oscillators

The solver is "validated" against the standard models of biological rhythm, each one a classic of its field:

| Model | Equations | What it describes |
|---|---|---|
| Hodgkin–Huxley-type membrane | $C\dot V = -I_{Na} - I_{Ca} - I_K - I_{leak}$ plus gating | the cardiac and nerve action potential |
| Heart-rate variability | $S(\omega) = \left\lvert\int R(t)\,e^{-i\omega t}\,dt\right\rvert^2$ | the spectrum of beat-to-beat intervals |
| Wilson–Cowan | $\tau_E\dot E = -E + S_E(w_{EE}E - w_{EI}I + P_E)$, likewise for $I$ | excitatory and inhibitory neural populations |
| Kuramoto | $\dot\theta_i = \omega_i + \frac{K}{N}\sum_j \sin(\theta_j - \theta_i)$ | a population of coupled phase oscillators |
| Sel'kov glycolysis | $\dot{[\mathrm{ADP}]} = v_0 - v_1[\mathrm{ADP}][\mathrm{F6P}]$, $\dot{[\mathrm{F6P}]} = v_1[\mathrm{ADP}][\mathrm{F6P}] - v_2[\mathrm{F6P}]$ | oscillations in the cell's energy pathway |

The manuscript reports that the solver recovers sinus rhythm at 1.0–1.67 Hz, reproduces heart-rate-variability metrics at $r > 0.95$, finds the Kuramoto critical coupling within 2 % and the Sel'kov Hopf points within 1 %. It adds a measure for phase–amplitude coupling, the Tort modulation index (MI), $MI = (\log N - H)/\log N$. It compares the entropy $H$ of a fast rhythm's amplitude, binned by a slow rhythm's phase, with the maximum possible. Two of these models, Kuramoto's and Sel'kov's, reappear in the sprint argument almost unchanged.

## The first Berlin derivation: a capacity limit

On 26 September 2025, the day after the repository was created, a commit titled "heart rate application" added a folder called `sprint-running`.[^commit] The folder holds four documents. The first is a long Markdown chapter, "Chapter 21: Biochemical Constraints on Human Sprint Performance – A Theoretical Analysis of Cellular Energy Systems and the 9.18-Second Barrier". It is the earliest Bolt-specific text in the programme, and it asks its question plainly: "What is the absolute minimum time required for 100-meter sprint completion given biochemical constraints?"[^berlin]

The argument is a capacity argument, the kind most physiological models of sprinting make. Muscle runs on adenosine triphosphate (ATP). During a sprint ATP is regenerated by three pathways in parallel. Phosphocreatine (PCr) acts in the first seconds; anaerobic glycolysis takes over from seconds to minutes; and oxidative metabolism contributes less than 5 % over 100 metres. The chapter's first theorem is a statement of the obvious that frames the rest: if the sum of every pathway's maximum rate falls short of what maximal running demands,

$$
R_{\max} = \sum_i R_{i,\max} < R_{\text{demand}},
$$

then biochemistry, not training, sets the limit.

### Enzyme ceilings

The chapter then puts a ceiling on each pathway. Glycolysis is rate-limited by the enzyme phosphofructokinase, whose flux follows Michaelis–Menten kinetics with inhibition,

$$
v = \frac{V_{\max}[S]}{K_m + [S]}\cdot\frac{1}{1 + [I]/K_i},
$$

which tends to $V_{\max}$ as substrate saturates and inhibitors vanish. Taking an enzyme activity of about 150 µmol per minute per gram in elite athletes and 25 kilograms of active muscle gives

$$
150\times10^{-6}\times25\times10^{3}\times2 = 7.5\ \text{mol ATP per minute},
$$

quoted as an absolute upper bound of about 190–210 mmol per kilogram per minute. The nervous system gets a ceiling too. A motor neuron cannot fire faster than its refractory period allows: an absolute refractory period of 1–2 ms, a relative one of 3–5 ms and pump recovery of 2–3 ms permit 150–200 Hz in principle. In practice they permit "~120-140 Hz during sustained maximal effort". Force follows from firing rate and recruitment, $F(t) = F_{\max}R(f)N(t)$.

The integrated model writes the phosphocreatine shuttle, glycolysis, calcium handling and force as coupled equations, of which the creatine-kinase (CK) reaction is the simplest:

$$
\frac{d[\mathrm{PCr}]}{dt} = -k_{CK}[\mathrm{PCr}][\mathrm{ADP}] + k_{CK}^{-1}[\mathrm{Cr}][\mathrm{ATP}] .
$$

Performance is then the product of three efficiencies and a maximum force,

$$
P = \eta_{\text{energy}}\,\eta_{\text{neural}}\,\eta_{\text{mechanical}}\,F_{\max},
$$

so that, as the chapter puts it, every system must be at its maximum simultaneously, "a condition that can only be sustained briefly due to metabolic constraints". A section on the "system convergence window" puts that window at five to twelve seconds, set by PCr depletion ($\tau \approx 8$–$12$ s), lactate accumulation, neural fatigue and calcium handling. It notes that the 100 metres takes almost exactly that long.

### Table 4.1: how close the elite already are

The chapter's central table sets the measured capacities of elite sprinters against its theoretical ceilings, system by system. Its conclusion is that the best sprinters already use about 80–85 % of what their biochemistry allows.

```chart
{"caption": "Table 4.1 of huygens' berlin.md as intervals: each system's range in current elite sprinters against the chapter's theoretical maximum, each band on its own scale because the units differ. Click a level to compare one side at a time. Brushing is off for per-band scales; the bars below select.",
 "spec": {"version": "spectacular/v0", "data": {"url": "01-table41.csv"},
  "fields": {"system": {"type": "nominal"}, "level": {"type": "nominal", "domain": ["current elite", "theoretical maximum"], "palette": ["#4e79a7", "#e15759"]},
   "low": {"type": "quantitative"}, "high": {"type": "quantitative"}},
  "layout": {"columns": 3},
  "views": [
   {"id": "t41", "type": "interval", "title": "Elite against theoretical, per system", "low": "low", "high": "high", "label": "system", "color": "level", "scale": "label", "span": 2, "height": 360},
   {"id": "lvl", "type": "bars", "title": "Level", "field": "level"}]}}
```

The gaps are unequal. Glycolytic flux has the most headroom: elite muscle produces ATP at 100–120 mmol·kg⁻¹·min⁻¹ against a ceiling of 190–210. Recruitment has the least: 85–90 % of motor units against a ceiling of 95–98 %. Power output, which is what the race actually consumes, sits at 25–28 W/kg against 31–33 W/kg. The ceiling numbers are the chapter's own estimates; the elite numbers are typical published ranges, given without individual citation.

### From power to time

The minimum time is then an integral over the track:

$$
t_{\min} = \int_0^{100}\frac{dx}{v(x)},\qquad
v(x) = \sqrt{\frac{2P(x)}{m\,C_d\,\rho\,A + m g\,\mu}},\qquad
P(x) = \eta_{\text{total}}\,\dot W_{\text{ATP},\max}\,\Delta G_{\text{ATP}} .
$$

The velocity formula balances available power against two resistances, air drag and a friction-like term. The two terms in its denominator carry different units, though, so it is best read as a sketch of the dependence rather than a formula to evaluate. The chapter does not evaluate it either. It reports "numerical integration results" as four inputs. They are a theoretical maximum power of 31–33 W/kg and an acceleration phase covering 0–30 m in 3.8–4.1 s. They also include a maximum-velocity phase between 50 and 80 m at 12.8–13.2 m/s and less than 5 % loss of speed at the end. And it states the result: $t_{\min} = 9.18 \pm 0.07$ s.

Those four inputs are enough to rebuild the number. Suppose the runner reaches 30 m in $t_{30}$, then holds $v_{\max}$ to 80 m, then loses a fraction $\ell$ of that speed, linearly with distance, over the last 20 m. The time is

$$
t_{100} = t_{30} + \frac{50}{v_{\max}} + \frac{20\,\ln\!\big(1/(1-\ell)\big)}{\ell\,v_{\max}},
$$

and with $t_{30} = 3.80$ s, $v_{\max} = 13.0$ m/s and no loss it gives 9.18 s exactly. The reconstruction is this book's, not the manuscript's, but it shows where the number sits within its own inputs.

```chart
{"caption": "The 9.18 s capacity limit rebuilt from the four inputs berlin.md states (0–30 m in 3.8–4.1 s, 12.8–13.2 m/s from 50 to 80 m, under 5 % speed loss), over a grid of 864 combinations. Computed by this book; the reconstruction is a simple three-phase model. Brush the histogram between 9.11 and 9.25 s (the stated 9.18 ± 0.07) and watch which corner of the input space lights up in the other panels.",
 "spec": {"version": "spectacular/v0", "data": {"url": "01-capacity.csv"},
  "fields": {"t30_s": {"type": "quantitative", "title": "time to 30 m (s)"}, "vmax_ms": {"type": "quantitative", "title": "top speed (m/s)"},
   "loss_pct": {"type": "quantitative", "title": "speed loss at the end (%)"}, "t100_s": {"type": "quantitative", "title": "100 m time (s)"},
   "band": {"type": "nominal", "domain": ["within 9.18 ± 0.07", "outside"], "palette": ["#e15759", "#bab0ac"]}},
  "layout": {"columns": 2},
  "views": [
   {"id": "hist", "type": "histogram", "title": "100 m times over the stated input ranges", "field": "t100_s", "bins": 50, "span": 2},
   {"id": "t30", "type": "scatter", "title": "Time to 30 m against 100 m time", "x": "t30_s", "y": "t100_s", "color": "band"},
   {"id": "cube", "type": "scatter3d", "title": "The input space, coloured by 100 m time", "x": "t30_s", "y": "vmax_ms", "z": "loss_pct", "color": "t100_s"},
   {"id": "band", "type": "bars", "title": "Within the stated band?", "field": "band", "span": 2}]}}
```

Over the whole of the stated input ranges, the reconstructed time runs from 9.10 to 9.61 s. Only 160 of the 864 combinations fall inside 9.18 ± 0.07, and all of them sit in the fast corner: the shortest acceleration times combined with the highest top speeds. The stated result therefore corresponds to every system at its ceiling at once, which is exactly the chapter's premise. A runner who matched the ceilings for top speed but accelerated like the slow end of the stated range would, on the same arithmetic, be at about 9.5 s.

### Sensitivity, and what it implies

The chapter's sensitivity result is worth a second look because it carries a physical claim:

$$
\frac{\partial t}{\partial P_{\max}} = -\frac{t}{2P_{\max}}\left(1 + \frac{v_{\max}^2}{2gh}\right), \qquad \frac{\Delta t}{t} \approx -0.45\,\frac{\Delta P}{P}.
$$

A 10 % gain in available power buys a 4.5 % faster time. The exponent has a simple reading. If time scales as $1/v$ and speed as a power of power, $v \propto P^{k}$, then $\Delta t/t = -k\,\Delta P/P$. Pure air drag would give $k = 1/3$, because drag power rises with the cube of speed; a model in which power goes mainly into kinetic energy would give $k = 1/2$. The chapter's 0.45 sits between, nearer the second. That position is consistent with a race in which most of the effort goes into getting up to speed and holding it against the ground, not into pushing air.

The chapter closes with three items. The first is a probability that the full set of favourable genetic variants should occur in one person, $(0.2)^{18} \approx 2.6\times10^{-13}$. The second is an allometric scaling of power with body mass, $P/M \propto M^{-1/3}$. The third is the conclusion that the 9.18–9.25 s boundary "emerges not from athletic or technical limitations, but from the fundamental biochemical architecture of human cellular energy systems".

## The same number, a different reason

The second document in the folder, written the same day, is a two-column paper. It is titled "Multi-Scale Oscillatory Coupling in Human Sprint Performance: A Mathematical Framework for Biochemical System Integration".[^coupling] It keeps the 9.18 s and changes its meaning entirely. The limit is no longer a ceiling on any one system's capacity. It is the moment the systems stop being synchronised.

This shift from capacity to synchrony is the reframing that gives the repository its name and the programme its direction, and it is a genuinely different physical picture. In a capacity model, a sprinter slows because something runs out. In a synchronisation model, a sprinter slows because things that were working together stop working together, even if none of them has run out.

### Five scales

The paper describes the sprinting body as oscillators at five scales, each roughly ten times slower than the last:

| Scale | Characteristic frequency | Examples |
|---|---|---|
| Molecular | ~10³ Hz | enzyme turnover, channel gating |
| Cellular | ~10² Hz | action potentials, calcium release |
| Tissue | ~10¹ Hz | motor-unit firing, muscle twitch |
| Organ | ~10⁰ Hz | stride, heartbeat |
| System | ~10⁻¹ Hz | breathing, whole-body energy balance |

Each scale obeys its own dynamics, and each is coupled to the others:

$$
\dot{\mathbf x}_i = \mathbf f_i(\mathbf x_i, \boldsymbol\mu_i, t) + \sum_{j\neq i}\mathbf C_{ij}(\mathbf x_i, \mathbf x_j, t).
$$

The strength of the coupling between scales $i$ and $j$ is measured the way the solver measured phase–amplitude coupling: how strongly the amplitude of one rhythm is organised by the phase of the other,

$$
C_{ij} = \left|\frac1T\int_0^T A_i\big(\phi_j(t+\tau)\big)\,e^{i\phi_i(t+\tau)}\,d\tau\right|.
$$

### Coherence: the Kuramoto order parameter

The overall state of synchrony is measured by a quantity borrowed directly from Kuramoto: place every oscillator's phase as a point on the unit circle and take the length of their average,

$$
\Psi(t) = \left|\frac1N\sum_{k=1}^{N} e^{i\phi_k(t)}\right|.
$$

If the phases are scattered uniformly, the arrows cancel and $\Psi$ is near zero; if they all point the same way, $\Psi = 1$. Performance in the paper is the product of this coherence with the amplitudes of the individual rhythms and all the pairwise couplings,

$$
P(t) = \Psi(t)\sum_i A_i\cos\phi_i\prod_{j\neq i}C_{ij} .
$$

The product is the heart of the model. Because the couplings multiply, the weakest link governs the whole: if any one $C_{ij}$ falls towards zero, performance falls with it, however strong the others are.

The physics behind $\Psi$ is one of the most beautiful results in nonlinear dynamics, and a simulation makes it visible. Take a few hundred oscillators whose natural frequencies are scattered around a mean, and couple each one to the population's average with strength $K$. For weak coupling each runs at its own frequency and $\Psi$ hovers near zero, at the level of random fluctuation. As $K$ rises past a critical value, a cluster of oscillators near the mean frequency locks together, $\Psi$ jumps, and above that threshold more and more of the population is recruited into the cluster.

```chart
{"caption": "Synchronisation, computed: 300 Kuramoto oscillators with natural frequencies drawn from a normal distribution (σ = 1 rad/s), coupled with strength K from 0 to 4, integrated for 50 s from the same random start. Brush the time histogram to the late window (t ≥ 30 s) and the second panel becomes the steady-state curve of coherence against coupling, with its threshold near the theoretical K_c = 1.60. Brush a band of K in the second panel to watch those runs settle in the first.",
 "spec": {"version": "spectacular/v0", "data": {"url": "01-kuramoto.csv"},
  "fields": {"K": {"type": "quantitative", "title": "coupling strength K"}, "t": {"type": "quantitative", "title": "time (s)"},
   "r": {"type": "quantitative", "title": "coherence Ψ = |mean of e^{iθ}|"}, "stage": {"type": "nominal"}},
  "layout": {"columns": 2},
  "views": [
   {"id": "rt", "type": "scatter", "title": "Coherence over time, coloured by K", "x": "t", "y": "r", "color": "K", "pointSize": 2},
   {"id": "rk", "type": "scatter", "title": "Coherence against coupling", "x": "K", "y": "r", "color": "stage", "pointSize": 3},
   {"id": "time", "type": "histogram", "title": "Time", "field": "t", "bins": 100, "span": 2}]}}
```

In the simulation the transition sits between $K = 1.5$ and $K = 1.75$; above $K = 3$ more than 90 % coherence is reached. The theory predicts the threshold exactly. For a symmetric, single-peaked distribution of natural frequencies $g(\omega)$, Kuramoto showed that synchrony first appears at $K_c = 2/\big(\pi g(0)\big)$. For a normal distribution of width $\sigma$ is $2\sigma\sqrt{2\pi}/\pi \approx 1.60\,\sigma$. The lesson the sprint paper takes from this is qualitative and sound. Synchrony is not a gradual, proportional thing; it has a threshold. Below the critical coupling the population cannot hold together however hard each member tries.

```aside The Kuramoto model in brief
With $\dot\theta_i = \omega_i + \frac{K}{N}\sum_j \sin(\theta_j - \theta_i)$, define the complex order parameter $r e^{i\psi} = \frac1N\sum_j e^{i\theta_j}$. The interaction collapses to a mean field:
$$\dot\theta_i = \omega_i + K r \sin(\psi - \theta_i).$$
Each oscillator feels only the population's average phase, pulled with a strength proportional to how coherent the population already is. Oscillators with $|\omega_i - \Omega| \le K r$ lock; the rest drift. Requiring the locked ones to reproduce $r$ self-consistently gives $r = 0$ below $K_c = 2/(\pi g(0))$ and a growing branch above it. The simulation in the figure uses the mean-field form with a second-order (Heun) integrator, $\Delta t = 0.05$ s, $N = 300$; its script is `scripts/01-huygens.py`.
```

### The energy system as oscillators

The paper then rewrites the capacity model's energy pathways as oscillators, each driven by the one before it. Phosphocreatine gains a forcing term at the cellular frequency,

$$
\frac{d[\mathrm{PCr}]}{dt} = -k_1[\mathrm{PCr}][\mathrm{ADP}] + k_2[\mathrm{Cr}][\mathrm{ATP}] + \epsilon\sin\omega_{\text{cell}}t,
$$

the Sel'kov glycolytic oscillator is driven in phase by PCr and by the nervous system, and the motor units become Kuramoto oscillators driven by the energy supply:

$$
\dot\theta_i = \omega_i + \frac{K}{N}\sum_j\sin(\theta_j - \theta_i) + \alpha\cos(\omega_{\text{energy}}t + \phi).
$$

Force, finally, is the mechanical response to the coherence of both systems, a convolution $F(t) = F_{\max}\int_0^t G(t-\tau)\,\Psi_{\text{energy}}\Psi_{\text{neural}}\,d\tau$. The chain is now complete: chemistry drives the nerves, the nerves drive the muscle, and the force a foot puts into the track is proportional to how well all of it stays in step.

### Decoupling, and the barrier

The limit follows from three statements. First, a decoupling theorem: performance degrades when the weakest coupling falls below a critical value,

$$
\min_{i,j} C_{ij}(t) < C_{\text{critical}} = \frac{1}{N-1}\sqrt{\frac{\sum_k\omega_k^2}{\sum_k\omega_k}} .
$$

Second, a law of decay: under maximal effort every coupling weakens exponentially, with a slow fatigue ripple on top,

$$
C_{ij}(t) = C_{ij,0}\,e^{-t/\tau_{ij}}\big[1 + \epsilon_{ij}\cos\omega_{\text{fatigue}}t\big].
$$

Third, the barrier is the first moment any coupling crosses its threshold. Ignoring the ripple, $C_{ij,0}e^{-t/\tau_{ij}} = C_{\text{critical}}$ gives

$$
t_{\text{barrier}} = \min_{i,j}\ \tau_{ij}\ln\!\left(\frac{C_{ij,0}}{C_{\text{critical}}}\right).
$$

"For elite athlete parameters," the paper states, "this yields $t_{\text{barrier}} = 9.18 \pm 0.12$ seconds."

The barrier formula has two unknowns for every pair of scales: the decay time $\tau$ and the ratio of the starting coupling to the critical one. The paper does not print the values of either that it used. Any pair of numbers on a single curve in that plane gives 9.18 s, so the figure below shows the whole family.

```chart
{"caption": "Which decay times and coupling ratios give a barrier of 9.18 ± 0.12 s? The barrier formula t = τ ln(C0/C_crit), evaluated over a grid (computed). Brush the histogram between 9.06 and 9.30 s: the selected points trace a single curve, from fast decay with a large margin above threshold to slow decay that starts barely above it.",
 "spec": {"version": "spectacular/v0", "data": {"url": "01-barrier.csv"},
  "fields": {"tau_s": {"type": "quantitative", "title": "coupling decay time τ (s)"}, "ratio": {"type": "quantitative", "title": "C0 / C_crit"},
   "t_barrier_s": {"type": "quantitative", "title": "barrier time (s)"}, "band": {"type": "nominal", "domain": ["9.18 ± 0.12 s", "other"], "palette": ["#e15759", "#d9d9d9"]}},
  "layout": {"columns": 2},
  "views": [
   {"id": "plane", "type": "scatter", "title": "Decay time against starting margin", "x": "tau_s", "y": "ratio", "color": "band", "pointSize": 3},
   {"id": "hist", "type": "histogram", "title": "Barrier time", "field": "t_barrier_s", "bins": 120}]}}
```

The curve makes a point about the model rather than about the number. A coupling that starts 50 % above its threshold and decays with a time constant of 22.6 s reaches the barrier at 9.18 s. So does one that starts 2.5 times above threshold and decays in 10 s. These two couplings describe very different bodies. One is barely synchronised and very durable, the other strongly synchronised and fragile. The barrier time alone cannot tell them apart, which is why the later framework in Chapter 2 tries to pin the decay time to a measurable biochemical quantity, the depletion time of phosphocreatine.

### What the paper reports measuring

The paper's results section gives coupling strengths for each pair of adjacent scales in elite and sub-elite athletes, with a theoretical maximum for each.

```chart
{"caption": "Coupling strength by pair of scales, as tabulated in biochemical-oscillatory-coupling.tex: elite and sub-elite as mean ± SD, the theoretical maximum as a single value. Click a level to isolate it; brush a range of coupling to see which pairs fall inside it.",
 "spec": {"version": "spectacular/v0", "data": {"url": "01-coupling.csv"},
  "fields": {"pair": {"type": "nominal", "domain": ["Molecular–cellular", "Cellular–tissue", "Tissue–organ", "Organ–system"]},
   "level": {"type": "nominal", "domain": ["sub-elite (± SD)", "elite (± SD)", "theoretical maximum"], "palette": ["#bab0ac", "#4e79a7", "#e15759"]},
   "low": {"type": "quantitative", "title": "coupling strength C"}, "high": {"type": "quantitative"}, "value": {"type": "quantitative", "title": "coupling strength C"}},
  "layout": {"columns": 2},
  "views": [
   {"id": "iv", "type": "interval", "title": "Coupling by pair and level", "low": "low", "high": "high", "label": "pair", "color": "level", "height": 260},
   {"id": "lv", "type": "bars", "title": "Level", "field": "level"},
   {"id": "strip", "type": "strip", "title": "Central values", "x": "value", "y": "pair", "color": "level", "span": 2}]}}
```

In every pair the elite are closer to the theoretical maximum than the sub-elite. The gap is largest in the middle of the hierarchy, between cells and tissue (0.78 against 0.61, with a ceiling of 0.92). The organ–system coupling, between stride and the whole body's energy balance, is the tightest in both groups. The paper also states a prediction accuracy: a root-mean-square error of 0.08 s for the oscillatory model against 0.21 s for a capacity model, on "a validation set of 50 elite athlete performances". The coupling measurements and the validation set are described in the text; neither is committed to the repository, so the figure shows the table as stated.

Finally the paper gives a closed form for the coherence of an elite sprinter during a maximal effort:

$$
\Psi_{\text{elite}}(t) = 0.94\,e^{-t/12.3}\cos(2\pi\cdot0.8\,t + 0.15),
$$

which, it says, "indicates coherence maintenance for approximately 9.2 seconds, consistent with current world record performance".

```chart
{"caption": "The elite coherence trace stated in biochemical-oscillatory-coupling.tex, Ψ(t) = 0.94 exp(−t/12.3) cos(2π·0.8t + 0.15), and its envelope, computed over twelve seconds. Brush the time axis near 9.2 s, the duration the paper reads from this curve, to see the envelope's level there.",
 "spec": {"version": "spectacular/v0", "data": {"url": "01-psi.csv"},
  "fields": {"t_s": {"type": "quantitative", "title": "time (s)"}, "value": {"type": "quantitative", "title": "coherence"}, "series": {"type": "nominal"}},
  "layout": {"columns": 2},
  "views": [
   {"id": "psi", "type": "scatter", "title": "Ψ_elite(t) and its envelope", "x": "t_s", "y": "value", "color": "series", "pointSize": 2, "span": 2, "height": 300},
   {"id": "hist", "type": "histogram", "title": "Values taken", "field": "value", "bins": 60},
   {"id": "ser", "type": "bars", "title": "Series", "field": "series"}]}}
```

The trace is a damped oscillation at 0.8 Hz, roughly the frequency of a stride cycle seen from one leg. Its envelope falls from 0.94 to 0.445 at 9.2 s, to 47 % of where it started. The reading of "coherence maintenance for approximately 9.2 seconds" corresponds to treating that level as the end of useful synchrony. A threshold is implied rather than stated. What the trace adds to the argument is a time scale: an envelope decay time of 12.3 s, slow enough that a 100-metre race runs almost entirely inside it and a 200-metre race does not.

## The proofs

The third document, "Mathematical Proofs for Multi-Scale Oscillatory Coupling in Sprint Performance", sets out to make the barrier rigorous.[^proofs] It replaces the assumed exponential decay with a differential equation for the coupling itself,

$$
\frac{dC_{ij}}{dt} = -\alpha_{ij}C_{ij} - \beta_{ij}C_{ij}^3 + \gamma_{ij}\cos\omega_{\text{stress}}t,
$$

a linear decay, a cubic term that speeds the decay when coupling is strong, and a periodic stress. Linearising around the starting value gives an effective decay rate $\alpha + 3\beta C_0^2$, so strongly coupled systems lose coupling faster at first. Without the stress term the equation is of Bernoulli type and can be solved exactly by substituting $u = C^{-2}$, which turns it into a linear equation for $u$. The barrier theorem then takes the smaller of two times: the linear crossing $\tau\ln(C_0/C_{\text{crit}})$, and a time $(3\beta C_0^2)^{-1/2}$ set by the cubic term when it dominates.

```aside The coupling equation, solved
With $\dot C = -\alpha C - \beta C^3$ and $u = C^{-2}$, $\dot u = -2C^{-3}\dot C = 2\alpha u + 2\beta$. This is linear, with fixed point $u^\ast = -\beta/\alpha$, so
$$u(t) = \Big(C_0^{-2} + \frac{\beta}{\alpha}\Big)e^{2\alpha t} - \frac{\beta}{\alpha},\qquad
C(t) = \Big[\Big(C_0^{-2} + \frac{\beta}{\alpha}\Big)e^{2\alpha t} - \frac{\beta}{\alpha}\Big]^{-1/2}.$$
The manuscript prints the two $\beta/\alpha$ terms with the opposite signs; the difference vanishes in the weak-nonlinearity limit $\beta \to 0$, where $C(t) \to C_0 e^{-\alpha t}$ and the barrier is $\tau\ln(C_0/C_{\text{crit}})$ with $\tau = 1/\alpha$, which is the case the proof then uses. For the critical coupling the proofs take the phase model $\dot\phi_i = \omega_i + \sum_j C_{ij}\sin(\phi_j - \phi_i)$, in which an oscillator can stay locked to the common frequency $\Omega$ only if $|\omega_i - \Omega| \le (N-1)C$ for uniform coupling. The critical value therefore scales with the spread of the natural frequencies, as in Kuramoto's result.
```

A fourth document, a reference synthesis, names what the folder claims as new: "the 9.18-second sprint barrier as an oscillatory decoupling threshold".[^ref]

## The gait as coupled oscillators

A separate manuscript in the repository's biomechanics folder turns the same machinery on the stride itself.[^surface] It treats the gait as a set of coupled oscillators. Their natural frequencies are near 1.67 Hz (cadence), 1.0 Hz (a step), 2.0 Hz (stance) and 3.34 Hz (vertical oscillation, twice the cadence, because the body rises and falls once per step). It models the running surface as a spring and damper, $F_{\text{surface}} = kx + c\dot x$. A compliance factor compares a surface with a reference track,

$$
C_{\text{factor}} = \frac{k_{\text{ref}} - k}{k_{\text{ref}}}\cdot\frac{c}{c_{\text{ref}}},
$$

and four linear laws say how the gait responds to it:

$$
f(C) = f_0(1 - 0.05\,C),\quad L(C) = L_0(1 - 0.03\,C),\quad T_{\text{stance}}(C) = T_0(1 + 0.05\,C),\quad A_v(C) = A_0(1 - 0.10\,C).
$$

A softer surface slows cadence by up to 5 %, shortens the step by 3 %, lengthens the stance by 5 % and damps the bounce by 10 %. Coupling between the gait oscillators, measured by the phase-locking value (PLV) $PLV_{ij} = \big|\frac1N\sum e^{i(\phi_i - \phi_j)}\big|$, is best at an intermediate compliance of 0.3–0.4. That number travels. In the next chapter's Berlin derivation, the stadium's track is assigned a compliance of 0.35 and credited with a gain of 0.05 s.

### Reading the laws at a single compliance

The compliance factor is built so that the reference track scores zero: with $k = k_{\text{ref}}$ the first factor vanishes whatever the damping. A surface softer than the reference ($k < k_{\text{ref}}$) gives a positive factor, scaled up if it also damps more than the reference does. A stiffer surface gives a negative factor, and the four laws then run the other way, raising cadence and step length slightly and shortening the stance.

The later derivation assigns Berlin the compliance $C = 0.35$. Evaluated there, the laws give a cadence 1.75 % lower than on the reference track, a step 1.05 % shorter, a stance 1.75 % longer and a vertical bounce 3.5 % smaller. Speed is cadence times step length. So if the laws are read on their own, at a fixed effort, they imply a speed lower by the product of the two changes, $(1 - 0.0175)(1 - 0.0105) \approx 0.972$, or 2.8 %. The manuscript does not locate the benefit of a compliant surface in these mechanical laws. It locates it in the coupling between the gait's oscillators, measured by the phase-locking value, which is highest at intermediate compliance. The laws say what a softer surface does to each rhythm separately; the phase-locking value says how well the rhythms keep time with one another. The optimum the manuscript reports is a statement about the second quantity, and the gain of 0.05 s that the next chapter credits to the Berlin track is a statement of the same kind.

### How many cycles a race contains

The oscillator frequencies give a direct sense of why the fast–slow machinery of the solver suits a sprint. In 9.58 s an oscillator at the manuscript's cadence of 1.67 Hz completes 16 cycles; one at the stance frequency of 2.0 Hz, 19; the vertical oscillation at 3.34 Hz, 32. The slow variable the later work ties the coupling to, the depletion of phosphocreatine with a time constant of about 9.5 s, changes by a factor of $e$ over roughly the whole race. The ratio of a fast period to the slow time constant is therefore about $0.6/9.5 \approx 0.06$ for the cadence and $0.3/9.5 \approx 0.03$ for the vertical bounce.

That ratio is the small parameter $\varepsilon$ of the solver's fast–slow form. Averaging, the step that replaces a fast oscillator by its mean effect on the slow variables, is accurate to order $\varepsilon$. At these frequencies its error is therefore a few per cent: small enough to make the averaged equations useful, not so small that the fast cycles disappear from view. A race of about fifteen to thirty cycles of each rhythm is long enough for those rhythms to lock. In the manuscript's account it is also short enough that the slow drift of the fuel supply can unlock them before the line. The coupling argument rests on that separation of time scales. It would not apply to a race of three strides, where there is nothing to average. Nor would it apply to a marathon, where the fuel supply is replenished aerobically and the relevant slow variable is a different one.

## Bolt elsewhere in the repository

The sprint folder is not the only place Berlin appears. A long manuscript on "mathematical necessity" uses the record as an example of something else entirely. It writes: "Usain Bolt's 9.58-second sprint: This performance exists as predetermined coordinate $(9.58, optimal\_human\_configuration)$ in the temporal manifold."[^necessity] Another passage uses Bolt to introduce what it calls a "Universal Dissatisfaction Principle". The idea that the record was in some sense already written before it was run, a coordinate waiting to be filled, returns two weeks later. It sits at the centre of the next repository's first Berlin manuscript, where it is stated much more strongly.

The repository also contains the first appearance of the training session mentioned in the prologue. A comparison script added on 29 September 2025 hard-codes two short arrays. It labels the first "Olympic sprinter data (from user's message)" and the second "Personal curve running data".[^olympic] The "Olympic" rows hold time, distance, contact time, cadence, speed, step length, vertical oscillation and lean angle. They are numerically identical to the opening rows of a file that later appears in *hehahe* as `curve_biomechanics.json`. The same values appear again in the Vitruvius tool's `sprintActigraphy.json`. All three are the author's own curved sprint, recorded on 27 April 2022. The label in this script is a description of a comparison the author asked for, not a record of an Olympic athlete; this book does not reproduce the data under any of its three names.

The same caution applies to the rest of the repository's data. Its `demo/public` folder holds a year of the author's wearable records: intraday heart rate, actigraphy, nightly sleep stages and heart-rate variability. They are committed publicly, and they were the input to the cardiovascular demonstrations that gave the repository its "heart rate application". They are health records, and this book leaves them where they are. A private-data README in the repository's `experimental-data` folder lists heart-rate (HR) data among its contents: "Continuous HR monitoring, including 400m sprint sessions". The sessions themselves are not in the repository.

## Placeholders for what came next

One more feature of the repository turns out to be a map of the programme's next year. Several files in it are empty. Five neuroscience manuscripts have titles and no content: `inverted-pendulum.tex`, `minimum-jerk-hypothesis.tex`, `muscle-modelling.tex`, `muscle-simulation.tex` and `rambling-trembling.tex`. Five biomechanics modules, among them `gait_cycle_mechanics.py`, `stability.py` and `surface_compliance.py`, have zero lines. Each names a topic the programme had identified and not yet worked out.

Every one of them is worked out later, in *hehahe*. The minimum-jerk hypothesis becomes a closed-form trajectory whose peak-to-mean speed ratio of 15/8 is checked against a real stride. Muscle modelling becomes a full Thelen Hill-type muscle with the numerical guards a working simulator needs. "Rambling–trembling", the decomposition of posture into a slow drift and a fast oscillation, becomes a paper of more than a thousand lines and, eventually, one of the strata of a programming language. The empty files of September 2025 are where those threads begin.

## What carried forward

The capacity argument of Chapter 21 does not reappear in the programme in its original form. The oscillatory argument does, and several of its pieces become constants of the work. The Kuramoto order parameter $\Psi$ stays the measure of coherence. The idea of a critical coupling below which the body's rhythms cannot hold together stays the mechanism of the limit. The decay time of the coupling is tied, in the next repository, to the depletion of phosphocreatine, with a time constant of about 9.5 s. That constant is close enough to the length of the race to become the hinge of the next derivation. The surface compliance of 0.35 becomes a property of the Berlin track.

The number did not carry forward. Twelve days after the last commit to *huygens*, a new repository opened with a manuscript that read the race differently and put the limit at 9.56 s. That repository, and the long derivation it eventually produced, is the subject of the next chapter.

```repo
huygens
```

[^repo]: The repository at [github.com/fullscreen-triangle/huygens](https://github.com/fullscreen-triangle/huygens): 21 commits between 25 September and 3 October 2025. README history: a740b6b (empty), 26a6d00 (27 September), b958b80 and fbb5fb1 (3 October).
[^solver]: [`docs/publication/huygens-biological-oscillation-solver.tex`](https://github.com/fullscreen-triangle/huygens/blob/HEAD/docs/publication/huygens-biological-oscillation-solver.tex), 237 lines: the system at line 43, Floquet stability at lines 63–77, fast–slow form at lines 87–97, the canonical models at lines 109–160, numerics at lines 175–186, the modulation index at line 197.
[^commit]: Commit 1ad198a, "heart rate application", 26 September 2025, which adds `docs/ocillations/applications/sprint-running/` (the folder name is spelled that way in the repository).
[^berlin]: [`docs/ocillations/applications/sprint-running/berlin.md`](https://github.com/fullscreen-triangle/huygens/blob/HEAD/docs/ocillations/applications/sprint-running/berlin.md): the abstract at line 5, the research question at line 37, the rate-limiting theorem at line 52, phosphofructokinase at lines 66–83. Table 4.1 is at line 161, the minimum-time integral at lines 189–195, the result at line 203, sensitivity at line 210.
[^coupling]: [`docs/ocillations/applications/sprint-running/biochemical-oscillatory-coupling.tex`](https://github.com/fullscreen-triangle/huygens/blob/HEAD/docs/ocillations/applications/sprint-running/biochemical-oscillatory-coupling.tex), 287 lines: the coupled system at line 44, the scales at lines 55–59, coupling strength at line 70, coherence at line 79, performance at line 92. The decoupling theorem is at line 172, decay at line 182, the barrier at lines 193–197, the coupling table at lines 214–219, the elite trace at line 229, the prediction accuracy at lines 240–244. A duplicate is carried in hehahe as `docs/oscillations/sprint-running.tex`.
[^proofs]: [`docs/ocillations/applications/sprint-running/mathematical-proofs.tex`](https://github.com/fullscreen-triangle/huygens/blob/HEAD/docs/ocillations/applications/sprint-running/mathematical-proofs.tex), 335 lines: the coupling equation at line 61, the decay-time lemma near line 98, the critical-coupling proof from line 123, the barrier theorem at line 193.
[^ref]: `docs/ocillations/applications/sprint-running/reference-validation.tex`, line 186.
[^surface]: [`docs/biomechanics/surface-compliance-oscillatory-coupling.tex`](https://github.com/fullscreen-triangle/huygens/blob/HEAD/docs/biomechanics/surface-compliance-oscillatory-coupling.tex), 528 lines: the surface model at line 54, the compliance factor at line 62, the natural frequencies at lines 74–94, the compliance laws at lines 103–127, the phase-locking value at line 157.
[^necessity]: `docs/ocillations/mathematical-necessity.tex`, lines 754 and 1034.
[^olympic]: [`demo/analyze_olympic_vs_personal_comparison.py`](https://github.com/fullscreen-triangle/huygens/blob/HEAD/demo/analyze_olympic_vs_personal_comparison.py), commit 6fb5337, 29 September 2025.

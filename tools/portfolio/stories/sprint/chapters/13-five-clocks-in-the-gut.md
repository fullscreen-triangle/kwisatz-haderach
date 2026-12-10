+++
title = "Five clocks in the gut"
dek = "Hippodrome treated the gut microbiome not as a census of species but as a set of coupled oscillators, from an eight-hour metabolic cycle to the week, and dysbiosis as their loosening. It is the first tool of the programme in which the race does not appear at all."
part = "inside"
repos = ["hippodrome", "nebuchadnezzar"]
assets = [{ name = "13-cellular-metabolic.png", repo = "hippodrome", path = "docs/hippodrome/figures/cellular_metabolic.png" }]
+++

Below the skin of a sprinter, and below the muscle, lives another population whose work the sprinter pays for and benefits from. It is perhaps a few hundred bacterial genera in the large intestine, fermenting what the host cannot digest, producing short-chain fatty acids, training the immune system and competing among themselves for the same substrates. None of the sprinter's tests, of heart, breath, blood or legs, looks at it. Hippodrome is the repository in which the programme did.

It is a small repository: 11 commits between 29 September 2025 and 20 February 2026, about 5,300 lines of Python, 42 LaTeX manuscripts.[^history] Its README carries a hippopotamus in a river and a motto in italics, *"Bloated theatre of activity"*. It never mentions sprinting, running, athletes or performance. The only occurrence of the last word in its history is the phrase "Run performance benchmarks".[^nosprint] In the arc of this book, hippodrome belongs with the methods that outgrew the race. What it carried over from the other tools of this part is a way of looking: adenosine triphosphate (ATP) as a rhythm, health as coupling, and an organ described as a hierarchy of clocks.

## Why a gut belongs in a book about a sprint

The connection is indirect, and the repository does not draw it. As background: the gut is the organ that a sprinter's training most constrains and most depends on. Every gram of glycogen in the muscles that the previous chapters followed into glycolysis was first absorbed through the intestine. The timing of meals before competition is a standing preoccupation of sprint coaching. Maximal effort itself redirects blood away from the viscera, the regime the previous chapter tabulated as hepatic and splanchnic flow falling to a fifth of rest. The bacteria in the large intestine live downstream of all of it. They are fed when the athlete eats, starved when the athlete fasts, and perfused or not according to how hard the athlete is working.

Hippodrome's contribution is a vocabulary in which that dependence can be stated: not "which bacteria does the sprinter carry" but "are the gut's rhythms locked to the sprinter's". It is the vocabulary of mekaneck's 400 m paper, rhythms referenced to a master clock, transposed from the heart to the host's day.

## Health as synchrony, not census

The usual description of a gut microbiome is a table of abundances: so much *Bacteroides*, so much *Faecalibacterium*, a diversity index, a comparison with a reference population. Hippodrome's README sets that aside in its first paragraph. It describes the microbiome as oscillating on five temporal scales. They are cellular metabolism ($T_1\sim10^{-1}$ to $10^1$ hours), population growth ($10^0$ to $10^2$ hours) and community dynamics ($10^1$ to $10^3$ hours). The last two are the host's circadian rhythm (24 hours) and environmental variation ($10^2$ to $10^4$ hours). The README then states the framework's central claim: "microbiome stability emerges from synchronized coupling relationships rather than specific taxonomic compositions".[^abstract]

The claim has a definite mathematical form. If each scale is described by a signal $m_i(t)$, the coupling between two scales at lag $\tau$ is their normalised cross-correlation,

$$
C_{ij}(\tau) = \frac1T\int\frac{\big(m_i(t)-\bar m_i\big)\big(m_j(t+\tau)-\bar m_j\big)}{\sigma_i\sigma_j}\,dt,
$$

and dysbiosis is the condition in which the weakest coupling in the hierarchy falls below what noise allows to be detected at a minimum signal-to-noise ratio (SNR),

$$
\min_{i,j}|C_{ij}(t)| < C_{\mathrm{crit}} = \frac{\sigma_{\mathrm{noise}}}{\mathrm{SNR}_{\min}}.
$$

The paper calls this the dysbiosis theorem.[^theorem] Read physically, it says that a gut does not become ill when a particular species disappears but when its clocks stop keeping time with one another. The clocks fall out of step when bacterial metabolism no longer follows the host's day, or when community turnover no longer follows the diet's week.

## The clock inside a bacterium

The innermost scale is the cell, and the repository's model of it is two coupled equations, one for ATP and one for biomass, driven by an eight-hour growth cycle:[^cmo]

$$
\frac{d[\mathrm{ATP}]}{dt} = v_{\mathrm{synth}} - k_{\mathrm{cons}}[\mathrm{ATP}] - \alpha_1\cos(\omega t+\phi_1),\qquad
\frac{d[B]}{dt} = \mu[\mathrm{ATP}] - \delta[B] + \beta_1\sin(\omega t+\phi_1).
$$

ATP is made at a constant rate $v_{\mathrm{synth}} = 1.0$ and consumed in proportion to its own level at $k_{\mathrm{cons}} = 0.3$ per hour. It is perturbed by a periodic demand of amplitude $\alpha_1 = 0.2$ with angular frequency $\omega = 2\pi/8$ per hour. Biomass grows in proportion to ATP with efficiency $\mu = 0.5$, decays at $\delta = 0.1$ per hour and receives its own periodic term of amplitude $\beta_1 = 0.15$. The module starts both from low values, [ATP] = 1.0 and biomass 0.5, and integrates for 24 hours.

The model is the same idea nebuchadnezzar began with, transposed to a bacterium: growth is paid for in ATP, so the biomass equation is driven by the ATP equation. The README reports three numbers from the run: an ATP amplitude of 1.284 µM, a biomass amplitude of 7.072 and a coupling strength between them of $r = 0.826$.[^readmenums] A pure-Python reimplementation for this chapter, with fourth-order Runge–Kutta on the same 1,000 points, reproduces them: a half-range of 1.2839 for ATP, 7.0719 for biomass and a Pearson correlation of 0.8257.

```image
{"src": "13-cellular-metabolic.png", "alt": "Four panels: ATP and biomass over 24 hours, with ATP rising from 1 to about 3 and oscillating while biomass climbs to about 14.6; a phase-space trajectory of biomass against ATP; the first five hours under three stress conditions; and the model's equations with the results ATP amplitude 1.284, biomass amplitude 7.072, coupling strength 0.826.", "caption": "Hippodrome's own figure of the cellular oscillator (docs/hippodrome/figures/cellular_metabolic.png): ATP and biomass over a day, the trajectory in the ATP–biomass plane, three stress conditions over the first five hours, and the reported numbers."}
```

The reproduction also shows what the numbers measure. The "amplitude" is half the difference between the largest and smallest values in the 24-hour window. In that window ATP climbs from its starting value of 1.0 toward the level at which synthesis and consumption balance, $v/k = 3.33$. Most of the 1.284 is that climb. The periodic part can be computed exactly, because the ATP equation is linear: a sinusoidal demand of amplitude $\alpha_1$ acting on a first-order system with rate constant $k$ produces an oscillation of amplitude

$$
\frac{\alpha_1}{\sqrt{k^2+\omega^2}} = \frac{0.2}{\sqrt{0.09+0.617}} \approx 0.24,
$$

lagging the forcing by $\arctan(\omega/k)$, about 71°. Biomass has the same structure one level up: it relaxes toward $\mu[\mathrm{ATP}]/\delta\approx16.7$ with a time constant of ten hours. The slow relaxation is why it rises steadily through the whole first day and why it is so strongly correlated with ATP there. Both are climbing.

```chart
{"caption": "Hippodrome's ATP–biomass oscillator, recomputed from the module's equations and parameters for 72 hours. The first 24 hours are the repository's window; the run started at the steady state shows the oscillation without the start-up climb (half-range 0.25 against 1.28). Click '24 to 72 h' to see every scenario settle onto its cycle; brush the time histogram over the first hours to see that the 'amplitude' is mostly transient. The phase portrait spirals into a closed loop once the transient has gone.",
 "spec": {"version": "spectacular/v0", "data": {"url": "13-atp-biomass.csv"},
  "fields": {"scenario": {"type": "nominal", "domain": ["normal (repository)", "nutrient stress", "high energy", "normal, started at steady state"], "palette": ["#264653", "#e76f51", "#2a9d8f", "#9b5de5"]},
             "window": {"type": "nominal"},
             "t_h": {"type": "quantitative", "title": "time (h)"}, "ATP": {"type": "quantitative", "title": "[ATP] (model units)"},
             "biomass": {"type": "quantitative", "title": "biomass (model units)"}},
  "layout": {"columns": 2},
  "views": [{"id": "atp", "type": "scatter", "title": "ATP over three days", "x": "t_h", "y": "ATP", "color": "scenario", "pointSize": 2},
            {"id": "pp", "type": "scatter", "title": "Phase portrait", "x": "ATP", "y": "biomass", "color": "scenario", "pointSize": 2},
            {"id": "t", "type": "histogram", "title": "Time", "field": "t_h", "bins": 144},
            {"id": "sc", "type": "bars", "title": "Scenario", "field": "scenario"},
            {"id": "w", "type": "bars", "title": "Window", "field": "window", "span": 2}]}}
```

```aside The cellular oscillator, solved exactly
Because both equations are linear with constant coefficients, the module's system has a closed-form solution. Write $A^\ast = v/k$ and $\Omega = \sqrt{k^2+\omega^2}$, $\theta = \arctan(\omega/k)$. With $\phi_1 = 0$,

$$A(t) = A^\ast + \Big(A_0 - A^\ast + \tfrac{\alpha_1k}{\Omega^2}\Big)e^{-kt} - \frac{\alpha_1}{\Omega}\cos(\omega t-\theta).$$

The first term is the level synthesis and consumption agree on ($3.33$); the second is the start-up transient, decaying with time constant $1/k = 3.3$ h; the third is the steady oscillation, amplitude $0.24$, lagging the demand by $69^\circ$.

Biomass is driven by $A(t)$ and by its own sinusoid. Its steady level is $B^\ast = \mu A^\ast/\delta = 16.7$, approached with time constant $1/\delta = 10$ h. Its periodic part is the sum of two responses at the same frequency, one from the ATP oscillation filtered a second time (gain $\mu/\sqrt{\delta^2+\omega^2}$) and one from $\beta_1$ directly (gain $1/\sqrt{\delta^2+\omega^2}$), which partly cancel or reinforce according to their phases.

Over a window that contains the transient, the Pearson correlation between $A$ and $B$ is dominated by the two exponential climbs, which move together; over a window that contains only the cycle, it measures the phase relation of two sinusoids, $\cos$ of their phase difference. The run started at the steady state gives 0.73 over 24 hours, the repository's run 0.83.
```

The module also runs three conditions: normal ($v_{\mathrm{synth}} = 1.0$, $\alpha_1 = 0.2$), nutrient stress (0.6 and 0.4: less synthesis, more perturbation) and high energy (1.5 and 0.1). Over the repository's 24-hour window they give ATP half-ranges of 0.76, 1.28 and 2.06 and correlations with biomass of 0.59, 0.83 and 0.85. The ordering is the one the framework expects, a stressed cell being both poorer and less tightly coupled. The slider of the figure shows how much of each number belongs to the day the cell spends recovering from its starting state.

## Populations and communities

The two scales above the cell are written down in the module docstrings as equations but not implemented. The population scale is a competitive Lotka–Volterra model, each species growing logistically toward a shared carrying capacity $K$, suppressed by the others through competition coefficients $\alpha_{ij}$ and forced by an oscillating resource supply:[^lv]

$$
\frac{dN_i}{dt} = r_iN_i\Big(1-\frac{\sum_jN_j}{K}\Big)-\sum_{j\ne i}\alpha_{ij}N_iN_j+\epsilon_i\cos(\omega_{\mathrm{res}}t+\psi_i).
$$

The community scale is linear. Each functional module $M_i$ grows or decays at rate $g_i$, is driven by the host's circadian rhythm with phase $\phi_{\mathrm{host}}$, is coupled to the others through $a_{ij}$ and is subject to noise $\xi_i$:

$$
\frac{dM_i}{dt} = g_iM_i+h_i\cos(\omega_{\mathrm{circ}}t+\phi_{\mathrm{host}})+\sum_{j\ne i}a_{ij}M_j+\xi_i(t).
$$

Both are standard forms, and both carry well-known behaviour that the framework builds on. Without forcing, competitive Lotka–Volterra dynamics tend toward competitive exclusion. When two species draw on the same resource and each suppresses the other more than itself, one of them is driven out. Coexistence requires that each species limit its own growth more strongly than it limits its competitor's. A periodic resource supply changes that arithmetic. When the resource arrives in pulses, a species that grows fast in the flush and one that survives the famine can both persist, because neither condition lasts long enough for exclusion to complete. In ecology this is one of the classical routes to diversity, the "paradox of the plankton" resolved by time rather than space. In a gut, as background, the pulses are meals, and the host's eating and fasting cycle is the clock that sets them.

The community equation is a linear system driven at the circadian frequency. A linear system driven periodically settles into oscillation at the driving frequency, with an amplitude and a phase set by its own rates. If the coupling matrix $a_{ij}$ lets modules exchange signal, they settle into a common phase relation with the host. That is the precise sense in which the framework says a healthy community is "synchronised": not that its members oscillate identically, but that each holds a fixed phase relative to the day. What the framework adds to the two standard forms is the claim that the forcing terms, resource pulses from meals and the host's daily cycle, are what keep the five scales in step. It also claims that the coupling terms $\alpha_{ij}$ and $a_{ij}$ are where dysbiosis acts.

## Coupling, measured on synthetic signals

The README gives healthy reference values for the coupling between adjacent scales: cellular to population $0.67\pm0.12$, population to community $0.72\pm0.09$, community to host $0.84\pm0.06$ and host to environment $0.59\pm0.15$. In the coupling module these values enter as the amplitudes of five synthetic signals generated over one week. The cellular signal is a sine of period 8 hours, and the population signal is $0.67$ times the same sine plus a 24-hour component of 0.33. The community signal is $0.72$ times a 48-hour sine, the host $0.84$ times a 24-hour sine and the environment $0.59$ times a 168-hour sine. Each carries Gaussian noise of standard deviation 0.1.[^coupling] The module then computes the absolute correlation between each adjacent pair.

```chart
{"caption": "The five synthetic scale signals of hippodrome's coupling module over one week (recomputed with a fixed seed), stacked for visibility. Click a scale to isolate it; brush the hour-of-day histogram around noon to see which scales return to the same phase every day (cellular, population and host, whose periods divide 24 h) and which do not (community at 48 h, environment at 168 h).",
 "spec": {"version": "spectacular/v0", "data": {"url": "13-signals.csv"},
  "fields": {"scale": {"type": "nominal", "domain": ["cellular (8 h)", "population (8 h + 24 h)", "community (48 h)", "host (24 h)", "environment (168 h)"]},
             "t_h": {"type": "quantitative", "title": "time (h)"}, "stacked": {"type": "quantitative", "title": "signal, stacked"},
             "hour_of_day": {"type": "quantitative", "title": "hour of day"}, "value": {"type": "quantitative", "title": "signal"}},
  "layout": {"columns": 2},
  "views": [{"id": "sig", "type": "scatter", "title": "One week of five scales", "x": "t_h", "y": "stacked", "color": "scale", "pointSize": 2, "span": 2, "height": 340},
            {"id": "sc", "type": "bars", "title": "Scale", "field": "scale"},
            {"id": "hod", "type": "histogram", "title": "Hour of day", "field": "hour_of_day", "bins": 48},
            {"id": "v", "type": "histogram", "title": "Signal value", "field": "value", "bins": 60, "span": 2}]}}
```

Computed the way the module computes it, the correlation between the cellular and population signals is 0.87, because they share the 8-hour component. The other three adjacent pairs come out near zero (0.005 to 0.010 in the seeded run), because sinusoids of different periods are orthogonal over a whole week. The healthy standards, in other words, are inputs to the synthetic signals rather than outputs of a measurement. The module demonstrates the computation that a real time series of the five scales would be put through. That series would be sampled from one gut at hourly resolution for a week across metabolism, populations, community function, host physiology and environment. It is a measurement that does not yet exist, and it is what the framework would need to test its theorem.

The arithmetic of the module's signals also shows where the critical coupling of the dysbiosis theorem comes from. Take two signals that share a component, $x = a\sin\omega t + n_1$ and $y = b\sin\omega t + c\sin\omega' t + n_2$. Here $y$ also carries a component $c$ at another frequency, and both carry independent noise of standard deviation $\sigma$. Over many cycles their correlation is

$$
C = \frac{ab/2}{\sqrt{\big(a^2/2+\sigma^2\big)\big(b^2/2+c^2/2+\sigma^2\big)}},
$$

which is 1 when $c$ and the noise vanish and falls toward zero as the shared amplitudes shrink toward the rest. For the module's cellular and population signals, $a = 1$, $b = 0.67$, an unshared 24-hour component $c = 0.33$ and $\sigma = 0.1$, the formula gives 0.873, the value the seeded run measures. A coupling is detectable only when it stands above what noise alone produces over the record's length; with $N$ effectively independent samples, chance correlations have a spread of about $1/\sqrt N$. That is the content of $C_{\mathrm{crit}} = \sigma_{\mathrm{noise}}/\mathrm{SNR}_{\min}$: below it, a weakened coupling and a broken one cannot be told apart. The theorem says that dysbiosis is the state in which some link of the hierarchy has crossed into that region. Its consequence for measurement is that longer and less noisy records lower the threshold at which decoupling can be seen.

The choice of lag matters as much as the choice of pair. Two clocks can be tightly coupled with a fixed delay between them, for example a bacterial population that peaks four hours after a meal. Their zero-lag correlation can then be small or even negative while the coupling is perfect. The framework's definition includes the lag $\tau$ for that reason, and a measurement would take the maximum of $|C_{ij}(\tau)|$ over $\tau$ rather than its value at zero. The module evaluates the zero-lag value.

## A score for dysbiosis

From couplings the framework builds a single number. The dysbiosis score weighs each pair's departure from its healthy value,[^score]

$$
D = \sum_{ij}w_{ij}\left|1-\frac{C_{ij}^{\mathrm{patient}}}{C_{ij}^{\mathrm{healthy}}}\right|,
$$

with clinical weights 0.25 for cellular–population, 0.30 for population–community, 0.35 for community–host and 0.10 for host–environment. The weights sum to one, so a patient whose couplings have all collapsed to zero scores 1 and a healthy one scores 0. The heaviest weight falls on the coupling between the microbial community and the host, which is where the framework places the clinical consequences.

The biomarker module simulates patients at four levels of a dysbiosis parameter $d$: 0, 0.3, 0.6 and 0.9. It scales each healthy coupling by $1-d\,U$, with $U$ drawn uniformly between 0.5 and 1, and adds noise of standard deviation $0.1\,d$, floored at 0.1. It runs once, without a fixed seed, and the README reports that run: 0 for healthy, 0.216 for mild, 0.415 for moderate and 0.619 for severe dysbiosis. The couplings of the severe patient are 0.447, 0.304, 0.100 and 0.274.[^readmescore] The expected score at level $d$ is $0.75\,d$, because the mean of $U$ is 0.75 and the weights sum to one, which places the README's run where it should be. The figure repeats the simulation 300 times per level.

```chart
{"caption": "Hippodrome's dysbiosis score, simulated 300 times per severity with the biomarker module's own patient model (fixed seed). The README's single run (0.216, 0.415, 0.619) falls inside each cloud; the mean is close to 0.75 × the dysbiosis parameter. Brush the score histogram between 0.34 and 0.41 to see that only moderate patients land there; the scatter shows how the community–host coupling, weighted most heavily, carries the score.",
 "spec": {"version": "spectacular/v0", "data": {"url": "13-dysbiosis.csv"},
  "fields": {"severity": {"type": "nominal", "domain": ["healthy", "mild", "moderate", "severe"], "palette": ["#2a9d8f", "#e9c46a", "#f4a261", "#e63946"]},
             "score": {"type": "quantitative", "title": "dysbiosis score D"},
             "C_community_host": {"type": "quantitative", "title": "community–host coupling"},
             "C_population_community": {"type": "quantitative", "title": "population–community coupling"}},
  "layout": {"columns": 2},
  "views": [{"id": "d", "type": "histogram", "title": "Score", "field": "score", "bins": 60},
            {"id": "sev", "type": "strip", "title": "Score by severity", "x": "score", "y": "severity", "pointSize": 3},
            {"id": "ch", "type": "scatter", "title": "Community–host coupling against score", "x": "C_community_host", "y": "score", "color": "severity", "pointSize": 3},
            {"id": "s", "type": "bars", "title": "Severity", "field": "severity"}]}}
```

The slope of 0.75 follows from the patient model. Each coupling is its healthy value scaled by $1-dU$, so its relative departure $|1-C/C_{\mathrm{healthy}}|$ is $dU$ before noise. The draw $U$ is uniform between 0.5 and 1, with mean 0.75, and because the weights sum to one the score inherits that mean, $\mathbb{E}[D]\approx0.75\,d$. The simulation gives 0.224, 0.448 and 0.658 for $d$ = 0.3, 0.6 and 0.9, against 0.225, 0.45 and 0.675 from the formula. The small shortfall at the severe end comes from the floor: a coupling cannot fall below 0.1. The largest possible departure of the community–host link is $1-0.1/0.84 = 0.88$ and of the host–environment link $1-0.1/0.59 = 0.83$, and the most disrupted patients press against those ceilings. The spread of each cloud has two sources, the uniform draw, which alone gives a standard deviation of $d/\sqrt{48}$ for each pair, and the noise, which grows with $d$ by construction. Both make the clouds widen with severity: in these 300 patients per level, mild and moderate overlap only between 0.29 and 0.33, moderate and severe over the wider band from 0.41 to 0.62.

Read geometrically, $D$ is a weighted distance in the four-dimensional space of couplings, measured from the healthy point along each axis separately and added: a weighted $\ell_1$ norm of the relative departures. The choice of norm has a consequence the framework's weighting makes explicit. A patient with one link fully broken and the others intact scores the weight of that link, at most 0.35; a patient with every link weakened by a third scores a third. Under this score, diffuse weakening and a single break of the heaviest link are equally severe.

## Evidence networks and the absence of a boundary

The framework's clinical layer is an "evidence network" that combines five monitored quantities into a composite state for one person, $S_{\mathrm{ind}}(t) = \sum_iw_iM_i(t)$. The weights are 0.30 for diversity, 0.25 for stability, 0.20 for metabolic activity, 0.15 for immune coordination and 0.10 for environmental adaptation.[^evidence] The module generates thirty days of synthetic monitoring for a healthy and a disease state, the healthy diversity signal for instance as $0.8+0.1\sin(2\pi t/7)$ plus noise, with a weekly rhythm. The README reports composite scores of $0.835\pm0.12$ for health and $0.391\pm0.18$ for dysbiosis.

Health in this layer is not a class but a neighbourhood. A person is in health when their evidence network stays within a tolerance $\delta = 0.15$ of an optimal community profile. One of the repository's manuscripts draws the consequence in its argument: a health system based on maintaining the microbiome's state rather than on treating disease. The system is built, in its words, on "the fundamental insight that 'there is no boundary' between health and illness". A state-transition algorithm the repository calls "Moon Landing" moves between Crohn's disease, ulcerative colitis and control states by logarithmic decay with an oscillatory correction. The README attributes to it a speedup of 144,765 times over a Markov decision process, 0.01 s against 1,447.6 s.[^moon]

The name describes the idea. A spacecraft's descent is not planned by enumerating every trajectory through every state; it is steered by repeatedly correcting toward a target, with each correction smaller than the last. The algorithm treats a patient's movement between disease states the same way. Rather than solving a decision process over all states and actions, it takes the distance to the target state and reduces it by a logarithmically decaying step. An oscillatory correction is switched on in its configuration. The README lists it as O(log n) state navigation, against the cost of solving a decision process over the whole space, which is where its speedup comes from. In the framework's language, the evidence network is navigated toward equivalence with the community's goal profile, and the "landing" is entry into the $\delta$-neighbourhood that defines health.

## The data that were there for a day

Most of hippodrome's modules generate their own signals. Real data were in the repository, briefly. The commit of 30 September 2025 titled "ibd experiments" added the Borenstein lab's *Curated Gut Microbiome Metabolome Data Resource*, an MIT-licensed collection of fourteen published studies processed to a common format. A commit later the same day removed the datasets from tracking.[^franzosa] The files remain readable on GitHub at that commit. The coupling module's default data path still points at them.

One of those studies is Franzosa and colleagues' 2019 cohort of inflammatory bowel disease, published in *Nature Microbiology*: 220 stool samples, 88 from people with Crohn's disease, 76 with ulcerative colitis and 56 controls. Each sample has relative abundances over 11,720 bacterial genera in the Genome Taxonomy Database (GTDB) taxonomy, metabolite profiles, and clinical fields including faecal calprotectin, a marker of intestinal inflammation. The repository held these data but never ran its coupling model on them; a single stool sample per person is a snapshot, and the framework's quantities are time series. The figure below is computed for this book from the committed files, as a picture of what a census of the gut looks like next to the framework's clocks.

```chart
{"caption": "The FRANZOSA_IBD_2019 cohort as committed to hippodrome in 49ed2b5 (Borenstein lab resource, MIT licence): one point per stool sample, summarised for this chapter. Shannon diversity over genera is lower in Crohn's disease (median 3.09) than in controls (3.73), with ulcerative colitis between (3.44). Click 'CD' and look at the calprotectin histogram move right; brush high Proteobacteria shares and see which group they come from. Calprotectin is missing for some samples.",
 "spec": {"version": "spectacular/v0", "data": {"url": "13-franzosa.csv"},
  "fields": {"group": {"type": "nominal", "domain": ["Control", "UC", "CD"], "palette": ["#2a9d8f", "#e9c46a", "#e63946"]},
             "shannon": {"type": "quantitative", "title": "Shannon diversity (genera)"},
             "genera_detected": {"type": "quantitative", "title": "genera above 0.01 %"},
             "Firmicutes": {"type": "quantitative", "title": "Firmicutes share"}, "Bacteroidota": {"type": "quantitative", "title": "Bacteroidota share"},
             "Proteobacteria": {"type": "quantitative", "title": "Proteobacteria share"},
             "calprotectin": {"type": "quantitative", "title": "faecal calprotectin"},
             "antibiotic": {"type": "nominal"}},
  "layout": {"columns": 2},
  "views": [{"id": "sh", "type": "strip", "title": "Diversity by group", "x": "shannon", "y": "group", "pointSize": 5},
            {"id": "fb", "type": "scatter", "title": "Firmicutes against Bacteroidota", "x": "Bacteroidota", "y": "Firmicutes", "color": "group", "pointSize": 5},
            {"id": "rich", "type": "scatter", "title": "Richness against diversity", "x": "genera_detected", "y": "shannon", "color": "group", "pointSize": 5},
            {"id": "pro", "type": "histogram", "title": "Proteobacteria share", "field": "Proteobacteria", "bins": 40},
            {"id": "cal", "type": "histogram", "title": "Faecal calprotectin", "field": "calprotectin", "bins": 40},
            {"id": "g", "type": "bars", "title": "Group", "field": "group"}]}}
```

The medians tell a familiar story from the literature. In Crohn's disease the gut is less diverse (a median of 153 genera above 0.01 % against 209 in controls) and Proteobacteria are more abundant (a median share of 1.5 % against 0.5 %). Calprotectin is high too (median 145 against 18 in controls, where measured). The census separates the groups on average and overlaps them heavily sample by sample. Hippodrome's wager is that the separation would be sharper in time than in composition: that a diseased gut is one whose clocks have come apart, and that the snapshot only sees the residue of that.

```aside Reading the three measures
Shannon diversity, computed here over the genera of each sample, is $H = -\sum_ip_i\ln p_i$, where $p_i$ is the relative abundance of genus $i$. It is zero for a community of one genus and $\ln S$ for $S$ genera in equal shares, so $e^H$ reads as an effective number of equally common genera: a median $H$ of 3.73 in the controls corresponds to about 42, of 3.09 in Crohn's disease to about 22. The count of detected genera, by contrast, weighs a genus at 0.02 % the same as one at 20 %, and in this cohort it separates the groups slightly less well than diversity does: computed here, the probability that a control sample exceeds a Crohn's sample is 0.85 by genera and 0.87 by diversity, and against colitis 0.62 and 0.68. Calprotectin, as background, is a calcium- and zinc-binding protein abundant in neutrophils; its concentration in stool is a routine clinical marker of intestinal inflammation, not of the microbes themselves. It is measured in only part of the cohort (42, 65 and 46 samples in controls, Crohn's disease and colitis), so its strip has fewer points than the others.
```

The three measures are snapshots of different things, and their overlap in the figure is the point the framework makes against census-based diagnosis. As background, a gut can lose diversity without inflammation, after a course of antibiotics for example, and can be inflamed while keeping most of its genera. Neither picture contains the time axis on which hippodrome's theorem is stated. The framework's prediction for a cohort like this one is therefore not that one of these columns should separate the groups better. It is that a longitudinal record from each person, sampled often enough to resolve daily and meal-driven rhythms, should separate them where the snapshot cannot. The cohort shows what the census can do; the coupling theorem names the measurement that would be needed to do better.

## Counting categories instead of molecules

In October 2025 the repository's main publication took a different route to the same goal: reading the health of the gut without sampling it. *Indirect Microbial Health Sensing Through Categorical State Counting: A Zero-Backaction Measurement Framework* proposes that host health is a function of the microbiome's categorical state, $\text{Host Health} = \Phi(\text{Microbiome Categorical State})$. It also proposes that this state can be counted from outside, from skin temperature oscillations and cellular electrical measurements, without disturbing it.[^pub]

The paper builds on the partition structure that recurs across the programme. A system resolved to depth $N$ has

$$
G_N = \sum_{n=1}^N2n^2 = \frac{N(N+1)(2N+1)}{3}
$$

distinguishable states, the same $2n^2$ capacity as nebuchadnezzar's 2026 papers; at $N = 15$ that is 2,480 states, which the first experiment enumerates exactly. The capacity $2n^2$ is the count of states in the $n$-th shell of the hydrogen atom. The corpus takes it as the general count of distinguishable sub-regions at depth $n$ of any bounded phase space. Entropy in this picture is counted, not integrated: a system of $M$ independent categorical dimensions, each resolved into $n$ classes, has $S = k_BM\ln n$. The paper calls it its triple entropy because the same expression arises from three readings of the state space: oscillatory, categorical and partition-based. The first experiment checks the three to a relative error of $3.4\times10^{-16}$.

Three results are derived. Categorical observables commute with physical ones, so counting them exerts no back-action. Heat fluctuations and the production of categorical entropy decouple. Failures of counting at the boundaries between categories, detected as phase decorrelation, encode the health signature. Five mechanisms are said to multiply the temporal resolution of the count: ternary encoding $(3/2)^{20}\approx10^{3.52}$, multimodal synthesis $10^5$, harmonic coincidence $10^3$, Poincaré recurrence $10^{66}$ and continuous refinement $e^{100}\approx10^{43.4}$, a product of $10^{120.95}$.

The reasoning behind the first two gives the flavour of the argument. Encoding a measurement in base three rather than base two packs $\log_23\approx1.58$ bits into each digit, so twenty ternary digits distinguish $(3/2)^{20}$ times as many states as twenty binary ones. Combining independent measurement modalities multiplies resolution through their cross-correlations. The paper gives $N^{K/2}\binom{K}{2}^{1/2}$ for $K$ modalities of $N$ channels each, and five modalities of a thousand channels give its five decades. The abstract names skin temperature oscillations and cellular electrical measurements as the signals it has in mind. Among the predictions the paper lists for testing is that the categorical time resolution does not depend on temperature, $\partial\delta t_{\text{cat}}/\partial T = 0$, because it is set by counting rather than by thermal motion. The commutation result is what makes the scheme a measurement rather than an intervention: if counting categories commutes with every physical observable, reading the gut's state from the skin does not change it.

The quantity the paper proposes as a discriminator is categorical richness, with post-translational modification (PTM) among its factors,

$$
R(X) = \log_2\delta(X) + \log_2N_{\mathrm{down}}(X),\qquad \delta\approx N_{\mathrm{isoforms}}\,N_{\mathrm{conf}}\,N_{\mathrm{PTM}},\quad N_{\mathrm{conf}} = e^{S_{\mathrm{conf}}/k_B},\quad N_{\mathrm{PTM}} = 2^{N_{\mathrm{sites}}},
$$

a count of how many equivalent molecular configurations a system can take (isoforms, conformations, patterns of post-translational modification) and how many downstream processes it feeds. Healthy states are predicted to fall below $R\approx10^{4.5}$ and dysbiotic ones above $10^5$, and the paper states its own test: classification at that threshold "should exceed 90% sensitivity and specificity".

## Six experiments, reported as they came out

The publication's validation suite ran six experiments on simulated data and committed their summaries.[^exps] The partition count was exact at every depth. The correlation between heat fluctuations and categorical entropy averaged 0.0005 (maximum 0.034), and the second law held on every trajectory. The five enhancement factors multiplied to $10^{120.95}$ within a relative error of $10^{-5}$.

The discrimination experiment drew richness values for simulated healthy and dysbiotic systems, which separated with $\log_{10}R$ of $3.82\pm0.50$ and $5.09\pm0.59$. At the threshold of $10^{4.5}$ the mean sensitivity was 0.840 and the specificity 0.918, with an area under the receiver operating characteristic (ROC) curve of 0.947. The summary records the result honestly against the paper's own target: `"validated": false`, because sensitivity did not reach 90 %. A further experiment on a network of 30 oscillators found the same number of counting boundaries and nearly the same coherence in healthy and dysbiotic simulations (0.143 against 0.147), and recorded `separation_significant: false`. The zero-back-action test passed for the measured physical quantities (maximum relative change $1.1\times10^{-10}$), while the commutation test did not: a quarter of its correlations were significant, and it too is marked `validated: false`.

```chart
{"caption": "Categorical richness as the publication's discrimination experiment simulated it (publication/data/exp4_richness_components.csv, 1,000 systems). Brush the histogram above log₁₀ R = 4.5 to select everything the threshold would call dysbiotic, and read off how many healthy systems fall there; click a state to see which components (post-translational modification sites, isoforms) drive its richness.",
 "spec": {"version": "spectacular/v0", "data": {"url": "13-richness.csv"},
  "fields": {"state": {"type": "nominal", "palette": {"healthy": "#2a9d8f", "dysbiotic": "#e63946"}},
             "log10_R": {"type": "quantitative", "title": "log₁₀ categorical richness"},
             "ptm_sites": {"type": "quantitative", "title": "PTM sites"}, "isoforms": {"type": "quantitative", "title": "isoforms"},
             "pathways": {"type": "quantitative", "title": "downstream pathways"}},
  "layout": {"columns": 2},
  "views": [{"id": "r", "type": "histogram", "title": "Richness", "field": "log10_R", "bins": 60},
            {"id": "st", "type": "strip", "title": "Richness by state", "x": "log10_R", "y": "state", "pointSize": 3},
            {"id": "ptm", "type": "scatter", "title": "PTM sites against richness", "x": "ptm_sites", "y": "log10_R", "color": "state", "pointSize": 4},
            {"id": "s", "type": "bars", "title": "State", "field": "state"}]}}
```

The summary statistics alone reproduce the classification. Suppose healthy and dysbiotic $\log_{10}R$ are normal with the reported means and spreads. The fraction of dysbiotic systems above 4.5 is then $1-\Phi\big((4.5-5.09)/0.59\big) = 0.841$, and the fraction of healthy systems below it is $\Phi\big((4.5-3.82)/0.50\big) = 0.913$. Both match the simulated 0.840 and 0.918. The last figure sets the repository's ROC curve beside the one these two Gaussians imply.

```chart
{"caption": "Sweeping the richness threshold: the publication's committed ROC curve (exp4_roc_curve.csv) and the curve implied by two Gaussians with the summary's means and spreads, computed here. The two agree, so the experiment's sensitivity of 0.84 at 10^4.5 is a property of the simulated distributions' overlap. Brush thresholds between 4 and 5 in the right panel to see the trade-off the paper's 90 % target sits on.",
 "spec": {"version": "spectacular/v0", "data": {"url": "13-threshold.csv"},
  "fields": {"source": {"type": "nominal", "palette": ["#264653", "#e76f51"]},
             "FPR": {"type": "quantitative", "title": "false positive rate"}, "TPR": {"type": "quantitative", "title": "true positive rate (sensitivity)"},
             "log10_threshold": {"type": "quantitative", "title": "log₁₀ threshold"}},
  "layout": {"columns": 2},
  "views": [{"id": "roc", "type": "scatter", "title": "ROC", "x": "FPR", "y": "TPR", "color": "source", "pointSize": 4},
            {"id": "th", "type": "scatter", "title": "Sensitivity against threshold", "x": "log10_threshold", "y": "TPR", "color": "source", "pointSize": 4},
            {"id": "src", "type": "bars", "title": "Source", "field": "source", "span": 2}]}}
```

## Disease as a broken rhythm

The repository's last commit, on 20 February 2026, added a long manuscript on the equations of state of disease, 3,878 lines in fourteen sections. Its title is *On the Consequences of Oscillatory Geometric Partitioning: Mathematical Principles of Pathological Dynamics in Bounded Phase Space*.[^disease] It extends the picture from the gut to the host. A genome–membrane circuit is given a resistance of $10^6$ Ω and a capacitance of $10^{-12}$ F, a time constant of one microsecond. Healthy cells hold volume, pH and ATP in synchrony within ±2 %, ±0.1 and ±10 %. The major histocompatibility complex is treated as a categorical aperture that passes self (richness above $10^5$) and stops non-self (below $10^4$). The variable–diversity–joining (VDJ) recombination of antibodies offers about $3^8$ combinations. Therapy, in the manuscript's language, is the restoration of phase locking: the same idea as mekaneck's drugs moving a system across a Kuramoto threshold, written for disease in general.

The synchrony condition is the most concrete of these claims and the easiest to picture. A cell growing through its cycle must increase its volume, keep its internal pH and keep its ATP concentration in step, because each depends on the others. Volume growth dilutes ATP, ATP hydrolysis releases protons, and pH sets the activity of the enzymes that make ATP. The manuscript treats the three as coupled oscillators whose phase relation defines a healthy cycle. It treats pathology as the loss of that relation: a cell whose volume runs ahead of its energy supply, or whose pH drifts out of the window its enzymes tolerate. It is hippodrome's five clocks again, at the scale of a single host cell, and nebuchadnezzar's energy charge again, now as one of three hands on a dial.

## What came after

Hippodrome's successor is a separate repository on the University of Greifswald's forge, `dcat-ap-plus-microbiology`, with 51 commits by 23 November 2026 and a release on the Python Package Index. The name refers to a metadata standard built on the Data Catalog Vocabulary application profile (DCAT-AP): DCAT-AP Providing additional Links to Use-case Specific context (DCAT-AP-PLUS). It builds "knowledge graphs of bacterial reactions in DCAT-AP-PLUS, completed by computation rather than by a reasoner, for organisms, colonies and federations of colonies", using genome-scale metabolic models such as *Escherichia coli*'s iJO1366. It is the microbial sibling of nebuchadnezzar's circuit knowledge graph. The bacterium that hippodrome first wrote as two equations, ATP driving biomass, became a reaction network whose answers carry verdicts and whose gaps name what is missing.

That trajectory is the one the three repositories of this part of the book share. Each began in 2025 by putting a living system into equations: the cell's chemistry measured in ATP, a drug and a set of rhythms in a running body, a gut as five clocks. Each moved, by late 2026, to the question of what a computation is entitled to say when its data are absent, and answered it with types rather than numbers. The first seconds of a sprint are paid for by reactions whose direction, nebuchadnezzar found, only measured concentrations can settle. A running body clears drugs at rates that depend on where its blood is going. The oscillators in a body, in a gut, in a population of cells, lock only when their coupling clears a threshold. The race in Berlin was run by a body in which all of this was happening at once. The remaining parts of the book turn from what happened in the body to when, on the world's clock, it happened.

```repo
hippodrome nebuchadnezzar
```

[^history]: Commit history of [hippodrome](https://github.com/fullscreen-triangle/hippodrome): `eaaf4c0` "validation setup" (2025-09-29) to `9ed8362` "indirect health validation" (2026-02-20).
[^nosprint]: The README was empty in the first commit; its first content (`49ed2b5`, 2025-09-30) began "Revolutionary Microbiome Framework: Oscillatory Reality and S-Entropy Analysis"; the current README (2025-10-08) is titled "Hippodrome". None of the versions mentions sprinting, running, athletes or performance.
[^abstract]: [README.md](https://github.com/fullscreen-triangle/hippodrome/blob/HEAD/README.md), line 21; [docs/hippodrome/hippodrome-evidence-networks.tex](https://github.com/fullscreen-triangle/hippodrome/blob/HEAD/docs/hippodrome/hippodrome-evidence-networks.tex), line 57 (abstract).
[^theorem]: hippodrome-evidence-networks.tex, lines 475–485.
[^cmo]: [validation/src/oscillatory/cellular_metabolic.py](https://github.com/fullscreen-triangle/hippodrome/blob/HEAD/validation/src/oscillatory/cellular_metabolic.py), lines 1–30 (equations, parameters), 40–62 (initial values, analysis, stress conditions), 168–182 (right-hand side). The recomputation is `stories/sprint/scripts/13-gut-clocks.py`.
[^readmenums]: README.md, lines 21 and 400–408.
[^lv]: validation/src/oscillatory/population_growth.py, line 8, and oscillatory_patterns.py, line 6 (docstrings).
[^coupling]: [validation/src/navigation/coupling_strength.py](https://github.com/fullscreen-triangle/hippodrome/blob/HEAD/validation/src/navigation/coupling_strength.py#L22-L45), lines 22–45; standards at lines 4–5 and 81–84.
[^score]: [validation/src/oscillatory/biomarkers.py](https://github.com/fullscreen-triangle/hippodrome/blob/HEAD/validation/src/oscillatory/biomarkers.py#L20-L84), lines 20–37 (weights, healthy couplings), 67–84 (patient simulation, score).
[^readmescore]: README.md, lines 133–140 and 408.
[^evidence]: validation/src/observer/evidence_based_networks.py, lines 22–46; README.md, line 161; the tolerance is `delta_acceptable` in config.yaml, line 10; the quotation is docs/publication/evidence-networks.tex, line 39.
[^moon]: validation/src/navigation/moon_landing_transitions.py; README.md, lines 21 and 103.
[^franzosa]: Commit [`49ed2b5`](https://github.com/fullscreen-triangle/hippodrome/tree/49ed2b5/datasets/microbiome-metabolome-curated-data-main/microbiome-metabolome-curated-data-main) ("ibd experiments") added the resource; `18cf5a8` ("Remove large dataset files from git tracking and update gitignore") untracked it the same day. Study files: data/processed_data/FRANZOSA_IBD_2019/metadata.tsv and genera.tsv; digital object identifier (DOI) 10.1038/s41564-018-0306-4. Shannon diversity, detected genera (relative abundance above $10^{-4}$) and phylum shares (all Firmicutes subdivisions together) are computed for this chapter.
[^pub]: [publication/indirect-microbial-health-sensing.tex](https://github.com/fullscreen-triangle/hippodrome/blob/HEAD/publication/indirect-microbial-health-sensing.tex) (683 lines, 2025-10-08): partition count line 83, categorical richness lines 475–511, predicted discrimination line 554.
[^exps]: [publication/data/](https://github.com/fullscreen-triangle/hippodrome/tree/HEAD/publication/data), exp1_summary.json to exp6_summary.json; the richness and ROC figures read exp4_richness_components.csv and exp4_roc_curve.csv.
[^disease]: docs/disease_state_equations/disease-state.tex (2026-02-20).

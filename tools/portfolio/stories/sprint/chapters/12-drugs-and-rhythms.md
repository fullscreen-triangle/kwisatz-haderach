+++
title = "Drugs and rhythms in a running body"
dek = "Mekaneck started as a framework for testing drugs on a virtual brain. Its first paper measured a 400 m sprint as a set of rhythms locked to the heartbeat, its monograph followed a drug through a body at maximal effort, and its last form is an algebra for inquiries that cannot be finished."
part = "inside"
repos = ["mekaneck", "nebuchadnezzar"]
assets = [{ name = "12-muscle-panel.png", repo = "mekaneck", path = "monograph/figures/musculo-skeletal-derivation/panel3_muscle_mechanics.png" }]
+++

A running body is two kinds of machine at once. It is a chemical plant, in which substances are absorbed, carried, distributed, transformed and excreted at rates set by blood flow and by enzymes. And it is a set of clocks, the heartbeat, the breath, the stride, the rhythms of the brain, each with its own period, each capable of drifting or of falling into step with the others. The tests the sprinter behind this programme had undergone touched both: blood tests sample the chemical plant, cardiography and respiration tests read two of the clocks. What none of them could show was how the two behave together at maximal effort.

Mekaneck is the repository in which the programme took up both questions. It began on 9 December 2025 with a README that described something quite different from either. It called the project "a **pharmaceutical Maxwell demon** framework that enables **zero-simulation drug discovery** through hardware oscillation harvesting, categorical state navigation, and trans-Planckian temporal precision". Its subtitle was "Virtual Brain for Drug Testing Through Biological Oscillatory Principles".[^readme1] No version of that README, in seven revisions up to August 2026, mentions sprinting.[^nosprint] The sprint lives in the manuscripts, and it is there from the first commit: the setup commit includes a paper whose experimental section is an analysis of 400 m sprints.

This chapter follows both strands, the drug and the rhythm, through the repository's three phases: the 2025 framework, a forty-chapter monograph written in May 2026, and the residual algebra that replaced both in August 2026.

## The first framing: drug action as a demon

The 2025 README presented drug action as the work of a "biological Maxwell demon": a molecule that measures its target, acts on the measurement and resets, the reset paid for in adenosine triphosphate (ATP). It claimed "88.4% ± 6.7%" therapeutic accuracy, a cost of about 4.7 ATP per cycle, and therapeutic frequencies obtained by multiplying a drug's characteristic frequency by a pathway gain, $\omega_{\mathrm{therapeutic}} = G_{\mathrm{pathway}}\times\omega_{\mathrm{drug}}$.[^readme1] Ten validators in a sub-project called `blindhorse`, added in the following weeks, set out to check the framework's claims one by one.

The more durable content arrived with the monograph, written between 12 and 17 May 2026. It has forty chapters in nine parts, of which chapters 0 to 13 are complete and the rest are short stubs. It re-derives physiology from the same axiom as nebuchadnezzar's 2026 papers: that persistent systems occupy bounded regions of phase space admitting hierarchical partition.[^monograph] Chapter 12 is about pharmacology. Its claim is that the classical toolkit of pharmacokinetics, which textbooks present as a set of postulates fitted to data, follows from a single transport law.

## Transport as gradient flow

The chapter treats the body as a graph of compartments, plasma, liver, kidney, fat, muscle, joined by conductances. The net flux of a drug from compartment $i$ to compartment $j$ is a conductance times a potential difference, Ohm's law for molecules:[^flux]

$$
J_{ij} = G_{ij}\,(\varphi_i-\varphi_j),\qquad \varphi_i = -k_BT\ln b\cdot\mathcal D_i + c_i,
$$

where $\mathcal D_i$ is the compartment's partition depth, the framework's measure of how many distinguishable states the drug can occupy there, and $b$ the base of the partition. The transfer rate constant that follows has the form of Eyring's transition-state theory with the activation energy replaced by a depth,

$$
k_{ij} = \tau_{ij}^{-1}\exp(-\mathcal D^{\ddagger}_{ij}\ln b).
$$

Everything else is a corollary. Oral absorption is a sequence of membrane crossings, lumen to enterocyte to portal vein, each passed with probability $e^{-\mathcal D_k\ln b}$. The absorbed fraction is therefore a product, $F_{\mathrm{abs}} = \prod_k e^{-\mathcal D_k\ln b}$. Bioavailability is what survives absorption, the gut wall and the liver's first pass, $F = F_{\mathrm{abs}}(1-E_H)(1-E_G)$. The volume of distribution is the plasma volume plus every tissue volume weighted by its partition coefficient, $V_d = V_p + \sum_tV_tK_p^{(t)}$. The weighting explains how a lipophilic drug can have an apparent volume of a thousand litres in a seventy-kilogram body: it is not in a thousand litres of water, it is concentrated in fat.

```aside The pharmacokinetic toolkit, as the monograph writes it
Transfer: $J_{ij}=G_{ij}(\varphi_i-\varphi_j)$, $k_{ij}=\tau_{ij}^{-1}e^{-\mathcal D^\ddagger_{ij}\ln b}$.

Absorption and bioavailability: $F_{\mathrm{abs}}=\prod_ke^{-\mathcal D_k\ln b}$, $E_H = 1-\exp(-\sum_{k\in\mathrm{liver}}G_k\tau_{\mathrm{transit}})$, $F = F_{\mathrm{abs}}(1-E_H)(1-E_G)$.

Distribution: $K_p^{(t)} = e^{\Delta\mathcal D_{p\to t}\ln b}$, $V_d = V_p+\sum_tV_tK_p^{(t)}$.

Metabolism as a conductance: $G_{\mathrm{met}} = \dfrac{k_{\mathrm{cat}}[E]_T[D]}{RT(K_m+[D])}$.

Hepatic clearance (well-stirred liver): $\mathrm{CL}_H = Q_H\dfrac{f_u\mathrm{CL_{int}}}{Q_H+f_u\mathrm{CL_{int}}}$, with $Q_H = 90$ L/h at rest.

Renal clearance: $\mathrm{CL}_R = (f_u\,\mathrm{GFR}+\mathrm{CL_{sec}})(1-F_{\mathrm{reab}})$.

Half-life, steady state, exposure, loading: $t_{1/2} = \ln2\,V_d/\mathrm{CL_{tot}}$, $[D]_{ss} = R_0/\mathrm{CL_{tot}}$, $\mathrm{AUC} = FD/\mathrm{CL_{tot}}$, $D_{\mathrm{load}} = [D]_TV_d$.

Regime: $\mathrm{CL_{tot}}(\mathrm{regime}) = \mathrm{CL_{tot}}^{(0)}\,Q(\mathrm{regime})/Q_0$ for flow-limited drugs.
```

The equation that matters most for a running body is the one for the liver. The chapter derives the classical well-stirred model of hepatic clearance (CL) as two conductances in series, the delivery of drug by blood flow and its removal by enzymes:[^clh]

$$
\mathrm{CL}_H = Q_H\,\frac{f_u\,\mathrm{CL_{int}}}{Q_H + f_u\,\mathrm{CL_{int}}}.
$$

Here $Q_H$ is hepatic blood flow and $f_u$ the fraction of drug not bound to plasma proteins. The intrinsic clearance $\mathrm{CL_{int}}$ is the rate at which the liver's enzymes would clear the drug if delivery were unlimited. Read as a circuit, the formula is the conductance of two resistors in series, $1/\mathrm{CL}_H = 1/Q_H + 1/(f_u\mathrm{CL_{int}})$. When enzymes are slow, $f_u\mathrm{CL_{int}}\ll Q_H$, the enzyme resistance dominates and clearance is capacity-limited, $\mathrm{CL}_H\to f_u\mathrm{CL_{int}}$. When enzymes are fast, delivery dominates and clearance is flow-limited, $\mathrm{CL}_H\to Q_H = 90$ L/h: the liver removes essentially everything the blood brings it, and can clear no faster than blood arrives.

## The liver during a sprint

That ceiling is what exercise moves. Both nebuchadnezzar's pharmacokinetics paper and the monograph's chapter 12 state a regime theorem, $\mathrm{CL}(\text{regime}) = \mathrm{CL}_0\,Q(\text{regime})/Q_0$ for flow-limited drugs. Both attach a table of how cardiac output and organ flows change with the state of the circulation.[^regimes]

| Regime | Cardiac output / rest | Hepatic flow / rest | Renal flow / rest |
|---|---|---|---|
| Rest | 1.0 | 1.0 | 1.0 |
| Submaximal exercise | 1.5–2.5 | 0.5 | 0.6 |
| Maximal exercise | 4–5 | 0.2 | 0.2 |
| Compensated heart failure | 0.8–1.0 | 0.6 | 0.4 |
| Hypovolaemia | 0.6–0.8 | 0.3 | 0.2 |

At maximal effort the heart pumps four to five times its resting output, and almost all of the increase goes to working muscle and skin. The splanchnic circulation and the kidneys receive less in absolute terms than at rest, a fifth of their resting flow in the table. The monograph draws the consequence in one sentence. It reads: "During maximal exercise, hepatic clearance falls to ∼20% of the resting value—a five-fold reduction in drug elimination rate that has direct clinical implications for pharmacological interventions during intense physical activity."[^fifth] The sentence is the closest the corpus comes to pharmacokinetics in sprint running, and nebuchadnezzar's validation suite pins it with a test named `flow_limited_CL_drops_with_exercise`.

The figure computes the well-stirred liver across the table's regimes for drugs of every intrinsic clearance, from 1 to 10,000 L/h.

```chart
{"caption": "The well-stirred liver of mekaneck's chapter 12 (computed), with resting hepatic flow 90 L/h scaled by each regime's ratio. Left: clearance against the enzymes' capacity f_u·CL_int (log scale); each regime flattens onto its own ceiling. Right: clearance relative to rest. Brush the left end of the right panel (capacity-limited drugs) and see that exercise barely touches them; brush the right end (flow-limited) and every regime falls to its flow ratio, a fifth at maximal effort. Click 'maximal exercise' to isolate it.",
 "spec": {"version": "spectacular/v0", "data": {"url": "12-clearance.csv"},
  "fields": {"regime": {"type": "nominal", "domain": ["rest", "submaximal exercise", "maximal exercise", "compensated heart failure", "hypovolaemia"], "palette": ["#264653", "#e9c46a", "#e63946", "#8d99ae", "#9b5de5"]},
             "class": {"type": "nominal", "domain": ["capacity-limited (E < 0.3)", "intermediate", "flow-limited (E > 0.7)"]},
             "log10_fuCLint": {"type": "quantitative", "title": "log₁₀ f_u·CL_int (L/h)"},
             "CLH_L_per_h": {"type": "quantitative", "title": "hepatic clearance (L/h)"},
             "CL_over_rest": {"type": "quantitative", "title": "clearance / clearance at rest"},
             "extraction": {"type": "quantitative", "title": "extraction ratio E_H"}},
  "layout": {"columns": 2},
  "views": [{"id": "cl", "type": "scatter", "title": "Hepatic clearance", "x": "log10_fuCLint", "y": "CLH_L_per_h", "color": "regime"},
            {"id": "rel", "type": "scatter", "title": "Relative to rest", "x": "log10_fuCLint", "y": "CL_over_rest", "color": "regime"},
            {"id": "reg", "type": "bars", "title": "Regime", "field": "regime"},
            {"id": "cls", "type": "bars", "title": "Extraction class", "field": "class"},
            {"id": "e", "type": "histogram", "title": "Extraction ratio", "field": "extraction", "bins": 40, "span": 2}]}}
```

The figure makes a point the formula hides. Whether exercise matters to a drug depends on which resistor dominates. For a drug whose clearance is set by enzymes, the liver's reduced flow is irrelevant: the blood still brings more than the enzymes can handle. For a drug the liver extracts almost completely, clearance falls in proportion to flow. The half-life, $t_{1/2} = \ln 2\,V_d/\mathrm{CL}$, then lengthens by the inverse factor, five-fold at maximal effort if the volume of distribution is unchanged. Renal clearance falls with renal flow in the table too, so a drug cleared by the kidneys is affected the same way.

The time scale deserves a sentence, as background. A 100 m sprint lasts ten seconds, a 400 m under a minute; elimination half-lives are hours. Over a single race, plasma concentrations scarcely move whatever the liver's flow. The regime table bears on the hours around effort, on training sessions of repeated sprints, and on the period of recovery in which flow returns to the viscera. The repository's derivation is regime-by-regime and does not model those transitions in time.

Three drugs make the figure concrete. Take an unbound intrinsic clearance of 10 L/h, a drug the liver handles slowly. At rest it extracts 11 % of what passes through and clears 9.0 L/h. At maximal effort, with flow down to 18 L/h, extraction rises to 36 % because the blood lingers, and clearance falls only to 6.4 L/h, 71 % of rest. The half-life lengthens by a factor of 1.4. Take 100 L/h, a drug in the middle: extraction rises from 53 % to 85 %, clearance falls from 47 to 15 L/h, and the half-life lengthens 3.1-fold. Take 1,000 L/h, a drug extracted almost completely: extraction rises from 92 % to 98 % and clearance falls from 83 to 18 L/h. The half-life lengthens 4.7-fold, close to the factor of five the regime theorem gives for a purely flow-limited drug. The numbers are computed from the well-stirred formula with the table's hepatic flows and $Q_H = 90$ L/h at rest.

The pattern has a simple reading. The rising extraction is the liver's partial compensation: as blood moves more slowly through the organ, each passage gives the enzymes longer to act. For a slow drug that compensation almost cancels the loss of flow; for a fast drug there is nothing left to compensate with, since the liver was already taking nearly everything it was given. The regime theorem's clean factor of five is the limit of the second case, and the figure's curves are the full family between the two.

## Thirty-three tests

Nebuchadnezzar's copy of the pharmacokinetics paper carries a validation file of 33 tests, each comparing a value derived from the framework with a published one. They cover five oral bioavailabilities, two volumes of distribution, five half-lives, Michaelis–Menten saturation at four concentrations, dosing identities, hepatic clearance at both extremes, renal clearance of inulin and para-aminohippurate, and the exercise test.[^pktests] All 33 are recorded as passing, each within its own stated tolerance. The figure places the 32 numerical ones on logarithmic axes.

```chart
{"caption": "The 33 pharmacokinetic tests in nebuchadnezzar's validation file (crown-prince/publication/validation/validation_pharmacokinetics.json), predicted against observed on log₁₀ axes. One test (stereoselective metabolism) is categorical and has no point. Click 'half-life' to see the largest departures: warfarin 27.7 h against 37 h, atenolol 3.6 against 6, amiodarone 2,888 against 1,500, each inside the tolerance the file states. Click 'clearance' to find flow_limited_CL_drops_with_exercise.",
 "spec": {"version": "spectacular/v0", "data": {"url": "12-pk-tests.csv"}, "key": "test",
  "fields": {"family": {"type": "nominal"}, "result": {"type": "nominal"},
             "log10_predicted": {"type": "quantitative", "title": "log₁₀ predicted"},
             "log10_observed": {"type": "quantitative", "title": "log₁₀ observed"},
             "error": {"type": "quantitative", "title": "relative error"}},
  "layout": {"columns": 2},
  "views": [{"id": "pv", "type": "scatter", "title": "Predicted against observed", "x": "log10_observed", "y": "log10_predicted", "color": "family", "pointSize": 7, "height": 360},
            {"id": "fam", "type": "bars", "title": "Family", "field": "family"},
            {"id": "err", "type": "histogram", "title": "Relative error", "field": "error", "bins": 30},
            {"id": "t", "type": "bars", "title": "Test", "field": "test", "span": 2}]}}
```

Several of the tests are identities, such as the area under the curve equal to dose over clearance, and agree exactly because they must. The informative ones are the half-lives and bioavailabilities, which combine published tissue partition and extraction data through the framework's formulas. The chapter states the result as "Twenty-four pharmacodynamic and thirty-three pharmacokinetic validation tests pass at 100% against published experimental data without any fitted parameters beyond body temperature T = 310 K."[^pass]

## Two curves of a sprinter's muscle

What the blood carries to the muscle is spent there, and the monograph's chapter 6 derives the musculoskeletal system from the same circuit picture: Hodgkin–Huxley membranes, sliding filaments and Kirchhoff's laws.[^ch6] Its organising claim is that motor commands and the proprioceptive signals returning from muscle spindles and tendon organs are two phases of a single closed circulation of charge. That, the chapter argues, is why cutting the return path (deafferentation) abolishes coordination rather than merely degrading it.

The mechanics in the chapter are those of Andrew Huxley's 1957 cross-bridge model. A myosin head sits at displacement $x$ from its attachment site on actin, attaches at rate $f(x)$ and detaches at rate $g(x)$. The occupancy $n(x,t)$ obeys a transport equation in which shortening velocity $v$ sweeps attached heads along $x$,

$$
\frac{\partial n}{\partial t}+v\,\frac{\partial n}{\partial x} = f(x)\,(1-n)-g(x)\,n,\qquad F = \rho_{\mathrm{cb}}\,\kappa\int x\,n(x,t)\,dx,
$$

and force is the sum of the strains of all attached heads. Two theorems follow. At zero velocity, force is proportional to the number of heads that can reach actin, which is set by the overlap of thick and thin filaments: $F(L) = F_0\,\rho(L)$. Here $\rho = 1$ on a plateau near 2.0 to 2.2 µm of sarcomere length and falls to zero when the filaments collide or pull apart (the Gordon–Huxley–Julian geometry). At steady shortening, expanding the steady state of the transport equation gives Hill's rectangular hyperbola,

$$
(F+a)(v+b) = (F_0+a)\,b,\qquad a = \rho_{\mathrm{cb}}\kappa\int_0^h\frac{x\,f\,g}{(f+g)^2}\,dx,\quad b = g_1h,
$$

so the constants of a law Hill found empirically in 1938 are expressed through the attachment and detachment rates. The chapter gives no numerical values of $a$ and $b$. Its own figure panel draws the curve with $a/F_0 = 0.25$, a common literature value, and the computed figure below does the same.

```image
{"src": "12-muscle-panel.png", "alt": "Four panels from mekaneck's monograph: a surface of force over sarcomere length and shortening velocity; the force–length plateau between about 1.7 and 2.25 micrometres; Hill's force–velocity curve falling from 1 to 0; and force–length curves at three shortening velocities.", "caption": "The monograph's own panel for chapter 6: force over sarcomere length and shortening velocity (A), the overlap plateau (B), Hill's hyperbola (C) and the force–length relation at 0, 0.3 and 0.6 of maximal velocity (D). From monograph/figures/musculo-skeletal-derivation/panel3_muscle_mechanics.png in mekaneck."}
```

```chart
{"caption": "Force over sarcomere length and shortening speed, recomputed with the breakpoints of the monograph's panel and a/F₀ = 0.25 (literature value). Power, force times velocity, peaks at about 31 % of maximal shortening speed, where force is about 31 % of isometric. Brush the power panel near its peak and see which lengths and speeds deliver it in the 3D view; click a zone to compare the plateau with the limbs.",
 "spec": {"version": "spectacular/v0", "data": {"url": "12-muscle.csv"},
  "fields": {"zone": {"type": "nominal", "domain": ["no overlap", "ascending limb", "plateau", "descending limb"]},
             "sarcomere_um": {"type": "quantitative", "title": "sarcomere length (µm)"},
             "v_over_vmax": {"type": "quantitative", "title": "v / v_max"},
             "F_over_F0": {"type": "quantitative", "title": "F / F₀"},
             "power_over_F0vmax": {"type": "quantitative", "title": "power / (F₀ v_max)"}},
  "layout": {"columns": 2},
  "views": [{"id": "surf", "type": "scatter3d", "title": "F(L, v)", "x": "sarcomere_um", "y": "v_over_vmax", "z": "F_over_F0", "color": "power_over_F0vmax", "height": 380},
            {"id": "fl", "type": "scatter", "title": "Force against length", "x": "sarcomere_um", "y": "F_over_F0", "color": "zone"},
            {"id": "pw", "type": "scatter", "title": "Power against speed", "x": "v_over_vmax", "y": "power_over_F0vmax", "color": "zone"},
            {"id": "zone", "type": "bars", "title": "Zone", "field": "zone"}]}}
```

```aside Where the power peak sits
Solving Hill's hyperbola for force, $F(v) = \big[(F_0+a)\,b - a\,(v+b)\big]/(v+b)$, and writing it in units of $F_0$ and of the maximal shortening velocity $v_{\max} = bF_0/a$, the curve depends on one number, $\alpha = a/F_0$:

$$
\frac{F}{F_0} = \frac{1-u}{1+u/\alpha},\qquad u = \frac{v}{v_{\max}}.
$$

Power is $P/(F_0v_{\max}) = u(1-u)/(1+u/\alpha)$. Setting its derivative to zero gives $u^2/\alpha + 2u - 1 = 0$, whose positive root is

$$
u^\ast = \alpha\left(\sqrt{1+1/\alpha}-1\right).
$$

For $\alpha = 0.25$ that is $0.25(\sqrt5-1) = 0.309$: power peaks at 31 % of maximal velocity, where force has fallen to the same fraction, 0.31 of $F_0$, and the power is 0.095 of $F_0v_{\max}$. A smaller $\alpha$, a more sharply curved hyperbola, moves the peak to lower speeds and lowers it; a larger one moves it toward half of $v_{\max}$, the limit of a straight force–velocity line. The computed figure above draws the $\alpha = 0.25$ case.
```

For a sprinter the two curves are the whole of the trade-off. Ground contact at top speed lasts about a tenth of a second, so muscle must shorten fast. But force falls as shortening speed rises, and power, the product of the two, peaks at roughly a third of maximal speed. Sarcomere length enters through the plateau: the muscle produces its greatest force only near 2.0 to 2.2 µm. Joint angles that keep the working fibres on the plateau at the moment of greatest demand therefore waste the least. The chapter goes on to derive the size principle of motor-unit recruitment as variance minimisation and the stretch reflex as an autocatalytic oscillator. It also derives central pattern generators as half-centre circuits and postural sway, which are the subject of earlier parts of this book.

## The heart as master clock

The paper in mekaneck's first commit is titled *Cardiac-Referenced Hierarchical Phase Synchronization: Atmospheric Oxygen Coupling and Thermodynamic Gas Molecular Dynamics Enable Measurable Biological Process Rates and Consciousness*.[^paper1] Its premise is that the body's oscillations form a hierarchy of twelve scales, from molecular to environmental, and that the cardiac cycle is the master oscillator to which the others are referenced. Its abstract states the experimental result: "Analysis of 400-meter sprint data reveals simple rational frequency ratios (7:5, 1:1, 1:5) between major oscillatory modes and cardiac frequency, confirming hierarchical phase-locking structure."

The paper's reasons for choosing the 400 m are physiological. It "activates aerobic, anaerobic, and phosphocreatine systems simultaneously". Its 43 to 50 second duration is long enough for multi-scale analysis. Its stress is extreme, with "maximum lactate accumulation (15–25 mM), pH depression (7.0–7.1), and heart rate elevation (170–190 bpm)", values the paper cites from the literature.[^why400] Two subjects, men of 28 and 32 with competitive 400 m times of 48.3 and 49.7 s, ran maximal 400 m efforts. They wore a Garmin Forerunner 945 and a Coros Pace 2 (GPS and heart rate at 1 Hz) and Stryd pods (accelerometer at 100 Hz, ground contact by event). The paper does not say who the subjects were.

From those recordings the paper extracted oscillations at several levels. Cardiac frequency came from the electrocardiogram, a mean of 2.375 Hz (142.5 beats per minute). Respiration came from respiratory sinus arrhythmia in the R–R intervals, a spectral peak at 0.42 Hz. Gait came from the accelerometer, 3.34 Hz (200 steps per minute), and stance from ground contacts, 1.67 Hz. Contact times were 180 ms and flight times 420 ms. The neural bands were not recorded directly. The paper states that they were inferred from heart-rate-variability (HRV) spectra, the gamma band "approximated through high-frequency HRV components".

Between each level and the heart it computed the phase-locking value (PLV) of Lachaux and colleagues,

$$
\mathrm{PLV}_{i,c} = \left|\frac1N\sum_{n=1}^Ne^{\,i[\phi_i(n)-\phi_c(n)]}\right|,
$$

the length of the average of unit vectors pointing at the phase difference between the two signals. If the difference wanders uniformly around the circle the vectors cancel and the PLV is near 0; if it stays fixed they add and the PLV is 1. The paper's table:[^plv]

| Level | Frequency | Ratio to cardiac | PLV | Rational |
|---|---|---|---|---|
| Neural (gamma) | 40.0 Hz | 16.84 | 0.71 | 17:1 |
| Neural (beta) | 20.0 Hz | 8.42 | 0.79 | 8:1 |
| Neural (alpha) | 10.0 Hz | 4.21 | 0.76 | 4:1 |
| Cardiac | 2.375 Hz | 1.00 | 1.00 | 1:1 |
| Respiratory | 0.42 Hz | 0.18 | 0.68 | 1:6 |
| Gait | 3.34 Hz | 1.41 | 0.78 | 7:5 |
| Stance | 1.67 Hz | 0.70 | 0.82 | 2:3 |

A PLV is a single number summarising a distribution, and it helps to see the distributions. The next figure draws, for each level, 400 phase differences from the von Mises distribution, the circular analogue of the normal distribution, whose mean resultant length equals the table's PLV. The samples are an illustration of what each value means, not the paper's data.

```chart
{"caption": "What a phase-locking value looks like. For each level of the 400 m table, 400 phase differences drawn from a von Mises distribution whose mean resultant length equals the reported PLV (illustration, not data). Points sit at their angle on a ring; a tight cluster to the right is strong locking. Click a level to isolate it and compare stance (0.82) with respiration (0.68); brush the histogram's tails to see how much of each distribution lies more than 90° from the heart.",
 "spec": {"version": "spectacular/v0", "data": {"url": "12-phases.csv"},
  "fields": {"level": {"type": "nominal", "domain": ["stance (1.67 Hz)", "beta (20 Hz)", "gait (3.34 Hz)", "alpha (10 Hz)", "gamma (40 Hz)", "respiratory (0.42 Hz)"]},
             "group": {"type": "nominal"},
             "x": {"type": "quantitative", "title": "cos Δφ (spread for visibility)"}, "y": {"type": "quantitative", "title": "sin Δφ"},
             "phase_diff_deg": {"type": "quantitative", "title": "phase difference to the heart (°)"},
             "PLV": {"type": "quantitative"}},
  "layout": {"columns": 2},
  "views": [{"id": "ring", "type": "scatter", "title": "Phase difference to the heartbeat", "x": "x", "y": "y", "color": "level", "pointSize": 3, "height": 380},
            {"id": "lvl", "type": "bars", "title": "Level", "field": "level"},
            {"id": "dphi", "type": "histogram", "title": "Phase difference", "field": "phase_diff_deg", "bins": 72},
            {"id": "grp", "type": "bars", "title": "Group", "field": "group"}]}}
```

How far above chance is a PLV of 0.68? If the phase differences were uniformly random, the sum of $N$ unit vectors would be a two-dimensional random walk of $N$ steps, whose length grows as $\sqrt N$. Divided by $N$, the expected PLV of unrelated signals is

$$
\mathbb E[\mathrm{PLV}]\approx\frac{\sqrt\pi}{2\sqrt N},
$$

about 0.044 for the 400 samples of the illustration and smaller for longer records. Every value in the table is an order of magnitude above that floor. The converse caution is also standard: a PLV measures the constancy of a phase difference, not its cause. Two signals driven by a common input, or one filtered copy of another, are phase-locked without either pulling on the other, and the PLV alone cannot tell locking by coupling from locking by shared drive. Distinguishing them requires an intervention, a perturbation of one oscillator and a measurement of whether the other follows, which is the kind of experiment a running track does not easily allow.

The ratios in the table are close to simple fractions, which is the paper's evidence for a hierarchy of locked oscillators. Against 2.375 Hz of heartbeat, 3.34 Hz of stepping is 1.41, near 7:5; stance at 1.67 Hz is 0.70, near 2:3. As a matter of background, step frequency and heart rate both rise with running speed, and a ratio near a simple fraction is what locking predicts. It is also what two rhythms that rise together can produce without locking, and the PLV is the quantity that distinguishes the two cases.

## When oscillators lock

The mathematics of locking that mekaneck uses is Yoshiki Kuramoto's. A population of oscillators with natural frequencies $\omega_i$ pulls on itself through a coupling of strength $K$,[^kur]

$$
\dot\theta_i = \omega_i+\frac{K}{N}\sum_{j=1}^N\sin(\theta_j-\theta_i),\qquad Re^{i\psi} = \frac1N\sum_{j=1}^Ne^{i\theta_j}.
$$

The order parameter $R$ is the PLV of the whole population against its own mean phase. The second form shows why the model is tractable: the sum over all pairs collapses to $\dot\theta_i = \omega_i + K R\sin(\psi-\theta_i)$. Each oscillator is pulled toward the mean phase with a strength proportional to how coherent the population already is. Coherence feeds on itself. Below a critical coupling the pull is too weak to overcome the spread of natural frequencies and $R$ stays near zero, apart from finite-size noise; above it, a cluster forms and grows. For natural frequencies drawn from a distribution $g(\omega)$, Kuramoto showed that the threshold is $K_c = 2/(\pi g(0))$, which for a Gaussian of standard deviation $\sigma_\omega$ is $\sqrt{8/\pi}\,\sigma_\omega$.

Mekaneck's experiment code simulates exactly this population, with natural frequencies drawn around 10 Hz with a spread of 2 Hz. It classifies the outcome into regimes by $R$: phase-locked at 0.95 or above, coherent at 0.8 or above, turbulent at 0.3 or below, aperture-dominated up to 0.5, and a cascade in between. It maps sleep stages onto those regimes: wakefulness to coherent, light sleep to cascade, deep sleep to phase-locked and rapid-eye-movement (REM) sleep to turbulent. It tests the mapping on the public PhysioNet Sleep-EDF recordings.[^sleep] The figure sweeps the coupling for 200 oscillators, three times with different frequency draws.

```chart
{"caption": "The Kuramoto model as mekaneck's common.py sets it up (natural frequencies around 10 Hz, spread 2 Hz), computed for 200 oscillators and three frequency draws. Coherence R stays near zero until the coupling passes the critical value, about 20 s⁻¹ in Kuramoto's formula for this spread, then jumps and climbs toward phase locking. Colours are the repository's regime thresholds. Brush the steep section to see the narrow range of coupling over which the population changes regime.",
 "spec": {"version": "spectacular/v0", "data": {"url": "12-kuramoto.csv"},
  "fields": {"regime": {"type": "nominal", "domain": ["turbulent (R <= 0.3)", "aperture-dominated (R <= 0.5)", "cascade", "coherent (R >= 0.8)", "phase-locked (R >= 0.95)"], "palette": ["#6c757d", "#adb5bd", "#e9c46a", "#2a9d8f", "#264653"]},
             "run": {"type": "nominal"},
             "K_per_s": {"type": "quantitative", "title": "coupling K (s⁻¹)"}, "R": {"type": "quantitative", "title": "order parameter R"}},
  "layout": {"columns": 2},
  "views": [{"id": "kr", "type": "scatter", "title": "Coherence against coupling", "x": "K_per_s", "y": "R", "color": "regime", "pointSize": 6, "span": 2},
            {"id": "r", "type": "histogram", "title": "Order parameter", "field": "R", "bins": 30},
            {"id": "reg", "type": "bars", "title": "Regime", "field": "regime"}]}}
```

```aside Where the threshold comes from
Kuramoto's self-consistency argument fits in a few lines. In the steady state, each oscillator either locks to the mean phase or drifts past it. An oscillator with $|\omega_i-\Omega|\le KR$ can satisfy $\omega_i-\Omega = KR\sin(\theta_i-\psi)$ and so sits at a fixed angle; one with a larger detuning cannot, and drifts, contributing nothing to $R$ on average. Coherence is then carried by the locked oscillators alone,

$$
R = KR\int_{-\pi/2}^{\pi/2}\cos^2\theta\;g(KR\sin\theta)\,d\theta,
$$

where $g$ is the distribution of natural frequencies around its centre. $R = 0$ always solves this; a non-zero solution appears when the right-hand side, at vanishing $R$, first equals the left. Letting $R\to0$ gives $1 = K g(0)\int\cos^2\theta\,d\theta = K g(0)\pi/2$, so

$$
K_c = \frac{2}{\pi g(0)}.
$$

For a normal distribution with standard deviation $\sigma_\omega$, $g(0) = 1/(\sigma_\omega\sqrt{2\pi})$ and $K_c = \sigma_\omega\sqrt{8/\pi}\approx1.60\,\sigma_\omega$. Mekaneck's spread of 2 Hz is $\sigma_\omega = 4\pi\approx12.6$ rad/s, which gives $K_c = 20.05$ s⁻¹. Just above threshold the coherent solution grows as $R\propto\sqrt{K-K_c}$, the square-root onset of a continuous phase transition, which is why the curve in the figure turns upward so steeply.
```

In the simulation the transition sits a little above Kuramoto's 20 s⁻¹, at about 23 to 24 s⁻¹, as it should for a finite population. The regimes the repository names are bands of this single curve. A system just below threshold, where a small increase in coupling produces a large change in coherence, is where an intervention would act most strongly, and that is the role the monograph assigns to drugs.

## Variance minimisation in sprint running

Chapter 10 of the monograph, written on 16 May 2026 and titled *Performance Variance Minimisation in Sprint Running*, brings the strands together.[^ch10] Its starting point is a theorem it calls Thought–Motor Dissociation: in REM sleep the brain generates rich internal activity while the motor system is held still, so thought and movement can run independently. A 400 m sprint is, for an experienced runner, a highly automatic motor task executed by central pattern generators entrained to the heart. During it, the chapter argues, the internal simulation is forced to interface with reality, and its coherence with the body can be read from the stability of the stride.

The chapter defines three measures. A Stability Index $S_{\mathrm{stab}}\in[0,1]$ measures stride-to-stride biomechanical stability. A Thought–Body Coherence $C_{TB}$ averages, over detected internal events, the alignment of their phase and frequency with the cardiac cycle,

$$
C_{TB} = \frac1N\sum_{k=1}^N\frac12\left[\cos(\phi_{\mathrm{th},k}-\phi_C)+\exp\Big(-\frac{|f_{\mathrm{th},k}-f_C|}{f_C}\Big)\right],
$$

and a cardiac–neural PLV is defined as above. Linearising the variance dynamics of the stride, the chapter arrives at a linear relation,

$$
S_{\mathrm{stab}} = 0.2 + 1.0\cdot C_{TB}\qquad(R^2>0.8),
$$

whose intercept of 0.2 it interprets as the stability that the automatic pattern generator retains when internal activity is wholly incoherent, a floor that "should approach but not reach zero". It tabulates reference values for five groups under the sprint protocol. Meditation experts have 0.99, 0.91 and 0.87 for the three measures, and healthy athletes 0.97, 0.82 and 0.71. Three clinical groups have lower values: anxiety disorder (0.73, 0.61, 0.54), major depression (0.81, 0.67, 0.48) and schizophrenia (0.52, 0.43, 0.36).

The chapter also carries the framework's physical extensions. It places the neural state in a five-coordinate vector of participation ratio, autocorrelation time, sample entropy, approach rate and Shannon entropy. It computes an oxygen coupling constant for neural tissue of $4.7\times10^{-3}$ s⁻¹ against an anaerobic baseline of $5.9\times10^{-7}$ s⁻¹, a ratio of about 8,000. The effective enhancement, $\sqrt{8000}\approx 89$, is attributed to the paramagnetism of molecular oxygen. And it estimates the air a 400 m runner sweeps through, about 200 m³ for a frontal area of half a square metre, holding of the order of $10^{27}$ oxygen molecules. A thought, in the chapter's accounting, is an "oscillatory thought quantum" of about 200 ms carrying about 50 bits, at a cost of about three ATP molecules.

## Drug action as a change of regime

The 2025 experiments in mekaneck connect drugs to the same picture. A validation script treats antidepressant action as a change in the structural factor of an equation of state, $P V = Nk_BT\cdot S$. It sorts drugs by how many targets they bind. Selective serotonin reuptake inhibitors are "monopole" apertures with one dominant target, serotonin–noradrenaline reuptake inhibitors are "dipoles", and tricyclics are "quadrupoles" binding four or more targets below 100 nM.[^pharm] Recovery is a transition from a turbulent regime ($R<0.3$) to a coherent one ($R>0.8$). The delay before a drug works is the time to cross threshold, $T_{\mathrm{onset}} = \tau\ln(K_c/K_{\mathrm{init}})$, a logarithmic law that would explain why antidepressants take weeks. The script carries binding constants for eleven drugs from the National Institute of Mental Health (NIMH) Psychoactive Drug Screening Program and Stahl's textbook. Its response rates come from the 2018 network meta-analysis of Cipriani and colleagues.

```chart
{"caption": "Binding constants (Ki, nM, log scale) of the eleven antidepressants in mekaneck's pharmacology validation, by target and coloured by class. Lower is tighter. Click 'TCA' to see the quadrupole pattern: several targets below 100 nM, including histamine H1 and muscarinic receptors. Click a single drug in the matrix to read its profile.",
 "spec": {"version": "spectacular/v0", "data": {"url": "12-ki.csv"},
  "fields": {"class": {"type": "nominal", "domain": ["SSRI", "SNRI", "TCA"], "palette": ["#457b9d", "#e9c46a", "#e63946"]},
             "target": {"type": "nominal", "domain": ["SERT", "NET", "DAT", "5HT2C", "H1", "mACh", "alpha1"]},
             "drug": {"type": "nominal"}, "strength": {"type": "nominal"}, "aperture": {"type": "nominal"},
             "log10_Ki_nM": {"type": "quantitative", "title": "log₁₀ Ki (nM)"}},
  "layout": {"columns": 2},
  "views": [{"id": "s", "type": "strip", "title": "Binding by target", "x": "log10_Ki_nM", "y": "target", "color": "class", "pointSize": 7},
            {"id": "m", "type": "matrix", "title": "Drug × target (measured pairs)", "x": "target", "y": "drug"},
            {"id": "c", "type": "bars", "title": "Class", "field": "class"},
            {"id": "st", "type": "bars", "title": "Strength", "field": "strength"}]}}
```

## What it became: a residual algebra

In August 2026 mekaneck was rewritten. The README since 18 August opens: "A calculus for inquiry conducted by observers that cannot complete it, together with an implementation: a residual algebra, a judgement-free execution kernel, and a small language whose termination condition is the exhaustion of reachable outcomes rather than the crossing of a confidence threshold."[^readme2] The work moved into a Rust workspace called `chatelier`, with three papers, 202 Rust tests, 61 web tests and 32 Python checks.

The first paper's question is how steps of an inquiry compose. An observer narrows its uncertainty about a target by a sequence of events, an experiment, a measurement, an inference. The intuitive answer is that their reductions add. The paper's answer is that, for any process in which each event acts on the gap its predecessors left, the residuals multiply. It defines the catalytic power $\kappa$ of an event as the fraction of the remaining distance to a floor that the event closes, and proves[^algebra]

$$
\kappa(\gamma_1\circ\gamma_2) = 1-(1-\kappa_1)(1-\kappa_2),
$$

associative, commutative, with an identity; that the floor is strictly positive and derived rather than posited; and that it is never reached in finitely many steps. An infinite cascade converges to the floor if and only if $\sum_i\kappa_i$ diverges. The law is the composition law of nebuchadnezzar's ladder powers in the previous chapter, arrived at independently. A rung closes a fraction of the remaining drop, and the composite power is one minus the product of what each rung leaves.

The paper is equally careful about what would not count as evidence. If each event's power is measured on the instance itself, the multiplicative prediction agrees with the measured composite exactly, because the agreement is algebraic. The validation suite reports a Pearson $r$ of 1.0 there, with the comment that it "is a restatement of the composition law and is evidence of nothing". The genuine test uses powers averaged over types of event, which restores a null against which the law can fail. It compares four laws of composition over 4,000 simulated cascades in three regimes of type separation.

```chart
{"caption": "The residual algebra's type-averaged test (chatelier/validation/results/algebra_results.json): four candidate laws of composition scored over 4,000 cascades in each of three regimes. Up and to the left is better. Click 'separated' to see the multiplicative law win clearly (r 0.988, RMSE 0.019); click 'compressed', where event types are nearly indistinguishable, to see every law's score fall, as a test with a real null should.",
 "spec": {"version": "spectacular/v0", "data": {"url": "12-composition.csv"},
  "fields": {"regime": {"type": "nominal", "domain": ["separated", "intermediate", "compressed"]},
             "law": {"type": "nominal", "domain": ["multiplicative", "additive", "geometric mean", "maximum"], "palette": ["#2a9d8f", "#e9c46a", "#8d99ae", "#e76f51"]},
             "pearson_r": {"type": "quantitative", "title": "Pearson r"}, "rmse": {"type": "quantitative", "title": "RMSE"}},
  "layout": {"columns": 2},
  "views": [{"id": "sc", "type": "scatter", "title": "Agreement against error", "x": "rmse", "y": "pearson_r", "color": "law", "pointSize": 9, "span": 2},
            {"id": "reg", "type": "bars", "title": "Regime", "field": "regime"},
            {"id": "law", "type": "bars", "title": "Law", "field": "law"}]}}
```

The second paper describes a microkernel that "cannot compute a quantity meaning wrong". It schedules and records an inquiry's steps without judging them, so it has no exit code by construction and keeps the protocol separate from the trajectory. The third defines a small language, `.mck`, whose grammar enforces the algebra. A `seek` must carry an `excluding` clause naming what is not being sought; a `via` must list at least three catalysts; a floor must be greater than zero. An inquiry terminates when its reachable outcomes are exhausted, ending in a typed "declination" rather than a confidence score.

The path from the first README to the last is long. It runs from a demon that measures and resets to an algebra of how much any step of an inquiry can close. Between them lies a body whose drugs move by gradient flow and whose rhythms lock to the heart. What the two ends share is the composition. Whether a drug is passing the gut wall, the liver and the kidney, or a measurement is passing through a cascade of instruments, each stage acts on what the last one left. A sprinter's 1.20 seconds is a residual of the same kind.

```repo
mekaneck nebuchadnezzar
```

[^readme1]: [mekaneck](https://github.com/fullscreen-triangle/mekaneck), README.md at the setup commit [`21a82d9`](https://github.com/fullscreen-triangle/mekaneck/blob/21a82d9/README.md) (2025-12-09).
[^nosprint]: Seven README commits from 2025-12-09 to 2026-08-23, and README.md.bak, contain no mention of sprinting, running or athletes.
[^monograph]: [monograph/monograph.tex](https://github.com/fullscreen-triangle/mekaneck/blob/HEAD/monograph/monograph.tex), 40 chapters in 9 parts; commits "chapters to 06" through "chapter 13", 2026-05-12 to 2026-05-17.
[^flux]: [monograph/chapters/ch12_pharmacology.tex](https://github.com/fullscreen-triangle/mekaneck/blob/HEAD/monograph/chapters/ch12_pharmacology.tex#L470-L540), lines 470–540 (transport, rate constant, absorption, distribution).
[^clh]: ch12_pharmacology.tex, lines 548–593 (metabolic conductance, well-stirred liver, renal clearance, half-life, steady state).
[^regimes]: ch12_pharmacology.tex, lines 595–616; nebuchadnezzar, [crown-prince/publication/partition-based-pharmacokinetics/partition-based-pharmacokinetics.tex](https://github.com/fullscreen-triangle/nebuchadnezzar/blob/HEAD/crown-prince/publication/partition-based-pharmacokinetics/partition-based-pharmacokinetics.tex#L457-L482), lines 457–482, which adds a row for distributive shock (cardiac output above 1.2, organ flows variable).
[^fifth]: ch12_pharmacology.tex, line 619.
[^pktests]: nebuchadnezzar, [crown-prince/publication/validation/validation_pharmacokinetics.json](https://github.com/fullscreen-triangle/nebuchadnezzar/blob/HEAD/crown-prince/publication/validation/validation_pharmacokinetics.json). The allometric test states a range (10–30 L/h) and is plotted at its midpoint.
[^pass]: ch12_pharmacology.tex, line 38 (chapter abstract) and lines 685–687.
[^ch6]: [monograph/chapters/ch06_musculoskeletal_derivation.tex](https://github.com/fullscreen-triangle/mekaneck/blob/HEAD/monograph/chapters/ch06_musculoskeletal_derivation.tex#L396-L473), lines 396–473 (cross-bridges, force–length, force–velocity). The figure's script is `stories/sprint/scripts/12-drugs-and-rhythms.py`.
[^paper1]: [docs/perception/anthropometric-cardiac-oscillations.tex](https://github.com/fullscreen-triangle/mekaneck/blob/HEAD/docs/perception/anthropometric-cardiac-oscillations.tex), added in the setup commit `21a82d9`; abstract at lines 46–58. A copy is in parable/docs/support/.
[^why400]: anthropometric-cardiac-oscillations.tex, lines 737–785.
[^plv]: anthropometric-cardiac-oscillations.tex, lines 787–815.
[^kur]: [mekaneck/src/common.py](https://github.com/fullscreen-triangle/mekaneck/blob/HEAD/mekaneck/src/common.py#L125-L185), lines 125–185. The helper `critical_coupling` returns $2\sigma/\pi$ with σ in hertz; the figure's comparison uses Kuramoto's result for a Gaussian written in angular frequency.
[^sleep]: common.py, lines 25–37; mekaneck/src/sleep/run_sleep_validation.py.
[^ch10]: [monograph/chapters/ch10_human_performace_variance.tex](https://github.com/fullscreen-triangle/mekaneck/blob/HEAD/monograph/chapters/ch10_human_performace_variance.tex) (549 lines): Thought–Motor Dissociation, lines 31–40; oxygen coupling, lines 249–252; the coherence measures, lines 380–400; the linear relation, lines 405–430; the group table, lines 441–460; the thought quantum, line 497. The source paper is parable/docs/physiology/performance-variance-minimisation.tex.
[^pharm]: [mekaneck/src/pharmacology/run_pharmacology_validation.py](https://github.com/fullscreen-triangle/mekaneck/blob/HEAD/mekaneck/src/pharmacology/run_pharmacology_validation.py#L44-L123), lines 1–20 (tests), 44–123 (drug table), 328–356 (onset delay).
[^readme2]: [README.md](https://github.com/fullscreen-triangle/mekaneck/blob/HEAD/README.md), since 2026-08-18.
[^algebra]: [chatelier/docs/catalyst-algebra/catalyst-residual-algebra.tex](https://github.com/fullscreen-triangle/mekaneck/blob/HEAD/chatelier/docs/catalyst-algebra/catalyst-residual-algebra.tex), lines 73–80 (summary of results), 296–380 (the floor); measured values in [chatelier/validation/results/algebra_results.json](https://github.com/fullscreen-triangle/mekaneck/blob/HEAD/chatelier/validation/results/algebra_results.json).

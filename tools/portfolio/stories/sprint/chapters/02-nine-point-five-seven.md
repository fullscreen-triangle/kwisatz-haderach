+++
title = "Nine point five seven"
dek = "The programme's second repository wrote the 100 metres as a network of coupled rhythms and derived a limit from four constraints. The arithmetic, followed step by step, comes to 9.601 seconds; the theorem says 9.57 ± 0.03. This is the working."
part = "equations"
repos = ["hehahe"]
+++

Twelve days after the last commit to *huygens*, a new repository appeared with a first commit of 62 files and 36,627 lines, titled simply "theoretical foundation".[^first] It was called *hehahe*. Its README, when it acquired one later that day, announced "a mathematical framework for analyzing human biomechanics through multi-scale oscillatory coupling principles using consumer-grade wearable sensor data". It listed a module `performance.rs # Sprint performance` and a command that captured the whole ambition in one line:

```
hehahe predict-sprint --input data/processed/training_session.json
```

A training session in, a sprint time out. The repository never built that command; its Rust core stayed a stub, and the README's status list still marks "Rust core implementation" as not done. What it built instead, over ten months and 43 commits, was a library of manuscripts and analysis scripts about the 100 metres, the 400 metres and the human body. It also built a large Olympic dataset for the longer race, a website, and finally a programming language. This chapter is about the 100-metre work, which produced the programme's most developed account of Berlin. That account is a long derivation, committed on 25 January 2026, whose boxed theorem gives the limit of human performance as 9.57 ± 0.03 s.

The derivation is worth reading closely for two reasons. It is a genuine attempt to build a limit from physics and physiology rather than from statistics. Along the way it assembles a great deal of real sprint science: stride geometry, force–velocity relations, phosphocreatine kinetics, track stiffness, air drag. And it shows its working, including, in one memorable line, the moment a calculation went the wrong way and was corrected on the page. Following the arithmetic through is the best way to see what the model says.

## First: the universal constant

The first commit already contained a Berlin manuscript, and it reads the race in a way none of the programme's later work does. Titled "Chapter 26: The Universal Constant – Empirical Proof That the Future Has Already Happened", it opens with the race itself:[^ch26]

> On August 16, 2009, at 20:37 local time in Berlin's Olympic Stadium, Usain Bolt crossed the finish line in 9.58 seconds. When corrected for proper biomechanical measurement (removing reaction time and measuring from optimal force application), this performance becomes **9.56 seconds** - exactly matching the theoretical human limit calculated through extreme value statistics.

The 9.56 s is therefore not a correction for wind or air density. It is the record with two things removed: the reaction time, and an interval before "optimal force application" that the chapter does not quantify. The arithmetic of the first alone would give a different number; the reaction time the programme's tables record for Bolt is 0.146 s, and 9.58 − 0.146 is 9.43 s. The 9.56 s is a stated value rather than a subtraction shown on the page.

The limit it matches comes from a statistical analysis, with a point estimate of 9.56 s and a 95 % lower bound of 9.49 s. The chapter summarises that analysis in one sentence: "Advanced extreme value analysis of 25,244 male performances from 5,618 athletes (1991-2023) establishes the theoretical human sprint limit using heterogeneous extreme value statistics". These two counts, 25,244 and 5,618, recur throughout the programme's 100-metre work, including six times in the January derivation. Behind them is a dataset of the author's own: every individual who has competed in the 400 metres since the start of the modern Olympic Games, 25,244 of them, by the author's account. The dataset is not committed to the repositories of Part I, so the analysis cannot be re-run from them. The manuscript's one-sentence summary (with its "male performances" and its 1991–2023 window) describes it more narrowly than its author does. It is the programme's largest body of data about real runners, and it is the 400 metres, the event of the athlete-as-data repository of Chapter 4, rather than the 100.

The rest of Chapter 26 builds an argument of a different kind. It lists the evening's conditions: 23 °C, 40 % humidity, a tailwind of +0.9 m/s, 1013.2 hPa, a track at 26 °C. It gives the qualifying rounds, Bolt 10.02 in the quarter-final and 9.89 in the semi. For Bolt's biomechanics it gives "41 strides vs. typical 44-46", a maximum velocity of 12.32 m/s at 52 metres, contacts under 0.08 s and vertical forces of 4.7 times body weight. Then it multiplies the improbability of each: the weather, the venue, the field, the stage of Bolt's career, his biomechanics, his nation's sprinting tradition, the documentation of the race. The product it states is $p < 1.576\times10^{-42}$. A section near the end is titled "So Happens That in Berlin, a Man Gave Birth to Himself", and compares Bolt with Imhotep, the Egyptian architect said to have given birth to himself. The phrase is also the title of the author's book (Buhera Printing Press, 2025). The chapter's conclusion is that "9.56 seconds is not a time someone achieved. It is a universal constant that achieved manifestation through human form."

The conclusion is the predetermination theme that first appeared in *huygens*, where the record is "a predetermined coordinate", stated at full strength. The programme did not keep it. The derivation of January 2026 cites the same counts and the same race, but its argument is physical, not metaphysical, and its limit is built from parts.

## The 100 metres as six coupled scales

Between the two, the first commit also holds a structural manuscript, "hundred-metres.tex", with companions for 200, 300 and 400 metres built the same way.[^hm] It treats the race as six oscillatory scales. They run from neural membranes at 10¹² to 10¹⁵ Hz, through adenosine triphosphate (ATP)–phosphocreatine circuits and fibre recruitment, to neuromuscular rhythms at 1–50 Hz. Below those come biomechanical rhythms at 0.1–20 Hz and, last, the surface at 0.01–5 Hz. The manuscript writes each part of the race as a property of those scales.

Reaction time becomes a sum of cycle counts, each divided by the frequency of the stage that performs it:

$$
t_{\text{reaction}} = t_{\text{auditory}} + t_{\text{processing}} + t_{\text{transmission}} + t_{\text{activation}},\qquad t_{\text{auditory}} = \frac{n_{\text{cycles}}}{f_{\text{cochlear}}}.
$$

Top speed is stride length times stride frequency, discounted by how far the nervous and mechanical rhythms are out of phase:

$$
v_{\max} = f_{\text{stride}}\,L_{\text{stride}}\cos(\Delta\phi_{\text{coupling}}),\qquad f_{\text{stride}} = \frac{f_{\text{neural}}}{1 + \tau_{\text{contact}}f_{\text{neural}}}.
$$

The second formula is a neat piece of reasoning. A neural drive at $f_{\text{neural}}$ would set the stride rate if the foot could leave the ground instantly. Because each contact takes $\tau_{\text{contact}}$, the achievable rate is reduced in exactly the way a dead time reduces the count rate of a detector. The athlete and track together form a driven, damped resonator,

$$
\ddot x + 2\zeta\omega_n\dot x + \omega_n^2 x = \frac{F_{\text{track}}(t)}{m},
$$

and the best cadence is the one that matches the resonance of the combined leg and surface springs, $f_{\text{opt}} = \frac{1}{2\pi}\sqrt{k_{\text{eff}}/m_{\text{eff}}}$ with $k_{\text{eff}} = k_{\text{muscle}} + k_{\text{tendon}} + k_{\text{surface}}$, the efficiency falling off as a Gaussian on either side. Drag gets a turbulent ripple, $F_{\text{drag}} = \tfrac12\rho AC_dv^2(1 + A\cos\omega t)$, and the race time is an integral whose integrand is the top speed multiplied by one efficiency factor per scale:

$$
t_{100} = \int_0^{100}\frac{dx}{v_{\text{osc}}(x)},\qquad v_{\text{osc}} = v_{\max}\,\Phi_{\text{neural}}\,\Phi_{\text{metabolic}}\,\Phi_{\text{biomech}}\,\Phi_{\text{surface}}\,\Phi_{\text{atmos}},
$$

maximal when the phases of all scales sum to a multiple of $2\pi$. The structure of the January derivation is already here: a race split into phases, a top speed from stride geometry, losses expressed as efficiencies, and the time as an integral over a velocity profile.

## The derivation of January 2026

On 25 January 2026 a commit titled "dataset" added a folder called `upward/` to the repository. It holds the 100-metre and 400-metre papers and the 400-metre Olympic data. It also holds Berlin pose files and ten Python scripts behind the 100-metre figures.[^dataset] Its centrepiece is a manuscript of 1,077 lines with seven sections pulled in from separate files, 2,928 lines more. Its title is "Multi-Scale Oscillatory Coupling Framework for Human Sprint Biomechanics: Theoretical Derivation of the 9.57-Second Limit for 100-Meter Performance".[^deriv]

Its premise extends the *huygens* performance function to ten scales, from quantum membrane processes at 10¹² Hz down to allometric scaling at 10⁻⁸ Hz, and writes the output of the whole network as

$$
P(t) = \Psi(t)\prod_{i,j}C_{ij}(t)\sum_k A_k(t)\cos\phi_k(t),
$$

coherence times couplings times amplitudes. Its method is to derive four independent constraints, one from each of the sections, and to find the fastest time that satisfies all four at once. The sections are worth taking in turn, because each contains a self-contained piece of sprint physics.

### The race in four phases

The race-phases section splits the 100 metres into reaction (0–0.15 s), acceleration (0.15–3.0 s, the first 30 m), maximum velocity (3.0–6.5 s, 30–65 m) and maintenance (6.5–10 s, 65–100 m).[^phases]

Each phase has its own physics. Off the blocks, force rises with a time constant of about 30 ms, modulated by a neural rhythm near 40 Hz, $F_{\text{block}} = F_{\max}(1 - e^{-t/\tau_{\text{rise}}})\cos\omega_{\text{neural}}t$. Through the acceleration, horizontal force falls linearly with speed, a force–velocity relation, while the stride rate climbs from 3.8–4.0 to 4.4–4.6 Hz over 1.5–2 s:

$$
F_H = F_{\max}\Big(1 - \frac{v}{v_{\max}}\Big)\cos\big(\omega_{\text{stride}}(t)\,t + \phi\big).
$$

Speed follows a saturating curve with a shape exponent, $v(t) = v_{\max}(1 - e^{-t/\tau_{\text{acc}}})^{\beta}$, with $\beta = 1.2$–$1.5$ and $\tau_{\text{acc}} = 1.8$–$2.2$ s. The energy available decays as phosphocreatine is used, $E(t) = [\mathrm{ATP}]_0 + [\mathrm{PCr}]_0e^{-t/\tau_{\mathrm{PCr}}}$ with $\tau_{\mathrm{PCr}} = 9.5 \pm 1.0$ s. The deceleration at the end is a fatigue rate that grows sharply as that time constant is approached:

$$
\dot v = -k_{\text{fatigue}}(t)\,v\,\big[1 + A\cos\omega_{\text{fatigue}}t\big],\qquad k_{\text{fatigue}} = k_0\Big[1 + \Big(\frac{t}{\tau_{\text{crit}}}\Big)^{\gamma}\Big],\quad \tau_{\text{crit}}\approx9.5\ \text{s},\ \gamma = 2\text{–}3 .
$$

Phase coherence, the *huygens* quantity $\Psi$, is taken to rise through the first three seconds, hold at 1 between 3 and 6 s, and decay after 6 s. The section's summary is a single testable sentence: "The athlete who maintains $\Psi(t) > 0.85$ longest achieves fastest time."

The section then gives Berlin values for the top three, and a table of phase times:

| Athlete | Reaction (s) | 0–30 m (s) | 30–65 m (s) | 65–100 m (s) | Peak speed | Deceleration, 60–100 m |
|---|---|---|---|---|---|---|
| Bolt | 0.146 | 3.78 | 2.77 | 2.86 | 12.32 m/s at ≈5.5 s | −0.18 m/s² |
| Gay | 0.144 | 3.76 | 2.84 | 2.91 | 12.05 m/s | −0.23 m/s² |
| Powell | 0.134 | 3.81 | 2.93 | 3.00 | 11.76 m/s | −0.28 m/s² |

Its conclusion is that "Bolt's superiority emerges in Phase IV (velocity maintenance), not Phase II (acceleration) or Phase III (peak velocity)". The splits in the prologue's first figure agree: Bolt loses the least speed at the end. The table does not quite agree with the split table elsewhere in the same repository. Bolt's three phase times sum to 9.41 s, 0.17 s short of 9.58, and the 3.78 s to 30 m already includes the reaction time. Reading the 65-metre mark off the split table by linear interpolation gives 2.94 s for 30–65 m and 2.86 s for 65–100 m; the last phase agrees exactly, the middle one does not.

From the "optimal" range for each phase the section draws its first bound:

$$
t_{\min} = t_{\text{react}} + t_{\text{acc}} + t_{\text{maxV}} + t_{\text{maint}} = 0.145 + 3.75 + 2.75 + 2.85 = 9.50\ \text{s},
$$

and, "adding measurement precision (±0.07 s)", states $t_{\text{theoretical}} = 9.57 \pm 0.07$ s. The 9.57 appears here first, as 9.50 plus its uncertainty.

### Kinematics: the geometry of a step

The kinematics section derives top speed from the shape of the leg.[^kin] The longest step a leg can make is set by its length and the angle it can sweep. Tendon compliance stretches it slightly, $L_{\max} = 2L_{\text{leg}}\sin(\theta_{\max}/2)(1 + \epsilon_{\text{stretch}})$, and whatever distance is covered in the air, $v_h \cdot 2v_v/g$, is added to it. The optimal step is taken as a fixed multiple of leg length, $L_{\text{opt}} = k\,L_{\text{leg}}$. For Bolt, with a leg of 1.10 m, 2.77 m ($k = 2.52$); for Gay, 1.02 m and 2.59 m; for Powell, 1.01 m and 2.51 m.

Frequency is the inverse of the time per step, contact plus flight, $f = 1/(t_c + t_f)$. The shortest possible contact is the time needed to reverse the body's vertical velocity with the force available,

$$
t_{c,\min} = \frac{m\,v_v}{F_v - mg},
$$

which the section evaluates at 0.012 s for a vertical force of 4.5 times body weight, before adding a 65 ms loading and push-off time to reach an effective 0.080 s. Bolt's 0.080 s on the ground and 0.142 s in the air give 4.50 Hz. Two constraints close the section, $L \le 2.6\,L_{\text{leg}}$ and $f \le 1/(t_{c,\min} + t_{f,\min})$, and the kinematic limit on speed is their product:

$$
v_{\max} = 2.77\times4.50 = 12.47\ \text{m/s}.
$$

One terminological point matters for every number that follows. What the manuscript calls a "stride" of 2.77 m at 4.50 Hz is a single step, one foot to the other; a stride in the strict sense is two steps. Only that reading gives a speed of 12.47 m/s. It also explains Chapter 26's "41 strides": 41 steps over 100 metres is an average of 2.44 m, shorter than the top-speed step because the first steps out of the blocks are short.

The section ends with its own total, "$t_{\text{kinematic}} = 0.145 + 3.75 + 2.81 + 2.86 = 9.57$ s", which matters later. It also computes an alternative ceiling of 13.12 m/s from a 2.85-metre step with the shortest contact and flight times.

### Dynamics: force, power and air

The dynamics section is the most conventional and the most carefully grounded.[^dyn] Air resistance is $\tfrac12\rho AC_dv^2$, with air density 1.2 kg/m³, a frontal area of 0.45–0.50 m² and a drag coefficient of 0.9–1.1. A tailwind $w$ replaces $v^2$ by $(v - w)^2$. Horizontal force follows a Hill-type hyperbola, falling to zero at the maximum speed. The power required to run at speed $v$ is the sum of three terms: propulsion, drag and the work of lifting the body each step,

$$
P_{\text{available}} = F_0\,v\,\frac{v_{\max} - v}{v_{\max} + 0.25\,v} + \tfrac12\rho AC_dv^3 + mg\,A_z\,\omega .
$$

With 2,200–2,500 W available, the section reports that the balance solves numerically to 12.3–12.7 m/s, and it gives a closed form with an empirical exponent $\alpha \approx 1.5$ that returns 12.47 m/s. Among its summary figures: air resistance consumes about 25 % of the available power at top speed.

That last figure can be checked directly against the drag law, and it holds. At 12.47 m/s, drag power is between 471 W (frontal area 0.45 m², $C_d = 0.9$) and 640 W (0.50 m², 1.1), which is 19–29 % of the 2,200–2,500 W available. The synthesis section later quotes a simpler bound for the same quantity, the speed at which drag alone would consume all available power, $v_{\max} \le \sqrt[3]{2P/\rho AC_d} = 12.47$ m/s. Evaluated with the same area and coefficients, that expression gives a higher number, 18.8 to 21.8 m/s. It reaches 12.47 m/s only for a drag area $AC_d$ of about 2 m², four times the stated one. The figure shows both: a runner in still air could not be limited by drag at 12.5 m/s, and the limit has to come from the propulsion term. The dynamics section itself solves the balance that way.

```chart
{"caption": "Drag power against speed for the frontal areas and drag coefficients the dynamics section lists (computed from ½ρAC_d v³, ρ = 1.2), with the stated available power of 2,200 and 2,500 W. Brush the speed axis around 12.5 m/s to read drag's share of the budget there; brush where the drag curves cross the power lines to see the speed at which drag alone would exhaust it.",
 "spec": {"version": "spectacular/v0", "data": {"url": "02-power.csv"},
  "fields": {"series": {"type": "nominal"}, "v_ms": {"type": "quantitative", "title": "speed (m/s)"}, "power_w": {"type": "quantitative", "title": "power (W)"}},
  "layout": {"columns": 2},
  "views": [
   {"id": "pv", "type": "scatter", "title": "Power against speed", "x": "v_ms", "y": "power_w", "color": "series", "pointSize": 2, "span": 2, "height": 320},
   {"id": "vh", "type": "histogram", "title": "Speed", "field": "v_ms", "bins": 46},
   {"id": "ser", "type": "bars", "title": "Curve", "field": "series"}]}}
```

The first of the section's other results is a muscle force limit of about 1.5 times body weight (1,250 N), which it notes is lower than the friction limit of the shoe on the track. Hence, it says, "muscle, not friction, limits force production". It also gives a mechanical efficiency of 0.55–0.65 and an elastic return of 10–15 % from tendons. Finally, a bound ties the kinematic time to the power budget, $t_{100} \ge t_{\text{kin}}\,\eta_{\text{mech}}^{-1}\sqrt{P_{\text{req}}/P_{\text{avail}}}$, and "with optimal parameters" gives 9.57 s.

### Biochemistry: the phosphocreatine clock

The biochemistry section supplies the clock that limits the race's length.[^bio] Phosphocreatine is the fastest source of ATP, and it is used up in seconds. The section writes its decline as an exponential with a ripple at the stride frequency,

$$
[\mathrm{PCr}](t) = [\mathrm{PCr}]_0\,e^{-t/\tau_{\mathrm{PCr}}}\big[1 + A\cos\omega_{\text{stride}}t\big],
$$

with $\tau_{\mathrm{PCr}} \approx 9.5$ s, at which point PCr is at 37 % of its starting level, the "energy crisis". It quotes a measured fall from 26.2 ± 1.8 to 8.3 ± 2.1 mmol/kg over a maximal sprint, 68 %, which is consistent with that time constant over about 11 seconds. It gives a critical time $t_{\text{crit}} = 9.5\ln(1250/400) = 10.8$ s at which the energy supply can no longer support peak force. It also gives an empirical relation linking race time directly to the clock,

$$
t_{100} = 9.2 + 0.8\,\frac{\tau_{\mathrm{PCr}}}{9.5}.
$$

The constraint it contributes is generous: the race must be finished before $\tau_{\mathrm{PCr}}$ plus a transition margin, $t \le 9.5 + 0.5 = 10.0$ s. Every finalist in Berlin but one satisfied it.

The phosphocreatine clock is the link that *huygens* lacked. There, the barrier was a coupling decay time multiplied by an unstated logarithm. Here, the time scale of the decay is a biochemical quantity that can be measured by magnetic resonance spectroscopy, and it happens to be almost exactly as long as the race.

### Neural coupling

The neuromuscular section defines the efficiency with which the nervous system's drive becomes mechanical force, in two forms. The first is the force actually produced over the force the calcium level could support, times the cosine of a phase lag. The second is a product of four efficiencies: transmission, synchronisation, activation and mechanics.[^neuro] For elite sprinters the section puts this efficiency at 0.85–0.92. It lets the efficiency decline during the race as $\eta(t) = \eta_0[1 - \alpha(1 - e^{-t/\tau_1})]e^{-t/\tau_2}$. It also reports its explanatory power: "Neural-mechanical coupling efficiency explains 82.6% of sprint performance variance … with $r^2 = 0.826$, $r = 0.909$, $p = 0.002$ (N = 8, Berlin final)." The abstract places the same 82.6 % in a paragraph about the 25,244-performance dataset. The section attributes it to the eight finalists.

### Surface

The surface section models the track and the athlete as two masses on springs.[^surf] The track deflects under the foot, $m_{\text{eff}}\ddot z_t = k_{\text{leg}}(z_a - z_t) - k_tz_t - c_t\dot z_t$, with damping $c_t = 2\zeta\sqrt{k_tm_{\text{eff}}}$. The combined system has a frequency set by the leg and track stiffnesses in parallel. For Berlin's Mondo Super X surface it takes $k_{\text{track}} \approx 420$ kN/m and the compliance of 0.35 inherited from *huygens*. With these, contact lengthens by 6.3 % (0.078 to 0.083 s) and the step by 3.5 % (2.75 to 2.85 m). A short table lists four record races on Mondo tracks (Athens 1999, New York 2007, Beijing 2008, Berlin 2009) at compliances of 0.30–0.35. The net gain the synthesis credits to the surface is 0.05 s.

## Four constraints, one theorem

With the sections in hand, the synthesis collects one constraint from each:[^synth]

| Constraint | Statement | Source |
|---|---|---|
| C1, biochemical | $t \le \tau_{\mathrm{PCr}} + \sigma = 9.5 + 0.5 = 10.0$ s | biochemistry |
| C2, neural | $\eta \ge 0.75$, with $t = 9.2 + 0.8(1 - \eta)$ | neuromuscular |
| C3, biomechanical | $L \le 2.6\,L_{\text{leg}}$, $f \le 1/(t_{c,\min} + t_{f,\min})$, $v = Lf$; optimum $L = 2.77 \pm 0.03$ m, $f = 4.50 \pm 0.05$ Hz | kinematics |
| C4, power | $v_{\max} \le \sqrt[3]{2P/\rho AC_d} = 12.47$ m/s | dynamics |

The feasible region is their intersection, $\mathcal F = \mathcal C_1\cap\mathcal C_2\cap\mathcal C_3\cap\mathcal C_4$, and the limit is the point of that region with the smallest time. The manuscript forms a Lagrangian with one multiplier per constraint and applies the Karush–Kuhn–Tucker conditions. It concludes that "the unique optimal point occurs at simultaneous constraint activation", the same premise as the *huygens* capacity model: the limit is the body with every system at its edge at once. Then it computes the number, in five steps.

```chart
{"caption": "The derivation as a pipeline, one arrow per dependency, from the four constraints through the five steps of the explicit derivation to the boxed theorem (transcribed from hundred-metres-limit-derivation.tex, ll. 160–343). Click a node to highlight every route through it; C1, the biochemical bound, enters only at the end, as a check that the result is under 10 s.",
 "spec": {"version": "spectacular/v0", "data": {"url": "02-pipeline.csv"},
  "fields": {"source": {"type": "nominal"}, "target": {"type": "nominal"}},
  "layout": {"columns": 1},
  "views": [{"id": "flow", "type": "layers", "title": "From constraints to theorem", "source": "source", "target": "target", "height": 420}]}}
```

**Step 1, top speed.** From the optimal step and frequency, $v_{\max} = 2.77\times4.50 = 12.47$ m/s, which the manuscript notes "matches" the power constraint C4.

**Step 2, the velocity profile.** The manuscript takes an "empirically validated" profile in three pieces, written as a function of distance:

$$
v(x) = \begin{cases} v_{\max}\tanh(x/25) & 0 < x < 30\\ v_{\max} & 30 < x < 65\\ v_{\max}\,e^{-(x-65)/80} & 65 < x < 100\end{cases}
$$

and integrates $dt = dx/v(x)$ over each piece, giving 3.75, 2.81 and 2.86 s, a kinematic total of 9.42 s.

**Step 3, neural coupling.** It first corrects the kinematic time multiplicatively for coupling efficiency, $t = t_{\text{kin}}/\eta^{0.8}$, and with $\eta = 0.893$ obtains 10.23 s. The next line of the manuscript reads, verbatim:

```pull
Wait—this exceeds kinematic time! The correction should be: t_actual = t_kinematic + Δt_coupling
```

It switches to the additive form taken from constraint C2, $\Delta t = 0.8(1 - \eta) = 0.8\times0.107 = 0.086$ s.

**Step 4, the total.** Reaction, kinematic time, coupling and the surface's benefit:

$$
t_{\text{total}} = 0.145 + 9.42 + 0.086 - 0.05 = 9.601\ \text{s}.
$$

**Step 5, the uncertainty.** Four independent contributions, of 0.02, 0.01, 0.015 and 0.01 s, combine in quadrature to $\sigma = \sqrt{0.0004 + 0.0001 + 0.000225 + 0.0001} = 0.027$ s.

**The theorem.** $t_{100,\text{theoretical}} = 9.57 \pm 0.03$ s. Its proof repeats the steps, arrives at "$t = 0.145 + 9.42 + 0.086 - 0.05 = 9.60$ s", and closes: "Rounding to measurement precision (0.01s timing): $t = 9.57$–$9.60$ s. Central value: **9.57 ± 0.03 s**."

### Reading the working

The figure below lays the arithmetic out as a waterfall, each term an interval from the running total before it to the running total after. The figure also shows the other routes the manuscript takes to nearly the same place.

```chart
{"caption": "The arithmetic of the limit as cumulative intervals: each term runs from the total before it to the total after it. Four routes from the manuscript: Step 4 of the synthesis (9.601 s), the kinematics section's total (9.565 s), the race-phases sum (9.50 s), and Step 3's first, multiplicative attempt (10.23 s as printed), with the boxed theorem. Brush the time axis between 9.4 and 9.7 s to see which terms land each route where it ends.",
 "spec": {"version": "spectacular/v0", "data": {"url": "02-ledger.csv"},
  "fields": {"route": {"type": "nominal", "domain": ["Step 4 (l. 302)", "kinematics.tex (l. 430)", "race-phases.tex (l. 328)", "Step 3, first attempt (l. 276)", "boxed theorem (l. 330)"]},
   "term": {"type": "nominal"}, "low_s": {"type": "quantitative", "title": "running total (s)"}, "high_s": {"type": "quantitative"}, "value_s": {"type": "quantitative", "title": "term (s)"}},
  "layout": {"columns": 2},
  "views": [
   {"id": "wf", "type": "interval", "title": "Running totals, route by route", "low": "low_s", "high": "high_s", "label": "route", "color": "term", "span": 2, "height": 420},
   {"id": "rt", "type": "bars", "title": "Route", "field": "route"},
   {"id": "tm", "type": "bars", "title": "Term", "field": "term"}]}}
```

Three things stand out when the working is followed.

The first is where the boxed value comes from. The kinematic total, reaction plus the three segments, is 0.145 + 3.75 + 2.81 + 2.86 = 9.565 s, which rounds to 9.57. The two corrections added in Step 4 nearly cancel, +0.086 for coupling and −0.05 for the surface, and their net +0.036 s is what takes 9.565 to 9.601. The theorem's central value therefore coincides with the kinematic total of the kinematics section. The full synthesis lands 0.03 s above it, at the edge of the stated uncertainty, and the proof's phrase "9.57–9.60 s" covers both. The race-phases route reaches 9.50 s and then adds its 0.07 s of precision to reach 9.57 as well. Several roads, in other words, lead to within 0.03 s of the record, and the manuscript reports the one at 9.57.

The second is the multiplicative attempt. Dividing by $\eta^{0.8}$ with $\eta < 1$ always lengthens the time, and by a lot. With $\eta = 0.893$ the factor is $0.893^{-0.8} = 1.095$, which takes 9.42 s to 10.31 s (the manuscript prints 1.086 and 10.23 s). The manuscript catches this in its own text, and the correction it chooses, the additive term from constraint C2, is the one the neural section had derived. Leaving the false start on the page is an unusual and useful choice; it shows exactly which modelling decision moved the result by seven tenths of a second.

The third concerns Step 2, and it is the place where the derivation's numbers rest on something other than the formula printed beside them. The three segment times can be checked by doing the integrals:

- The middle segment is exact: $35/12.47 = 2.807$ s.
- The last segment, integrated as written, is $\int_{65}^{100} e^{(x-65)/80}\,dx/12.47 = \frac{80}{12.47}\big(e^{35/80} - 1\big) = 3.52$ s, not 2.86 s. The profile also implies a finishing speed of $12.47\,e^{-35/80} = 8.05$ m/s, a third below top speed.
- The first segment has no finite value. Near the start $\tanh(x/25) \approx x/25$, so the integrand behaves like $25/(12.47x)$, whose integral diverges logarithmically at $x = 0$. Any profile written as a function of distance that begins at zero speed has this property, because a runner at rest takes forever to cover the first millimetre at that speed. Models of acceleration are written in time for exactly this reason. Starting the integral 1 m out gives 7.28 s; starting it at 5.76 m gives 3.75 s.

The stated segment times are, however, very close to measured ones. Bolt's Berlin phases in the race-phases table are 3.78, 2.77 and 2.86 s, and his split table puts 65–100 m at 2.86 s exactly. The derivation's 3.75, 2.81 and 2.86 s read as the optimal phase times of the race-phases section, carried into the synthesis, with the closed-form profile describing their shape. The figure shows the profile against the Berlin segment speeds.

```chart
{"caption": "The velocity profile stated in Step 2, v(x) = 12.47 tanh(x/25), then 12.47, then 12.47 exp(−(x−65)/80) (computed), against the ten-metre segment speeds of the top three in Berlin (split table, set A). Brush 65–100 m: the stated profile falls to 8 m/s at the line, while the Berlin speeds stay near 12. Brush the first 10 m to see the start, where the profile and a race from rest part company.",
 "spec": {"version": "spectacular/v0", "data": {"url": "02-profile.csv"},
  "fields": {"series": {"type": "nominal", "domain": ["stated profile v(x), l. 261", "Berlin splits, Bolt (set A)", "Berlin splits, Gay (set A)", "Berlin splits, Powell (set A)"]},
   "x_m": {"type": "quantitative", "title": "distance (m)"}, "v_ms": {"type": "quantitative", "title": "speed (m/s)"}},
  "layout": {"columns": 2},
  "views": [
   {"id": "vx", "type": "scatter", "title": "Speed against distance", "x": "x_m", "y": "v_ms", "color": "series", "pointSize": 3, "span": 2, "height": 340},
   {"id": "xh", "type": "histogram", "title": "Distance", "field": "x_m", "bins": 50},
   {"id": "sr", "type": "bars", "title": "Series", "field": "series"}]}}
```

None of this changes the structure of the argument, which is a sum of phase times, a top speed from step geometry, and corrections from coupling and the surface. It changes where the number comes from: the 9.57 is anchored to the Berlin phases as much as derived from the profile.

```aside The exact model of Step 2, and what its integrals give
With $v_{\max} = 12.47$ m/s:
$$\int \frac{dx}{v_{\max}\tanh(x/25)} = \frac{25}{v_{\max}}\ln\sinh\frac{x}{25},$$
so $t_{0\text{–}30} = \frac{25}{v_{\max}}\big[\ln\sinh(1.2) - \ln\sinh(\varepsilon/25)\big]$, which grows without bound as the lower limit $\varepsilon \to 0$ (7.28 s from 1 m, 11.90 s from 0.1 m; 3.75 s requires $\varepsilon = 5.76$ m).
$$t_{30\text{–}65} = \frac{35}{v_{\max}} = 2.807\ \text{s},\qquad t_{65\text{–}100} = \frac{80}{v_{\max}}\big(e^{35/80} - 1\big) = 3.521\ \text{s}.$$
The printed values are 3.75, 2.81 and 2.86 s (ll. 266–268). The kinematic total used in Step 4 is their sum, 9.42 s. The script `scripts/02-hehahe-limit.py` evaluates these integrals.
```

### What else the derivation claims

The manuscript surrounds the theorem with tests of it. A necessity lemma removes one constraint at a time. Without biochemistry the predicted limit falls to about 8.5 s, without the neural constraint to about 9.2 s, without biomechanics to 7.8 s, and without the power constraint to zero. Each is therefore needed. A comparison table sets the oscillatory model against three others, and a sensitivity table varies each parameter by ±10 %.

```chart
{"caption": "Two tables from the derivation as intervals, each band on its own scale: the limits predicted by four kinds of model (ll. 404–416), and the change in 100 m time for a ±10 % change in each parameter (ll. 423–440). Values as stated in the manuscript.",
 "spec": {"version": "spectacular/v0", "data": {"url": "02-claims.csv"},
  "fields": {"table": {"type": "nominal"}, "item": {"type": "nominal"}, "low": {"type": "quantitative"}, "high": {"type": "quantitative"}},
  "layout": {"columns": 3},
  "views": [
   {"id": "cl", "type": "interval", "title": "Model limits and sensitivities", "low": "low", "high": "high", "label": "table", "color": "item", "scale": "label", "span": 2, "height": 300},
   {"id": "tb", "type": "bars", "title": "Table", "field": "table"}]}}
```

The model comparison gives the oscillatory framework a root-mean-square error of 0.069 s and $r^2 = 0.950$, against 0.12–0.25 s and 0.31–0.68 for energy-only, force–velocity and neural-recruitment models. The sensitivity table makes stride length and frequency the dominant parameters, ±0.34 and ±0.32 s for ±10 %. In the derivation's own Step 2 every segment time scales as $1/v_{\max}$ and $v_{\max} = Lf$, so a 10 % change in $L$ alone would move the kinematic total by about 0.9–1.0 s. The table's smaller figures imply that other parts of the model absorb part of the change.

### Validation

The validation section describes three levels of data. The first is the Berlin championships, "N = 73 performances (prelims, semis, final)". The Berlin performances are said to have electromyography (EMG) and other recordings, "EMG, force plate, motion capture data", and "split times at 10m intervals". The second is the 25,244 athletes, the author's record of everyone who has run the 400 metres since the first modern Olympics. The third is 37 world records from 1912 to 2025. Of these, the repository contains the Berlin final's splits and anthropometry (the table behind the prologue's figures) and a list of world records. The 400-metre dataset is kept outside it, and the laboratory measurements are described, not committed.[^data]

For the final it reports a leave-one-out cross-validation: each finalist's time predicted by a model fitted to the other seven.

```chart
{"caption": "Leave-one-out predictions for the eight Berlin finalists, as tabulated in the derivation (ll. 605–628): actual against predicted time, and the residual for each runner. The stated RMSE is 0.024 s; recomputed from the table it is 0.0235 s. Click a runner to find him in both panels.",
 "spec": {"version": "spectacular/v0", "data": {"url": "02-loocv.csv"},
  "fields": {"athlete": {"type": "nominal", "domain": ["Bolt", "Gay", "Powell", "Bailey", "Thompson", "Chambers", "Burns", "Patton"]},
   "actual_s": {"type": "quantitative", "title": "actual time (s)"}, "predicted_s": {"type": "quantitative", "title": "predicted time (s)"}, "residual_s": {"type": "quantitative", "title": "predicted − actual (s)"}},
  "layout": {"columns": 3},
  "views": [
   {"id": "ap", "type": "scatter", "title": "Predicted against actual", "x": "actual_s", "y": "predicted_s", "color": "athlete", "pointSize": 7},
   {"id": "res", "type": "strip", "title": "Residuals", "x": "residual_s", "y": "athlete", "color": "athlete"},
   {"id": "who", "type": "bars", "title": "Runner", "field": "athlete"}]}}
```

The residuals are all within 0.03 s, and the stated error of 0.024 s is reproduced from the table to within rounding. The model that produced the predictions is not among the committed scripts. A related script in the repository, `performance_distribution.py`, generates its predicted values by adding random noise to the observed times. Its comment reads "These are synthetic but realistic predictions based on the model".[^synthetic] The table is best read as the manuscript's statement of how close the model came, not as output that can be regenerated.

A further table compares Bolt's measured parameters with the theory's optima, and they agree nearly perfectly. The table gives step 2.77 m against 2.77 ± 0.03, frequency 4.50 Hz against 4.50 ± 0.05, and peak speed 12.42 m/s against 12.47 ± 0.15. Contact is 0.080 s, coupling 0.893 and reaction 0.146 s, and the final time is 9.58 against 9.57 ± 0.03. The agreement is close by construction in several rows, because the optima were taken from Bolt's values in the kinematics section. The manuscript reads it as evidence that Berlin was the limit realised, and computes the probability that seven parameters should all be at their optima together, $(0.68)^7 = 0.047$.

### A century in one figure

The abstract sets the result in history: a sixteen-year plateau since Berlin, with "p=0.148 for the improvement trend", read as evidence that the record has reached a physical limit. A script in the repository draws that history from a hard-coded list of 19 world records from 1912 to 2009 and 31 championship winning times from 1968 to 2023. It adds a step function labelled "theoretical limit model" that falls from 10.0 to 9.90, 9.75, 9.65 and finally 9.57.[^hist]

```chart
{"caption": "The men's 100 m world record, championship winning times and the step function the repository calls its theoretical limit model, from upward/hundred/historical_progression.py. Click a series to isolate it; brush a span of years to compare the record's steps with the model's.",
 "spec": {"version": "spectacular/v0", "data": {"url": "02-history.csv"},
  "fields": {"series": {"type": "nominal", "domain": ["world record", "championship winner", "model limit (step function)"]},
   "year": {"type": "quantitative", "title": "year"}, "time_s": {"type": "quantitative", "title": "time (s)"}},
  "layout": {"columns": 2},
  "views": [
   {"id": "hist", "type": "scatter", "title": "A century of the 100 m", "x": "year", "y": "time_s", "color": "series", "pointSize": 4, "span": 2, "height": 340},
   {"id": "tm", "type": "histogram", "title": "Times", "field": "time_s", "bins": 40},
   {"id": "sr", "type": "bars", "title": "Series", "field": "series"}]}}
```

The record has fallen in steps of a few hundredths for most of a century, with two large drops. The first came in 1968; the second was the two Bolt records of 2008 and 2009, which together took 0.16 s off the 9.74 of 2007. The model's step function is a description of how the limit has been understood over time, not a fit; it reaches 9.57 in 2009 and stays there. Championship winning times since Berlin have stayed between 9.63 and 9.92 s.

The manuscript's first figure caption, finally, quotes one more limit, set against the world record (WR): an "Absolute Minimum (Physical Laws)" of 9.27 ± 0.15 s, "96.8 % of WR". It splits an improvement potential of 0.31 s between coupling (0.10 s), energy (0.08 s), biomechanics (0.07 s) and anthropometry (0.06 s). The figure itself, `absolute_limit_derivation.png`, is generated by a script in the repository and not committed. The two numbers coexist in the paper: 9.57 as the limit of a human body like those that ran in Berlin, 9.27 as the floor the laws of physics would allow.

## The longer race

The repository's interest did not stop at 100 metres, and its 400-metre work is where the programme's earlier repository, *homo-veloce*, had pointed (Chapter 4). In the same January commit, a derivation of the 400-metre limit combines three classical models.[^four] The first is Keller's model, $m\dot v = F_{\max} - kv$. It treats a runner as a mass driven by a constant force against a linear resistance, and gives the familiar saturating speed $v = v_{\max}(1 - e^{-t/\tau})$ and distance $x(t) = v_{\max}(t + \tau e^{-t/\tau} - \tau)$. Fatigue is the product of phosphocreatine depletion and muscle acidosis,

$$
f(t) = \big[\alpha + (1-\alpha)e^{-t/\tau_{\mathrm{PCr}}}\big]\big[1 - k_{pH}\,\Delta pH_{\max}(1 - e^{-t/\tau_{pH}})\big],
$$

with $\tau_{\mathrm{PCr}} = 11$ s and $\tau_{pH} = 28$ s, and a mean absolute error of 0.18 s over 915 Olympic performances. Mureika's model of running a bend, $v_{\text{curve}} = v_{\text{straight}}\exp(-\lambda^2/R)$, adds a penalty for the inside lanes: 0.31 s in lane 1, with a radius of 36.80 m, against 0.20 s in lane 8. And an extreme-value fit to the best times, a Gumbel distribution with $\mu = 43.82$ s and $\beta = 0.31$ s, extrapolates to about 43.12 s. The stated result is $T_{\min} = 42.87 \pm 0.14$ s, with Wayde van Niekerk's 43.03 s, run in lane 8, "at the 98.9th percentile".

This work rests on the largest dataset in the programme: 1,374 Olympic 400-metre entrants with their height, mass, age and nation. For 1,057 of them it is extended with 58 columns of body-segment masses, limb lengths, stiffness and power estimates computed from height and mass. It is also merged with national economic indicators. File names in that folder carry timestamps from November 2024, nearly a year before *huygens*; the data appears to be the oldest material in the programme.

## A different argument, in May 2026

One more manuscript changes the frame again. Committed on 27 May 2026 as an "opinion piece", it asks whether performance-enhancing substances matter at the limit of sprinting. It argues that they do not.[^enh] Performance, it proposes, runs on two substrates on very different time scales. One is a reflex substrate acting within about 50 ms, which elite training saturates; the other, near 500 ms, is cognitive. A drug can only act on a substrate that is not already saturated, so at the limit it has nothing to work on. Its evidence includes a table of the fifteen fastest 100-metre times, thirteen of them held by athletes flagged for doping at some point: "none of these 13 beat the fastest-recorded time". It also includes a within-subject comparison: Bolt's Beijing 9.69 against his Berlin 9.58, where "the field difference extracted 0.11 seconds". The Berlin race appears here neither as a predetermined coordinate nor as the intersection of four constraints, but as the product of a field of runners who pushed each other.

## Where the work went next

Over the following months the repository turned toward the body's internal circuitry. A site called Olduvai Gorge collected pose-annotated sprint videos and a series of papers on the musculoskeletal system as a closed electrical circuit. And in August 2026 the repository acquired a programming language for that circuit. When the README was brought up to date on 23 August, it opened with the language, Vitruvius. The `predict-sprint` usage block was still there, further down; Bolt was no longer at the top. The only sprint the front page now mentioned was a 94-second training run of the author's, used to show what a shoe pod and a watch can and cannot say about force.

That shift, from a limit to a language, is the subject of the next chapter. It looks like a departure, and in one sense it is: the question of 9.57 or 9.58 drops out entirely. In another sense it is the same programme taking its own premise seriously. The coupled oscillators of *huygens* and the constraint network of the derivation are both closed systems, and the new language makes closure the thing every model must state.

```repo
hehahe
```

[^first]: Commit ba39e5c, 8 October 2025; the first README text is db0ebc8 the same day. [github.com/fullscreen-triangle/hehahe](https://github.com/fullscreen-triangle/hehahe).
[^ch26]: [`docs/biomechanics/hundred-berlin-metres.tex`](https://github.com/fullscreen-triangle/hehahe/blob/HEAD/docs/biomechanics/hundred-berlin-metres.tex), 412 lines, with a compiled PDF beside it. The 9.56 sentence is at line 21 (restated at line 309), the extreme-value summary at lines 29–34, conditions at lines 71–75 and rounds at lines 132–144. Biomechanics are at lines 210–220, the probability chain at lines 313–324, the closing sections from line 375.
[^hm]: [`docs/biomechanics/hundred-metres.tex`](https://github.com/fullscreen-triangle/hehahe/blob/HEAD/docs/biomechanics/hundred-metres.tex), 324 lines: top speed at line 121, the resonator at line 154, optimal cadence at line 233.
[^dataset]: Commit e9f2ff2, "dataset", 25 January 2026.
[^deriv]: [`upward/docs/hundred/limit/hundred-metres-limit-derivation.tex`](https://github.com/fullscreen-triangle/hehahe/blob/HEAD/upward/docs/hundred/limit/hundred-metres-limit-derivation.tex), with its sections in `upward/docs/hundred/limit/sections/`. Performance function at line 97.
[^phases]: [`sections/race-phases.tex`](https://github.com/fullscreen-triangle/hehahe/blob/HEAD/upward/docs/hundred/limit/sections/race-phases.tex): phases from line 10, block force at line 52, energy at line 81, horizontal force at line 92, acceleration at line 122. Deceleration is at lines 200–206, coherence at line 267, the phase table and temporal bound at lines 300–333.
[^kin]: [`sections/kinematics.tex`](https://github.com/fullscreen-triangle/hehahe/blob/HEAD/upward/docs/hundred/limit/sections/kinematics.tex): stride geometry at line 21, optimal step at line 87, contact time at lines 109–130, constraints at lines 182–188, the limits at lines 358 and 385, the total at line 430.
[^dyn]: [`sections/dynamics.tex`](https://github.com/fullscreen-triangle/hehahe/blob/HEAD/upward/docs/hundred/limit/sections/dynamics.tex): drag at lines 331–368, the muscle force limit near line 397, the power balance at lines 406–425, the closed form at line 440, the summary and bound at lines 490–512.
[^bio]: `sections/biochemical-processes.tex`: PCr at line 46, the 37 % at line 58, the critical time at line 227, the bound at line 264, the measured fall at line 342, the empirical relation at line 354.
[^neuro]: `sections/neuromuscular-excitation.tex`: efficiency at lines 214 and 225, the 82.6 % at lines 254–259, the time course at line 402.
[^surf]: `sections/surface.tex`: the two-mass model at line 12, the Berlin track at line 39, contact and step at lines 190 and 218, the record table at lines 320–323.
[^synth]: The synthesis in the main file: constraints at lines 160–202, the feasible region at line 214, the Lagrangian at line 226, Steps 1–5 at lines 247–321, the theorem and proof at lines 330–343.
[^data]: Main file, lines 500–520. The necessity lemma, model comparison and sensitivity tables follow the theorem (lines 350–440); the comparison with Bolt's parameters is at lines 570–591.
[^synthetic]: [`upward/hundred/performance_distribution.py`](https://github.com/fullscreen-triangle/hehahe/blob/HEAD/upward/hundred/performance_distribution.py), lines 30–52. The leave-one-out cross-validation table is at lines 605–628 of the main file.
[^hist]: [`upward/hundred/historical_progression.py`](https://github.com/fullscreen-triangle/hehahe/blob/HEAD/upward/hundred/historical_progression.py), lines 26–78. The script also holds a "top 10 average" series of 56 values falling smoothly from 10.15 to 9.58, not shown here.
[^four]: `upward/docs/four-hundred/limit/four-hundred-limit-derivation.tex` and its sections (`energetic-constraints.tex`, `curve-dynamics-integration.tex`, `extreme-value-analysis.tex`); the data in `upward/four-hundred/`.
[^enh]: `olduvai-gorge/publications/enhanced-opinion/publication/speed-decomposition-in-elite-sprinters.tex`, 900 lines: the theorems at lines 269–561, the Beijing–Berlin comparison at line 540, the records table at lines 824–838.

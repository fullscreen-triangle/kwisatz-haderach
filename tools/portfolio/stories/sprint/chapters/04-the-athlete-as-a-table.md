+++
title = "The athlete as a table"
dek = "Before the oscillators there was a database. A single commit in April 2025 laid out a data model of the sprinting body, from stadiometer to genome, aimed at the 400 metres. It holds models and no data, and its models, run, say more than its README does."
part = "athlete-data"
repos = ["homo-veloce"]
assets = [{ name = "04-holocene-human-logo.png", repo = "homo-veloce", path = "holocene_human_logo_v2.png" }]
+++

The repositories of Part I wrote the body as equations and asked the equations for a limit. The second part of the book follows a different instinct: to hold the athlete as data, measured as completely as possible, and to let the relationships come out of the measurements. The first repository in that line is also the oldest in this book. Its only commit is dated 25 April 2025, five months before *huygens*, with the message "motion capture system integration".[^commit]

The repository is called *homo-veloce*, but its README calls the project "Holocene-Human". The name sits under a logo of a seated hominin holding a microscope in one hand and a sickle in the other, a fire burning between his feet. The tagline reads "Seeing is not enough, Feeling is not enough, One has to believe". The aim is stated in its first paragraph:

> This repository contains the implementation of a comprehensive framework for developing an advanced human body metrics model specifically tailored for sprint performance optimization, with particular focus on 400m events.

```image
{"src": "04-holocene-human-logo.png", "alt": "Stylised yellow figure of a seated early human on a black ground, holding a microscope and a sickle, with a purple fire burning in front of him.", "caption": "The Holocene-Human logo from the homo-veloce repository: tools of the field and of the laboratory, and a fire."}
```

The 400 metres, not the 100. The Berlin final appears nowhere in this repository; Bolt's name occurs only in lists of surnames used to generate synthetic betting data and in usage examples. The repository belongs in this book because of what it designs: a data model of a sprinting body and a way of turning physical models into training material for a language model. The data model is complete enough to describe one person from their bones to their bloodwork. Both ideas return, transformed, in later parts.

## A body in twelve layers

The README describes the goal as "a holistic digital representation of the human male body in athletic contexts". The README also describes the aim, to "establish predictive relationships between body metrics and athletic performance, culminating in a specialized language learning model (LLM) capable of providing expert-level insights for performance optimization". The repository's 72 files, 52 of them Python with about 26,000 lines of code between them, are laid out as a pipeline that carries a body from measurement to language.[^tree]

The first layer is collection, and its breadth is the clearest statement of what the model means by "a body". There are collectors for four families of consumer wearables (Fitbit, Garmin, Withings and Oura), for blood tests, for genomic data and for the gut microbiome. Others collect environmental conditions from public weather and air-quality services, and benchmark datasets in physiology and metabolomics. Each is a different instrument trained on the same person, the kind of list the prologue gave for the sprinter behind the programme.

Under the collectors sits a measurement protocol. `docs/protocols/anthropometric_protocol.md` specifies how a body is to be measured before any of it becomes data. It covers equipment (a stadiometer, calibrated scales, anthropometers, skinfold calipers), the preparation of the room and the participant, and lengths, breadths, circumferences and skinfolds at named landmarks. Then comes the advanced layer: whole-body composition by dual-energy X-ray absorptiometry (DXA), three-dimensional body scanning, bioelectrical impedance, and ultrasound imaging of muscle architecture, fascicle length and pennation angle. It closes with quality control during and after each session and with data security. The protocol is the part of the repository that most resembles a laboratory's standard operating procedure. It is also the part that would matter most if the database were ever filled: a model of a body is only as good as the consistency with which its numbers were taken.

Then come processing (a quality monitor, a lineage tracker that records which transformation produced which dataset, and an integrated processor), the models, the features, the language-model training and a sub-project with its own README. The models are where the theory lives, and they are what this chapter evaluates.

What the repository does not hold is data. The `data/`, `notebooks/` and `tests/` folders the README describes are absent. Its `pyproject.toml` is empty, and two of its model files, `energy_model.py` and `fatigue_model.py`, are a single byte each. A project timeline plans 36 months, with the recruitment of an elite sprint cohort of 20, a developmental group of 40 and a control group of 40; only the first two months' items are ticked. Nothing here runs end to end without external data. But the models can be run on their own, and they are written down exactly.

## The stride model

The core of the physical layer is `stride_model.py`, a 27-kilobyte module whose docstring describes "physics-based models for analyzing and predicting stride parameters", built on "established biomechanical principles".[^stride] It starts from a body and speed $v$. The body is given by its height $h$ and mass $m$. The model also starts from a table of constants labelled "from literature for elite sprinters": a sprinting stride of 1.35 body heights at moderate speed, and a maximum horizontal force of 23 N per kilogram. The table also gives contact times between 0.085 and 0.200 s, stride frequencies between 3.8 and 4.8 Hz, and an optimal stride of 2.5 leg lengths.

The model is a set of laws, each a function of speed.

**Stride length** grows with speed and saturates, with a 1 % reduction per metre per second above 10.5 m/s, "evidence of stride length plateauing and even decreasing slightly at maximum velocity":

$$
L(v) = h\Big[1.35 + 0.08\,v\,\big(1 - e^{-v/12}\big)\Big]\times\begin{cases}1 & v \le 10.5\\ 1 - 0.01(v - 10.5) & v > 10.5.\end{cases}
$$

**Stride frequency** is speed over length, held inside the elite band, with a ceiling lowered for tall athletes by 0.01 Hz per centimetre above 180 cm:

$$
f(v) = \operatorname{clip}\!\Big(\frac{v}{L(v)},\ 3.8,\ 4.8 - \max\big(0,\ 0.01(h_{\text{cm}} - 180)\big)\Big).
$$

**Contact time** falls exponentially with speed toward its minimum:

$$
t_c(v) = \operatorname{clip}\big(0.200\,e^{-0.15v} + 0.085,\ 0.085,\ 0.200\big).
$$

**Forces.** Vertical force is a constant 2.2 body weights. Horizontal force falls linearly with speed, from 23 N/kg at rest to zero at 12 m/s, labelled a "Simplified Hill's equation"; impulse is that force times the contact time, and power is force times speed:

$$
F_v = 2.2\,mg,\qquad F_h = 23\,m\,\Big(1 - \frac{v}{12}\Big),\qquad J = F_h\,t_c,\qquad P = F_h\,v .
$$

**Energy cost** rises quadratically as the stride departs from 2.5 leg lengths, with the leg taken as 0.53 of height:

$$
c = 1 + 0.15\Big(\frac{L}{0.53\,h} - 2.5\Big)^2 .
$$

Each law is simple and each is a defensible first approximation. Taken together they define a body as a handful of curves. The figure lets a reader see those curves for three bodies: 170 cm and 68 kg, the model's default of 180 cm and 75 kg, and 195 cm and 94 kg. The last pair is the height and mass the programme's Berlin table gives for Bolt. The bodies are inputs, not athletes.

```chart
{"caption": "The homo-veloce stride model evaluated for three bodies over 3–12 m/s (computed from stride_model.py's equations; the repository holds no data). Brush a band of speeds in the first panel and follow it through the others; compare the raw frequency v/L with the clipped frequency the model returns, and see where the clip binds. Click a body to isolate it.",
 "spec": {"version": "spectacular/v0", "data": {"url": "04-stride.csv"},
  "fields": {"body": {"type": "nominal", "domain": ["170 cm, 68 kg", "180 cm, 75 kg (default)", "195 cm, 94 kg"]},
   "v_ms": {"type": "quantitative", "title": "speed (m/s)"}, "length_m": {"type": "quantitative", "title": "stride length L (m)"},
   "freq_raw_hz": {"type": "quantitative", "title": "v / L (Hz)"}, "freq_clipped_hz": {"type": "quantitative", "title": "frequency returned (Hz)"},
   "contact_ms": {"type": "quantitative", "title": "contact time (ms)"}, "f_horizontal_n": {"type": "quantitative", "title": "horizontal force (N)"},
   "power_w": {"type": "quantitative", "title": "horizontal power (W)"}, "cost_factor": {"type": "quantitative", "title": "energy cost factor"}},
  "layout": {"columns": 3},
  "views": [
   {"id": "len", "type": "scatter", "title": "Stride length", "x": "v_ms", "y": "length_m", "color": "body", "pointSize": 3},
   {"id": "frq", "type": "scatter", "title": "Raw frequency v / L", "x": "v_ms", "y": "freq_raw_hz", "color": "body", "pointSize": 3},
   {"id": "con", "type": "scatter", "title": "Contact time", "x": "v_ms", "y": "contact_ms", "color": "body", "pointSize": 3},
   {"id": "pow", "type": "scatter", "title": "Horizontal power", "x": "v_ms", "y": "power_w", "color": "body", "pointSize": 3},
   {"id": "cst", "type": "scatter", "title": "Energy cost factor", "x": "v_ms", "y": "cost_factor", "color": "body", "pointSize": 3},
   {"id": "bdy", "type": "bars", "title": "Body", "field": "body"}]}}
```

### What the curves say when they are put together

Evaluated side by side, the laws disagree with each other in an instructive way. The length law gives long strides: at 10 m/s, 3.06 m for the shortest body, 3.24 m for the default and 3.52 m for the tallest. Dividing speed by those lengths gives frequencies of 2.8 to 3.3 Hz, below the model's own floor of 3.8 Hz. So the clip binds, and the model returns 3.8 Hz, for every body at every speed from 3 to 12 m/s. The returned frequency and length then no longer multiply to the speed: at 10 m/s the default body's 3.24 m at 3.8 Hz would be 12.3 m/s. To run 10 m/s at 3.8 Hz the stride would have to be 2.63 m.

The cause is a familiar ambiguity of the field, the same one that runs through Chapter 2: whether "stride" means one step or two. The constants table quotes frequencies of 3.8–4.8 Hz, which are step rates; a sprinter takes four to five steps a second. The length law gives 1.35 body heights plus a speed term, which for a 1.8-metre runner at top speed is longer than any measured step and shorter than a full two-step stride. The solver framework, discussed below, writes a simpler version of the same law and notes that at 10 m/s it gives a ratio of 2.15 body heights, 3.9 metres for a 1.8-metre runner. The model's parts were each drawn from a source that used one convention or the other, and joining them exposes the seam. That is what evaluating a model on a grid is for.

The force law has a simpler property worth seeing. Horizontal power, $P = 23\,m\,v(1 - v/12)$, is a parabola in speed that peaks at exactly half the zero-force speed, 6 m/s, and falls to zero at 12 m/s. In this model a sprinter produces the most horizontal power at half speed. A peak at half speed is the shape of a linear force–velocity relation. The same relation is why the race model's top speed is set by where that falling force meets rising air resistance.

### The top speed, and the race

The model predicts a body's top speed by iteration. Starting from 10 m/s, it checks two constraints: whether the frequency $v/L$ would exceed the body's ceiling, and whether the available horizontal force has fallen below air resistance,

$$
F_{\text{drag}} = \tfrac12\cdot1.225\cdot0.9\cdot A\cdot v^2,\qquad A = 0.25\,h^{0.725}m^{0.425},
$$

and it raises the estimate by 2 % if neither binds, lowers it by 2 % if force falls short, or sets it to the ceiling frequency times the stride length if frequency binds. The area formula has the shape of the DuBois formula for body surface area and gives about 2.4 m² for the default body. That area is a body's whole surface rather than the 0.4–0.5 m² it presents to the air when running.

The loop runs five times. Neither constraint binds for any of these bodies in the first five steps. Every body therefore comes out at the same top speed, $10\times1.02^5 = 11.04$ m/s, set by the number of iterations rather than by the body. Solving the force–drag balance exactly instead gives 10.89, 10.91 and 10.97 m/s for the three bodies: still close together, because the force capacity grows in proportion to mass and the drag area nearly so.

The race profile then rises toward that top speed with a single exponential, $v(t) = v_{\max}\big(1 - e^{-(t - 0.15)/\tau}\big)$ with $\tau = 1.0$ s after a reaction time of 0.15 s, integrated on a 10-millisecond grid. With the iterated top speed every body finishes 100 metres in 10.21 s; with the exact balance, in 10.27 to 10.34 s, the tallest body fastest.

```chart
{"caption": "The model's 100 m race for three bodies (computed): speed rising as v_max(1 − e^{−(t−0.15)/1.0}) to the top speed the model predicts. With the code's five iterations every body reaches 11.04 m/s and finishes in 10.21 s, so their curves coincide; solving the force–drag balance exactly separates them slightly. Click a run to isolate it; brush the last 20 m in the distance panel to compare finishing speeds.",
 "spec": {"version": "spectacular/v0", "data": {"url": "04-race.csv"},
  "fields": {"body": {"type": "nominal"}, "t_s": {"type": "quantitative", "title": "time (s)"}, "x_m": {"type": "quantitative", "title": "distance (m)"},
   "v_ms": {"type": "quantitative", "title": "speed (m/s)"}, "vmax_ms": {"type": "quantitative", "title": "predicted top speed (m/s)"}},
  "layout": {"columns": 2},
  "views": [
   {"id": "vt", "type": "scatter", "title": "Speed against time", "x": "t_s", "y": "v_ms", "color": "body", "pointSize": 2},
   {"id": "vx", "type": "scatter", "title": "Speed against distance", "x": "x_m", "y": "v_ms", "color": "body", "pointSize": 2},
   {"id": "bd", "type": "bars", "title": "Run", "field": "body", "span": 2}]}}
```

A single exponential with a one-second time constant is the classic first model of sprint acceleration, Keller's runner pushing against a linear resistance, and it is the same form *hehahe*'s 400-metre derivation would start from. It reaches 63 % of top speed one second after the reaction and 95 % after three, and it never slows down, because the model's fatigue file is empty. A 100-metre race in this model is therefore a race with no deceleration phase. Chapter 2's derivation, which located Bolt's advantage precisely in how little he slowed between 65 and 100 metres, describes the part of the race this model leaves out.

## Force, velocity and the power peak

A second class in the module, `ForceVelocityModel`, describes the muscle side of the same trade-off. Its docstring and comments cite Hill's hyperbolic equation, $(F + a)(v + b) = \text{const}$, and the code implements its linear simplification, with a maximum force of 8 N/kg and an unloaded speed of 12 m/s:

$$
F(v) = F_0\Big(1 - \frac{v}{v_0}\Big),\qquad P(v) = F(v)\,v = F_0\,v\Big(1 - \frac{v}{v_0}\Big).
$$

Its `optimal_velocity()` method returns $v_0/3$, with the comment "For the simplified Hill equation, optimal velocity is v0/3". The two forms differ exactly here. For Hill's hyperbola with the typical curvature of skeletal muscle ($a/F_0 \approx 0.25$), power does peak near a third of the maximum speed. For the linear form the code implements, $dP/dv = F_0(1 - 2v/v_0)$ vanishes at $v_0/2$.

```chart
{"caption": "The linear force–velocity relation of homo-veloce's ForceVelocityModel (F0 = 8 N/kg × 75 kg, v0 = 12 m/s), with the power it implies (computed). Brush around 4 m/s, the optimum the code's comment gives (v0/3, from Hill's hyperbola), and around 6 m/s, where this linear form's power actually peaks (v0/2).",
 "spec": {"version": "spectacular/v0", "data": {"url": "04-fv.csv"},
  "fields": {"v_ms": {"type": "quantitative", "title": "velocity (m/s)"}, "force_n": {"type": "quantitative", "title": "force (N)"}, "power_w": {"type": "quantitative", "title": "power (W)"}},
  "layout": {"columns": 3},
  "views": [
   {"id": "fv", "type": "scatter", "title": "Force against velocity", "x": "v_ms", "y": "force_n", "color": "power_w", "pointSize": 4},
   {"id": "pv", "type": "scatter", "title": "Power against velocity", "x": "v_ms", "y": "power_w", "color": "force_n", "pointSize": 4},
   {"id": "vh", "type": "histogram", "title": "Velocity", "field": "v_ms", "bins": 24}]}}
```

At 4 m/s the linear model delivers 1,600 W; at 6 m/s, 1,800 W. The difference is a reminder that the hyperbola and its linear simplification describe different muscles. Hill's curve, which Chapter 3's Thelen model implements in full, is concave: force drops steeply at first and then levels off, so the best trade between force and speed comes early. A straight line drops at a constant rate, and the best trade sits in the middle.

## Fitting a model to a person

The repository's second model, `PersonalizedStrideModel`, inherits the stride laws and adapts them to one athlete.[^personal] It is given a table of that athlete's running at several speeds. The table holds velocity with any of measured stride length, stride frequency or contact time. For each measured quantity, the model finds a single multiplicative factor that brings the population law closest to the measurements in the least-squares sense, searched within ±20 %:

$$
\lambda_L^\ast = \arg\min_{0.8\le\lambda\le1.2}\ \sum_k\big(L_k - \lambda\,L(v_k)\big)^2,
$$

and likewise for frequency and contact time. A companion class, `AthleteDataManager`, loads each athlete's data from a directory, fits a personalised model, saves it, and compares athletes against one another.

The design is modest and sound. Three scale factors per person are few enough to estimate from a handful of runs, and they leave the shape of each law intact. They are also directly interpretable: an athlete with $\lambda_L = 1.08$ takes strides 8 % longer than the population law predicts at every speed. The bound of ±20 % encodes a prior that no person departs from the population by more than that. What the design cannot do is change the shape of a law. An athlete whose stride length levels off earlier than the population's would therefore be fitted by a compromise factor that is wrong at both ends. It is a data model in the strict sense: a schema for what a person adds to a population, chosen to be small.

The wearable interfaces in `wearable_sensors.py` show the same attitude to sensors. Steps are detected from the magnitude of a three-axis accelerometer by a fourth-order Butterworth low-pass filter applied forwards and backwards (so it adds no delay). The filter's cut-off is at 5 % of the Nyquist frequency, and a peak search follows, with peaks at least half a second apart. Satellite positions become distance; heart rate becomes training zones; and a class combines the sensors to estimate stride parameters and energy expenditure. Those defaults suit walking and jogging. At a sprinter's four to five steps a second, a minimum spacing of half a second between peaks would count every second step. A cut-off of a few hertz at typical wearable sampling rates sits below the step frequency itself, so a sprint session would need its own settings. The 400-metre focus of the repository makes that a natural next step; the repository stops before it.

## Solvers that explain themselves

The idea the README calls "a key innovation" is not in the biomechanics at all. It is in `solver_framework.py`, and it is about language.[^solver] The module defines four "solvers": anthropometric, biomechanical, environmental and physiological, each a set of small physical calculations. Every calculation returns two things: a number, and a "solution trace", a list of the steps that produced it, written out in words and arithmetic. A master solver parses a natural-language question, routes it to the right solver, and returns the answer with its trace. Its examples: "How does a 2 m/s headwind affect a 100m sprint time of 10.0 seconds?" and "If an athlete runs 10.2s at sea level, what time might they achieve at 1500m altitude?" A further method assembles the question, the trace and the numeric answer into what the code calls a distillation trio.

The point of the trace is the README's teacher–student architecture: "Complex physics-based solvers (teachers) distill knowledge into neural network models (students)". The solver is slow and exact and can explain itself; a language model trained on thousands of question–trace–answer trios might learn to answer the same questions quickly, and to show working of the same form. A `NumericToTextConverter` does the same for single measurements, turning a value into a sentence with a reference range and an interpretation, so that a body's numbers can become training text. An example, for body mass index (BMI), is "The BMI is 23.1, which is considered normal weight".

The environmental solver gives the clearest example of a calculation with its trace. Wind is handled by an empirical correction,

$$
\Delta t = a\,w\,(1 - b|w|),
$$

with $(a, b) = (0.055, 0.03)$ for the 100 metres and $(0.09, 0.04)$ for the 200. A tailwind is positive and makes the race faster. The term $1 - b|w|$ makes each extra metre per second worth slightly less than the last. For readings above +2.0 m/s the trace adds "For record purposes, wind readings over +2.0 m/s are not acceptable", followed by "This calculation still provides the physical effect regardless of record eligibility". Under this formula, the +0.9 m/s that two of the programme's files record for the Berlin final was worth 0.048 s.

```chart
{"caption": "The environmental solver's wind correction, Δt = a·w·(1 − b|w|), for the 100 m and 200 m (computed from solver_framework.py). Positive wind is a tailwind and the gain is the time saved. Click 'over +2.0 m/s' to see the readings that would not count for a record; brush near +0.9 m/s for the Berlin final's recorded wind.",
 "spec": {"version": "spectacular/v0", "data": {"url": "04-wind.csv"},
  "fields": {"event": {"type": "nominal"}, "legality": {"type": "nominal", "domain": ["record-legal", "over +2.0 m/s"]},
   "wind_ms": {"type": "quantitative", "title": "wind (m/s, + tailwind)"}, "gain_s": {"type": "quantitative", "title": "time gained (s)"}},
  "layout": {"columns": 3},
  "views": [
   {"id": "w", "type": "scatter", "title": "Time gained against wind", "x": "wind_ms", "y": "gain_s", "color": "event", "pointSize": 3, "span": 2},
   {"id": "lg", "type": "bars", "title": "Record status", "field": "legality"}]}}
```

Altitude is handled through air density. The solver takes the barometric formula for an isothermal atmosphere at 20 °C,

$$
\frac{P}{P_0} = \exp\!\Big(-\frac{gMh}{RT}\Big),
$$

assumes density falls in the same ratio, and scales the sea-level time by an event-specific coefficient times the fractional loss of density: $\Delta t = t_{\text{sea}}\,k\,(1 - \rho/\rho_0)$. The coefficient $k$ is 0.03 for the 100 metres, 0.025 for the 200 and 0.018 for the 400.

```chart
{"caption": "The environmental solver's altitude correction (computed from solver_framework.py): isothermal air density against altitude, and the time gained for sea-level times of 10.0 s (100 m), 20.0 s (200 m) and 45.0 s (400 m). Brush an altitude band, for instance 2,000–2,300 m, to read the density ratio and gain for each event there.",
 "spec": {"version": "spectacular/v0", "data": {"url": "04-altitude.csv"},
  "fields": {"event": {"type": "nominal", "domain": ["100 m", "200 m", "400 m"]}, "altitude_m": {"type": "quantitative", "title": "altitude (m)"},
   "density_ratio": {"type": "quantitative", "title": "ρ / ρ0"}, "gain_s": {"type": "quantitative", "title": "time gained (s)"}},
  "layout": {"columns": 2},
  "views": [
   {"id": "gain", "type": "scatter", "title": "Time gained against altitude", "x": "altitude_m", "y": "gain_s", "color": "event", "pointSize": 3},
   {"id": "rho", "type": "scatter", "title": "Density ratio", "x": "altitude_m", "y": "density_ratio", "pointSize": 3},
   {"id": "ev", "type": "bars", "title": "Event", "field": "event", "span": 2}]}}
```

At 1,000 metres the density is 89 % of sea level and the 100 metres is 0.033 s faster; at 2,000 metres, 79 % and 0.062 s. The 400 metres gains more in absolute terms (0.17 s at 2,000 m) because it lasts longer, even though its coefficient is smaller. A longer race spends more of its time at speed, where drag matters, but it also depends more on oxygen, which thin air supplies less of. A single coefficient per event folds both effects into one number. The physiological solver is the plainest of the four. It returns fixed percentages of energy from the phosphocreatine, glycolytic and aerobic systems for each distance (60, 35 and 5 % for the 100 metres; 25, 55 and 20 % for the 400). It adds a note that 400-metre specialists vary. Two of its other functions, for recovery time and blood lactate, are placeholders that return constants.

## Olduvai, and the market as a sensor

The repository contains one more project, under `src/sentiment/`, with its own README and its own name: Olduvai. That README describes it as "a specialized domain-expert LLM system that combines anthropometric modeling with betting market intelligence". The system is meant "to create a continuously improving prediction engine for athletic performance, particularly for male 400m sprint events".[^olduvai] It draws odds from three odds and sports-data services. It treats the betting market as one more instrument, a crowd's aggregated estimate of who will win, whose movements might carry "hidden knowledge" that body measurements do not. It plans to improve a local model with the help of commercial language models, and lists support for distributed computing across clusters and GPUs. Its data is synthetic: lists of athlete names, Bolt among them, from which sample events are generated.

The name travelled. Later, the website inside *hehahe* that hosted the pose-annotated sprint videos and the papers on the musculoskeletal circuit was called Olduvai Gorge. The idea of the betting market as a sensor did not travel; nothing in the later repositories returns to it.

## What the model was for

Read as software, *homo-veloce* is an outline: a carefully structured tree whose physical models are written and whose data, tests and most of whose pipeline are not. Read as a design, it states three commitments that the rest of the programme keeps.

The first is that a body is many instruments at once. The collectors for watches, rings, scales, blood, genome, microbiome and weather are the same list, nearly item for item, as the instruments the sprinter in the prologue was measured with. The data model was written before most of that measuring happened, and it anticipates it.

The second is the 400 metres. The repository's focus was not the race this book is about, and it never acquired the Berlin final. But its interest continued. The Olympic 400-metre material committed to *sighthound* in September 2025, whose analysis files carry timestamps from November 2024, holds 1,374 Olympic entrants and 1,057 rows of biometrics computed from height and mass. It is the kind of population table into which a personalised stride model would fit a person.

The third, and the most consequential, is the solver as teacher. A physical calculation that writes out its own working, paired with the question it answers, is training material for a language model that might learn both the answer and the reasoning. That idea becomes a repository of its own in Part IV, a framework for distilling small language models on a single domain. There, the domain is sprinting, and the teachers are the papers.

The next chapters of Part II hold the athlete as data in a narrower and more demanding sense: not a schema waiting to be filled, but actual measurements. One is the satellite positions of a sports watch on a running track, reconstructed to a precision the watch was not designed for; the other is the actual letters of a genome.

```repo
homo-veloce
```

[^commit]: Commit bf60fbf, 25 April 2025, the repository's only commit: [github.com/fullscreen-triangle/homo-veloce](https://github.com/fullscreen-triangle/homo-veloce). The README's citation line dates the framework to 2023.
[^tree]: The README's project structure and module list; [`docs/protocols/anthropometric_protocol.md`](https://github.com/fullscreen-triangle/homo-veloce/blob/HEAD/docs/protocols/anthropometric_protocol.md); [`docs/project_timeline.md`](https://github.com/fullscreen-triangle/homo-veloce/blob/HEAD/docs/project_timeline.md).
[^stride]: [`src/modeling/biomechanical/stride_model.py`](https://github.com/fullscreen-triangle/homo-veloce/blob/HEAD/src/modeling/biomechanical/stride_model.py): constants at lines 44–63, stride length at lines 67–97, frequency at lines 99–126, contact time at lines 128–152. Forces are at lines 154–194, stride optimisation and energy cost at lines 196–243, top speed at lines 245–297, the race profile from line 299, and `ForceVelocityModel` at lines 438–535. The figures in this chapter are computed by `scripts/04-homo-veloce.py`, which transcribes these equations without numpy.
[^personal]: [`src/modeling/biomechanical/personalized_model.py`](https://github.com/fullscreen-triangle/homo-veloce/blob/HEAD/src/modeling/biomechanical/personalized_model.py) (`fit_to_data`, `_fit_stride_length`, `AthleteDataManager`) and [`src/modeling/biomechanical/wearable_sensors.py`](https://github.com/fullscreen-triangle/homo-veloce/blob/HEAD/src/modeling/biomechanical/wearable_sensors.py) (`detect_steps`, lines 245–287).
[^solver]: [`src/data_processing/solver_framework.py`](https://github.com/fullscreen-triangle/homo-veloce/blob/HEAD/src/data_processing/solver_framework.py): the base solver and its traces at lines 38–86, stride length at lines 238–275, drag at lines 286–315, altitude at lines 360–413. Wind is at lines 424–470, energy systems at lines 510–556, the master solver from line 577 and the distillation trio at line 727. The second source is `src/feature_engineering/numeric_to_text.py`.
[^olduvai]: [`src/sentiment/README.md`](https://github.com/fullscreen-triangle/homo-veloce/blob/HEAD/src/sentiment/README.md), line 3; the athlete list at `src/sentiment/betting_data.py`, line 344.

+++
title = "Fifty cycles a second"
dek = "Every generator from Portugal to Poland turns in lockstep. Their shared frequency wanders by millihertz as a continent switches its lights on and off, and anyone who logged the wander holds a clock that no footage can forge."
part = "utc"
repos = ["geodcat-ap-plus-consumer", "tsuchi"]
+++

Of all the clocks a recording might contain, the one the programme reached for first was the least obvious: the frequency of the alternating current in the walls. The idea is older than the programme. Forensic audio analysis has used it to date recordings at least since the 2005 work the geocoder's manuscript cites. The manuscript states it in a sentence. The electric-network frequency (ENF) of a synchronous grid wanders by tens of millihertz and is recorded by the grid operator; a microphone near mains equipment records the same wander as hum.[^gdm] This chapter explains why that sentence is true: why a continent's electricity keeps one frequency, why that frequency wanders, and why the wander is a clock.

## One machine the size of a continent

An alternating-current power station turns a magnet inside coils of wire. The voltage it induces alternates once per revolution of the magnet's poles past the coils, so a two-pole machine turning 3000 times a minute makes 50 cycles a second. Connect two such machines to the same network and they cannot keep different speeds for long. If one ran ahead, its voltage would lead the other's in phase, and current would flow from the leader to the laggard in a direction that brakes the leader and drives the laggard. The coupling is stiff. Within a fraction of a second the machines lock together, their rotors turning in electrical step.

Extend the network until it covers a continent and the same physics holds for every machine on it. Thousands of generators, from hydro turbines in the Alps to coal plants in Poland and gas turbines in Spain, all turn in step. They form one machine with one speed. Its speed is the **frequency** of the grid, and over seconds to minutes it is one number across the whole of what engineers call a **synchronous area**. In 2009 Continental Europe was one such area, from Portugal to Poland and Greece.[^ce] A clock on a wall in Lisbon driven by its mains supply, and one in Berlin, gain and lose time together.

Local differences do exist. Different regions of a large grid swing against each other in slow inter-area oscillations, typically a fraction of a hertz in rate and millihertz in amplitude. For the purposes of this book they are small. The relevant fact concerns a microphone in the Olympiastadion and a frequency logger in, say, a grid control room in another country. At the same instant, the two would have seen the same frequency, to within a few millihertz.

## What moves the frequency

The speed of the one great machine is set by a balance of power. Generators push mechanical power into the shaft; consumers draw electrical power out of the network. When the two are equal the machine turns at constant speed. When consumption exceeds generation, the difference is paid out of the kinetic energy stored in every spinning rotor on the network, and the whole machine slows. When generation exceeds consumption, it speeds up.

The relation is the **swing equation**. Written for the whole area, with the frequency deviation as the variable, it reads

$$\frac{2H}{f_0}\,\frac{d f}{d t} = \frac{P_\text{gen}(t) - P_\text{load}(t)}{S} - D\,\frac{f - f_0}{f_0}.$$

Here $f_0$ is the nominal 50 Hz, $S$ the rated power of the area, and $H$ the **inertia constant**. The inertia constant is the kinetic energy stored in the area's rotating masses at nominal speed, expressed as the number of seconds that energy could supply the rated power. Large thermal and hydro plants give values of a few seconds. $D$ is the **load damping**: motors in factories and pumps draw slightly less power when the frequency falls, which helps stabilise it.

Read as a sentence, the swing equation says that an imbalance of power changes the frequency at a rate inversely proportional to the inertia. The first instant after a power station trips, before anything else can respond, the frequency falls at

$$\left.\frac{df}{dt}\right|_{0} = -\frac{\Delta P}{S}\,\frac{f_0}{2H},$$

the **rate of change of frequency** that grid engineers watch. For the loss of one per cent of generation with $H = 4$ s, that is $0.01 \times 50/8 = 62.5$ mHz per second.

### The control loops that hold it

If nothing else acted, the frequency would fall until load damping alone balanced the deficit. For a one per cent loss and $D = 1$, that is a one per cent fall: half a hertz, enough to start disconnecting customers. Something else does act. Every large generator in the area carries a **governor** that measures the frequency and opens its steam or water valves in proportion to the fall. This governor response is **frequency containment**, or primary control. In the simplest model each governor's extra output $P_m$ follows

$$T_g\,\frac{d P_m}{d t} = -\frac{1}{R}\,\frac{f - f_0}{f_0} - P_m,$$

with $R$ the droop (how much the frequency must fall, in per unit, to call for full output) and $T_g$ a time constant of several seconds, the time it takes boilers and turbines to respond. Combined with the swing equation, the deviation first falls at the rate set by the inertia, reaches a lowest point (the **nadir**) as the governors catch up, and settles at a steady offset

$$\Delta f_\infty = -\frac{\Delta P / S}{1/R + D}\, f_0,$$

which slower, secondary control then restores to zero over minutes.

The European grid operators specify the target behaviour rather than these parameters. The normal band of operation is about ±50 mHz around 50 Hz; containment reserves are fully deployed by a deviation of ±200 mHz.[^band] The figure below solves the two equations above for illustrative values chosen to land in that regime. One per cent of generation is lost, the governors have $1/R = 2.3$ and $T_g = 6$ s, load damping is $D = 1$, and the inertia constant takes three values. These values are textbook-scale numbers for the book's explanation, not a model of the European grid or of any event in it.

```chart
{"caption": "The swing equation's answer to losing 1 % of generation, for three inertia constants and, for comparison, with the governors switched off. Illustrative parameters, not a model of any real event. Click **H = 2 s** and then **H = 6 s** in the bars: low inertia falls faster (the initial slope is $-\\Delta P f_0/2H$) and dips deeper before primary control catches it; all three settle at the same −152 mHz. Click the case **without primary control**: the fall continues to −500 mHz, where load damping alone balances the deficit. The right panel is the same trajectory as a phase portrait: rate of change against deviation.",
 "spec": {"version": "spectacular/v0", "data": {"url": "15-swing.csv"},
  "fields": {"t_s": {"type": "quantitative", "title": "time after the loss (s)"}, "deviation_mhz": {"type": "quantitative", "title": "frequency deviation (mHz)"},
             "rocof_mhz_s": {"type": "quantitative", "title": "rate of change (mHz/s)"}, "reserve_pct": {"type": "quantitative", "title": "governor response (% of rating)"},
             "case": {"type": "nominal"}},
  "layout": {"columns": 2},
  "views": [
   {"id": "dev", "type": "scatter", "title": "Deviation after the trip", "x": "t_s", "y": "deviation_mhz", "color": "case", "pointSize": 1.5, "height": 320},
   {"id": "phase", "type": "scatter", "title": "Phase portrait", "x": "deviation_mhz", "y": "rocof_mhz_s", "color": "case", "pointSize": 1.5, "height": 320},
   {"id": "res", "type": "scatter", "title": "Governors respond", "x": "t_s", "y": "reserve_pct", "color": "case", "pointSize": 1.5},
   {"id": "case", "type": "bars", "title": "Case", "field": "case"}]}}
```

With these values, the trajectory reaches its nadir at −258 mHz for $H = 2$ s, −217 mHz for 4 s and −196 mHz for 6 s, and all three settle at −152 mHz. Without primary control it falls to −500 mHz and stays there. Two lessons carry forward. The first is that the frequency is a *physical integral* of the power imbalance of a continent: it cannot be set by anyone, only pushed by every generator and every load at once. The second is that it is *bounded*: control keeps it inside a band of a few tenths of a hertz even after a large disturbance, and inside a few hundredths in ordinary operation.

## The grid as a wall clock

The frequency has a second reading that is older than any forensic use. An electric clock driven by a synchronous motor does not measure time at all; it counts cycles of the mains and divides by fifty. Each cycle that arrives early or late moves its hands accordingly. Such a clock keeps the time of the grid, and the grid's time departs from true time by the integral of the frequency's deviation,

$$\Delta t_\text{grid}(T) = \int_0^T \frac{f(t) - f_0}{f_0}\,dt.$$

The numbers are small per second and large per day. A frequency that sits 20 mHz low for an hour, a deviation well inside the normal band, loses $0.02/50 \times 3600 = 1.44$ s. A deviation of only 10 mHz held for a full day loses 17 s. Grid operators have long tracked this accumulated **time error** and corrected it, as general background has it, by scheduling a slightly offset target frequency for a period until the synchronous clocks have caught up. The correction makes the grid's time a slow, controlled quantity, while the frequency itself remains a fast, uncontrolled one.

The model used later in this chapter puts a scale on how fast grid time drifts without any correction. The integral of a walk with spread $\sigma$ and memory $\tau$ has a variance that grows, after the first few correlation times, linearly in the time elapsed:

$$\operatorname{Var}\!\left[\int_0^T x\,dt\right] = 2\sigma^2\tau\left[T - \tau\left(1 - e^{-T/\tau}\right)\right].$$

The chapter's values are $\sigma = 20$ mHz and $\tau = 300$ s. With them, the root-mean-square drift of grid time is 23 ms after a minute, 0.18 s after ten minutes, 0.56 s after an hour and 2.9 s after a day. The square-root growth is the signature of a random walk: deviations come and go, and the clock's error is the running sum of their unbalanced remainders.

Grid time is not what the geocoder reads, and the distinction matters. A wall clock integrates; integration smooths. The integral of the frequency over a ten-minute clip is one number with a spread of a fifth of a second, and a single number cannot be located in a long record. The frequency itself, measured second by second, is a curve, and a curve has a shape that can be matched. Every method in the following three chapters reads the frequency, not its integral.

## The random walk inside the band

Large trips are rare. What fills an ordinary evening is a ceaseless small imbalance: millions of loads switching, wind and clouds moving the output of renewable plants, generators ramping to follow their schedules. Each pushes the frequency a little, the control loops pull it back, and the result is a wandering trace that rarely strays more than a few tens of millihertz from 50 Hz.

The geocoder needed such a trace for its tests and used the simplest model that has the right two properties, a typical size and a typical memory. Its test generator treats the deviation from 50 Hz as a first-order autoregressive (AR) process, sampled once a second:[^ar1]

$$x_k = a\,x_{k-1} + \sigma\sqrt{1 - a^2}\;\varepsilon_k, \qquad a = e^{-1/300}, \quad \sigma = 20\ \text{mHz}, \quad \varepsilon_k \sim \mathcal N(0, 1),$$

with $f_k = 50\ \text{Hz} + x_k$. Two numbers set the character of the walk. The **standard deviation** $\sigma = 20$ mHz is how far the frequency typically sits from nominal. The **correlation time** of 300 s is how long it remembers: a deviation present now has decayed to $1/e$ of its size, on average, after five minutes. The step from one second to the next is small, with standard deviation $\sigma\sqrt{1 - a^2} \approx 1.6$ mHz. The mean size of those steps is smaller still, $\sqrt{2/\pi}$ times that, or about 1.3 mHz.

```aside The grid model, exactly
Deviation from nominal, one sample per second:

$$x_k = a\,x_{k-1} + \sigma\sqrt{1-a^2}\,\varepsilon_k,\qquad a = e^{-\Delta t/\tau},\ \tau = 300\ \text{s},\ \sigma = 20\ \text{mHz}.$$

- Stationary variance: $\operatorname{Var}x = \sigma^2$.
- Autocorrelation at lag $L$: $\rho(L) = e^{-L/\tau}$.
- Structure function (mean square change over $L$ seconds): $D(L) = 2\sigma^2\,(1 - e^{-L/\tau})$, about $2\sigma^2 L/\tau$ for $L \ll \tau$.
- One-second step: standard deviation $\sigma\sqrt{1 - e^{-2/\tau}} = 1.63$ mHz; mean absolute step $1.30$ mHz.

This is the Ornstein–Uhlenbeck process sampled at one second. It has the right size and memory for a test of matching. It lacks what a real grid record has: control steps, slow schedule changes, occasional large trips, and a spectrum that is not exactly Lorentzian.
```

The book's figure draws three two-hour realisations of this model with fixed seeds. They are synthetic; no record of the 2009 grid is reproduced or imitated here. Their statistics are what the model says they should be. The root-mean-square deviation of each realisation is 19.2 to 19.5 mHz, the mean one-second step is 1.29 to 1.33 mHz, and the extremes reach −53 and +61 mHz.

```chart
{"caption": "Two hours of a synthetic Continental-European frequency deviation, three realisations of the model in the box (AR(1), 300 s memory, 20 mHz spread), one sample per second. Not a record of any real day. Click one **realisation** to see it alone. Brush a stretch of 42 s on the time axis (a width of 0.7 minutes) and look at the histogram: a clip that short sees the frequency barely move. Brush 5 minutes: the excerpt has a shape. Brush the tail of the **step** histogram to find where the walk moves fastest.",
 "spec": {"version": "spectacular/v0", "data": {"url": "15-grid.csv"},
  "fields": {"minute": {"type": "quantitative", "title": "time (min)"}, "deviation_mhz": {"type": "quantitative", "title": "deviation from 50 Hz (mHz)"},
             "step_mhz": {"type": "quantitative", "title": "one-second step (mHz)"}, "realisation": {"type": "nominal"},
             "band": {"type": "nominal", "domain": ["within ±20 mHz", "20 to 50 mHz", "beyond 50 mHz"]}},
  "layout": {"columns": 2},
  "views": [
   {"id": "trace", "type": "scatter", "title": "Deviation over two hours", "x": "minute", "y": "deviation_mhz", "color": "realisation", "pointSize": 1.2, "height": 320, "span": 2},
   {"id": "hist", "type": "histogram", "title": "Deviation", "field": "deviation_mhz", "bins": 60},
   {"id": "step", "type": "histogram", "title": "One-second step", "field": "step_mhz", "bins": 60},
   {"id": "real", "type": "bars", "title": "Realisation", "field": "realisation"},
   {"id": "band", "type": "bars", "title": "Distance from nominal", "field": "band"}]}}
```

### What the model leaves out

A model is a choice of what to keep, and this one keeps two numbers. Its spectrum is the Lorentzian of the Ornstein–Uhlenbeck process: flat below a corner frequency $1/(2\pi\tau)$, about 0.53 mHz (a period of half an hour), and falling as the inverse square of frequency above it. In words, the walk has as much slow wander as fast below a time scale of half an hour, and progressively less fast jitter above. That is roughly the character of a real grid's frequency over minutes, which is why the model is good enough for testing a matcher.

Three features of real records are missing, and each changes how matching would behave on them.

The first is the **hour boundary**. In a liberalised market, generators follow schedules that change at fixed times, most strongly on the hour. Generation ramps to the new schedule faster or slower than consumption changes. The frequency often shows a deterministic swing of tens of millihertz in the minutes around each full hour, a pattern widely described in the grid-operation literature and given here as background. A swing that repeats every hour is a liability for matching: a clip that happens to contain one resembles every other hour's swing, and the match becomes ambiguous between hours. The window claimed for the Berlin final, 19:30 to 19:40 Coordinated Universal Time (UTC), lies between two hour boundaries, but the search margin of an hour either side contains both.

The second is **large events**. A tripped power station writes the steep fall and recovery of the earlier figure into the record. Such an event is the opposite of a liability: it is a shape so distinctive that a clip containing one matches nowhere else. The model, with Gaussian steps, never produces one.

The third is the **spectral tail**. The model's steps are independent from one second to the next; a real grid's are not quite, because governors, inter-area oscillations and the frequency measurement itself impose structure on the scale of seconds. The estimator of a recording's own noise, described below, assumes that the grid's change over a few seconds is linear in the lag. A real tail that violates this slightly would bias the estimate slightly, in the direction the floor on that estimate is there to absorb.

None of these is a flaw in the tests. They mark the difference between a synthetic record built to exercise a matcher and the real record the matcher was built for. The difference is a question for the day that real record is in hand. The geocoder's design leaves room for it: the grid model lives only in its tests, while the matcher reads whatever log it is given.

## Why the wander is a clock

The wander is unpredictable from its own past beyond a few minutes. It is set by the decisions of millions of consumers and the vagaries of weather. But it is *recorded*. Transmission operators log the frequency for their own purposes; independent loggers do too. Anyone who kept such a log for a given evening holds a sequence of numbers that nobody could have known in advance and nobody can change afterwards.

Suppose a recording carries that sequence: hum at 50 Hz whose exact frequency, measured second by second, follows the grid's wander. Slide the recording's frequency track along the log. At one offset $\tau$ the two agree, and that offset is the UTC instant at which the recording began. The recording has been timed by a clock it never knew it contained.

Two things limit how well this works, and both are visible in the model.

The first is **how much the grid moves within the recording**. A clip whose frequency track is nearly flat matches every nearly flat stretch of the log. The quantity that matters is the structure function $D(L)$, the mean square change of the frequency over $L$ seconds. For the model above,

$$D(L) = 2\sigma^2\left(1 - e^{-L/\tau}\right).$$

Over 4 s the root-mean-square change is about 3.3 mHz; over 42 s, about 10 mHz; over five minutes, about 22 mHz; and over many correlation times it saturates at $\sqrt 2\,\sigma \approx 28$ mHz. A clip of a few tens of seconds therefore sees the grid move by an amount comparable with the noise of a single hum measurement, which Chapter 17 shows is a few millihertz. Its shape is weak.

The second is **how noisy the recording's own track is**, and here the structure function does a second job. The hum reader of Chapter 17 measures the frequency in frames 4 s long, at a hop of 1 s, each with an error of a few millihertz. Two frames one frame length apart share no audio samples, so their errors are independent. The mean square difference of the measured track at a lag of one frame length $L_f$ is then the sum of two parts: twice the frame noise, and the grid's own change,

$$D_\text{track}(L_f) = 2\sigma_n^2 + g(L_f).$$

Over seconds the grid's change $g$ is linear in the lag (the small-lag form of the structure function), so doubling the lag doubles it while the noise term stays put. Subtracting half the mean square difference at twice the lag cancels the grid entirely:

$$\hat\sigma_n^2 = D_\text{track}(L_f) - \tfrac12\,D_\text{track}(2L_f).$$

A recording thus measures its own noise from its own track, without any reference. This noise estimator is the one the geocoder uses, floored at a quarter of the reader's declared frame half-width squared so that a lucky track cannot claim to be impossibly precise.[^sig]

```chart
{"caption": "How far the frequency moves in a given time. Root-mean-square change against lag for the model's theory, for one long synthetic realisation, and for a synthetic hum track read from it (4 s Hann frames, 3 mHz of noise per frame). Brush lags below 10 s: the track's curve sits above the grid's by the frame noise, $\\sqrt 2 \\times 3 \\approx 4.2$ mHz, which is what the estimator $D(L_f) - D(2L_f)/2$ recovers (2.8 mHz on this realisation). Brush lags past 900 s: every curve saturates at $\\sqrt 2\\,\\sigma \\approx 28$ mHz, where the grid has forgotten where it started.",
 "spec": {"version": "spectacular/v0", "data": {"url": "15-structure.csv"},
  "fields": {"lag_s": {"type": "quantitative", "title": "lag (s)"}, "rms_change_mhz": {"type": "quantitative", "title": "rms change (mHz)"},
             "series": {"type": "nominal"}},
  "layout": {"columns": 2},
  "views": [
   {"id": "sf", "type": "scatter", "title": "Structure function", "x": "lag_s", "y": "rms_change_mhz", "color": "series", "pointSize": 2, "height": 340, "span": 2},
   {"id": "lag", "type": "histogram", "title": "Lag", "field": "lag_s", "bins": 60},
   {"id": "ser", "type": "bars", "title": "Series", "field": "series"}]}}
```

On the realisation in the figure, the estimator returns 2.8 mHz for a track built with 3.0 mHz of frame noise. The difference is the grid's change over 4 and 8 s not being exactly linear: the Hann-weighted average over each frame bends it slightly. It is a small bias, of the size the floor exists to absorb.

## One sensor's error is everyone's

A grid clock has an unusual property for a measurement: it cannot be fooled by the recording device's own clock running fast or slow by a small amount. Consider a recorder whose sample clock runs fast by a fraction $\kappa$. It plays 50 Hz back as $50(1 - \kappa)$ Hz, shifting every hum reading by the same amount, $f_0\kappa$. That shift is 5 mHz for a clock off by 100 parts per million, a typical tolerance for an inexpensive crystal. A constant shift of the whole track does not change its *shape*. The geocoder's matching subtracts the median of the residuals before testing the fit, so the shift is absorbed. It then tests that median against an allowance of $f_0\kappa$ plus the noise of the median itself.[^lvl] A clip recorded on any device whose clock is within tolerance matches at the right offset.

The same argument marks the method's blind spot. The grid's wander is one number across the synchronous area. A recording made anywhere in Continental Europe on that evening carries the same wander as one made in the Olympiastadion. ENF matching can say *when*, to the second, but not *where* within a synchronous area. It says *which* area only through the nominal frequency: 50 Hz rules out the Americas, most of Japan's western half and other 60 Hz grids, nothing more. The audio reader built later, **tsuchi**, carries an areas table that maps the nominal frequency to the grids that run at it, including the split of Japan between 50 and 60 Hz.[^areas] For place, the geocoder has to look elsewhere, at the sun and the sky (Chapter 18).

## The record that would be needed

Everything in this chapter turns on a record existing. For the Berlin final the claim of the geocoder's submission is a window of ten minutes, 19:30 to 19:40 UTC on 16 August 2009, searched with an hour's margin either side. To test it, the geocoder needs a log of the Continental European frequency covering at least 18:30 to 20:40 UTC that evening. It needs the log as a local file in comma-separated form, with a time and a frequency per line. It also needs samples no more than 2 s apart and a declared accuracy (a half-width; the default is 1 mHz).[^need]

```pull
Nothing is fetched. A record the catalogue only points to is a gap, and the gap is reported as a gap.
```

The geocoder reads only files on the machine it runs on. A catalogue entry that points to a remote server is treated as no record at all: the outcome is `dataset_gap`, a first-class result rather than an error. In the Berlin submission, the grid dataset is a placeholder with no distribution, and so the grid check stands, to this day, at `dataset_gap`. The book's own list of what would finish the account, at the back, puts that record first. It asks for the frequency of the Continental Europe grid on 16 August 2009, between 19:30 and 19:40 UTC, at one-second resolution or better.

The physics of this chapter says that, given the record, the clock is there to be read. The next two chapters ask whether a recording of the race could carry the grid's trace at all, first in its pictures and then in its sound. The answer for the pictures is a striking no.

[^gdm]: geodcat-ap-plus-consumer manuscript `docs/geodcat-ap-plus-consumer-specs/geodcat-ap-plus-consumer-specs.tex`, section "Geocoding recordings", citing Grigoras (2005).
[^ce]: The extent of the Continental European synchronous area and the swing-equation physics in this chapter are standard power-system engineering, stated here as the book's explanation; the repositories model the grid's frequency but not its mechanics.
[^band]: Standard operating figures for Continental Europe (normal band about ±50 mHz; full deployment of containment reserves at ±200 mHz), given here as general background.
[^ar1]: `crates/gdc-geocode/tests/geocode.rs` in geodcat-ap-plus-consumer: the synthetic grid record used by the tests (AR(1) around 50 Hz, 300 s correlation time, 20 mHz standard deviation, one sample per second).
[^sig]: geodcat-ap-plus-consumer `README.md` §14.3 ("Frames one frame length $L$ apart share no samples…") and `crates/gdc-geocode/src/enf.rs`.
[^lvl]: geodcat-ap-plus-consumer `README.md` §14.3 (the level test) and §14.4 (`enf.clock_ppm` = 100).
[^areas]: `tsuchi/src/areas.rs` and `tsuchi/README.md` §3.1.
[^need]: geodcat-ap-plus-consumer `README.md` §14.2 (coverage, `gdc:GridFrequencyCsv`, `file:` distributions only) and §14.4 (`search_margin_s` = 3600, `enf.max_gap_s` = 2, `enf.ref_halfwidth_hz` = 0.001); `schema/examples/Submission-bolt-2009.yaml`.

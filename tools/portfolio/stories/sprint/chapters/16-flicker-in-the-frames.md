+++
title = "Flicker in the frames"
dek = "Stadium lamps pulse a hundred times a second, and a camera samples them. At the frame rates European television chose, the pulse folds exactly onto zero: the one grid a broadcast camera cannot see is its own."
part = "utc"
repos = ["kage", "geodcat-ap-plus-consumer"]
+++

If the grid's frequency is a clock, the most direct place to read it in race footage would seem to be the light. A stadium at night is lit by mains power. Every lamp on a magnetic ballast brightens and dims with the alternating current, and every camera samples that light frame by frame. The flicker should be in the pictures.

It is, and it is not. This chapter follows the light from the lamp to the frame and shows where it goes. The answer turned out to be one of the cleanest negative results of the programme. At 25 and 50 frames per second, the rates European television was built on, the flicker of 50 Hz lighting folds onto zero hertz, and a frame-by-frame reading cannot see it. The image reader built in December 2026, kage, states the consequence in a sentence that reads like a riddle: frame means never show the grid a frame rate was chosen for.[^riddle]

## A lamp at twice the mains frequency

The voltage across a lamp alternates as $\sin(2\pi f_g t)$, with $f_g$ the grid frequency. The power it dissipates goes as the square of the voltage,

$$p(t) \propto \sin^2(2\pi f_g t) = \tfrac12\bigl[1 - \cos(2\pi \cdot 2f_g\, t)\bigr],$$

so the power, and with it the light, is modulated at **twice** the grid frequency: 100 Hz on a 50 Hz grid, 120 Hz on a 60 Hz grid. The lamp is brightest at both the positive and the negative peak of the voltage, and darkest at each zero crossing.

How deep the modulation runs depends on the lamp. An incandescent filament has thermal inertia and dims only a little between peaks. A discharge lamp, the kind used for floodlighting sports grounds, responds almost at once to its current. On a **magnetic ballast** (a coil that limits the current at mains frequency) it flickers deeply at $2f_g$. Electronic ballasts, which convert the supply to tens of kilohertz before driving the lamp, remove the 100 Hz component almost entirely. The geocoder's submission for the Berlin final writes this as a physical precondition of its flicker signature: mains lighting in view, on magnetic ballasts.[^pre] Whether the Olympiastadion's floodlights in 2009 were on magnetic ballasts is not recorded in the programme.

Write the light reaching the sensor as

$$I(t) = I_0\bigl[1 + m\cos(2\pi \cdot 2f_g\, t + \phi)\bigr],$$

with $m$ the modulation depth. Two things now happen to it in a camera. It is integrated over an exposure, and the result is sampled once per frame.

## The exposure is a filter

A frame does not record an instant. The sensor collects light for an exposure time $e$, and the frame's brightness is the average of $I(t)$ over that window. Averaging a cosine of frequency $F$ over a window of length $e$ multiplies its amplitude by

$$A(e) = \left|\frac{\sin(\pi F e)}{\pi F e}\right| = \left|\operatorname{sinc}(F e)\right|,$$

the familiar sinc function. With $F = 2f_g$ the flicker's amplitude in each frame is $m\,|\operatorname{sinc}(2 f_g e)|$, as kage writes it.[^sinc]

The sinc function has zeros at every whole number. The flicker vanishes from a frame whenever the exposure lasts a whole number of flicker periods: $e = 1/100$, $2/100 = 1/50$, $1/25$ s and so on for 100 Hz. Over exactly one period the lamp goes through one complete bright–dark cycle, and the average is the same whatever the phase at which the exposure started. That is why cameras offer "flicker-free" shutter speeds: in Europe, 1/50 and 1/100 s. For 120 Hz flicker the zeros fall at 1/120 and 1/60 s.

| Exposure | 100 Hz flicker (50 Hz grid) | 120 Hz flicker (60 Hz grid) |
|---|---|---|
| 1/1000 s | 0.984 | 0.976 |
| 1/500 s | 0.935 | 0.908 |
| 1/250 s | 0.757 | 0.662 |
| 1/200 s | 0.637 | 0.505 |
| 1/150 s | 0.413 | 0.234 |
| 1/120 s | 0.191 | **0** |
| 1/100 s | **0** | 0.156 |
| 1/60 s | 0.165 | **0** |
| 1/50 s | **0** | 0.126 |

A sports camera shooting fast motion usually uses a short exposure to freeze it, and a short exposure leaves the flicker almost untouched: at 1/1000 s, 98 % of the modulation survives. A camera set to the flicker-free speed removes it entirely, whatever happens next. The exposure is the first gate.

```chart
{"caption": "How much of the lamps' flicker survives integration over the exposure: $|\\operatorname{sinc}(2f_g e)|$ for both grids, on exposures from 0.4 to 40 ms. Click **50 Hz grid**: the curve touches zero at 10, 20 and 30 ms (1/100, 1/50, 1/33 s). Click **60 Hz grid**: the zeros move to 8.3 and 16.7 ms. The named shutter speeds are marked; brush the histogram of attenuation near zero to see which exposures cancel flicker on one grid but not the other.",
 "spec": {"version": "spectacular/v0", "data": {"url": "16-exposure.csv"},
  "fields": {"exposure_ms": {"type": "quantitative", "title": "exposure (ms)"}, "attenuation": {"type": "quantitative", "title": "flicker amplitude kept"},
             "grid": {"type": "nominal"}, "shutter": {"type": "nominal", "title": "named shutter speed"}},
  "layout": {"columns": 2},
  "views": [
   {"id": "att", "type": "scatter", "title": "Attenuation by the exposure", "x": "exposure_ms", "y": "attenuation", "color": "grid", "pointSize": 2, "height": 320, "span": 2},
   {"id": "grid", "type": "bars", "title": "Grid", "field": "grid"},
   {"id": "a", "type": "histogram", "title": "Amplitude kept", "field": "attenuation", "bins": 50}]}}
```

## Sampling, and where a frequency goes

Suppose the exposure is short and the flicker survives. The camera now samples the frame brightness at the frame rate $r$, at instants $t_n = n/r$. Here the second, more drastic thing happens.

A sinusoid sampled at rate $r$ cannot be told apart from another sinusoid whose frequency differs by a whole multiple of $r$. The reason is a one-line identity. For any integer $k$,

$$\cos\!\left(2\pi f\,\frac{n}{r}\right) = \cos\!\left(2\pi (f - k r)\,\frac{n}{r} + 2\pi k n\right) = \cos\!\left(2\pi (f - kr)\,\frac{n}{r}\right),$$

because $2\pi k n$ is a whole number of turns. Nor can it be told from its mirror image, since a cosine of $-f$ is the same as one of $f$. Among all these indistinguishable frequencies, the one that appears in the sampled series, between 0 and half the sampling rate, is

$$f_a = \bigl|\,f - k r\,\bigr|, \qquad k = \operatorname{round}(f/r).$$

This folding is **aliasing**, the effect that makes wagon wheels turn backwards in films. kage writes the same formula for the flicker, with $f = 2f_g$, as its alias equation.[^sinc]

Put in the frame rates of the world's video standards, and a pattern appears.

| Frame rate (fps) | 100 Hz flicker (50 Hz grid) | 120 Hz flicker (60 Hz grid) |
|---|---|---|
| 23.976 (film for NTSC) | 4.10 Hz | 0.12 Hz, unreadable |
| 24 (film) | 4.00 Hz | 0 Hz, unreadable |
| **25 (European TV)** | **0 Hz, unreadable** | 5.00 Hz |
| 29.97 (NTSC TV) | 10.09 Hz | 0.12 Hz, unreadable |
| 30 | 10.00 Hz | 0 Hz, unreadable |
| 48 | 4.00 Hz | 24 Hz $= r/2$, unreadable |
| **50 (European TV)** | **0 Hz, unreadable** | 20.00 Hz |
| 59.94 (NTSC TV) | 19.88 Hz | 0.12 Hz, unreadable |
| 60 | 20.00 Hz | 0 Hz, unreadable |

Television frame rates were chosen, historically, to match the local mains frequency: 25 and 50 fields or frames per second in 50 Hz countries, 30 and 60 (later 29.97 and 59.94) in 60 Hz countries. Matching them kept studio lighting from producing rolling bars on the screen. The same choice is exactly what hides the grid. A frame rate that divides the flicker frequency samples the lamp at the same point of its cycle every frame. The frame means are constant. The alias is zero. kage's manuscript reaches the conclusion in eight words: a 25 fps camera in Europe cannot show its own 50 Hz lights.[^riddle]

The table also shows the opposite case. Point a North American 30 fps camera at European lighting and the flicker appears at 10 Hz, an obvious ten-times-a-second pulse in the frame means. Point a European camera at American lighting and it appears at 5 Hz. Each camera sees the *other* continent's grid.

```chart
{"caption": "Where mains flicker lands in the frame means, for every frame rate from 10 to 130 fps. The alias $|2f_g - r\\,\\operatorname{round}(2f_g/r)|$ for both grids. Click **unreadable** in the reading bars: the points that remain sit within two spectral bins (0.25 Hz) of zero or of half the frame rate, and the 50 Hz grid's cluster where the frame rate divides 100 (20, 25, 33.3, 50, 100 fps) or where 100 Hz falls on half the frame rate (40 and 66.7 fps). Click **PAL / European TV** in the standard bars: the 50 Hz grid's alias is zero and the 60 Hz grid's is not. Then try **NTSC TV**.",
 "spec": {"version": "spectacular/v0", "data": {"url": "16-alias.csv"},
  "fields": {"frame_rate_fps": {"type": "quantitative", "title": "frame rate (fps)"}, "alias_hz": {"type": "quantitative", "title": "alias in the frame means (Hz)"},
             "alias_over_nyquist": {"type": "quantitative", "title": "alias / half the frame rate"},
             "grid": {"type": "nominal"}, "reading": {"type": "nominal", "domain": ["readable", "unreadable"]}, "standard": {"type": "nominal"}},
  "layout": {"columns": 2},
  "views": [
   {"id": "alias", "type": "scatter", "title": "Alias against frame rate", "x": "frame_rate_fps", "y": "alias_hz", "color": "grid", "pointSize": 1.5, "height": 340, "span": 2},
   {"id": "read", "type": "bars", "title": "Reading", "field": "reading"},
   {"id": "std", "type": "bars", "title": "Frame-rate standard", "field": "standard"},
   {"id": "rel", "type": "histogram", "title": "Alias as a fraction of half the frame rate", "field": "alias_over_nyquist", "bins": 50, "span": 2}]}}
```

### When an alias can be read

An alias of exactly zero is unreadable in principle. Aliases near zero, or near half the frame rate, are unreadable in practice, and kage draws the line with care. It takes the frame means of each shot (a reading across a cut would mix two recordings). It computes their spectrum by Welch's method with Hann windows of 8 s, 50 % overlap and linear detrending, and looks for power at the alias of each grid. With 8 s windows the spectrum resolves about $1/8$ Hz. An alias within two resolution bins, 0.25 Hz, of zero cannot be told from a slow drift of exposure or scene. One within two bins of half the frame rate cannot be told from its own mirror image.[^guard]

The reading then follows a short rule. One grid's alias standing at least 12 times above the median spectral power is a **consistent** reading, and the grid's nominal frequency is the measure. Both grids' aliases at once is **inconsistent**: no single supply produces both. Neither is **no signal**. Every finding also states which grid the frame rate hides.

kage's validation lit synthetic clips of 20 s with $1 + m\sin(2\pi\cdot 2f_g t)$ integrated over a 1/250 s exposure, for eight frame rates and both grids at $m = 3\,\%$. All sixteen readings came out as the alias table predicts: the eight readable combinations read consistent with the correct grid, the eight unreadable ones read no signal and named the grid the frame rate hides. At 30 fps on a 50 Hz grid the alias stood out at 10 Hz. Its power over the median fell with the square of the modulation depth, from $1.2\times10^6$ at 3 % to 339 at 0.05 %, still 28 times the threshold.[^kval] Flicker, where it can be seen at all, is easy to see.

### The whole map

The alias table is a slice through a surface. Vary the grid frequency continuously and the frame rate continuously, and the alias is a sawtooth landscape whose valleys of zero run along the lines $2f_g = k r$. The flicker figure of kage draws that landscape; the book's version below makes it brushable.

```chart
{"caption": "The alias of mains flicker over grid frequency (45–65 Hz) and frame rate (20–64 fps), coloured by alias. The dark lines are the valleys where $2f_g$ is a whole multiple of the frame rate: there the frame means go flat. Brush **grid frequency** tightly around 50 Hz in its histogram: the selected strip crosses valleys at 20, 25, 33.3 and 50 fps. Brush around 60 Hz: the valleys move to 20, 24, 30, 40 and 60 fps. Click **unreadable** to see the guard bands around every valley and every ridge at half the frame rate.",
 "spec": {"version": "spectacular/v0", "data": {"url": "16-alias-map.csv"},
  "fields": {"grid_hz": {"type": "quantitative", "title": "grid frequency (Hz)"}, "frame_rate_fps": {"type": "quantitative", "title": "frame rate (fps)"},
             "alias_hz": {"type": "quantitative", "title": "alias (Hz)"}, "reading": {"type": "nominal", "domain": ["readable", "unreadable"]}},
  "layout": {"columns": 2},
  "views": [
   {"id": "map", "type": "scatter", "title": "Alias over grid frequency and frame rate", "x": "frame_rate_fps", "y": "grid_hz", "color": "alias_hz", "pointSize": 1.6, "height": 380, "span": 2},
   {"id": "g", "type": "histogram", "title": "Grid frequency", "field": "grid_hz", "bins": 200},
   {"id": "r", "type": "histogram", "title": "Frame rate", "field": "frame_rate_fps", "bins": 110},
   {"id": "a", "type": "histogram", "title": "Alias", "field": "alias_hz", "bins": 60},
   {"id": "read", "type": "bars", "title": "Reading", "field": "reading"}]}}
```

## What the wander does to a hidden alias

The table treats the grid as sitting exactly at 50 Hz. It never does. Chapter 15 showed it wandering by tens of millihertz. Write the grid frequency as $50 + \delta(t)$ Hz. The flicker is then at $100 + 2\delta$ Hz, and at 25 or 50 fps the alias is

$$f_a = \bigl|\,100 + 2\delta - 100\,\bigr| = 2\,|\delta(t)|.$$

The alias is not zero after all. It is *twice the grid's deviation*: a beat whose frequency is the grid's wander, doubled. For a deviation of 20 mHz the frame means of a European broadcast camera rise and fall once every 25 s. In principle, the very clock of Chapter 15 is written straight into the brightness of the pictures, as a slow breathing of the frame means.

In practice it is unreadable, for three reasons that the book derives from the same formula. First, the beat sits deep inside kage's guard band: 0.04 Hz is a fraction of one spectral bin of an 8 s window, and a 40 s period is longer than most shots. Second, it competes with everything else that changes a frame's brightness over tens of seconds: a camera's automatic exposure, an operator opening the iris, a runner in a white vest filling the frame. Third, the absolute value loses the sign. A frame-mean beat at 0.04 Hz could come from a grid 20 mHz high or 20 mHz low. Since the grid's wander crosses zero often, the beat slows to nothing and restarts, and its phase carries the sign only if the zero crossings can be tracked through.

Compare a 30 fps camera under the same lights. There the alias is $10 + 2\delta$ Hz, between 9.6 and 10.4 Hz for a deviation of ±200 mHz: clear of every guard band, with its sign intact, and moving linearly with the grid. That is the case kage's validation figure shows.

```chart
{"caption": "The alias as a 50 Hz grid wanders, for seven frame rates. At 25 and 50 fps the alias is $2|\\delta|$: a V that touches zero at nominal and loses the sign. At 30 and 29.97 fps it is $10 \\pm 2\\delta$ Hz, a straight line that keeps the sign. Click **25 fps** in the frame-rate bars and then **unreadable**: every deviation inside ±125 mHz falls inside the 0.25 Hz guard. Click **30 fps**: nothing is unreadable. Values in millihertz.",
 "spec": {"version": "spectacular/v0", "data": {"url": "16-wander-alias.csv"},
  "fields": {"deviation_mhz": {"type": "quantitative", "title": "grid deviation δ (mHz)"}, "alias_mhz": {"type": "quantitative", "title": "alias (mHz)"},
             "frame_rate": {"type": "nominal", "title": "frame rate", "domain": ["24 fps", "25 fps", "29.97 fps", "30 fps", "50 fps", "59.94 fps", "60 fps"]},
             "reading": {"type": "nominal", "domain": ["readable", "unreadable"]}},
  "layout": {"columns": 2},
  "views": [
   {"id": "w", "type": "scatter", "title": "Alias as the grid wanders", "x": "deviation_mhz", "y": "alias_mhz", "color": "frame_rate", "pointSize": 2.5, "height": 340, "span": 2},
   {"id": "fr", "type": "bars", "title": "Frame rate", "field": "frame_rate"},
   {"id": "rd", "type": "bars", "title": "Reading", "field": "reading"}]}}
```

## A loss no later step can undo

Footage of a sports final rarely reaches an analyst as the camera recorded it. It is mixed in a production gallery, encoded for transmission, converted for broadcasters on other standards, archived, re-encoded and uploaded. It is tempting to hope that one of these steps might restore what the camera lost. None can, and the reason is the identity that defined aliasing.

Aliasing happens once, at the sensor, at the moment the light is turned into a sequence of numbers. After that, a frame series that was 100 Hz flicker sampled at 25 fps and one that was a steady lamp are the same sequence of numbers, apart from the slow beat at $2|\delta|$. Every later step operates on the numbers. A conversion from 25 to 30 frames per second, for instance, can repeat one frame in five, or interpolate between neighbours. Either way it builds the new frames out of the old ones and cannot recover a frequency the old ones did not contain. It can only add structure of its own. Repeating every fifth frame imposes a pattern that recurs five times a second, at a fixed rate set by the conversion. Such a pattern does not wander with the grid, and that is how it would be told apart from a real alias: the grid's signature is not a frequency but a frequency that moves.

Interlaced video, the format of most European broadcasting in 2009, does not help either. An interlaced camera at 25 frames per second captures 50 **fields** per second, each holding alternate rows, each a separate exposure. The fields are samples at 50 per second, and the alias of $100 + 2\delta$ Hz at 50 per second is again $2|\delta|$. Between the two fields of one frame the flicker advances by exactly two cycles, so the two fields agree with each other and interlacing hides nothing that the frame rate had not already hidden.

The film tradition reaches the same blind spot by a different gate. A film camera's rotating shutter is open for a fraction of each frame interval, conventionally half of it, the "180-degree" shutter. At 25 frames per second that is an exposure of 1/50 s, a zero of the sinc: the flicker cancels in every frame before sampling ever arises. Electronic cameras that emulate a shutter angle do the same. The second condition in the list at the end of this chapter is therefore not exotic. It is what a camera operator who follows the conventions of the trade will produce.

### Cameras that run fast

One class of camera escapes the 25/50 family in normal use. Sports broadcasts routinely include slow-motion replays from cameras that capture several times the broadcast rate and play back at the normal one. For a camera of that kind, what matters is the rate of capture, not the rate of playback: the sampling happened at capture. The alias equation, applied by the book to a few multiples of the European rates, gives:

| Capture rate | Alias of $100 + 2\delta$ Hz | Readable? | Largest flicker kept at exposure $1/r$ |
|---|---|---|---|
| 75 fps | $25 + 2\delta$ Hz | yes, sign kept | 0.21 |
| 100 fps | $2\lvert\delta\rvert$ | no, folds onto zero | 0 |
| 150 fps | $50 - 2\delta$ Hz | yes, sign kept (inverted) | 0.41 |
| 300 fps | $100 + 2\delta$ Hz, unaliased | yes | 0.83 |

A rate of three times the broadcast rate puts the flicker at a clean 25 Hz, well clear of every guard band, moving with the grid and keeping its sign. A rate of four times the frame rate (two times the field rate) is blind again, because 100 Hz is a whole multiple of it, as it is of 25 and 50. Exposures shorter than the frame interval, which fast cameras use to freeze motion, keep more of the flicker than the last column shows.

The programme did not examine whether the Berlin broadcast of 2009 carried a replay from such a camera, at what rate it captured, and whether any copy of that replay survives with its frames intact. The table says only that a replay is the one part of a 50 Hz broadcast in which the frame means could hold the grid's clock without a rolling shutter. A replay is also short, a few seconds of real time, and Chapter 17's analysis of clip length applies to it as to any other excerpt. A few seconds of a grid's frequency is nearly a straight line, and a straight line matches almost anywhere.

## The rolling shutter, and the grid a frame rate hides

There is one way round the blind spot, and kage names it. Reading the grid a frame rate hides requires the rolling shutter, whose row-sequential readout samples the flicker at the line rate.[^rs] The geocoder's schema carries the parameter for it, a channel's `line_period_s`, "rolling shutter line period; sets the flicker band an image channel resolves", together with a `shutter` slot that takes `global`, `rolling` or `unknown`.[^rsl]

A **global shutter** exposes every pixel of a frame over the same window. A **rolling shutter**, standard in complementary metal-oxide-semiconductor (CMOS) sensors, exposes the rows one after another: row $j$ of frame $n$ starts its exposure at

$$t_{n,j} = \frac{n}{r} + j\,T_\ell,$$

with $T_\ell$ the line period. Within one frame, the flicker is sampled not at the frame rate but at the line rate $1/T_\ell$, tens of kilohertz, far above 100 Hz. Nothing aliases. Instead, the flicker appears *spatially*: horizontal bands of light and dark, with a period of

$$\Lambda = \frac{1}{2 f_g\, T_\ell}\ \text{rows}.$$

For 1080 rows read out in 1/50 s, the line period is 18.5 μs, the line rate 54 kHz, and the band period 540 rows: two bright bands and two dark bands per frame. The bands are faint at a short exposure (each row still integrates over $e$, so the sinc attenuation of the previous section applies row by row) but they are there.

Now step from frame to frame. Between frame $n$ and frame $n+1$ the flicker's phase advances by $2\pi \cdot 2f_g / r$. At $r = 25$ and $f_g = 50 + \delta$, that is

$$2\pi\,\frac{100 + 2\delta}{25} = 2\pi \cdot 4 + 2\pi\,\frac{2\delta}{25}.$$

The whole turns vanish, and what remains is a small advance of $2\delta/25$ of a band cycle per frame. Per second, the bands **creep** by $2\delta$ band cycles, or

$$v_\text{band} = 2\,\delta(t)\,\Lambda\ \ \text{rows per second}.$$

At nominal frequency the bands stand still. At 30 mHz above nominal they drift by 0.06 band cycles a second, a full cycle every 17 s, and at 30 mHz below they drift the other way. The rolling shutter thus turns the frame rate's blind spot into a slowly crawling stripe whose speed *is* the grid's deviation, and whose direction carries the sign the frame means lost. The derivation is the book's; the method it describes is the one kage cites and has scheduled.

```chart
{"caption": "Synthetic rolling-shutter stripes: frame brightness by row (1080 rows read in 1/50 s, 1/250 s exposure, 10 % flicker), every fourth frame of 20 s at 25 fps, side by side for three grid deviations. With the grid at nominal (left panel) the two bands per frame stand still. At +30 mHz (middle) they creep downwards one band cycle every 17 s; at −30 mHz (right) they creep upwards. Click a **deviation** in the bars to colour one panel alone; brush the time histogram to see the first and last seconds of each. Model, not footage.",
 "spec": {"version": "spectacular/v0", "data": {"url": "16-rolling.csv"},
  "fields": {"panel_x": {"type": "quantitative", "title": "frame (three panels: +0, +30, −30 mHz)"}, "row": {"type": "quantitative", "title": "sensor row"},
             "intensity": {"type": "quantitative", "title": "relative brightness"}, "time_s": {"type": "quantitative", "title": "time (s)"},
             "deviation": {"type": "nominal", "title": "grid deviation", "domain": ["+0 mHz", "+30 mHz", "-30 mHz"]}},
  "layout": {"columns": 2},
  "views": [
   {"id": "stripes", "type": "scatter", "title": "Rows against frames", "x": "panel_x", "y": "row", "color": "intensity", "pointSize": 2.2, "height": 380, "span": 2},
   {"id": "dev", "type": "bars", "title": "Grid deviation", "field": "deviation"},
   {"id": "t", "type": "histogram", "title": "Time", "field": "time_s", "bins": 50}]}}
```

Two practical complications stand between the derivation and a reading. The line period has to be known. A sensor that idles for some lines between frames (readout blanking) has an effective $T_\ell$ that differs from the active readout time divided by the number of rows. The band period and drift must be calibrated against it. And the camera must have a rolling shutter in the first place. Many high-definition broadcast cameras of the late 2000s used charge-coupled device (CCD) sensors, which have a global shutter and show no bands at all; that is general background, not something the programme measured.[^ccd] The Berlin submission leaves the question exactly where the evidence leaves it, with the image channel declared at 50 Hz, `shutter: unknown`, and no line period.

## What the image channel could and could not say

For the race, the chain of this chapter ends in a short list of conditions, each a physical precondition rather than a software limitation:

1. The floodlights must flicker at $2f_g$ at all, which requires magnetic ballasts.
2. The exposure must not be a whole multiple of 1/100 s, or the flicker cancels in every frame.
3. At 25 or 50 fps the frame means show the grid only as a beat at $2|\delta|$, inside the guard band at zero; a global-shutter broadcast camera cannot be read for the grid.
4. A rolling-shutter camera could be read through the creep of its bands, if its line period were known.
5. Footage from a camera at a rate outside the 25/50 family (a 30 or 60 fps consumer camera in the stands, say) would show the flicker as a clean alias at 10 or 20 Hz.

None of these could be checked from what the programme held. The book's results table records the check plainly: grid flicker in frame means at 25 or 50 fps cannot apply, because 100 Hz aliases to 0 Hz. The geocoder's own image electric-network frequency (ENF) system has no resolver. The image reader kage reads the flicker only to say *which* grid lit a scene, not *when*. Its rolling-shutter reader (P3) and the matching of ENF against grid records (P6) are still open steps in its build order.[^order]

Even if the image channel could be read, it would not settle the time on its own. The point of reading it at all is that it is a *second instrument*: the image sensor, not the microphone. In the geocoder's decision rule, two readings that rest on disjoint sensors can corroborate a value; two that rest on the same sensor cannot. For exactly that reason, the README of tsuchi[^next] lists `enf_flicker` first among its next systems: it is "the first finding with a disjoint chain (camera rather than microphone), so the first that can license another." With the image channel blind, the race's grid clock rests on the sound alone. Chapter 17 asks how much the sound can carry.

[^riddle]: kage `docs/manuscript/kage.tex`, section "Mains flicker" ("frame means never show the grid a frame rate was chosen for"); `docs/specification.md`, the alias table ("A 25 fps camera in Europe cannot show its own 50 Hz lights").
[^pre]: geodcat-ap-plus-consumer `schema/examples/Submission-bolt-2009.yaml`, signature `enf-flicker`; `crates/gdc-geocode/src/lib.rs`, the flicker signature ("mains lighting in view, flickering at twice the grid frequency").
[^sinc]: kage `docs/manuscript/kage.tex`, section "Mains flicker", the attenuation $\operatorname{sinc}(2f_g e)$ and Eq. (alias); `rust/kage-core/src/flicker.rs`.
[^guard]: kage `docs/manuscript/kage.tex`, section "Mains flicker", and the appendix of defaults (Welch windows, guard of two bins, threshold 12).
[^kval]: kage `docs/manuscript/kage.tex`, section "Validation", paragraph "Flicker" and figure "Mains flicker". Synthetic clips with fixed seeds.
[^rs]: kage `docs/manuscript/kage.tex`, end of section "Mains flicker", citing Su, Hajj-Ahmad, Garg and Wu (International Conference on Image Processing (ICIP) 2014).
[^rsl]: geodcat-ap-plus-consumer `schema/geocode.yaml`, channel slots `line_period_s` and `shutter`.
[^ccd]: General background on 2009-era broadcast sensors, given as context; no camera of the Berlin broadcast is identified in the programme's records.
[^order]: kage `docs/specification.md`, "Build order": P3 (`rolling_shutter`, flicker from row bands) and P6 (ENF matched against grid records) are open. geodcat-ap-plus-consumer `README.md` §14.3 lists `enf_flicker` as declared, not yet run.
[^next]: `tsuchi/README.md` §5, "Scope and next systems".

+++
title = "kage"
tagline = "Asks whether one acquisition explains every trace in a video."
division = "industry"
label = "Video forensics"
field = "Video forensics"
family = "recordings"
card = "Asks whether one physical acquisition explains every trace in a video: sensor noise, mains flicker, the turning sky, and the timeline shared by several cameras, each read as an interval."
dek = "kage does not classify a video as real or generated. It reads the physical traces a camera leaves (the noise of one sensor, the flicker of one grid, the rotation of one sky, one speed of sound between cameras) and asks whether a single acquisition could have produced all of them together."
+++

Most tools that judge whether a video is genuine are classifiers. They are trained on examples of one generator's output and on camera footage, and they return a score. kage's manuscript states the weakness of that design in two sentences. Such detectors inherit the weaknesses of any learned classifier facing an adaptive adversary. The reason is that a generator or a post-processing step can be optimised against the detector or against the human observer it was meant to emulate. And they say nothing about *why* a video is judged one way or the other.[^intro]

kage starts from an older line of work in multimedia forensics: the physical traces a camera recording carries because it was made by a camera. A sensor has one gain, so its noise follows one curve. Lamps on an alternating supply flicker at twice the grid frequency, and a camera samples that flicker at its frame rate. The sky turns at a rate known to parts in a billion. Light and sound leave an event together and arrive at different times. Each of these is a **constraint with free parameters**, and the test kage applies is never whether one trace looks right. It is whether all the readings can be explained by one assignment of the parameters.

The method was written in December 2026, in the same days as the geocoding extension of geodcat-ap-plus-consumer described on the [sibling page](05-geocoding-recordings.html), and as one of three readers built from one schema. The sprint book tells that story in [Readers of one family](../sprint/19-readers-of-one-family.html). This page takes kage apart: its report model, each of its readers with the equations it uses, the validation it reports, and where the book's own re-computations agree or disagree with its documents.

| Result | Value | Source |
|---|---|---|
| Cuts read in a four-shot clip with a flash | 3 of 3 at the exact true frames; flash not cut | validation, shots |
| Noise halves test, ratios of 1.5 or more | inconsistent in 24 of 24 pairs | validation, halves |
| Flicker readings against the alias equation | 16 of 16 as predicted | validation, flicker |
| Playback factor from a star field | interval 4–5 % wide, truth inside at every factor | validation, sky |
| Latitude from a setting sun | 10 of 10 intervals contain the truth | validation, sky |
| Offsets between three recordings | 48 of 48 within their intervals | validation, alignment |

## A reading is an interval at stated thresholds

The first principle concerns what kage reports. A **reading** is a measurement result reported by a declared instrument about one property of a recording. It is never a statement of what the recording *is*. Every quantity is a closed interval $[a, b]$ at a declared coverage, and every reading lists the thresholds it was made at.[^principles] The manuscript separates two kinds.

- **Resolution limits** are the smallest differences the instrument can tell apart. They follow from the instrument itself: the rank band of a quantile, the frequency resolution $1/T$ of a spectrum of length $T$, the diameter of a disc in pixels.
- **Decision thresholds** are choices, stated so that they can be changed and argued with: the ratio by which two noise levels must differ, or the signal-to-noise ratio above which a spectral peak counts as flicker.

A **consistent** reading therefore means "no difference found at these thresholds", and an **inconsistent** one "a difference larger than these thresholds". A finer instrument can split what a coarser one reads alike. Every report identifies the full set of thresholds by its SHA-256 digest, so two reports made with different settings can never be confused.

Each reading has an outcome. A reading proper is consistent, inconsistent, **absent** (the expected trace is missing) or **undetermined**. Otherwise the outcome states the reason: **no signal** (the source of the trace is not in view), **precondition unmet** (a variable frame rate, a moving camera), or **below resolution** (too short, too small). An absent or inconsistent reading always lists the processing that would produce the same observation. The reason is stated in the manuscript: an absent trace is evidence about the processing chain, not about how the content was made. Denoising removes sensor noise from genuine footage as thoroughly as a generator that never had any.

## Six constraints and their free parameters

Every class of trace tests one of six constraints. The free parameters are what make the list usable.[^principles]

| Constraint | Statement | Free parameters |
|---|---|---|
| one camera | one sensor with one gain and one optical path per shot | gain, read noise, distortion (readout time in the specification) |
| one rigid world | one rigid static scene per shot, along one camera trajectory | structure, trajectory |
| one light | one configuration of light sources | directions, solar altitude and azimuth, latitude |
| one time scale | one time scale shared by the frame clock and the physics of the scene | playback factor, $g$ |
| one grid | one synchronous grid feeding the hum and the flicker | nominal frequency, phase |
| one speed of sound | one speed of sound between visible events and their sound | distances, temperature |

A time-lapse is not a violation of the time-scale constraint. It is an assignment of the playback factor. What violates the constraint is two readings that demand different playback factors, or a rate that changes within one shot. The same holds everywhere: a 60 Hz grid is not suspicious; a 60 Hz hum under a picture lit from a 50 Hz grid is. The specification calls this **Mode A**, internal commitments, because it needs no metadata and no claim from outside. The readings of every class that tests a constraint must be satisfiable by one assignment of its parameters. When they are not, in the specification's words, the parts of the video disagree about the physics that made them.[^modes]

## Instruments, and why it takes three

A reading is held by an **instrument**: a pair of a transducer and a method. Readings that share both are one instrument, however many shots they cover. Two transducers that agree about a shared emitter, such as a microphone and an image sensor that both see the mains grid, are not counted as dependent. The emitter is what the constraint is about, and their agreement is the evidence sought.[^principles]

The status rule is short.[^status]

- A constraint is **contested** when any reading is inconsistent with it. The smallest set of readings that cannot hold together is named.
- It is **corroborated** when at least three independent instruments give consistent readings of it and none contests it.
- Otherwise it is **undetermined**.

Absent readings bear on no constraint, since the processing they list removes traces without contesting the acquisition. Two clocks in one shot, a star field and a disc, must agree on the playback factor, and disjoint intervals contest the time-scale constraint.

Three instruments is a stricter bar than the geocoder's, which publishes a value when two bands resting on disjoint sensor sets overlap. The two rules answer different questions. The geocoder asks for an *instant*, and two independent agreeing bands narrow it. kage asks whether a *constraint* holds, and its manuscript sets the bar at three. The manuscript states the consequence without softening it. With the present estimators a single recording reaches at most two instruments on the grid constraint: the microphone through the hum, and the image sensor through the flicker. Its grid constraint therefore stays undetermined unless contested. In the manuscript's words, that is the honest state of one recording read by two transducers. A second camera, or a rolling-shutter reading, is what would lift it.

$$\text{status}(c) = \begin{cases} \text{contested} & \exists\, r \in R_c : r \text{ inconsistent} \\ \text{corroborated} & |\{\text{instr}(r) : r \in R_c,\ r \text{ consistent}\}| \ge 3 \\ \text{undetermined} & \text{otherwise} \end{cases}$$

Here $R_c$ is the set of readings attached to constraint $c$. The asymmetry is deliberate: one inconsistent reading contests, three consistent instruments are needed to corroborate.

```aside The words changed in the last commit
kage's terms were renamed shortly before this page was written. A commit titled "replace in-house terms with established ones" changed the manuscript, and only the manuscript. The README, the command line's output, the report schema and the explainer page still use the earlier words. This page follows the manuscript. For anyone reading a report:

| Manuscript (this page) | Report, README, explainer |
|---|---|
| consistent | present |
| inconsistent | incoherent |
| undetermined | open |
| corroborated (a timeline) | witnessed |
| constraint | commitment |
| resolution limits and decision thresholds | floors |
| metadata classes: none, encoding only, device, software, device and software | symbol, collapsed, index, icon, composite (Peirce's terms) |
| cycle consistency | holonomy |

The meaning did not change; only the vocabulary did. The sprint book's chapter 19 uses the manuscript's words.
```

## Cutting before comparing

A shot is an uninterrupted recording by one camera, so a reading made across a cut would mix two recordings. Its inconsistency would only show the edit. kage therefore cuts first.[^shots] Every frame is reduced to $64\times36$ grey samples by area averaging, and two cues are computed between consecutive frames $t-1$ and $t$:

$$J_h(t) = \tfrac12\,\lVert h_t - h_{t-1}\rVert_1, \qquad J_g(t) = \min\!\Bigl(1,\ \tfrac{1}{64}\,\overline{|g_t - g_{t-1}|}\Bigr), \qquad J(t) = \max(J_h, J_g).$$

$J_h$ is the total-variation distance between 32-bin brightness histograms. $J_g$ is the mean absolute difference of $16\times9$ layout thumbnails, scaled so that a difference of 64 grey levels counts as complete. The layout cue catches cuts between shots with equal histograms, such as a scene and its mirror image, which histogram methods miss.

Frame $t$ starts a shot when three conditions hold. The score reaches $J(t)\ge0.3$. It is at least three times the median score $\tilde J_{15}(t)$ over the 15 frames on either side, so that steady motion, which raises every frame's score together, does not cut. And the jump is not a flash: no frame within three frames after $t$ returns to frame $t-1$, and no frame within three before $t-1$ matches frame $t$. A cut that would leave a shot shorter than 0.4 s is not made. Dissolves and wipes are not detected; they stay inside one shot.

The validation clip is 10 s at 25 fps, in four shots of 2.5 s with different scenes and noise levels ($\sigma = 4, 9, 6, 3$). The third shot holds a slow pan, and a three-frame flash falls at 3.72 s. The cuts were read at 2.48, 4.96 and 7.44 s, the exact true frames. The flash reached the full change score at its onset and again at its end, and was not cut. All six pairs of shots were then compared on their noise and found **distinct**, in 4 of 4 to 14 of 18 common intensity bins, as different noise levels require. Distinct shots are what an edit between cameras produces, and the manuscript is explicit that they are not a finding against the video.

```chart
{"caption": "Change score of kage's validation clip, frame by frame (published result). Click **flash, not cut** in the event bars: the flash scores 1.0 twice, at its onset (3.72 s) and at its end (3.84 s), exactly as high as a real cut, and the flash rule keeps it inside shot 2. Click **cut read**: three frames, each the first frame of a new shot. Click **shot 3**: the slow pan scores no higher than the background of the other shots (below 0.05), far from the threshold of 0.3.",
 "spec": {"version": "spectacular/v0", "data": {"url": "06-shots.csv"},
  "fields": {"time_s": {"type": "quantitative", "title": "time (s)"}, "change_score": {"type": "quantitative", "title": "change score J"},
             "event": {"type": "nominal", "domain": ["steady", "cut read", "flash, not cut"]},
             "shot": {"type": "nominal", "domain": ["shot 1", "shot 2", "shot 3", "shot 4"]}},
  "layout": {"columns": 2},
  "views": [
   {"id": "j", "type": "scatter", "title": "Change score against time", "x": "time_s", "y": "change_score", "color": "event", "pointSize": 3.5, "height": 300, "span": 2},
   {"id": "ev", "type": "bars", "title": "Event", "field": "event"},
   {"id": "sh", "type": "bars", "title": "Shot", "field": "shot"}]}}
```

## One sensor, two halves

The one-camera constraint is read through sensor noise.[^noise] Photon shot noise and read noise make the noise variance a function of intensity, set by the sensor and its gain. Video is gamma-encoded, which makes that function nearly flat in intensity, so its slope carries little information. kage compares instead the **left and right halves** of the frame. One sensor at one gain gives the same noise curve on both halves, while lens shading varies radially and is therefore symmetric about the centre. A composite of two sources, or a region generated separately, has no reason to match.

For each $8\times8$ block, noise is estimated with Immerkær's operator:

$$\hat\sigma = \sqrt{\frac{\pi}{2}}\;\frac{1}{6\,(W-2)(H-2)}\sum_{x,y}\bigl|(I * N)(x,y)\bigr|, \qquad N = \begin{pmatrix}1&-2&1\\-2&4&-2\\1&-2&1\end{pmatrix}.$$

The kernel $N$ is the difference of two Laplacians. It annihilates any locally linear intensity, and its response to smooth structure is nearly zero. Applied to white Gaussian noise, the mean absolute response scaled by $\sqrt{\pi/2}/6$ is an estimate of $\sigma$. Blocks are binned by their mean intensity, in bins 10 levels wide between 16 and 236, and blocks with clipped pixels are excluded.

Each bin is represented by the **lower decile** of its block estimates. Texture can only raise an estimate, never lower it, so the lowest estimates are the ones least contaminated by the scene. The decile is reported as a distribution-free interval from order statistics: the ranks

$$nq \pm z\sqrt{nq(1-q)}, \qquad q = 0.1,\ z = 3,$$

bound the decile without any assumption about the distribution of block estimates. A bin **differs** between the halves when its two intervals are disjoint *and* their nearer ends differ by more than a ratio of 1.25. Two or more differing bins make the reading inconsistent. The ratio is needed because the rank intervals narrow as the number of blocks grows, while local tone mapping and pixel response non-uniformity cause differences of a few per cent in real cameras. Noise is read on up to 96 frames spaced evenly over the clip, each shot separately.

The validation applied every pair of noise levels from $\{2, 4, 6, 8, 10, 12\}$ to the two halves of an intensity ramp. Equal levels read consistent, with no differing bins (6 of 6). Ratios of 1.5 or more read inconsistent in all 19 compared bins (24 of 24 pairs). Ratios of 1.2 and 1.25 read consistent (4 of 4), as the threshold of 1.25 requires. The ratio 1.33 sits at the resolution: 6 on the left and 8 on the right read consistent, while 8 on the left and 6 on the right read inconsistent in 3 of 19 bins. The halves test separates noise levels that differ by half or more, and is undecided near a third.

```chart
{"caption": "The halves test on every pair of noise levels (published result; one row per compared intensity bin). Each matrix cell holds 19 or 20 bins. Click **differs** in the bin bars: the matrix keeps only differing bins, and every cell off a narrow band around the diagonal is full, while the diagonal and its neighbours (ratios 1.2 and 1.25) are empty. The one partial cell is σ = 8 on the left against σ = 6 on the right, 3 of 19 bins, at the resolution limit; its mirror image reads consistent. Click **inconsistent** in the reading bars to see which pairs were declared.",
 "spec": {"version": "spectacular/v0", "data": {"url": "06-halves.csv"},
  "fields": {"left_half": {"type": "nominal", "title": "noise on the left half", "domain": ["σ = 2", "σ = 4", "σ = 6", "σ = 8", "σ = 10", "σ = 12"]},
             "right_half": {"type": "nominal", "title": "noise on the right half", "domain": ["σ = 2", "σ = 4", "σ = 6", "σ = 8", "σ = 10", "σ = 12"]},
             "ratio": {"type": "quantitative", "title": "ratio of the larger to the smaller"},
             "reading": {"type": "nominal", "domain": ["consistent", "inconsistent"]},
             "bin": {"type": "nominal", "title": "intensity bin", "domain": ["agrees", "differs"]}},
  "layout": {"columns": 3},
  "views": [
   {"id": "m", "type": "matrix", "title": "Bins per pair of halves", "x": "right_half", "y": "left_half", "height": 330, "span": 2},
   {"id": "b", "type": "bars", "title": "Bin", "field": "bin"},
   {"id": "r", "type": "bars", "title": "Reading", "field": "reading"},
   {"id": "q", "type": "histogram", "title": "Ratio of noise levels", "field": "ratio", "bins": 24, "span": 2}]}}
```

Two further experiments bound what the noise reading is worth. White Gaussian noise of $\sigma$ from 1 to 16 grey levels was added to a $320\times240$ ramp. The reading is linear in the added noise with slope 0.79; the ratio of read to added lies between 0.787 and 0.826 over the whole range. The lower decile of Immerkær estimates of pure Gaussian noise is a fixed fraction of $\sigma$, so the manuscript calls the reading a monotone *index* of noise rather than an unbiased estimate. That does not affect the halves test or the comparison of shots, which compare like with like.

The second experiment is the one that sets the reader's scope. The $\sigma = 6$ ramp was encoded with x264 at constant rate factors (CRF) from 0 to 45. The reading is unchanged up to CRF 18, falls slightly at CRF 20, halves at CRF 23, and is **absent** from CRF 26 on. Streaming services encode in that range. The manuscript states the conclusion plainly: the noise estimate applies to high-quality material only, and on most web video the traces of the sensor and the processing chain say nothing.

```chart
{"caption": "The noise level read, as intervals (published results). Click **noise added** in the experiment bars: the read level grows in proportion to the added noise, about 0.79 of it, with intervals a few per cent wide. Click **x264 at CRF, σ = 6**: the reading holds near 4.7 to CRF 18, slips at 20, halves at 23 and collapses at 26, where kage reports the trace as absent. Brush the setting histogram to pick a range of noise levels or rate factors.",
 "spec": {"version": "spectacular/v0", "data": {"url": "06-noise.csv"},
  "fields": {"low": {"type": "quantitative", "title": "noise read (grey levels)"}, "high": {"type": "quantitative", "title": "high"},
             "condition": {"type": "nominal"}, "experiment": {"type": "nominal", "domain": ["noise added", "x264 at CRF, σ = 6"]},
             "setting": {"type": "quantitative", "title": "σ added, or CRF"},
             "reading": {"type": "nominal", "domain": ["level read", "absent"]},
             "read_over_added": {"type": "quantitative", "title": "read ÷ added"}},
  "layout": {"columns": 3},
  "views": [
   {"id": "iv", "type": "interval", "title": "Noise read", "low": "low", "high": "high", "label": "condition", "color": "reading", "height": 420, "span": 2},
   {"id": "ex", "type": "bars", "title": "Experiment", "field": "experiment"},
   {"id": "st", "type": "histogram", "title": "Setting", "field": "setting", "bins": 23, "span": 3}]}}
```

## Flicker: where the grid lands in the frame means

Lamps on an alternating supply of frequency $f_g$ emit light modulated at $2f_g$, because brightness follows the square of the current. A camera integrates that light over its exposure $e$ and samples it at the frame rate $r$. The frame mean therefore carries the modulation attenuated by $\operatorname{sinc}(2f_g e)$ and aliased to[^flicker]

$$a(2f_g, r) = \bigl|\,2f_g - r\,\operatorname{round}(2f_g/r)\,\bigr| \in [0, r/2].$$

kage computes a Welch spectrum of the frame means inside each shot, with 8 s Hann windows, 50 % overlap and linear detrending, and looks for power at the aliases of both grids. An alias within two resolution bins (0.25 Hz) of 0 Hz or of $r/2$ cannot be told from slow drift or from its own mirror image, and is declared unreadable.

The consequence is the sentence the manuscript puts in italics: *frame means never show the grid a frame rate was chosen for*. Frame rates were chosen to avoid visible flicker. European television runs at 25 fps, an exact divisor of 100 Hz, so the flicker of a 50 Hz grid lands at 0 Hz. North American video runs at 30 or 29.97 fps, which puts 120 Hz at 0 or 0.12 Hz. The grid of the country a camera was built for is exactly the grid it cannot see in frame means.

| Frame rate (fps) | 100 Hz (50 Hz grid) | 120 Hz (60 Hz grid) |
|---|---|---|
| 23.976 | 4.10 Hz | 0.12 Hz, unreadable |
| 24 | 4.00 Hz | 0 Hz, unreadable |
| 25 | 0 Hz, unreadable | 5.00 Hz |
| 29.97 | 10.09 Hz | 0.12 Hz, unreadable |
| 30 | 10.00 Hz | 0 Hz, unreadable |
| 48 | 4.00 Hz | 24 Hz $= r/2$, unreadable |
| 50 | 0 Hz, unreadable | 20.00 Hz |
| 59.94 | 19.88 Hz | 0.12 Hz, unreadable |
| 60 | 20.00 Hz | 0 Hz, unreadable |

```chart
{"caption": "Where mains flicker lands in the frame means, for every frame rate from 10 to 120 fps, computed from kage's alias equation (the explainer's frame-rate calculator, as a figure). Click **unreadable** in the readability bars: the unreadable rates are those near an integer divisor of the flicker frequency (alias at 0 Hz: 24, 25, 30, 50, 60 fps) and those where the flicker falls at half the frame rate (48 fps for 120 Hz). Brush the frame-rate histogram around 25 fps: the 50 Hz grid falls to 0 Hz while the 60 Hz grid sits at 5 Hz. Click a **grid** to follow one sawtooth.",
 "spec": {"version": "spectacular/v0", "data": {"url": "06-alias.csv"},
  "fields": {"frame_rate_fps": {"type": "quantitative", "title": "frame rate (fps)"}, "alias_hz": {"type": "quantitative", "title": "alias in the frame means (Hz)"},
             "grid": {"type": "nominal", "domain": ["50 Hz grid (100 Hz flicker)", "60 Hz grid (120 Hz flicker)"]},
             "readability": {"type": "nominal", "domain": ["readable", "unreadable (within 0.25 Hz of 0 or r/2)"]},
             "alias_over_nyquist": {"type": "quantitative", "title": "alias ÷ (r/2)"}},
  "layout": {"columns": 2},
  "views": [
   {"id": "a", "type": "scatter", "title": "Alias against frame rate", "x": "frame_rate_fps", "y": "alias_hz", "color": "grid", "pointSize": 1.6, "height": 330, "span": 2},
   {"id": "rd", "type": "bars", "title": "Readability", "field": "readability", "color": "grid"},
   {"id": "fr", "type": "histogram", "title": "Frame rate", "field": "frame_rate_fps", "bins": 110}]}}
```

One grid's alias standing above the median spectral power by the decision threshold of 12 gives a consistent reading, with the grid's nominal frequency as its measure. Both aliases at once give inconsistent, since no single supply produces both. Neither gives no signal. Every finding states which grid is unreadable at its frame rate, so a no-signal reading at 25 fps says "a 50 Hz grid would not show here", not "there is no grid".

The validation lit clips of 20 s ($160\times120$ pixels, noise $\sigma = 2$) by $1 + m\sin(2\pi\cdot 2f_g t)$ integrated over a 1/250 s exposure. It used eight frame rates and both grids, at a depth of $m = 3\%$. All 16 readings were as the table predicts: the eight readable combinations read consistent with the correct grid, and the eight unreadable ones read no signal and named the grid the frame rate hides. At 30 fps on a 50 Hz grid, the alias stood out at 10 Hz. Its power over the median fell with the square of the depth, from $1.2\times10^6$ at 3 % to 339 at 0.05 %, still 28 times the threshold. Without flicker the reading was no signal.

The book re-computed that spectrum from the stated recipe, as a check that the published numbers follow from it. A 20 s clip at 30 fps gives 600 frame means. The frame mean of 19,200 pixels with noise $\sigma = 2$ carries noise $2/\sqrt{19200} \approx 0.014$ grey levels. Light integrated over a 1/250 s exposure gives the flicker term exactly. Welch windows of 240 frames with 50 % overlap give four windows and bins of 0.125 Hz, so two bins are 0.25 Hz, the guard band. The re-computation finds power over the median of $1.5\times10^6$ at 3 % and 422 at 0.05 %, against the published $1.2\times10^6$ and 339. The ratio between the two depths is $3.5\times10^3$ in both, close to $(3/0.05)^2 = 3600$, the square law. The remaining factor of about 1.2 depends on the noise draw and the base brightness, which the manuscript does not state.

```chart
{"caption": "Welch spectrum of the frame means of a synthetic 30 fps clip lit from a 50 Hz grid, re-computed by the book from kage's stated recipe (log₁₀ of power over the median; 4 is ten thousand times the median). Click a **depth**: at 3 % the alias at 10 Hz stands six orders of magnitude above the floor; at 0.05 % it still stands near 400, above the threshold of 12 (log 1.08). Click **no flicker**: nothing stands out. Click **guard band** in the bars: the bins within 0.25 Hz of 0 Hz and of 15 Hz, which are not read; at 30 fps a 60 Hz grid's alias lands at 0 Hz, inside the guard.",
 "spec": {"version": "spectacular/v0", "data": {"url": "06-spectrum.csv"},
  "fields": {"frequency_hz": {"type": "quantitative", "title": "frequency in the frame means (Hz)"},
             "log10_power_over_median": {"type": "quantitative", "title": "log₁₀ power ÷ median"},
             "depth": {"type": "nominal", "title": "flicker depth", "domain": ["3 %", "1 %", "0.1 %", "0.05 %", "no flicker"]},
             "where": {"type": "nominal", "domain": ["alias of the 50 Hz grid (10 Hz)", "guard band (60 Hz grid aliases to 0 Hz)", "elsewhere"]}},
  "layout": {"columns": 2},
  "views": [
   {"id": "s", "type": "scatter", "title": "Spectrum of the frame means", "x": "frequency_hz", "y": "log10_power_over_median", "color": "where", "pointSize": 2.5, "height": 320, "span": 2},
   {"id": "d", "type": "bars", "title": "Flicker depth", "field": "depth"},
   {"id": "w", "type": "bars", "title": "Where", "field": "where"}]}}
```

The sprint book follows the same alias into a broadcast clip of a 100 m final, in [Flicker in the frames](../sprint/16-flicker-in-the-frames.html). It shows why 25 fps footage from a 50 Hz country cannot reveal its grid this way.

### Coupling the picture to the sound

A hum read from the soundtrack gives the grid the recording ran on, independently of the picture. The geocoder's audio crate and kage's sibling reader of the audio chain both read it.[^coupling] Here kage compares the audio's grid with the grid read from the flicker. The same grid reads consistent, different grids read inconsistent, and a missing side reads undetermined. An inconsistent coupling lists its other causes with it: sound laid over the picture from another recording, lighting on a separate supply, a battery-powered recorder. The coupling is not counted as an instrument of its own. Its two sides are already counted (the microphone through the hum, the image sensor through the flicker), and it can only contest the grid constraint, never add to its corroboration. That is the source of the single-recording ceiling stated above.

## The sky as a clock

Several processes in a scene run at rates known far better than any video's frame clock. The most precise is the Earth's rotation. The sky turns once per sidereal day, $T_\star = 86\,164.0905$ s, that is $\Omega = 15.041''$ per second. A camera fixed to the ground that sees the sky therefore contains a clock. Its reading, divided by the frame clock, is the **playback factor** $p$ of the clip: 1 in real time, 30 for a time-lapse that compresses 30 s into one.[^sky]

### Stars: the angle from the spectrum of the homography

The method's most distinctive result is a reading of that angle which needs no calibration of the camera at all. It rests on a proposition and a lemma, both short enough to give whole.

**Proposition (homography).** Let a pinhole camera with intrinsic matrix $K$ be fixed relative to the ground, and let the sky turn by the rotation $R_\theta$ about the celestial pole between two frames. The images $x, x'$ of any star in the two frames are related by $x' \sim Hx$ with

$$H = K R_\theta K^{-1}.$$

In particular $H$ is similar to $R_\theta$. *Proof.* A star at infinity in direction $d$ (camera coordinates) images to $x \sim Kd$. After the rotation its direction is $R_\theta d$, imaging to $x' \sim K R_\theta d = K R_\theta K^{-1} x$.

**Lemma (angle).** Let $M = H/\det(H)^{1/3}$ and $E = M - I$. The sum of the principal $2\times2$ minors of $E$ equals $4\sin^2(\theta/2)$, so that

$$\theta = 2\arcsin\Bigl(\tfrac12\sqrt{\textstyle\sum_{i<j}\bigl(E_{ii}E_{jj} - E_{ij}E_{ji}\bigr)}\Bigr).$$

*Proof.* $M$ is similar to $R_\theta$, whose eigenvalues are $1, e^{i\theta}, e^{-i\theta}$. The eigenvalues of $E$ are therefore $0,\ e^{i\theta}-1,\ e^{-i\theta}-1$. The sum of principal $2\times2$ minors is the second elementary symmetric function of the eigenvalues, which equals $(e^{i\theta}-1)(e^{-i\theta}-1) = 2 - 2\cos\theta = 4\sin^2(\theta/2)$.

The corollary is the reason the reader exists. The angle the Earth turned between two frames is read from star positions alone. It needs no focal length, principal point, skew or pointing direction, and it holds whether or not the pole is in the frame. Similar matrices share their spectrum, and the camera's intrinsics are exactly a change of basis. Normalising by the cube root of the determinant removes the arbitrary scale of a homography, which is defined only up to a factor.

The book checked the identity numerically before using it. The test used 900 random cameras, with focal lengths 350 to 2800 px, principal points up to 120 px off centre and a small skew. Poles lay 0° to 80° off the optical axis, angles ran from 0.01° to 10°, and $H$ was multiplied by an arbitrary scale. Over all of them, the lemma returned the true angle to within $7\times10^{-15}$ degrees, the limit of double precision.

In kage the homography comes from a pipeline. Up to 240 full-resolution frames are sampled evenly over the clip. In each, point sources are detected as strict local maxima at least six noise deviations above the mean of the surrounding $7\times7$ border, with no extended structure in that border; centroids are taken over $3\times3$. Sources are linked between consecutive samples by mutual nearest neighbours within 3 px, after predicting each star's position with the previous step's homography. For every sample $k$ after a reference sample, the homography from the reference positions to those at $k$ is fitted with the normalised direct linear transform inside random sample consensus (RANSAC). The fit uses a 1 px inlier threshold and needs at least eight inliers. RANSAC removes satellites, aircraft and mismatches. The lemma then gives $\theta_k$.

A line $\theta_k = \theta_0 + \omega t_k$ is fitted by least squares. The rate interval is $\omega \pm 3\,\mathrm{SE}(\omega)$, three standard errors (SE) of the fitted rate. The playback factor interval is $p = \omega/\Omega$, widened by a declared 2 % model tolerance for lens distortion and atmospheric refraction, which break the pinhole model. The Earth turns at one rate. If the rates fitted to the first and second halves of the samples have disjoint intervals, the reading is inconsistent, because the clip was retimed or speed-ramped. The background shift between the first and the last frame of a shot is estimated on reduced frames, with discs and stars masked, and a camera that moved makes the reading's precondition unmet. A camera on an equatorial tracking mount reads a still sky, and the reading lists that cause.

```aside Is the sum of minors better conditioned than the trace?
The manuscript adds a remark after the lemma: the minor sum is first-order in θ under a perturbation of H, and therefore well conditioned for angles above the noise of the estimated homography, unlike the trace, in which θ enters only at second order. The trace formula it refers to is the classical one, $\cos\theta = (\operatorname{tr} M - 1)/2$.

The book's re-computation does not bear this remark out. Algebraically, for any $M$ with eigenvalues $1, e^{\pm i\theta}$, the second symmetric function of $M$ equals its trace, so the minor sum of $E = M - I$ is exactly $3 - \operatorname{tr} M$. Both quantities equal $2 - 2\cos\theta$, which is second order in θ, and on a noise-free homography the two formulas are the same function. Under noise they could differ, because a fitted $H$ is no longer exactly similar to a rotation. The re-computation fitted 900 homographies from 60 star positions with pixel noise of 0.1, 0.5 and 1.5 px using the normalised DLT, and read θ both ways. The median relative errors were 1.8 % and 1.9 % at 0.1 px, 19 % and 19 % at 0.5 px, and 42 % and 42 % at 1.5 px; on the same homography the two relative errors differed from each other by a median of 0.25 %. Both errors scale with the pixel noise divided by how far the field moves (about $f\theta$ in pixels), with a slope near 0.8 in logarithms.

What the lemma buys, freedom from calibration and from scale, holds for both formulas. The conditioning remark is a claim about one of them that this re-computation, which does not reproduce kage's RANSAC or its 240-sample line fit, finds no difference for.
```

```chart
{"caption": "The angle the sky turned, read from a noisy homography by the sum of minors and by the trace: the book's re-computation over 900 random cameras (900 per method). Each point is one camera and one method; the vertical axis is log₁₀ of the relative error (−2 is 1 %), the horizontal axis log₁₀ of the pixel noise over the field's motion fθ. Click **trace** and then **sum of minors** in the method bars: the two clouds coincide. Click a **pixel noise** level. Brush the right half of the scatter: when the field moves less than about ten times the noise, the angle is lost by either method, which is why kage fits a line through up to 240 frames.",
 "spec": {"version": "spectacular/v0", "data": {"url": "06-homography.csv"},
  "fields": {"log10_noise_over_shift": {"type": "quantitative", "title": "log₁₀ (pixel noise ÷ fθ)"},
             "log10_relative_error": {"type": "quantitative", "title": "log₁₀ relative error of θ"},
             "method": {"type": "nominal", "domain": ["sum of minors", "trace"]},
             "pixel_noise": {"type": "nominal", "title": "pixel noise", "domain": ["0.1 px", "0.5 px", "1.5 px"]},
             "log10_theta_deg": {"type": "quantitative", "title": "log₁₀ θ (degrees)"},
             "theta_deg": {"type": "quantitative", "title": "θ (degrees)"},
             "focal_px": {"type": "quantitative", "title": "focal length (px)"},
             "pole_off_axis_deg": {"type": "quantitative", "title": "pole off axis (°)"}},
  "layout": {"columns": 3},
  "views": [
   {"id": "e", "type": "scatter", "title": "Error against noise over motion", "x": "log10_noise_over_shift", "y": "log10_relative_error", "color": "method", "pointSize": 2.2, "height": 340, "span": 3},
   {"id": "m", "type": "bars", "title": "Method", "field": "method"},
   {"id": "n", "type": "bars", "title": "Pixel noise", "field": "pixel_noise"},
   {"id": "t", "type": "histogram", "title": "Angle turned (log₁₀ °)", "field": "log10_theta_deg", "bins": 30}]}}
```

kage's validation placed 90 stars of random brightness on the sphere and imaged them through a camera with a focal length of 700 px and the principal point off centre. The sky turned about a pole 30° off the optical axis, and the $640\times360$ images carried Gaussian noise of $\sigma = 1.5$ grey levels. In real time the angle grew at the sidereal rate over 240 s, to 1.0°. At playback factors of 1, 3, 10, 30 and 100 the interval read contained the truth every time. Its relative width was 4–5 %, mostly the 2 % model tolerance on either side: $p = 1$ read $[0.973, 1.020]$ and $p = 100$ read $[97.9, 102.1]$. Over sixteen cameras (focal lengths 350 to 2800 px, pole 0° to 60° off axis) at $p = 20$, every interval contained the truth and every midpoint was within 2.0 % of it. The manuscript records a correction too: an earlier version compared the halves of a shot without the model tolerance and read one of these sixteen as inconsistent on a 1.2 % difference between halves. The tolerance now applies to that test as well.

### The sun and the moon carry their own ruler

A single disc gives no homography, but its diameter is a scale. The sun crosses the sky at $15''\,\mathrm{s}^{-1}\cos\delta$, with its declination $|\delta| \le 23.44°$, and is 31.5′ to 32.6′ across. The moon moves at the sidereal rate less its own orbital motion, $(15.041'' - 0.49''\ldots0.64'')\,\mathrm{s}^{-1}\cos\delta$, with $|\delta| \le 28.6°$, and is 29.3′ to 34.1′ across. In real time either disc therefore moves

$$\rho \in [0.00618,\ 0.00828]\ \text{diameters per second},$$

about one diameter every two minutes, whatever the lens.[^sky] The bounds are the slowest motion over the largest disc and the fastest motion over the smallest.

kage finds the disc as the region around the brightest pixel at or above half the step from the frame median to the peak. The region is kept if the step is at least 60 grey levels and its area is at least 0.8 of the circle through its farthest pixel. It must also be at least 6 px across, cover at most 5 % of the frame and stay clear of the border. The diameter is taken from the area at half maximum, with a 5 % edge tolerance for bloom and halo. A linear fit of the centroid against time gives the speed in pixels per second; divided by the diameter it gives the measured rate, and divided by $\rho$ the playback factor.

In the validation a disc 26 px across crossed a sky gradient at 0.0078 diameters per second times the playback factor. At every factor from 1 to 100 the interval contained the truth, and the intervals were about 40 % wide. One disc is compatible with any rate the sun or the moon shows over the year, and the edge tolerance adds 5 %. A disc therefore separates real time from a time-lapse, not $p = 1$ from $p = 1.2$. Two clocks in one shot, stars and a disc, must still agree, and disjoint intervals would contest the time-scale constraint.

```chart
{"caption": "The sky as a clock (published results). Left: the angle read from the star field against frame time, with the sidereal rate times the playback factor; click **real time (p = 1)** in the source bars to see 240 s reach 1°, or **time-lapse (p = 30)** to see 20 s reach 2.5°. Right: every playback-factor interval divided by the truth, so 1.0 is exact. Click **sun disc**: intervals about 40 % wide, all containing 1. Click **sixteen cameras, p = 20**: focal lengths from 350 to 2800 px and poles up to 60° off axis, all within 2 % of the truth without calibration.",
 "spec": {"version": "spectacular/v0", "data": {"url": "06-sky.csv"},
  "fields": {"frame_time_s": {"type": "quantitative", "title": "frame time (s)"}, "angle_deg": {"type": "quantitative", "title": "angle turned (°)"},
             "series": {"type": "nominal", "domain": ["angle read", "sidereal rate × p"]},
             "low_over_truth": {"type": "quantitative", "title": "playback factor ÷ truth"}, "high_over_truth": {"type": "quantitative", "title": "high"},
             "source": {"type": "nominal", "domain": ["real time (p = 1)", "time-lapse (p = 30)", "star field", "sun disc", "sixteen cameras, p = 20"]},
             "case": {"type": "nominal"}, "panel": {"type": "nominal"},
             "true_factor": {"type": "quantitative"}, "width_pct": {"type": "quantitative", "title": "interval width (% of truth)"},
             "focal": {"type": "nominal"}, "pole_off_axis": {"type": "nominal"}, "reading": {"type": "nominal"}},
  "layout": {"columns": 2},
  "views": [
   {"id": "a", "type": "scatter", "title": "Angle against frame time", "x": "frame_time_s", "y": "angle_deg", "color": "series", "pointSize": 2.4, "height": 340},
   {"id": "p", "type": "interval", "title": "Playback factor ÷ truth", "low": "low_over_truth", "high": "high_over_truth", "label": "source", "color": "source", "height": 340},
   {"id": "s", "type": "bars", "title": "Source", "field": "source"},
   {"id": "w", "type": "histogram", "title": "Interval width (% of truth)", "field": "width_pct", "bins": 24}]}}
```

### A setting disc gives a latitude

When the disc sets behind a level horizon, its visible part is a cap. A cap whose chord lies $h$ diameters below the top of the disc covers the fraction

$$f(h) = \frac{\phi - \sin\phi}{2\pi}, \qquad \phi = 2\arccos(1 - 2h),$$

of the disc, which kage inverts frame by frame.[^sky] A line fitted to $h(t)$ gives the sinking rate $v_\downarrow$ in diameters per second. The whole-disc track before contact gives the rate $v$ along the path, so $\sin\alpha' = v_\downarrow/v$ is the apparent angle between the path and the horizon. The angle is free of scale, of the frame clock and of camera roll, because the horizon itself defines the horizontal. Near the horizon, refraction slows the apparent sinking by a factor $k$, about 0.8 for a standard atmosphere. With $\tan\alpha' = k\tan\alpha$ and a declared band $k \in [0.75, 0.95]$, the true angle $\alpha$ is recovered as an interval.

At the horizon the altitude changes at $\Omega\cos\varphi\sin A$, with $A$ the azimuth, and the disc moves at $\Omega\cos\delta$. Setting occurs where $\cos A = -\sin\delta/\cos\varphi$, so

$$\sin\alpha = \frac{\sqrt{\cos^2\varphi - \sin^2\delta}}{\cos\delta}, \qquad \cos^2\varphi = \sin^2\alpha\,\cos^2\delta + \sin^2\delta.$$

At the equator on an equinox the sun sets vertically, $\alpha = 90°$; far north it slides along the horizon. The declination is unknown from the clip, but it is bounded. Over all $|\delta| \le \delta_{\max}$, the absolute latitude lies in

$$|\varphi| \in \Bigl[\arccos\sqrt{\sin^2\alpha_{\max}\cos^2\delta_{\max} + \sin^2\delta_{\max}},\ \ 90° - \alpha_{\min}\Bigr],$$

where $[\alpha_{\min}, \alpha_{\max}]$ is the interval of the true path angle. The manuscript's sentence for the result is that this latitude interval is an inference about where the recording was made, from the recording alone. It tests the one-light constraint together with shadow geometry. A horizon that is not level, clouds crossing the disc and unusual refraction are listed as other causes.

The validation set a disc behind a straight horizon at the angle the formula gives for latitudes from 0° to 60° at declinations 0° and 20°, with its sinking slowed by $k = 0.85$. Every latitude interval contained the truth (10 of 10). Widths are about 10° at the equator and up to 18° at 60°, set by the unknown declination and the refraction band.

```chart
{"caption": "Path angle of a setting disc against latitude, from kage's formula, for four declinations (left), and the ten latitude intervals of kage's validation (right, published). Click **δ = 28.6°** in the declination bars: the moon at its extreme cannot set at all above about 61°, where the curve ends. Click **reading (validation)** in the series bars to see the true path angles that were set up, and read the intervals: each contains its latitude, from 10° wide at the equator to 18° at 60°. At δ = 0° and 20° the curves differ by a few degrees, which is why the declination's bound widens every interval.",
 "spec": {"version": "spectacular/v0", "data": {"url": "06-setting.csv"},
  "fields": {"latitude_deg": {"type": "quantitative", "title": "latitude (°)"}, "path_angle_deg": {"type": "quantitative", "title": "path angle at setting (°)"},
             "latitude_low": {"type": "quantitative", "title": "latitude interval (°)"}, "latitude_high": {"type": "quantitative", "title": "high"},
             "declination": {"type": "nominal", "domain": ["δ = 0°", "δ = 10°", "δ = 20°", "δ = 28.6°"]},
             "series": {"type": "nominal", "domain": ["path angle (formula)", "reading (validation)"]},
             "case": {"type": "nominal"}},
  "layout": {"columns": 2},
  "views": [
   {"id": "c", "type": "scatter", "title": "Path angle against latitude", "x": "latitude_deg", "y": "path_angle_deg", "color": "declination", "pointSize": 2.2, "height": 330},
   {"id": "iv", "type": "interval", "title": "Latitude read", "low": "latitude_low", "high": "latitude_high", "label": "case", "color": "declination", "height": 330},
   {"id": "d", "type": "bars", "title": "Declination", "field": "declination"},
   {"id": "s", "type": "bars", "title": "Series", "field": "series"}]}}
```

The latitude matters beyond the constraint it tests. The specification describes a second mode, **Mode B**. When a recording carries no geotag, kage derives a claim from it and hands the claim to the geocoder with the basis `derived`. A grid nominal read from the flicker gives a set of areas; a latitude band from a setting disc narrows it. Two steps of Mode B are built: the grid nominal and the latitude band. A **circularity rule** governs the hand-over. A reading used to derive a claim cannot also confirm it; the geocoder sees which readings built the claim, because they are named in its provenance, and checks it only with the others.[^modes]

### Other clocks in a scene

The manuscript lists further processes with known rates as classes, not yet read. Deep-water gravity waves of period $T$ are $gT^2/2\pi$ long and travel at $gT/2\pi$, so the frame clock and $g$ fix a wavelength in metres. A small pendulum of length $L$ has period $2\pi\sqrt{L/g}$, and a falling body drops $\tfrac12 gt^2$; both need one known length. A quartz clock or a display in view keeps time to about $10^{-5}$, and timing its ticks to the frames tests the frame clock to about 0.1 % over a minute. Blood volume makes skin colour vary at the heart rate, 0.7 to 3 Hz, in phase across a face, a coherence that synthetic faces often lack.[^sky]

## Several recordings of one event

Recordings of one event by several cameras must share one timeline. kage aligns each pair twice, independently: once through the picture and once through the sound. The two channels are two instruments.[^align]

Both channels are reduced to onset series at 100 Hz. The picture series is the absolute change of the frame mean between consecutive frames within a shot (changes across cuts are not events of the scene), spread over one frame interval. The sound series is the positive change of the logarithm of the root-mean-square level in 10 ms windows. Both are standardised. For a pair $(i, j)$ the normalised cross-correlation

$$c(\ell) = \frac{\sum_t a_t\, b_{t+\ell}}{\sqrt{\sum a^2 \sum b^2}}$$

is computed for lags up to 30 s with an overlap of at least 3 s. It is normalised by the energy of each *whole* series, so that a short overlap with one chance coincidence cannot win. The offset $o_{ij} = s_j - s_i$, the start of $j$ after the start of $i$, is read at the peak. The peak must reach $c \ge 0.3$ and stand 1.5 times above the highest value outside its ±0.2 s lobe; otherwise the edge is discarded. Its interval is one series step plus half a frame of each recording for the picture, and one step for the sound.

The check that makes several recordings worth more than their pairs is **cycle consistency**. Offsets are differences of start times, the gradient of a potential $s$ on the graph of recordings, so around any cycle $C$

$$\sum_{(i,j)\in C} o_{ij} = \sum_{(i,j)\in C} (s_j - s_i) = 0,$$

whatever each camera's latency, clock or distance. kage builds a spanning tree of each channel's edges; every remaining edge closes a fundamental cycle, and there are $|E| - |V| + c$ of them for $c$ connected components. A cycle **closes** when the interval sum of its offsets contains zero. A cycle that does not close shows that no single timeline fits. The causes include a peak locked onto the wrong event, a recording that was edited or retimed, and a recording of another event. Two recordings form no cycle, so their offset cannot be checked. Three or more recordings whose offsets close corroborate the timeline on that channel; a cycle that does not close contests it.

The two channels also measure something together. Light arrives at once; sound arrives late by distance over the speed of sound $c_s$. On a pair aligned through both channels,

$$o^{\text{picture}}_{ij} - o^{\text{sound}}_{ij} = \frac{d_j - d_i}{c_s},$$

where $d$ is the distance from a camera to the sound source. With $c_s \in [325, 356]$ m/s, the range for dry air from −10 °C to 40 °C, each pair gives an interval for how much farther one camera stood from the source. The sprint book applies this to a starter's gun in [A clock in every camera](../sprint/14-a-clock-in-every-camera.html).

The validation built an event of 48 s that produced flashes with bangs at random times, 1.2 per second and at least 0.25 s apart. Three 24 s recordings were made of it at 25 fps, starting at random times within 10 s, at random distances up to 80 m from the source. The sound was delayed by distance over 343 m/s. In eight genuine sets:

- all 24 picture offsets were within their intervals, with a mean absolute error of 11 ms and a largest of 19 ms, against a half-width of one frame plus one step (50 ms);
- all 24 sound offsets were within their intervals, with a mean absolute error of 1.0 ms and a largest of 2.1 ms;
- every cycle closed on both channels, and both channels' timelines were corroborated;
- all 24 distance differences contained the true difference, with intervals about 45 m wide, dominated by the picture's frame quantisation.

In eight further sets, 2 s were cut from the middle of one recording. The correlation of a pair involving the cut recording then splits between two lags, 2 s apart. In 14 of 32 such edges the peak failed the correlation or prominence threshold, and the edge was discarded; the 16 edges between the two intact recordings were all kept. One set contested the picture timeline with a cycle sum of −2.04 s, the length of the cut. Two sets corroborated the sound timeline, and one closed on both channels, where every surviving peak locked onto the same side of the cut. The manuscript draws the conclusion without overstating it: removing a stretch from one recording leaves the timeline undetermined or contested in most sets, but closure alone cannot rule a cut out. It reports that one timeline fits the offsets read.

```chart
{"caption": "Three recordings of one event (published results). Click **offset error** in the panel bars: picture errors (up to 19 ms) and sound errors (up to 2.1 ms), all far inside their half-widths of 50 and 10 ms. Click **cycle sum**: the 16 intact cycles sit on zero; of the cycles that could still be formed in the cut sets, one picture cycle sums to −2.04 s, the length of the cut, and does not close. Click **distance difference**: 24 intervals about 45 m wide, all containing the true difference between two cameras' distances to the source.",
 "spec": {"version": "spectacular/v0", "data": {"url": "06-align.csv"},
  "fields": {"index": {"type": "quantitative", "title": "offset, cycle or pair"}, "error_ms": {"type": "quantitative", "title": "offset error (ms)"},
             "half_width_ms": {"type": "quantitative"}, "cycle_sum_s": {"type": "quantitative", "title": "cycle sum (s)"},
             "low_m": {"type": "quantitative", "title": "distance difference (m)"}, "high_m": {"type": "quantitative", "title": "high"}, "true_m": {"type": "quantitative"},
             "panel": {"type": "nominal", "domain": ["offset error", "cycle sum", "distance difference"]},
             "channel": {"type": "nominal", "domain": ["picture", "sound", "picture − sound"]},
             "set": {"type": "nominal"},
             "result": {"type": "nominal", "domain": ["inside its interval", "closes", "does not close", "contains the truth"]}},
  "layout": {"columns": 3},
  "views": [
   {"id": "o", "type": "scatter", "title": "Offset error", "x": "index", "y": "error_ms", "color": "channel", "pointSize": 4, "height": 300},
   {"id": "c", "type": "scatter", "title": "Cycle sum", "x": "index", "y": "cycle_sum_s", "color": "result", "pointSize": 5, "height": 300},
   {"id": "d", "type": "interval", "title": "Distance difference", "low": "low_m", "high": "high_m", "label": "result", "color": "result", "height": 300},
   {"id": "p", "type": "bars", "title": "Panel", "field": "panel"},
   {"id": "s", "type": "bars", "title": "Set", "field": "set"},
   {"id": "r", "type": "bars", "title": "Result", "field": "result"}]}}
```

## What the file says about itself

Container metadata (a device, an encoder, a creation time, a place) are statements by the file about itself, and kage keeps them apart from readings and never lets them change a finding.[^ground] A declaration, stated with the thresholds, says which keys state a capture device, an encoder, a time, a place, or a derivation, meaning any value that contains a declared marker such as a generator's name. The metadata are sorted into five classes.

| Class | The file states |
|---|---|
| none | nothing about its generation |
| encoding only | an encoder or a time, but neither a device nor a derivation |
| device | a capture device |
| software | generating software |
| device and software | both a capture device and generating software |

The class is always self-reported. A file can name a camera it never passed through, so *device* is a claim to check, not a finding. The class cannot be computed from the pixels either, since content a camera could have made can also be made without one. Platforms strip most metadata, so *none* and *encoding only* are common and say nothing against the video. Signed content credentials, the manifests defined by the Coalition for Content Provenance and Authenticity (C2PA), are statements of the same kind with a signature attached, and are not yet read.

Every report records its own provenance in the Provenance Ontology (PROV-O) of the World Wide Web Consortium. The activity derives the report, and its agent is the method at a stated version. The report lists what the activity used, the file by its SHA-256 digest and any audio reading, and it holds the digest of the thresholds. Two reports of one file made with different settings, or by different versions, are therefore distinguishable from the reports alone.

## A worked reading

The rules above combine in a way best seen on one hypothetical clip, assembled from the validation's own cases. A 20 s night clip at 30 fps from a fixed camera shows a star field above a lit street, with a soundtrack.

1. **Shots.** No cut is found; the clip is one shot, and every later reading carries `shot 0`.
2. **Noise.** The clip was encoded at a high rate. The halves agree in every bin: the noise reading is consistent, one instrument (image sensor, Immerkær method) on the one-camera constraint.
3. **Flicker.** At 30 fps a 50 Hz grid aliases to 10 Hz and a 60 Hz grid to 0 Hz. Power at 10 Hz stands far above twelve times the median: consistent, grid nominal 50 Hz. The finding states that a 60 Hz grid would not have been readable at this frame rate.
4. **Coupling.** The soundtrack's hum is read at 50 Hz: consistent. The grid constraint now has two instruments, microphone and image sensor, and stays **undetermined**, by design.
5. **Sky.** The star field's angle grows at a rate whose playback-factor interval contains 1, and the two halves agree: consistent. The time-scale constraint has one instrument.
6. **Statuses.** Nothing is contested. Nothing reaches three instruments. Every constraint is undetermined, and the report says exactly which readings stand behind each.

Change one thing: the soundtrack was recorded elsewhere, beside 60 Hz equipment. The coupling now reads inconsistent and the grid constraint is **contested**. The two readings are named as the smallest set that cannot hold together, with the listed causes (sound laid over the picture, lighting on a separate supply, a battery recorder) attached. Change another: the clip was sped up by 10 % halfway through. The first and second halves of the star-field samples give disjoint rates, and the time-scale constraint is contested within the shot. In neither case does kage say the video is fake. It says which parts of it disagree about the physics, and what else could make them disagree.

## Using kage

kage is a Rust engine and command line, a typed Python client, and TypeScript report types with a browser viewer, all following one report schema written in LinkML. Decoding uses ffmpeg.[^use]

| Command | What it does |
|---|---|
| `kage inspect clip.mp4` | text report of every reading, by shot |
| `kage inspect --json a.mp4 b.mov` | a JSON array of reports |
| `kage inspect --audio hum.json clip.mp4` | couples the picture with an audio hum reading |
| `kage align a.mp4 b.mp4 c.mp4` | one timeline for several recordings, per channel |
| `kage trace clip.mp4` | the intermediate series (scores, spectra, angles) as JSON |
| `kage classes` | the tree of signature classes |
| `kage config > kage.json` | every threshold, to edit and pass back with `--config` |

`align` needs two files, and three to check itself. Exit code 2 means too few files, an invalid configuration or a file that cannot be decoded. An absent or inconsistent reading, a contested constraint and a cycle that does not close are results, and exit with 0. The explainer prints an abridged report of a synthetic composite in which the halves carry different noise in 21 of 21 bins. Denoising and compositing from different cameras are among its listed causes. It also prints a report of a synthetic star clip whose rotation rate of [0.125, 0.126]° per second gives a playback factor of [29.365, 30.669]. The Python client exposes the same report: a finding per class and shot, the status of each constraint, and the metadata class.

Every threshold is a setting in the configuration, and the manuscript's appendix lists them.[^defaults]

| Reader | Setting | Value |
|---|---|---|
| shots | least change score; ratio to local median; window; flash length; shortest shot | 0.3; 3; 15 frames; 3 frames; 0.4 s |
| noise | block; bin width; quantile; rank coverage; ratio between halves | $8\times8$; 10 levels; 0.1; $z = 3$; 1.25 |
| flicker | window; signal-to-noise threshold; guard | 8 s; 12; 2 bins |
| sky | frames read; star height; least stars; match radius; RANSAC threshold | 240; $6\sigma$; 8; 3 px; 1 px |
| sky | model tolerance (stars); disc edge tolerance; still factor; still camera | 2 %; 5 %; 0.05; 4 px |
| sky | refraction band; largest declination | [0.75, 0.95]; 28.6° |
| align | onset rate; lag; overlap; correlation; prominence; lobe | 100 Hz; 30 s; 3 s; 0.3; 1.5; 0.2 s |
| align | speed of sound | [325, 356] m/s |
| constraints | independent instruments to corroborate | 3 |

## Adaptive adversaries, and the limits

The manuscript's discussion turns the classifier argument round. A generator, or a post-processing step, is optimised against an observer: people, and the detectors trained to emulate them, deciding that a clip was recorded. It is fitted only at the resolution of that observer. On properties the observer does not resolve, the output is unconstrained. A consistent reading of a property the generator was trained to reproduce therefore says little; a consistent reading of a property it was not trained on says more. The manuscript's examples are noise per intensity bin on both halves of the frame and the flicker alias at the clip's own frame rate. They also include the sidereal rate in a star field, and the closure of offsets around three recordings.[^limits]

Checks made one at a time fail in two ways. A fabrication can satisfy each check separately but not their joint constraint, or a reading can carry the right value for the wrong reason. Both are exposed when readings from different channels must agree: hum against flicker, picture onsets against sound onsets, three recordings around a cycle, a star field against a disc. For that reason kage weights constraints, couplings and cycles above single findings. And because a difference read at one resolution and passed to a coarser instrument can vanish, every interval, threshold and digest is carried forward unchanged.

```pull
Consistent everywhere means only that no inconsistency was found at these thresholds.
```

The limits are stated in the manuscript as a list, and they are real.

- **Readings test consistency; they do not prove authenticity.** A consistent report is the absence of a found difference.
- **Compression removes sensor noise.** At x264 CRF 26 and above the noise reading is absent on the test material. On most web video the sensor and processing traces say nothing, and the scene-based and audio-coupled readings carry the case.
- **Frame means cannot show the grid a frame rate was chosen for.** 25 fps footage cannot show a 50 Hz grid, and 30 fps footage cannot show a 60 Hz grid, without the rolling shutter.
- **The sky readings need a fixed camera, a pinhole-like lens and, for latitude, a level horizon.** A moving camera is detected and declines the reading; distortion, refraction and a sloping horizon are declared tolerances or listed causes, not modelled.
- **A single recording cannot corroborate its grid.** Two transducers are the ceiling with the present readers.
- **The validation is synthetic.** Every number on this page comes from generated clips with fixed seeds. Calibration of the decision thresholds on camera footage remains to be done.

## Current state

**Built.** The report contract in Rust, Python and TypeScript with its LinkML schema, and the thresholds and their digest. Shot detection and per-shot comparison, and the sensor-noise reader with the halves test. Mains flicker through frame-rate aliasing and its coupling with an audio hum reading. Constraint statuses, the metadata classes and PROV-O provenance. `kage align` with cycle consistency and distance differences. Earth's rotation as a clock (star field, sun and moon disc rate, setting angle and latitude), with `kage trace`. These components are build steps P1, P2 and P2.5 of the specification, landed in three commits on 6 and 7 December 2026. The manuscript followed, and then a pass that replaced in-house terms with established ones.[^order]

**Partial.** Mode B derives two of its intended cues (the grid nominal and the latitude band). The validation is synthetic throughout, and the thresholds are not yet calibrated on camera footage. The report's own vocabulary has not followed the manuscript's renaming.

**Proposed.** In the specification's order: a rolling-shutter reader, then flicker read from row bands, for the grid a frame rate hides (P3). Fixed-pattern noise and lens geometry as further instruments for the one-camera constraint (P4). Rigid geometry from tracked points, by epipolar consistency per shot (P5). Shadow geometry, hum matched against grid records, and the rest of Mode B (P6). The other scene clocks (water waves, pendulums, clock faces, skin pulse; P6.5). A propagated impulse within one recording, and C2PA manifests read into the metadata (P7). Ballistic flight, stance contact and gait mechanics from pose (P8), the three classes that come from the sprinting programme kage grew out of.

kage's own repository is not public. It is developed alongside helicopter, the author's public computer-vision work at [github.com/fullscreen-triangle/helicopter](https://github.com/fullscreen-triangle/helicopter). The sibling pages on [geocoding recordings](05-geocoding-recordings.html) and [road placement](07-road-placement.html) show the same habit of reading intervals and refusing to publish without independent agreement, applied to a recording's place and time and to a vehicle's road.

The system is given, for now, to selected people who will use it and say where it breaks. The author can be contacted through the portfolio.

[^intro]: kage manuscript `docs/manuscript/kage.tex`, section "Introduction"; the explainer "kage, explained" (December 2026), opening section.
[^principles]: Manuscript, section "Principles": subsections "Readings as intervals at stated thresholds", "Physical constraints with free parameters" and "Independent instruments".
[^modes]: kage `docs/specification.md`, sections "Two modes" (Mode A, Mode B, the circularity rule) and the commitments table.
[^status]: Manuscript, section "Constraint statuses"; the explainer, section "The single-recording ceiling".
[^shots]: Manuscript, section "Shot boundary detection", and section "Validation", paragraph "Shots"; `validation/results` (shots); the explainer, section on shots.
[^noise]: Manuscript, section "Sensor noise", and section "Validation", paragraphs "Noise level", "Compression" and "Halves"; the explainer, section "Sensor noise".
[^flicker]: Manuscript, section "Mains flicker", Table "Alias of mains flicker in the frame means", and section "Validation", paragraph "Flicker". The book's re-computation of the spectrum is in `scripts/06-kage.py`.
[^coupling]: Manuscript, section "Coupling with the audio". The audio side is read by a sibling reader of the audio chain; see the sprint book, chapter 19.
[^sky]: Manuscript, section "Earth's rotation as a clock": Proposition "homography", Lemma "angle" and its corollary. Its subsections "The sun and the moon: rate in their own diameters", "A setting disc: path angle and latitude" and "Other clocks in the scene". Section "Validation", paragraphs "Star fields", "Discs" and "Setting". The explainer, section on Earth's rotation, including its live homography demonstration. The book's re-computation of the homography experiment is in `scripts/06-kage.py`.
[^align]: Manuscript, section "Several recordings of one event", paragraphs "Onset series", "Offsets", "Cycle consistency" and "Distance to the sound"; section "Validation", paragraph "Alignment"; the explainer, section "Several cameras".
[^ground]: Manuscript, section "Self-reported metadata and provenance"; the explainer, section on metadata, which uses the earlier class names.
[^use]: kage `README.md`; the explainer, section "Using kage".
[^defaults]: Manuscript, appendix "Thresholds and windows".
[^limits]: Manuscript, section "Adaptive adversaries and limits"; the explainer, section "Consistent is not authentic".
[^order]: kage `docs/specification.md`, section "Build order"; commits `3e86f48` (6 December 2026), `33500f7` and `cce64fe` (7 December), `d2243e8` (terms).

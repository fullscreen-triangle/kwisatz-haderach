+++
title = "Hum in the sound"
dek = "A microphone near mains equipment hears the grid. Reading its wander to a few millihertz from a 4-second frame, and sliding the result along a frequency log to find the second it was recorded, is a lesson in how much a short clip can say."
part = "utc"
repos = ["geodcat-ap-plus-consumer", "tsuchi"]
+++

With the pictures blind to the grid, the grid's clock in race footage could only be in the sound. Chapter 15 established that the clock exists: a frequency that wanders by tens of millihertz, the same across a continent, unpredictable in advance and recorded as it happens. This chapter follows the method the programme built to read it from audio and to match it against a record. The method lives in two places that share their source files: the audio reader **tsuchi**, and its copy inside the geocoder, gdc-imprints, which feeds the geocoder's matching.[^twins] Its parts are each simple. Their combination answers a precise question, and the most interesting answer it gives is about the length of a clip.

## Where hum comes from

Mains electricity reaches a microphone by more routes than one. A transformer's core changes its dimensions slightly with every half-cycle of magnetisation (magnetostriction) and hums acoustically at twice the mains frequency. Fluorescent and discharge lamps on magnetic ballasts buzz. Cables run past microphone leads and induce a voltage at the mains frequency itself. Equipment grounded at two points forms a loop that picks up the field of every power line nearby. The result is a family of tones at the mains frequency and its harmonics: 50, 100, 150, 200 Hz, in whatever proportions the particular room and wiring produce.

All of them move together. If the grid runs at $50 + \delta$ Hz, its $k$-th harmonic runs at $k(50 + \delta) = 50k + k\delta$. The deviation of each harmonic is $k$ times the fundamental's, so a higher harmonic shows the same wander magnified. The geocoder's signature describes it the same way. It names hum at the grid frequency and its harmonics, whose frequency wanders by millihertz as load and generation shift; every harmonic wanders together, by $k$ times the fundamental's wander.[^sig]

This shared wander has a practical consequence. Recording chains routinely remove the lowest frequencies, because wind, handling and rumble live there; a high-pass filter at 80 or 100 Hz takes the fundamental out first. The geocoder's precondition for its hum signature is accordingly not "the hum must be present" but "audio not filtered below the third harmonic".[^pre] A track can be read at 100, 150 or 200 Hz and referred back to the fundamental by dividing by $k$.

### A quiet tone in a loud stadium

A stadium during a sprint final is one of the loudest places a microphone can be. Seventy thousand people roar across the whole audible band, and the hum of a transformer or a ballast is, by comparison, a whisper. It is fair to ask how such a whisper could be read at all. The answer is that a tone and a roar are spread very differently over frequency, and a reader that looks in a narrow band sees only the part of the roar that falls in it.

The book's own arithmetic shows the size of the effect. A frame 4 s long, weighted by a Hann window, resolves frequency into bands about 0.375 Hz wide (one and a half times the reciprocal of its length). Audio sampled at 48 kHz spreads its noise over 24 kHz. If the crowd's noise were spread evenly, the fraction of it falling into the one band that holds the hum would be about 0.375 in 24 000. The tone would then gain about 48 dB over the roar. A hum 40 dB below the crowd in total power would still stand 8 dB clear in its own band. Real crowd noise is not spread evenly: it is concentrated in the few hundred hertz where voices are loudest, which is exactly where the hum's harmonics lie. The real gain is therefore smaller, and it differs from harmonic to harmonic. That is one reason the reader searches each harmonic, from the first to the fourth, separately.

Two further features of a broadcast soundtrack bear on the question, and both are the book's explanation rather than anything the programme measured on the Berlin audio.

The first is **mixing**. A broadcast mix combines many microphones: on the track, in the stands, at the commentary position. Each may carry its own hum, at its own level and phase. Because every one of them is driven by the same grid, all of their hum tones share one frequency, and the mix holds a single line whose frequency is still the grid's, whatever its amplitude. Mixing can weaken the line when two pickups cancel in phase, but it cannot split it into two frequencies.

The second is **perceptual coding**. Broadcast and archive audio is compressed by codecs that discard what a listener would not hear. A faint steady tone under a loud broadband sound is a textbook case of a masked component, and a codec is entitled to quantise it coarsely or drop it. Whether a particular copy has kept its hum therefore depends on its whole history of encoding, not only on what the microphones heard. The reader has no way to know that history in advance; it can only test whether a grid-like line is present, which is the subject of the section after next.

## Reading one harmonic

The reader treats each harmonic $k f_0$, for $f_0 \in \{50, 60\}$ Hz and $k$ from 1 to 4, as a separate search.[^hum] The steps are worth following one by one, because each makes a choice that later matters.

**Heterodyne to baseband.** The audio, sampled at $f_s$ (48 kHz for broadcast sound), is multiplied by $e^{-i 2\pi k f_0 n / f_s}$. This shifts the harmonic to zero frequency: a hum at $kf_0 + d$ becomes a slowly rotating complex number at frequency $d$, a few hundredths of a hertz. The product is then averaged over blocks of $M = f_s/20$ samples, which decimates it to about 20 samples per second. A block average is a boxcar filter, and a boxcar's frequency response has nulls at every multiple of its inverse length, here every multiple of 20 Hz. Those multiples are exactly the frequencies that would otherwise fold into the searched band when the series is thinned to 20 Hz. The neighbouring harmonics, 50 Hz away, land in or near nulls too. The block average is a filter and a decimator in one step.

**Frames.** The 20 Hz baseband series is cut into frames 4 s long (80 samples), Hann-windowed, at a hop of 1 s.

**Zoom spectrum.** In each frame, the power is evaluated not by a fast Fourier transform but by a direct sum on a fine grid of frequencies. The grid has steps of 0.005 Hz within $\pm 0.3k$ Hz of the harmonic, so ±0.6 Hz at 100 Hz. A 4 s frame cannot *resolve* two tones closer than about 0.25 Hz (its Rayleigh limit), but it can *locate* a single strong tone far more finely than that, and the fine grid is how.

**Peak refinement.** The power at the highest grid point and its two neighbours is fitted with a parabola in its logarithm. With $P_{-}, P_0, P_{+}$ the three powers and $d_p$ the grid point of the peak, the refined offset is

$$\hat d = d_p + \frac12\,\frac{\ln P_{-} - \ln P_{+}}{\ln P_{-} - 2\ln P_0 + \ln P_{+}}\,\Delta_\text{grid},$$

and the frequency referred to the fundamental is $\hat f = (k f_0 + \hat d)/k$. The parabola in log power is exact for a Gaussian-shaped peak and very nearly so for the main lobe of a Hann window, which is why the logarithm is taken.

```chart
{"caption": "One synthetic 4 s frame at the second harmonic (100 Hz) of a grid running 18.7 mHz high, so the hum sits at +37.4 mHz from 100 Hz. Power on the 0.005 Hz zoom grid, relative to the frame's median, at three signal-to-noise ratios per 20 Hz baseband sample. The main lobe is 0.25 Hz wide whatever the noise; the parabola through the peak and its two neighbours (highlighted) locates it to 37.5 mHz at +15 dB, 40.8 at +5 dB and 32.7 at −5 dB. Click a **frame** in the bars to see one alone; click **peak and neighbours** to see the three points the estimate uses.",
 "spec": {"version": "spectacular/v0", "data": {"url": "17-zoom.csv"},
  "fields": {"offset_hz": {"type": "quantitative", "title": "offset from 100 Hz (Hz)"}, "power_db": {"type": "quantitative", "title": "power over median (dB)"},
             "frame": {"type": "nominal", "title": "signal-to-noise", "domain": ["-5 dB per sample", "+5 dB per sample", "+15 dB per sample"]},
             "role": {"type": "nominal"}},
  "layout": {"columns": 2},
  "views": [
   {"id": "spec", "type": "scatter", "title": "Zoom spectrum of one frame", "x": "offset_hz", "y": "power_db", "color": "frame", "pointSize": 2.5, "height": 340, "span": 2},
   {"id": "f", "type": "bars", "title": "Frame", "field": "frame"},
   {"id": "r", "type": "bars", "title": "Grid points", "field": "role"}]}}
```

### How precise a frame can be

The reader assigns every frame's frequency a half-width of 3 mHz.[^hum] That figure is a declaration, a stated threshold, and the physics behind it can be checked. The precision of a frequency estimate from a single tone in white noise is bounded from below by the Cramér–Rao bound. For $N$ samples at rate $f_b$ with signal-to-noise ratio $\rho$ per sample, the standard deviation of any unbiased estimate is at least

$$\sigma_f \ge \frac{f_b}{2\pi}\sqrt{\frac{6}{\rho\, N (N^2 - 1)}}.$$

With $N = 80$ and $f_b = 20$ Hz, that is about 11 mHz at $\rho = 1$ (0 dB), falling as $1/\sqrt\rho$. A Hann window costs a little against the bound. The book's Monte Carlo below uses 50 synthetic frames at every signal-to-noise ratio from −25 to +30 dB. It puts the root-mean-square error of the parabola at 16 mHz at 0 dB, 5.4 mHz at +10 dB, 3.1 mHz at +15 dB and 1.1 mHz at +25 dB. A half-width of 3 mHz therefore corresponds to a hum that stands about 15 dB above the noise in each baseband sample.

That is less demanding than it sounds, because the baseband is narrow. At 48 kHz the block average sums 2400 audio samples into each baseband sample. Averaging $M$ samples of white noise reduces its power by $M$ relative to a coherent tone: $10\log_{10} 2400 \approx 34$ dB. A hum that stands 15 dB above the noise *in a 20 Hz band* may be 19 dB *below* the noise when the whole audio band is counted. Hum that is inaudible to a listener can be read to a few millihertz.

**Frame acceptance.** Not every frame is read. A frame counts only when its peak stands at least 10 dB above the median power more than 0.5 Hz away. It *also* needs to stand at least 6 dB above the strongest other component more than 0.5 Hz away.[^hum] The second test is subtle and deliberate. Consider a sample that has been looped: a stretch of room tone repeated to fill a gap, or a sound effect repeated under a scene. Such a sample has a line spectrum, with lines at every multiple of its repetition rate. Near any target frequency there will be a line, and the first test alone would read it as hum. A loop's lines come in families of similar strength; a real hum stands alone. The second test asks for the isolation that only a real hum has.

```chart
{"caption": "How well a single 4 s frame locates a tone, against the signal-to-noise ratio per 20 Hz baseband sample: 50 synthetic frames at every ratio from −25 to +30 dB, each with a random true offset within ±0.2 Hz. Click **not read** in the bars: the frames the 10 dB / 6 dB acceptance tests reject are almost all below 0 dB, where errors run to hundreds of millihertz. Brush **absolute error** below 3 mHz, the reader's declared half-width: such frames become the majority from about +12 dB and nearly all of them from +20 dB. Synthetic; the errors follow the Cramér–Rao slope of $1/\\sqrt{\\rho}$.",
 "spec": {"version": "spectacular/v0", "data": {"url": "17-precision.csv"},
  "fields": {"snr_db": {"type": "quantitative", "title": "signal-to-noise per baseband sample (dB)"}, "error_mhz": {"type": "quantitative", "title": "error (mHz)"},
             "abs_error_mhz": {"type": "quantitative", "title": "absolute error (mHz, capped at 400)"},
             "frame": {"type": "nominal", "domain": ["read", "not read"]}, "peak_over_median_db": {"type": "quantitative", "title": "peak over median (dB)"}},
  "layout": {"columns": 2},
  "views": [
   {"id": "err", "type": "scatter", "title": "Error against signal-to-noise", "x": "snr_db", "y": "abs_error_mhz", "color": "frame", "pointSize": 2.5, "height": 320, "span": 2},
   {"id": "abs", "type": "histogram", "title": "Absolute error", "field": "abs_error_mhz", "bins": 80},
   {"id": "pk", "type": "histogram", "title": "Peak over median", "field": "peak_over_median_db", "bins": 50},
   {"id": "rd", "type": "bars", "title": "Frame", "field": "frame"}]}}
```

## Is it a grid?

A sequence of read frames is not yet a grid. Many things hum: a fridge compressor, a fan, a projector, a generator truck behind the stands running on its own diesel, an electronic tone in the programme itself. The reader asks two questions before it calls a track a grid's.

First it assembles **tracks**. A harmonic forms a track when at least half of all frames are read, and at least 60 % of time-adjacent read pairs differ by no more than 20 mHz.[^hum] A grid's frequency moves about a millihertz per second (Chapter 15); a reading that jumps by tens of millihertz from one second to the next is noise.

Then it tests the track's behaviour against what a grid does.

**Wander.** A track of 30 s or more whose frequency spans less than 1 mHz is called incoherent: in the README's words, a grid rarely holds that still. A steady electronic oscillator holds its frequency to parts per million and produces exactly this flat track. Chapter 15's model puts the rms change of a real grid over 30 s at about 9 mHz; a span below 1 mHz over that time is far in the tail.

**Harmonic agreement.** When two harmonics both form tracks, and their tracks (referred to the fundamental) differ by more than 10 mHz root-mean-square, the noisier track is regressed on the steadier. If both are the same grid, the slope is about 1 however noisy the weaker one is; motion in opposite directions gives −1; unrelated motion gives about 0. A slope below 0.5 makes the reading incoherent. When the steadier track varies by less than 5 mHz, there is too little motion to compare, and agreement is not tested.

The direction of that regression is a small piece of statistics that matters. Regressing $y$ on $x$ estimates $\operatorname{cov}(x, y)/\operatorname{var}(x)$. If $x = \delta + n_x$ and $y = \delta + n_y$ with independent noises, the slope is $\operatorname{var}\delta/(\operatorname{var}\delta + \operatorname{var} n_x)$. Noise on the *regressor* biases the slope towards zero; noise on the response only scatters it. Putting the steadier track on the horizontal axis keeps the slope near 1 even when the other harmonic is very noisy, which is the property the README states.

```chart
{"caption": "Five synthetic hum tracks over 300 s, each referred to the fundamental, plotted against the steadiest (the second harmonic). Noise at the harmonic itself: 15 mHz on the fundamental (filtered, weak), 3 on the second, 5 on the third, 12 on the fourth; and an unrelated tone near 150 Hz with a wander of its own. Click **grid hum** in the source bars: every harmonic lies along the diagonal, slopes 0.83, 0.99 and 0.99 against the steadier track. Click **unrelated tone**: a shapeless cloud, slope 0.03, which the agreement test calls incoherent. Brush a stretch of time to see that the harmonics move together within it.",
 "spec": {"version": "spectacular/v0", "data": {"url": "17-harmonics.csv"},
  "fields": {"steadier_mhz": {"type": "quantitative", "title": "steadier track (2nd harmonic / 2), mHz"}, "reading_mhz": {"type": "quantitative", "title": "track / k, mHz"},
             "t_s": {"type": "quantitative", "title": "time (s)"}, "track": {"type": "nominal"}, "source": {"type": "nominal"}},
  "layout": {"columns": 2},
  "views": [
   {"id": "agree", "type": "scatter", "title": "Each track against the steadier", "x": "steadier_mhz", "y": "reading_mhz", "color": "track", "pointSize": 2.2, "height": 340},
   {"id": "time", "type": "scatter", "title": "Tracks over time", "x": "t_s", "y": "reading_mhz", "color": "track", "pointSize": 1.6, "height": 340},
   {"id": "src", "type": "bars", "title": "Source", "field": "source"},
   {"id": "trk", "type": "bars", "title": "Track", "field": "track"}]}}
```

The outcomes are named. A recording with no audio channel is `channel_absent`. Hum at the other nominal frequency (a 60 Hz hum in a recording claimed for Berlin) is `excluded`: the recording was not made on that grid. Hum that does not behave as a grid's is `precondition_unmet`. No track at all is `no_signal`. Each outcome says why there is no value, and none of them is an error.[^out]

## Sliding the track along the record

Once a track has passed as a grid's, the geocoder slides it along the record.[^match] The record (a log of `time, frequency_hz`) is first averaged over each analysis frame with a Hann weight, so that it represents exactly what the frame estimator would have seen. Samples further apart than 2 s are a gap, and nothing is interpolated across one. The candidate lag $\tau$ is the Coordinated Universal Time (UTC) instant of the first audio sample. For every candidate on a 0.5 s grid over the claimed window widened by an hour on each side, the residuals are

$$r_i(\tau) = f_i - \bar f_\text{ref}(\tau + t_i), \qquad b = \operatorname{median}_i\, r_i.$$

The median $b$ absorbs a constant offset, such as the 5 mHz a sample clock 100 ppm fast produces (Chapter 15). A lag **fits** when three tests all pass; the first bounds the root-mean-square (RMS) of the residuals about $b$:

$$\operatorname{RMS}(r_i - b) \le \hat\sigma\,\sqrt{1 + a\sqrt{2/m}} + h,$$

$$\#\bigl\{\,|r_i - b| \le c\,\hat\sigma + h\,\bigr\} \ge q\,n,$$

$$|b| \le f_0\,\kappa + 1.25\,a\,\hat\sigma/\sqrt m + h.$$

```aside What the three tests are
$n$ is the number of frames, $m$ the number of *independent* frames (track length over frame length), $\hat\sigma$ the track's own frame noise from the structure-function estimator of Chapter 15, and $h$ the record's declared half-width (1 mHz by default). Defaults: $a = c = 3$, $q = 0.9$, $\kappa = 100$ ppm.

- **The first** is a $\chi^2$ test. Under a correct lag, $\sum (r_i - b)^2/\hat\sigma^2$ over $m$ independent frames has mean $m$ and standard deviation $\sqrt{2m}$, so the mean square is $\hat\sigma^2(1 \pm \sqrt{2/m})$; the bound allows $a$ standard deviations of that.
- **The second** counts frames: at least 90 % of them must lie within $c\hat\sigma$ of the median. It rejects a lag that fits on average because a few large residuals and many small ones balance.
- **The third** tests the level: the median offset must be explainable by a clock error of $\kappa$ plus the noise of a median of $m$ values. This is what uses the *absolute* frequency of the grid, not only its shape. A lag where the record sits 15 mHz away from the track fails here however well the shapes agree.

**The band.** Among fitting lags, those whose mean square exceeds the best one's by at most $(e\hat\sigma)^2/m$ with $e = 3$ form the band: a $\Delta\chi^2$ of $e^2$. The band is their hull, widened by half a lag step and by 0.1 s for the audio's start relative to the first frame. Separate runs of fitting lags are counted and reported.
```

The figure below runs this procedure, re-implemented for the book from the stated rules, on synthetic tracks of 42, 120 and 300 s. The tracks are cut from Chapter 15's model grid and given 3 mHz of frame noise, three seeds each. The true lag is zero.

```chart
{"caption": "Sliding a synthetic hum track along a synthetic grid record, ±1 hour. The curve is the rms residual after removing the median at every lag (every 0.5 s within 2 minutes of the truth, every 4 s beyond). Click **300 s clip** in the bars and then **in band**: a single narrow band at zero. Click **42 s clip**: two of the three seeds fit almost everywhere, in 14 and 86 separate runs; the third finds the truth. Brush the residual axis below 4 mHz to see how many lags of each clip come that close. The book's re-computation of the stated rules, not the programme's code.",
 "spec": {"version": "spectacular/v0", "data": {"url": "17-match.csv"},
  "fields": {"lag_s": {"type": "quantitative", "title": "lag (s)"}, "rms_mhz": {"type": "quantitative", "title": "rms residual (mHz)"},
             "level_mhz": {"type": "quantitative", "title": "median offset b (mHz)"},
             "clip": {"type": "nominal", "domain": ["42 s clip", "120 s clip", "300 s clip"]}, "seed": {"type": "nominal"},
             "fit": {"type": "nominal", "domain": ["fits", "does not fit"]}, "band": {"type": "nominal", "domain": ["in band", "outside"]}},
  "layout": {"columns": 2},
  "views": [
   {"id": "curve", "type": "scatter", "title": "Residual against lag", "x": "lag_s", "y": "rms_mhz", "color": "clip", "pointSize": 1.4, "height": 340, "span": 2},
   {"id": "lvl", "type": "scatter", "title": "Median offset against lag", "x": "lag_s", "y": "level_mhz", "color": "fit", "pointSize": 1.4, "height": 260, "span": 2},
   {"id": "clip", "type": "bars", "title": "Clip", "field": "clip"},
   {"id": "seed", "type": "bars", "title": "Seed", "field": "seed"},
   {"id": "fit", "type": "bars", "title": "Fit", "field": "fit"},
   {"id": "band", "type": "bars", "title": "Band", "field": "band"}]}}
```

The lower panel shows the level test at work. Over most of the hour, the median offset $b$ between track and record is tens of millihertz, because the grid at that moment sat at a different level from the grid during the clip. Those lags fail the third test whatever their shape. The lags that survive are those where the grid happened to be at about the same level as during the clip, and among those, the first two tests look for the right shape.

## How long a clip must be

The geocoder's README contains a warning that reads like a footnote and turns out to be central. A track that varies less than its tolerance fits every flat stretch of the record, and its band is wide accordingly.[^warn] The physics of Chapter 15 says how much a track varies. Over $L$ seconds the grid moves by about $\sqrt{2\sigma^2 L/\tau}$ for $L$ much shorter than the 300 s memory. A short excerpt is, to a good approximation, a straight line with a random slope plus a little curvature. The record is full of straight lines of every slope. Any stretch of the hour where the grid was at a similar level and moving at a similar rate is a candidate.

A rough count makes it quantitative. At a wrong lag far from the truth, the track and the record excerpt are independent pieces of the walk. Their difference, after the median is removed, has a mean square about twice the variance of one excerpt about its own mean. For a random walk over a window of length $L$, that variance is $\sigma^2 L/(3\tau)$. The band's tolerance on the mean square is $(3\hat\sigma)^2/m$ with $m = L/4$. The ratio of a typical wrong lag's excess to the tolerance is therefore

$$\frac{2\sigma^2 L/(3\tau)}{36\,\hat\sigma^2/L} = \frac{\sigma^2 L^2}{54\,\tau\,\hat\sigma^2},$$

which for $\sigma = 20$ mHz, $\tau = 300$ s and $\hat\sigma = 3$ mHz equals $L^2/365$. A *typical* wrong lag is rejected once the clip is longer than about 19 s. But the search does not face a typical wrong lag. It faces thousands of them, and must beat the luckiest. The excess of a random excerpt varies widely, because a short excerpt has few degrees of freedom (in effect, one slope). The chance that some lag in a two-hour span has nearly the right level and slope stays high until the ratio is large. The quadratic growth in $L$ is what eventually wins: at 42 s the ratio is about 5, at 120 s about 40, at 300 s about 250.

```chart
{"caption": "The band each clip length gives, for six seeds each: one interval per run, from the first to the last fitting lag within the $\\Delta\\chi^2$ band (truth at 0). Click **30 s** or **42 s** in the bars: bands that cover most of the two hours, in up to 65 separate runs, and one narrow band that misses the truth. Click **120 s** and longer: every seed gives one band of 1–5 s around zero. The right panel counts separate runs of fitting lags: one run means the record does not repeat the track's shape. Synthetic grid, synthetic tracks; the book's re-computation.",
 "spec": {"version": "spectacular/v0", "data": {"url": "17-bands.csv"},
  "fields": {"band_low_s": {"type": "quantitative", "title": "band, low (s)"}, "band_high_s": {"type": "quantitative", "title": "band, high (s)"},
             "clip": {"type": "nominal", "title": "clip length", "domain": ["30 s", "42 s", "60 s", "90 s", "120 s", "180 s", "300 s", "600 s"]},
             "clip_s": {"type": "quantitative", "title": "clip length (s)"}, "runs": {"type": "quantitative", "title": "separate runs of fitting lags"},
             "truth": {"type": "nominal"}, "band_width_s": {"type": "quantitative", "title": "band width (s)"}},
  "layout": {"columns": 2},
  "views": [
   {"id": "bands", "type": "interval", "title": "Bands, by clip length", "low": "band_low_s", "high": "band_high_s", "label": "clip", "color": "truth", "height": 420},
   {"id": "runs", "type": "scatter", "title": "Runs against clip length", "x": "clip_s", "y": "runs", "color": "truth", "pointSize": 6, "height": 420},
   {"id": "clip", "type": "bars", "title": "Clip length", "field": "clip"},
   {"id": "truth", "type": "bars", "title": "Does the band contain the truth?", "field": "truth"}]}}
```

The re-computation gives a clear picture. At 30 s no seed produced a usable band. At 42 s, five of six seeds produced bands spanning most of the searched two hours, in between 8 and 59 separate runs. The sixth produced something worse than a wide band: a single narrow band, 1.2 s wide, lying 1.4 s from the true instant. Inspecting that case shows why. The frame-noise estimate from a 39-frame track came out at its floor, half the true 3 mHz, so the per-frame count test became too strict. The true lag failed it, while two neighbouring lags, where the noise happened to line up better, passed. At 60 s, one seed in six gave a single band. At 90 s, five in six. From 120 s on, every seed gave a single band containing the truth. The band was 3 to 5 s wide at 120 s, 1 to 3 s at 300 s and 1 to 2 s at 600 s. The geocoder's own test, on a 300 s synthetic hum against its first-order autoregressive (AR) record, written AR(1), gives a band narrower than 4 s that contains the true instant.[^test]

```pull
A clip shorter than a minute sees the grid move by about as much as the hum reader's own noise. Its shape is not a fingerprint; it is a line, and the record is full of lines.
```

The lesson for the race is direct. The Berlin submission describes a hypothetical broadcast clip of **42 s**.[^bolt] On the evidence of this re-computation, a 42 s hum track would usually produce a band too wide to time anything, and occasionally a narrow band that could be wrong. The re-computed bands are the book's illustrations, run on a model grid that is smoother than a real one, not repository results. Real grids carry sharper features (control steps, the turn of the hour when schedules change), which help short clips. But the direction is plain: what timing the race by its hum needs is minutes of continuous, unedited sound from one feed. A broadcast's sound in the minutes around a final, under the commentary and the crowd, would be such a record if a copy survived. The copy would have to be one never re-encoded through a codec that discards what lies under the programme.

## What the sound could and could not say

Every step of this chapter assumed that the hum is there to be read. For a stadium broadcast, that is not given. The microphones of an outside broadcast are placed to catch commentary, crowd and the sounds of the track, not the mains. The audio is filtered, compressed, mixed and encoded. The audio reader tsuchi reads other imprints of a recording chain precisely to say what such processing has done (Chapter 19). An edge in the spectrum at half a lower standard sample rate shows the audio passed through that rate; an absence of noise floor shows digital silence was inserted. A clip that has lost its hum to processing returns `no_signal`, which leaves the claim exactly as undecided as before.

And even a perfect hum band would not, by itself, decide the time. It rests on one sensor, the microphone. The geocoder's decision rule, set out in the next chapter, publishes a value only when two bands resting on disjoint sensors agree. The image sensor could have been the second, through the flicker of Chapter 16, but at 50 fields a second it is blind. The second sensor has to be found elsewhere: in the sky.

[^twins]: `tsuchi/README.md` (adapted from the geocoding schema of geodcat-ap-plus-consumer); `crates/gdc-imprints/src/hum.rs` in geodcat-ap-plus-consumer ("The extraction follows `gdc-geocode::enf`"). The two crates carry the same nine source files with small edits.
[^sig]: geodcat-ap-plus-consumer `crates/gdc-imprints/src/signatures.rs`, the mains-hum signature.
[^pre]: geodcat-ap-plus-consumer `crates/gdc-geocode/src/lib.rs`, precondition of the hum signature.
[^hum]: `tsuchi/README.md` §3.1 ("Mains hum — `hum:demodulated-harmonics`"); `crates/gdc-imprints/src/hum.rs` in geodcat-ap-plus-consumer (baseband, frames, zoom grid, parabolic refinement, acceptance tests, track tests, frame half-width 0.003 Hz).
[^out]: geodcat-ap-plus-consumer `crates/gdc-geocode/src/systems.rs` and `README.md` §14.3, table of outcomes.
[^match]: geodcat-ap-plus-consumer `README.md` §14.3 and §14.4; `crates/gdc-geocode/src/enf.rs` and `grid.rs`.
[^warn]: geodcat-ap-plus-consumer `README.md` §14.3, the band paragraph.
[^test]: geodcat-ap-plus-consumer `crates/gdc-geocode/tests/geocode.rs`: a 300 s synthetic hum (fundamental and second harmonic in white noise, 4 kHz) is matched against the AR(1) record. It gives a band narrower than 4 s containing the true instant, corroborated by a shadow band.
[^bolt]: geodcat-ap-plus-consumer `schema/examples/Submission-bolt-2009.yaml`: recording `video/mp4`, duration 42.0 s, audio at 48 000 Hz.

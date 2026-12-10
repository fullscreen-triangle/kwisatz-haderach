+++
title = "A clock in every camera"
dek = "Late in the programme the question about the 9.58 changed from how to when. Footage from many cameras, none with a clock anyone could trust, had to be placed on the world's time scale to the second."
part = "utc"
repos = ["geodcat-ap-plus-consumer", "kage"]
+++

For most of two years the programme asked how the race was run. The equations of the body, the wearable sensors, the pose estimators and the language models all treated the Berlin final as a sequence of positions and times measured from one zero: the gun. Inside that frame every number is relative. A split of 1.89 s at 10 m is 1.89 s after the gun, whatever the gun's own time. The absolute instant of the race was never measured; it was taken from the published schedule and left there.

Late in 2026 the question turned. Not how, but *when*: at what instant on Coordinated Universal Time (UTC), to the second, did the first frame of a given piece of race footage leave the sensor of the camera that recorded it? The question sounds pedantic. It is not, for a reason that runs through everything that follows. Nearly all that is known about the fastest runners exists as footage. Footage carries its own time stamps only as statements: a creation date in a container, a broadcast schedule, the caption of an upload. Such statements are claims a file makes about itself. A clip that has been re-encoded, trimmed and re-uploaded reports the instant of its last copy. The question "when was this recorded?" can be answered only by something the file cannot edit: the physical world it recorded.

This part of the book follows the method built to ask the physical world. It begins, in this chapter, with the idea that set it going and with the problem it was meant to solve. The problem is the many cameras of a stadium final, each running on a clock of its own.

## The idea that started it

The turn began with an account of footage located by its sound: a blurry video whose place had been recovered from the Doppler curve of aircraft engines passing overhead. The account itself is recorded nowhere in the programme's repositories. Its only trace is a name. Three of the readers built in December 2026 declare a signature called `tonal_doppler`, "the Doppler curve of an engine's tonal components along its track", and none of them reads it.[^td] The idea that started the work is the one part of it that was never built.

It is worth building here, on paper, because it shows in its simplest form what every later check does. A physical process with a known law runs in the world. A recording captures its trace. A public record says where the process was at each instant of UTC. Matching the trace to the law and the record ties the recording to UTC, and sometimes to a place.

### What a passing engine writes into a soundtrack

A jet engine's fan has a fixed number of blades. As the fan turns, each blade passes the same point once per revolution, and the air is pushed in pulses at the **blade-passing frequency**, blade count times shaft rate. The result is a tone, with harmonics at whole multiples of it, that rides above the broadband roar. For a few seconds while an aircraft holds its power setting, that tone is as steady as the engine's speed governor makes it.

A listener on the ground does not hear the tone the engine makes. The source moves, and the sound reaching the listener was emitted earlier, from another place. Let the aircraft fly straight and level at speed $v$, and call $t_e$ the instant of emission, with $t_e = 0$ at closest approach. If the closest distance is $r_0$ (made of the altitude $h$ and the sideways offset $d$ on the ground, $r_0 = \sqrt{h^2 + d^2}$), then the range at emission is

$$R(t_e) = \sqrt{r_0^2 + v^2 t_e^2},$$

and the speed at which the source closes on the listener, positive while approaching, is

$$v_r(t_e) = -\frac{v^2\, t_e}{R(t_e)}.$$

A wave crest emitted while the source closes at $v_r$ arrives compressed by the factor $c/(c - v_r)$, with $c$ the speed of sound. The heard frequency is therefore

$$f'(t_e) = f_0\,\frac{c}{c - v_r(t_e)},$$

and it is heard not at $t_e$ but at

$$t_o = t_e + \frac{R(t_e)}{c},$$

because sound takes $R/c$ seconds to arrive. The two-clock structure is the heart of the curve. The frequency is set at emission; the moment it is heard is later by a delay that itself changes with range.

```aside The exact model of a level pass
Source at constant velocity $\mathbf v$ on a straight line; observer at rest; still air with sound speed $c$.

- Range at emission: $R(t_e) = \sqrt{r_0^2 + v^2 (t_e - t_{ca})^2}$.
- Radial speed (approach positive): $v_r = \mathbf v \cdot \hat{\mathbf u}_{s\to o} = -v^2 (t_e - t_{ca})/R$.
- Heard frequency: $f' = f_0\, c/(c - v_r)$; heard time $t_o = t_e + R/c$.
- Asymptotes: $f_\pm = f_0\,c/(c \mp v)$, so $v = c\,(f_+ - f_-)/(f_+ + f_-)$ and $f_0 = 2 f_+ f_- /(f_+ + f_-)$.
- Centre: $f' = f_0$ at $t_e = t_{ca}$, heard at $t_{ca} + r_0/c$.
- Steepness at the centre: $df'/dt_o = -f_0 v^2/(c\, r_0)$, since $dt_o/dt_e = 1 - v_r/c = 1$ there.
- Every harmonic $n f_0$ follows the same curve scaled by $n$.
- Sound speed in dry air: $c \approx 331.3\sqrt{1 + T/273.15}$ m/s, 343 m/s at 20 °C.

Neglected: wind, temperature gradients that bend the ray, the aircraft's own acceleration and climb, and the engine changing power during the pass.
```

Four readings come off the curve, and each says something different.

- **The two plateaus.** Long before closest approach the source comes almost straight at the listener and $v_r \to v$; long after, it recedes at $v$. The heard tone approaches $f_+ = f_0 c/(c - v)$ and $f_- = f_0 c/(c + v)$. Their ratio is $(c + v)/(c - v)$, which depends on the speed alone. Solving gives the speed and the emitted tone without knowing either beforehand.
- **The centre.** At closest approach the source moves across the line of sight, $v_r = 0$, and the listener hears the true tone $f_0$. That moment is heard $r_0/c$ seconds after the aircraft actually passed.
- **The steepness.** The faster the tone falls through its centre, the closer the pass. The slope at the centre is $-f_0 v^2/(c r_0)$: once the plateaus have given $v$ and $f_0$, the slope gives the miss distance.
- **The harmonics.** Every harmonic of the blade-passing tone traces the same curve scaled by its order. A second harmonic that does not track the first at exactly twice the frequency is not a harmonic of that engine.

For a tone of 1000 Hz, an approach speed of 70 m/s and a closest distance of 300 m, the plateaus lie at 1256.4 Hz and 830.5 Hz, a ratio of 1.513. Ten seconds of emission before closest approach the listener hears 1230.9 Hz, at a heard time of −7.78 s. At closest approach the tone is 1000.0 Hz, heard at +0.875 s; ten seconds after, it is 842.1 Hz, heard at +12.22 s. The tone falls through its centre at 47.6 Hz per second. Ten seconds of emission before the centre arrive in 8.7 s, ten seconds after it in 11.3 s. The approach is heard compressed and the retreat stretched, because the range is shrinking on one side of the pass and growing on the other.

```chart
{"caption": "The Doppler curve of a 1 kHz engine tone (and its second harmonic, divided by two) for a family of straight passes: four speeds and four closest distances, sound at 343 m/s. Computed from the model in the box, not measured. Click one **speed** in the bars to see the plateaus spread apart as the aircraft gets faster; then click one **miss distance** to see the centre steepen as the pass gets closer. The right panel shows the slope of the curve: its peak at the centre is $-f_0 v^2/(c\\,r_0)$, the reading that gives the distance. The two harmonics lie on top of each other, which is the test that they belong to one engine.",
 "spec": {"version": "spectacular/v0", "data": {"url": "14-doppler.csv"},
  "fields": {"t_heard_s": {"type": "quantitative", "title": "heard time (s, closest approach emitted at 0)"},
             "freq_ratio": {"type": "quantitative", "title": "heard / emitted frequency"},
             "slope_hz_s": {"type": "quantitative", "title": "slope per kHz of tone (Hz/s)"},
             "speed_ms": {"type": "nominal", "title": "speed (m/s)"},
             "miss_m": {"type": "nominal", "title": "closest distance (m)"},
             "harmonic": {"type": "nominal", "title": "harmonic"}},
  "layout": {"columns": 2},
  "views": [
   {"id": "curve", "type": "scatter", "title": "Heard frequency against heard time", "x": "t_heard_s", "y": "freq_ratio", "color": "speed_ms", "pointSize": 1.5, "height": 340},
   {"id": "slope", "type": "scatter", "title": "How fast the tone falls", "x": "t_heard_s", "y": "slope_hz_s", "color": "miss_m", "pointSize": 1.5, "height": 340},
   {"id": "speed", "type": "bars", "title": "Speed", "field": "speed_ms"},
   {"id": "miss", "type": "bars", "title": "Closest distance", "field": "miss_m"},
   {"id": "harm", "type": "bars", "title": "Harmonic", "field": "harmonic"}]}}
```

### Reading the curve back, and where reading it goes wrong

The inversion is clean only if the recording catches the plateaus. It rarely does. A pass heard for fifteen seconds either side of the centre, at a closest distance of 1.2 km, never comes close to straight-on approach. The angle between the flight path and the line of sight is still wide when the recording begins, so the first frequency heard is well short of $f_+$. Reading the first and last heard frequencies as plateaus then under-reads the speed, and the miss distance computed from the slope inherits the error, squared, because the slope depends on $v^2$.

The book's second figure computes that bias for the same family of passes. With $\pm 120$ s of emission heard, the speed is read within a fraction of a per cent for every case. With $\pm 15$ s, a pass at 50 m/s and 1.2 km reads as a much slower aircraft much closer in. The practical meaning is that an aircraft heard in a short clip gives an ordering of moments (the centre) far more reliably than it gives a geometry (the miss distance). The centre is fixed by symmetry; the geometry needs the wings of the curve.

```chart
{"caption": "Reading a pass back from a finite stretch of sound. Each point takes the first and last heard frequencies as the plateaus and the slope at the centre as the steepness, for the passes of the previous figure and four lengths of recording. Click **±15 s** in the bars: the speeds (left) fall below the diagonal, worst for distant passes, and the distances (right) follow them down. Click **±120 s**: both return to the diagonal. Brush the histogram's tail of large negative errors to see which passes cause them.",
 "spec": {"version": "spectacular/v0", "data": {"url": "14-doppler-inversion.csv"},
  "fields": {"speed_ms": {"type": "quantitative", "title": "true speed (m/s)"},
             "speed_read_ms": {"type": "quantitative", "title": "speed read from the plateaus (m/s)"},
             "miss_m": {"type": "quantitative", "title": "true closest distance (m)"},
             "miss_read_m": {"type": "quantitative", "title": "distance read from the slope (m)"},
             "heard_span": {"type": "nominal", "title": "emission heard", "domain": ["±15 s", "±30 s", "±60 s", "±120 s"]},
             "speed_error_pct": {"type": "quantitative", "title": "speed error (%)"}},
  "layout": {"columns": 2},
  "views": [
   {"id": "v", "type": "scatter", "title": "Speed", "x": "speed_ms", "y": "speed_read_ms", "color": "heard_span", "pointSize": 5},
   {"id": "r", "type": "scatter", "title": "Closest distance", "x": "miss_m", "y": "miss_read_m", "color": "heard_span", "pointSize": 5},
   {"id": "span", "type": "bars", "title": "Length of sound heard", "field": "heard_span"},
   {"id": "err", "type": "histogram", "title": "Speed error", "field": "speed_error_pct", "bins": 40}]}}
```

### From a curve to a place and an instant

On its own, a Doppler curve gives the moment of closest approach in the recording's own time base, and an estimate of how far away the aircraft was. It becomes a clock only when paired with a public record of where the aircraft was. Aircraft broadcast their positions: an Automatic Dependent Surveillance–Broadcast (ADS-B) track gives the position $\mathbf p(t)$ of an identified aircraft against UTC. For a candidate camera position $(E, N)$ and a candidate instant $\tau$ for the first frame, the track and the model above predict the whole heard curve, $f'(t_o; E, N, \tau)$. Matching the recorded tonal track to that prediction constrains $\tau$ through the timing of the centre, $r_0$ through the slope, and the side of the track through which way the geometry must bend. That is why the programme's code declares the signature as the only one that informs not just `first_frame` but also `east` and `north`.[^lib] It would locate a camera as well as time it.

The temperature enters through the speed of sound, $c \approx 331.3\sqrt{1 + T/273.15}$ m/s. The image reader of the programme carries it as a declared band, 325 to 356 m/s, the range for dry air between −10 and 40 °C.[^cs] A 4 % uncertainty in $c$ moves the heard delay $r_0/c$ by 4 %, about 35 ms for a pass at 300 m, which is small against the other uncertainties of an overflight.

The precondition the code writes for the signature is short: "an overflight within audible range; engine tones above the noise". Its resolver does not exist. The submission for the Berlin final, described in Chapter 18, declares no aircraft and no flight-track dataset at all.[^bolt] The `tonal_doppler` signature stands in this account for the idea that turned the programme towards time. What was built instead is the subject of the next four chapters.

## Many cameras, no common clock

The reason a clock mattered at all is the structure of race footage. A championship final is covered by a dozen or more cameras. They include a rail camera running beside the lanes, a high wide shot from the stands, a head-on shot from beyond the finish, the start camera, the slow-motion cameras whose replays fill the minutes after. The programme goes out as an edit that cuts between them. A clip that survives on the internet is a fragment of that edit, often re-recorded from a screen.

Each camera ran on its own clock, and none of those clocks is recorded in what survives. To combine measurements across feeds (the rail camera's stride count with the head-on camera's lean, say) every feed must first be put on one timeline. The image reader built in December 2026, **kage**, treats this as a measurement problem with a consistency check built in.[^kalign]

### Two channels, two instruments

kage aligns every pair of recordings twice, independently: once through the picture and once through the sound. Each channel is reduced to a series of *onsets* at 100 samples per second. For the picture, the onset is the absolute change of the frame's mean brightness between consecutive frames within a shot (changes across a cut are not events of the scene). For the sound, it is the positive change of the logarithm of the root-mean-square level in 10 ms windows. A flash, a footfall, the gun: anything abrupt.

For a pair $(i, j)$ the normalised cross-correlation of their onset series is computed over lags of up to 30 s with at least 3 s of overlap. It is normalised by the energy of each *whole* series, so that a short overlap containing one coincidence cannot win. The offset $o_{ij} = s_j - s_i$, how much later $j$ started than $i$, is read at the correlation peak. The peak must reach 0.3 and stand 1.5 times above anything outside a ±0.2 s lobe around it, or the pair is discarded rather than guessed.

The picture and the sound of one recording are two instruments in kage's sense: two transducers (an image sensor and a microphone) read by two methods. They fail differently. A picture offset can lock onto the wrong flash; a sound offset can lock onto the wrong bang. They rarely do both at the same lag.

### Offsets must close

The decisive step costs nothing extra. Offsets are differences of start times, $o_{ij} = s_j - s_i$. They are the gradient of a potential $s$ defined on the graph whose nodes are recordings and whose edges are measured offsets. Around any cycle $C$ in that graph, therefore,

$$\sum_{(i,j)\in C} o_{ij} = \sum_{(i,j)\in C} (s_j - s_i) = 0,$$

whatever each camera's latency, clock or distance. With $|V|$ recordings, $|E|$ measured pairs and $c$ connected pieces of the graph there are $|E| - |V| + c$ independent cycles. For each channel, kage builds a spanning tree of its edges and closes one fundamental cycle per remaining edge. A cycle *closes* when the interval sum of its offsets contains zero. A cycle that does not close proves that no single timeline fits the measurements. It also names the place to look: a peak locked onto the wrong event, a recording that was edited or retimed, or a recording of another event altogether.

Two recordings form no cycle; their offset cannot be checked by this means. Three or more whose offsets close make the timeline corroborated on that channel.

```chart
{"caption": "Six synthetic recordings of one event, all twenty triangles of the six, closed through the picture and through the sound. Recording D has had 2 s cut out of its middle; about half of the pairs that include it locked onto material after the cut. Each lane is one cycle's offset sum with its interval (three edges, each one series step plus half a frame of each recording for the picture, one step for the sound). Click **does not close** in the first bars: every failing cycle runs through D, in both channels, at a sum of ±2 s. Click **avoids D**: everything closes. Some cycles through D close too, because all three of their edges happened to lock on the same side of the cut. Synthetic data; offsets carry 11 ms (picture) and 1 ms (sound) of noise.",
 "spec": {"version": "spectacular/v0", "data": {"url": "14-cycles.csv"},
  "fields": {"low_s": {"type": "quantitative", "title": "cycle sum, low (s)"}, "high_s": {"type": "quantitative", "title": "cycle sum, high (s)"},
             "channel": {"type": "nominal"}, "verdict": {"type": "nominal", "domain": ["closes", "does not close"], "palette": ["#4c9a6a", "#c2493d"]},
             "camera_d": {"type": "nominal", "title": "recording D"}, "sum_s": {"type": "quantitative", "title": "cycle sum (s)"}},
  "layout": {"columns": 2},
  "views": [
   {"id": "cycles", "type": "interval", "title": "Offset sums around each cycle", "low": "low_s", "high": "high_s", "label": "channel", "color": "verdict", "span": 2, "height": 380},
   {"id": "verdict", "type": "bars", "title": "Verdict", "field": "verdict"},
   {"id": "d", "type": "bars", "title": "Does the cycle pass through D?", "field": "camera_d"},
   {"id": "sum", "type": "histogram", "title": "Cycle sums", "field": "sum_s", "bins": 50, "span": 2}]}}
```

kage's own validation used synthetic sets of three recordings with known offsets. The offsets were read to within 11 ms through the picture and 1 ms through the sound, and every cycle of the genuine sets closed. A set in which 2 s had been cut from one recording showed the cut once, as a cycle sum of −2.0 s.[^kval] The figure above repeats that design at a larger scale, with six cameras, so that the pattern is visible: the failing cycles share one member, and that member is where the cut is.

## The gun is an impulse

The starter's pistol is the most useful event in a sprint for a timeline. It is abrupt, loud and singular, and every microphone in the stadium hears it. But it does not reach them at once. Light from the flash arrives in nanoseconds; the sound travels at about 343 m/s. A microphone 150 m from the start line hears the gun 0.44 s after a microphone beside the blocks.

That delay is information. On a pair aligned through both channels, the picture offset says when the event happened in each recording, and the sound offset says when each recording *heard* it. Their difference is the extra distance the sound travelled:

$$o^{\text{picture}}_{ij} - o^{\text{sound}}_{ij} = \frac{d_j - d_i}{c_s},$$

where $d$ is the distance from a camera to the source. With $c_s$ in the declared band of 325 to 356 m/s, every pair yields an interval for how much farther one camera stood from the source than the other.[^kalign]

```chart
{"caption": "How late the gun is heard across a stadium-sized bowl, for three air temperatures. The source sits at the start of a 100 m straight (left of centre, on the home side). Brush the **delay** histogram around 250–300 ms: the selected points form an arc about 90–100 m from the gun, roughly the finish line. Click **10 °C**, then **30 °C**: the same arc moves outward by several metres, because sound is faster in warm air. A tenth of a second, the reaction limit the sport uses for false starts, corresponds to 34 m. Geometry is schematic, not the Olympiastadion's survey.",
 "spec": {"version": "spectacular/v0", "data": {"url": "14-gun.csv"},
  "fields": {"x_m": {"type": "quantitative", "title": "x (m)"}, "y_m": {"type": "quantitative", "title": "y (m)"},
             "delay_ms": {"type": "quantitative", "title": "delay after the shot (ms)"}, "air_c": {"type": "nominal", "title": "air (°C)"},
             "zone": {"type": "nominal"}},
  "layout": {"columns": 2},
  "views": [
   {"id": "map", "type": "scatter", "title": "Delay of the gun's sound", "x": "x_m", "y": "y_m", "color": "delay_ms", "pointSize": 3, "height": 360, "span": 2},
   {"id": "delay", "type": "histogram", "title": "Delay", "field": "delay_ms", "bins": 80},
   {"id": "temp", "type": "bars", "title": "Air temperature", "field": "air_c"},
   {"id": "zone", "type": "bars", "title": "Where", "field": "zone"}]}}
```

```chart
{"caption": "What the picture–sound difference says about where the cameras stood: for the ten pairs of the synthetic set that avoid the cut recording, the interval for $d_j - d_i$ from $(o^{\\text{picture}} - o^{\\text{sound}})\\,c_s$ with $c_s$ between 325 and 356 m/s and the offsets' own intervals. Brush the scatter (true difference across, the reading at 343 m/s up) to pick pairs and see their intervals. Every interval contains its true value; their widths, about 40 m, come almost entirely from the picture offset's half-frame uncertainty.",
 "spec": {"version": "spectacular/v0", "data": {"url": "14-distances.csv"},
  "fields": {"low_m": {"type": "quantitative", "title": "low (m)"}, "high_m": {"type": "quantitative", "title": "high (m)"},
             "true_m": {"type": "quantitative", "title": "true distance difference (m)"}, "read_m": {"type": "quantitative", "title": "read at 343 m/s (m)"},
             "pair": {"type": "nominal"}},
  "layout": {"columns": 2},
  "views": [
   {"id": "iv", "type": "interval", "title": "How much farther from the source", "low": "low_m", "high": "high_m", "label": "pair", "height": 320},
   {"id": "sc", "type": "scatter", "title": "Reading against truth", "x": "true_m", "y": "read_m", "pointSize": 6, "height": 320}]}}
```

The width of those intervals is instructive. A picture offset is uncertain by about a frame: at 25 frames per second, 40 ms, which is 14 m of sound travel. The distance reading is therefore coarse unless the picture is read to better than a frame, which the onset method does not attempt. What the closure buys is not precision but *agreement*. A set of feeds whose cycles close in both channels shares one timeline, and the sound–picture differences are consistent with one geometry of cameras around one source.

## One anchor carries to every feed

Closure has a consequence that set the direction of the rest of the work. If the offsets around every cycle close, the start times of all the recordings are fixed relative to one another. Tie *any one* of them to UTC and the instant passes along the edges to every other. The problem of timing a dozen feeds reduces to the problem of timing one, by any physical clock it happens to contain.

What physical clocks could a recording of an evening race in Berlin contain? The answer the programme arrived at was a list of **emitters**. An emitter is a process in the world whose state at every instant of UTC is either recorded or computable, and which leaves a trace in pictures or sound. The electric grid, whose frequency wanders and is logged. The sun, whose position is computable for any place and instant. The turning Earth, which carries the stars. Aircraft, whose tracks are broadcast. Scheduled sources: a time signal, a timetabled train, a stadium announcement. The weather.

The next chapters take those emitters in the order the programme took them. The grid came first, and it dominates. Chapter 15 explains why a continent's electricity runs on one clock, and Chapter 16 why a European broadcast camera cannot see that clock in its frames. Chapter 17 shows how it can be heard in the sound. Chapter 18 turns to the sun and the stars, and to the geocoder that tests a stated place and time against all of them at once.

### A geocoder that began as a sprinter's logbook

The geocoder grew inside a project with a different purpose, and that origin shaped it. **geodcat-ap-plus-consumer** began in October 2026 as a consumer of wearable recordings. It groups the `.fit`, `.tcx`, `.gpx` and `.kml` exports of sports watches into sessions. For every 10 s window it solves the distance run with several independent "systems". They are satellite fixes, the watch's odometer, speed integration, stride kinematics, a spring–mass model of running, running power, aerodynamic power and Keller's 1973 model of competitive running.[^gd5] It carries a World Athletics 400 m lane geometry: straights of 84.39 m and bends of radius $36.50 + 1.22(n - 1)$ m. The radius is measured 0.30 m from the inner edge in lane 1 and 0.20 m in the others.[^lane] It is the sprinter's own track inside the tool.

Every result in that project is a **band**, a closed interval, labelled with the set of physical sensors it consumed. Its decision rule publishes a value only when two bands that rest on *disjoint* sets of sensors overlap. Chapter 18 sets that rule out in full, because it is the rule the whole of the race's timing ends up resting on. The geocoder, added on 2 and 6 December 2026, applies exactly that decision to one new question: was this recording made at the claimed place, within the claimed window?[^gd14] The node it solves is `first_frame`, the UTC instant of the recording's first frame. A hum band rests on the microphone, a shadow band on the image sensor, so one of each can corroborate a value. The device clock is the subject of the node, not a sensor of either system.

```pull
The device clock is the subject of the question, not a witness to it.
```

That sentence, from the geocoder's specification, is the whole turn of this part of the book in one line. For two years the camera's clock had been the frame of reference. Now it was the thing to be measured.

### Time and place are one equation

One more relation belongs at the start, because it explains why a geocoder that sets out to *time* recordings also has to know where they were made. The sky turns once in a sidereal day, about 15.041 arcseconds per second. A camera reading a star's bearing measures an angle built from the Greenwich apparent sidereal time (GAST) at the instant $u$, the longitude $\lambda$ and the star's right ascension $\alpha$: $\mathrm{GAST}(u) + \lambda - \alpha$. The instant and the longitude enter only through their sum. An error of $\Delta\lambda$ in the assumed longitude is indistinguishable from an error of $-\Delta\lambda/\omega$ in time.[^tl] A place known only to within $r$ metres therefore puts an irreducible floor of $r/(R_\oplus\, \omega \cos\varphi)$ seconds under any clock read from the sky. The floor is 2.2 ms per metre at the equator, and 0.53 s for the 150 m radius of the Berlin claim at 52.5° north. The geocoder's manuscript puts it as a sentence: celestial positioning and the measurement of the Earth's rotation are the same equation read in two directions. A known place gives time; a known time gives place.

The Doppler curve that started the turn has the same structure. Its centre fixes a moment only once the distance is known, and the distance comes from the slope only once the speed is known. Every clock in the following chapters is entangled in this way with something else. The work of the geocoder is to say, for each, what it was entangled with, and to withhold a time until two independent clocks agree.

[^td]: `schema/geocode.yaml` (the `tonal_doppler` signature and the `Aircraft` emitter class) in geodcat-ap-plus-consumer; `tsuchi/README.md` §2 and §5, where `blade_passing` → `tonal_doppler` is listed among the next systems; `docs/specification.md` in kage, where it sits under the speed-of-sound constraint.
[^lib]: `crates/gdc-geocode/src/lib.rs`, the `TonalDoppler` signature: informs `first_frame`, `east` and `north`; precondition "an overflight within audible range; engine tones above the noise"; no resolver.
[^cs]: `docs/manuscript/kage.tex`, section "Several recordings of one event", distance to the sound.
[^bolt]: `schema/examples/Submission-bolt-2009.yaml` in geodcat-ap-plus-consumer: coverage lists a grid-frequency dataset and a solar ephemeris only.
[^kalign]: `docs/manuscript/kage.tex`, section "Several recordings of one event": onset series, offsets, cycle consistency, distance to the sound.
[^kval]: `docs/manuscript/kage.tex`, section "Validation", figure "Several recordings of one event". All clips synthetic, with fixed seeds.
[^gd5]: geodcat-ap-plus-consumer `README.md` §5; first commit 2026-10-21.
[^lane]: geodcat-ap-plus-consumer `README.md` §3, the `lane` geometry.
[^gd14]: geodcat-ap-plus-consumer `README.md` §14.1; commits `159df5d` (geocoding schema, 2 December 2026) and `8354ec1` (engine and imprints, 6 December 2026).
[^tl]: geodcat-ap-plus-consumer manuscript `docs/geodcat-ap-plus-consumer-specs/geodcat-ap-plus-consumer-specs.tex`, Proposition "Time and longitude"; the 0.53 s for 150 m at 52.51° N is computed for this book from $r/(R_\oplus\,\omega\cos\varphi)$.

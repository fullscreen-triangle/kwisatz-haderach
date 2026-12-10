+++
title = "Two watches, one lap"
dek = "On a spring evening in 2022 one lap of a running track near Munich was recorded by two sports watches at once. They disagreed by fifty metres. The software built to reconcile them, sighthound, began as a Kalman filter for wrists and ended as a theory of position as a state of the air. The lap stayed with it the whole way."
part = "athlete-data"
repos = ["sighthound"]
assets = [{ name = "05-runner.gif", repo = "sighthound", path = "public/geo_simulation.gif" }]
+++

At 17:44 local time on 27 April 2022, a runner set off around an athletics track in Puchheim, a town on the western edge of Munich. Ninety-three seconds later the lap was over. Two watches recorded it. A Coros wrote a position every second and called the file "Puchheim Run". A Garmin wrote 48 positions, at irregular intervals, together with heart rate, cadence and three numbers no wrist can measure on its own. They are how long each foot stayed on the ground, how far the body rose and fell with each step, and how long each step was. At the end the Coros reported 387 metres. The Garmin reported 436.88.

The two files are in a public repository called `sighthound`, alongside a third lap run ten weeks earlier near Freising, north-east of Munich. Its watch was set to track mode and recorded the runner's power in watts.[^files] The two files are the most concrete trace the programme behind this book left of its second idea. The first idea, followed in the chapters before this one, wrote the sprinting body as equations. The second held the athlete as data. The sprinter behind the programme trained with several sports watches, a smart suit, smart shoes and two foot pods. The question was what all of those instruments, read together, could say about a stride.

`sighthound` was first committed on 5 January 2025 under the message "below 5m precision".[^first] Its README described "a python package that applies line-of-sight principles in reconstructing high resolution geolocation data". The data were to be reconstructed "from the combined output of all inter and intra vendor activity annotation files from consumer grade and commercially available wearable activity tracking smart watches". Over the next eighteen months it acquired a Kalman filter, a weighted triangulation, Dubins paths, a fuzzy-Bayesian evidence network and a Rust core of six crates. It also acquired some 25,000 lines of Python modelling muscles, tendons, air and blood, and a set of Olympic 400 m datasets. Last came a theory in which a position on the Earth and the weather above it are two readings of one state. This chapter follows that arc, with the lap as its constant.

```repo
sighthound
```

## Why a running track is hard for a wrist

A satellite positioning receiver measures the travel time of radio signals from four or more satellites and solves for the point, and the clock offset, that make those times consistent. A consumer watch does this with a small antenna, a modest clock and a power budget that rewards sampling rarely. Three things then stand between its fixes and the path the runner actually took.

**Sampling.** The Coros recorded once per second. The Garmin used "smart recording", which writes a point only when the motion changes enough to matter. On this lap its fixes are a median of one second apart but up to five seconds apart on the straights. At the Garmin's peak speed of 5.6 m/s, one second is 5.6 metres of track. At the 10.44 m/s that Usain Bolt averaged over his 9.58 s in Berlin, a one-second watch records ten positions for the whole race, one every ten metres. Whatever happened inside a stride happens between fixes.

**Error that wanders.** The error of a single fix comes from the satellite geometry, the delay of the signal through the ionosphere and troposphere, and the receiver's clock. It also comes from multipath: signals that arrive after bouncing off a grandstand, a floodlight mast or the runner's own body. On a wrist the antenna also swings through half a metre with every arm stroke and turns its face to different parts of the sky. What matters most for a lap is that these errors are not independent from one fix to the next. The satellites move slowly, the reflecting surfaces stay where they are, so the error drifts over tens of seconds. Two receivers side by side see related but not identical drifts.

**The oval itself.** A standard 400 m track has two straights of 84.39 m joined by two semicircular bends. Lane 1 is measured 30 cm outside the inner kerb, whose radius is 36.5 m, so the measured line has a radius of 36.8 m. Each lane is 1.22 m wide. An error of three metres sideways is therefore two and a half lanes, and an error along the bend changes the radius at which the runner appears to turn. The book's own computation of the standard geometry (figure 6 below) gives 400.0 m for lane 1 and 453.0 m for lane 8, measured 20 cm from the lane's inner line. The choice of lane is worth more than fifty metres, which is the size of the disagreement between the two watches.

```aside Why noise lengthens a path and sparse sampling shortens it
Let consecutive fixes be a distance $\Delta s$ apart along the true path, and let each fix carry an independent error of standard deviation $\sigma$ in each horizontal direction. The difference of two errors has variance $2\sigma^2$ per axis. The component across the path adds to the segment's length in quadrature:

$$
\mathbb{E}\,\ell \approx \sqrt{\Delta s^2 + 2\sigma^2}\approx \Delta s + \frac{\sigma^2}{\Delta s}\qquad (\Delta s\gg\sigma)
$$

so white noise *lengthens* a path by about $\sigma^2/\Delta s$ per segment, more when the sampling is dense. With $\sigma = 3$ m and $\Delta s = 4.2$ m (the Coros at this lap's mean speed), that would be two metres per second of running, nearly 200 m per lap. No watch overestimates by that much, which is direct evidence that consecutive errors are strongly correlated: a slowly drifting error shifts the whole path rather than roughening it.

On a bend of radius $r$, a straight chord between fixes an arc length $\Delta s$ apart is shorter than the arc by

$$
\Delta s - 2r\sin\frac{\Delta s}{2r}\approx\frac{\Delta s^3}{24\,r^2},
$$

so sparse sampling *shortens* a path. For the Garmin's two-second spacing ($\Delta s\approx 9.3$ m) on a 37 m bend this is 2.5 cm per chord, about 0.6 m over both bends of a lap. The two effects push in opposite directions, and on a running track the first, through its correlated form, is much the larger.
```

## The lap as the two watches saw it

The Coros file is a GPS Exchange Format (GPX) track of 93 points, one per second from 15:44:55 to 15:46:27 Coordinated Universal Time (UTC). It holds elevation (510 to 513 m), heart rate, cadence and the watch's own cumulative distance in whole metres. The Garmin is represented four times in the repository: as GPX, as Training Center XML (TCX), as Keyhole Markup Language (KML) and as the original Flexible and Interoperable Data Transfer (FIT) file. The FIT file is the richest: 48 records with position, speed, heart rate and cadence, 42 of them also with stance time, vertical oscillation and step length. Its lap summary gives 436.88 m in 93.232 s, a mean of 4.686 m/s, a maximum of 5.598 m/s, an average heart rate of 152 and a maximum of 172.[^files]

For the figures in this chapter, every fix was converted from latitude and longitude into metres east and north of the median of the Coros fixes. The conversion is the local equirectangular projection, $x = R\cos\varphi_0\,\Delta\lambda$, $y = R\,\Delta\varphi$, with $R = 6\,371$ km. It is accurate to well under a centimetre over a few hundred metres, and it keeps the oval's shape true, as degrees of longitude and latitude at 48° N do not. The book's scripts drop any fix more than 120 m from the track's centre; none of the three laps had one, and the start and finish of each lie on the oval. No latitude or longitude is published here.

```chart
{"caption": "The same lap of the Puchheim track, recorded at once by a Coros (93 fixes, one per second) and a Garmin (48 fixes, smart recording). Positions are metres east and north of the track's centre. Click a watch in the bar chart to see its oval alone; brush the time axis of the distance plot to see where both watches placed the same seconds; brush the heart-rate histogram above 150 bpm and only Garmin fixes remain.",
 "spec": {"version": "spectacular/v0", "data": {"url": "05-laps.csv"},
  "fields": {"east_m": {"type": "quantitative", "title": "east (m)"}, "north_m": {"type": "quantitative", "title": "north (m)"},
             "t_s": {"type": "quantitative", "title": "time since the watch's first fix (s)"}, "dist_m": {"type": "quantitative", "title": "watch's own distance (m)"},
             "speed_ms": {"type": "quantitative", "title": "speed (m/s)"}, "hr_bpm": {"type": "quantitative", "title": "heart rate (bpm)"},
             "device": {"type": "nominal", "domain": ["Coros", "Garmin"], "palette": ["#1f77b4", "#d62728"]}},
  "layout": {"columns": 3},
  "views": [{"id": "map", "type": "scatter", "title": "The oval, as each watch drew it", "x": "east_m", "y": "north_m", "color": "device", "span": 2, "height": 440, "pointSize": 4},
            {"id": "dev", "type": "bars", "title": "Watch", "field": "device"},
            {"id": "dist", "type": "scatter", "title": "Distance each watch counted", "x": "t_s", "y": "dist_m", "color": "device"},
            {"id": "spd", "type": "histogram", "title": "Speed", "field": "speed_ms", "bins": 30},
            {"id": "hr", "type": "histogram", "title": "Heart rate", "field": "hr_bpm", "bins": 30}]}}
```

The two ovals in figure 1 have the same shape and the same orientation, about 55° anticlockwise from east, and they are not the same oval. At the 47 moments when both watches wrote a fix in the same second, the Garmin's position lay on average 11.4 m from the Coros's (median 11.6 m, least 1.3 m, most 25.6 m). Part of that is a steady offset: averaged over the lap, the Garmin sat 3.0 m west and 2.9 m south of the Coros. The rest changes around the lap: on the straights the two watches' fixes lay 15.7 m apart on average, on the bends 9.3 m. The straights of the two ovals run parallel but apart. The Garmin's oval is the larger of the two, 168 by 97 m against the Coros's 153 by 83 m along their own axes, and that is where its extra fifty metres come from. The length of the path through the Garmin's fixes is 439 m and the Garmin reported 436.88 m; the path through the Coros's fixes is 397 m and the Coros reported 387 m. Each watch, in other words, counted distance close to the length of the polygon its own fixes drew. Neither knew the other existed.

The watches also disagree about the runner's heart. The Coros reports heart rates from 118 to 141 beats per minute; the Garmin from 109 to 172. The files do not say which sensor fed which watch, whether an optical sensor under the case or a chest strap. The disagreement is therefore recorded here as a property of the data and nothing more. On cadence they nearly agree: the Coros averaged 183 steps per minute and the Garmin 187.5. Both files store cadence as strides of one foot per minute, which this book doubles to steps.

### Where on the oval the speed was

The Garmin stores the speed it computed at each fix. The Coros GPX does not, so for the Coros the figures use the change in its own distance channel over four seconds, centred on each fix. Both curves rise steeply from the standing start and peak between 12 and 14 seconds, at 5.5 and 5.6 m/s, on the first bend. The lap starts near the end of a straight, so the runner reached top speed while turning. For the final third the Garmin settles to about 4.3 m/s and the Coros, whose distance is shorter, to 3.6 m/s.

```chart
{"caption": "Speed around the oval. Each fix is coloured by speed. Brush the speed histogram above 5 m/s: the fast fixes lie on the first bend and the start of the straight after it. Brush the ground-contact histogram (Garmin only) below 170 ms and the same stretch lights up: the shortest contacts came with the highest speeds. Brush the cadence histogram below 185 steps per minute and only the second half of the lap remains.",
 "spec": {"version": "spectacular/v0", "data": {"url": "05-laps.csv"},
  "fields": {"east_m": {"type": "quantitative", "title": "east (m)"}, "north_m": {"type": "quantitative", "title": "north (m)"},
             "speed_ms": {"type": "quantitative", "title": "speed (m/s)"}, "cadence_spm": {"type": "quantitative", "title": "cadence (steps/min)"},
             "stance_ms": {"type": "quantitative", "title": "ground contact (ms)"}, "device": {"type": "nominal", "domain": ["Coros", "Garmin"], "palette": ["#1f77b4", "#d62728"]}},
  "layout": {"columns": 3},
  "views": [{"id": "map", "type": "scatter", "title": "Speed on the track", "x": "east_m", "y": "north_m", "color": "speed_ms", "span": 2, "height": 440, "pointSize": 5},
            {"id": "spd", "type": "histogram", "title": "Speed", "field": "speed_ms", "bins": 30},
            {"id": "cad", "type": "histogram", "title": "Cadence", "field": "cadence_spm", "bins": 20},
            {"id": "st", "type": "histogram", "title": "Ground contact time", "field": "stance_ms", "bins": 20},
            {"id": "dev", "type": "bars", "title": "Watch", "field": "device"}]}}
```

### The heart and the legs

A watch's heart-rate channel is a slow variable. It responds to effort over tens of seconds, while speed responds within a stride. On this lap the Garmin's speed peaked at 14 s. Its heart rate went on rising, through 150 by 24 s, to its maximum of 172 at 40 s, by which point speed had already fallen by a sixth. It then stayed between 159 and 170 to the end. Plotted against each other, speed and heart rate do not trace a line but a loop. The same speed occurs twice, once on the way up with a low heart rate and once on the way down with a high one. The loop is the time lag made visible.

```chart
{"caption": "The heart lags the legs. Speed and heart rate against time for both watches, and against each other coloured by time. Brush the time histogram over the first fifteen seconds: speed is already at its peak while heart rate has barely moved. Brush the last thirty seconds: speed is low and steady, heart rate high. The two heart-rate channels disagree by up to thirty beats per minute; the files do not say which sensor fed which watch.",
 "spec": {"version": "spectacular/v0", "data": {"url": "05-laps.csv"},
  "fields": {"t_s": {"type": "quantitative", "title": "time (s)"}, "speed_ms": {"type": "quantitative", "title": "speed (m/s)"},
             "hr_bpm": {"type": "quantitative", "title": "heart rate (bpm)"}, "device": {"type": "nominal", "domain": ["Coros", "Garmin"], "palette": ["#1f77b4", "#d62728"]}},
  "layout": {"columns": 2},
  "views": [{"id": "vt", "type": "scatter", "title": "Speed against time", "x": "t_s", "y": "speed_ms", "color": "device"},
            {"id": "ht", "type": "scatter", "title": "Heart rate against time", "x": "t_s", "y": "hr_bpm", "color": "device"},
            {"id": "vh", "type": "scatter", "title": "Heart rate against speed, coloured by time", "x": "speed_ms", "y": "hr_bpm", "color": "t_s"},
            {"id": "t", "type": "histogram", "title": "Time (brush a window)", "field": "t_s", "bins": 94}]}}
```

## Sighthound's first answer: fuse, filter, triangulate

The first README of `sighthound` lists five operations. The first three are to fuse the files of several watches into one track, smooth it with a Kalman filter and refine positions by triangulation. The other two are to compute shortest and turning-constrained paths, and to write the result as JSON, GeoJSON and a Cesium scene file for a three-dimensional globe.[^first] Each is a standard technique. What the package adds is their combination for a particular kind of input: activity files from consumer watches of different makes, recorded at the same time on the same body.

### Putting tracks on one clock

The first step is to put every source on one clock. The first README fills gaps by linear interpolation,

$$
x(t) = x_1 + \frac{t-t_1}{t_2-t_1}\,(x_2-x_1),
$$

and the later fusion module (`utils/data_fusion.py`) aligns tracks with cubic interpolation instead, refusing to bridge gaps longer than 30 s and discarding any implied speed above 100 km/h.[^fusion]

Each aligned source then receives a confidence, the average of three scores: the completeness of its latitude and longitude columns, the validity of its coordinates, and the regularity of its sampling,

$$
c_{\text{temporal}} = 1-\frac{\sigma_{\Delta t}}{\mu_{\Delta t}},
$$

which is 1 for a watch that writes every second and falls as the gaps between fixes become uneven. The confidence is floored at 0.6, so no source is ever silenced. The sources are then averaged with normalised weights, $w_i = c_i/\sum_j c_j$, at every shared timestamp: $\bar p = \sum_i w_i\,p_i$. Auxiliary sources such as cell towers, weather or satellite records are blended in afterwards, $p \leftarrow (1-\lambda)\,p + \lambda\,p_{\text{aux}}$. The default weights are 0.4 for GPS, 0.2 for cell positions, 0.2 for a probability layer and 0.1 each for weather and satellites.

For the Puchheim lap the temporal score is where the two watches differ. The Coros wrote a fix every second, so $\sigma_{\Delta t}=0$ and its temporal score is 1. The Garmin's intervals have a mean of 2.0 s and a standard deviation of 1.3 s, so its temporal score is 0.36. With complete, valid coordinates in both files, the Garmin's confidence is about 0.79 against the Coros's 1.0, and in the fused track the Coros carries 56% of the weight. On this lap that choice is defensible on sampling grounds, and it says nothing about which watch was nearer the truth, which no score computed from the files alone can say.

### The Kalman filter, and the only number that matters in it

The core of the package is a Kalman filter in `core/dynamic_filtering.py`.[^kalman] Its state is longitude, its rate of change, latitude and its rate of change, $\mathbf{x} = [x, v_x, y, v_y]^T$. Its measurement is a fix, $\mathbf{z} = [x, y]^T$. The model says that velocity stays constant from one step to the next unless a random acceleration changes it:

$$
F=\begin{pmatrix}1&\Delta t&0&0\\0&1&0&0\\0&0&1&\Delta t\\0&0&0&1\end{pmatrix},\qquad
H=\begin{pmatrix}1&0&0&0\\0&0&1&0\end{pmatrix},\qquad R = r\,I_2 .
$$

The random acceleration enters through the process noise $Q$, which is the covariance a white acceleration of variance $q$ produces over one step: displacement $\tfrac12 a\Delta t^2$, velocity change $a\Delta t$, so

$$
Q=q\begin{pmatrix}\Delta t^4/4&\Delta t^3/2&0&0\\ \Delta t^3/2&\Delta t^2&0&0\\0&0&\Delta t^4/4&\Delta t^3/2\\0&0&\Delta t^3/2&\Delta t^2\end{pmatrix}.
$$

Each new fix runs the predict–update cycle that the first README writes out. Predict: $\hat{\mathbf x}_k = F\mathbf x_{k-1}$ and $P_k = FP_{k-1}F^T + Q$. Compare: the innovation $\mathbf y_k = \mathbf z_k - H\hat{\mathbf x}_k$ and its covariance $S_k = HP_kH^T + R$. Correct: the gain $K_k = P_kH^TS_k^{-1}$, the state $\mathbf x_k = \hat{\mathbf x}_k + K_k\mathbf y_k$ and the covariance $P_k = (I-K_kH)P_k$. The defaults are $q = 10^{-3}$, $r = 10^{-2}$, $P_0 = 100\,I$ and $\Delta t = 1$ s. A per-fix confidence $c$, when present, inflates the measurement noise: $R = r/\max(c, 0.6)\,I$.

Those defaults are expressed in squared degrees, since the filter runs directly on longitude and latitude, and they look strange at first. The value $r = 10^{-2}$ deg² is a standard deviation of a tenth of a degree, eleven kilometres. That reading is a red herring, and the reason is the most useful fact about this filter. Multiply $Q$, $R$ and $P_0$ by the same constant $s$ and the whole recursion scales: every $P_k$ becomes $sP_k$, and the gain $K_k = sP_kH^T(sHP_kH^T + sR)^{-1}$ does not change at all. The filter's behaviour depends only on the ratios $q/r$ and $P_0/r$, never on the units. The default ratio $q/r = 0.1$ is the same in degrees as in metres.

```aside What the default filter is
For this model the steady-state gain is known in closed form. With one-second steps it depends only on the tracking index $\Lambda$, the ratio of the motion uncertainty over one step to the measurement uncertainty:

$$
\Lambda^2 = \frac{q\,\Delta t^4}{r}.
$$

The filter then settles into an $\alpha$–$\beta$ tracker, $\hat x \leftarrow \hat x + \alpha\,y$, $\hat v \leftarrow \hat v + (\beta/\Delta t)\,y$, with

$$
\alpha = -\frac{\Lambda^2+8\Lambda-(\Lambda+4)\sqrt{\Lambda^2+8\Lambda}}{8},\qquad
\beta = \frac{\Lambda^2+4\Lambda-\Lambda\sqrt{\Lambda^2+8\Lambda}}{4}.
$$

For sighthound's defaults, $\Lambda = \sqrt{0.1} = 0.316$, so $\alpha = 0.546$ and $\beta = 0.213$: each new fix moves the position estimate a little more than halfway towards itself, and the velocity a fifth of the way. For the four ratios in figure 4 the gains are

| $q/r$ | $\Lambda$ | $\alpha$ | $\beta$ |
|---|---|---|---|
| 10 | 3.16 | 0.907 | 0.965 |
| 0.1 (default) | 0.316 | 0.546 | 0.213 |
| 0.001 | 0.0316 | 0.222 | 0.028 |
| 0.00001 | 0.0032 | 0.076 | 0.003 |
```

The Rust core added in June 2025 (`sighthound-filtering`) makes the filter adaptive.[^adaptive] After each update it computes the innovation's Mahalanobis distance, the size of the surprise measured in units of its own expected spread,

$$
d_k = \sqrt{\mathbf y_k^T S_k^{-1}\mathbf y_k},
$$

keeps the last 50 values and compares the newest with their median $\tilde d$. If $d_k > 2\tilde d$ the process noise is scaled up, $\alpha \leftarrow \min(1.2\,\alpha, 10)$; if $d_k < 0.5\,\tilde d$ it is scaled down, $\alpha \leftarrow \max(0.9\,\alpha, 0.1)$; the prediction then uses $P_k = FP_{k-1}F^T + \alpha Q$. In plain terms: when the watch suddenly disagrees with where the filter expected the runner to be, the filter loosens its belief in its own model of motion. (This $\alpha$ is the code's adaptive factor, not the gain of the tracker above.)

Figure 4 runs both filters, re-implemented line by line in the book's scripts, on the Coros lap in metres. At $q/r = 10$ the filter follows the fixes to within 4 cm on average. At the default ratio it departs from them by 0.8 m on average and 3 m at most, rounding the corners of the oval slightly. At $q/r = 10^{-3}$ it lags by 7 m and cuts the bends. At $10^{-5}$ it believes so firmly in constant velocity that it sails across the infield, 31 m from the fixes on average and 56 m at worst. The adaptive filter, started at $10^{-3}$, inflates its process noise to the cap of ten times by the 20th second, in the first bend. It then relaxes the noise on the straights and holds the track to 4 m on average.

```chart
{"caption": "The Kalman filter of sighthound run on the Coros lap at five settings. Only the ratio q/r of process to measurement noise matters (see the box above). Click a setting to isolate it. Brush the departure histogram above 10 m: only the two stiffest filters remain, and the map shows them cutting across the infield on the bends. In the speed panel the stiff filters never see the runner's acceleration at all.",
 "spec": {"version": "spectacular/v0", "data": {"url": "05-kalman.csv"},
  "fields": {"east_m": {"type": "quantitative", "title": "east (m)"}, "north_m": {"type": "quantitative", "title": "north (m)"},
             "t_s": {"type": "quantitative", "title": "time (s)"}, "speed_ms": {"type": "quantitative", "title": "speed estimate (m/s)"},
             "departure_m": {"type": "quantitative", "title": "distance from the raw fix (m)"},
             "setting": {"type": "nominal", "domain": ["raw fixes", "q/r = 10 (follow the fixes)", "q/r = 0.1 (sighthound default)", "q/r = 0.001", "q/r = 0.00001 (trust the model)", "adaptive, from q/r = 0.001"],
                         "palette": ["#7f7f7f", "#2ca02c", "#1f77b4", "#ff7f0e", "#d62728", "#9467bd"]}},
  "layout": {"columns": 3},
  "views": [{"id": "map", "type": "scatter", "title": "Filtered tracks", "x": "east_m", "y": "north_m", "color": "setting", "span": 2, "height": 440, "pointSize": 3},
            {"id": "set", "type": "bars", "title": "Setting", "field": "setting"},
            {"id": "dep", "type": "histogram", "title": "Departure from the fixes", "field": "departure_m", "bins": 40},
            {"id": "v", "type": "scatter", "title": "Speed the filter infers", "x": "t_s", "y": "speed_ms", "color": "setting", "span": 2}]}}
```

The figure also shows what a filter of this kind cannot do. All five settings assume that the measurement errors are independent from fix to fix. The disagreement between the two watches is not of that kind: it is a slowly drifting offset of several metres. A filter fed one watch's fixes, at any setting, converges on that watch's oval, not on the track. Removing a shared bias needs a second, independent source, which is what the fusion and triangulation stages were for.

### Triangulation as a weighted consensus

The word "triangulation" in `sighthound` covers two different computations. The first README uses it for cell towers: a position is the average of tower coordinates weighted inversely by signal strength, $\bar\varphi = \sum\varphi_iw_i/\sum w_i$ with $w_i = 1/\text{SignalStrength}_i$. The Rust crate `sighthound-triangulation` turns signal strength into both a weight and a range.[^rusttri] The weight normalises the received signal strength indicator (RSSI), $w = \mathrm{clip}\big((\mathrm{RSSI}+120)/50,\ 0.1,\ 1\big)$. The range comes from the log-distance path-loss model,

$$
d = 10^{(\mathrm{RSSI}-A)/(-10n)},\qquad A=-30\ \text{dBm},\ n=2,
$$

clamped to between 10 m and 10 km: with free-space attenuation ($n=2$), every 20 dB of lost signal means ten times the distance.

The second computation, in `utils/triangulation.py`, is a robust consensus between position sources.[^tri] Distances between candidate points are great-circle distances on a sphere of radius 6,371 km,

$$
d = 2R\,\operatorname{atan2}\!\left(\sqrt a,\sqrt{1-a}\right),\qquad a = \sin^2\frac{\Delta\varphi}{2}+\cos\varphi_1\cos\varphi_2\sin^2\frac{\Delta\lambda}{2}.
$$

With one or two sources the refined position is their confidence-weighted average. With three or more it is the point $p$ that minimises a distance-discounted mean distance to the sources,

$$
\hat p = \arg\min_p \frac{\sum_i d_i(p)\,w_ic_i\,e^{-d_i(p)/\tau}}{\sum_i w_ic_i\,e^{-d_i(p)/\tau}},
$$

where $w_i$ is the source's weight, $c_i$ its confidence, and the factor $e^{-d_i/\tau}$ lets a source far from the emerging consensus lose its influence, which is what makes the estimate robust to one bad receiver. The confidence reported for the result is $\sum_i w_ic_i\,(1-\min(1, f^*/d_{\max}))$, high when the minimum $f^*$ is small compared with the spread of the sources. Two watches are the borderline case: with exactly two sources the weighted average is used, and the robust consensus needs a third.

### Paths with a turning radius

A runner cannot turn on the spot. The first README adds Dubins paths, the shortest paths between two poses (a position and a heading) for a vehicle that can only go forward and cannot turn tighter than a radius $R$. Lester Dubins proved in 1957 that such a path is always made of at most three pieces, each a straight segment or an arc of radius $R$. The README writes two of the six families, left–straight–left (LSL) and right–straight–right (RSR), as

$$
\text{LSL} = R(\theta_1+\pi) + L + R(\theta_2+\pi),\qquad \text{RSR} = R\,\theta_1 + L + R\,\theta_2,
$$

with $L$ the length of the straight piece. In the code (`core/dubins_path.py`) the turning radius defaults to 30 m and grows as confidence falls, $R' = R\,(1 + (1-c))$. An uncertain stretch is thereby reconstructed with gentler turns.[^dubins] Thirty metres is close to the 36.5 m radius of a track's inner kerb. A Dubins reconstruction of a lap therefore fills the gaps of a sparse recording with arcs of about the right curvature. The first README also gives Dijkstra's recursion, $\text{dist}[v] = \min(\text{dist}[u] + w(u,v))$, and A\*'s ordering $f(v) = g(v) + h(v)$, for routing on a road network, which a running track does not need.

```aside The fuzzy-Bayesian evidence network
From June 2025 the package wraps the filter in an evidence network (`core/bayesian_analysis_pipeline.py`, with Rust counterparts in `sighthound-bayesian` and `sighthound-fuzzy`).[^bayes] Each piece of evidence, a raw position, a velocity derived from it or a Kalman estimate, carries a crisp value, a confidence $c_e$ and fuzzy memberships $\mu_e(s)$ in the states low, medium and high, from triangular, trapezoidal or Gaussian membership functions. A node's belief is the confidence-weighted mixture of memberships, renormalised:

$$
b(s)\ \propto\ \sum_e \frac{c_e}{\sum_{e'}c_{e'}}\ \mu_e(s),
$$

and its uncertainty is the Shannon entropy $H = -\sum_s b(s)\log_2 b(s)$. The network is scored by a weighted objective

$$
J = 0.25\,\text{smoothness} + 0.25\,\text{consistency} + 0.20\,\text{confidence} + 0.15\,(1-\text{uncertainty}) + 0.15\,\text{temporal coherence},
$$

which the Rust crate maximises without gradients, and `sighthound-fuzzy` adds a fuzzy genetic algorithm. The same design, fuzzy memberships feeding a Bayesian network that chooses among analyses, appears in the genomics framework of the next chapter.
```

By May 2025 the README carried an animation captioned "Full 3D reconstruction of a running path with animated human model".[^gif] It shows a running figure on red synthetic lanes, rendered on a photographic globe. A speed label floats above the figure. A module, `actigraphy/posture.py`, estimates joint angles from the Coros data and exports them for such a mannequin; the animation is most probably its output. It was removed from the README a month later, and it remains in the repository's `public/` folder.

```image
{"src": "05-runner.gif", "alt": "A three-dimensional animated runner on red synthetic track lanes, rendered on a photographic globe, with a floating speed label.", "caption": "The reconstruction sighthound's README showed in May 2025: a running path rendered in three dimensions on a globe, with an animated human figure on the synthetic lanes. From `public/geo_simulation.gif` in the repository."}
```

## The body under the watch

The commit of 3 March 2025, "added physiological modules", is 8,615 lines long and changes what the package is about.[^physio] It adds four folders and a federated learning module. The folders are `biomechanics/` (dynamics, gait cycle, muscle, kinematics, surface, equivalent slope, inverse dynamics), `atmospheric/` (aerodynamics, oxygen uptake), `cardiography/` and `actigraphy/`. It is also where the sprint enters the repository. The class `SprintDynamics` opens with the comment "Typical 400m sprint parameters"; the class `SprintMuscleDynamics` is documented as "Specialized muscle dynamics for 400m sprint analysis". Neither Bolt, nor 9.58, nor the 100 m appears anywhere in the repository's prose or code. The sprint aim of `sighthound` lives in two class names and their docstrings.

The input to these modules is what the Garmin file calls running dynamics. Three numbers per record describe each step:

- **Ground contact (stance) time**, the time one foot spends on the ground: 166 to 189 ms on the Puchheim lap, 174 ms on average.
- **Vertical oscillation**, how far the trunk rises and falls in each step: 92.7 to 120 mm, 98.7 mm on average.
- **Step length**, the distance covered from one foot strike to the next: about 1.4 to 1.7 m. The values agree with the file's speed divided by its step frequency, which is a check on the units.

The Coros track-mode file from near Freising carries the same three quantities and one more, **power**, 306 to 429 W with a mean of 362 W over the lap. Power on a running watch is not measured by a force plate; it is computed by the manufacturer from speed, slope and the body's vertical motion. On that lap, run at a mean of 3.85 m/s, ground contact was much longer, 210 to 254 ms with a mean of 235 ms, and the vertical oscillation slightly smaller, 79 to 103 mm. Neither watch can measure these quantities from the wrist; they come from a sensor at the waist or foot, consistent with the foot pods the sprinter trained with.

```aside The stance model of sighthound's dynamics module
`SprintDynamics.calculate_ground_reaction_forces` (`biomechanics/dynamics.py`) turns one step's numbers into forces.[^dyn] During a stance of duration $t_c$ the centre of mass is assumed to fall and rise through the vertical oscillation $\Delta y$ with constant acceleration, so $\Delta y = \tfrac12 a\,t_c^2$ on the way down and $a = 2\Delta y/t_c^2$. The vertical force is weight plus that acceleration, times a phase factor (1.2 at initial contact, 1.0 at mid-stance, 1.5 in propulsion):

$$
F_v = \left(mg + m\,\frac{2\Delta y}{t_c^2}\right)k_{\text{phase}} .
$$

The horizontal force is the momentum change over the stance plus air drag, capped by friction with a coefficient of 0.25:

$$
F_h = \min\!\left(\frac{m v}{t_c} + \tfrac12 C_d\,\rho\,A\,v^2,\ 0.25\,F_v\right),\qquad C_d = 0.9,\ \rho = 1.225\ \text{kg/m}^3,
$$

with frontal area $A$ taken as half the Du Bois body-surface area, $A = 0.5\times 0.007184\,h_{\text{cm}}^{0.725}\,m^{0.425}$. Mechanical power is $P = F_h v$, and a metabolic estimate scales it by heart rate, $P\,(1 + HR/HR_{\max})$ with $HR_{\max} = 220 - 25$. The module's default athlete is 70 kg and 1.80 m tall; these are code defaults, not the sprinter's measurements.

At mid-stance and divided by body weight, the vertical force needs no mass at all: $F_v/mg = 1 + 2\Delta y/(g\,t_c^2)$. Figure 5 uses that form.
```

The other modules extend the same line of reasoning. `gait_cycle.py` computes the Froude number $Fr = v^2/(gL_{\text{leg}})$, the ratio of the centripetal force of a pendulum-like leg to gravity. It also computes a vertical stiffness that assumes a peak force of 2.5 body weights, $k_{\text{vert}} = 2.5\,mg/\Delta y$.[^gait] `equivalent_slope.py` maps flat running onto the hill that would demand the same vertical work. That hill's angle is $\theta = \arcsin\big(P_{\text{mech}}/(mgv)\big)$ with $P_{\text{mech}} = mg\Delta y/t_c$, and the module charges a metabolic cost $3.6 + 0.35\tan^2\theta + 0.07v^2$. `surface.py` treats the track as a spring and damper under the runner's leg spring. Its stiffness is $K = F_{\max}/(\Delta y + y_s)$, with a surface deflection of about 5 mm "typical for synthetic tracks". Damping comes from the logarithmic decrement $\zeta = \ln(x_1/x_2)/2\pi$, and the energy returned is $\tfrac12K\Delta y^2e^{-2\zeta\omega_nt_c}$. The module also has a resonance coupling $1/(1-(f_s/f_{\text{surf}})^2)$ between stride frequency and the surface's natural frequency.[^surface] A manuscript in the repository, "Surface Compliance Effects on Biomechanical Oscillatory Coupling", is the theoretical counterpart of that module.

`muscle.py` implements the Hill-type muscle model of Thelen (2003). Its active force–length curve is $f_L = \exp(-(\tilde l - 1)^2/\gamma)$. Its force–velocity curve falls on shortening, $f_V = (1+\tilde v)/(1-\tilde v/0.25)$, and rises to a plateau on lengthening, $f_V = 1.4 - 0.4\,e^{-7.6\tilde v}$. The model also includes pennation geometry.[^muscle] Its sprint-specific part is the bend. The centripetal acceleration a runner must produce on a curve is $v^2/r$. At the Puchheim lap's peak of 5.6 m/s on a 37 m bend that is 0.85 m/s², a lean of about 5° from vertical. The module boosts the inside leg's excitation by $1.2\sin^2(\pi\phi)$ and the outside leg's by $1.15\cos^2(\pi\phi)$ along the bend phase $\phi$, and detects bends from changes of heading with a minimum radius of 15 m. The atmosphere module supplies air density with humidity, $\rho = (p-e)/(287.05\,T) + e/(461.495\,T)$, with the vapour pressure from the Magnus formula. The oxygen module supplies the partial pressure of oxygen, $p_{O_2} = 0.2094\,(p - e)$, and the Hill saturation curve of haemoglobin.[^air]

```chart
{"caption": "Running dynamics, step by step, from the two laps that carry them: the Garmin's Puchheim lap (42 records, 4.7 m/s on average) and the Coros track-mode lap near Freising (95 records, 3.85 m/s over the lap, with power). Click a session to isolate it. Brush the ground-contact histogram below 180 ms: only Puchheim steps remain, and the 3D view shows them at the fast end. The vertical force, computed with sighthound's stance model in body weights, is higher on the faster lap because the same rise and fall is packed into a shorter contact.",
 "spec": {"version": "spectacular/v0", "data": {"url": "05-dynamics.csv"},
  "fields": {"stance_ms": {"type": "quantitative", "title": "ground contact (ms)"}, "vosc_mm": {"type": "quantitative", "title": "vertical oscillation (mm)"},
             "speed_ms": {"type": "quantitative", "title": "speed (m/s)"}, "cadence_spm": {"type": "quantitative", "title": "cadence (steps/min)"},
             "step_mm": {"type": "quantitative", "title": "step length (mm)"}, "duty_factor": {"type": "quantitative", "title": "duty factor (contact / stride)"},
             "fv_bodyweights": {"type": "quantitative", "title": "vertical force, mid-stance (body weights)"}, "power_w": {"type": "quantitative", "title": "running power (W)"},
             "session": {"type": "nominal", "domain": ["Puchheim · Garmin", "Freising · Coros track mode"], "palette": ["#d62728", "#2ca02c"]}},
  "layout": {"columns": 3},
  "views": [{"id": "s3", "type": "scatter3d", "title": "Contact, oscillation and speed", "x": "stance_ms", "y": "vosc_mm", "z": "speed_ms", "color": "session", "span": 2, "height": 400},
            {"id": "sess", "type": "bars", "title": "Session", "field": "session"},
            {"id": "cs", "type": "scatter", "title": "Step length against cadence", "x": "cadence_spm", "y": "step_mm", "color": "session"},
            {"id": "st", "type": "histogram", "title": "Ground contact", "field": "stance_ms", "bins": 30},
            {"id": "fv", "type": "scatter", "title": "Model vertical force against speed", "x": "speed_ms", "y": "fv_bodyweights", "color": "session"},
            {"id": "df", "type": "histogram", "title": "Duty factor", "field": "duty_factor", "bins": 30},
            {"id": "pw", "type": "histogram", "title": "Power (Freising only)", "field": "power_w", "bins": 25}]}}
```

Figure 5 makes the step-level contrast between the two laps concrete. On the faster Puchheim lap the foot stayed down for 174 ms in a step period of about 320 ms, a duty factor of 0.27 per stride. The factor matches the 27.4% "stance time percent" the Garmin wrote into its own session summary. On the slower Freising lap the duty factor was 0.36. The vertical oscillation was almost the same on both, so the stance model's vertical force is set by contact time alone: 1.66 body weights at mid-stance in Puchheim, 1.36 near Freising. Both forces are model numbers, computed from the watch's step metrics with the module's own formula. They sit below the peak forces of running, because the model spreads the vertical impulse evenly over the stance rather than concentrating it in a peak. The module's phase factors of 1.2 and 1.5 are its way of restoring the peaks.

What the data do show plainly is how the runner slowed. Over the Puchheim lap the speed fell from 5.6 to 4.3 m/s, by 23%. Speed is step length times step frequency, and both factors gave way about equally. Cadence fell from 200 to 178 steps per minute, by 11%, and step length from about 1.68 to 1.45 m, by 14%. At the same time each ground contact lengthened, from 166 to 189 ms; across the lap's 42 dynamics records, contact time and speed are correlated at −0.74. For the question that started the programme this is the central relation. Bolt's 9.58 s is a mean of 10.44 m/s, and any account of it must say how that product was split between the length and the frequency of his steps. A pair of watches on a training lap can measure both factors, step by step, to a few per cent. They cannot see inside a step.

## Two ovals and a standard track

The three recorded laps make it possible to ask what a watch knows about the shape of a track. Figure 6 rotates each oval onto its own long axis, found by principal-component analysis of its fixes, and centres it, then lays the outlines of a standard track's lane 1 and lane 8 over them.

```chart
{"caption": "Three recorded ovals and two standard ones, each rotated onto its long axis. The Puchheim fixes run 55° anticlockwise from east, the Freising fixes almost north–south; here both lie along the horizontal. Click an outline to compare it with the standard lanes. Brush the speed histogram above 5 m/s: the fast fixes cluster on the first bend of the Puchheim ovals and the start of the straight that follows it.",
 "spec": {"version": "spectacular/v0", "data": {"url": "05-ovals.csv"},
  "fields": {"along_m": {"type": "quantitative", "title": "along the long axis (m)"}, "across_m": {"type": "quantitative", "title": "across (m)"},
             "speed_ms": {"type": "quantitative", "title": "speed (m/s)"},
             "outline": {"type": "nominal", "domain": ["Standard track, lane 1", "Standard track, lane 8", "Puchheim · Coros", "Puchheim · Garmin", "Freising · Coros track mode"],
                         "palette": ["#bbbbbb", "#7f7f7f", "#1f77b4", "#d62728", "#2ca02c"]}},
  "layout": {"columns": 3},
  "views": [{"id": "ov", "type": "scatter", "title": "Ovals on a common frame", "x": "along_m", "y": "across_m", "color": "outline", "span": 2, "height": 400, "pointSize": 3},
            {"id": "o", "type": "bars", "title": "Outline", "field": "outline"},
            {"id": "v", "type": "histogram", "title": "Speed", "field": "speed_ms", "bins": 30, "span": 3}]}}
```

| outline | length × width (m) | lap length (m) |
|---|---|---|
| Standard track, lane 1 (measurement line) | 158.0 × 73.6 | 400.0 |
| Standard track, lane 8 | 174.9 × 90.5 | 453.0 |
| Puchheim, Coros fixes | 153 × 83 | 387 (watch), 397 (fixes) |
| Puchheim, Garmin fixes | 168 × 97 | 436.88 (watch), 439 (fixes) |
| Freising, Coros track mode | 157 × 95 | 411.8 (watch), 411 (fixes) |

All three ovals are as long as a standard track and wider than lane 1. The width is the distance between the two straights, and it is across the straights that the two Puchheim watches disagree most. A lap run in lane 5 would be 83 m wide and 430 m long, between the two watches' answers. So would a lap in lane 1 seen through a few metres of error at the ends of the bends. The files alone cannot separate these explanations. The Freising watch was in track mode, the setting for laps of a standard track, and its 411.8 m is the closest of the three to a lane-1 lap. The fixes in its file are nevertheless as wide as the others.

## The 400 m field

In September 2025 a commit called "olympics validation" added a folder of Olympic data to the repository.[^olympics] Its largest table holds 1,057 men who ran the Olympic 400 m between 1896 and 2016. For each it gives age, height and weight from the Olympic record and 49 quantities derived from them. These derived quantities include the masses of body segments from anthropometric tables, body-mass index, body-surface area, lean mass, body fat, skeletal muscle, bone mass, total body water and segment lengths. A further version adds predicted step length, stride length, a "theoretical maximum speed", leg stiffness, vertical oscillation, peak power, VO₂ and a performance index. The table is joined to each athlete's country and its economic indicators.

The derived columns are functions of height and weight, so they vary only as body measures vary. A stride frequency of 4.5 per second is assigned to every athlete; the theoretical maximum speed runs from 33.8 to 37.9 (in km/h, to judge by its scale) for every man in the table. They are the outputs of a model of the body applied to the record, not measurements of the runners. The repository's analysis of them found what the measured columns support. The 77 medallists (28 gold, 25 silver, 24 bronze) were taller, 182.4 cm against 179.8 cm on average ($p = 0.0011$). They were also heavier, 74.3 kg against 71.6 kg ($p = 0.0004$).[^medal] A random-forest classifier trained to predict medals reached an accuracy of 0.915 on 212 held-out athletes. Of those 212, 196 won no medal, so a classifier that always answers "no medal" scores 0.925; the trained one identified none of the 16 medallists. The report is in the folder, and it records that the body measures in the table do not, on their own, pick out who wins.

```chart
{"caption": "1,057 Olympic 400 m men, 1896–2016, from sighthound's Olympic folder. Click gold in the medal bars: the medallists sit in the upper middle of the height–weight cloud, but so do hundreds of others. Brush the year histogram after 1960 and the cloud moves up and right. The muscle strip uses the repository's derived skeletal-muscle mass, a function of height and weight.",
 "spec": {"version": "spectacular/v0", "data": {"url": "05-olympians.csv"},
  "fields": {"height_cm": {"type": "quantitative", "title": "height (cm)"}, "weight_kg": {"type": "quantitative", "title": "weight (kg)"},
             "year": {"type": "quantitative", "title": "Games"}, "age": {"type": "quantitative", "title": "age"},
             "skeletal_muscle_kg": {"type": "quantitative", "title": "derived skeletal muscle (kg)"},
             "medal": {"type": "nominal", "domain": ["gold", "silver", "bronze", "no medal"], "palette": ["#d4a017", "#8c8c8c", "#a0522d", "#9ecae1"]},
             "continent": {"type": "nominal"}},
  "layout": {"columns": 3},
  "views": [{"id": "hw", "type": "scatter", "title": "Height and weight", "x": "height_cm", "y": "weight_kg", "color": "medal", "span": 2, "height": 400, "pointSize": 4},
            {"id": "m", "type": "bars", "title": "Medal", "field": "medal"},
            {"id": "yr", "type": "histogram", "title": "Year of the Games", "field": "year", "bins": 60},
            {"id": "ag", "type": "histogram", "title": "Age", "field": "age", "bins": 21},
            {"id": "sm", "type": "strip", "title": "Derived skeletal muscle by medal", "x": "skeletal_muscle_kg", "y": "medal", "color": "medal"},
            {"id": "ct", "type": "bars", "title": "Continent (as matched)", "field": "continent", "span": 3}]}}
```

The same folder holds the men's 400 m at the Paris Olympics of 2024: six heats, three semi-finals and the final, 75 runs from 43.40 s to 47.80 s.[^paris] Two lane models sit beside them. A file from November 2024 assigns small lane terms, from +0.07 s in lane 2 to −0.06 s in lane 9. A lane-correction table gives each heat runner an "adjusted" time that moves by about 0.43 s per lane relative to lane 4, from −0.87 s in lane 2 to +2.16 s in lane 9. Under that table, Jereem Richards's 44.31 s from lane 9 becomes 42.19 s. The code that produced the table is not in the repository. The two models differ in sign and by a factor of thirty in size, and figure 8 plots one against the other. The November analysis also tried to predict the eight finalists from the heats, with raw and with lane-adjusted times, and named five of them correctly either way.

The figure places the two recorded training laps on the same axis of mean speed. They were not races, and the comparison is only one of scale: 4.69 m/s for the Garmin's Puchheim lap and 3.85 m/s for the Freising lap, against 8.4 to 9.2 m/s for the Olympic field. Over 400 m the Puchheim speed would be 85.4 s. The gap between the wrist and the field is a factor of two in speed, as large as the gap the book's title names is small.

```chart
{"caption": "Paris 2024, men's 400 m: every heat, semi-final and final run, with the two recorded training laps on the same speed axis. Click a lane to see its runners' corrections; brush the speed strip and the interval panel keeps the matching heat runners, each a line from adjusted to original time. The scatter sets the lane-correction table against the November 2024 lane terms: the two models of the same lanes disagree in sign.",
 "spec": {"version": "spectacular/v0", "data": {"url": "05-paris.csv"},
  "fields": {"mean_speed_ms": {"type": "quantitative", "title": "mean speed over the run (m/s)"}, "time_s": {"type": "quantitative", "title": "time (s)"},
             "low_s": {"type": "quantitative", "title": "time (s)"}, "high_s": {"type": "quantitative", "title": "time (s)"},
             "lane_advantage_s": {"type": "quantitative", "title": "lane-correction table (s)"}, "lane_term_race_analysis_s": {"type": "quantitative", "title": "November 2024 lane term (s)"},
             "group": {"type": "nominal", "domain": ["Paris 2024 heats", "Paris 2024 semi-finals", "Paris 2024 final", "Recorded training laps"], "palette": ["#9ecae1", "#4292c6", "#08519c", "#d62728"]},
             "heat": {"type": "nominal"}, "lane": {"type": "nominal", "title": "lane"}},
  "layout": {"columns": 2},
  "views": [{"id": "sp", "type": "strip", "title": "Mean speed by round", "x": "mean_speed_ms", "y": "group", "color": "group", "span": 2},
            {"id": "iv", "type": "interval", "title": "Heats: original and lane-adjusted time", "low": "low_s", "high": "high_s", "label": "heat"},
            {"id": "ln", "type": "bars", "title": "Lane", "field": "lane"},
            {"id": "lm", "type": "scatter", "title": "Two lane models", "x": "lane_advantage_s", "y": "lane_term_race_analysis_s"},
            {"id": "tm", "type": "histogram", "title": "Time", "field": "time_s", "bins": 40}]}}
```

The folder carries one more file worth naming, `curve_biomechanics.json`. It has 74 rows over 61 s and 333 m, with stance time, cadence, step length, vertical ratio, duty factor, leg stiffness and an "angle of lean" per second. Its maximum speed is 5.598 m/s, the Garmin's, so it is the Puchheim lap passed through the bend model. It sits among the Olympians as the repository's own worked example of a 400 m runner on a curve.

## The lap becomes a test bed

On 27 February 2026 the README of `sighthound` was rewritten.[^readme26] Its new title is "Unified GPS Positioning and Weather Prediction Through Partition Geometry". Its abstract states that "position and weather are dual aspects of atmospheric partition structure, enabling satellite-free positioning through land-atmosphere coupling and deterministic weather forecasting through partition dynamics". The athlete has gone from the text. The lap remains, as the validation dataset: "Location: 48.183°N, 11.357°E (400 m run, October 2025)"; "Two smartwatches (93 + 48 GPS points = 141 total)". The activity files themselves are stamped 27 April 2022; October 2025 is when the analysis was run, which is also the start of the weather window it was compared against.

The new theory places every point of a trajectory in a unit cube of three "S-entropy" coordinates, $(S_k, S_t, S_e) \in [0,1]^3$: compositional, temporal and energetic. The README describes them as the air's composition and density, its velocity field, and its thermal state. In the code that computes them for the lap (`cynegeticus/src/positioning/gps_trajectory.py`) they are functions of the runner's motion:[^sent]

- **$S_k$**, from the variability of speed. Over a five-point window the coefficient of variation (CV), $CV = \sigma_v/\mu_v$, gives $S_k = 0.55 + 0.15\tanh(2\,CV)$; at the ends of the track, or when stationary, $S_k = 0.60$. The docstring links speed damping to drag, $F_d = \tfrac12\rho C_dAv^2$: denser air would damp speed more.
- **$S_t$**, from speed itself: $S_t = 0.4\times0.25 + 0.6\,v/v_{\max}$ with $v_{\max} = 15$ m/s. The docstring writes the combination of runner and wind as $v_{\text{total}}^2 = v_{\text{human}}^2 + v_{\text{wind}}^2 + 2v_{\text{human}}v_{\text{wind}}\cos\theta$.
- **$S_e$**, from the turning of the path. The angle $\theta$ between successive steps gives a curvature $\kappa = 1-\cos\theta$, zero on a straight and two on a reversal, and $S_e = 0.35 + 0.15\,\kappa$, where 0.35 is commented as a cool autumn day.

The inverse map goes from a point in the cube back to the Earth by nearest neighbour: given $\mathbf S_q$, find the stored point $i^* = \arg\min_i\|\mathbf S_q - \mathbf S_i\|$ and return its latitude and longitude. The "circular closure" test runs GPS → S → GPS for all 141 fixes and reports a horizontal root-mean-square error of 0.224 m, a closure of 0.0756%.[^closure]

The figure below opens that test up. In the code (`cynegeticus/src/weather/circular_validation.py`) the lookup table is built from the same 141 fixes whose S-coordinates are being inverted, so each query finds itself at distance zero and returns its own position. The one exception is the Garmin's first fix. Standing still at the start, it has $S = (0.60, 0.10, 0.35)$, exactly the coordinates of the Coros's first fix, which comes first in the table; it is mapped there, 2.66 m away. One error of 2.66 m among 141 gives $2.66/\sqrt{141} = 0.224$ m. What the closure establishes, then, is that on this lap the map from fixes to S-coordinates is one-to-one except for the two stationary starting fixes. It is a check that the coordinates distinguish the points of one recorded trajectory from each other.

The speeds that feed $S_t$ and $S_k$ are, in the file, the distance between successive fixes divided by one second. For the Coros, which wrote a fix every second, that is the speed. For the Garmin's smart-recorded fixes, about two seconds apart, it is about twice the speed, which is why the precision file below gives the Garmin a mean of 10.45 m/s against its own 4.69.

```chart
{"caption": "The Puchheim lap in S-entropy coordinates. Each fix is placed on the track and in the unit cube. Brush the S_e histogram above 0.37 and the map lights up the bends, because S_e is computed from the turning of the path; brush S_t at its top and only the fastest fixes remain. The closure-error histogram has 140 values at zero and one at 2.66 m: the Garmin's stationary first fix, whose coordinates equal the Coros's.",
 "spec": {"version": "spectacular/v0", "data": {"url": "05-closure.csv"},
  "fields": {"east_m": {"type": "quantitative", "title": "east (m)"}, "north_m": {"type": "quantitative", "title": "north (m)"},
             "S_k": {"type": "quantitative", "title": "S_k (from speed variation)"}, "S_t": {"type": "quantitative", "title": "S_t (from speed)"},
             "S_e": {"type": "quantitative", "title": "S_e (from turning)"}, "speed_file_ms": {"type": "quantitative", "title": "speed as stored (m/s)"},
             "closure_error_m": {"type": "quantitative", "title": "closure error (m)"},
             "watch": {"type": "nominal", "domain": ["Watch 1 (Coros, 93 fixes)", "Watch 2 (Garmin, 48 fixes)"], "palette": ["#1f77b4", "#d62728"]}},
  "layout": {"columns": 3},
  "views": [{"id": "map", "type": "scatter", "title": "Fixes coloured by S_e", "x": "east_m", "y": "north_m", "color": "S_e", "span": 2, "height": 400, "pointSize": 5},
            {"id": "cube", "type": "scatter3d", "title": "The unit cube", "x": "S_k", "y": "S_t", "z": "S_e", "color": "watch", "height": 400},
            {"id": "se", "type": "histogram", "title": "S_e", "field": "S_e", "bins": 30},
            {"id": "st", "type": "histogram", "title": "S_t", "field": "S_t", "bins": 30},
            {"id": "ce", "type": "histogram", "title": "Closure error", "field": "closure_error_m", "bins": 20},
            {"id": "vs", "type": "scatter", "title": "S_t is linear in stored speed", "x": "speed_file_ms", "y": "S_t", "color": "watch", "span": 2},
            {"id": "w", "type": "bars", "title": "Watch", "field": "watch"}]}}
```

The same S-state was then used as the initial condition of a weather forecast. The README models each coordinate as relaxing towards an equilibrium under forcing, $\dot S_k = -(S_k - S_{k,\text{eq}})/\tau_k + \text{forcing}$, and likewise for $S_t$ and $S_e$, with time scales of five, three and two days. Mapped back to temperature, pressure, humidity and wind, the eleven-day forecast from 13 October 2025 was compared with observed weather. It gave root-mean-square errors of 5.57 °C, 9.85 hPa, 12.3% relative humidity and 1.86 m/s. On the first day it forecast 12.3 °C where 3.87 °C was observed. The initial state came from a lap run three and a half years earlier, in April. The README reports a correlation of 0.78 for the forecast.

A second derived file, created on 13 October 2025, is titled "Trans-Planckian Precision GPS Analysis: The Most Measured 400m Run".[^cascade] It re-expresses each of the 141 fixes at eight timing precisions. They run from the 1 ms of the raw data through nano-, pico-, femto-, atto- and zeptoseconds to the Planck time of $5\times10^{-44}$ s and a "trans-Planckian" $7.51\times10^{-50}$ s. The file assigns each fix an uncertainty $\sigma_x = \bar v\,\delta t$: the distance the runner moves during one tick of the clock. At 1 ms and 4.32 m/s that is 4.3 mm; each level after that divides it by a thousand. The quantity is exact for what it is, the blur that clock resolution alone would put on a moving runner's position. It is one term of a fix's error budget. The others, from satellite geometry, the atmosphere and multipath, set the metres by which the two watches disagree, and they are untouched by the clock.

```chart
{"caption": "The precision cascade: every fix of the lap at eight timing precisions, each with the position uncertainty σ = v δt the file assigns it (stationary fixes, with zero uncertainty, are left out). Brush one level in the scatter to see its spread across fixes, which comes only from the runner's speed. The Garmin's band sits higher because its stored speeds are those of two-second gaps divided by one second.",
 "spec": {"version": "spectacular/v0", "data": {"url": "05-cascade.csv"},
  "fields": {"log10_sigma_m": {"type": "quantitative", "title": "log10 position uncertainty (m)"}, "log10_dt_s": {"type": "quantitative", "title": "log10 timing precision (s)"},
             "speed_file_ms": {"type": "quantitative", "title": "speed as stored (m/s)"},
             "level": {"type": "nominal", "domain": ["raw gps", "nanosecond", "picosecond", "femtosecond", "attosecond", "zeptosecond", "planck", "trans planckian"]},
             "watch": {"type": "nominal", "domain": ["Watch 1 (Coros, 93 fixes)", "Watch 2 (Garmin, 48 fixes)"], "palette": ["#1f77b4", "#d62728"]}},
  "layout": {"columns": 2},
  "views": [{"id": "lv", "type": "strip", "title": "Uncertainty by precision level", "x": "log10_sigma_m", "y": "level", "color": "watch", "span": 2},
            {"id": "sd", "type": "scatter", "title": "Uncertainty against timing precision", "x": "log10_dt_s", "y": "log10_sigma_m", "color": "watch"},
            {"id": "v", "type": "histogram", "title": "Stored speed", "field": "speed_file_ms", "bins": 40},
            {"id": "w", "type": "bars", "title": "Watch", "field": "watch", "span": 2}]}}
```

The manuscripts of this period state the theory's aims in full. "On the Thermodynamic Consequences of Oscillatory Mechanics on Geolocation" (September 2025) treats satellites and ambient electromagnetic signals as reference clocks. It solves a weighted pseudorange problem, whose position error scales with the geometric dilution of precision (GDOP),

$$
\mathbf r = \arg\min_{\mathbf r}\sum_i w_i\Big|\,\|\mathbf r-\mathbf S_i\| - c\,(t_{rx}-t_i)\Big|^2,\qquad \sigma_{\text{pos}} = \frac{c\,\sigma_t\,\mathrm{GDOP}}{\sqrt N},
$$

where GDOP measures how the satellites' arrangement in the sky amplifies timing error into position error. It claims 99.97% positioning accuracy from more than nine million simultaneous signals.[^tex] The positioning manuscript of February 2026, "Molecular-Based Positioning via Categorical Partition Triangulation", builds "virtual satellites" from the Earth's partition structure. It claims horizontal accuracy of 1 cm, 192 times better than GPS, at 1 kHz. Its figures are drawn from the two-watch lap. A companion manuscript argues that weather in a bounded, discrete partition space is not chaotic and forecasts it from the same S-state. The claims are the manuscripts'; the lap is their common test.

From May 2026 the repository grew a website, `moriarty`. Its landing page names the project "Phase-Locked Positioning & Atmospheric Triangulation Framework". Its page on the S-coordinates is titled "GPS-Free Positioning via S-Entropy Coordinates". The website was followed by "silk", a planner for German rail itineraries.[^moriarty] The site does not use the run files.

## What a wrist can say about a stride

The record of `sighthound` answers the question it set out with, though not in the form first imagined. Two consumer watches on one lap disagree by about eleven metres at any moment and by fifty metres over the lap. The disagreement comes mostly through a slowly drifting error that no filter run on one watch can remove. It lies mostly across the straights, which the two watches place about sixteen metres apart on average. A Kalman filter of the package's design behaves, at its defaults, as an α–β tracker that moves halfway towards each new fix; its units never mattered. Fusion and triangulation need independent sources, and two watches on one runner are barely two.

What the watches measure well is the step. Through the pods that feed them, they record ground contact to a millisecond, vertical oscillation to a tenth of a millimetre and step length to a centimetre, step after step. Those numbers showed the Puchheim runner losing a quarter of his speed through shorter steps, a slower cadence and longer ground contacts in nearly equal parts. They also make the step-level contrast between a 4.7 m/s lap and a 3.85 m/s lap plain. That is the scale at which the 9.58 has to be explained, and it is the scale the programme's next instruments, cameras and models of the body read from video, were built for.

The lap itself went further than any of that. It became the test bed for a theory in which a position is a point in a cube of S-coordinates and the weather follows from the same point. What its tests establish is narrower than what the manuscripts claim, and the files make that measurable. The closure is one error among 141 fixes, and the precision cascade is the clock's share of the error budget. The next chapter follows a second tool that started from the same athlete, read his genome for the variants of speed, and converged on the same unit cube.

[^files]: The Puchheim lap: [`public/OutdoorRun20220427174453.gpx`](https://github.com/fullscreen-triangle/sighthound/blob/HEAD/public/OutdoorRun20220427174453.gpx) (Coros), [`public/8716659574_ACTIVITY.fit`](https://github.com/fullscreen-triangle/sighthound/blob/HEAD/public/8716659574_ACTIVITY.fit) and [`public/activity_8716659574.tcx`](https://github.com/fullscreen-triangle/sighthound/blob/HEAD/public/activity_8716659574.tcx) (Garmin). The Freising lap: [`public/TrackRun20220204183213.fit`](https://github.com/fullscreen-triangle/sighthound/blob/HEAD/public/TrackRun20220204183213.fit). The figures' tables were computed from these files by the book's scripts `05-laps.py`, `05-closure.py` and `05-olympics.py`, which decode FIT records with a small decoder written for the purpose and publish positions only as local metres.
[^first]: The first commit, [`31605cb`](https://github.com/fullscreen-triangle/sighthound/commit/31605cb), 5 January 2025, with the README quoted here.
[^fusion]: [`utils/data_fusion.py`](https://github.com/fullscreen-triangle/sighthound/blob/HEAD/utils/data_fusion.py): configuration (lines 18–31), alignment (186–201), confidence scores (206–228), weighted fusion (231–276), linear blending of auxiliary sources (348–355).
[^kalman]: [`core/dynamic_filtering.py`](https://github.com/fullscreen-triangle/sighthound/blob/HEAD/core/dynamic_filtering.py): `KalmanConfig` (lines 9–16), the matrices (30–59), the confidence-scaled measurement noise (98–100). The filter itself is `filterpy`'s.
[^adaptive]: [`sighthound-filtering/src/lib.rs`](https://github.com/fullscreen-triangle/sighthound/blob/HEAD/sighthound-filtering/src/lib.rs): prediction with the adaptive factor (around line 149), innovation history and median test (220–242).
[^rusttri]: [`sighthound-triangulation/src/lib.rs`](https://github.com/fullscreen-triangle/sighthound/blob/HEAD/sighthound-triangulation/src/lib.rs), lines 50–64.
[^tri]: [`utils/triangulation.py`](https://github.com/fullscreen-triangle/sighthound/blob/HEAD/utils/triangulation.py): haversine distance (lines 42–56), weighted average for two sources (474–488), robust consensus by `scipy.optimize.minimize` (494–526).
[^dubins]: [`core/dubins_path.py`](https://github.com/fullscreen-triangle/sighthound/blob/HEAD/core/dubins_path.py), lines 10–15 and 41–44. L. E. Dubins, "On curves of minimal length with a constraint on average curvature", *American Journal of Mathematics* 79 (1957).
[^bayes]: [`core/bayesian_analysis_pipeline.py`](https://github.com/fullscreen-triangle/sighthound/blob/HEAD/core/bayesian_analysis_pipeline.py): memberships (lines 73–100), beliefs (141–165), entropy (167–173), objective (210–216); the Rust evaluation is `evaluate` in `sighthound-bayesian/src/lib.rs`.
[^gif]: The caption was added in commit [`fcdc23b`](https://github.com/fullscreen-triangle/sighthound/commit/fcdc23b), 12 May 2025, and removed in [`16b39bf`](https://github.com/fullscreen-triangle/sighthound/commit/16b39bf), 20 June 2025. The animation is [`public/geo_simulation.gif`](https://github.com/fullscreen-triangle/sighthound/blob/HEAD/public/geo_simulation.gif); `PostureAnalyzer.analyze_posture` is in [`actigraphy/posture.py`](https://github.com/fullscreen-triangle/sighthound/blob/HEAD/actigraphy/posture.py).
[^physio]: Commit [`283bb69`](https://github.com/fullscreen-triangle/sighthound/commit/283bb69), 3 March 2025. A search of the history for "sprint", "usain" or "bolt" first finds this commit; the only other "Bolt" matches in the repository are "Boltzmann".
[^dyn]: [`biomechanics/dynamics.py`](https://github.com/fullscreen-triangle/sighthound/blob/HEAD/biomechanics/dynamics.py), lines 14–158.
[^gait]: [`biomechanics/gait_cycle.py`](https://github.com/fullscreen-triangle/sighthound/blob/HEAD/biomechanics/gait_cycle.py) (Froude number line 123, stiffness line 246) and [`biomechanics/equivalent_slope.py`](https://github.com/fullscreen-triangle/sighthound/blob/HEAD/biomechanics/equivalent_slope.py) (lines 57–65, cost line 103).
[^surface]: [`biomechanics/surface.py`](https://github.com/fullscreen-triangle/sighthound/blob/HEAD/biomechanics/surface.py), lines 174–288; the manuscript is [`docs/foundation/surface-compliance-oscillatory-coupling.tex`](https://github.com/fullscreen-triangle/sighthound/blob/HEAD/docs/foundation/surface-compliance-oscillatory-coupling.tex).
[^muscle]: [`biomechanics/muscle.py`](https://github.com/fullscreen-triangle/sighthound/blob/HEAD/biomechanics/muscle.py): Thelen curves (lines 83–240), curve detection (245–300), bend excitation (680–686), `SprintMuscleDynamics` (497). D. G. Thelen, "Adjustment of muscle mechanics model parameters to simulate dynamic contractions in older adults", *Journal of Biomechanical Engineering* 125 (2003).
[^air]: [`atmospheric/aerodynamics.py`](https://github.com/fullscreen-triangle/sighthound/blob/HEAD/atmospheric/aerodynamics.py) (lines 255–302) and [`atmospheric/oxygen_uptake_rate.py`](https://github.com/fullscreen-triangle/sighthound/blob/HEAD/atmospheric/oxygen_uptake_rate.py) (lines 30–117).
[^olympics]: Commit [`48b7272`](https://github.com/fullscreen-triangle/sighthound/commit/48b7272), 21 September 2025; the table is [`public/olympics/processed_athlete_data_with_predictions.json`](https://github.com/fullscreen-triangle/sighthound/blob/HEAD/public/olympics/processed_athlete_data_with_predictions.json). The names in the Olympic files are those of public results.
[^medal]: [`public/olympics/fourhundred_medal_analysis_results.json`](https://github.com/fullscreen-triangle/sighthound/blob/HEAD/public/olympics/fourhundred_medal_analysis_results.json) and the classifier report in [`public/olympics/olympic_400m_analysis_20241115_040822.json`](https://github.com/fullscreen-triangle/sighthound/blob/HEAD/public/olympics/olympic_400m_analysis_20241115_040822.json).
[^paris]: [`public/olympics/paris_olympics.json`](https://github.com/fullscreen-triangle/sighthound/blob/HEAD/public/olympics/paris_olympics.json), [`public/olympics/olympics_lane_correction.json`](https://github.com/fullscreen-triangle/sighthound/blob/HEAD/public/olympics/olympics_lane_correction.json) and [`public/olympics/race_analysis_20241114_020450.json`](https://github.com/fullscreen-triangle/sighthound/blob/HEAD/public/olympics/race_analysis_20241114_020450.json).
[^readme26]: Commit [`056d812`](https://github.com/fullscreen-triangle/sighthound/commit/056d812), 27 February 2026.
[^sent]: [`cynegeticus/src/positioning/gps_trajectory.py`](https://github.com/fullscreen-triangle/sighthound/blob/HEAD/cynegeticus/src/positioning/gps_trajectory.py), lines 110–223. The README writes general forms of the same coordinates (lines 163–198); the figures follow the code.
[^closure]: [`cynegeticus/src/weather/circular_validation.py`](https://github.com/fullscreen-triangle/sighthound/blob/HEAD/cynegeticus/src/weather/circular_validation.py) (the inverse map, lines 90–160) and its output [`validation/results/complete_circular_validation.json`](https://github.com/fullscreen-triangle/sighthound/blob/HEAD/validation/results/complete_circular_validation.json); the summary is [`validation/results/validation_summary.csv`](https://github.com/fullscreen-triangle/sighthound/blob/HEAD/validation/results/validation_summary.csv).
[^cascade]: [`cynegeticus/public/comprehensive_gps_multiprecision_20251013_053445.geojson`](https://github.com/fullscreen-triangle/sighthound/blob/HEAD/cynegeticus/public/comprehensive_gps_multiprecision_20251013_053445.geojson), 2,272 features.
[^tex]: [`docs/sighthound.tex`](https://github.com/fullscreen-triangle/sighthound/blob/HEAD/docs/sighthound.tex) (pseudorange solution, lines 186–205) and [`cynegeticus/publications/molecule-based-triangulation/cynegeticus-positioning-script.tex`](https://github.com/fullscreen-triangle/sighthound/blob/HEAD/cynegeticus/publications/molecule-based-triangulation/cynegeticus-positioning-script.tex).
[^moriarty]: [`moriarty/src/pages/index.js`](https://github.com/fullscreen-triangle/sighthound/blob/HEAD/moriarty/src/pages/index.js) and [`moriarty/src/pages/cynegeticus.js`](https://github.com/fullscreen-triangle/sighthound/blob/HEAD/moriarty/src/pages/cynegeticus.js).

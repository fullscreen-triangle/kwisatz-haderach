+++
title = "GeoDCAT geocoding and rotation"
tagline = "Tests where and when a recording was made."
division = "industry"
label = "Geodesy and media forensics"
field = "Geodesy and media forensics"
family = "recordings"
card = "Tests where and when a recording was made against grid hum, shadows and stars, publishing a time only when sensors that share nothing agree; star timings also measure day length."
dek = "An extension of geodcat-ap-plus-consumer asks whether an audio or video recording was made where and when its submitter says. Read in the other direction, the star clock it uses becomes an instrument for the length of the Earth's day, checked against tides computed from the orbits of the Moon and the Sun."
+++

A video file arrives with a claim attached: filmed here, at this time. The file's own clock is no help in checking it. A camera's timestamp is a setting, a phone's creation date survives or disappears with every upload, and a broadcast clip carries no clock at all. The geocoding extension of **geodcat-ap-plus-consumer**, written between 2 and 8 December 2026, turns the question round. It treats the instant of the recording's first frame as an unknown to be measured, and the device clock as the subject of the measurement, never a witness to it.[^subject]

What it measures with are the physical processes of the world that leave traces in sound and pictures and whose state at every instant is either recorded or computable. The electric grid's frequency wanders by tens of millihertz and is logged by its operator; a microphone near mains equipment hears the wander as hum. The sun's position is a matter of calculation for any place and instant; a vertical edge casts a shadow pointing away from it. The Earth turns under the stars at a rate known to parts in a billion; a camera fixed to the ground sees the turning. Each of these becomes a test, and the extension's whole design is about how the tests are chosen and how their answers are combined.

Its answer to the second question is a rule inherited from a different problem. The program geodcat-ap-plus-consumer began in October 2026 as a reader of sports-watch recordings. It decided how far a runner had gone in each ten seconds from satellite fixes, the watch's odometer, stride kinematics and several models of running. Every result there is a **band**, a closed interval, labelled with the set of physical sensors it consumed. A value is published only when two bands that rest on disjoint sensor sets overlap.[^origin] The geocoder applies exactly that rule to a new node, `first_frame`. And in its last days of construction the extension acquired a second use the race behind it never needed. Given a camera whose first frame is timed by a satellite-disciplined clock, the same star clock measures how far the Earth's rotation has drifted from atomic time. From that it measures the length of the day.

| Result | Value | Source |
|---|---|---|
| Apparent star places against the ERFA library | median 0.21″, largest 0.47″ (0.70″ with polar motion) | E7a |
| First-frame band from bearings read to 1″ | median 0.24 s | E7b |
| Short-period length-of-day variance explained by computed tides, 1962–2026 | 89.3 % | E8a |
| Smallest drift of a broken Earth-orientation record the tidal envelope declines | 5 ms per day (of those tested) | E8c |

The sprint book tells how these checks were brought to bear on one clip of the 2009 Berlin 100 m final. It also tells why the verdict there is `undecided`.[^sprint] This page takes the machinery apart on its own terms.

## A claim, expanded through a catalogue

A **claim** has two parts. One is a disk on the Earth, a World Geodetic System (WGS) 84 point and a radius in metres. The other is a window of Coordinated Universal Time (UTC) instants within which the first frame is said to fall. The extension's distinctive choice is where the tests for a claim come from. They are not a list in the code. They are whatever a catalogue of datasets says is available for that place and that time.[^catalogue]

The catalogue is written in **GeoDCAT-AP**, the geographic extension of the European application profile of the Data Catalog Vocabulary of the World Wide Web Consortium (W3C). A `dcat:Dataset` carries a spatial coverage (`dct:spatial`, a location with a geometry in well-known text or a bounding box) and a temporal coverage (`dct:temporal`, with a start and an end date). A dataset **covers** a claim when one of its geometries meets the claimed disk and its temporal coverage overlaps the window; a date given as an end includes its whole day. A covering dataset names what it records through `gdc:records`: a synchronous grid (with its nominal frequency), the sun, the Earth's rotation, aircraft, scheduled sources, the atmosphere. Each such **emitter** imprints **signatures** on the recording's channels, and each signature is read by a **system** that returns either a band or an outcome explaining why it could not.

Three systems run today:

| System | Emitter | Channel | Sensors of its band |
|---|---|---|---|
| hum | synchronous grid | audio | microphone |
| shadow bearing | sun | image | image sensor |
| star position | Earth's rotation | image | image sensor (`first_frame`); image sensor and clock (`ut1_minus_utc`) |

Five more signatures are declared in the schema and not yet run. They are flicker of mains lighting in the images, the length of a shadow, the Doppler-shifted tones of an aircraft, a scheduled event such as a time signal, and precipitation.[^systems]

Two design rules keep a run reproducible. **Nothing is fetched.** A distribution is read only from a local file whose `dct:conformsTo` names a format the program knows: a grid-frequency CSV, a star catalogue, an Earth-orientation record, an atmospheric length-of-day series. A remote distribution, or none, is not an error but an outcome, `dataset_gap`. And the two models the extension computes, the solar ephemeris and the model of the Earth's rotation, cover every claim. So a run is a deterministic function of the bytes it was given, and adding a dataset to the catalogue adds a test without a change to the code.

Every system ends in one of a closed set of outcomes:

| Outcome | Meaning |
|---|---|
| `band` | the instants that fit |
| `excluded` | the signature was read, and no instant of a span covering the whole window fits |
| `precondition_unmet` | the signature cannot be present (the sun is down, the hum does not behave as a grid's) |
| `no_signal` | it could be present and was not found |
| `unmeasured` | a supplied measurement is needed and was not given |
| `channel_absent`, `below_resolution`, `dataset_gap` | no such channel; too short or too coarse; no record covers the searched span |

Each system searches the window widened by `search_margin_s`, an hour by default, on both sides, so that a band near an edge of the claim is found whole and an exclusion means something.

## The rule every node obeys

Every system that runs hands the node `first_frame` a band, together with the sensors it consumed. The decision that combines them is the same one that decides a runner's distance, and the extension's manuscript states it as a definition followed by five propositions.[^decision]

Let a node have observational bands $B_1, \dots, B_n$ with sensor sets $S_1, \dots, S_n$, and possibly model-based bands that read no sensor at all. Join two observational bands when they overlap, closed intervals that merely touch counting as overlapping. The result is an **interval graph**. Its **maximal cliques**, the largest sets of bands that all overlap one another, are listed by a sweep over the $2n$ sorted endpoints in $O(n \log n)$. Walking along the time axis, a clique is complete each time a band ends after at least one band has begun.

A maximal clique $K$ is **corroborated** if it contains two members $i \neq j$ with

$$S_i \cap S_j = \emptyset .$$

If exactly one corroborated clique has the largest size, the node is **solved**, with value

$$V = \bigcap_{i \in K} B_i .$$

If there are no observational bands but at least one model-based band, the node is **assumed** and carries the hull of the model bands. Otherwise it is **undecided**, and carries the hull of the observational bands without publishing anything.

Every band then receives a role. Members of the chosen clique are *corroborating*. An observational band outside it is *declined*, and because a band outside a maximal clique cannot meet the clique's intersection, every declined band has a positive gap to the value. Its **margin** is that gap measured in half-widths,

$$m(B) = \frac{\operatorname{gap}(B, V)}{\operatorname{hw}(B) + \operatorname{hw}(V)},$$

so a declined band is a recorded outlier with a size attached, not a deleted one. A model band never enters the cliques and never narrows a value: it corroborates if it meets $V$ and is declined if it does not. In an undecided or assumed node every band is *open*.

The verdict on the claim follows. It is **consistent** when the node is solved and its value meets the claimed window. It is **contradicted** when the solved value is disjoint from the window, or when two systems with disjoint sensor sets each searched the whole window and found nothing (two `excluded` outcomes). It is **undecided** otherwise, including the case of a single system's exclusion. The README adds the sentence that bounds everything: a consistent verdict states only what the solved node supports; it does not attest that the recording is genuine.[^verdict]

```chart
{"caption": "The rule on eight synthetic nodes, re-computed by the book with the stated definition. Times in seconds after the start of a 600 s claimed window; the first frame is truly at 210 s (in case F, at 708 s, outside the claim). Click a **case** to see its bands: A solves at the intersection of three bands; B and C stay undecided, one with a single sensor, one with two systems on the same image sensor; D declines a second hum lag with a margin of 8.2 half-widths; E is case A moved 40 s, and it solves cleanly at the wrong instant; G shows a wide partner passing a narrow band's error; H has two corroborated cliques of equal size and decides nothing. Click **value, misses the truth** in the role bars to find the cases where the rule publishes an error.",
 "spec": {"version": "spectacular/v0", "data": {"url": "05-decision.csv"},
  "fields": {"low_s": {"type": "quantitative", "title": "seconds after the window opens"}, "high_s": {"type": "quantitative", "title": "end"},
             "case": {"type": "nominal"}, "band": {"type": "nominal"}, "system": {"type": "nominal"}, "sensors": {"type": "nominal"},
             "role": {"type": "nominal", "domain": ["corroborating", "declined", "open", "value, holds the truth", "value, misses the truth"]},
             "status": {"type": "nominal", "domain": ["solved", "undecided"]},
             "verdict": {"type": "nominal", "domain": ["consistent", "contradicted", "undecided"]}},
  "layout": {"columns": 3},
  "views": [
   {"id": "iv", "type": "interval", "title": "Bands of each node", "low": "low_s", "high": "high_s", "label": "case", "color": "role", "height": 420, "span": 3},
   {"id": "case", "type": "bars", "title": "Case", "field": "case"},
   {"id": "role", "type": "bars", "title": "Role", "field": "role"},
   {"id": "ver", "type": "bars", "title": "Verdict", "field": "verdict", "color": "status"}]}}
```

### Five properties, and what they rule out

The manuscript proves five properties of the rule. Each is short, and together they say exactly what a published value is worth.

**Containment.** A solved value $V$ contains the true value $x$ if and only if every member of the chosen clique contains $x$. The proof is one line: $x \in \bigcap_{i\in K} B_i$ exactly when $x \in B_i$ for every $i \in K$. A solved value is therefore at most as reliable as the least reliable member of its clique. Corroboration quantifies *existentially* over pairs (one disjoint pair admits the clique) while the value quantifies *universally* over members (every member narrows it, including members that share all their sensors with another).

**Duplicates.** Adding a copy of a band $B_i$ with the same sensor set leaves the intersection of every clique unchanged, since $B_i \cap B_i = B_i$. The copy corroborates nothing $B_i$ does not, since a non-empty sensor set is never disjoint from itself. It does increase by one the size of every clique containing $B_i$, and so can change which corroborated clique is largest. Intersection is idempotent; a duplicated band cannot narrow a value.

**Common shift.** If every observational band is moved by the same error $e$, the status, the chosen clique and the roles are unchanged and the value moves by $e$. Overlap depends only on differences of midpoints and on half-widths, which a common shift leaves alone. Case E in the figure is this proposition. A grid record logged in the wrong time zone, a star catalogue at the wrong epoch, any clock common to every system: the rule solves at the wrong value, confidently. Corroboration detects *disagreement*, and a common error produces none.

**Detection by a partner.** For a clique of two bands $A$ and $B$ with disjoint sensors, the pair is refused only if

$$|\operatorname{mid} A - \operatorname{mid} B| > \operatorname{hw} A + \operatorname{hw} B .$$

If $B$ is centred on the truth, an error of $A$ up to $\operatorname{hw}A + \operatorname{hw}B$ is accepted, and it puts the truth outside $V$ whenever it exceeds $\operatorname{hw}A$. Case G: a narrow hum band 33 s off is admitted because its partner, a shadow band, is 140 s wide. A narrow member is checked by a wide partner only for errors larger than the partner's half-width.

**Empty sensor sets.** The empty set is disjoint from every sensor set, including itself, so a band that names no sensor corroborates anything it overlaps. The program avoids producing such bands; the proposition is there so that the configuration cannot do it by accident without the consequence being written down.

```aside Why intersect rather than multiply
The rule intersects bands; it does not multiply likelihoods. The manuscript's discussion gives the reason in terms of the literature on combining evidence. Products of evidence are valid under a sequential condition on conditional expectations, and under arbitrary dependence the admissible way to merge is essentially the arithmetic mean (Vovk and Wang, 2021). Intersection has its own hazard, common-mode error, under which agreement narrows a value without adding information. The sensor-set condition is a proxy for independence of the errors the bands do not model: two members that name no common sensor. Where that proxy holds, the rule refuses disagreeing pairs; where it fails (two satellite receivers on one runner sharing the same sky), it refuses nothing, and the manuscript says so.[^discussion]
```

A consequence matters for everything that follows. The device clock of the recording is not counted as a sensor of any system. Every band about `first_frame` depends on the recording's time base, since the offsets of hum frames and shadow readings are measured on it, but the clock is the thing being measured. Counting it as a shared sensor would make every pair of bands dependent and the node unsolvable by construction. Counting it as no sensor at all is correct for `first_frame`. For the second node the star system solves, below, the clock enters the sensor set, and the consequence is measured.

## Three clocks

### Hum against a grid record

A synchronous grid's frequency wanders as load and generation fall out of balance and its control loops pull it back. The sprint book's chapters on the grid derive the wander and show why it is a clock.[^grid] The extension's audio crate, **gdc-imprints**, reads the hum track from the audio alone. It reads the harmonic of 50 or 60 Hz that carries hum, frame by frame (4 s frames, 1 s hop, harmonics 1 to 4), and whether the track behaves as a grid's. A track that does not behave like a grid (a loop's line spectrum, noise) is reported as `no_signal` or `precondition_unmet` before any record is consulted, and a track at the other nominal frequency is `excluded`.[^imprints]

A surviving track is slid along the operator's record. For every candidate lag $\tau$ on a 0.5 s grid over the searched span, the record is averaged over each analysis frame with the same Hann weights the reader used. Residuals $r_i = f_i - \bar f_\text{ref}(\tau + t_i)$ are then formed, with $b$ their median. The lag **fits** when three tests pass, the first on the root mean square (RMS) of the residuals:

$$\operatorname{RMS}(r_i - b) \le \hat\sigma\sqrt{1 + a\sqrt{2/m}} + h, \qquad \#\{|r_i - b| \le c\,\hat\sigma + h\} \ge q\,n, \qquad |b| \le f_0\,\kappa + 1.25\,a\,\hat\sigma/\sqrt{m} + h .$$

The first is a $\chi^2$ test of the residuals against the track's own frame noise. For $m$ independent frames the mean square of standard normal residuals has standard deviation $\sqrt{2/m}$, and $a = 3$ allows three of them. The second requires 90 % of frames ($q = 0.9$) to lie within three frame noises ($c = 3$). The third tests the median against zero, allowing for the audio sample clock's tolerance ($\kappa = 100$ ppm of the nominal frequency $f_0$), the median's own uncertainty and the record's half-width $h$.[^hum]

The frame noise $\hat\sigma$ is estimated from the track itself, with a device worth stating. Frames one frame length $L$ apart share no samples, so their mean square difference is

$$D(L) = 2\sigma^2 + g(L),$$

where $g$ is the grid's own change over the lag. Over seconds that change grows linearly in $L$, so $D(2L) = 2\sigma^2 + 2g(L)$, and subtracting,

$$\hat\sigma^2 = D(L) - \tfrac12 D(2L).$$

The track measures its own noise without being told what the grid did. The band is then the hull of fitting lags the track cannot tell from the best one. The lags it cannot tell apart are those whose mean square exceeds the best fitting lag's by at most $(e\hat\sigma)^2/m$, a $\Delta\chi^2$ of $e^2 = 9$. The hull is widened by half a lag step and by 0.1 s for the offset between the audio's start and the first frame. Separate runs of fitting lags are counted and reported, because a track that varies less than its tolerance fits every flat stretch of the record, and its band says so by its width. The sprint book re-computes this matching on synthetic grids and shows how short clips fail it.[^ch17]

### A shadow, which can only refute

A vertical edge casts a shadow at bearing $A_\odot + 180°$, where $A_\odot$ is the sun's azimuth. An analyst reads such bearings from the images at stated offsets after the first frame (`--shadow AT:LO..HI`). A candidate instant on a 10 s grid fits when the sun stands at least 3° above the horizon and its azimuth plus 180° lies in the read band. That band is widened by 0.1° for the ephemeris and the claimed radius. The solar position is the National Oceanic and Atmospheric Administration (NOAA) Solar Calculator's algorithm after Meeus, with its refraction correction. Without bearings the outcome is `precondition_unmet` when the sun is down throughout the window and `unmeasured` otherwise.[^shadow]

A shadow bearing never decides a place: moving a kilometre turns the sun's bearing by about a hundredth of a degree. And it decides a time only in the negative direction. The same sun casts nearly the same shadow at the same hour the next day, because the declination changes by less than half a degree a day. A consistent shadow shows only that the sun *could* have cast it.[^ch18]

### Stars, and the equation that ties time to place

When the sun is down the stars give a better clock. An analyst identifies catalogue stars in the images and reads their azimuth against a reference of known direction (a surveyed landmark) and their elevation against the horizontal: `--star AT:NAME:az=LO..HI,el=LO..HI`. Universal Time (UT1) is the time scale of the Earth's actual rotation. For every candidate instant $u$ of the first frame on UT1, on a 0.02 s grid, each reading at offset $a$ is tested against the star's apparent place.[^stars]

The apparent place is computed *of date*. The catalogue position, in the International Celestial Reference System (ICRS) with proper motion as Hipparcos and Gaia give it, is moved by proper motion to the epoch. It is precessed with the International Astronomical Union (IAU) 1976 model, nutated with the ten largest terms of the IAU 1980 series, and displaced by annual aberration. With Greenwich apparent sidereal time (GAST), the hour angle is

$$h = \mathrm{GAST}(u + a) + \lambda - \alpha,$$

where GAST, Greenwich apparent sidereal time, is the IAU 1982 mean sidereal time plus the equation of the equinoxes, $\lambda$ is the east longitude and $\alpha$ the star's apparent right ascension. Spherical trigonometry turns $h$, the declination $\delta$ and the latitude $\varphi$ into elevation and azimuth:

$$\sin e = \sin\varphi\,\sin\delta + \cos\varphi\,\cos\delta\,\cos h, \qquad \tan A = \frac{\sin h}{\cos h\,\sin\varphi - \tan\delta\,\cos\varphi} .$$

The reading fits when the azimuth lies in the read band widened by $\eta/\cos e$, since an angle $\eta$ on the sky near elevation $e$ spans $\eta/\cos e$ of azimuth. It also requires the refracted elevation to lie in the band widened by $\eta + \rho R$, with $R$ the refraction at the configured pressure and temperature and $\rho = 0.03$ its relative uncertainty. The model half-width is

$$\eta = \eta_0 + \frac{r}{R_\oplus}, \qquad \eta_0 = 1'',$$

where $r/R_\oplus$ is the claim's radius expressed as an angle at the Earth's centre. The 1″ covers what the model neglects: the rest of the nutation series, the offset between the ICRS and the frame of the Fifth Fundamental Catalogue (FK5), parallax, diurnal aberration and polar motion. Stars below 10° are not used, because refraction there is too uncertain. The unit tests reproduce the worked examples of Meeus's *Astronomical Algorithms* (chapters 12, 16, 21 to 23).

The hull of fitting UT1 instants becomes the `first_frame` band after subtracting UT1 − UTC. That difference is taken from an Earth-orientation record if the catalogue holds one, and otherwise from the bound UTC itself keeps. Leap seconds are inserted so that $|\mathrm{UT1} - \mathrm{UTC}| < 0.9$ s.

The proposition at the centre of this system is stated in the manuscript as **Time and longitude**. Star bearings depend on the UT1 instant $u$ and the longitude $\lambda$ only through the sum $\mathrm{GAST}(u) + \lambda$.[^tl] The proof is in the equations above. The apparent place depends on Terrestrial Time, which an error of seconds in UT1 changes negligibly, and the horizontal coordinates depend on $u$ and $\lambda$ only through $h$. Moving the camera east by $\Delta\lambda$ does to every star exactly what waiting $\Delta\lambda/\omega$ seconds does, with $\omega = 15.041''$ per second of UT1, the rate of GAST. A longitude error is a time error, and a claim whose place is known only to within $r$ metres puts a floor under any star clock:

$$\Delta t = \frac{r}{R_\oplus\,\omega\,\cos\varphi} .$$

The floor is 2.2 ms per metre on the equator. It grows towards the poles as circles of latitude shrink: a 150 m claim at 52.5° north cannot be timed by the stars to better than 0.53 s however good the bearings. The manuscript's sentence for this is that celestial positioning and the measurement of the Earth's rotation are the same equation read in two directions: a known place gives time, and a known time gives place.

```chart
{"caption": "The floor a claim's radius puts under any time read from star bearings, r / (R ω cos φ), against latitude, for four radii (log scale: −2 is 10 ms, 0 is one second). Click **1 m** in the radius bars: a surveyed tripod has a floor of a few milliseconds almost everywhere. Click **150 m**: the radius of a stadium claim costs half a second at mid-latitudes. Brush latitudes beyond 70° in the histogram: the floor rises steeply as the circle of latitude shrinks. Computed from the stated formula.",
 "spec": {"version": "spectacular/v0", "data": {"url": "05-time-longitude.csv"},
  "fields": {"latitude_deg": {"type": "quantitative", "title": "latitude (°)"}, "log10_floor_s": {"type": "quantitative", "title": "log₁₀ floor (s)"},
             "floor_s": {"type": "quantitative", "title": "floor (s)"},
             "radius": {"type": "nominal", "title": "claim radius", "domain": ["1 m", "10 m", "150 m", "1000 m"]}},
  "layout": {"columns": 2},
  "views": [
   {"id": "f", "type": "scatter", "title": "Time floor against latitude", "x": "latitude_deg", "y": "log10_floor_s", "color": "radius", "pointSize": 2.5, "height": 320, "span": 2},
   {"id": "r", "type": "bars", "title": "Claim radius", "field": "radius"},
   {"id": "lat", "type": "histogram", "title": "Latitude", "field": "latitude_deg", "bins": 34}]}}
```

## How precise a star clock is: experiment E7

E7 and E8 share a synthetic Earth: UT1 − UTC is 0.100 s at the start of 2026 and the planet turns with an excess length of day of 1 ms plus the zonal tides. A recording is made from a tripod at 47° N, 8° E with a claimed radius of 1 m. It sees four catalogue stars, placed by hour angle around the local sidereal time, one read at each of 0, 20, 40 and 60 s after the first frame. Each bearing is the true azimuth or refracted elevation plus a Gaussian error of standard deviation $\sigma$, reported as a band of half-width $h = 2\sigma$. The first frame is timed to ±10 ms by the device clock.[^e7]

The bearings are computed with the program's own apparent-place model, so most of E7 tests the search, the bands and the decision rather than the astronomy. **E7a** tests the astronomy separately. The test drew 1,000 cases, each with a random star (proper motions up to 500 milliarcseconds a year), a random instant between 2000 and 2025 and a random site between 60° south and 70° north. In each, the program's direction was compared with the routine `atco13` of Essential Routines for Fundamental Astronomy (ERFA). ERFA is the open implementation of the IAU's Standards of Fundamental Astronomy, and uses the IAU 2006/2000A precession–nutation model with light deflection and both aberrations. Without polar motion, the program's direction lay within 0.47″ of ERFA's, with a median of 0.21″ and a 99th percentile of 0.34″. With a polar motion of (0.15″, 0.35″) applied in ERFA and not in the program, the largest separation was 0.70″, the median 0.37″. Both are inside $\eta_0 = 1''$.

**E7b** asked how wide the bands are. One hundred recordings on random nights of 2026 for each bearing half-width $h$ from 0.3″ to 30″:

| Bearing half-width | `first_frame` median width | contains the truth | `ut1_minus_utc` median width | contains the truth |
|---|---|---|---|---|
| 0.3″ | 0.18 s | 100 % | 0.20 s | 100 % |
| 1″ | 0.24 s | 100 % | 0.26 s | 100 % |
| 3″ | 0.42 s | 99 % | 0.44 s | 100 % |
| 10″ | 0.80 s | 90 % | 0.82 s | 91 % |
| 30″ | 1.72 s | 85 % (95 recordings yield a band) | 1.38 s | 86 % |

The widths follow a simple argument. A star's bearing, widened, spans an angle of $2(h + \eta_0)$; the sky crosses that angle in $2(h + \eta_0)/\omega$ seconds at most. Four stars and two coordinates intersect to something slightly narrower. At 1″ the estimate is 0.27 s and the median 0.24 s. The coverage column says where the declared widening stops being enough. Up to 3″ the extra 1″ of $\eta_0$ absorbs the tails of the bearing errors (a band of half-width $2\sigma$ misses about 5 % of the time; the widening restores the rest). At 10″ and 30″ it is a small addition to a large error, and 10 to 15 % of bands miss.

```chart
{"caption": "E7b: median band width against the half-width of the bearings (log axis: 0 is 1″, 1 is 10″), for both nodes, with the manuscript's approximation 2(h + η₀)/ω as a curve. Brush the right-hand end: above 3″ the measured widths fall below the curve and coverage drops to 90 and 85 %. Click a **series** to isolate it; the histogram shows the coverage of the measured points. Measured values from the experiment's results file; the curve is the stated formula.",
 "spec": {"version": "spectacular/v0", "data": {"url": "05-e7b.csv"},
  "fields": {"log10_half_width": {"type": "quantitative", "title": "log₁₀ bearing half-width (arcsec)"}, "median_width_s": {"type": "quantitative", "title": "band width (s)"},
             "contains_pct": {"type": "quantitative", "title": "bands holding the truth (%)"},
             "series": {"type": "nominal", "domain": ["E7b first_frame", "E7b ut1_minus_utc", "2(h + η0)/ω"]}},
  "layout": {"columns": 2},
  "views": [
   {"id": "w", "type": "scatter", "title": "Band width against bearing precision", "x": "log10_half_width", "y": "median_width_s", "color": "series", "pointSize": 4, "height": 320, "span": 2},
   {"id": "s", "type": "bars", "title": "Series", "field": "series"},
   {"id": "c", "type": "histogram", "title": "Coverage of the measured bands", "field": "contains_pct", "bins": 20}]}}
```

## The second node: a camera that also knows the time

Suppose the first frame is also timed by an **atomic-traceable clock**, a camera disciplined by satellite time or synchronised over a network, to a band $F$ of UTC. Then the star system solves a second node, `ut1_minus_utc`. It is the hull of fitting UT1 instants less $F$, restricted to instants within 0.9 s of $F$. It does not enter the verdict on the claim. It is a measurement of the Earth.[^node2]

Its sensor set is the image sensor **and** the clock. That is not a formality, and E7c shows why. One hundred recordings at $h = 1''$ were made for each of seven errors of the camera's clock:

| Clock error | Band holds the truth | Band misses it | Recording excluded |
|---|---|---|---|
| 0 s | 100 | 0 | 0 |
| 0.1 s | 80 | 20 | 0 |
| 0.3 s | 0 | 100 | 0 |
| 0.5 s | 0 | 100 | 0 |
| 0.8 s | 0 | 97 | 3 |
| 1.2 s | 0 | 0 | 100 |
| 1.6 s | 0 | 0 | 100 |

Between 0.3 and 0.8 s nearly every band is reported and wrong. The stars fix UT1; the clock's error goes straight into UT1 − UTC; and as long as the sum stays inside the ±0.9 s that UTC permits, nothing in the recording can tell. Only beyond about 0.9 s (the synthetic Earth's own 0.1 s plus the clock error) does no instant fit and the recording is excluded. The manuscript draws the conclusion without hedging. A single camera cannot detect an error of its own clock that keeps UT1 − UTC within the bound.[^e7] The rule's answer is the one it always gives: a second, independent clock, or a record.

```chart
{"caption": "E7c: what one camera reports about UT1 − UTC when its own clock is wrong, 100 recordings per clock error. The rows are rebuilt from the published counts, one per recording. Click **band misses the truth**: from 0.3 to 0.8 s every recording returns a confident, wrong band. Click **recording excluded**: exclusions appear only when the clock's error pushes UT1 − UTC past the 0.9 s bound. Click **0.1 s** in the clock-error bars: one band in five already misses.",
 "spec": {"version": "spectacular/v0", "data": {"url": "05-e7c.csv"},
  "fields": {"clock_error": {"type": "nominal", "title": "error of the camera clock", "domain": ["0.0 s", "0.1 s", "0.3 s", "0.5 s", "0.8 s", "1.2 s", "1.6 s"]},
             "outcome": {"type": "nominal", "domain": ["band holds the truth", "band misses the truth", "recording excluded"]},
             "clock_error_s": {"type": "quantitative"}, "recording": {"type": "quantitative"}},
  "layout": {"columns": 2},
  "views": [
   {"id": "ce", "type": "bars", "title": "Outcome by clock error", "field": "clock_error", "color": "outcome", "height": 300, "span": 2},
   {"id": "o", "type": "bars", "title": "Outcome", "field": "outcome"},
   {"id": "e", "type": "histogram", "title": "Clock error (s)", "field": "clock_error_s", "bins": 32}]}}
```

## Reading the Earth's rotation

The length of a day is not 86,400 s. The International System of Units (SI) second is defined by caesium, and atomic time runs evenly. The Earth turns once relative to the sun in a mean solar day whose length, in SI seconds, exceeds 86,400 by a few milliseconds and changes over days to centuries. The Moon's tides brake the rotation over millennia; the liquid core exchanges angular momentum with the mantle over decades; the atmosphere and oceans move angular momentum back and forth over seasons and weeks.[^lodbg]

UT1 is the time defined by the rotation angle itself. UTC is atomic time with leap seconds inserted so that UT1 − UTC stays within 0.9 s. The two are tied to the length of day (LOD) by a derivative. In one day of atomic time the Earth completes $86\,400/\mathrm{LOD}$ of a turn, so UT1 advances by $86\,400^2/\mathrm{LOD}$ seconds while UTC advances by 86,400. Per day,

$$\frac{\mathrm{d}(\mathrm{UT1} - \mathrm{UTC})}{\mathrm{d}t} = 86\,400\left(\frac{86\,400}{\mathrm{LOD}} - 1\right) \approx -(\mathrm{LOD} - 86\,400\ \mathrm{s}),$$

to first order in the excess. A day 1 ms too long makes UT1 fall behind UTC by 1 ms a day. Measure UT1 − UTC on two nights and the excess length of day between them is its difference over the interval, with the sign reversed.

### Merging nights

The command `rotation` takes many recordings' `ut1_minus_utc` solutions and does exactly that, under the same rule as everything else.[^rotation] It groups solutions into **nights** of at most 12 hours. Each solution is widened by the drift UT1 − UTC can make between its own instant and the night's middle. That drift is at most $|\mathrm{LOD} - 86\,400\ \mathrm{s}|$, which is declared as 5 ms a day. The record of the International Earth Rotation and Reference Systems Service (IERS) ranges from −1.65 to +4.36 ms between 1962 and 2026. The IERS Earth-orientation record, when the catalogue holds one, is added as one more member whose sensor set is the record's own identifier. Each night is then decided by the rule. Two cameras with their own clocks, or one camera and the record, corroborate a value, and a camera whose clock is off becomes a declined band with its margin. Between consecutive solved nights $a$ and $b$, in interval arithmetic,

$$\mathrm{LOD} - 86\,400\ \mathrm{s} = -\frac{V_b - V_a - L_{ab}}{t_b - t_a},$$

with $L_{ab}$ the leap seconds inserted between them. Interval subtraction is what makes the result honest: the width of $V_b - V_a$ is the *sum* of the two nights' widths, so a day-length band is

$$w_\text{LOD} = \frac{w_a + w_b}{t_b - t_a}.$$

**E8b** merged four months of nights (15 nights two days apart in each month, each between 20:00 and 21:00 UTC, cameras one minute apart, bearings at $h = 1''$, exact clocks):

| Members per night | Nights solved | Median night | Median day-length band | Day lengths holding the truth |
|---|---|---|---|---|
| 2 cameras | 60 of 60 | 0.24 s | 231 ms | 56 of 56 |
| 3 cameras | 60 of 60 | 0.22 s | 220 ms | 56 of 56 |
| 4 cameras | 60 of 60 | 0.22 s | 212 ms | 56 of 56 |
| 1 camera and the record | 60 of 60 | 0.2 ms | 0.20 ms | 56 of 56 |
| 2 cameras and the record | 60 of 60 | 0.2 ms | 0.20 ms | 56 of 56 |

Every band held the truth, and with cameras alone every band was useless for the purpose: a day-length band 231 ms wide measuring a 1 ms effect is about two hundred times too coarse. Adding cameras barely helps, and the README explains why: bands intersect rather than average, so cameras of equal quality confirm one another and the record but do not narrow below a single camera's band. Four equally good measurements of a quantity give a quarter of the variance under averaging. Under intersection they give the overlap of four bands that each contain the truth, which is not much narrower than one. That is the price of a rule that does not assume the errors are independent.

The spacing of the nights is the lever that remains. With a night 0.22 s wide, a 1 ms excess exceeds the combined width of two nights only when they are more than $2 \times 0.22/0.001 = 440$ days apart. Over that span the excess itself changes. With the record as a member, nights are 0.2 ms wide and two days suffice.

```chart
{"caption": "The width of a day-length band from two nights, (w_a + w_b)/(t_b − t_a), against their spacing in days (both axes log₁₀: 2 on the spacing axis is 100 days; 0 on the width axis is 1 ms). Night widths are E8b's medians. Click **narrower than 1 ms**: cameras alone get there only beyond about 440 days; a camera with the record is there at a spacing of one day. Click a **members** bar to isolate one line. Computed from the stated interval arithmetic.",
 "spec": {"version": "spectacular/v0", "data": {"url": "05-night-spacing.csv"},
  "fields": {"log10_spacing_days": {"type": "quantitative", "title": "log₁₀ spacing of the nights (days)"}, "log10_width_ms": {"type": "quantitative", "title": "log₁₀ day-length band (ms)"},
             "members": {"type": "nominal", "domain": ["two cameras (night 0.24 s)", "four cameras (night 0.22 s)", "a camera and the record (night 0.2 ms)"]},
             "resolves_1ms": {"type": "nominal", "title": "band width", "domain": ["1 ms or wider", "narrower than 1 ms"]}},
  "layout": {"columns": 2},
  "views": [
   {"id": "w", "type": "scatter", "title": "Day-length band against spacing", "x": "log10_spacing_days", "y": "log10_width_ms", "color": "members", "pointSize": 2.5, "height": 320, "span": 2},
   {"id": "m", "type": "bars", "title": "Members of each night", "field": "members"},
   {"id": "r", "type": "bars", "title": "Resolves a 1 ms excess?", "field": "resolves_1ms"}]}}
```

## What can be computed is taken out

A measured day length mixes causes. Some of them need no measurement. The Moon and the Sun raise tides not only in the oceans but in the solid Earth. The part of the tidal potential that is symmetric about the axis, the **zonal** part, periodically flattens and rounds the planet. Flattening increases the polar moment of inertia $C$; angular momentum $C\omega$ is conserved over these periods; so the rotation slows as $C$ grows. To first order,

$$\frac{\Delta\mathrm{LOD}}{\mathrm{LOD}} = -\frac{\Delta\omega}{\omega} = \frac{\Delta C}{C}.$$

The periods are those of the lunar and solar orbits: a fortnight (13.66 days), a month (27.55 days), half a year, a year, and the 18.6-year cycle of the Moon's nodes. The extension computes their effect with **62 terms** from Table 8.1 of the IERS Conventions (2010). The table combines the elastic body tide of Yoder and colleagues (1981), the inelastic body tide of Wahr and Bergen (1986) and the ocean tides of Kantha and colleagues (1998). Its `tides.rs` is a translation of the IERS routine `RG_ZONT2`. The routine's test case gives a tidal UT1 of 79.833 ms and a tidal length of day of 0.0504 ms at the test instant. The extension's unit tests reproduce it, matched to $2\times10^{-17}$ s.[^tides] The book's port of the same table, used for the figures below, reproduces the test case to the same digits.

Each term has the form

$$Z_k(t) = s_k \sin\Theta_k + c_k \cos\Theta_k, \qquad \Theta_k = n_{k,1}\,l + n_{k,2}\,l' + n_{k,3}\,F + n_{k,4}\,D + n_{k,5}\,\Omega,$$

in the five **Delaunay arguments**, each a polynomial in time (IERS Conventions Eq. 5.43). They are the Moon's mean anomaly $l$, the Sun's mean anomaly $l'$ and the Moon's argument of latitude $F$. The other two are the mean elongation of the Moon from the Sun $D$ and the longitude of the Moon's ascending node $\Omega$. The length of day follows from the derivative, $\Delta\mathrm{LOD} = -\mathrm{d}Z/\mathrm{d}t$ per day. A term of period $P$ days and amplitude $A$ in UT1 therefore has amplitude $2\pi A/P$ in the length of day. That one relation explains the shape of the table. Compare the 18.6-year nodal term with the fortnightly term ($2F + 2\Omega$, 13.66 days). In the length of day the nodal term gives only 0.15 ms and the fortnightly 0.36 ms, the largest of all. In UT1 the nodal term amounts to 162 ms and the fortnightly to 0.79 ms. Over the span of nights a camera can merge, the fortnightly and monthly terms are what matter.

```chart
{"caption": "The 62 terms of the zonal-tide series (IERS Conventions 2010, Table 8.1): each term's period (log₁₀ days: 1.14 is 13.7 days, 2.56 a year, 3.83 the 18.6-year nodal cycle) against its amplitude in the length of day, and in UT1 below. Click **fortnightly** and **monthly** in the group bars: a handful of terms near 13.7 and 27.6 days carry most of the short-period effect on the day's length. Click **9.3 and 18.6 years**: the largest term in UT1 (162 ms) is among the smallest in the length of day. Brush the period histogram to compare any range. Computed from the table.",
 "spec": {"version": "spectacular/v0", "data": {"url": "05-tide-terms.csv"},
  "fields": {"log10_period_days": {"type": "quantitative", "title": "log₁₀ period (days)"}, "lod_amplitude_ms": {"type": "quantitative", "title": "amplitude in the length of day (ms)"},
             "ut1_amplitude_ms": {"type": "quantitative", "title": "amplitude in UT1 (ms)"}, "period_days": {"type": "quantitative"},
             "group": {"type": "nominal", "domain": ["shorter than 10 days", "fortnightly (9–20 days)", "monthly (20–40 days)", "semi-annual and longer", "annual", "9.3 and 18.6 years"]},
             "term": {"type": "nominal"}},
  "layout": {"columns": 2},
  "views": [
   {"id": "lod", "type": "scatter", "title": "Length of day", "x": "log10_period_days", "y": "lod_amplitude_ms", "color": "group", "pointSize": 5, "height": 280},
   {"id": "ut1", "type": "scatter", "title": "UT1", "x": "log10_period_days", "y": "ut1_amplitude_ms", "color": "group", "pointSize": 5, "height": 280},
   {"id": "g", "type": "bars", "title": "Group", "field": "group"},
   {"id": "p", "type": "histogram", "title": "Period", "field": "log10_period_days", "bins": 40}]}}
```

```chart
{"caption": "The zonal tides through 2026, every six hours: their effect on the length of day (top) and on UT1 (bottom), in total and for three groups of terms. Click **fortnightly** in the bars: the beat of 13.66 and 13.63 days carries most of the swing of ±0.9 ms. Add **monthly**: a 27.55-day term rides on it. Brush a fortnight on the top scatter to see the same days in UT1, where the long-period terms dominate and the short ones are ripples. Computed with the book's port of the system's tide routine.",
 "spec": {"version": "spectacular/v0", "data": {"url": "05-tides-2026.csv"},
  "fields": {"day_of_2026": {"type": "quantitative", "title": "day of 2026"}, "dlod_ms": {"type": "quantitative", "title": "tidal change of the length of day (ms)"},
             "dut1_ms": {"type": "quantitative", "title": "tidal effect on UT1 (ms)"},
             "terms": {"type": "nominal", "domain": ["all 62 terms", "fortnightly (9–20 days)", "monthly (20–40 days)", "shorter than 10 days"]}},
  "layout": {"columns": 2},
  "views": [
   {"id": "lod", "type": "scatter", "title": "Length of day", "x": "day_of_2026", "y": "dlod_ms", "color": "terms", "pointSize": 1.4, "height": 280, "span": 2},
   {"id": "ut1", "type": "scatter", "title": "UT1", "x": "day_of_2026", "y": "dut1_ms", "color": "terms", "pointSize": 1.4, "height": 220, "span": 2},
   {"id": "t", "type": "bars", "title": "Terms", "field": "terms"},
   {"id": "h", "type": "histogram", "title": "Tidal change of the length of day", "field": "dlod_ms", "bins": 50}]}}
```

Over an interval from $t_a$ to $t_b$, the tides' mean contribution to the excess length of day is exactly

$$\overline{\Delta\mathrm{LOD}}_\text{tides} = -\frac{Z(t_b) - Z(t_a)}{t_b - t_a},$$

which is precisely what a measurement of UT1 − UTC at the two instants would read of them. `rotation` lists that mean, and the mean of a supplied atmospheric angular-momentum series when one covers the interval, as **explained** parts of each measured day. It reports the **residual**: the measured band less every explained part, the share only observation supplies. The Earth-orientation record itself is interpolated with $Z$ removed and restored afterwards, as the IERS does for its regularised series, so that a daily record does not smear a fortnightly wave.

**E8a** asked how much the computed tides explain of the real Earth. The comparison used the public IERS series of Earth Orientation Parameters (EOP), EOP 20 C04, from 1 January 1962 to 7 November 2026, 23,687 days. Both series were reduced by their centred 35-day running mean to isolate periods shorter than about a month. The tides explain **89.3 %** of the variance of the observed length of day at those periods (88.5 % since 2000), with a correlation of 0.945. The standard deviation falls from 0.316 ms observed to 0.104 ms after the tides. Over the whole record the excess length of day ranges from −1.65 to +4.36 ms and, less the tides, from −1.05 ms (14 July 2020) to +3.76 ms (10 November 1971).[^e8]

## A check that reads no sensor

Those two extremes became a bound, and the bound became an independent check. The **tidal envelope** for an interval is the tides' mean over it plus a declared band $[-1.5, 4.5]$ ms for everything the tides do not explain, chosen to contain the observed extremes. It reads no camera, no clock and no record, so its sensor set is disjoint from every measured band's. In the rule's terms it is a model-based band: it never narrows the measured day length, and it corroborates a day it meets and declines a day it misses.[^envelope]

The power of such a check is given by the detection proposition, and **E8c** measured it. One camera was merged with the record, and from the eighth night of each month the record was made to run fast by 0, 1, 2, 5, 10 or 30 ms a day:

| Record runs fast by | Nights solved after the break | Day lengths declined by the envelope | Day lengths holding the truth |
|---|---|---|---|
| 0 ms per day | 32 of 32 | 0 of 28 | 28 of 28 |
| 1 ms per day | 32 of 32 | 0 of 28 | 0 of 28 |
| 2 ms per day | 32 of 32 | 0 of 28 | 0 of 28 |
| 5 ms per day | 32 of 32 | 28 of 28 | 0 of 28 |
| 10 ms per day | 29 of 32 | 25 of 25 | 0 of 25 |
| 30 ms per day | 11 of 32 | 7 of 7 | 0 of 7 |

At 1 and 2 ms a day every night is solved with the record's value, every value and day length is wrong, and nothing notices. The measured excess, 1 ms plus the drift, stays inside the envelope's upper bound of 4.5 ms above the tides. From 5 ms a day the envelope declines every day after the break. The cameras never decline the record. The record is the narrowest member, a thousand times narrower than a camera's 0.22 s night. By the detection proposition, a wide partner checks a narrow member only for errors larger than its own half-width. At 10 and 30 ms a day the accumulated drift eventually leaves the camera's band. The two members then disagree, the night has no corroborated clique, and it becomes undecided (91 % and 34 % of nights stay solved).

```chart
{"caption": "The book's re-computation of the envelope test over the 56 two-day spans of E8's four months (2026), for a record that runs fast by 0 to 30 ms a day: the measured excess (1 ms + the tides' mean + the drift, ±0.1 ms) against the drift, coloured by the envelope's role. Brush the drift between 3 and 4 ms a day: the envelope switches from corroborating to declining at 3.6 ms a day, the drift that carries 1 ms past its 4.5 ms bound. The tides' mean (bottom) shifts each span's envelope by up to ±0.8 ms, but the switch does not move, because the drift adds to the measurement and the envelope moves with the tides. Click **declined** to see every span it catches.",
 "spec": {"version": "spectacular/v0", "data": {"url": "05-envelope.csv"},
  "fields": {"rate_ms_per_day": {"type": "quantitative", "title": "record runs fast by (ms per day)"}, "measured_ms": {"type": "quantitative", "title": "measured excess length of day (ms)"},
             "start_day": {"type": "quantitative", "title": "day of 2026"}, "tides_mean_ms": {"type": "quantitative", "title": "tides' mean over the span (ms)"},
             "envelope_role": {"type": "nominal", "title": "envelope", "domain": ["corroborating", "declined"]},
             "month": {"type": "nominal"}, "day_length": {"type": "nominal", "domain": ["holds the truth", "wrong"]}},
  "layout": {"columns": 2},
  "views": [
   {"id": "m", "type": "scatter", "title": "Measured excess against the record's drift", "x": "rate_ms_per_day", "y": "measured_ms", "color": "envelope_role", "pointSize": 1.6, "height": 320, "span": 2},
   {"id": "t", "type": "scatter", "title": "Tides' mean over each span", "x": "start_day", "y": "tides_mean_ms", "color": "month", "pointSize": 3, "height": 200, "span": 2},
   {"id": "role", "type": "bars", "title": "Envelope", "field": "envelope_role"},
   {"id": "d", "type": "bars", "title": "Day length", "field": "day_length"}]}}
```

The figure makes a point the table only implies. The envelope's span, 6 ms, is wide because the real Earth's non-tidal excess has wandered over more than 4.8 ms since 1962. A narrower envelope would catch smaller drifts and would also decline genuine days, the kind of excess the record shows around 1971. The manuscript's discussion puts the trade plainly: the envelope declines a record that runs 5 ms per day fast and accepts one that runs 2 ms fast, because its declared bound is 6 ms wide.[^discussion]

## A worked example

Take a fixed camera on a surveyed point, claimed radius 1 m, at the E7 site, latitude 47°. The time floor from the radius is $1/(R_\oplus \omega \cos 47°) = 3.2$ ms, negligible. The analyst reads four stars to 1″, and E7b's median band is 0.24 s. Without an Earth-orientation record, the `first_frame` band is that band widened by the ±0.9 s that UTC permits, about two seconds in all.

Suppose the camera's clock is disciplined by satellite time to ±10 ms. The second node solves: UT1 − UTC lies in a band about 0.26 s wide. On a night two days later the same camera reads another 0.26 s band. Their difference, divided by two days, is a band 260 ms wide on the excess length of day, centred somewhere near the truth (about 1 ms). It holds the truth and says almost nothing about it.

Add the IERS record to the catalogue. The record's member is 0.2 ms wide, the camera's band contains it, and the night solves with the record's value; a day length from two such nights is 0.2 ms wide. The tides' mean over those two days, say +0.4 ms, is listed as explained, and the residual, about 0.6 ms with its 0.2 ms band, is the part the core, oceans and atmosphere contributed. The envelope, $0.4 + [-1.5, 4.5] = [-1.1, 4.9]$ ms, meets the measured band and corroborates it.

Now suppose the record had been corrupted to run 5 ms a day fast. The night still solves, because the camera's 0.26 s band is far too wide to see a few milliseconds of drift. The measured excess becomes about 6 ms, the envelope stops at 4.9, and the day is declined, with a margin and a named reason: a broken record, or clocks on the wrong rate. The camera did not catch the error. The computed tides did.

## What it has been tested against

| Test | Against | Result |
|---|---|---|
| Solar position | NOAA Solar Calculator, Meeus | unit tests, including the assertion that the sun stood more than 5° below Berlin's horizon at 19:35 UTC on 16 August 2009 |
| Sidereal time, precession, nutation, aberration | worked examples of Meeus (1998) | unit tests |
| Apparent places (E7a) | ERFA `atco13`, 1,000 random cases | median 0.21″, largest 0.47″; 0.70″ with polar motion |
| Star timing (E7b) | synthetic recordings, 500 | bands hold the truth in 100 % at ≤1″ bearings, 85–90 % at 10–30″ |
| Clock error (E7c) | synthetic recordings, 700 | a camera cannot see its own clock's error inside the 0.9 s bound |
| Zonal tides (E8a) | IERS test case; IERS EOP 20 C04, 1962–2026 | test case to 2×10⁻¹⁷ s; 89.3 % of short-period variance |
| Merging nights (E8b) | four synthetic months | all 60 nights and 56 day lengths hold the truth |
| Broken record (E8c) | four synthetic months, six drift rates | envelope declines from 5 ms per day; cameras never decline the record |
| Schema | LinkML | the submission, the rotation report and the Berlin example validate |

The site, sky and Earth of E7 and E8 are synthetic; E8a alone uses the real Earth.

## Limits

The extension's own documents list its limits, and they are specific.[^limits]

- **The star bearings of E7b to E8 are computed with the program's own apparent-place model.** Only E7a compares that model with an independent library. Atmospheric seeing, lens distortion and the identification of stars are not simulated; the analyst's reading of a bearing to 1″ is assumed, not demonstrated on footage.
- **The hum and shadow systems are not tested quantitatively** in the manuscript's experiments; their tests are unit tests and the sprint book's independent re-computations.
- **Bearings are supplied by an analyst.** There is no automatic star detection or identification in the geocoder; that belongs to the image reader kage, which reads the sky's rotation rate but not catalogue identities.
- **The envelope's bounds come from the 1962–2026 record.** A true excess outside them would be declined.
- **Day lengths are computed only between consecutive solved nights**, so cameras alone at nightly spacing do not resolve a millisecond.
- **A common error of every band is never refused**, by the common-shift proposition, and a camera cannot detect its own clock's error while UT1 − UTC stays within the 0.9 s bound.

## Current state

**Built.** The geocoding engine `gdc-geocode` with catalogue expansion, coverage, the decision and the verdict. The audio crate `gdc-imprints` (hum, noise floor, bandwidth and stereo field, each with the processing that could also explain an absence). The hum, shadow-bearing and star-position systems, and the `ut1_minus_utc` node. The `rotation` command with night merging, leap seconds, explained parts, residuals and the tidal envelope, and a supplied atmospheric series as a second explained part. The `tides` command and a LinkML schema for submissions and rotation reports. Experiments E7 and E8, and a manuscript section on geocoding and the Earth's rotation. The schema was written on 2 December 2026. The work itself landed in five commits between 6 and 8 December, followed by a pass that replaced the project's early in-house terms with the field's (corroboration, independent check, model-based).[^commits]

**Partial.** The hum and shadow systems run but have not been validated against measured recordings in the manuscript. The star system depends on an analyst's bearings.

**Declared, not run.** Flicker of mains lighting in images, the length of a shadow, the Doppler tones of passing aircraft, scheduled events and precipitation have schema entries and signatures but no resolver. The sibling page on [kage](06-kage.html) explains why flicker at European broadcast frame rates cannot be read from frame means at all.

The sprint book follows how the geocoder was built for one race and how its rule travelled within days into a road catalogue and a finance catalogue. See [The sun, the stars and an undecided verdict](../sprint/18-the-sun-the-stars-and-an-undecided-verdict.html) and [The rule travels](../sprint/20-the-rule-travels.html), and the sibling page on [road placement](07-road-placement.html). The wider sighthound programme it belongs to is public at [github.com/fullscreen-triangle/sighthound](https://github.com/fullscreen-triangle/sighthound); the extension itself is private.

The system is given, for now, to selected people who will use it and say where it breaks. The author can be contacted through the portfolio.

[^subject]: geodcat-ap-plus-consumer `README.md` §14.1 ("The device clock is the subject of the node, not a sensor of either system"); the explainer "Geocoding and Earth rotation" (December 2026), introduction.
[^origin]: geodcat-ap-plus-consumer `README.md` §1, §5 and §6; manuscript `docs/geodcat-ap-plus-consumer-specs/geodcat-ap-plus-consumer-specs.tex`, sections "Systems" and "Decision". First commit 21 October 2026.
[^sprint]: Sprint book, chapters 14 to 18, and the results table of that book.
[^catalogue]: geodcat-ap-plus-consumer `README.md` §14.2 ("Coverage"); manuscript, section "Geocoding recordings", subsection "Claim, coverage and node".
[^systems]: geodcat-ap-plus-consumer `README.md` §14.3, the table of signatures; manuscript, Table "Geocoding systems: emitter, channel and sensors of the band".
[^decision]: Manuscript, section "Decision": Definition "Corroboration, status, value", Definition "Roles, margin", Propositions "Containment", "Duplicates", "Common shift", "Detection by a partner", "Empty sensor sets", with proofs; `README.md` §6.
[^verdict]: `README.md` §14.1, the verdict table and the sentence after it.
[^discussion]: Manuscript, section "Discussion", paragraphs "What corroboration certifies", "Intersection and products", "The narrowest member decides" and "Computing what is known".
[^grid]: Sprint book, chapters 15 ("Fifty cycles a second") and 17 ("Hum in the sound").
[^imprints]: `README.md` §14.6 and §14.4 (`imprints.*` defaults); crate `crates/gdc-imprints`.
[^hum]: `README.md` §14.3, paragraph "Hum", and §14.4 (`enf.*` defaults); `crates/gdc-geocode/src/enf.rs` (`frame_noise`, `match_lags`).
[^ch17]: Sprint book, chapter 17, sections "Sliding the track along the record" and "How long a clip must be".
[^shadow]: `README.md` §14.3, paragraph "Shadow bearing", and §14.4 (`shadow.*`); `crates/gdc-geocode/src/solar.rs`.
[^ch18]: Sprint book, chapter 18, section "A shadow as a clock, and why it only refutes", which cites the remark "A shadow never corroborates a window" of the dcat-ap-plus-finance manuscript.
[^stars]: `README.md` §14.3, paragraph "Star position", and §14.4 (`stars.*`); `crates/gdc-geocode/src/stars.rs`, `astro.rs`; manuscript, section "Geocoding recordings", paragraph "Star position".
[^tl]: Manuscript, Proposition "Time and longitude" and the paragraph after it.
[^e7]: Manuscript, sections "Synthetic Earth and sky" and "E7: star timing"; `docs/geodcat-ap-plus-consumer-specs/validation/results/dev/e7.json` and `e7_erfa.json`; the explainer, section "E7".
[^node2]: `README.md` §14.1 (last paragraph) and §14.3; manuscript, section "The Earth's rotation".
[^lodbg]: General background on the length of day; the manuscript cites Stephenson and colleagues (2016) and the IERS Conventions (2010).
[^rotation]: `README.md` §14.5 ("Use") and §14.4 (`rotation.*`); manuscript, section "The Earth's rotation", paragraph "Merging nights"; `crates/gdc-geocode/src/rotation.rs`.
[^tides]: `crates/gdc-geocode/src/tides.rs` (header and tests "fundamental_arguments_match_the_iers_test_case", "zonal_tides_match_the_iers_test_case"); manuscript, paragraph "What is computed". The book's port is in `scripts/05-geocoding.py`.
[^e8]: Manuscript, section "E8: the Earth's rotation"; `validation/results/dev/e8.json`; validation source `validation/src/geo.rs` (function `e8`).
[^envelope]: `README.md` §14.5 and §14.4 (`rotation.unexplained_lod_ms`, `rotation.max_lod_excess_s`); manuscript, paragraph "A computed check".
[^limits]: The explainer, section "Limits"; manuscript, sections "E7", "E8" and "Discussion".
[^commits]: geodcat-ap-plus-consumer commits `8354ec1` (engine and imprints, 6 December 2026), `339b4e1` (star position, UT1 − UTC node, rotation merge), `701f0ce` (zonal tides), `4c2f982` (E7, E8, envelope bounds), `d49c03e` (manuscript) and `53d9d48` (field terms, 8 December 2026).

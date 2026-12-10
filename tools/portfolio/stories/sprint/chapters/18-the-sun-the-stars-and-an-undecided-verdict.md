+++
title = "The sun, the stars and an undecided verdict"
dek = "The geocoder tests a stated place and time against every independent record that covers them, and publishes a time only when two sensors that share nothing agree. For the Berlin final, every test that could run says why it could not decide."
part = "utc"
repos = ["geodcat-ap-plus-consumer", "dcat-ap-plus-finance"]
+++

The grid gave the programme a clock it could hear but, in the race's frames, not see. A time read from hum alone would rest on one sensor, the microphone, and the geocoder's rule does not publish a value that rests on one sensor. The second witness had to come from somewhere else. The obvious candidates were in the sky. The sun's position over any place at any instant is a matter of calculation, and the stars turn with the Earth at a rate known to parts in a billion.

This chapter follows those two clocks over the Olympiastadion on the evening of 16 August 2009. It then follows the machinery that brings every clock together: a geocoder that expands a claim of place and time into the tests that can check it, runs them, and decides. The Berlin final was entered into that geocoder as a claim on 2 December 2026, the day its schema was written. The verdict it carries is `undecided`, and the interest of the chapter lies in seeing exactly why.

## Two times for one race

Before any clock can be read, the claim has to be stated, and here the programme's own records disagree.

The geocoder's submission for the race puts the men's 100 m final at **21:35 Central European Summer Time (CEST)**, which is **19:35 Coordinated Universal Time (UTC)**. It calls this the scheduled time of the final in the public record. Its unit tests assert, as a fixed point, that at 19:35 UTC on 16 August 2009 the sun stood more than 5° below Berlin's horizon. The claim it tests is the window 19:30 to 19:40 UTC for the first frame of a clip.[^bolt]

The biomechanics manuscript from the first year of the programme, the Berlin derivation of Part I, opens differently. Its first sentence has Usain Bolt crossing the finish line in 9.58 seconds on August 16, 2009, at 20:37 local time in Berlin's Olympic Stadium.[^heh]

The two differ by 58 minutes. Neither file cites a source for its time, and the repositories do not reconcile them. This book uses the geocoder's time, 19:35 UTC, because it is the claim the geocoder actually tests and because it is labelled as a schedule. The 20:37 of the manuscript is recorded here as the other time the programme wrote down. The sun gives one way to see how far apart the two are. At 20:37 CEST the sun stood 1.6° below the horizon, a few minutes after sunset, in a bright sky. At 21:35 it stood 9.3° below, in nautical twilight, when the floodlights alone light a stadium.

## The sun over the Olympiastadion

The geocoder computes the sun's position with the algorithm of the Solar Calculator of the US National Oceanic and Atmospheric Administration (NOAA). The algorithm follows Meeus's *Astronomical Algorithms* and is stated to be good to about 0.01° between 1800 and 2100.[^solar] Its chain is short enough to follow in full, and every number in this section was recomputed from it for the book.

Time first. A UTC instant becomes a Julian Day (JD), $JD = t/86400 + 2440587.5$ for $t$ in Unix seconds, and then Julian centuries since the year 2000, $T = (JD - 2451545)/36525$. From $T$ come the sun's **geometric mean longitude** $L_0 = 280.46646° + T(36000.76983 + 0.0003032\,T)$ and the eccentricity of the orbit. From $T$ also comes the **mean anomaly** $M = 357.52911° + T(35999.05029 - 0.0001537\,T)$ (how far the Earth has moved along its ellipse since perihelion). The **equation of centre** adds the correction for the ellipse, a series in $\sin M$, $\sin 2M$ and $\sin 3M$ whose leading coefficient is 1.9146°. Subtracting the aberration of light (0.00569°) and the leading term of nutation gives the sun's **apparent longitude** $\lambda$ along the ecliptic. The tilt of the Earth's axis, the obliquity $\varepsilon \approx 23.44°$, turns that longitude into a **declination**,

$$\delta_\odot = \arcsin(\sin\varepsilon\,\sin\lambda),$$

the sun's latitude on the sky: +13.5° on 16 August 2009.

Place second. The sun's position relative to the meridian is its **hour angle**. Mean solar time runs evenly; the true sun runs ahead or behind it through the year by the **equation of time**, which was −4.2 minutes that day. True solar time (TST) in minutes is the UTC minutes of the day plus the equation of time plus four minutes per degree of east longitude. The hour angle is $H = \text{TST}/4 - 180°$. Then spherical trigonometry gives the elevation $h$ and the azimuth $A$, measured clockwise from north:

$$\sin h = \sin\varphi\,\sin\delta_\odot + \cos\varphi\,\cos\delta_\odot\,\cos H,$$

$$A = \operatorname{atan2}\bigl(\sin H,\ \cos H\,\sin\varphi - \tan\delta_\odot\,\cos\varphi\bigr) + 180°.$$

Last, refraction. The atmosphere bends light upward, more strongly the closer to the horizon. The NOAA algorithm adds a correction in three pieces: $58.1/t - 0.07/t^3 + 0.000086/t^5$ arcseconds with $t = \tan h$ above 5°; a quartic polynomial in $h$ between −0.575° and 5°; and $-20.772/\tan h$ below. At the horizon itself the correction is about 0.6°, more than the sun's own diameter: when the sun's lower edge appears to touch the horizon, the geometric sun has already set.

| UTC | CEST | Azimuth (°) | Elevation, geometric (°) | Elevation, apparent (°) |
|---|---|---|---|---|
| 16:00 | 18:00 | 264.24 | 21.52 | 21.56 |
| 18:00 | 20:00 | 287.81 | 3.47 | 3.68 |
| 18:30 | 20:30 | 293.72 | −0.80 | −0.38 |
| 18:37 | 20:37 | 295.12 | −1.77 | −1.58 |
| 19:00 | 21:00 | 299.77 | −4.88 | −4.81 |
| 19:30 | 21:30 | 306.02 | −8.72 | −8.68 |
| **19:35** | **21:35** | **307.08** | **−9.33** | **−9.29** |
| 19:40 | 21:40 | 308.15 | −9.93 | −9.90 |
| 20:00 | 22:00 | 312.51 | −12.26 | −12.23 |
| 21:00 | 23:00 | 326.32 | −18.20 | −18.19 |

The sun culminated at 11:11 UTC at an elevation of 51.1°. It set at about 18:30 UTC, 20:30 local time, at an azimuth of about 294°, north of west, as it does in a northern summer. Setting here means the geometric centre 0.833° below the horizon, the conventional definition that allows for refraction and the sun's radius. Civil twilight ended at 19:09 UTC, nautical twilight at 19:58, astronomical twilight at 20:58. The whole of the claimed window, 19:30 to 19:40 UTC, lies in nautical twilight, with the sun between 8.7° and 9.9° below the horizon.

```chart
{"caption": "The sun over the Olympiastadion on 16 August 2009, minute by minute (NOAA Solar Calculator algorithm, recomputed for the book). Left: the sun's path in azimuth and apparent elevation, coloured by phase. Right: elevation against local time. Click **claim window 21:30–21:40 CEST** in the moments bars: ten minutes, 8.7° to 9.9° below the horizon, in nautical twilight. Click **20:37 CEST**: the other time the programme wrote down, a few minutes after sunset. Click **readable shadow** in the shadow bars: the sun's last 3° ended at 20:05 local time, an hour and a half before the final.",
 "spec": {"version": "spectacular/v0", "data": {"url": "18-sun.csv"},
  "fields": {"azimuth_deg": {"type": "quantitative", "title": "azimuth (° from north)"}, "elevation_apparent_deg": {"type": "quantitative", "title": "apparent elevation (°)"},
             "cest_h": {"type": "quantitative", "title": "local time (CEST, hours)"},
             "phase": {"type": "nominal", "domain": ["day", "civil twilight", "nautical twilight", "astronomical twilight", "night"], "palette": ["#e3b23c", "#e07b39", "#6a5acd", "#3b3f7a", "#1c1c2e"]},
             "shadow": {"type": "nominal"}, "moment": {"type": "nominal"}},
  "layout": {"columns": 2},
  "views": [
   {"id": "path", "type": "scatter", "title": "The sun's path", "x": "azimuth_deg", "y": "elevation_apparent_deg", "color": "phase", "pointSize": 2.2, "height": 340},
   {"id": "day", "type": "scatter", "title": "Elevation through the day", "x": "cest_h", "y": "elevation_apparent_deg", "color": "phase", "pointSize": 2.2, "height": 340},
   {"id": "mom", "type": "bars", "title": "Moments", "field": "moment"},
   {"id": "sh", "type": "bars", "title": "Shadow", "field": "shadow"},
   {"id": "ph", "type": "bars", "title": "Phase", "field": "phase"}]}}
```

### A shadow as a clock, and why it only refutes

A vertical edge in sunlight casts a shadow pointing directly away from the sun, at a bearing of $A + 180°$. Take a photograph or a frame of video in which the shadow of a lamp post, a goal frame or a flag pole can be measured against a known direction. Such an image therefore records the sun's azimuth, and the azimuth changes steadily through the day. That evening it advanced by about 0.2° per minute. A shadow bearing read to 1° fixes the instant to within about five minutes, if everything else is known.

The geocoder's shadow system takes such bearings, read by an analyst at stated offsets after the first frame, and tests every candidate instant of the window. An instant fits when the sun stands at least 3° above the horizon and its azimuth plus 180° lies within the read band, widened by 0.1° for the ephemeris and for the place's radius.[^shadow] The 3° floor exists because near the horizon refraction is uncertain and shadows grow long and diffuse. Without bearings, the system's outcome depends on the sun: `precondition_unmet` when the sun is down throughout the window, `unmeasured` otherwise.

For the Berlin final the outcome is the first. The last instant at which the sun stood 3° up that evening was about 18:05 UTC, 20:05 local time, ninety minutes before the scheduled final. During the claimed window no shadow could be cast, so no shadow could be measured, so the check could not run. The book's results table records this as a check passed in a narrower sense: the sun was below the horizon, as the night footage shows.

The finance catalogue of Chapter 20, which took the same shadow test into another setting a few days later, adds a remark that applies to every shadow everywhere: a shadow never corroborates a window.[^fin] A consistent shadow shows only that the sun *could* have cast it at some instant of the window. The same sun casts nearly the same shadow at the same time the next day, and the day after, because the declination changes by less than half a degree a day in August. In the tropics, the same bearing can recur at another hour of the same day. A shadow can show that a claimed window is impossible; it cannot show that the claim is true. The catalogue also observes that moving a kilometre turns the sun's bearing by only about 0.01°. Shadows bear on the time, almost not at all on the place.

The geocoder also declares a second solar signature, `shadow_length`, which it does not run. The ratio of a shadow's length to the height of what casts it is $1/\tan h$, and gives the elevation rather than the azimuth. Elevation and azimuth together would fix the sun's position on the sky, and with it the time to a minute, but again only for daylight.

## The turning sky

When the sun is down, the stars are up, and the stars are a better clock than the sun. They are effectively fixed on the sky, and the Earth turns beneath them once in a sidereal day, 86 164.0905 s, at a rate of 15.041 arcseconds per second. A camera fixed to the ground and pointed at the sky records that rotation in every frame.

The geocoder's star system was added on 7 December 2026, after the race had been entered.[^stars] An analyst identifies catalogue stars in the frames and reads their azimuth against a reference of known direction, such as a surveyed landmark, or their elevation against the horizontal. Candidate instants $u$ of the first frame are taken on UT1 (the time scale of the Earth's actual rotation). An instant then fits when, for every reading, the star at $u$ plus the reading's offset stands at least 10° up. Its azimuth must also lie in the read band widened by $\eta/\cos h$. Its refracted elevation must lie in the band widened by $\eta + \rho R$, where $R$ is the refraction, $\rho$ its relative uncertainty and

$$\eta = 1'' + \frac{r}{R_\oplus},$$

the model's half-width plus the place's radius as an angle. The star positions are computed as apparent places of date. The catalogue position is moved by the star's proper motion, precessed by the International Astronomical Union (IAU) 1976 model, nutated by the ten largest terms of the IAU 1980 series, and displaced by annual aberration. The hour angle is Greenwich apparent sidereal time (GAST) plus the longitude minus the right ascension. The unit tests reproduce the worked examples of Meeus's book. The hull of fitting UT1 instants, converted to UTC with the Earth-orientation record (or with the bound $|{\rm UT1} - {\rm UTC}| < 0.9$ s that UTC's leap seconds guarantee), is the star system's band for `first_frame`.

### Time and longitude are one quantity

The star system's key property is stated in the geocoder's manuscript as a proposition.[^tl] A star's bearing depends on the instant $u$ and the longitude $\lambda$ only through the sum $\mathrm{GAST}(u) + \lambda$. Moving the camera east by $\Delta\lambda$ has exactly the same effect on every star as waiting $\Delta\lambda/\omega$ seconds, with $\omega$ the Earth's rotation rate. A longitude error is indistinguishable from a time error. A place known only to within a radius $r$ therefore limits the time a star bearing can give, however good the bearing, to

$$\Delta t = \frac{r}{R_\oplus\,\omega\,\cos\varphi},$$

about 2.2 ms per metre at the equator, growing towards the poles as the circles of latitude shrink. For the 150 m radius of the Berlin claim at 52.5° north, the floor is 0.53 s.

```chart
{"caption": "How much a place's uncertainty costs a clock read from the stars: $r/(R_\\oplus\\,\\omega\\cos\\varphi)$ for radii from 1 m to 1 km at four latitudes. Brush the radius axis around 150 m, the radius of the Berlin claim: at Berlin's latitude the floor is just over half a second. Click **equator** and then **70° N**: the same radius costs nearly three times as much in the Arctic. Below 10 m the floor drops under the precision of any bearing a camera can read.",
 "spec": {"version": "spectacular/v0", "data": {"url": "18-place-clock.csv"},
  "fields": {"radius_m": {"type": "quantitative", "title": "radius of the place (m)"}, "clock_ms": {"type": "quantitative", "title": "time floor (ms)"},
             "latitude": {"type": "nominal", "domain": ["equator", "30° N", "52.5° N, Berlin", "70° N"]}},
  "layout": {"columns": 2},
  "views": [
   {"id": "tl", "type": "scatter", "title": "Time floor against radius", "x": "radius_m", "y": "clock_ms", "color": "latitude", "pointSize": 3, "height": 320, "span": 2},
   {"id": "lat", "type": "bars", "title": "Latitude", "field": "latitude"},
   {"id": "r", "type": "histogram", "title": "Radius", "field": "radius_m", "bins": 40}]}}
```

In the manuscript's one-sentence conclusion, celestial positioning and the measurement of the Earth's rotation are the same equation read in two directions; a known place gives time, and a known time gives place. Sailors used the first reading for centuries, finding longitude from a chronometer and a star. The geocoder uses whichever reading the evidence allows.

### How precise a star clock can be

The bearing itself sets the other limit. A camera on a surveyed point, read to about an arcsecond, gives UT1 to about ±0.15 s. A phone-grade lens, whose pixels each cover tens of arcseconds, gives seconds.[^stars] The geocoder's seventh validation experiment, on synthetic star fields, measured median band widths of 0.18 to 1.72 s for bearing half-widths from 0.3″ to 30″. The widths lie close to $2(b + \eta)/\omega$ for a bearing half-width $b$.[^e7]

```chart
{"caption": "The width of a star-clock band, approximately $2(b + \\eta)/\\omega$, against the half-width $b$ of the bearing read from the frames, for three place radii. Brush $b$ between 0.3″ and 30″, the range of the geocoder's synthetic validation: widths from a fraction of a second to a few seconds. Click **150 m (the Bolt claim)**: the radius alone adds about 0.65 s to the band before any bearing error. Model of the stated approximation, not the validation data.",
 "spec": {"version": "spectacular/v0", "data": {"url": "18-stars.csv"},
  "fields": {"bearing_halfwidth_arcsec": {"type": "quantitative", "title": "bearing half-width (arcsec)"}, "band_s": {"type": "quantitative", "title": "band width (s)"},
             "place": {"type": "nominal"}},
  "layout": {"columns": 2},
  "views": [
   {"id": "w", "type": "scatter", "title": "Band width against bearing precision", "x": "bearing_halfwidth_arcsec", "y": "band_s", "color": "place", "pointSize": 3, "height": 300, "span": 2},
   {"id": "p", "type": "bars", "title": "Place", "field": "place"},
   {"id": "b", "type": "histogram", "title": "Bearing half-width", "field": "bearing_halfwidth_arcsec", "bins": 40}]}}
```

The star system grew, within a day, into something the race never needed: a measurement of the Earth's rotation itself. Given a camera whose first frame is timed by a satellite-disciplined clock, the star bearings give UT1 minus UTC. Merging nights gives the excess length of day. The geocoder then subtracts the part caused by the zonal tides (the Moon and the Sun deforming the Earth, with periods from five days to 18.6 years). It computes that part from the table of the International Earth Rotation and Reference Systems Service (IERS) Conventions. The geocoder's eighth experiment found that the computed tides explain 89.3 % of the variance of the observed length of day at periods under 35 days, using the public Earth-orientation series.[^e8] The clock built to time a race had become an instrument for timing the planet.

For the race itself the stars do not help. In nautical twilight, with the sun 9° down, the brightest stars and planets are visible to the eye. But the cameras of a stadium final point at the track, under floodlights, with exposures set for brightly lit athletes. A star in a race frame is unlikely, and the Berlin submission declares no star catalogue and no Earth-orientation record.

## A claim expanded through a catalogue

With the clocks in hand, the geocoder's design can be stated. It answers one question about a recording: could it have been made at the claimed place, within the claimed window? Its distinctive choice is *where the tests come from*. The set of checks is not a fixed list in the code. It is whatever a catalogue of datasets says is available for that place and time.

The catalogue speaks the European form of the Data Catalog Vocabulary (DCAT). In DCAT, a `dcat:Dataset` is a collection of data and a `dcat:Distribution` one representation of it, typically a file. The European DCAT application profile (DCAT-AP) fixes which properties are mandatory, recommended or optional. **GeoDCAT-AP** adds the geographic properties of the Infrastructure for Spatial Information in the European Community (INSPIRE) directive and ISO 19115. One is a dataset's spatial coverage (`dct:spatial`, a location with a bounding box or a geometry written as well-known text). The others are its temporal coverage (`dct:temporal`, with a start and an end date), its spatial and temporal resolution, and its quality.[^vocab]

The project had *produced* GeoDCAT-AP for two months before the geocoder: every wearable session became a dataset with its bounding box, its period and its provenance. The geocoder turns the relation round. In the manuscript's words, here the program is a consumer of GeoDCAT-AP: the catalogue records, not the recording, say which tests apply.[^consumer] The expansion of a claim runs in six steps:

1. A **claim** is a disk (a point in the World Geodetic System (WGS) 84 and a radius) and a window for the first frame.
2. A dataset **covers** the claim when a geometry of its spatial coverage meets the disk and its temporal coverage overlaps the window. A date given as an end includes its whole day.
3. A covering dataset names the **emitters** it records: a synchronous grid with its nominal frequency, the sun, the Earth's rotation, aircraft, scheduled sources, the atmosphere.
4. Each emitter imprints **signatures** on kinds of channel: the grid's hum on audio, its flicker on images; the sun's shadow on images; an aircraft's tones on audio.
5. Each signature is read by a **system**, which yields a band, or an outcome that says why it did not.
6. The solar ephemeris and the model of the Earth's rotation are computed, and so cover every claim.

The schema puts the consequence in one line: the set of systems is not fixed; it is whatever the catalogue covers at the claimed place and time, and it grows with the catalogue.[^grows] Adding a dataset adds a test, with no change to the code. A missing record is not an error but an outcome, `dataset_gap`. And remote records are never fetched. The geocoder reads only local files whose declared format it knows (grid-frequency, star-catalogue, Earth-orientation and atmospheric series), so that a run is a deterministic function of the bytes it was given.

```chart
{"caption": "The Berlin claim expanded through its catalogue, as the submission records it: claim → covering datasets → emitters → signatures → systems → outcomes → node → verdict. Click a node to select every edge that touches it. Click **Outcome: dataset_gap**: both grid systems end there, because the grid dataset is a placeholder with no file. Click **Outcome: precondition_unmet**: the shadow system, because the sun was down. Every path ends in a reason, none in a value.",
 "spec": {"version": "spectacular/v0", "data": {"url": "18-claim.csv"},
  "fields": {"source": {"type": "nominal"}, "target": {"type": "nominal"}, "step": {"type": "nominal"}},
  "layout": {"columns": 1},
  "views": [
   {"id": "flow", "type": "layers", "title": "From claim to verdict", "source": "source", "target": "target", "height": 460},
   {"id": "step", "type": "bars", "title": "Step", "field": "step"}]}}
```

## The rule that decides

Every system that runs returns a band for the node `first_frame`: an interval of UTC instants it cannot tell apart, labelled with the set of physical sensors it consumed. A hum band consumed the microphone. A shadow band and a star band consumed the image sensor. The question is how to combine them. The geocoder answers it with the rule it inherited from the wearable project, where the same rule decided how far a runner had gone in each ten seconds.[^rule]

The bands of one node form an **interval graph**: two bands are joined when they overlap. Its **maximal cliques**, the largest sets of bands that all overlap one another, are found by a sweep over the band endpoints, with touching endpoints counted as overlapping. A clique is **corroborated** when it contains two members whose sensor sets are **disjoint**. Then:

- If exactly one corroborated clique has the largest size, the node is **solved**, and its value is the intersection of that clique's bands.
- If there are only model-based candidates (bands that rest on no physical sensor), the node is **assumed**, and carries their hull.
- Otherwise the node is **undecided**, and carries the hull of the observation bands.

Every band then receives a role. Members of the admitted clique are *corroborating*. Observation bands outside it are disjoint from the value (an observation outside a maximal clique cannot meet the clique's intersection) and are *declined*. Each declined band carries a **margin**: its gap to the value divided by the sum of its own half-width and the value's. A declined band is a recorded outlier, not a deleted one. In an undecided or assumed node every band is *open*: neither admitted nor excluded. Model bands never enter the cliques and never narrow a value; they corroborate if they meet it and are declined if they do not.

The geocoder's verdict on the claim follows from the node. It is **consistent** when the node is solved and its value meets the claimed window. It is **contradicted** when the solved value is disjoint from the window. It is also contradicted when two systems with disjoint sensor sets each searched the whole window and each found no fitting instant (two `excluded` outcomes). It is **undecided** otherwise, including when only one system's search excluded the window.[^verdict]

```chart
{"caption": "The decision rule on seven synthetic cases (seconds after 19:35:00 UTC; bands invented to show the rule, not computed from any recording). Each lane is a band; the colour is its role. Click **1. hum alone**: one sensor, no corroboration, undecided. **2. hum and shadow** and **3. hum and stars**: two sensors that share nothing overlap, and the value is their intersection. **4.**: two harmonics on one microphone cannot corroborate each other. **5.**: an outlier is declined, not deleted. **6.**: two equally large corroborated cliques, so no unique answer. **7.**: every band shifted by the same 30 s error; the rule solves it anyway, because a shared error is invisible to it.",
 "spec": {"version": "spectacular/v0", "data": {"url": "18-decision.csv"},
  "fields": {"low_s": {"type": "quantitative", "title": "low (s after 19:35:00 UTC)"}, "high_s": {"type": "quantitative", "title": "high (s)"},
             "case": {"type": "nominal"}, "role": {"type": "nominal", "domain": ["corroborating", "solved value", "declined", "open", "undecided"], "palette": ["#4c9a6a", "#1f5f8b", "#c2493d", "#999999", "#d1a33b"]},
             "sensor": {"type": "nominal"}},
  "layout": {"columns": 2},
  "views": [
   {"id": "iv", "type": "interval", "title": "Bands by case", "low": "low_s", "high": "high_s", "label": "case", "color": "role", "height": 460, "span": 2},
   {"id": "case", "type": "bars", "title": "Case", "field": "case"},
   {"id": "sensor", "type": "bars", "title": "Sensor", "field": "sensor"}]}}
```

### What the rule promises, and what it does not

The geocoder's manuscript proves five properties of the rule, which it names containment, duplicates, common shift, detection by a partner, and empty sensor sets.[^props] Two of them are worth spelling out for what they say about the race.

**Containment** follows from taking an intersection: a solved value lies inside every band that corroborates it. The value is never wider than the narrowest corroborating band, and never outside any of them. Corroboration does not average; it intersects. A precise band and a coarse one that agree give the precise one's answer, provided the coarse one contains it.

**Common shift** is the rule's honest limit. Suppose every band is shifted by the same error: a grid record logged in the wrong time zone, a star catalogue at the wrong epoch, a clock common to every system. The decision then does not change; it simply solves at the wrong value. A common-mode error is never refused. Corroboration detects *disagreement* between independent sensors. It cannot detect an error they share, because they then agree. Case 7 in the figure shows it: everything moved by 30 s, and the node solves cleanly at the wrong instant.

That is why the definition of independence is the sensor set, and why the device clock is not counted as a sensor of any system. Every band about `first_frame` depends on the recording's own time base, since the offsets of hum frames and shadow readings are measured on it. But the clock is the *subject* of the node, the thing being measured. Counting it as a shared sensor would make every pair of bands dependent and the node unsolvable by construction.

And the geocoder states plainly what a consistent verdict means: it states only what the solved node supports; it does not attest that the recording is genuine.[^verdict] A recording made at the claimed time and place and then altered, or a forgery built with access to the same records, could pass. The geocoder tests a claim against the world; it does not certify a file.

## The Berlin submission

The race enters the geocoder as an example file, which its header calls an illustrative instance. The claim is the public record of the event, the dataset identifiers are placeholders, and no band is computed; the file shows the expansion and the outcomes that are not bands.[^bolt] It validates against the schema. Paraphrased field by field:

- **Recording.** A hypothetical broadcast clip, `video/mp4`, 42.0 s long, with three sensors (a microphone, an image sensor and the device clock). It has two channels: audio at 48 000 Hz, and images at 50 Hz (frame or field rate). The image channel has the shutter `unknown`, a time resolution of one frame period, 0.02 s, and no line period.
- **Claim.** The point 13.2395° E, 52.5146° N with a radius of 150 m, the Olympiastadion; a window for the first frame from 19:30:00 to 19:40:00 UTC on 16 August 2009.
- **Coverage.** Two datasets: "Grid frequency, Continental Europe (placeholder)", which records the synchronous grid, and "Solar ephemeris (computed for any place and instant)", which records the sun.
- **Emitters.** The Continental Europe grid, nominal 50 Hz; and the sun, whose ephemeris the example labels `VSOP87`. The code's solar position is the NOAA algorithm described above, so the example and the implementation differ in this label.
- **Signatures.** `enf_hum` (grid, audio; precondition: mains-powered equipment within the microphone's reach, audio not high-pass filtered). `enf_flicker` (grid, image; mains lighting in view on magnetic ballasts). `shadow_azimuth` (sun, image; an outdoor scene with the sun above the horizon). Each informs `first_frame`.
- **Systems.** One per signature: the hum track against the grid record, the image flicker against the grid record, the shadow azimuth against the solar ephemeris.

| System | Outcome | Role | Why |
|---|---|---|---|
| ENF hum | `dataset_gap` | open | The grid dataset is a placeholder with no local file. With no distribution, or a remote one, the hum system reports a gap ("nothing is fetched") before it looks at the audio. |
| ENF flicker | `dataset_gap` | open | The same dataset. The flicker system also has no resolver in the engine yet, so this outcome is illustrative. |
| Shadow azimuth | `precondition_unmet` | open | The sun is below the horizon throughout the window: −8.7° to −9.9°. |

The node `first_frame` is **undecided**: no clique, no corroboration, nothing solved and nothing excluded. The verdict on the claim is **undecided**.

```pull
Every path through the catalogue ends in a reason, and none in a value. That is the verdict: not that the claim is false, but that nothing yet on file can test it.
```

## What would decide it

The geocoder's rules say precisely what would move the verdict, and the book's closing list of requests follows them.

**A grid record for the evening, as a local file.** A Continental Europe frequency log covering at least 18:30 to 20:40 UTC, the window widened by an hour each side. It needs a time and a frequency per line, no gaps over 2 s, and a declared accuracy. Only then can the hum system move from `dataset_gap` to a band, an exclusion or `no_signal`.

**Usable hum in the sound.** A track on some harmonic of 50 Hz that passes the wander and agreement tests of Chapter 17, in audio that was not high-pass filtered away and never re-encoded through a codec that discarded it. Chapter 17's re-computation suggests minutes of continuous sound rather than 42 s.

**A second sensor.** With only a hum band, the node stays undecided whatever the band. Solving it needs a band from a sensor that shares nothing with the microphone. That sensor could be the image sensor, through flicker read from a rolling shutter or from a camera outside the 25/50 family (Chapter 16), or through star bearings in a wide shot. Or the band could come from another emitter altogether. The schema already declares the candidates. One is a `scheduled_event`: the gun is not scheduled to the second, but a stadium announcement or a broadcast time signal might be. The others are the `tonal_doppler` of an aircraft passing over the stadium with its flight track (Chapter 14), and `star_position`.

**To contradict the claim** rather than confirm it: a solved value disjoint from 19:30–19:40, or two exclusions from systems with disjoint sensors, each having searched the whole window.

And once one feed is timed, kage's closure of offsets (Chapter 14) carries the instant to every other feed whose cycles close.

The book's results table holds the state of each check at the time of writing. Sun position: passed, in the sense that the sun was below the horizon, as the night footage shows. Grid flicker in frames: cannot apply at 25 or 50 fps. Grid hum in audio: waiting for the 2009 frequency record. Aircraft Doppler: declared, not yet run. Verdict: undecided. The question that turned the programme towards time is still open. What the work produced instead is a precise account of what it would take to close it, and a set of checks that, it turned out, were not really about a race at all. The last two chapters follow them out.

[^bolt]: geodcat-ap-plus-consumer `schema/examples/Submission-bolt-2009.yaml` (header comment and fields, paraphrased); `crates/gdc-geocode/src/solar.rs`, unit test "Berlin, 16 August 2009, 19:35 UTC (21:35 CEST): after sunset".
[^heh]: `docs/biomechanics/hundred-berlin-metres.tex` in the hehahe repository, opening sentence.
[^solar]: geodcat-ap-plus-consumer `crates/gdc-geocode/src/solar.rs`; `README.md` §14.3. All solar numbers in this chapter were recomputed for the book from the published algorithm at 52.5147° N, 13.2395° E.
[^shadow]: geodcat-ap-plus-consumer `README.md` §14.3 ("Shadow bearing") and §14.4 (`shadow.min_elevation_deg` = 3, `shadow.ephemeris_halfwidth_deg` = 0.1).
[^fin]: dcat-ap-plus-finance `docs/dcat-ap-plus-finance/dcat-ap-plus-finance.tex`, Remark "A shadow never corroborates a window".
[^stars]: geodcat-ap-plus-consumer `README.md` §14.3 ("Star position") and §14.5; commit `339b4e1` (7 December 2026).
[^tl]: geodcat-ap-plus-consumer manuscript `docs/geodcat-ap-plus-consumer-specs/geodcat-ap-plus-consumer-specs.tex`, Proposition "Time and longitude".
[^e7]: geodcat-ap-plus-consumer manuscript, validation experiment E7 (synthetic star fields; apparent places within 0.70″ of the Essential Routines for Fundamental Astronomy (ERFA) library's).
[^e8]: geodcat-ap-plus-consumer manuscript, validation experiment E8 (zonal tides from IERS Conventions 2010 Table 8.1 against the public IERS Earth Orientation Parameters (EOP) C04 series); `tides.rs`, a translation of the IERS routine `RG_ZONT2`.
[^vocab]: geodcat-ap-plus-consumer manuscript, sections on DCAT-AP and GeoDCAT-AP.
[^consumer]: geodcat-ap-plus-consumer manuscript, section "Geocoding recordings".
[^grows]: geodcat-ap-plus-consumer `schema/geocode.yaml`, schema description.
[^rule]: geodcat-ap-plus-consumer `README.md` §6 ("Decision") and the manuscript's section "Decision".
[^verdict]: geodcat-ap-plus-consumer `README.md` §14.1, verdict table and the sentence that follows it.
[^props]: geodcat-ap-plus-consumer manuscript, section "Decision": the five properties and their proofs.

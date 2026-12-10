+++
title = "Readers of one family"
dek = "Built to time one race, the checks turned out to ask a broader question of any recording: is there one physical acquisition (one camera, one rigid world, one light, one time scale, one grid, one speed of sound) that explains every trace it carries?"
part = "outgrew"
repos = ["tsuchi", "kage", "geodcat-ap-plus-consumer"]
+++

On 6 December 2026 three things happened within a few hours. In the afternoon, inside the tree of an audio-analysis framework the programme had kept since April 2025, a new folder appeared: **tsuchi**, a reader of what a recording chain leaves in sound. Its files are dated between 13:11 and 16:48, and the folder was never committed to that repository's history. At 18:25:05 the geocoder's engine and its audio imprints were committed. Three seconds later, at 18:25:08, a new repository made its first commit: **kage**, a reader of what a recording chain leaves in pictures.[^dates]

kage describes itself as the third reader of one family. The geocoder checks a stated place and time against the world. The audio chain is read by tsuchi. The image chain is read by kage, which hands any place and time it can derive to the geocoder as a claim whose basis is `derived`.[^family] The three were written together, from one schema, and tsuchi's README says so in its third paragraph. The audio reader was adapted from the geocoding schema, and reuses its bands, its basis ladder, its outcomes that state why a system has no value, its chain parts and its synchronous-grid emitter.

What changed in those hours was the question. The geocoder asks whether a recording was made at a claimed place and time. The two readers ask something that needs no claim at all: what does this recording carry, and could one physical acquisition have produced all of it? That question has an audience far beyond sprinting. Its most obvious use is the one kage's manuscript opens with: telling camera footage from synthetic video.

## A different answer to synthetic video

The common way to detect generated or manipulated video is to train a classifier on examples of one generator's output against camera footage. The manuscript of kage states the weakness of that approach in two sentences. Such detectors inherit the weaknesses of any learned classifier facing an adaptive adversary. A generator or a post-processing step can be optimised against the detector or against the human observer it was meant to emulate. And they say nothing about *why* a video is judged one way or the other.[^kintro]

An older line of forensic work looks instead for physical traces that a camera recording carries necessarily. They include the fixed noise pattern of a sensor, the grid's frequency imprinted on audio and light, and the geometry of shadows. Each trace tests a physical constraint with free parameters. One sensor has one gain. One grid has one frequency. One sun has one position. The test is whether the readings can be explained together. kage is built on that principle, and its manuscript names the constraints.

| Constraint | Statement | Free parameters |
|---|---|---|
| one camera | one sensor with one gain and one optical path per shot | gain, read noise, distortion |
| one rigid world | one rigid static scene per shot, along one camera trajectory | structure, trajectory |
| one light | one configuration of light sources | directions, solar altitude and azimuth, latitude |
| one time scale | one time scale shared by the frame clock and the physics of the scene | playback factor, $g$ |
| one grid | one synchronous grid feeding the hum and the flicker | nominal frequency, phase |
| one speed of sound | one speed of sound between visible events and their sound | distances, temperature |

The free parameters are what keep the method from being naive. A time-lapse is not a violation of the time-scale constraint; it is an assignment of the playback factor. A slow-motion replay of a sprint final is the same. What violates the constraint is two readings that demand *different* playback factors, or a rate that changes within one shot.[^kintro]

## tsuchi: what a recording chain leaves in sound

tsuchi's vocabulary is small and exact.[^tdefs] A **signature class** is an imprint a physical cause leaves on a recording. A **system** is a declared procedure that reads one class from the decoded samples. A **finding** is one system's result on one class: an outcome, a reading, measures as bands, the chain parts involved, and its depth. A **chain part** is one of `microphone`, `converter`, `processing`, `room` or `mains_supply`. A **reading** is `present` (there, and behaving as its cause does), `absent`, `incoherent` (there, but not behaving as its cause does) or `open`. For every absent or incoherent finding, tsuchi writes an **element**: what a recording would carry, its cause, and what was observed instead.

The report is written for two readers. Someone checking a recording sees which imprints of a microphone, a converter and a place it carries. Someone *making* audio or video sees which recorded-world elements their material lacks, what a recording would carry instead, and why. The second reader is unusual for a forensic tool, and deliberate: the same physics that exposes a synthetic soundtrack tells its maker what is missing from it.

The classes form a hierarchy, and a subclass inherits its parent's chain parts and the processing that can mimic its absence. Below the root there are thirteen classes. Four have systems; the rest are declared and not run.

```chart
{"caption": "tsuchi's signature classes as a tree, from the generic imprint down to the readable classes. Click **read** in the status bars to select the edges into the four classes with a system that runs (noise floor, bandwidth, mains hum, stereo field); **declared** selects the rest, which have none; click **tonal_doppler** to find the idea of Chapter 14, two levels below periodic tones and still unbuilt. The image-side class `enf_flicker` sits in the audio tree because its finding would be checked against the hum.",
 "spec": {"version": "spectacular/v0", "data": {"url": "19-audio-classes.csv"},
  "fields": {"source": {"type": "nominal"}, "target": {"type": "nominal"}, "status": {"type": "nominal", "domain": ["read", "declared"], "palette": ["#4c9a6a", "#9a9a9a"]}},
  "layout": {"columns": 1},
  "views": [
   {"id": "tree", "type": "layers", "title": "Signature classes", "source": "source", "target": "target", "height": 420},
   {"id": "st", "type": "bars", "title": "Status of the class", "field": "status"}]}}
```

### Four readings of a chain

**Mains hum** is the reader of Chapter 17, with one addition. The nominal frequency it finds selects the areas whose grids run at it, from a table that includes Japan's split between 50 and 60 Hz. A claimed area can be checked against it: `consistent`, `contradicted` or `undecided`.[^tsys]

**Noise floor.** Every analogue microphone and converter adds noise: thermal agitation in resistors, the shot noise of currents, the quantisation of the converter. A recording made through real hardware therefore never reaches digital silence between sounds. The reader tsuchi measures block levels over 20 ms and takes the 10th percentile as the floor. The floor is **absent** when the audio contains any interior run of exact digital zeros of 5 ms or more; runs at the start and end are ignored, since editors trim there. It is also absent when the floor lies below −120 dBFS, quieter than any physical converter. It is **open** when even the quietest blocks are above −50 dBFS, because then the floor lies under the programme and cannot be seen. Otherwise it is present. An absence lists what produces it: a noise gate, a denoiser, an edit that pasted silence.

**Bandwidth.** A converter sampling at rate $f_s$ can represent frequencies only up to $f_s/2$, and an anti-aliasing filter removes everything above that before sampling. Some recordings have *passed through* a lower sample rate on their way to the file: a 16 kHz telephone codec, say, or a 22.05 kHz web export. Such a recording carries the scar of that rate: a cliff in its spectrum at half the lower rate, far below its own $f_s/2$. The reader tsuchi computes a 4096-point Welch spectrum smoothed over 150 Hz and looks for the deepest drop across 1 kHz above 3 kHz. A drop of 30 dB or more is an edge. An edge within 2 % of half a standard lower rate (8, 11.025, 12, 16, 22.05 or 24 kHz) makes the bandwidth **absent**: the audio passed through that rate. An edge elsewhere below 90 % of $f_s/2$ is **open**: lossy codecs place low-pass filters in that range. An edge just below $f_s/2$, or none, is present.

**Stereo field.** Two microphones in one space hear the same low-frequency sound, because at 200 Hz the wavelength is 1.7 m, longer than any sensible spacing. Both capsules also sit in nearly the same phase of the wave. The reader tsuchi computes the magnitude-squared coherence of the first two channels in three bands, 100–500 Hz, 0.5–2 kHz and 2–8 kHz. Sample-identical channels, or a coherence of at least 0.995 in every band, make the field **absent**: one source copied or panned to both sides. A coherence below 0.1 under 500 Hz is **incoherent**: two channels that share no room. Otherwise the field is present.

### What none of it shows

Every one of these findings reads the same microphone and the same converter. tsuchi draws the consequence in its first section: none licenses another. A report with every imprint present does not show the audio was recorded, and one with imprints absent does not show it was generated.[^tdefs] Processing removes imprints from genuine recordings all the time. A maker who knows the physics can add them. The findings are evidence about the *chain*, not about how the content came to exist. That is also why tsuchi's list of next systems starts with `enf_flicker`. It would be the first finding with a disjoint chain, a camera rather than a microphone, and so the first that can license another.

The audio reader also stops where the geocoder starts. Its findings compare the audio with physics, never with records of a particular place and time. Matching hum against a grid-frequency log, or engine tones against flight tracks, is the geocoder's verification path, and tsuchi deliberately does not hand those records to the maker of a recording.[^tscope]

## kage: one acquisition

kage's report model has three ideas, and each is stated as a principle in its manuscript.[^kprin]

**Readings are intervals at stated thresholds.** Every quantity is a closed interval at a declared coverage, and every reading lists the thresholds it was made at. They come in two kinds. *Resolution limits* follow from the instrument: the rank band of a quantile, the frequency resolution $1/T$ of a spectrum of length $T$, the diameter of a disc in pixels. *Decision thresholds* are choices, stated so that they can be changed and argued with: the ratio by which two noise levels must differ, the signal-to-noise ratio above which a peak counts as flicker. A *consistent* reading means "no difference found at these thresholds"; an *inconsistent* one, "a difference larger than these thresholds". A finer instrument can split what a coarser one reads alike. Every report names the set of thresholds it used by its SHA-256 digest.

**Readings are held by instruments.** An instrument is a pair of a transducer and a method. Readings that share both are one instrument, however many shots they cover. Two transducers that agree about a shared emitter, such as a microphone and an image sensor that both see the grid, are not dependent. The emitter is what the constraint is about, and their agreement is the evidence sought.

**Constraints have statuses.** A constraint is **contested** when any reading is inconsistent with it, and the smallest set of readings that cannot hold together is named. It is **corroborated** when at least *three* independent instruments give consistent readings and none contests it. Otherwise it is **undetermined**. Absent readings bear on no constraint, because the processing they list removes traces without contesting the acquisition.

Three instruments is a stricter bar than the geocoder's two disjoint sensor sets, and kage states the consequence without softening it. With the present estimators, a single recording reaches at most two instruments on the grid constraint: the microphone through the hum, and the image sensor through the flicker. Its grid constraint therefore stays undetermined unless contested. That, the manuscript says, is the honest state of one recording read by two transducers.[^kprin]

```chart
{"caption": "kage's classes, by the constraint each tests and whether a reader exists. Each cell counts classes. Click **read** in the status bars: the six built readers sit on the time scale and the light (the three sky clocks), the grid (flicker and its coupling to the hum) and one camera (sensor noise). Click **declared**: rigid geometry, shadows, the scene clocks, and three classes drawn from a sprinter's own body (ballistic flight, stance contact, gait mechanics). Click a **family** to see where the coupling classes, which need the audio, sit.",
 "spec": {"version": "spectacular/v0", "data": {"url": "19-image-classes.csv"},
  "fields": {"constraint": {"type": "nominal", "domain": ["one camera", "one rigid world", "one light", "one time scale", "one grid", "one speed of sound"]},
             "status": {"type": "nominal", "domain": ["read", "declared"], "palette": ["#4c9a6a", "#9a9a9a"]},
             "family": {"type": "nominal"}, "class": {"type": "nominal"}},
  "layout": {"columns": 2},
  "views": [
   {"id": "m", "type": "matrix", "title": "Classes by constraint and status", "x": "status", "y": "constraint", "height": 260},
   {"id": "st", "type": "bars", "title": "Status", "field": "status"},
   {"id": "fam", "type": "bars", "title": "Family", "field": "family"},
   {"id": "cls", "type": "bars", "title": "Class", "field": "class", "height": 420}]}}
```

### Shots and sensor noise

Two readers underpin the rest. A reading made across a cut would mix two recordings, so kage first finds the cuts.[^kshot] Every frame is reduced to 64×36 grey samples. Between consecutive frames it computes two cues: the total-variation distance between 32-bin brightness histograms, $J_h = \tfrac12\lVert h_t - h_{t-1}\rVert_1$, and the mean absolute difference of 16×9 layout thumbnails, scaled and capped at 1. The change score is the larger of the two. The layout cue catches cuts between shots with equal histograms, such as a scene and its mirror image, which histogram methods miss. A frame starts a new shot when its score is at least 0.3 and at least three times the median over the 15 frames either side (so that steady motion does not cut). The jump also must not be a flash: no frame within three after it returns to the frame before. A cut that would leave a shot shorter than 0.4 s is not made. On a synthetic clip of four shots with a three-frame flash, the cuts were read at the exact true frames, and the flash was not cut.

The **sensor-noise** reader tests the one-camera constraint. Photon shot noise and read noise make noise variance a function of intensity, set by the sensor and its gain. Video's gamma encoding flattens that function, so its slope says little. Instead, kage compares the **left and right halves** of the frame: one sensor at one gain gives the same noise curve on both, while lens shading varies radially and so is symmetric. For each 8×8 block it estimates noise with Immerkær's operator, a fixed 3×3 Laplacian-difference kernel whose response to smooth image structure is nearly zero. Blocks are binned by brightness, and each bin is represented by the *lower decile* of its estimates, because texture can only raise an estimate. The decile carries a distribution-free interval from order statistics. A bin differs between the halves when the intervals are disjoint and their nearer ends differ by more than a factor of 1.25; two differing bins make the reading inconsistent.

kage's validation, on synthetic ramps, found the reading linear in the added noise with slope 0.79 (the lower decile of pure Gaussian estimates is a fixed fraction of $\sigma$). The reading was unchanged by x264 compression up to a constant rate factor of 18, halved at 23 and absent from 26 on. Streaming services encode in that range, so the manuscript states plainly that the noise estimate applies to high-quality material only. The halves test separated noise levels differing by half or more in every case, and was undecided near a third.[^kval]

### Metadata is testimony

Container metadata (a device name, an encoder, a creation time, a place) are statements by the file about itself. The reader kage keeps them apart from readings, sorts them into five classes (none, encoding only, device, software, device and software), and never lets them change a finding.[^kground] The class is always self-reported: a file can name a camera it never passed through. Platforms strip most metadata, so "none" and "encoding only" are common and say nothing against a video. Keeping metadata apart is the same stance the whole of Part VI took towards a clip's own clock. What the file says about itself is a claim to check, not a reading.

## The sky as a clock

Several processes in a scene run at rates known far better than any frame clock, and the most precise is the Earth's rotation. The image reader kage reads it three ways, all built in the same days as the geocoder's star system.[^ksky]

### Star fields: the angle without the camera

The first reading is the most elegant result in the image reader, and it rests on a single fact of linear algebra. Take two frames of a star field from a camera fixed to the ground. Between them the sky has turned by an angle $\theta$ about the Earth's axis. The stars are at infinity, so the map between the two images is a pure rotation seen through the camera's intrinsic matrix $K$ (focal length, principal point):

$$H = K\,R_\theta\,K^{-1}.$$

That map can be estimated from star correspondences, up to scale, without knowing $K$. And $H$ is *similar* to the rotation $R_\theta$: the same linear map written in another basis. Similar matrices share their eigenvalues, and a rotation's eigenvalues are $1$, $e^{i\theta}$ and $e^{-i\theta}$, whatever its axis. Normalise $H$ to determinant one, $M = H/\det(H)^{1/3}$, and subtract the identity, $E = M - I$. The eigenvalues of $E$ are $0$, $e^{i\theta} - 1$ and $e^{-i\theta} - 1$. The sum of the principal 2×2 minors of a matrix is the second elementary symmetric function of its eigenvalues, so

$$\sum_{i<j}\bigl(E_{ii}E_{jj} - E_{ij}E_{ji}\bigr) = (e^{i\theta} - 1)(e^{-i\theta} - 1) = 2 - 2\cos\theta = 4\sin^2\tfrac{\theta}{2},$$

and

$$\theta = 2\arcsin\!\Bigl(\tfrac12\sqrt{\textstyle\sum_{i<j}(E_{ii}E_{jj} - E_{ij}E_{ji})}\Bigr).$$

The angle the Earth turned between two frames comes out with no focal length, no principal point and no pointing direction. Divided by the sidereal rate, 15.041″ per second, it gives the real time between the frames; divided by the frame clock's time, it gives the clip's **playback factor**. A star time-lapse reads as, say, 240 times real time. A recording played at the wrong speed is caught.

The identity is exact; the difficulty is noise. When $\theta$ is small, the minors are of order $\theta^2$ while an error $\epsilon$ in the homography's entries enters them at order $\epsilon\theta$ or $\epsilon^2$. The relative error of the angle then behaves like $\epsilon/\theta$: short clips are hard, for the same reason short hum tracks are (Chapter 17). The book's figure tests the formula on random cameras.

```chart
{"caption": "The angle the sky turned, read from the homography between two frames with the minors formula, against the clip's length, for random cameras (focal lengths 800–6000 px, random principal points, random sky axes, random overall scale) and three levels of noise in the homography, expressed as an angle per entry. The rate ratio is read angle over true angle: 1 means a correct playback factor. Click **0.5″ per entry**: correct to a fraction of a per cent from 10 s on, for every camera. Click **50″ per entry**: hopeless under 10 s, usable from a minute. Brush the focal-length histogram to see that the camera does not matter. Synthetic.",
 "spec": {"version": "spectacular/v0", "data": {"url": "19-homography.csv"},
  "fields": {"clip_s": {"type": "quantitative", "title": "time between the frames (s)"}, "rate_ratio": {"type": "quantitative", "title": "read / true angle"},
             "focal_px": {"type": "quantitative", "title": "focal length (px)"},
             "angular_noise": {"type": "nominal", "title": "noise", "domain": ["0.5″ per entry", "5″ per entry", "50″ per entry"]},
             "true_angle_arcsec": {"type": "quantitative", "title": "true angle (arcsec)"}, "read_angle_arcsec": {"type": "quantitative", "title": "read angle (arcsec)"}},
  "layout": {"columns": 2},
  "views": [
   {"id": "rr", "type": "scatter", "title": "Playback factor read from the sky", "x": "clip_s", "y": "rate_ratio", "color": "angular_noise", "pointSize": 4, "height": 340, "span": 2},
   {"id": "n", "type": "bars", "title": "Noise", "field": "angular_noise"},
   {"id": "f", "type": "histogram", "title": "Focal length", "field": "focal_px", "bins": 30}]}}
```

### A disc is its own ruler

A single bright disc, the sun or the moon, gives no homography. But it carries its own ruler. The sun crosses the sky at 15″ per second times the cosine of its declination, and is 31.5′ to 32.6′ across depending on the Earth's distance from it. The moon moves slightly slower, at the sidereal rate less its own orbital motion, and is 29.3′ to 34.1′ across. In real time either disc therefore moves between 0.00618 and 0.00828 of its own diameter per second, about one diameter every two minutes, whatever the lens.[^ksky] The image reader finds the disc as the round region around the brightest pixel and measures its diameter from the area at half maximum, with a 5 % tolerance for bloom. It fits the centroid's motion linearly in time and divides the speed by the diameter. Dividing that by the known band of rates gives the playback factor.

```chart
{"caption": "How fast the sun and the moon cross the sky in units of their own diameter, against declination, for the smallest and largest apparent diameters (and, for the moon, the slowest and fastest orbital motion). Every combination lies between 0.0062 and 0.0083 diameters a second: 120 to 160 s per diameter. Click **Moon**: slower and more spread, because its distance varies more. Brush seconds per diameter above 150 to see which combinations are slowest: high declinations and large discs.",
 "spec": {"version": "spectacular/v0", "data": {"url": "19-discs.csv"},
  "fields": {"declination_deg": {"type": "quantitative", "title": "declination (°)"}, "diameters_per_s": {"type": "quantitative", "title": "diameters per second"},
             "seconds_per_diameter": {"type": "quantitative", "title": "seconds per diameter"}, "body": {"type": "nominal"},
             "diameter_arcmin": {"type": "quantitative", "title": "apparent diameter (′)"}},
  "layout": {"columns": 2},
  "views": [
   {"id": "rate", "type": "scatter", "title": "Rate in diameters per second", "x": "declination_deg", "y": "diameters_per_s", "color": "body", "pointSize": 2.5, "height": 300},
   {"id": "spd", "type": "histogram", "title": "Seconds per diameter", "field": "seconds_per_diameter", "bins": 40},
   {"id": "b", "type": "bars", "title": "Body", "field": "body"},
   {"id": "d", "type": "histogram", "title": "Apparent diameter", "field": "diameter_arcmin", "bins": 20}]}}
```

### A setting disc gives a latitude

When the disc sets behind a level horizon, it gives something more: a place. The visible part of a setting disc is a circular cap. A cap whose chord lies $h$ diameters below the top covers the fraction

$$f(h) = \frac{\phi - \sin\phi}{2\pi}, \qquad \phi = 2\arccos(1 - 2h)$$

of the disc, which kage inverts frame by frame to track how fast the disc sinks, in diameters per second. The whole-disc track before contact gives the rate along the path. Their ratio is the sine of the angle between the path and the horizon, and it is free of scale, of the frame clock and of camera roll, because the horizon itself defines the horizontal.

Spherical geometry then links that angle to latitude. At the horizon a body's altitude changes at $\Omega\cos\varphi\sin A$, with $A$ its azimuth, while it moves across the sky at $\Omega\cos\delta$; setting happens where $\cos A = -\sin\delta/\cos\varphi$. Together,

$$\sin\alpha = \frac{\sqrt{\cos^2\varphi - \sin^2\delta}}{\cos\delta}, \qquad \cos^2\varphi = \sin^2\alpha\,\cos^2\delta + \sin^2\delta.$$

At the equator the sun sets vertically; at high latitudes it slides along the horizon. On 16 August 2009, with a declination of +13.5°, the sun set over Berlin at a path angle of about 35°. Near the horizon, refraction slows the apparent sinking by a factor of about 0.8, which kage carries as a band from 0.75 to 0.95. Without knowing the declination, the angle still bounds the latitude: over every declination the sun or moon can have, the absolute latitude lies in an interval kage computes in closed form. In the manuscript's words, this latitude interval is an inference about where the recording was made, from the recording alone.

```chart
{"caption": "The angle a setting body's path makes with the horizon, against latitude, for seven declinations; the right panel is the apparent angle after refraction flattens it (factor 0.8). Brush latitude around 52.5° (Berlin): at the declination of 16 August 2009 (+13.5°, between the +5° and +15° curves) the path angle is about 35°. Click **+23.4°** (midsummer): the curve ends near 66.6°, where the sun no longer sets. Brush the path-angle histogram low to find the latitudes where sunsets are long.",
 "spec": {"version": "spectacular/v0", "data": {"url": "19-setting.csv"},
  "fields": {"latitude_deg": {"type": "quantitative", "title": "latitude (°)"}, "path_angle_deg": {"type": "quantitative", "title": "path angle to the horizon (°)"},
             "apparent_angle_deg": {"type": "quantitative", "title": "apparent angle, refraction 0.8 (°)"},
             "declination": {"type": "nominal", "domain": ["-23.4°", "-15.0°", "-5.0°", "+0.0°", "+5.0°", "+15.0°", "+23.4°"]}},
  "layout": {"columns": 2},
  "views": [
   {"id": "true", "type": "scatter", "title": "True path angle", "x": "latitude_deg", "y": "path_angle_deg", "color": "declination", "pointSize": 2, "height": 320},
   {"id": "app", "type": "scatter", "title": "Apparent path angle", "x": "latitude_deg", "y": "apparent_angle_deg", "color": "declination", "pointSize": 2, "height": 320},
   {"id": "dec", "type": "bars", "title": "Declination", "field": "declination"},
   {"id": "pa", "type": "histogram", "title": "Path angle", "field": "path_angle_deg", "bins": 45}]}}
```

kage lists further clocks in a scene as classes not yet read. The first is deep-water waves, whose wavelength is $gT^2/2\pi$ for a period $T$. Others are pendulums of period $2\pi\sqrt{L/g}$ and bodies in free fall, and clocks and displays in view, good to about one part in $10^5$. The last is the pulse, which makes skin colour vary at the heart rate in phase across a face, a coherence synthetic faces often lack.[^ksky]

## The sprinter returns as a clock

Three of kage's declared classes come from the subject the programme began with. Under the time-scale and rigid-world constraints its specification lists `ballistic`, `stance_contact` and `gait_mechanics`, to be read from pose in the last step of its build order.[^korder] The book can say why they belong there.

A sprinter at top speed spends part of every stride in the air. During that flight the body's centre of mass is a projectile: no force acts on it but gravity, and its height follows a parabola,

$$z(t) = z_0 + v_z\,t - \tfrac12\,g\,t^2,$$

with $g = 9.81$ m/s². A replay played at a playback factor $p$ shows the same flight on its own frame clock, $t' = p\,t$, so the height against frame time is a parabola with curvature $-g/(2p^2)$. Fit a parabola to the centre of mass over the frames of one flight phase, read its curvature in metres per frame-second squared, and

$$p = \sqrt{\frac{g}{2\,|c|}}.$$

The fit needs heights in metres, which is the "one known length" kage's manuscript says free fall requires. A sprint track supplies one in every frame: the lanes, 1.22 m wide, the same constant that sits in the geocoder's own lane geometry from its first month. A slow-motion replay of the Berlin final could, in this way, report its own playback factor from the athlete's flight. The one-time-scale constraint would then ask whether that factor agrees with the one read from anything else in the shot. The flight phase of a stride lasts on the order of a tenth of a second, a handful of frames at broadcast rates and many more in a replay. The precision of the fit depends on that count. This derivation is the book's; the classes that would carry it are declared, and not yet built.

## What a reader may not say

The two readers share a discipline that is easy to state and harder to keep. They report what the recording carries and what processing could also explain it. They do not report what the recording *is*.

tsuchi says it in its definitions: a report with every imprint present does not show the audio was recorded, and one with imprints absent does not show it was generated. In kage, the statuses say it: absent readings bear on no constraint, because the processing they list removes traces without contesting the acquisition. Both record their own provenance. The report is the product of an activity whose agent is the method at a stated version, which used the file (identified by its SHA-256 digest) and the thresholds (identified by theirs).

And both name the limit that no physical check escapes. An adversary who knows which traces are tested can add them: a synthetic soundtrack with a plausible hum, a rendered frame with a plausible noise curve. What the readers make expensive is *consistency*: hum whose harmonics move together, and flicker whose alias matches the hum's grid at the frame rate in use. Consistency also means a sky that turns at the rate the frame clock implies, and a sprinter who falls at $g$. Each additional constraint a forgery must satisfy is another physical law it must obey together with all the others. At the limit, the cheapest way to satisfy all of them is to point a camera at the world.

[^dates]: File dates of `tsuchi/` (untracked, inside the heihachi repository); geodcat-ap-plus-consumer commit `8354ec1` (2026-12-06 18:25:05); kage's initial commit (2026-12-06 18:25:08).
[^family]: kage `docs/specification.md` (opening) and `README.md`.
[^kintro]: kage `docs/manuscript/kage.tex`, sections "Introduction" and "Principles" (table of constraints).
[^tdefs]: `tsuchi/README.md` §1 (definitions, and "All findings read the same microphone and converter, so none licenses another").
[^tsys]: `tsuchi/README.md` §3.1–3.4; `tsuchi/src/areas.rs`.
[^tscope]: `tsuchi/README.md` §5.
[^kprin]: kage `docs/manuscript/kage.tex`, sections "Principles" and "Constraint statuses".
[^kshot]: kage `docs/manuscript/kage.tex`, section "Shot boundary detection".
[^kval]: kage `docs/manuscript/kage.tex`, sections "Sensor noise" and "Validation" (paragraphs "Shots", "Noise level", "Compression", "Halves"). All clips synthetic, fixed seeds.
[^kground]: kage `docs/manuscript/kage.tex`, section "Self-reported metadata and provenance".
[^ksky]: kage `docs/manuscript/kage.tex`, section "Earth's rotation as a clock" (Proposition on the homography spectrum; discs; setting disc and latitude; other clocks).
[^korder]: kage `docs/specification.md`, the class tree and "Build order" (P8: `ballistic`, `stance_contact`, `gait_mechanics` from pose).

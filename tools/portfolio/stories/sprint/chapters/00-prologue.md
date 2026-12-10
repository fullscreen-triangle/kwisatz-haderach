+++
label = "Prologue"
title = "Nine point five eight"
dek = "One race on a warm Berlin evening, a gap of 1.20 seconds between two sprinters, and the two-year programme that set out to explain it with every computing method it could find."
repos = ["huygens", "hehahe", "homo-veloce"]
+++

On the evening of 16 August 2009, eight men settled into their blocks in the Olympiastadion in Berlin for the final of the 100 metres at the World Championships in Athletics. Less than ten seconds later the race was over and the result was on the board in yellow digits: 9.58. Usain Bolt, twenty-two years old and 1.95 metres tall, had taken 0.11 s off the world record he had set a year earlier in Beijing. Tyson Gay, second in 9.71, lost by 0.13 s, about a metre and a half at the speed the two were running.

The record has stood ever since; the programme's own derivation of January 2026 counts a sixteen-year plateau behind it. The race was filmed from many angles, timed to the hundredth and taken apart in biomechanics reports. It has become a kind of reference object, the number every model of human speed has to reach or explain.

This book is about one sustained attempt to explain it. The attempt was made by a sprinter whose own best over 100 metres was 10.78 seconds, which is a respectable club time and a very long way from Berlin. Over roughly two years he wrote a long series of software tools, each one a different way of asking the same question: what, physically, is the difference between 10.78 and 9.58? The tools wrote the body as coupled oscillators and held the athlete as a database. They recovered a runner's skeleton from broadcast video and built language models of the sprinting literature. And they went below the skin, to the cell, the bloodstream and the gut. Then the question changed shape. The programme stopped asking *how* the race was run and started asking *when*, to the second, it was run. The method built to answer that (reading the European electric grid out of the hum and flicker in footage) turned out to be larger than the race.

What follows is the record of that work. It sets out the theory behind each tool, the equations and what was computed from them, the data each one produced or failed to find, and the places where the numbers moved. Those moving numbers are part of the story. Over the two years the programme called at least six different values the human limit for 100 metres, and the first figure of this prologue lays them side by side.

## The final, ten metres at a time

A 100-metre race is short enough that it can be described almost completely by eleven numbers per runner: the time at which he passed 0, 10, 20 and so on up to 100 metres. Timing systems in major championships record these splits, and biomechanics reports publish them. The repository at the centre of Part I of this book, *hehahe*, carries the Berlin final's splits for all eight finalists. They sit in a Python dictionary called `BERLIN_2009_COMPLETE`, together with each man's reaction time off the gun, height, body mass and age.[^splits] The same table is repeated in three other scripts of that repository. It is the table this book uses for every figure of the race.

From the splits follow the segment speeds. Ten metres divided by the time taken to cover them gives the average speed over each ten-metre stretch. The first segment includes the reaction time and the start from rest, so it is slow for everyone, a little over five metres per second. After that the race is a story told in tenths of a metre per second.

```chart
{"caption": "The Berlin final, ten metres at a time: segment speed (10 m divided by the time to cover it) for all eight finalists, from the split table in hehahe's predictive_model_validation.py. Click 60–70 m, 70–80 m and 80–90 m in the segment list to see who held speed through the part of the race where it is decided; click a runner in the strip to isolate him. The first segment includes the reaction time. The last segment of two runners (Burns, Patton) is not consistent with the rest of their rows; see the text.",
 "spec": {"version": "spectacular/v0", "data": {"url": "00-berlin-splits.csv"},
  "fields": {
   "athlete": {"type": "nominal", "domain": ["Bolt", "Gay", "Powell", "Bailey", "Thompson", "Chambers", "Burns", "Patton"]},
   "segment": {"type": "nominal", "domain": ["0–10 m", "10–20 m", "20–30 m", "30–40 m", "40–50 m", "50–60 m", "60–70 m", "70–80 m", "80–90 m", "90–100 m"]},
   "place": {"type": "nominal"},
   "mid_m": {"type": "quantitative", "title": "distance, segment midpoint (m)"},
   "velocity_ms": {"type": "quantitative", "title": "segment speed (m/s)"},
   "split_s": {"type": "quantitative", "title": "split time (s)"},
   "reaction_s": {"type": "quantitative", "title": "reaction time (s)"},
   "final_s": {"type": "quantitative", "title": "final time (s)"}},
  "layout": {"columns": 2},
  "views": [
   {"id": "speed", "type": "scatter", "title": "Segment speed along the track", "x": "mid_m", "y": "velocity_ms", "color": "athlete", "span": 2, "height": 340},
   {"id": "strip", "type": "strip", "title": "Every segment speed, by runner", "x": "velocity_ms", "y": "athlete", "color": "athlete"},
   {"id": "seg", "type": "bars", "title": "Segment", "field": "segment"},
   {"id": "clock", "type": "scatter", "title": "Split time against distance", "x": "split_s", "y": "mid_m", "color": "athlete"},
   {"id": "react", "type": "scatter", "title": "Reaction time against final time", "x": "reaction_s", "y": "final_s", "color": "athlete"}]}}
```

Several things are visible at once. Over the first 20 metres the field is almost indistinguishable: Bolt, Gay and Asafa Powell all pass 10 m in 1.88 or 1.89 s. Powell, whose reaction time of 0.134 s was faster than Bolt's 0.146 s, is level with Bolt at 30 m. The race is not won in the blocks. Bolt's segment speed climbs past 12 m/s between 40 and 50 m and then stays there, between 11.9 and 12.2 m/s, for the next forty metres. Gay matches him for a while and then hovers just under 12; Powell peaks at 11.76 and fades in the last segment. The difference between first and third is less a matter of top speed than of the length of time each man could hold close to it. Chapter 2's derivation makes that point its own: "Bolt's superiority emerges in Phase IV (velocity maintenance)".[^phase4]

The table has limits that a reader brushing it will find quickly. Its splits are given to the hundredth of a second, so each ten-metre speed is uncertain by about one and a half percent at top speed. For example, 0.83 s and 0.84 s give 12.05 and 11.90 m/s. Bolt's last segment, 12.66 m/s, is the highest in the table, which says as much about rounding as about acceleration in the final strides. And two rows end in ways the rest of the table does not support. Marc Burns is listed at 9.26 s at 90 m and 10.00 s at the line, which would require 13.5 m/s over the last ten metres. Darvis Patton is at 9.29 s at 90 m and 10.34 s at the line, 9.5 m/s. Both finishing times match the results; the 90-metre splits do not sit comfortably with them. The figures in this book use the table as committed and say so.

### Two versions of the same record

The repository holds a second version of the top three's splits. A figure script, `biomechanical_parameter_validation.py`, draws velocity profiles from its own arrays. For Bolt these agree with `BERLIN_2009_COMPLETE` up to 50 metres. They then diverge: 6.29 s at 60 m instead of 6.31, 7.10 instead of 7.14, 7.92 instead of 7.96, 8.75 instead of 8.79.[^setb] Both arrive at 9.58. In the first version Bolt's speed is flat at about 12 m/s from 40 m and rises in the last segment. In the second it peaks at 12.35 m/s between 60 and 70 m and falls to 12.05 m/s at the end. Gay's and Powell's second versions differ from the first throughout.

```chart
{"caption": "Two split tables for the same three runners, both committed to hehahe: set A from predictive_model_validation.py (used for every other figure in this book), set B from the profiles in biomechanical_parameter_validation.py. Click a set to isolate it; brush the scatter between 50 and 100 m to see where the two disagree about where Bolt was fastest.",
 "spec": {"version": "spectacular/v0", "data": {"url": "00-split-sets.csv"},
  "fields": {
   "series": {"type": "nominal", "domain": ["Bolt · A", "Bolt · B", "Gay · A", "Gay · B", "Powell · A", "Powell · B"]},
   "split_set": {"type": "nominal"}, "athlete": {"type": "nominal"},
   "mid_m": {"type": "quantitative", "title": "distance, segment midpoint (m)"},
   "velocity_ms": {"type": "quantitative", "title": "segment speed (m/s)"}},
  "layout": {"columns": 3},
  "views": [
   {"id": "sets", "type": "scatter", "title": "Segment speed, both tables", "x": "mid_m", "y": "velocity_ms", "color": "series", "span": 2, "height": 320},
   {"id": "which", "type": "bars", "title": "Split table", "field": "split_set"},
   {"id": "who", "type": "bars", "title": "Runner", "field": "athlete", "span": 3}]}}
```

The second version puts Bolt's peak between 60 and 70 metres; the first is the one the predictive model was validated against. The book uses set A throughout and states it, because it is the complete table (eight runners, reaction times, anthropometry) and because it is the one the programme's derivations quote.

### Conditions, as the files give them

The weather in the stadium that evening is recorded in two of the programme's manuscripts, and they do not agree. The disagreement is small and is reported here as it stands.

| Quantity | "The Universal Constant" (Oct 2025)[^ch26] | 100 m limit derivation (Jan 2026)[^env] | Enhancement paper (May 2026)[^enh] |
|---|---|---|---|
| Air temperature | 23 °C | 25.3 °C | — |
| Humidity | 40 % | 45 % | — |
| Wind | +0.9 m/s | +0.9 m/s | 0.1 (table column) |
| Pressure | 1013.2 hPa | 1013 hPa | — |
| Track temperature | 26 °C | 28.1 °C | — |
| Gay's time | — | 9.71 s | 9.63 s (in the text) |
| Bolt's peak speed | 12.32 m/s at 52 m | 12.42 m/s (table); 12.47 m/s in a figure script | — |
| Time of the race | 20:37 local | — | — |

A tailwind of +0.9 m/s is a modest assistance; the legal limit for records is +2.0. One of the repositories that appears in Chapter 4 carries a simple solver for its effect, $\Delta t = a\,w\,(1-b|w|)$ with $a=0.055$ and $b=0.03$ for the 100 m. Under it, +0.9 m/s is worth about 0.05 s. The last line of the table matters more than it seems. The race was entered into the programme's geocoder, much later, as a claim of 19:35 Coordinated Universal Time (UTC), which is 21:35 in Berlin's summer time; Chapter 26 of *hehahe* says 20:37 local. Which of these is right is, in the end, the question the last two parts of this book are about.

## What 1.20 seconds means

The gap between 10.78 and 9.58 is 1.20 seconds, 12.5 % of the record. It is easy to say and hard to picture, so it is worth translating into the quantities a physicist would reach for.

Average speed is the simplest. A 9.58 is 10.44 m/s over the whole distance, start included; a 10.78 is 9.28 m/s. The difference, 1.16 m/s, is about the difference between a fast jog and a slow one, sustained for ten seconds.

Distance is more vivid. Imagine a ghost race: the 10.78 runner runs exactly Bolt's race, every phase in the same proportion, but with the clock running 12.5 % slow. This proportional slowing is an assumption, not a model of any real athlete; real slower sprinters lose more in some phases than others. Under it, at the moment Bolt crosses the line the slower runner is at 86.6 metres, 13.4 metres behind. The gap opens almost linearly with time: 3.6 m at three seconds, 8 m at six. The slower runner's top speed in this race is about 10.8 m/s, against 12.2.

```chart
{"caption": "A ghost race, computed: Bolt's set-A splits joined by a monotone cubic, against the same race stretched uniformly in time to finish in 10.78 s (an assumption, not a measurement of anyone). Brush a window of time in the first panel to see where both runners were and how fast they were going; the gap panel shows the distance between them.",
 "spec": {"version": "spectacular/v0", "data": {"url": "00-ghost.csv"},
  "fields": {"runner": {"type": "nominal", "domain": ["9.58 (Berlin splits)", "10.78 (same race, stretched)"]},
   "t_s": {"type": "quantitative", "title": "time since the gun (s)"},
   "x_m": {"type": "quantitative", "title": "distance (m)"},
   "v_ms": {"type": "quantitative", "title": "speed (m/s)"},
   "gap_m": {"type": "quantitative", "title": "gap (m)"}},
  "layout": {"columns": 2},
  "views": [
   {"id": "xt", "type": "scatter", "title": "Distance against time", "x": "t_s", "y": "x_m", "color": "runner", "pointSize": 2},
   {"id": "vt", "type": "scatter", "title": "Speed against time", "x": "t_s", "y": "v_ms", "color": "runner", "pointSize": 2},
   {"id": "gap", "type": "scatter", "title": "The gap, in metres", "x": "t_s", "y": "gap_m", "pointSize": 2},
   {"id": "vx", "type": "scatter", "title": "Speed against distance", "x": "x_m", "y": "v_ms", "color": "runner", "pointSize": 2}]}}
```

Energy and power make the gap steeper than it looks. Kinetic energy per kilogram at top speed is $\tfrac12 v^2$: about 74 J/kg at 12.2 m/s and 58 J/kg at 10.8 m/s, a ratio of 1.27. The power needed simply to push air aside grows with the cube of speed, $P_{\text{drag}} = \tfrac12\rho A C_d v^3$. So at the same frontal area the faster runner spends 1.42 times as much on drag alone. And the time each foot spends on the ground shrinks as speed rises. At the top of a world-class race the contact lasts around 80 to 90 milliseconds, the figures the programme's own Berlin tables give. The vertical force that holds the body up has to be delivered inside that window, at several times body weight.

That last fact is where most modern explanations of sprinting start. A runner's speed is stride length times stride frequency, and at top speed neither is limited by how fast the legs can be swung through the air. It is limited by how much force the foot can put into the track in the few hundredths of a second it is there. A body that is 13 metres faster over 100 metres is, before anything else, a body that hits the ground harder and for less time. Part I of this book begins precisely there, with the body written as springs, oscillators and coupled clocks.

```aside How the ghost race is computed
Let $x_B(t)$ be the distance-time curve through Bolt's eleven split points $(t_k, 10k)$, interpolated by a monotone piecewise cubic (Fritsch–Carlson), so that speed never goes negative between splits. The stretched runner is
$$x_S(t) = x_B\!\left(t/\kappa\right),\qquad \kappa = \frac{10.78}{9.58} = 1.1253,$$
with speed $v_S(t) = v_B(t/\kappa)/\kappa$. Every speed in the stretched race is therefore 11.1 % lower than at the corresponding phase of Bolt's, and every segment takes 12.5 % longer, including the reaction time, which in reality does not stretch. The gap is $x_B(t) - x_S(t)$ for $t \le 9.58$ s. The script that writes the table, `scripts/00-berlin-final.py`, reads the splits from the repository file.
```

## The sprinter and his instruments

The person behind the programme is described in this book only where his decisions shape the work, and his body only by the instruments that measured it. Both choices are deliberate. A 100-metre runner who sets out to understand a world record by measuring himself generates a great deal of personal data; some of it was committed to public repositories along the way. None of it is reproduced here.

The instruments, though, are part of the story, because each one is a different window onto the same body and each later became the input to one of the tools. There were several sports watches, carrying satellite positioning, optical heart-rate sensing and accelerometers, which record position, speed, cadence and heart rate once a second or faster. There was a smart suit, a garment that holds its sensors against the skin. There were smart running shoes, with sensing in the sole, and two foot pods, small inertial units clipped to the laces that report cadence, ground-contact time, vertical oscillation and step length for every stride. Beyond the track there was cardiography, the recording of the heart's activity. There were respiration tests, which measure the gas exchanged at rest and under load, and blood tests. There were also four different kinds of imaging of the legs and a course of ultrasound bone-fragmentation therapy.

Each of these gives a partial answer to the question "what does this body do when it runs?", and none gives the answer a sprint physiologist most wants, which is the force under the foot. A force plate measures that directly; a wristwatch cannot. One thread that runs through this book is the effort to get from what consumer instruments *can* record to what the physics *needs*, and the honest accounting of what cannot be recovered. Chapter 3 contains the cleanest example. It is a demonstration that a shoe pod's contact time and step frequency determine the *mean* vertical force during contact exactly, by conservation of momentum. The *peak* force, by contrast, requires an assumption about the waveform that no pod records.

One recording deserves a mention now because it travels. A single training session from April 2022, a curved sprint recorded at one sample per second, appears in three repositories under three labels. It appears as "Olympic sprinter data" in a comparison script in *huygens*, as `curve_biomechanics.json` among the 400-metre files of *hehahe*, and as `sprintActigraphy.json`, "a 94 s sprint, 42 strides", in the Vitruvius tool. It is the author's own run in each case. Chapters 1 and 3 say so where it appears.

## The arc of the programme

The book is arranged in seven parts, in the order the work was done. The dates of each repository come from its version history and are the latest its work can have started, because each began by importing older material.

**Part I, The body as equations.** The programme began by writing the body as equations: segments, joints and muscles as coupled oscillators, solved for the phases of a sprint, with the Berlin final as the worked case. The work started in a general solver for oscillatory dynamics, *huygens*, whose first Berlin derivation (September 2025) put the limit at 9.18 s. It moved into a dedicated framework, *hehahe*, whose derivations gave 9.56 s in October 2025 and 9.57 ± 0.03 s in January 2026. It later grew a language for musculoskeletal models, Vitruvius, whose primitive is the closed loop. By August 2026 the framework's front page led with that language, and Bolt was no longer on it. Chapters 1 to 3.

**Part II, The athlete as data.** The second approach held the athlete as data. It built a data model of the sprinting body, *homo-veloce*, aimed at the 400 metres. It added the high-resolution reconstruction of position from the satellite receivers of sports watches on a running track; and the reading of whole genomes for variants associated with sprint performance. Chapter 4 onwards.

**Part III, Reading the race from video.** Most of what is known about the fastest runners exists only as footage. Two systems set out to recover a sprinter's body from ordinary video: pose estimation, velocity from frames, and three-dimensional biomechanical models fitted to broadcast clips, down to the maximum-velocity phase of the 9.58.

**Part IV, Language models of sprinting.** The literature on sprinting runs to hundreds of papers. Two systems tried to make it answerable: a framework for distilling small language models on a single domain, and an eight-stage retrieval pipeline over the papers and over postures extracted from races.

**Part V, Inside the body.** Below the skin: the cell as a hierarchy of electrical circuits with adenosine triphosphate (ATP) as the unit of rate. Then what substances do in a sprinter's body, and the gut microbiome as a system of coupled oscillators. All three took the 9.58 as their worked example.

**Part VI, The race on the UTC timeline.** A different question: when, exactly, was the race run? The footage comes from many cameras, and no camera's clock can be trusted. Every camera in the stadium shared one clock, though: the European electric grid, whose frequency wanders by tens of millihertz and is recorded. The hum and the flicker of the lights are a timestamp. The idea became a geocoder that tests a stated place and time against independent emitters: the grid, the sun, aircraft, scheduled sources.

**Part VII, What outgrew the race.** The checks built for the race proved more general than the question. Mains hum read from any recording; a single camera tested against one rigid world, one light and one grid; road friction from probe vehicles; the costs a firm's ledger cannot see. Each took a piece of the geocoder with it.

```repo
huygens hehahe homo-veloce sighthound gospel moriarty-sese-seko space-computer purpose four-sided-triangle nebuchadnezzar mekaneck hippodrome
```

### Every number that was called the limit

The clearest single view of Part I is the sequence of values its manuscripts called the limit of human performance over 100 metres. They were written over four months, by one programme, with different methods; each is quoted from its file. They range from 9.18 s to 9.601 s, and the record itself sits among them.

```chart
{"caption": "Every value the programme's manuscripts gave as the 100 m limit, in order of writing, with the record for reference. Values stated with an uncertainty are drawn as their interval; values stated without one are drawn as short ticks. Click a repository to isolate its claims; brush the interval panel around 9.55–9.60 to see how many different routes arrived in the same tenth of a second.",
 "spec": {"version": "spectacular/v0", "data": {"url": "00-limits.csv"},
  "fields": {"method": {"type": "nominal", "title": "claim"}, "repo": {"type": "nominal", "domain": ["huygens", "hehahe", "record"]},
   "kind": {"type": "nominal"}, "date": {"type": "nominal"},
   "low_s": {"type": "quantitative", "title": "time (s)"}, "high_s": {"type": "quantitative"},
   "order": {"type": "quantitative", "title": "order of writing"}, "value_s": {"type": "quantitative", "title": "stated value (s)"}},
  "layout": {"columns": 2},
  "views": [
   {"id": "claims", "type": "interval", "title": "Stated limits", "low": "low_s", "high": "high_s", "label": "method", "color": "repo", "span": 2},
   {"id": "seq", "type": "scatter", "title": "Value in order of writing", "x": "order", "y": "value_s", "color": "repo"},
   {"id": "repo", "type": "bars", "title": "Repository", "field": "repo"},
   {"id": "kind", "type": "bars", "title": "Stated with or without an uncertainty", "field": "kind", "span": 2}]}}
```

The earliest two, both 9.18 s, come from the same day in September 2025. They come from two different arguments: one about how fast muscle can regenerate ATP, the other about how long the body's internal rhythms can stay synchronised. The 9.56 s of October 2025 comes from a manuscript that reads the record itself, "corrected" by removing the reaction time, as the human limit. The dataset behind its extreme-value statistics is described in prose and nowhere committed. The cluster of January 2026 belongs to a single long derivation whose final arithmetic, step by step, comes to 9.601 s and whose boxed theorem states 9.57 ± 0.03 s. The manuscript keeps visible the point where its first attempt at a correction went the wrong way. Chapter 2 walks through that derivation line by line.

None of this makes the work less interesting. A programme that writes down its limit, then writes it down again with a different method, and keeps both, leaves a better record than one that publishes only the last number. The record is what this book is built from.

## How to read this book

The chapters are long, and they are meant to be read slowly and returned to. Each one explains the theory a tool was built on before it says what the tool computed. The reader who wants only the outcome will find it, usually in the first section. The reader who wants to follow a derivation will find it laid out step by step, with the exact model in a boxed aside.

**The figures are instruments, not illustrations.** Every chart in the book is drawn live from a table of data, and every panel of a chart is linked to the others. Dragging across a range in one panel (a time window, a segment of track, a band of speeds) filters every other panel to the same rows. Clicking a category in a bar list isolates it; clicking empty space clears the selection. Each caption says what to try first. Where a chart shows a model rather than a measurement, its caption says so, and the script that computed it is in the book's source.

**Footnotes cite the record.** Numbers in this book come from the repositories, never from memory, and the footnotes name the file, manuscript or commit each one comes from, linking to it where the repository is public. Where two files disagree, both are given.

**Repository dossiers.** The cards at the end of a section, like the one above, link to dossiers in the appendix: one per repository, with its dates, size, manuscripts and how it fits the programme. Several repositories of the last two parts are private; those are described, and their figures are computed from first principles rather than from their code.

**The account is not finished.** The final pages list what would finish it: four pieces of evidence, none of them in the programme's hands, that would settle when the race was run. Until then the verdict on that question stays where the last check left it, undecided.

[^splits]: `BERLIN_2009_COMPLETE`, [`upward/hundred/predictive_model_validation.py`](https://github.com/fullscreen-triangle/hehahe/blob/HEAD/upward/hundred/predictive_model_validation.py), lines 49–113. The same splits appear in `split_time_analysis.py`, `top_three_finishers.py` and `bolt_model_validation.py` in the same folder.
[^phase4]: [`upward/docs/hundred/limit/sections/race-phases.tex`](https://github.com/fullscreen-triangle/hehahe/blob/HEAD/upward/docs/hundred/limit/sections/race-phases.tex), the key observation under its phase table.
[^setb]: [`upward/hundred/biomechanical_parameter_validation.py`](https://github.com/fullscreen-triangle/hehahe/blob/HEAD/upward/hundred/biomechanical_parameter_validation.py), around line 247 (`times_1`, `times_2`, `times_3`).
[^ch26]: "Chapter 26: The Universal Constant", [`docs/biomechanics/hundred-berlin-metres.tex`](https://github.com/fullscreen-triangle/hehahe/blob/HEAD/docs/biomechanics/hundred-berlin-metres.tex), lines 21 and 71–75 (conditions) and 210–220 (biomechanics).
[^env]: [`upward/docs/hundred/limit/hundred-metres-limit-derivation.tex`](https://github.com/fullscreen-triangle/hehahe/blob/HEAD/upward/docs/hundred/limit/hundred-metres-limit-derivation.tex), environment table, lines 540–552, and the comparison table at lines 570–584; the 12.47 m/s figure is in `upward/hundred/biomechanical_parameter_validation.py`, line 31.
[^enh]: `olduvai-gorge/publications/enhanced-opinion/publication/speed-decomposition-in-elite-sprinters.tex` in hehahe: the records table at lines 824–838 lists the 9.58 with wind 0.1; line 675 gives Gay 9.63.

+++
title = "A library of bodies"
dek = "Thirteen clips of elite athletes, each paired with the pose model's landmarks, became a library; around it grew a biomechanics core with a Hill muscle, a Newton–Euler recursion and a minimum-jerk planner, and a gate that made a language model look at a pose before speaking. Then the project was rewritten as a theory of entropy in a gas of pixels."
part = "video"
repos = ["space-computer"]
+++

The first video pipeline of the programme ended with a list of limits. They were a camera that pans, a scale that is one number, and a second difference that turns a pixel of jitter into twice the acceleration of gravity. Its successor, begun on 10 June 2025, set out to work around them rather than through them. It would not try to extract a world record's biomechanics from one broadcast clip. It would build a library of clips of elite athletes, run the pose model over all of them, and store the landmarks beside the video. On top it would put three things: a three-dimensional biomechanical model, a conversational interface, and a check that the conversation was about what the model had actually seen.

The repository was called space-computer. Its first README introduced it as *"AI-Powered 3D Biomechanical Analysis with Video Integration — Transform elite athlete movement data into interactive, intelligent analysis experiences"*. Its opening paragraph named the athletes: "world-class athletes including Usain Bolt, Didier Drogba, Derek Chisora".[^1] Its first commit, "added models", brought in the whole data directory at once: 145 MB of annotated video, animated GIFs, landmark files and "posture" files. Over the next eight weeks it gained an ingestion layer, a library of biomechanics, a verification system, a mixture-of-experts router and the Turbulance language. On 4 August 2025 it gained a new headline: *"S-Entropy Gas Molecule Biomechanical Analysis with Oscillatory Computing"*.

This chapter reads the library first, then the models stacked on it, then the biomechanics core equation by equation, and ends with the turn of August 2025. As in the previous chapter, no footage is reproduced. Every clip in the repository is cut from broadcast or documentary video that belongs to others, and every figure here is drawn from the landmark numbers the pose model returned.

## Thirteen clips

The library's video lives in `datasources/annotated/`: thirteen video files (`.mp4`), about 111 MB, each with the pose model's skeleton drawn over the original frames in red lines and green dots. Beside each is a landmark file in `datasources/models/`, `<clip>_pose_data.json`, holding the video's dimensions and frame rate. For every frame it holds the 33 MediaPipe landmarks of at most one detected person with an overall confidence.[^2] The landmark files are the scientific content of the library. They are what the rest of this chapter computes from.

The clips span ten sports and events and several kinds of camera.

**Sprinting** has four. `bolt-force-motion` is a side-on broadcast of Bolt in a race, 7.0 s at 1280 × 720 and 29 frames per second, letterboxed. An inset graphic from Southern Methodist University's Locomotor Performance Laboratory plots vertical ground reaction force against time. `beijing` is the start of the Beijing 2008 Olympic men's 100 m, a wide shot of all lanes, 11.9 s at 600 × 480 and 24 fps. `powell-anchor` is the anchor leg of the Beijing 2008 4 × 100 m relay, from the same broadcast. `powell-start` is the longest clip, 52.5 s at 640 × 480. It is a documentary sequence in which the Jamaican sprinter Asafa Powell is fitted with motion-capture markers and filmed in slow motion leaving the blocks in a laboratory. The documentary's own render of his skeleton follows.

**The 400 m** has one: `struggle`, 3.3 s of the Paris 2024 Olympic men's 400 m final in 4K at 59 fps.

**Field sports, and one dance,** account for five. There are two rugby clips (`lomu`, the New Zealand wing Jonah Lomu running over a defender, and `koroibete`, a Wallabies match against South Africa) and a football header (`drogba-header`). The others are a cricket boundary from the 2023 World Cup (`boundary-nz`) and a clip of a dancer in costume before a crowd (`hezvo`).

**Combat sports** have three: boxing (`chisora`, Derek Chisora and an opponent with the referee, background removed), mixed martial arts (`pound`, from an Ultimate Fighting Championship (UFC) bout), and fencing (`popescu`, background removed).

Together the landmark files hold 3,874 frames, of which 2,349 contain a detected pose. Figure 1 lays every one of those frames out on its clip's timeline.

```chart
{"caption": "Every frame of the library (3,874 rows): each dot is a frame at its time within its clip, dark where MediaPipe found a pose and pale where it found none. The bars count frames per clip and split them the same way. Click a clip to isolate it and read its confidence distribution in the histogram; click a sport to compare sports. Brush the confidence histogram to see in which clips and at which moments the model was least sure.",
 "spec": {"version": "spectacular/v0", "data": {"url": "08-frames.csv"},
  "fields": {"t_s": {"type": "quantitative", "title": "time in clip (s)"}, "confidence": {"type": "quantitative", "title": "pose confidence"},
             "clip": {"type": "nominal", "title": "clip", "domain": ["bolt-force-motion", "beijing", "powell-start", "powell-anchor", "struggle", "lomu", "koroibete", "drogba-header", "boundary-nz", "chisora", "pound", "popescu", "hezvo"]},
             "pose": {"type": "nominal", "title": "pose", "domain": ["pose found", "no pose"], "palette": ["#2a6f97", "#d9d9d9"]},
             "sport": {"type": "nominal", "title": "sport"}},
  "layout": {"columns": 2},
  "views": [{"id": "tl", "type": "strip", "title": "Frames along each clip", "x": "t_s", "y": "clip", "color": "pose", "pointSize": 2, "span": 2, "height": 420},
            {"id": "clip", "type": "bars", "title": "Frames per clip", "field": "clip", "color": "pose"},
            {"id": "conf", "type": "histogram", "title": "Pose confidence", "field": "confidence", "bins": 50},
            {"id": "sport", "type": "bars", "title": "Sport", "field": "sport"}]}}
```

## One model, ten sports

The same off-the-shelf pose model, run with the same settings, behaves very differently across the library.

| Clip | Sport | Resolution | fps | Frames | With pose | Rate |
|---|---|---|---|---|---|---|
| bolt-force-motion | 100 m | 1280 × 720 | 29 | 203 | 203 | 1.000 |
| pound | MMA | 1080 × 1920 | 30 | 196 | 194 | 0.990 |
| koroibete | rugby | 1280 × 720 | 24 | 96 | 93 | 0.969 |
| chisora | boxing | 1080 × 1920 | 30 | 264 | 248 | 0.939 |
| lomu | rugby | 1280 × 720 | 29 | 61 | 54 | 0.885 |
| boundary-nz | cricket | 1920 × 1080 | 23 | 243 | 181 | 0.745 |
| powell-start | 100 m (lab) | 640 × 480 | 29 | 1,523 | 935 | 0.614 |
| hezvo | dance | 1280 × 720 | 29 | 74 | 45 | 0.608 |
| drogba-header | football | 1920 × 1080 | 25 | 214 | 126 | 0.589 |
| struggle | 400 m | 3840 × 2160 | 59 | 197 | 109 | 0.553 |
| beijing | 100 m | 600 × 480 | 24 | 286 | 99 | 0.346 |
| powell-anchor | 4 × 100 m | 600 × 480 | 24 | 323 | 62 | 0.192 |
| popescu | fencing | 1080 × 1920 | 30 | 194 | 0 | 0.000 |

The pattern follows from what the model was trained to see. MediaPipe's pose pipeline first finds one person, crops around them and then places the landmarks; it was built for a single person who fills a good part of the frame. A side-on sprinter in a tight broadcast shot (`bolt-force-motion`) and two fighters filling a vertical phone frame (`pound`, `chisora`) suit it. A wide shot of eight lanes in standard definition (`beijing`, `powell-anchor`) gives it eight small people, and it holds one in a third of the frames and in a fifth respectively. The 4K 400 m final is sharp but crowded. The fencing clip, two fencers in white with the background removed, defeated it entirely. Resolution matters less than framing: the lowest-resolution clips are the worst, but the highest-resolution one is only middling.

Detection is not identification. The model returns a skeleton for *some* person, and in two clips that person is not the athlete the clip is named for. In `bolt-force-motion`, a frame at 4 s shows the skeleton on the runner beside Bolt. In `hezvo`, the skeleton is fitted to a spectator, not the dancer. A library of this kind needs a check of identity as well as detection, and the repository's showcase statistics, which count detections, do not supply one.

The continuous run that matters most is in `powell-start`: frames 178 to 889, 712 consecutive frames with a pose, covering the slow-motion block start in the laboratory. It is the cleanest joint-angle series in either repository, and much of this chapter is computed from it. Because the sequence is in slow motion, its times are the video's times, not the athlete's: angles and their order can be read off it, but not real-world rates.

## Skeletons without the pictures

Each landmark file can redraw its athlete without a single pixel of the original. Figure 2 does this for every clip with a pose, thirty frames from each, spread evenly through the detected frames: 11,880 rows of landmark coordinates.

```chart
{"caption": "Thirty frames of skeleton from each of twelve clips, drawn from landmark files alone (11,880 rows). Start by clicking one clip in the bars, then drag across the time histogram to keep a single frame or two: the 3D and side views show that body at that instant. Coordinates are in frame heights, so clips of any resolution share an axis; depth is MediaPipe's single-image estimate. The visibility histogram shows how sure the model was that each point was not hidden; brush its low end to see which joints it doubted.",
 "spec": {"version": "spectacular/v0", "data": {"url": "08-skeletons.csv"},
  "fields": {"t_s": {"type": "quantitative", "title": "time in clip (s)"}, "x": {"type": "quantitative", "title": "image x (frame heights)"},
             "height": {"type": "quantitative", "title": "height in image (frame heights)"}, "depth": {"type": "quantitative", "title": "estimated depth"},
             "visibility": {"type": "quantitative", "title": "visibility"},
             "clip": {"type": "nominal", "title": "clip", "domain": ["bolt-force-motion", "beijing", "powell-start", "powell-anchor", "struggle", "lomu", "koroibete", "drogba-header", "boundary-nz", "chisora", "pound", "hezvo"]},
             "part": {"type": "nominal", "title": "body part", "domain": ["head", "torso", "left arm", "right arm", "left leg", "right leg"],
                      "palette": ["#7f7f7f", "#2f4b7c", "#d45087", "#f95d6a", "#2a9d8f", "#e9a03b"]}},
  "layout": {"columns": 3},
  "views": [{"id": "clip", "type": "bars", "title": "Clip (click one)", "field": "clip"},
            {"id": "sk3", "type": "scatter3d", "title": "Skeleton in 3D", "x": "x", "y": "depth", "z": "height", "color": "part", "pointSize": 3, "span": 2, "height": 420},
            {"id": "time", "type": "histogram", "title": "Time in clip (brush a frame)", "field": "t_s", "bins": 120},
            {"id": "side", "type": "scatter", "title": "Side view", "x": "x", "y": "height", "color": "part", "pointSize": 3},
            {"id": "vis", "type": "histogram", "title": "Visibility of each landmark", "field": "visibility", "bins": 40}]}}
```

These redrawn skeletons are the rights-clean form of the library. They also make plain what a landmark file contains and what it does not. A skeleton has joints, not a body: no limb thickness, no mass, no clothes, no ground. It has one person per frame, chosen by the model. And it has a depth coordinate that is an estimate from a single image: plausible for the near and far side of a body, unreliable as a distance.

## A stack of models

Around the library the repository arranged a stack of models, each answering a question the landmarks alone could not.[^3]

For two-dimensional pose it named a second detector beside MediaPipe: Ultralytics' `yolov8s-pose`, which returns the 17 keypoints of the Common Objects in Context (COCO) convention. Qualcomm's `RTMPose_Body2d` is its fallback (`backend/core/pose_pipeline.py`).

For the third dimension it used **MotionBERT-Lite**, a transformer that lifts a sequence of two-dimensional skeletons to three dimensions (`backend/core/pose3d.py`). It reads a temporal window of 27 frames and pads short clips at the edges.[^4]

```aside Lifting, and why it needs time
A single image cannot fix depth: every point on the ray from the camera through a pixel projects to that pixel. A lifting model resolves the ambiguity with priors. The skeleton's bone lengths are nearly constant, joints bend only certain ways, and real motion is smooth. A model that reads 27 consecutive frames can prefer the three-dimensional sequence whose bones keep their lengths and whose joints move plausibly, among all sequences that project to the observed two-dimensional ones. The output is in the camera's frame and up to scale: the shape and the relative depths of the body, not its distance from the lens.
```

For the content of a clip beyond the skeleton it named Video Swin Transformer features and captions from BLIP-2, the second Bootstrapping Language-Image Pre-training (BLIP) model. For language, it chose Meta-Llama-3-8B-Instruct and Mistral-7B-Instruct-v0.2. Beside them were sentence embeddings for retrieval, SciBERT for scientific text, Coqui's XTTS-v2 for speech and a speech recogniser. All were routed through a "Diadochi" mixture-of-experts layer that sends each question to a suitable model.[^5] A retrieval engine, a query processor and a FastAPI server sit in `orchestration/`. Figure 3 lays the stack out.

```chart
{"caption": "The space-computer stack, as the README and the code connect it, from the clips to the conversation. Click a layer in the bars to keep only the connections into it: 'verification' shows the gate a pose passes before the language model may speak about it; 's-entropy' shows the branch added in August 2025. Click a node in the graph to follow its flows.",
 "spec": {"version": "spectacular/v0", "data": {"url": "08-architecture.csv"},
  "fields": {"source": {"type": "nominal", "title": "from"}, "target": {"type": "nominal", "title": "to"},
             "layer": {"type": "nominal", "title": "layer", "domain": ["data", "vision", "biomechanics", "verification", "language", "s-entropy"]}},
  "layout": {"columns": 3},
  "views": [{"id": "stack", "type": "layers", "title": "From clips to conversation", "source": "source", "target": "target", "span": 2, "height": 480},
            {"id": "layer", "type": "bars", "title": "Layer of the receiving step", "field": "layer"}]}}
```

The README describes a React and Remotion front end in which the clips play beside a 3D model and an analysis panel. Four of its components are committed (`AIAnalysisPanel`, `AthleteSelector`, `VerificationStatus` and the composition `EliteAthleteAnalysis`); the rest lived in a separate repository, referenced by a submodule pointer that the public repository cannot resolve.

## Bones that stretch

A skeleton seen by a camera should obey one strong constraint: its bones do not change length. A thigh is as long in the last frame as in the first. A landmark file can therefore test itself. For each bone, divide its length in every frame by its median length; a perfect tracker of a rigid skeleton, viewed without foreshortening, would give 1 in every frame.

Two things break that ideal. Foreshortening shortens any bone that turns toward or away from the camera. In a side view the shoulders and the pelvis, which lie across the line of sight, therefore nearly vanish and reappear as the torso rotates. And the model's errors lengthen and shorten bones at random. The depth coordinate should repair the first, since a bone turning toward the camera gains in depth what it loses in the image; it cannot repair the second, and may add to it.

Figure 4 runs the test on Powell's slow-motion block start, every second frame of the 712-frame run, for eighteen bones of the limbs and torso.

```chart
{"caption": "Bone lengths in 356 frames of a slow-motion block start, each divided by that bone's median length: 1.0 means the bone kept its length. Left: the skeleton as a graph; click a joint to keep the bones that meet there. Middle: length ratios in the image plane and with MediaPipe's depth included. Right: the image-plane ratio over time, by side. Click 'shoulders' or 'pelvis' in the bars: across the line of sight they shrink almost to nothing in the image, and depth restores much of their length. Click a thigh: in the image it holds within about a tenth.",
 "spec": {"version": "spectacular/v0", "data": {"url": "08-bones.csv"},
  "fields": {"source": {"type": "nominal", "title": "joint"}, "target": {"type": "nominal", "title": "joint"},
             "length_2d_ratio": {"type": "quantitative", "title": "image-plane length / median"},
             "length_3d_ratio": {"type": "quantitative", "title": "length with depth / median"},
             "t_s": {"type": "quantitative", "title": "time in clip (s, slow motion)"},
             "bone": {"type": "nominal", "title": "bone"},
             "side": {"type": "nominal", "title": "side", "domain": ["left", "right", "centre"], "palette": ["#2a9d8f", "#e9a03b", "#2f4b7c"]}},
  "layout": {"columns": 3},
  "views": [{"id": "graph", "type": "network3d", "title": "Skeleton graph", "source": "source", "target": "target", "height": 380},
            {"id": "r2", "type": "histogram", "title": "Length ratio, image plane", "field": "length_2d_ratio", "bins": 80},
            {"id": "r3", "type": "histogram", "title": "Length ratio, with depth", "field": "length_3d_ratio", "bins": 80},
            {"id": "ts", "type": "scatter", "title": "Image-plane ratio over time", "x": "t_s", "y": "length_2d_ratio", "color": "side", "pointSize": 2},
            {"id": "bone", "type": "bars", "title": "Bone", "field": "bone", "span": 2}]}}
```

The test sorts the bones into three groups. The thighs and shanks, long and moving mostly in the image plane, keep their image length to within 6 to 14 % (standard deviation of the ratio). The shoulders and the pelvis, which a side view sees edge-on, vary wildly in the image, by 87 % and 35 %. With depth included the variation falls to 20 % and 16 %, so MediaPipe's depth carries real information exactly where foreshortening is the cause. The flanks, from shoulder to hip, and the forearms go the other way: depth makes them worse, 12–16 % in the image and 31–36 % with depth. The reason is that the model's depth estimates for the shoulders and hips disagree from frame to frame. A single-image depth helps where geometry hides a bone and hurts where the bone was already visible. A temporal lifting model of the kind the repository named is the standard answer to both.

## Seeing before speaking

The repository's most distinctive idea is a gate between the pose model and the language model. A language model asked about an athlete's posture will answer fluently whether or not the pose data supports the answer. `backend/core/pose_understanding.py` requires the system to show that it has understood a pose before it is allowed to analyse it.[^6]

The gate has four steps. First, the pose is rendered as a stick figure in the COCO convention (`PoseSkeletonRenderer`). Second, a rule-based describer turns the joint positions into a sentence: whether the arms are raised, the knees bent, the body leaning. Third, Stable Diffusion v1.5 generates an image from that sentence. Fourth, both images, the rendered skeleton and the generated picture, are embedded with Contrastive Language–Image Pre-training (CLIP) ViT-B/32, and their cosine similarity must reach **0.7**:

$$
\frac{\mathbf e_{\text{rendered}} \cdot \mathbf e_{\text{generated}}}{\lVert \mathbf e_{\text{rendered}} \rVert\, \lVert \mathbf e_{\text{generated}} \rVert} \ \ge\ 0.7 .
$$

Only then does the analysis proceed. The logic is a round trip: from pose to words to a picture and back to a comparison with the pose. If the words misdescribe the pose, the generated picture will not resemble the skeleton and the gate stays shut. It is a test of the description, which is the part of the chain a language model would build on. It is also an early form of a principle that recurs throughout the programme: a system's claim about what it sees should be checkable by something other than the system making it.

## From landmarks to joints, centre of mass and speed

The ingestion layer, `AthleteDataIngestion` in `backend/core/data_ingestion.py`, turns a landmark file into named joints and motion metrics.[^7] Frame $n$ gets the timestamp $t_n = n / \text{fps}$. The centre of mass is approximated as the mean of four joints, the two shoulders and the two hips. Speed is the finite-difference speed of that point,

$$
v_n = \frac{\lVert \mathbf c_n - \mathbf c_{n-1} \rVert}{t_n - t_{n-1}}, \qquad d_{\text{total}} = \frac{1}{30} \sum_n v_n ,
$$

where the total distance assumes 30 frames per second whatever the clip's own rate.

Foot strikes are found as local extrema of each ankle's vertical coordinate: a frame is a strike when the ankle's $y$ is below its value in the frames on either side. Stride time is the interval between successive strikes of the same foot, and stride frequency is its reciprocal, $f_{\text{stride}} = 1 / \overline{T}_{\text{stride}}$. In image coordinates $y$ grows downward, so a minimum of $y$ is the ankle's highest point in the frame rather than its contact with the ground. For a periodic gait the label does not change the frequency, since highest points recur at the same rate as contacts.

The detector's behaviour on real landmarks shows why biomechanics filters first. Applied to the raw ankle series of the `bolt-force-motion` clip, it finds 32 "strikes" of the left foot and 39 of the right in seven seconds. The per-foot frequencies are then 4.7 and 5.6 Hz, twice any sprinter's: most of the minima are jitter. After a zero-phase Butterworth filter at 6 Hz, the counts fall to 21 and 23 and the frequencies to 3.0 and 3.3 Hz. At 3 Hz they fall to 10 and 8, and 1.6 and 1.3 Hz. The number follows the filter's cutoff rather than settling on the runner's cadence. With two or three frames per contact and a pixel of jitter, an event detector on a single landmark needs a higher frame rate or a model of the gait cycle, fitted as a whole.

## The body in segments

Inverse dynamics needs more than joint positions: it needs the mass, the centre of mass and the moment of inertia of each body segment. These cannot be measured on a living athlete from video, and biomechanics takes them from anthropometric tables compiled from cadaver studies and imaging. `orchestration/biomech_core/segments.py` embeds two of them.[^8]

| Segment | Dempster–Winter mass fraction | Zatsiorsky–de Leva (male) mass fraction | de Leva CoM from proximal end |
|---|---|---|---|
| Head and neck | 0.081 | 0.0694 | 0.5002 |
| Trunk | 0.497 | 0.4346 | 0.5138 |
| Upper arm | 0.028 | 0.0271 | 0.5772 |
| Forearm | 0.016 | 0.0162 | 0.4574 |
| Hand | 0.006 | 0.0061 | 0.7900 |
| Thigh | 0.100 | 0.1416 | 0.4095 |
| Shank (leg) | 0.0465 | 0.0433 | 0.4459 |
| Foot | 0.0145 | 0.0137 | 0.4415 |

The two tables differ most where a sprinter differs most from an average subject. Dempster's thigh is a tenth of the body's mass; de Leva's is 14 %, and its trunk correspondingly lighter. Each segment's centre of mass lies a fixed fraction $c_i$ along the line from its proximal to its distal joint,

$$
\mathbf r_i = \mathbf p_{\text{prox}} + c_i\,(\mathbf p_{\text{dist}} - \mathbf p_{\text{prox}}), \qquad \mathbf r_{\text{CoM}} = \frac{\sum_i m_i \mathbf r_i}{\sum_i m_i},
$$

and its moment of inertia about its own centre follows from a radius of gyration $\rho_i$ given as a fraction of the segment's length $L_i$: $I_i = m_i (\rho_i L_i)^2$. The tables include female values as well.

Applied to the landmarks, the two estimates of the centre of mass differ systematically. In Powell's block start the four-joint mean of the ingestion layer sits 24 to 40 pixels above the segment-weighted centre computed with de Leva's fractions. The mean sits higher because it leaves out the legs, which in de Leva's table carry about two-fifths of the body's mass. Figure 5 shows both.

## Kinematics, and the six-hertz filter

The biomechanics core's kinematics module, `kinematics.py`, computes joint angles in two dimensions from vectors. In three dimensions it builds orthonormal segment frames with cross products and decomposes them into Euler angles in an `xyz` sequence.[^9] Angular velocity is a central difference,

$$
\omega[n] = \frac{\theta[n+1] - \theta[n-1]}{t[n+1] - t[n-1]},
$$

with one-sided differences at the ends, followed by a second-order **Butterworth low-pass filter** applied forward and backward (`signal.butter(2, f_c / f_N)` with `filtfilt`), at a default cutoff of $f_c = 6$ Hz with $f_N = f_s / 2$. The same filter is applied to angular acceleration and to linear velocity and acceleration. Filtering of this kind is the standard practice of laboratory biomechanics, and it is the answer to the noise problem that the previous chapter's second differences exposed.

```aside The Butterworth filter, exactly
A Butterworth low-pass of order $N$ has the flattest possible passband: its power gain is $|H(f)|^2 = 1 / \bigl(1 + (f / f_c)^{2N}\bigr)$, falling to one half at the cutoff $f_c$ and by $6N$ dB per octave above it. The digital version is obtained by the bilinear transform. For $N = 2$, with $K = \tan(\pi f_c / f_s)$,

$$
b_0 = \frac{K^2}{1 + \sqrt2 K + K^2},\quad b_1 = 2 b_0,\quad b_2 = b_0,\qquad a_1 = \frac{2(K^2 - 1)}{1 + \sqrt2 K + K^2},\quad a_2 = \frac{1 - \sqrt2 K + K^2}{1 + \sqrt2 K + K^2}.
$$

At $f_c = 6$ Hz and $f_s = 29$ Hz these are $b = (0.218, 0.436, 0.218)$ and $a = (1, -0.318, 0.190)$. Running the filter forward and then backward (`filtfilt`) squares the gain, so the effective order is four, and cancels the phase delay, so a filtered peak stays at the time it occurred. Event detection then uses threshold crossings of the filtered series, timed by linear interpolation between samples, $t^* = t_0 + (\theta^* - \theta_0)(t_1 - t_0) / (\theta_1 - \theta_0)$.
```

Figure 5 applies the module's procedure to Powell's 712-frame block start.

```chart
{"caption": "A slow-motion block start, 712 frames of landmarks. Left column: the left knee angle, and its angular velocity by central difference, raw and after the 6 Hz zero-phase Butterworth filter of kinematics.py. Right column: the centre of mass by two methods, the ingestion layer's mean of shoulders and hips and the segment-weighted centre with de Leva's fractions, both coloured by time; and the trunk's lean from vertical. Brush the knee-angle panel around a deep flexion to see where the body was at that moment; brush the trunk histogram above 90° to keep the set position, with the shoulders below the hips. Times are video times of a slowed sequence.",
 "spec": {"version": "spectacular/v0", "data": {"url": "08-powell.csv"},
  "fields": {"t_s": {"type": "quantitative", "title": "time in clip (s, slow motion)"},
             "left_knee_deg": {"type": "quantitative", "title": "left knee angle (°)"},
             "left_knee_w_raw_dps": {"type": "quantitative", "title": "angular velocity (°/s, video time)"},
             "left_knee_w_filtered_dps": {"type": "quantitative", "title": "angular velocity (°/s, video time)"},
             "com_4joint_x_px": {"type": "quantitative", "title": "x (px)"}, "com_4joint_y_px": {"type": "quantitative", "title": "height (px)"},
             "com_segments_x_px": {"type": "quantitative", "title": "x (px)"}, "com_segments_y_px": {"type": "quantitative", "title": "height (px)"},
             "trunk_lean_deg": {"type": "quantitative", "title": "trunk lean from vertical (°)"}},
  "layout": {"columns": 2},
  "views": [{"id": "knee", "type": "scatter", "title": "Left knee angle", "x": "t_s", "y": "left_knee_deg", "pointSize": 2, "height": 220},
            {"id": "c4", "type": "scatter", "title": "Centre of mass: mean of shoulders and hips", "x": "com_4joint_x_px", "y": "com_4joint_y_px", "color": "t_s", "pointSize": 2, "height": 220},
            {"id": "wraw", "type": "scatter", "title": "Knee angular velocity, central difference", "x": "t_s", "y": "left_knee_w_raw_dps", "pointSize": 2, "height": 220},
            {"id": "cw", "type": "scatter", "title": "Centre of mass: segment-weighted (de Leva)", "x": "com_segments_x_px", "y": "com_segments_y_px", "color": "t_s", "pointSize": 2, "height": 220},
            {"id": "wf", "type": "scatter", "title": "Knee angular velocity, Butterworth 6 Hz, zero phase", "x": "t_s", "y": "left_knee_w_filtered_dps", "pointSize": 2, "height": 220},
            {"id": "lean", "type": "histogram", "title": "Trunk lean", "field": "trunk_lean_deg", "bins": 60}]}}
```

The sequence reads as a block start should. In the set position the trunk leans beyond horizontal, up to 117° from vertical, the hips higher than the shoulders; as the sprinter drives out it rises through 90° to about 40°. The knee angles span 70° to 170°: deep flexion in the blocks, near-full extension at the end of each push. The filter's effect here is modest. Raw angular velocity has a standard deviation of 54 °/s and the filtered one 45 °/s, because the slow motion stretches every movement in video time until most of it lies below 6 Hz. The filter removes the frame-to-frame jitter while leaving the pushes intact. The same cutoff on a real-time 29 fps clip of a sprinter at full speed would sit close to the step frequency, and would cost more signal.

## Inverse dynamics, with moments

The kinetics module, `kinetics.py`, implements the recursion that the previous repository had left with its moment term at zero.[^10] Inverse dynamics starts at the most distal segment, the foot, where the external force is known (from a force plate, or from a model of the ground reaction), and works up the chain. For each segment, Newton's law gives the force at its proximal joint, and Euler's law gives the moment:

$$
\mathbf F_{\text{prox}} = m\,\mathbf a_{\text{CoM}} - m\,\mathbf g - \mathbf F_{\text{dist}},
$$

$$
\mathbf M_{\text{prox}} = I\boldsymbol\alpha - (\mathbf p_{\text{prox}} - \mathbf p_{\text{CoM}}) \times \mathbf F_{\text{prox}} - (\mathbf p_{\text{dist}} - \mathbf p_{\text{CoM}}) \times \mathbf F_{\text{dist}} - \mathbf M_{\text{dist}} - \mathbf M_{\text{ext}},
$$

where the distal force and moment of each segment are the negatives of the proximal ones of the segment below it, $\mathbf F_{\text{dist}} = -\mathbf F^{(\text{child})}_{\text{prox}}$, by Newton's third law. The sign conventions here follow the structure of the code.

From the joint moments follow the quantities a coach can use. Joint power is $P = \mathbf M \cdot \boldsymbol\omega$, positive when a muscle group generates energy and negative when it absorbs it; work is its time integral. Segment energy is

$$
E = \tfrac12 m \lVert \mathbf v_{\text{CoM}} \rVert^2 + \tfrac12 I \lVert \boldsymbol\omega \rVert^2 + m g h ,
$$

with the segment's angular velocity estimated from the relative velocity of its ends, $\boldsymbol\omega = \hat{\mathbf e} \times \mathbf v_{\text{rel}} / L$. The module also computes joint reaction forces and the centre of pressure.

For a sprint, the recursion bridges what video can give and what the race is decided by. Video gives segment accelerations; the race is decided by the moments the hip and knee extensors produce during a contact of a tenth of a second. Its inputs are the accelerations that the previous section's filter shapes, which is why the choice of cutoff is a choice about the answer.

## The muscle

Moments are produced by muscles, and the muscle module, `muscle.py`, is a Hill-type model. A Hill-type model is the standard description of a muscle as a contractile element, whose force depends on its activation, its length and its speed, in parallel with a passive elastic element.[^11]

The **active force–length** relation is a Gaussian in the fibre length normalised by its optimum, $\tilde\ell = \ell / \ell_0$:

$$
f_L(\tilde\ell) = \exp\!\left[ -\left( \frac{\tilde\ell - 1}{0.4} \right)^2 \right], \qquad \tilde\ell \in [0.4,\ 1.6] .
$$

A fibre is strongest at its optimal length, where the overlap of actin and myosin filaments is greatest, and weaker when shortened or stretched.

The **force–velocity** relation uses the velocity normalised by the maximum shortening velocity, $\tilde v = v / v_{\max}$ with $v_{\max} = 10\,\ell_0$ per second by default. For shortening ($\tilde v < 0$) it is Hill's hyperbola with $a / F_0 = 0.25$; for lengthening it rises to a plateau near 1.8 times the isometric force:

$$
f_V(\tilde v) = \frac{1 + \tilde v}{1 - \tilde v / 0.25}\quad (\tilde v < 0), \qquad f_V(\tilde v) = 1.8 - 0.8\,\frac{1 + \tilde v}{1 + 2\tilde v}\quad (\tilde v \ge 0) .
$$

The **passive** element pulls only beyond the optimal length, $f_P = 0.2\, e^{10(\tilde\ell - 1) - 1}$ for $\tilde\ell > 1$. The force transmitted along the tendon, for a fibre at pennation angle $\phi$ and activation $a$, is

$$
F = \bigl[ a\, f_L(\tilde\ell)\, f_V(\tilde v)\, F_0 + f_P(\tilde\ell)\, F_0 \bigr] \cos\phi .
$$

```chart
{"caption": "The Hill muscle of muscle.py. Left: active and passive force against fibre length (1 = optimal length). Middle: force against shortening (negative) and lengthening (positive) velocity, as fractions of the maximum. Right: the power of a shortening fibre, force times speed, which peaks at about 31 % of the maximum shortening speed. Click a curve in the bars to isolate it; brushing one panel hides the curves that panel does not draw, so click empty space to clear it.",
 "spec": {"version": "spectacular/v0", "data": {"url": "08-hill.csv"},
  "fields": {"length_norm": {"type": "quantitative", "title": "fibre length / optimal length"},
             "velocity_norm": {"type": "quantitative", "title": "velocity / maximum shortening velocity"},
             "force_norm": {"type": "quantitative", "title": "force / isometric force"},
             "power_norm": {"type": "quantitative", "title": "power / (F₀ v_max)"},
             "curve": {"type": "nominal", "title": "curve", "domain": ["active force–length", "passive force–length", "force–velocity, shortening", "force–velocity, lengthening"],
                       "palette": ["#2a6f97", "#9ecae1", "#d62728", "#f4a582"]}},
  "layout": {"columns": 3},
  "views": [{"id": "fl", "type": "scatter", "title": "Force–length", "x": "length_norm", "y": "force_norm", "color": "curve", "pointSize": 3},
            {"id": "fv", "type": "scatter", "title": "Force–velocity", "x": "velocity_norm", "y": "force_norm", "color": "curve", "pointSize": 3},
            {"id": "pw", "type": "scatter", "title": "Power while shortening", "x": "velocity_norm", "y": "power_norm", "color": "curve", "pointSize": 3},
            {"id": "curve", "type": "bars", "title": "Curve", "field": "curve", "span": 3}]}}
```

The force–velocity curve is the physiological reason a faster leg pushes with less force. At a quarter of its maximum shortening speed a fibre produces $0.75 / 2 = 0.375$ of its isometric force; at half, only 0.17. The power it delivers, $P = F \cdot |v|$, is zero at both ends and peaks in between. With $u = -\tilde v$,

$$
\frac{P}{F_0 v_{\max}} = \frac{u(1 - u)}{1 + 4u}, \qquad \frac{dP}{du} = 0 \ \Rightarrow\ 4u^2 + 2u - 1 = 0 \ \Rightarrow\ u^* = \frac{\sqrt5 - 1}{4} \approx 0.309 ,
$$

where the force is also about 0.31 of its maximum and the power $0.095\,F_0 v_{\max}$. A sprinter's step frequency is bounded in part by this curve: to take steps faster the leg's muscles must shorten faster, and past the power peak each faster contraction delivers less. Bolt's README frequencies, nearly constant at 4.5 Hz from 20 m on while his steps lengthened, sit naturally in that picture.

```aside Activation dynamics
A muscle does not switch on instantly. `muscle.py` models activation $a$ as following the neural excitation $u$ with first-order dynamics and different time constants for rising and falling:

$$
\dot a = \frac{u - a}{\tau(u, a)}, \qquad \tau = \begin{cases} \tau_{\text{act}} = 10\ \text{ms}, & u > a, \\ \tau_{\text{deact}} = 40\ \text{ms}, & u \le a, \end{cases}
$$

integrated by forward Euler and clipped to $[0, 1]$. With $\tau_{\text{act}} = 10$ ms a muscle reaches 63 % of full activation 10 ms after the command, well inside a ground contact of 80 to 120 ms. Switching it off is four times slower: falling to a tenth takes $40 \ln 10 \approx 92$ ms, about one whole contact. Each stride must therefore begin relaxing a muscle almost a contact in advance, one more constraint on how fast the legs can cycle.
```

The module also defines a standard set of muscles, their moment arms about the joints, and an optimisation of excitations that finds the muscle commands reproducing a given set of joint moments.

## Smoothness as a principle

How does the nervous system choose one movement among the infinitely many that reach the same goal? One answer, from Flash and Hogan's studies of arm movements, is that it minimises jerk, the rate of change of acceleration, integrated over the movement. `optimization.py` implements it.[^12]

Consider a movement of duration $T$ from $x_0$ to $x_f$, with given velocities and accelerations at both ends. The trajectory that minimises $\int_0^T \dddot x^2\, dt$ is a quintic polynomial in normalised time $\tau = t / T$:

$$
x(\tau) = \sum_{i=0}^{5} c_i \tau^i, \qquad c_0 = x_0,\quad c_1 = v_0 T,\quad c_2 = \tfrac12 a_0 T^2 ,
$$

with the remaining three coefficients fixed by the conditions at the end,

$$
\begin{pmatrix} 1 & 1 & 1 \\ 3 & 4 & 5 \\ 6 & 12 & 20 \end{pmatrix} \begin{pmatrix} c_3 \\ c_4 \\ c_5 \end{pmatrix} = \begin{pmatrix} x_f - x_0 - v_0 T - \tfrac12 a_0 T^2 \\ v_f T - v_0 T - a_0 T^2 \\ a_f T^2 - a_0 T^2 \end{pmatrix} .
$$

From rest to rest the solution reduces to the familiar $x = x_0 + (x_f - x_0)(10\tau^3 - 15\tau^4 + 6\tau^5)$. Its velocity is a bell peaking at 1.875 times the average speed at mid-movement, and its jerk integral is $720\,(x_f - x_0)^2 / T^5$.

```chart
{"caption": "Minimum-jerk trajectories of optimization.py over a normalised movement (distance 1, duration 1): from rest to rest, from rest to arriving at 1.5 times the average speed, and from leaving at that speed to arriving at rest. Position, velocity, acceleration and jerk against normalised time. Click a case in the bars; brush a stretch of time in any panel to see the other quantities there. The rest-to-rest velocity is the bell that arm-reaching experiments measure.",
 "spec": {"version": "spectacular/v0", "data": {"url": "08-minjerk.csv"},
  "fields": {"tau": {"type": "quantitative", "title": "normalised time τ"}, "position": {"type": "quantitative", "title": "position"},
             "velocity": {"type": "quantitative", "title": "velocity"}, "acceleration": {"type": "quantitative", "title": "acceleration"},
             "jerk": {"type": "quantitative", "title": "jerk"},
             "case": {"type": "nominal", "title": "boundary conditions"}},
  "layout": {"columns": 2},
  "views": [{"id": "x", "type": "scatter", "title": "Position", "x": "tau", "y": "position", "color": "case", "pointSize": 2, "height": 220},
            {"id": "v", "type": "scatter", "title": "Velocity", "x": "tau", "y": "velocity", "color": "case", "pointSize": 2, "height": 220},
            {"id": "a", "type": "scatter", "title": "Acceleration", "x": "tau", "y": "acceleration", "color": "case", "pointSize": 2, "height": 220},
            {"id": "j", "type": "scatter", "title": "Jerk", "x": "tau", "y": "jerk", "color": "case", "pointSize": 2, "height": 220},
            {"id": "case", "type": "bars", "title": "Case", "field": "case", "span": 2}]}}
```

The same module offers a second principle, least action. The trajectory is written as the straight line between the endpoints plus a sine series, $x(t) = x_0 + (x_f - x_0)\, t / T + \sum_i c_i \sin(i\pi t / T)$. The coefficients are found by numerically minimising the action $S = \int (T_{\text{kin}} - V)\, dt$. Two measures let a measured movement be scored against these ideals. One is a cost of transport, energy spent per unit mass and distance, $\text{CoT} = \int \dot E\, dt / (m\, d)$; the other is a jerk-optimality index $\sum \lVert \dddot x \rVert^2$. For a sprinter's swing leg, which must leave the ground moving and arrive at the next contact moving, the boundary conditions are of the second and third kinds in Figure 7, not the first.

## Standing, and its statistics

The stability module, `stability.py`, carries the clinical side of posture analysis.[^13] Its central construction is the **95 % prediction ellipse** of the centre of pressure. Let $\lambda_1$ and $\lambda_2$ be the eigenvalues of the covariance matrix of the centre-of-pressure positions. The ellipse that would contain 95 % of new samples from the same distribution has semi-axes $\sqrt{\chi^2_{0.95,2}\, \lambda_i}$ along the eigenvectors and area

$$
A_{95} = \pi \sqrt{\chi^2_{0.95,2}\,\lambda_1}\,\sqrt{\chi^2_{0.95,2}\,\lambda_2}, \qquad \chi^2_{0.95,2} = 5.991 .
$$

Beside it are limits of stability and the Romberg quotient (sway with eyes closed divided by sway with eyes open). There are also approximate entropy ApEn$(m = 2, r = 0.2)$, which measures how predictable the sway is, detrended fluctuation analysis, which measures its long-range correlation, and sway-density analysis. Together with the stabilography of the previous repository, these make a complete toolkit for a body standing still. As the previous chapter found for the set position, video landmarks rarely resolve sway that small; the toolkit is written for a force plate.

## Two files that are not measurements

The library's `datasources/posture/` folder holds five files whose names suggest the Berlin final.[^14] Two are large: `berlin_biomechanics_analysis.json`, 521 frames, and `bolt_100m_record_side_biomechanics_analysis.json`, 6,837 frames. Each frame carries five joint angles (hip, knee, ankle, shoulder, elbow), a centre of mass in three coordinates, a ground reaction force (vertical, horizontal, impact) and balance metrics. Two are one-line summaries, `berlin_mannequin.json` and `bolt_100m_record_side_mannequin.json`. They give a velocity of 6.80 and 5.40, a "technique score" of 0.727 and 0.800 and a "power output" of 1,887 and 1,378. They are timestamped 19 and 20 February 2025, before either repository existed. The fifth, `berlin_motion_analysis.json`, has 521 frames with no pose in any of them and a summary reading "Consistent movement patterns detected".

The two large files do not behave like joint-angle time series. Figure 8 sets their knee angles beside two series computed from the library's landmark files.

```chart
{"caption": "Knee angles frame by frame from four sources: the two posture files in datasources/posture/ (first 521 frames of each) and two series computed from MediaPipe landmarks (the slow-motion block start and the broadcast sprint clip). Click a source in the bars to see its angle trace and the distribution of its frame-to-frame changes. The landmark series change by about 1° and 6° per frame and trace a gait; the posture files change by about 60° per frame, the mean difference of two independent draws from a uniform distribution on 0–180°.",
 "spec": {"version": "spectacular/v0", "data": {"url": "08-posture.csv"},
  "fields": {"frame_index": {"type": "quantitative", "title": "frame"}, "knee_deg": {"type": "quantitative", "title": "knee angle (°)"},
             "knee_step_deg": {"type": "quantitative", "title": "change from previous frame (°)"},
             "source": {"type": "nominal", "title": "source", "domain": ["landmarks: powell-start", "landmarks: bolt-force-motion", "posture file: berlin", "posture file: bolt_100m_record_side"],
                        "palette": ["#2a6f97", "#2a9d8f", "#d62728", "#f4a582"]}},
  "layout": {"columns": 2},
  "views": [{"id": "src", "type": "bars", "title": "Source", "field": "source"},
            {"id": "trace", "type": "scatter", "title": "Knee angle by frame", "x": "frame_index", "y": "knee_deg", "color": "source", "pointSize": 2},
            {"id": "step", "type": "histogram", "title": "Frame-to-frame change", "field": "knee_step_deg", "bins": 90},
            {"id": "ang", "type": "histogram", "title": "Knee angle", "field": "knee_deg", "bins": 60}]}}
```

In both posture files every joint angle spans the whole range from 0° to 180° with a mean near 90°. The mean absolute change from one frame to the next is about 60°: 59.4° for the knee in the Berlin file and 62.4° in the other. For two independent draws from a uniform distribution on $[0, 180]$, the expected absolute difference is exactly $180 / 3 = 60$°. The vertical ground reaction force spans 500 to 1,500 N with a mean near 1,000. A knee measured by a camera changes by a few degrees per frame, as the landmark series do: 1.4° in the slow-motion start, 6.0° in the broadcast sprint. The posture files have the statistical signature of independent uniform random numbers, and the code that generated them is in neither repository. They are shown here as what they are, placeholders in the shape of an analysis, and none of the book's arguments rests on them.

## The Berlin race in the library

The README's dataset table lists "Usain Bolt | Sprint | 100m World Record", and its first component example plays `/datasources/annotated/usain_bolt_final.mp4`.[^15] No file of that name is in the library. The Bolt clip is `bolt-force-motion`, which the repository's visualisation notes map to Bolt. It is a broadcast of a race in which Bolt runs, beside a laboratory's force trace; the README does not say which race, and the skeleton, as noted, is at times on a neighbouring runner.

The animation the moriarty README embedded as "Berlin 2009 Maximum Velocity Phase", and which was missing from that repository, is here: `datasources/gif/annotated_hundred-side.gif`. It is eight seconds long, at 12.5 frames per second, in a 180 × 320 portrait crop that follows Bolt side-on at top speed. The background is removed and the skeleton and width figures are overlaid. It is broadcast-derived, and it is not reproduced in this book. Neither repository's committed outputs contain a stride, velocity or contact time for Bolt computed from video. The Berlin numbers in this part of the book are the README's tables of the previous chapter.

The design documents add one more layer. `docs/use-cases.md` describes a "Case Study: Olympic Sprinter Training" in which uploaded slow-motion training footage led to "0.13 second improvement in personal best". In it, stride frequency rose from 4.9 to 5.1 Hz and stride length fell from 2.31 to 2.28 m. No data, athlete or source accompanies it. It is a scenario for the product the repository aimed to become, written in the form of a result, and it is read here as a scenario.

## The turn: a gas of pixels

On 4 August 2025 the README's headline changed to *"S-Entropy Gas Molecule Biomechanical Analysis with Oscillatory Computing — Transform human movement into gas volume entropy states for ultimate computational efficiency"*. A manuscript arrived with it, `docs/space-gas.tex`: *"Thermodynamic Gas Molecular Framework for Three-Dimensional Object Visualization: A Computational Approach to Pixel-Level Entropy Modeling and Equilibrium-Based Rendering"*.[^16]

The manuscript treats each pixel as a **thermodynamic pixel entity**, $P_{i,j} = \{E, S, T, \rho, \mathbf v\}$, with energy, entropy, temperature, density and velocity, obeying the fundamental relation of thermodynamics,

$$
dE = T\, dS - P\, dV + \mu\, dN .
$$

Its entropy is Gibbs's, $S = -k_B \sum_n p_n \ln p_n$, with a correlation term; its temperature is $T = \partial E / \partial S$; computational resources are allocated across pixels by a Boltzmann law,

$$
R_{ij} = R_{\text{tot}}\, \frac{e^{-E_{ij}/k_B T}}{\sum_{kl} e^{-E_{kl}/k_B T}} ,
$$

and equilibrium minimises the free energy $F = E - T S$, giving a density $\rho^{\text{eq}} = \rho_0 e^{-\beta\Phi}$. The framework then reduces the whole state to a single scalar, the **S-entropy**, $S_{\text{total}} = \sigma_{St}\, f(\rho, T, P, \mathbf v, E)$. The scalar is scaled by a constant that the code names after St. Stella and sets to the golden ratio, 1.618033988749.[^17]

Detection follows by subtraction. A scene without the athlete has a baseline S-entropy; a scene with the athlete differs from it, and the difference is the athlete:

$$
S_{\text{object}} = S_{\text{baseline}} - S_{\text{measured}}, \qquad \mathbf v_{\text{object}} = \frac{d}{dt}\bigl[ S_{\text{baseline}} - S_{\text{measured}} \bigr] .
$$

The README puts it in a phrase: human presence detected as "missing molecules" from a baseline gas field. The abstract claims that the framework reduces memory requirements by up to $10^{22}$ and enables "zero-computation object detection through simple gas subtraction". It is implemented in Rust, in `core-rust/s-entropy-engine/src/gas_subtraction.rs`, whose header states a complexity of O(0) and an accuracy of 99.7 %. Beside it sit a hardware-integration crate for LED spectrometry, multiple-input multiple-output (MIMO) signals, differential GPS and signal fusion, and WebAssembly bindings. The manuscript has no compiled version and no data files; its claims are stated, not yet tested against the library.

Read against the rest of the repository, the turn is less abrupt than it looks. The oldest idea in video analysis of athletes is background subtraction: model the empty scene, and the athlete is what differs from it. The repository's own animations were made that way, with the background removed and the runners left as cut-outs on black. The gas framework restates that idea in the language of statistical mechanics, where the empty stadium is an equilibrium and a sprinter is a disturbance of it. It then takes the language further than the video required. The question of the race had begun to move away from bodies, and toward what a recording, read as a physical system, can say about where and when it was made.

## What the library leaves

The two repositories of this part of the book read the race from video and found, between them, both what video gives and where it stops. It gives angles: robustly, from any camera, without calibration. It gives the order and shape of a movement, a block start's rise from beyond horizontal, a knee's fold and extension, a skeleton that can be redrawn from numbers alone. The biomechanics core that space-computer assembled has segment tables, a Butterworth filter, a Newton–Euler recursion, a Hill muscle, a minimum-jerk planner and a full set of stability measures. With a core of that kind, video gives the framework into which forces and moments would fit.

It does not give metres without a model of the camera, or forces without accelerations sharper than two or three frames of a contact allow. Nor does it give identity without a check that the skeleton is on the right person. And one of its quietest lessons came from the library's own metadata. Every clip carries a frame rate, a resolution and the date of a broadcast; every frame was exposed under stadium lights powered by an electrical grid. The programme would later ask what those properties of the recording, rather than the body in it, could establish about the race. That question, and the method that came out of it, belong to the last parts of this book.

```repo
space-computer moriarty-sese-seko
```

[^1]: space-computer, first README, commit `5852909` (2025-06-10): [README.md](https://github.com/fullscreen-triangle/space-computer/blob/5852909/README.md). The current README dates from `7d7ecff` (2025-08-04): [README.md](https://github.com/fullscreen-triangle/space-computer/blob/HEAD/README.md).
[^2]: [datasources/models/](https://github.com/fullscreen-triangle/space-computer/tree/HEAD/datasources/models). The figures' tables are written by `scripts/08-space-computer.py` in this book's sources, from these files alone.
[^3]: [backend/core/pose_pipeline.py](https://github.com/fullscreen-triangle/space-computer/blob/HEAD/backend/core/pose_pipeline.py); [backend/core/video_feat.py](https://github.com/fullscreen-triangle/space-computer/blob/HEAD/backend/core/video_feat.py); [backend/vision/caption.py](https://github.com/fullscreen-triangle/space-computer/blob/HEAD/backend/vision/caption.py).
[^4]: [backend/core/pose3d.py](https://github.com/fullscreen-triangle/space-computer/blob/HEAD/backend/core/pose3d.py), lines 44–91.
[^5]: [backend/llm/model.py](https://github.com/fullscreen-triangle/space-computer/blob/HEAD/backend/llm/model.py); `backend/voice/`; [backend/core/diadochi/](https://github.com/fullscreen-triangle/space-computer/tree/HEAD/backend/core/diadochi).
[^6]: [backend/core/pose_understanding.py](https://github.com/fullscreen-triangle/space-computer/blob/HEAD/backend/core/pose_understanding.py), lines 193–316 (description) and 366–415 (CLIP threshold).
[^7]: [backend/core/data_ingestion.py](https://github.com/fullscreen-triangle/space-computer/blob/HEAD/backend/core/data_ingestion.py), lines 166, 259–320 and 342–376.
[^8]: [orchestration/biomech_core/segments.py](https://github.com/fullscreen-triangle/space-computer/blob/HEAD/orchestration/biomech_core/segments.py), lines 114–167 (tables), 266–356 (centre of mass) and 357 (moment of inertia).
[^9]: [orchestration/biomech_core/kinematics.py](https://github.com/fullscreen-triangle/space-computer/blob/HEAD/orchestration/biomech_core/kinematics.py), lines 19–232 (angles), 237–284 (angular velocity and filter), 708–807 (events).
[^10]: [orchestration/biomech_core/kinetics.py](https://github.com/fullscreen-triangle/space-computer/blob/HEAD/orchestration/biomech_core/kinetics.py), lines 195–232 (recursion), 268–273 (power, work), 309–430 (energy).
[^11]: [orchestration/biomech_core/muscle.py](https://github.com/fullscreen-triangle/space-computer/blob/HEAD/orchestration/biomech_core/muscle.py), lines 61–106 (curves), 139–192 (fibre force), 194–228 (activation).
[^12]: [orchestration/biomech_core/optimization.py](https://github.com/fullscreen-triangle/space-computer/blob/HEAD/orchestration/biomech_core/optimization.py), lines 27–155 (minimum jerk), 156–322 (least action), 546–622 (cost of transport, jerk index). T. Flash and N. Hogan, *Journal of Neuroscience* 5 (1985).
[^13]: [orchestration/biomech_core/stability.py](https://github.com/fullscreen-triangle/space-computer/blob/HEAD/orchestration/biomech_core/stability.py), lines 125–147 (ellipse), 231–549 (other measures).
[^14]: [datasources/posture/](https://github.com/fullscreen-triangle/space-computer/tree/HEAD/datasources/posture).
[^15]: README of `5852909`; [docs/VISUALIZATION_STRATEGY.md](https://github.com/fullscreen-triangle/space-computer/blob/HEAD/docs/VISUALIZATION_STRATEGY.md), line 14; [docs/use-cases.md](https://github.com/fullscreen-triangle/space-computer/blob/HEAD/docs/use-cases.md).
[^16]: [docs/space-gas.tex](https://github.com/fullscreen-triangle/space-computer/blob/HEAD/docs/space-gas.tex), lines 95–171 (pixel entities, entropy, temperature, equilibrium), 227–239 (S-entropy), 269–327 (gas subtraction and motion).
[^17]: `core-rust/s-entropy-engine/src/st_stella.rs`, line 25; [core-rust/s-entropy-engine/src/gas_subtraction.rs](https://github.com/fullscreen-triangle/space-computer/blob/HEAD/core-rust/s-entropy-engine/src/gas_subtraction.rs).

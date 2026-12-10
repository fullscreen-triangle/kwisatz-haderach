+++
title = "Going as fast as you can see"
dek = "A pose model puts thirty-three points on a sprinter in every frame of a broadcast clip. Between those points and a speed, a stride or a force lie a camera that moves, a scale that is a single number, and derivatives that multiply every jitter. The first video pipeline of the programme met all three, then turned into something else."
part = "video"
repos = ["moriarty-sese-seko"]
+++

Almost everything known about how the fastest humans run exists as footage. A force plate records one foot for a quarter of a second in a laboratory; a motion-capture hall records a few strides under infrared lamps. The races themselves, the ones that set the records, were recorded by television. Berlin's 9.58 s on 16 August 2009 is a few minutes of broadcast video from several cameras, and nothing else of comparable detail. A programme that wanted to explain the 1.20 s between a club sprinter's 10.78 and Usain Bolt's 9.58 had, sooner or later, to ask what could be read off those pictures.

The first attempt was a repository named moriarty-sese-seko, begun on 25 April 2025 under the tagline *"Going as fast as you can see"*.[^1] Its first README described two pipelines side by side. One was a "Sprint Running Video Analysis Pipeline" that "processes videos to extract biomechanical data"; the other was a "Domain Expert LLM Training Pipeline" that trains a language model on the results. The first stated goal was "Accurate Pose Analysis: Extract precise pose data from sports videos, optimized for athletic movements". No athlete was named in that first version. Three weeks later Bolt was.

This chapter follows what the pipeline computes, stage by stage, with the equations as the code states them. It then turns to the Berlin numbers the repository recorded and to the repository's own definition of an "optimal" sprinter. Last, it follows what the repository became in 2026, when the running figure in its code was no longer a sprinter to be measured but a character to be argued with.

```aside A note on the pictures
Every video clip and animated GIF in moriarty-sese-seko, and in its sister repository space-computer (the next chapter), is cut from footage that belongs to others: World Championship and Olympic broadcasts, a documentary, a university laboratory's graphic. None of it is reproduced in this book. The figures in this chapter are drawn from numbers instead: from the landmark coordinates the pose model returned for each frame, which were committed as JSON files, and from the tables the README printed. Where a clip matters, the text says what it shows.
```

## The archive is television

A broadcast of a 100 m final is a poor scientific instrument and an irreplaceable one. Its cameras were placed for viewers. The main side-on camera rides a rail beside the track and pans with the leader, so the athlete stays near the centre of the frame while the background streams past. Frame rates are 25 or 50 per second in Europe, about 30 or 60 in North America, and many published clips have since been re-encoded, cropped, slowed and resized. A single stride of an elite sprinter, from one foot strike to the next strike of the same foot, lasts about 0.45 s; a ground contact lasts 0.08 to 0.12 s. At 29 frames per second, the rate of the clip used most in this chapter, a ground contact spans between two and four frames.

What a pipeline can extract from such material is bounded by four things. The first is whether a model can find the body in each frame, and the second whether it can keep track of which body is which. The third is how image coordinates become metres, and the fourth how much noise survives differentiation. moriarty-sese-seko met each of these in turn. Its design is worth reading in full, because each module is a standard answer from biomechanics or computer vision, and the places where the answers were simplified show exactly where video stops being enough.

## A pipeline in four rooms

The first README draws the pipeline as a line: *"Video Input → Pose Detection → Biomechanical Analysis → LLM Interpretation → Reports/Visualizations"*.[^2] The code under `src/core/` groups its modules into four folders. The **pose** folder holds human detection, pose estimation, the skeleton and multi-person tracking. The **dynamics** folder holds kinematics, stride, synchronisation between athletes, ground reaction force and an "AI dynamics" analyser. The **motion** folder holds movement classification, tracking and stabilography. The **scene** folder holds scene detection, video quality and reconstruction. A `CoreIntegrator` wires them together, and `src/pipeline.py` runs the whole as a distributed job over Dask and Ray, writing annotated video.[^3]

Figure 1 draws the pipeline as a directed graph, one row per connection between two steps, as the modules call each other.

```chart
{"caption": "The moriarty-sese-seko pipeline as its modules connect, from frames to reports. Each step sits one layer after the furthest step that feeds it. Click a module group in the bars to keep only the connections that lead into that group; click a node in the graph to follow every flow through it. The language model sits late: it reads the numbers, it does not produce them.",
 "spec": {"version": "spectacular/v0", "data": {"url": "07-pipeline.csv"},
  "fields": {"source": {"type": "nominal", "title": "from"}, "target": {"type": "nominal", "title": "to"},
             "module": {"type": "nominal", "title": "module group", "domain": ["pose", "motion", "dynamics", "scene", "interpretation"]}},
  "layout": {"columns": 3},
  "views": [{"id": "flow", "type": "layers", "title": "From frames to reports", "source": "source", "target": "target", "span": 2, "height": 440},
            {"id": "mod", "type": "bars", "title": "Module group of the receiving step", "field": "module"}]}}
```

Two branches leave the raw frames. One finds whole people as boxes and follows them; the other puts a skeleton on a person. They meet again where a speed, a stride or a force has to be attributed to an athlete. The sections below take the branches in the order a frame meets them.

## Thirty-three points on a body

The skeleton comes from MediaPipe Pose, Google's implementation of the BlazePose model. For each frame and each detected person it returns 33 landmarks. Landmark $j$ is a quadruple

$$
\ell_j = (x_j,\ y_j,\ z_j,\ v_j), \qquad j = 0, \dots, 32,
$$

in which $x_j$ and $y_j$ are positions normalised to the frame's width and height, running from 0 to 1 with $y$ growing downward. The depth $z_j$ is relative to the midpoint of the hips, on roughly the same scale as $x$. The last, $v_j$, is the model's estimate of the probability that the point is visible rather than occluded.[^4]

The project's documentation site writes the same object as $P_j(t) = \{x_j(t), y_j(t), z_j(t), c_j(t)\}$, a point and a confidence per joint per instant.[^5]

The numbering is fixed. Landmark 0 is the nose; 1 to 10 are the eyes, ears and mouth; 11 and 12 the shoulders; 13 and 14 the elbows; 15 and 16 the wrists. Then 17 to 22 are the fingers; 23 and 24 the hips; 25 and 26 the knees; 27 and 28 the ankles. Last, 29 and 30 are the heels and 31 and 32 the tips of the feet. Odd numbers are the body's left, even numbers its right. MediaPipe exposes a `model_complexity` of 0, 1 or 2, trading speed for accuracy; the pipeline's distributed path uses 1 to save memory.[^6]

```aside What the third coordinate is
BlazePose is trained to regress all three coordinates from a single image. The depth $z$ is therefore not measured: it is the network's estimate of how far each joint lies in front of or behind the hips, learned from training data in which depth was known. It carries the same sign convention as a camera's optical axis (smaller values are nearer the camera) and is scaled like $x$, so a depth difference of 0.1 is comparable to a horizontal distance of a tenth of the frame width. It is useful for telling a near arm from a far arm in a side view. It is not a range measurement, and it cannot supply the distance from camera to athlete.
```

The repository computes a few numbers directly from the landmarks in every frame, in `analyze_pose`. The shoulder width and hip width are the image-plane distances between the paired landmarks,

$$
w_{\text{sh}} = \lVert (\ell_{11} - \ell_{12})_{xy} \rVert, \qquad w_{\text{hip}} = \lVert (\ell_{23} - \ell_{24})_{xy} \rVert, \qquad r = w_{\text{sh}} / w_{\text{hip}},
$$

in normalised units.[^7] These widths and their ratio are the small numbers printed in the corner of the repository's overlay animations. They are not body dimensions: a sprinter seen from the side shows almost no shoulder width at all, and the ratio $r$ swings as the torso rotates through each stride.

The landmark files of the programme's clips were committed, not in moriarty-sese-seko but in its successor repository, space-computer, under `datasources/models/`.[^8] One clip carries the name of the Berlin champion: `bolt-force-motion`. It is a side-on broadcast of a sprint race at 1280 × 720 pixels and 29 frames per second, letterboxed beside a laboratory's graphic of vertical ground reaction force. MediaPipe found a pose in all 203 frames of its landmark file. One caution applies throughout: an inspection of a frame at 4 s found the skeleton fitted to the runner *beside* Bolt, not to Bolt. The figures below therefore describe "a sprinter in Bolt's race", tracked by the model, rather than Bolt himself.

Figure 2 rebuilds that skeleton from its numbers alone. Each row of the table is one landmark in one frame.

```chart
{"caption": "A sprinter in a broadcast race, rebuilt from 203 frames of MediaPipe landmarks (6,699 rows; no video pixels). Drag across the time histogram to keep two or three frames: the 3D view and the side view then show the skeleton at that instant, coloured by body part. Brush the knee-angle series to keep only frames with a deeply bent knee, and see where in the stride they fall. The 3D axes are scaled separately, so the body's proportions are stretched; depth is MediaPipe's single-image estimate. Orbit the 3D view by dragging.",
 "spec": {"version": "spectacular/v0", "data": {"url": "07-skeleton.csv"},
  "fields": {"t_s": {"type": "quantitative", "title": "time in clip (s)"}, "x_px": {"type": "quantitative", "title": "image x (px)"},
             "height_px": {"type": "quantitative", "title": "height in image (px)"}, "depth_px": {"type": "quantitative", "title": "estimated depth (px)"},
             "left_knee_deg": {"type": "quantitative", "title": "left knee angle (°)"},
             "part": {"type": "nominal", "title": "body part", "domain": ["head", "torso", "left arm", "right arm", "left leg", "right leg"],
                      "palette": ["#7f7f7f", "#2f4b7c", "#d45087", "#f95d6a", "#2a9d8f", "#e9a03b"]}},
  "layout": {"columns": 2},
  "views": [{"id": "sk3", "type": "scatter3d", "title": "Skeleton in 3D (x, depth, height)", "x": "x_px", "y": "depth_px", "z": "height_px", "color": "part", "pointSize": 3, "height": 400},
            {"id": "side", "type": "scatter", "title": "Side view, as the camera saw it", "x": "x_px", "y": "height_px", "color": "part", "pointSize": 2, "height": 400},
            {"id": "time", "type": "histogram", "title": "Frames over time (brush a few)", "field": "t_s", "bins": 203},
            {"id": "knee", "type": "scatter", "title": "Left knee angle, frame by frame", "x": "t_s", "y": "left_knee_deg", "pointSize": 2},
            {"id": "part", "type": "bars", "title": "Body part", "field": "part"}]}}
```

The side view in Figure 2, with nothing brushed, is a smear: 203 skeletons laid over one another, hips near the middle of the frame, feet sweeping a wide arc below. That is the first lesson of broadcast footage. The athlete covers many metres in those seven seconds, but in the image the hip hardly travels, because the camera is travelling with it. The knee-angle trace beside it, by contrast, is regular: the left knee opens and folds with each stride. That periodic signal survives the camera's motion because an angle between two limb segments does not depend on where in the frame the limb is.

## Who is the athlete

A sprint final has eight runners, officials, photographers and a crowd. Before any skeleton can be attributed, the pipeline has to decide which pixels belong to which person, and which persons are athletes.

Detection is done with torchvision's Faster R-CNN (Region-based Convolutional Neural Network) with a ResNet-50 feature pyramid network. It keeps every box labelled "person" with a score above 0.5.[^9] The README of April 2025 names YOLOv8 with an intersection-over-union threshold of 0.45 and a confidence of 0.6. The committed detector is the Faster R-CNN one.

Identity across frames is a matching problem. Given the boxes $\{B_i\}$ that ended each existing track and the boxes $\{D_k\}$ detected in the new frame, the tracker computes their intersection over union,

$$
\operatorname{IoU}(B, D) = \frac{|B \cap D|}{|B \cup D|},
$$

and solves the assignment that maximises total overlap with the Hungarian algorithm, through `scipy.optimize.linear_sum_assignment` applied to $-\operatorname{IoU}$. A pair is accepted only if its overlap is at least 0.5.[^10] The README speaks of DeepSORT with Kalman filtering. The code implements the simpler IoU-and-Hungarian scheme, which works when boxes move little between frames and fails when two runners cross or one passes behind another.

Deciding who is an athlete uses the track itself. `AthleteDetector` thresholds each frame in hue–saturation–value (HSV) colour space for "track green" (hue 35 to 85, saturation and value at least 50). A distance transform of the non-green mask follows, and the detector keeps people whose foot point lies between 10 and 200 pixels from green. It then sorts them by that distance "for lane allocation" and labels each on screen as `Athlete {lane}`.[^11] The heuristic encodes a fact of televised athletics. The infield is often grass, and the athletes run beside it; the heuristic shows how much of a video pipeline is knowledge of the scene rather than of the body.

## Smoothing without lag

Landmarks jitter. A pose network evaluated independently on each frame puts a knee a pixel or two to one side, then to the other, even when the knee has not moved. Any velocity computed from such points inherits the jitter, and any acceleration inherits it many times over. The pipeline's answer is the One-Euro filter of Casiez, Roussel and Vogel (2012), wrapped as a Ray actor in `src/core/pose/one_euro_filter.py`.

The filter is an exponential smoother whose cutoff frequency rises with speed. A first-order low-pass at cutoff $f_c$, sampled at rate $r$, has the smoothing factor

$$
\alpha(f_c) = \frac{1}{1 + \tau r}, \qquad \tau = \frac{1}{2\pi f_c}.
$$

At each sample the filter estimates the signal's speed by a finite difference, smooths that speed with a fixed cutoff $d_c$, raises the position cutoff in proportion to it, and only then smooths the position:

$$
\dot x_k = (x_k - x_{k-1})\, r, \qquad \hat{\dot x}_k = \alpha(d_c)\,\dot x_k + \bigl(1 - \alpha(d_c)\bigr)\hat{\dot x}_{k-1},
$$

$$
f_c = f_{c,\min} + \beta\, |\hat{\dot x}_k|, \qquad \hat x_k = \alpha(f_c)\, x_k + \bigl(1 - \alpha(f_c)\bigr)\hat x_{k-1}.
$$

When a point is nearly still, $f_c$ stays near its minimum and the filter averages hard, removing jitter. When the point moves fast, $f_c$ climbs, $\alpha$ approaches 1, and the filter follows the measurement closely, so a fast limb is not dragged behind its true position. For a sprinter this is the right shape of compromise: the trunk is steadied while the swinging foot, which moves several times faster, is not lagged.

The repository's defaults are a rate of 15 samples per second, $f_{c,\min} = 1$ Hz, $\beta = 0.05$ and $d_c = 1$ Hz.[^12] Two details matter in practice. The committed class calls two helper methods, `filter_x` and `filter_dx`, that the file does not define, so the filter is specified by its equations rather than runnable as committed. The figures here implement those equations directly. And $\beta$ carries units. It converts a speed into hertz, so its right value depends on whether positions are in pixels or in MediaPipe's normalised units. In normalised units a sprinter's ankle moves at one or two frame-heights per second, and $\beta = 0.05$ raises the cutoff by less than a tenth of a hertz. The filter then smooths everything at about 1 Hz, far below a stride frequency. Figure 3 shows the defaults beside a filter with $\beta = 4$, at the clip's own rate of 29 frames per second.

## From pixels to metres

Every quantity a coach cares about, from speed to stride length to force, is in metres. The pose model's output is in fractions of a frame. Between the two sits a camera model, and moriarty-sese-seko uses the simplest one there is: a single scale factor.

Two calibrations exist in the code, and both are scalars. `SpeedEstimator.calibrate` sets

$$
k = \frac{W_{\text{frame}}}{L_{\text{track}}} \quad [\text{px/m}], \qquad L_{\text{track}} = 100\ \text{m by default},
$$

that is, it assumes that the frame's width spans the whole 100 m.[^13] `HumanDetector.calibrate` sets $k = d_{\text{px}} / d_{\text{m}}$ from one known distance, and then reports the separations between athletes in metres.[^14]

A search of the source for a homography, a perspective transform or a focal length returns nothing.

```aside What one number can and cannot do
A camera maps a point $(X, Y, Z)$ in the world, in the camera's own frame, to pixel coordinates by the pinhole model, $u = f X / Z + c_u$ and $v = f Y / Z + c_v$, with focal length $f$ in pixels. For points on the track, which is a plane, the map from the track's coordinates to the image is a **homography**, a $3 \times 3$ matrix $H$ defined up to scale, with eight degrees of freedom:

$$
\begin{pmatrix} u \\ v \\ 1 \end{pmatrix} \sim H \begin{pmatrix} X_{\text{track}} \\ Y_{\text{track}} \\ 1 \end{pmatrix}.
$$

Four known points on the track (lane lines, the start and the 10 m marks) fix $H$, and the inverse then turns any foot position in the image into a position on the track, in metres, wherever the athlete is in the frame and however obliquely the camera looks.

A single scale $k$ is the special case in which the camera looks straight at the plane of motion, from a fixed position, with negligible perspective. Then $\Delta X = \Delta u / k$ for motion parallel to the image plane at the calibrated depth. It gives correct ratios for a fixed laboratory camera filming a treadmill side-on. It cannot correct for the athlete's distance from the camera changing, for a lane that recedes into the picture, or for a camera that pans. For a panning camera the athlete's displacement in the world is the sum of the displacement in the image and the camera's own motion, $\Delta X = (\Delta u + \Delta u_{\text{cam}})/k$, and $\Delta u_{\text{cam}}$ can only be measured from the background: from lane markings, hurdles, advertising boards sliding through the frame.
```

The default calibration also sets the scale. A frame 1280 pixels wide spanning 100 m gives $k = 12.8$ px/m. The sprinter in the `bolt-force-motion` clip has a median hip-to-ankle length of 119 pixels. A sprinter's leg is close to a metre long, so the body itself says the scale is near 119 px/m, about nine times the default. Any distance computed with the default is nine times too large, and so is any speed or acceleration.

The broadcast's camera motion appears directly in the landmark files. Over the clip's 203 frames the hip centre stays between 529 and 636 pixels horizontally, a band about a twelfth of the frame wide, while the runner covers tens of metres. Between frames 89 and 92 the hip centre jumps from 537 to 612 pixels in three frames, a displacement no sprinter's hip makes in a tenth of a second. The jump is the signature of a cut, a reframing, or the tracker passing from one runner to another. A speed computed from the track-average formula below, applied to such a history, measures the camera operator.

## From frames to velocity

The repository computes velocity in three ways, each a finite difference.

The first is a track-average speed for a whole bounding-box history of $N$ frames with centres $c_1, \dots, c_N$:

$$
v = \frac{\lVert c_N - c_1 \rVert / k}{N / \text{fps}}.
$$

A state machine on top of it declares a "stable period" when this speed stays below 0.5 m/s for at least 30 frames.[^15]

The second is per joint, a backward difference over one frame interval $\Delta t = 1/\text{fps}$, applied twice for acceleration:[^16]

$$
\mathbf v_j[n] = \frac{\mathbf p_j[n] - \mathbf p_j[n-1]}{\Delta t}, \qquad \mathbf a_j[n] = \frac{\mathbf v_j[n] - \mathbf v_j[n-1]}{\Delta t}.
$$

The third, for the centre of mass in the force module, is the second difference written out:[^17]

$$
\mathbf a_{\text{CoM}}[n] = \bigl(\mathbf p[n] - 2\mathbf p[n-1] + \mathbf p[n-2]\bigr)\, \text{fps}^2.
$$

That last line holds the whole difficulty of video biomechanics. If each landmark position carries independent jitter of standard deviation $\sigma$ pixels, the backward-difference velocity carries noise of standard deviation $\sqrt{2}\,\sigma\,\text{fps}$, and the second difference carries

$$
\sigma_a = \sqrt{1 + 4 + 1}\;\sigma\,\text{fps}^2 = \sqrt{6}\,\sigma\,\text{fps}^2 .
$$

At 29 frames per second, one pixel of jitter becomes 41 px/s of velocity noise and about 2,060 px/s² of acceleration noise. At the body's own scale of 119 px/m that is 17 m/s², nearly twice the acceleration of gravity, from a single pixel. The README of April 2025 describes the kinematics module as using a "central difference method with Savitzky–Golay filtering". The committed code uses the backward differences shown here, which is why the One-Euro filter upstream carries so much weight.

Figure 3 runs these formulas on the landmark file and shows what each step does.

```chart
{"caption": "From position to force in one broadcast clip (203 frames, 29 fps). Top: the left ankle's height in the image, and its vertical velocity by raw backward difference, by the One-Euro filter with the repository's β = 0.05, and with β = 4. Middle: the hip centre's vertical acceleration by raw second difference, and the force formula F = m(g + a) applied after smoothing, in body weights, with the scale taken from the body (≈119 px/m) and with the code's default (frame width = 100 m, 12.8 px/m). Bottom: the hip centre's horizontal position, which barely moves because the camera pans. Brush a stretch of time in any panel to highlight it everywhere; the raw acceleration swings by thousands of px/s² from one frame to the next.",
 "spec": {"version": "spectacular/v0", "data": {"url": "07-derivatives.csv"},
  "fields": {"t_s": {"type": "quantitative", "title": "time in clip (s)"},
             "ankle_height_px": {"type": "quantitative", "title": "ankle height (px)"},
             "ankle_v_raw_pxps": {"type": "quantitative", "title": "velocity (px/s)"},
             "ankle_v_euro_default_pxps": {"type": "quantitative", "title": "velocity (px/s)"},
             "ankle_v_euro_beta4_pxps": {"type": "quantitative", "title": "velocity (px/s)"},
             "hip_a_raw_pxps2": {"type": "quantitative", "title": "acceleration (px/s²)"},
             "fv_body_scale_bw": {"type": "quantitative", "title": "vertical force (body weights)"},
             "fv_default_scale_bw": {"type": "quantitative", "title": "vertical force (body weights)"},
             "hip_x_px": {"type": "quantitative", "title": "hip centre x (px)"}},
  "layout": {"columns": 2},
  "views": [{"id": "pos", "type": "scatter", "title": "Left ankle height in the image", "x": "t_s", "y": "ankle_height_px", "pointSize": 2, "height": 200},
            {"id": "vraw", "type": "scatter", "title": "Ankle velocity, raw backward difference", "x": "t_s", "y": "ankle_v_raw_pxps", "pointSize": 2, "height": 200},
            {"id": "vdef", "type": "scatter", "title": "Ankle velocity after One-Euro, β = 0.05", "x": "t_s", "y": "ankle_v_euro_default_pxps", "pointSize": 2, "height": 200},
            {"id": "vb4", "type": "scatter", "title": "Ankle velocity after One-Euro, β = 4", "x": "t_s", "y": "ankle_v_euro_beta4_pxps", "pointSize": 2, "height": 200},
            {"id": "araw", "type": "scatter", "title": "Hip acceleration, raw second difference", "x": "t_s", "y": "hip_a_raw_pxps2", "pointSize": 2, "height": 200},
            {"id": "fbody", "type": "scatter", "title": "F = m(g + a), smoothed, body scale", "x": "t_s", "y": "fv_body_scale_bw", "pointSize": 2, "height": 200},
            {"id": "fdef", "type": "scatter", "title": "F = m(g + a), smoothed, default scale", "x": "t_s", "y": "fv_default_scale_bw", "pointSize": 2, "height": 200},
            {"id": "pan", "type": "histogram", "title": "Hip centre x: where the camera kept the runner", "field": "hip_x_px", "bins": 60}]}}
```

The raw ankle velocity in Figure 3 spikes to 1,616 px/s and swings sign from frame to frame. The raw hip acceleration has a standard deviation of 1,448 px/s², close to what the noise formula predicts for a landmark jitter of under a pixel. After One-Euro smoothing with $\beta = 4$ the hip acceleration's spread falls to 216 px/s². With the repository's $\beta = 0.05$ the ankle's velocity is smooth but its peaks are cut to a sixth, because a 1 Hz cutoff cannot follow a limb that changes direction several times a second. Smoothing is not free: what it removes from the noise it also removes from the stride.

## Angles from vectors

Angles are the most robust thing a single camera gives. They need no scale, since the ratio in a cosine cancels it, and they do not depend on where the body is in the frame. `KinematicsAnalyzer` builds segment vectors from the left-side landmarks: hip to knee, knee to ankle, shoulder to elbow and elbow to wrist. It measures each against the vertical $\hat{\mathbf y} = (0, 1, 0)$ or against the adjacent segment, after projecting both onto an anatomical plane:[^18]

$$
\theta = \arccos\!\left( \frac{\Pi\mathbf u \cdot \Pi\mathbf w}{\lVert \Pi\mathbf u \rVert\, \lVert \Pi\mathbf w \rVert} \right), \qquad \Pi \in \{ \Pi_{yz},\ \Pi_{xz},\ \Pi_{xy} \}.
$$

The code labels these projections sagittal, frontal and transverse. The hip and the shoulder each receive three angles, "bend", "turn" and "tilt", one per plane; the knee and the elbow receive a "bend". The results are returned in radians. The project's documentation site describes the same dot-product formula as "quaternion-based … to avoid gimbal lock". The code itself uses the dot product.[^19] For the labels drawn on screen, `skeleton.py` uses the two-dimensional version of the same formula.

One convention deserves care. For a camera beside the track, MediaPipe's $x$ runs along the track and $y$ is vertical, so the plane in which a sprinter's legs swing, the sagittal plane, is the image's $x$–$y$ plane. The code's assignment of names to planes is kept here as written. The angle computed in Figure 2, the angle at the knee between the thigh and the shank in the image plane, is the side-view sagittal angle. A straight leg reads 180°, and the knee of a sprinter's recovery leg folds to well under 90°.

## Stride: length times frequency

Running speed factors exactly into two numbers. If a runner takes $f$ steps per second, each of length $L$, the average speed over those steps is

$$
v = L \cdot f .
$$

The identity is trivial and its consequences are not. Every sprinter's speed is a point on a hyperbola $L = v / f$ in the plane of step frequency and step length. The question of how a faster runner is faster becomes the question of which coordinate moved. Sport scientists call a full cycle of both legs a stride and half of it a step. The moriarty README, following common usage in race analyses, calls a single step a "stride", and this chapter follows the README when quoting it.

`StrideAnalyzer` works frame by frame.[^20] Its stride length is the ankle's displacement between consecutive frames, $\lVert \mathbf p_{\text{ankle}}[n] - \mathbf p_{\text{ankle}}[n-1] \rVert$. Its "stride frequency" is $1/(2\Delta t)$ when the hip's vertical displacement exceeds 0.05 and zero otherwise. Ground contact is a height test, ankle $y < 0.1$, and flight time is the frame interval minus contact. Asymmetry is $|L - R| / \max(L, R)$, and the phase of the gait is $\operatorname{atan2}(y_R - y_L,\ |x_R - x_L|) / 2\pi$. These quantities are per-frame proxies rather than event-based measures: a stride length in the usual sense spans two foot strikes, about a dozen frames at 29 fps, not one.

A second module compares athletes. `SynchronizationAnalyzer` takes two runners' series over a window and computes the following. One is the mean difference of their phases; another is a coupling coefficient equal to the absolute Pearson correlation of their stride-length series. A third is a synchronisation index equal to the mean magnitude-squared coherence of their phase series,

$$
C_{xy}(f) = \frac{|S_{xy}(f)|^2}{S_{xx}(f)\, S_{yy}(f)},
$$

computed with `scipy.signal.coherence`. The last is the relative phase $\operatorname{atan2}(\sin\Delta\phi, \cos\Delta\phi)$.[^21] Whether two sprinters in adjacent lanes fall into step is a real question in race analysis, and the coherence spectrum is the right tool for it. The module asks it of any two tracks the detector can hold.

## Berlin enters the repository

On 12 May 2025 the README announced that Moriarty "has been successfully used to analyze athletic performance in sprint running". The same revision added animations and metric lists: stride length and frequency, velocity and acceleration profiles, and a posture analyser with `reference_model="elite_sprinter"`. On 18 May a new section appeared, titled "Berlin 2009 World Record Analysis":[^22]

```pull
"This analysis showcases Moriarty's application to Usain Bolt's iconic 9.58s 100m world record from the 2009 World Championships in Berlin."
```

The section embeds two animations. The first, `sprint_skeleton_tracking.gif`, five seconds at 12.5 frames per second, shows the start and first strides of a men's 100 m: the background has been removed, so the runners appear as colour cut-outs on black. Bolt appears in the yellow of Jamaica, and a thin white skeleton is drawn on one runner with the shoulder width, hip width and a "velocity" printed in the corner, in normalised image units. The README captions it as the start phase in Berlin. The second, `annotated_hundred-side.gif`, is captioned as the maximum-velocity phase; that file was never committed to moriarty-sese-seko, and the image is broken on the repository's page. A copy exists in space-computer: a portrait crop following Bolt side-on at top speed beside a runner in navy, background removed, skeleton overlaid. Both are cut from broadcast footage of the final.

The numbers in the section are attributed to a data file, `berlin.json`, which is not in the repository at any commit. They agree with the figures of published biomechanical reports on the Berlin final, which the README does not cite. They are reproduced here as the README printed them, with the race recorded as "Men's 100m Final – 2009 World Championships; Date: August 16, 2009; Wind: +0.9 m/s".

### Ten-metre segments

The README's table gives, for each 10 m of Bolt's race, a time and a velocity. The ten times sum to exactly 9.58 s, which means the first segment, 1.88 s, runs from the gun and includes his reaction. The printed velocities agree with 10 m divided by the rounded segment time to within 0.06 m/s in every segment but the first, where the printed 5.77 m/s is not $10 / 1.88 = 5.32$ m/s. It is instead $10 / (1.88 - 0.146) = 5.77$ m/s: the first segment's velocity is computed from the moment Bolt left the blocks, not from the gun.

```chart
{"caption": "Bolt's 9.58 s in ten 10 m segments, as the moriarty README printed them on 18 May 2025. Left: velocity against distance. Right: each segment as an interval of race time; the first is long because it contains the 0.146 s reaction. Below: distance against elapsed time, and the segments themselves. Click a segment in the bars, or brush the velocity panel above 12 m/s, to see that the fastest metres lie between 50 and 90 m and occupy about 2.5 s of the race.",
 "spec": {"version": "spectacular/v0", "data": {"url": "07-splits.csv"},
  "fields": {"seg_end_m": {"type": "quantitative", "title": "distance at end of segment (m)"},
             "velocity_reported_mps": {"type": "quantitative", "title": "segment velocity (m/s)"},
             "t_start_s": {"type": "quantitative", "title": "race time (s)"}, "t_end_s": {"type": "quantitative", "title": "elapsed time (s)"},
             "segment": {"type": "nominal", "title": "segment"},
             "phase": {"type": "nominal", "title": "part of the race", "domain": ["0–20 m", "20–60 m", "60–80 m", "80–100 m"]}},
  "layout": {"columns": 2},
  "views": [{"id": "vel", "type": "scatter", "title": "Velocity by segment", "x": "seg_end_m", "y": "velocity_reported_mps", "color": "phase", "pointSize": 7},
            {"id": "iv", "type": "interval", "title": "Segments in race time", "low": "t_start_s", "high": "t_end_s", "label": "phase", "color": "phase"},
            {"id": "dt", "type": "scatter", "title": "Distance against time", "x": "t_end_s", "y": "seg_end_m", "color": "phase", "pointSize": 7},
            {"id": "seg", "type": "bars", "title": "Segment", "field": "segment"}]}}
```

| Segment | Velocity (m/s) | Time (s) | Elapsed (s) |
|---|---|---|---|
| 0–10 m | 5.77 | 1.88 | 1.88 |
| 10–20 m | 9.99 | 1.00 | 2.88 |
| 20–30 m | 11.11 | 0.90 | 3.78 |
| 30–40 m | 11.63 | 0.86 | 4.64 |
| 40–50 m | 12.08 | 0.83 | 5.47 |
| 50–60 m | 12.20 | 0.82 | 6.29 |
| **60–70 m** | **12.29** | **0.81** | **7.10** |
| 70–80 m | 12.17 | 0.82 | 7.92 |
| 80–90 m | 12.17 | 0.82 | 8.74 |
| 90–100 m | 11.96 | 0.84 | 9.58 |

The shape is the shape of every elite 100 m, drawn at a larger scale. Speed rises steeply for 20 m, then more slowly to a peak between 60 and 70 m, where the segment velocity is 12.29 m/s. The README adds that Bolt's instantaneous maximum, 12.34 m/s, was reached at 67.90 m. Then it declines, but only to 11.96 m/s over the last 10 m. The fastest 20 m were 60 to 80 m, in 1.61 s.

### The reaction-time paradox

The README's other table lists the eight finalists with their reaction times, the interval between the gun and the first measurable pressure on the blocks.

```chart
{"caption": "The Berlin final's eight finalists: reaction time against finishing time, and against the time each took once moving (finishing time minus reaction). Bolt was second-slowest out of the blocks, 0.146 s, and first to the line by 0.13 s. Click an athlete to find them in both panels; colour is country.",
 "spec": {"version": "spectacular/v0", "data": {"url": "07-reaction.csv"},
  "fields": {"reaction_s": {"type": "quantitative", "title": "reaction time (s)"}, "time_s": {"type": "quantitative", "title": "finishing time (s)"},
             "time_after_reaction_s": {"type": "quantitative", "title": "finishing time minus reaction (s)"},
             "athlete": {"type": "nominal", "title": "athlete"}, "country": {"type": "nominal", "title": "country"}},
  "layout": {"columns": 3},
  "views": [{"id": "rt", "type": "scatter", "title": "Reaction against finishing time", "x": "reaction_s", "y": "time_s", "color": "country", "pointSize": 8},
            {"id": "ra", "type": "scatter", "title": "Reaction against time once moving", "x": "reaction_s", "y": "time_after_reaction_s", "color": "country", "pointSize": 8},
            {"id": "ath", "type": "bars", "title": "Athlete (in finishing order)", "field": "athlete"}]}}
```

| Place | Athlete | Time (s) | Reaction (s) |
|---|---|---|---|
| 1 | Usain Bolt, JAM | 9.58 (WR) | 0.146 |
| 2 | Tyson Gay, USA | 9.71 (NR) | 0.144 |
| 3 | Asafa Powell, JAM | 9.84 | 0.134 |
| 4 | Daniel Bailey, ANT | 9.93 | 0.129 |
| 5 | Richard Thompson, TRI | 9.93 | 0.119 |
| 6 | Dwain Chambers, GBR | 10.00 | 0.123 |
| 7 | Marc Burns, TRI | 10.00 | 0.165 |
| 8 | Darvis Patton, USA | 10.34 | 0.149 |

"Despite winning the race," the README observes, "Bolt had the second worst reaction time (0.146s) among all finalists. Only Marc Burns was slower off the blocks (0.165s)." Across the eight finalists reaction time and finishing time are nearly unrelated: the fastest reactor, Richard Thompson at 0.119 s, finished fifth. Subtracting reaction from finishing time makes the margin plain. Once moving, Bolt took 9.43 s; Gay took 9.57 s.

### Stride length and frequency by 20 metres

The third table divides the race into five 20 m intervals and gives, for each, the time, the average stride (step) length and the average stride frequency.

| Interval | Time (s) | Step length (m) | Step frequency (Hz) | Steps (20 m / length) |
|---|---|---|---|---|
| 0–20 m | 2.89 | 1.78 | 3.89 | 11.2 |
| 20–40 m | 1.75 | 2.52 | 4.54 | 7.9 |
| 40–60 m | 1.67 | 2.67 | 4.49 | 7.5 |
| **60–80 m** | **1.61** | **2.77** | **4.49** | **7.2** |
| 80–100 m | 1.66 | 2.85 | 4.23 | 7.0 |

The table is internally consistent. Length times frequency reproduces 20 m divided by the interval time in every row, to within 0.02 m/s: 6.92, 11.44, 11.99, 12.44 and 12.06 m/s against 6.92, 11.43, 11.98, 12.42 and 12.05. Dividing 20 m by each step length gives the number of steps in each interval, about 40.8 for the race. Bolt covered 100 m in about 41 steps.

```chart
{"caption": "Speed is step length times step frequency. The grey curves are lines of constant speed, L = v/f, for 7, 10, 11.5 and 12.4 m/s; Bolt's five 20 m intervals are the coloured points. From 20 m on his frequency stays within 4.2–4.5 Hz while his step length keeps growing, from 2.52 to 2.85 m: the late race is held by length, not by cadence. Click an interval in the bars to isolate it; click 'speed contour' to see only the curves.",
 "spec": {"version": "spectacular/v0", "data": {"url": "07-strides.csv"},
  "fields": {"frequency_hz": {"type": "quantitative", "title": "step frequency (Hz)"}, "length_m": {"type": "quantitative", "title": "step length (m)"},
             "speed_lxf_mps": {"type": "quantitative", "title": "speed = L × f (m/s)"},
             "series": {"type": "nominal", "title": "series", "palette": {"Bolt, Berlin 2009": "#d62728", "constant speed 7 m/s": "#c7c7c7", "constant speed 10 m/s": "#a5a5a5", "constant speed 11.5 m/s": "#7f7f7f", "constant speed 12.4 m/s": "#4d4d4d"}},
             "interval": {"type": "nominal", "title": "interval", "domain": ["0–20 m", "20–40 m", "40–60 m", "60–80 m", "80–100 m", "speed contour"]}},
  "layout": {"columns": 2},
  "views": [{"id": "lf", "type": "scatter", "title": "Step length against step frequency", "x": "frequency_hz", "y": "length_m", "color": "series", "pointSize": 3, "height": 360},
            {"id": "vf", "type": "scatter", "title": "Speed against step frequency", "x": "frequency_hz", "y": "speed_lxf_mps", "color": "series", "pointSize": 3, "height": 360},
            {"id": "iv", "type": "bars", "title": "Interval", "field": "interval", "span": 2}]}}
```

Figure 6 shows the pattern the README's closing sentence points to, that "despite a relatively poor reaction time, Bolt's extraordinary mid-race velocity (particularly in the 60–80m section …) is what secured his world record". Over the first 20 m Bolt accelerates with short, slow steps, 1.78 m at 3.89 Hz. From 20 m his frequency reaches its race maximum, 4.54 Hz, and then hardly changes. His speed from there to the line is set by step length, which grows in every interval, to 2.85 m over the last 20 m. When he slows over the last 20 m, it is the frequency that drops, to 4.23 Hz, while the length still rises.

## The tool's own definition of optimal

On 24 June 2025 the repository gained a language of its own, Turbulance. In it an analysis is written as a set of propositions to be tested against data.[^23] The example program `examples/sprint_analysis.tbn` states what an "optimal" sprint technique is:

```
motion OptimalTechnique("Athlete demonstrates biomechanically optimal sprint technique"):
    stride_frequency_range: 4.5..5.2
    ground_contact_time_range: 0.08..0.12
```

and, further down, refines these hard ranges into fuzzy sets.[^24] Stride frequency is *low* on the triangle $(3.5, 4.0, 4.5)$ Hz and *optimal* on the trapezoid $(4.4, 4.6, 5.0, 5.2)$. The *high* set is the triangle $(5.0, 5.5, 6.0)$. Ground contact time is *short* on $(0.06, 0.08, 0.10)$ s, *optimal* on $(0.08, 0.09, 0.11, 0.12)$ and *long* on $(0.11, 0.14, 0.17)$. The README version of the program adds a `maximum_velocity_zone: 60..80 // meters`.

```aside Fuzzy membership, exactly
A triangular set $(a, b, c)$ assigns to a value $x$ the membership $\mu(x) = \max\bigl(0, \min\bigl(\tfrac{x - a}{b - a}, \tfrac{c - x}{c - b}\bigr)\bigr)$: zero outside $[a, c]$, one at $b$, linear between. A trapezoid $(a, b, c, d)$ is one on the whole plateau $[b, c]$: $\mu(x) = \max\bigl(0, \min\bigl(\tfrac{x - a}{b - a}, 1, \tfrac{d - x}{d - c}\bigr)\bigr)$. The sets of a variable may overlap, so a frequency of 4.45 Hz is partly "low" (0.10) and partly "optimal" (0.25) at once; rules then combine memberships across variables. Fuzzy sets make a threshold graded, which suits a judgement such as "optimal technique" that has no sharp edge.
```

The world-record run can be placed against that definition. Its five interval frequencies, from the README's own table, are 3.89, 4.54, 4.49, 4.49 and 4.23 Hz.

```chart
{"caption": "The stride-frequency sets of sprint_analysis.tbn (low, optimal, high) with Bolt's five 20 m frequencies from the README placed at their membership in 'optimal'. The world record's peak interval, 60–80 m at 4.49 Hz, is 'optimal' to degree 0.45; the first and last 20 m are not optimal at all. Click a set in the bars to isolate it; brush the frequency axis to see which sets claim a value.",
 "spec": {"version": "spectacular/v0", "data": {"url": "07-fuzzy.csv"},
  "fields": {"frequency_hz": {"type": "quantitative", "title": "step frequency (Hz)"}, "membership": {"type": "quantitative", "title": "membership"},
             "set": {"type": "nominal", "title": "set", "domain": ["low (the tool's set)", "optimal (the tool's set)", "high (the tool's set)", "Bolt, 0–20 m", "Bolt, 20–40 m", "Bolt, 40–60 m", "Bolt, 60–80 m", "Bolt, 80–100 m"],
                     "palette": ["#9ecae1", "#2ca02c", "#fdae6b", "#d62728", "#d62728", "#d62728", "#d62728", "#d62728"]}},
  "layout": {"columns": 3},
  "views": [{"id": "mu", "type": "scatter", "title": "Membership against frequency", "x": "frequency_hz", "y": "membership", "color": "set", "pointSize": 3, "span": 2, "height": 340},
            {"id": "set", "type": "bars", "title": "Set", "field": "set"}]}}
```

The 60–80 m interval at 4.49 Hz has a membership of 0.45 in "optimal", and 20–40 m at 4.54 Hz has 0.70. The opening 20 m and the closing 20 m have zero, and both fall in "low". The fastest 100 m on record was run at the lower edge of what the analysis program calls optimal. That is not a contradiction in the program, whose ranges describe a general elite sprinter. But the result is a clean illustration of the previous section: Bolt's speed came from step length, and a definition of optimal technique written in frequency alone would grade him below shorter, quicker-stepping rivals.

## Forces from motion

A force plate measures the force between foot and ground directly. Video can only infer it, from Newton's second law applied to the moving body. moriarty-sese-seko does this at two levels.

The first treats the whole body as a point mass at its centre of mass. With a default body mass $m = 70$ kg and $g = 9.81$ m/s², the ground reaction force follows from the centre of mass's acceleration:[^25]

$$
F_v = m\,(g + a_y), \qquad F_h = m\,a_x, \qquad F_{\text{impact}} = 2.5\,m\,g .
$$

The vertical equation is exact for the whole body in flight and in stance, given the true centre of mass and the true acceleration. When the runner is airborne $a_y = -g$ and the force vanishes; at mid-stance the centre of mass decelerates its fall and the force rises to several body weights. The impact force is a fixed constant, 2.5 body weights. The README of April 2025 promised "a modified spring-mass model … with body segment parameters derived from anthropometric tables"; the code implements the expressions above.

Figure 3's lower panels apply the vertical equation to the hip centre as a stand-in for the centre of mass. With the scale taken from the body and the acceleration smoothed, the computed force stays between −0.3 and 1.6 body weights, with a median of 1.0. Without smoothing, the same formula returns values from −4.8 to 8.0 body weights, oscillating frame to frame. With the default scale of the code, after smoothing, it returns −10.8 to 6.3. The clip's own inset, a laboratory's trace of vertical ground reaction force, draws a peak near 930 lb on a time axis one second long, rising and falling within a single contact. The equation itself requires the force to vanish in flight. A 29 fps clip samples each contact two or three times; a smoothing filter strong enough to tame the second difference also flattens a pulse that short. The inset is the measurement that video can only approximate.

The second level is inverse dynamics of the leg. `dynamics_analyzer.py` treats the leg as a chain of three segments: foot, shank and thigh. Their masses are 1.0, 3.5 and 7.0 kg and their lengths 0.2, 0.4 and 0.4 m. Their moments of inertia are 0.01, 0.05 and 0.1 kg m².[^26] It starts from an assumed ground reaction force (GRF) at the foot, $\mathbf F_{\text{GRF}} = (0,\ 2.5 \cdot 70 \cdot g)$. It then works upward segment by segment, each segment's proximal force balancing its distal force, its weight and its mass times acceleration:

$$
\mathbf F_p = m_s\,\mathbf a_s - \mathbf F_d - (0,\ -m_s g), \qquad \mathbf F_d^{(s+1)} = -\mathbf F_p^{(s)} .
$$

The moment equation is left at zero ("Simplified moment calculation"). The project's documentation site gives the complete Newton–Euler pair for a segment $i$,

$$
\vec F_i = m_i (\vec a_i + \vec g), \qquad \vec M_i = I_i \vec\alpha_i + \vec\omega_i \times (I_i \vec\omega_i),
$$

together with segment energy $E_k = \tfrac12 m \lVert \vec v \rVert^2 + \tfrac12 I \omega^2$ and joint power $P(t) = \vec F \cdot \vec v + \vec M \cdot \vec\omega$. The site writes the centre of mass as $\sum m_i \vec r_i / \sum m_i$. It also gives a dynamic-stability index $S_d = 1 - \sum_t \lVert \text{CoM}(t+1) - \text{CoM}(t) \rVert / (T\, d_{\max})$.[^27] The full recursion, with moments, was implemented in space-computer a few weeks later. The next chapter takes it up. The kinematics module's segment table, with thigh and shank 0.4 m long and their centres of mass at 0.433 of the length from the proximal joint, uses Dempster's ratios.[^28]

A third force model sits in the combat module, written for punches and kicks rather than strides. It is the impulse–momentum form plus aerodynamic drag,

$$
F = \frac{m v}{\Delta t} + \tfrac12 \rho v^2 A C_d, \qquad \rho = 1.225\ \text{kg/m}^3,\ C_d = 0.5,
$$

and it is the first sign in the code of the repository's later turn toward fighting.[^29]

## Standing still: stabilography

Stabilography is the study of the small movements of a body that is trying not to move. A person standing on a force plate sways; the centre of pressure under the feet traces a path a few millimetres wide, and its statistics carry information about balance, fatigue and neurological health. `src/core/motion/stabilography.py` implements the standard measures for a centre-of-pressure (or projected centre-of-mass) trajectory $(x_n, y_n)$ sampled at $f_s$. The measures are the path length $L = \sum \sqrt{\Delta x^2 + \Delta y^2}$, the mean velocity $L / (N / f_s)$, the sway area as a convex hull, and standard deviations and ranges. The file adds Welch power spectra with mean frequency $\sum f P / \sum P$ and median frequency at half the cumulative power, and a stance detector that flags frames whose displacement is below 0.05.[^30]

Its most interesting part is a decomposition proposed by Zatsiorsky and Duarte, **rambling and trembling**. The idea is that a standing body's sway is the sum of two processes. The nervous system continually shifts a reference point about which balance is held: that migrating reference is *rambling*. Around it, the body oscillates under the mechanics of muscles and tendons: that is *trembling*. The reference can be estimated from the data. Whenever the horizontal force on the body is zero, the body is momentarily at an equilibrium point. In the code's version, these "instant equilibrium points" are the samples at which the sway velocity changes sign, found from the zero crossings of `np.gradient`. Interpolating through the positions at those instants gives the rambling trajectory, and the remainder is trembling:[^31]

$$
x_{\text{ramb}}(t) = \operatorname{interp}\bigl(t;\ \{t_k, x(t_k)\}_{\dot x(t_k) = 0}\bigr), \qquad x_{\text{trem}}(t) = x(t) - x_{\text{ramb}}(t).
$$

The decomposition returns later in the programme, where the biomechanics work names rambling and trembling as the supraspinal and the peripheral parts of control. This file is its first appearance in code.

A sprinter has one moment of standing still in a race: the "set" position in the blocks, after the hips rise and before the gun. Among the landmark files is a documentary's slow-motion sequence of a sprinter's block start filmed in a laboratory. In it the hip centre holds still, to within 4 pixels, from frame 178 to frame 264. Figure 8 runs the repository's decomposition on that stretch.

```chart
{"caption": "Sway of the hip centre in the set position: 87 frames of a slow-motion block start (MediaPipe landmarks), before the hips begin to move. The position (deviation from its mean, in pixels) is split by stabilography.py's method into rambling, interpolated through the instants where velocity changes sign, and trembling, the remainder. Click a component in the bars to isolate it; brush the time panels to see a stretch of the path. The whole sway is about half a pixel in standard deviation: at the resolution limit of the landmarks.",
 "spec": {"version": "spectacular/v0", "data": {"url": "07-sway.csv"},
  "fields": {"t_s": {"type": "quantitative", "title": "time in clip (s, slow motion)"}, "fore_aft_px": {"type": "quantitative", "title": "fore–aft (px)"},
             "vertical_px": {"type": "quantitative", "title": "vertical (px)"},
             "component": {"type": "nominal", "title": "component", "domain": ["position", "rambling", "trembling"], "palette": ["#4d4d4d", "#1f77b4", "#ff7f0e"]},
             "equilibrium_point_x": {"type": "nominal", "title": "instant equilibrium point (fore–aft)", "domain": ["yes", "no"]}},
  "layout": {"columns": 2},
  "views": [{"id": "path", "type": "scatter", "title": "Sway path", "x": "fore_aft_px", "y": "vertical_px", "color": "component", "pointSize": 4},
            {"id": "fx", "type": "scatter", "title": "Fore–aft against time", "x": "t_s", "y": "fore_aft_px", "color": "component", "pointSize": 3},
            {"id": "fy", "type": "scatter", "title": "Vertical against time", "x": "t_s", "y": "vertical_px", "color": "component", "pointSize": 3},
            {"id": "comp", "type": "bars", "title": "Component", "field": "component"},
            {"id": "iep", "type": "bars", "title": "Equilibrium point?", "field": "equilibrium_point_x"}]}}
```

The result is instructive in two directions. The method runs and separates the signal as designed: eleven instants of zero fore–aft velocity are found in 87 frames, the rambling trajectory has a standard deviation of 0.33 px and the trembling 0.50 px. But the whole sway is about half a pixel, smaller than the jitter a pose network adds to a landmark. In this clip, as in most video, the set position's sway lies below what the camera can resolve. Stabilography needs a force plate, or a camera much closer to the body, before its decomposition describes the athlete rather than the model.

## A language model reads the numbers

The second pipeline of the first README was meant to close the loop: train a language model on the biomechanical output, so that questions about a race could be answered in words. `MoriartyPipeline` in `src/moriarty_pipeline.py` carries both halves. One is `run_sprint_video_analysis`; the other is a training path whose README example uses `facebook/opt-1.3b` with a 4,096-token context.[^32] The training data file that the path was to fill, `combined_training_data.json`, is committed with the contents `[]`. The language half of the programme was taken up elsewhere, in the repositories of the next part of this book.

The video half ran. A showcase run on 10 June 2025 processed 13 clips, 3,874 frames, in 137.8 s, with a mean pose-detection rate of 64.8 %. The Bolt clip had the highest detection, 100 %, and a rugby clip the most stable track.[^33] The 3,874 frames match exactly the frame count of the landmark files space-computer committed the same day. That match is how the two repositories' data can be joined.

The README of that period also captions an animation as "Ground Reaction Force Estimation … The visualization shows force vectors during foot contact." The file, `grf_visualization.gif`, is a two-second shot of a men's 400 m race with five coloured boxes around runners and a text line per athlete giving speed and stride in pixel units. It contains no force plot. It is one of three distinct animations in the folder, saved under seven names, and like the others it is cut from broadcast footage.

## The sprint as a proposition

The Turbulance language arrived on 24 June 2025, the same day in both repositories. Its compiler is written in Rust (`src/turbulance/grammar.pest`, 714 lines).[^34] Its premise is that an analysis should state what it expects to find before it looks. In the language, a `proposition` names a hypothesis, `motion` blocks state its testable parts, `context` lines bind data, and fuzzy systems grade the evidence. The README restated the sprint in that form:

```
proposition SprintAnalysis:
    motion OptimalTechnique("Athlete demonstrates optimal sprint technique"):
        target_stride_frequency: 4.5..5.2
        maximum_velocity_zone: 60..80 // meters
```

The proposition form is the analysis turned inside out. Instead of extracting every number a clip offers and hoping one of them explains the race, it declares what would count as an explanation and asks the data to confirm or deny it. The idea outlived the video pipeline: declared purposes and testable propositions recur through the rest of the programme.

## What the repository became

From June 2025 the repository was quiet for a year. When work resumed, on 18 July 2026, it was not about sprinting.

The first commit of the new phase added manuscripts to `docs/mechanics/`. One of them rebuilds the musculoskeletal system as a closed electrical circuit. Its title is *Motor Commands and Proprioceptive Return as Phases of a Single Charge Circulation*.[^35] It starts from the Hodgkin–Huxley balance of membrane currents, $C_m\, dV_m/dt = -\sum_k g_k (V_m - E_k) + I_e$. It adds Hill's hyperbola $(F + a)(v + b) = (F_0 + a)\, b$ and then applies Kirchhoff's current law on the graph of neural, muscular and proprioceptive nodes,

$$
\sum_u I_{uv} = C_m^{(v)} \dot V_m^{(v)} + I_{\text{ion}}^{(v)}, \qquad \sum_v q^{(v)} = Q_{\text{total}} ,
$$

choosing the closed path that minimises $\Phi[\gamma] = \sum_{k \in \gamma} J_k^2 / \sigma_k$. Its consequences are stated as a resolution of the deafferentation paradox. By that account, losing proprioceptive return prevents a movement's *completion* and the stretch reflex becomes an autocatalytic oscillator. Posture is then continuous oscillation, and the locomotor central pattern generator a closed-loop resonance. A companion paper, on charge distribution in "orthogonal behavioural conditions", converts locomotion power to a charge rate with $P_{\text{loc}} = \tfrac12 F_{\max}\, \ell_{\text{step}}\, f_{\text{step}}$ and $Q_{\text{mo}} = \sqrt{2 C_{\text{motor}} P_{\text{loc}}}$. It applies them to the author's own instrumented runs. The runs had a peak ground reaction force of 1,920 N, a cadence of 166 steps per minute and a step length of 1.12 m. Together these give $Q_{\text{mo}} = 290.9$ mC/s.[^36] The step length and frequency that the 2025 pipeline tried to read off video reappear here as inputs to a physiological theory.

The same commit added three papers on non-player characters, under `publications/`. *The Purpose of a Character* models an agent as a finite weighted graph of itself. Its identity is a quantity conserved under relabelling (a minimum-cut invariant), and its purpose is the unique attractor of a drive field. *The Physiology of Response* defines when an interaction is relevant to such an agent and what responding costs. *Propagation Mechanics of an Embedded Agent* treats recall as search and derives testimony and divergence between agents without representing them. Each carries validation scripts, with 3,255, 790 and 740 checks passing.[^37]

They were made concrete in a web demonstration, committed in July 2026 under `web/`:

```pull
"A 3D character (xbot) runs with a stated purpose. You chat with it and try to make a compelling case for it to stop or change what it's doing."
```

A language model scores each argument for *purpose gain* and *coherence*, and a deterministic gate decides. The character is persuaded if and only if the purpose gain exceeds a price $p^* = 0.6$ and the coherence is at least 0.5.[^38] The model never decides the verdict. The character's purpose, in its persona file, reads: "I am running the final leg of an endurance trial. My purpose is to reach the finish line without stopping. Running is not a mood I am in — it is what I am for." The runner that the repository was built to measure became the subject of a theory of agents: a body in motion whose purpose is to keep running, tested by whether an argument can stop it.

In September 2026 a last directory arrived, `arcade-fighter/`, a two-character fighting game in TypeScript.[^39] Its fighters have no health bar but stamina and composure. Every attack can miss, land clean or land glancing, and a bad miss can injure the limb that threw it. Injuries and fatigue degrade accuracy and reach without ever locking out input. In single-player mode the opponent reacts every frame through a fast policy while a local language model periodically updates a "case file" on the human player. The physics of the earlier combat module, impulse and drag, became a game whose moves are attempts at raw body actions resolved through a shared physical model.

## What the video could say

The first video pipeline of the programme read a great deal correctly. Pose estimation found a skeleton in every frame of a side-on sprint clip, and joint angles from landmark vectors came out as clean periodic traces. The README's Berlin tables are internally consistent to the hundredth of a second and tell a coherent story of a race won by step length. The code laid out, module by module, the standard methods of video biomechanics: detection and tracking, adaptive smoothing, finite differences, segment models, inverse dynamics, stabilography.

It also met the limits that every video analysis meets, and met them explicitly enough to measure. A single scale factor cannot turn a panning broadcast camera's pixels into metres; the hip that should cross the stadium stays in the middle of the frame. A second difference multiplies a pixel of jitter into twice the acceleration of gravity, and a filter strong enough to remove it removes the ground contact too. The sway of a sprinter in the blocks lies below the resolution of the landmarks. None of the Bolt numbers in the README was measured from the clips in the repository. They came from a data file outside it, and the race's maximum velocity is not in the pixels but in the pixels plus the motion of the camera.

The next repository went further in each of these directions. It assembled a library of clips with their landmark files and added a lifting model for the third dimension, a full Newton–Euler recursion and a Hill muscle. It also added a verification gate so that a language model could not speak about a pose it had not seen. The next chapter follows it.

```repo
moriarty-sese-seko space-computer
```

[^1]: moriarty-sese-seko, first README, commit `e80d064` (2025-04-25): [README.md](https://github.com/fullscreen-triangle/moriarty-sese-seko/blob/e80d064/README.md).
[^2]: Same README, "Pipeline". Module folders: [src/core](https://github.com/fullscreen-triangle/moriarty-sese-seko/tree/HEAD/src/core).
[^3]: [src/pipeline.py](https://github.com/fullscreen-triangle/moriarty-sese-seko/blob/HEAD/src/pipeline.py) (`VideoPipeline`); [src/core_integrator.py](https://github.com/fullscreen-triangle/moriarty-sese-seko/blob/HEAD/src/core_integrator.py).
[^4]: Conversion of each MediaPipe result to `[x, y, z, visibility]` × 33: `src/pipeline.py`, lines 196–218.
[^5]: [docs/biomechanics.html](https://github.com/fullscreen-triangle/moriarty-sese-seko/blob/HEAD/docs/biomechanics.html), line 311.
[^6]: `src/pipeline.py`, lines 36–60 (model complexity) and 512 (complexity 1 in the distributed path).
[^7]: `analyze_pose`, `src/pipeline.py`, lines 286–321.
[^8]: space-computer, [datasources/models/bolt-force-motion_pose_data.json](https://github.com/fullscreen-triangle/space-computer/blob/HEAD/datasources/models/bolt-force-motion_pose_data.json); the figures' tables are written by `scripts/07-moriarty.py` in this book's sources.
[^9]: [src/core/pose/human_detector.py](https://github.com/fullscreen-triangle/moriarty-sese-seko/blob/HEAD/src/core/pose/human_detector.py), lines 22–49.
[^10]: [src/core/pose/multi_person_tracker.py](https://github.com/fullscreen-triangle/moriarty-sese-seko/blob/HEAD/src/core/pose/multi_person_tracker.py), lines 310–387.
[^11]: [src/core/pose/athlete_detection.py](https://github.com/fullscreen-triangle/moriarty-sese-seko/blob/HEAD/src/core/pose/athlete_detection.py), lines 7–57.
[^12]: [src/core/pose/one_euro_filter.py](https://github.com/fullscreen-triangle/moriarty-sese-seko/blob/HEAD/src/core/pose/one_euro_filter.py). The filter: G. Casiez, N. Roussel and D. Vogel, "1€ Filter", Conference on Human Factors in Computing Systems (CHI) 2012.
[^13]: `SpeedEstimator.calibrate`, [src/core/motion/movement_detector.py](https://github.com/fullscreen-triangle/moriarty-sese-seko/blob/HEAD/src/core/motion/movement_detector.py), lines 35–36.
[^14]: `HumanDetector.calibrate`, `human_detector.py`, lines 51–66.
[^15]: `movement_detector.py`, lines 46–81.
[^16]: [src/core/dynamics/kinematics_analyzer.py](https://github.com/fullscreen-triangle/moriarty-sese-seko/blob/HEAD/src/core/dynamics/kinematics_analyzer.py), lines 141–162.
[^17]: [src/core/dynamics/grf_analyzer.py](https://github.com/fullscreen-triangle/moriarty-sese-seko/blob/HEAD/src/core/dynamics/grf_analyzer.py), lines 179–194.
[^18]: `kinematics_analyzer.py`, lines 79–135.
[^19]: `docs/biomechanics.html`, lines 322–326; [src/core/pose/skeleton.py](https://github.com/fullscreen-triangle/moriarty-sese-seko/blob/HEAD/src/core/pose/skeleton.py), lines 46–47.
[^20]: [src/core/dynamics/stride_analyzer.py](https://github.com/fullscreen-triangle/moriarty-sese-seko/blob/HEAD/src/core/dynamics/stride_analyzer.py), lines 81–112.
[^21]: [src/core/dynamics/sync_analyzer.py](https://github.com/fullscreen-triangle/moriarty-sese-seko/blob/HEAD/src/core/dynamics/sync_analyzer.py), lines 77–114.
[^22]: README at commit `83f764f` (2025-05-18), "Berlin 2009 World Record Analysis": [README.md](https://github.com/fullscreen-triangle/moriarty-sese-seko/blob/83f764f/README.md). The section was condensed on 20 May (`1861334`) to three bullets that survive in the current README.
[^23]: Commits `21c251d` and `1cb1e34` (2025-06-24).
[^24]: [examples/sprint_analysis.tbn](https://github.com/fullscreen-triangle/moriarty-sese-seko/blob/HEAD/examples/sprint_analysis.tbn), lines 23–24 and 155–165.
[^25]: `grf_analyzer.py`, lines 16 and 153–164.
[^26]: [src/core/dynamics/dynamics_analyzer.py](https://github.com/fullscreen-triangle/moriarty-sese-seko/blob/HEAD/src/core/dynamics/dynamics_analyzer.py), lines 22–24 and 177–212.
[^27]: `docs/biomechanics.html`, lines 335–345.
[^28]: `kinematics_analyzer.py`, lines 18–24.
[^29]: [src/core/motion/base.py](https://github.com/fullscreen-triangle/moriarty-sese-seko/blob/HEAD/src/core/motion/base.py), lines 51–82 and 206–218.
[^30]: [src/core/motion/stabilography.py](https://github.com/fullscreen-triangle/moriarty-sese-seko/blob/HEAD/src/core/motion/stabilography.py), lines 33–125.
[^31]: `stabilography.py`, lines 77–118. The set-position stretch comes from space-computer's `powell-start_pose_data.json`, frames 178–264.
[^32]: [src/moriarty_pipeline.py](https://github.com/fullscreen-triangle/moriarty-sese-seko/blob/HEAD/src/moriarty_pipeline.py); README of `e80d064`.
[^33]: [moriarty_showcase_report_20250610_165343.txt](https://github.com/fullscreen-triangle/moriarty-sese-seko/blob/HEAD/moriarty_showcase_report_20250610_165343.txt).
[^34]: [src/turbulance/grammar.pest](https://github.com/fullscreen-triangle/moriarty-sese-seko/blob/HEAD/src/turbulance/grammar.pest).
[^35]: [docs/mechanics/derivation-of-musco-skeletal-system.tex](https://github.com/fullscreen-triangle/moriarty-sese-seko/blob/HEAD/docs/mechanics/derivation-of-musco-skeletal-system.tex), lines 257–260, 373–376, 406–409, 461–464 and 537–540; commit `93fd25d` (2026-07-18).
[^36]: [docs/mechanics/orthogonal-charge-quantification.tex](https://github.com/fullscreen-triangle/moriarty-sese-seko/blob/HEAD/docs/mechanics/orthogonal-charge-quantification.tex), lines 381–390 and 583–590.
[^37]: [publications/](https://github.com/fullscreen-triangle/moriarty-sese-seko/tree/HEAD/publications), each with `validation/results.json`.
[^38]: [web/README.md](https://github.com/fullscreen-triangle/moriarty-sese-seko/blob/HEAD/web/README.md); the gate is `web/src/lib/scorer.js`, lines 28–35, and the persona `web/src/lib/persona.js`, line 24. Both files are kept out of the public repository by its ignore rules.
[^39]: [arcade-fighter/README.md](https://github.com/fullscreen-triangle/moriarty-sese-seko/blob/HEAD/arcade-fighter/README.md) (2026-09-08 to 2026-09-12).

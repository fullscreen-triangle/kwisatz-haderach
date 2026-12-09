"""Chapter 19 figures: the sky as a clock (disc rates, setting angles, the homography angle), and
the class trees of the two readers that came out of the geocoder.

The sky figures are public geometry. The class trees restate, as edges, the hierarchies the
readers' own documentation lists (names and statuses only). Standard library only.
"""
import csv
import math
import random
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent / "data"


def write(name, header, rows):
    with open(DATA / name, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(rows)
    print(name, len(rows), "rows")


# 1. How fast a disc crosses the sky, in its own diameters ----------------------------------
rows = []
for body, dmax, rate_lo, rate_hi, diam in (("Sun", 23.44, 15.0, 15.0, (31.5, 32.6)),
                                          ("Moon", 28.6, 15.041 - 0.64, 15.041 - 0.49, (29.3, 34.1))):
    for i in range(-int(dmax * 2), int(dmax * 2) + 1):
        d = i / 2
        for D in diam:
            for rate in sorted({rate_lo, rate_hi}):
                v = rate * math.cos(math.radians(d)) / (D * 60)
                rows.append([body, d, D, round(rate, 3), round(v, 6), round(1 / v, 1)])
write("19-discs.csv", ["body", "declination_deg", "diameter_arcmin", "rate_arcsec_s", "diameters_per_s",
                       "seconds_per_diameter"], rows)
vals = [r[4] for r in rows]
print("diameters per second: %.5f .. %.5f" % (min(vals), max(vals)))

# 2. The angle a setting body's path makes with the horizon -----------------------------------
rows = []
for dec in (-23.44, -15.0, -5.0, 0.0, 5.0, 15.0, 23.44):
    lab = f"{dec:+.1f}°"
    for i in range(0, 141):
        lat = i * 0.5
        c2, s2 = math.cos(math.radians(lat)) ** 2, math.sin(math.radians(dec)) ** 2
        if c2 <= s2:
            continue
        sa = math.sqrt(c2 - s2) / math.cos(math.radians(dec))
        a = math.degrees(math.asin(min(1.0, sa)))
        app = math.degrees(math.atan(0.8 * math.tan(math.radians(a))))
        rows.append([lat, lab, round(a, 3), round(app, 3)])
write("19-setting.csv", ["latitude_deg", "declination", "path_angle_deg", "apparent_angle_deg"], rows)
d = 13.5
for lat in (0, 30, 52.51, 60):
    c2, s2 = math.cos(math.radians(lat)) ** 2, math.sin(math.radians(d)) ** 2
    print("lat", lat, "dec 13.5 path angle", round(math.degrees(math.asin(math.sqrt(c2 - s2) / math.cos(math.radians(d)))), 2))

# 3. The angle the Earth turned, from a homography, without calibration --------------------------
OMEGA = 15.041  # arcsec per second


def matmul(A, B):
    return [[sum(A[i][k] * B[k][j] for k in range(3)) for j in range(3)] for i in range(3)]


def inv3(K):
    f, cx, cy = K[0][0], K[0][2], K[1][2]
    return [[1 / f, 0, -cx / f], [0, 1 / f, -cy / f], [0, 0, 1]]


def rot(axis, th):
    x, y, z = axis
    c, s, C = math.cos(th), math.sin(th), 1 - math.cos(th)
    return [[c + x * x * C, x * y * C - z * s, x * z * C + y * s],
            [y * x * C + z * s, c + y * y * C, y * z * C - x * s],
            [z * x * C - y * s, z * y * C + x * s, c + z * z * C]]


def det3(M):
    return (M[0][0] * (M[1][1] * M[2][2] - M[1][2] * M[2][1]) - M[0][1] * (M[1][0] * M[2][2] - M[1][2] * M[2][0])
            + M[0][2] * (M[1][0] * M[2][1] - M[1][1] * M[2][0]))


def angle(H):
    dt = det3(H)
    s = math.copysign(abs(dt) ** (1 / 3), dt)
    E = [[H[i][j] / s - (1 if i == j else 0) for j in range(3)] for i in range(3)]
    m = sum(E[i][i] * E[j][j] - E[i][j] * E[j][i] for i in range(3) for j in range(i + 1, 3))
    return 2 * math.asin(min(1.0, 0.5 * math.sqrt(max(m, 0.0))))


rng = random.Random(19)
rows = []
for noise_as in (0.5, 5.0, 50.0):
    eps = math.radians(noise_as / 3600)
    for dur in (1, 2, 5, 10, 20, 30, 60, 120, 300, 600):
        for trial in range(12):
            f = rng.uniform(800, 6000)
            K = [[f, 0, rng.uniform(300, 1700)], [0, f, rng.uniform(200, 900)], [0, 0, 1]]
            ax = [rng.gauss(0, 1) for _ in range(3)]
            n = math.sqrt(sum(a * a for a in ax))
            ax = [a / n for a in ax]
            th = math.radians(OMEGA * dur / 3600)
            R = rot(ax, th)
            Rn = [[R[i][j] + eps * rng.gauss(0, 1) for j in range(3)] for i in range(3)]
            H = matmul(matmul(K, Rn), inv3(K))
            scale = rng.uniform(0.2, 5.0)              # a homography is known only up to scale
            H = [[scale * v for v in row] for row in H]
            got = math.degrees(angle(H)) * 3600
            true = OMEGA * dur
            rows.append([dur, f"{noise_as:g}″ per entry", trial, round(f, 0), round(true, 3), round(got, 3),
                         round(got / true, 4)])
write("19-homography.csv", ["clip_s", "angular_noise", "trial", "focal_px", "true_angle_arcsec",
                            "read_angle_arcsec", "rate_ratio"], rows)

# 4. The audio reader's classes (tsuchi), as edges --------------------------------------------
T = [("imprint", "chain_imprint", "declared"), ("chain_imprint", "noise_floor", "read"),
     ("chain_imprint", "bandwidth", "read"), ("imprint", "environment_imprint", "declared"),
     ("environment_imprint", "periodic_tonal", "declared"), ("periodic_tonal", "mains_hum", "read"),
     ("periodic_tonal", "blade_passing", "declared"), ("blade_passing", "tonal_doppler", "declared"),
     ("environment_imprint", "spatial_field", "read"), ("environment_imprint", "reverberation", "declared"),
     ("environment_imprint", "propagated_impulse", "declared"),
     ("environment_imprint", "known_recording_content", "declared"),
     ("environment_imprint", "enf_flicker (image)", "declared")]
write("19-audio-classes.csv", ["source", "target", "status"], T)

# 5. The image reader's classes (kage): class, constraint it tests, status ---------------------
K = [("chain_imprint", "sensor_noise", "one camera", "read"), ("chain_imprint", "fixed_pattern", "one camera", "declared"),
     ("chain_imprint", "lens_geometry", "one camera", "declared"),
     ("chain_imprint", "rolling_shutter", "one camera", "declared"),
     ("chain_imprint", "motion_blur", "one time scale", "declared"),
     ("chain_imprint", "exposure_response", "one camera", "declared"),
     ("environment_imprint", "rigid_geometry", "one rigid world", "declared"),
     ("environment_imprint", "shadow_geometry", "one light", "declared"),
     ("environment_imprint", "ballistic", "one time scale", "declared"),
     ("environment_imprint", "stance_contact", "one rigid world", "declared"),
     ("environment_imprint", "gait_mechanics", "one time scale", "declared"),
     ("diurnal_rotation", "disc_drift", "one time scale", "read"),
     ("diurnal_rotation", "star_rotation", "one time scale", "read"),
     ("diurnal_rotation", "disc_setting", "one light", "read"),
     ("environment_imprint", "wave_dispersion", "one time scale", "declared"),
     ("environment_imprint", "pendulum", "one time scale", "declared"),
     ("environment_imprint", "clock_face", "one time scale", "declared"),
     ("environment_imprint", "skin_pulse", "one time scale", "declared"),
     ("environment_imprint", "enf_flicker", "one grid", "read"),
     ("coupling", "grid_coupling", "one grid", "read"),
     ("coupling", "propagated_impulse", "one speed of sound", "declared"),
     ("coupling", "tonal_doppler", "one speed of sound", "declared"),
     ("coupling", "reverberation_volume", "one rigid world", "declared")]
write("19-image-classes.csv", ["family", "class", "constraint", "status"], K)

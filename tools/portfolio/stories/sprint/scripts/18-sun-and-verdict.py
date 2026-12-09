"""Chapter 18 figures: the sun over the Olympiastadion on 16 August 2009, the trade between a
place's radius and a clock, the claim's expansion into tests, and the corroboration rule on
synthetic bands.

The solar position is the NOAA Solar Calculator algorithm (after Meeus) with its refraction
correction, the algorithm the geocoder states it uses. Standard library only.
"""
import csv
import math
from datetime import datetime, timedelta, timezone
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent / "data"
LAT, LON = 52.5147, 13.2395


def write(name, header, rows):
    with open(DATA / name, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(rows)
    print(name, len(rows), "rows")


def rad(x):
    return math.radians(x)


def deg(x):
    return math.degrees(x)


def sun(t: datetime, lat=LAT, lon=LON):
    jd = t.timestamp() / 86400 + 2440587.5
    T = (jd - 2451545.0) / 36525
    L0 = (280.46646 + T * (36000.76983 + 0.0003032 * T)) % 360
    M = 357.52911 + T * (35999.05029 - 0.0001537 * T)
    e = 0.016708634 - T * (0.000042037 + 0.0000001267 * T)
    Cc = (math.sin(rad(M)) * (1.914602 - T * (0.004817 + 0.000014 * T))
          + math.sin(rad(2 * M)) * (0.019993 - 0.000101 * T) + math.sin(rad(3 * M)) * 0.000289)
    om = 125.04 - 1934.136 * T
    lam = L0 + Cc - 0.00569 - 0.00478 * math.sin(rad(om))
    eps0 = 23 + (26 + (21.448 - T * (46.815 + T * (0.00059 - T * 0.001813))) / 60) / 60
    eps = eps0 + 0.00256 * math.cos(rad(om))
    dec = deg(math.asin(math.sin(rad(eps)) * math.sin(rad(lam))))
    y = math.tan(rad(eps / 2)) ** 2
    eot = 4 * deg(y * math.sin(2 * rad(L0)) - 2 * e * math.sin(rad(M))
                  + 4 * e * y * math.sin(rad(M)) * math.cos(2 * rad(L0))
                  - 0.5 * y * y * math.sin(4 * rad(L0)) - 1.25 * e * e * math.sin(2 * rad(M)))
    minutes = t.hour * 60 + t.minute + t.second / 60
    tst = (minutes + eot + 4 * lon) % 1440
    H = tst / 4 - 180
    cz = (math.sin(rad(lat)) * math.sin(rad(dec)) + math.cos(rad(lat)) * math.cos(rad(dec)) * math.cos(rad(H)))
    cz = max(-1.0, min(1.0, cz))
    elev = 90 - deg(math.acos(cz))
    az = (deg(math.atan2(math.sin(rad(H)), math.cos(rad(H)) * math.sin(rad(lat))
                         - math.tan(rad(dec)) * math.cos(rad(lat)))) + 180) % 360
    if elev > 85:
        r = 0.0
    elif elev > 5:
        te = math.tan(rad(elev))
        r = 58.1 / te - 0.07 / te ** 3 + 0.000086 / te ** 5
    elif elev > -0.575:
        r = 1735 + elev * (-518.2 + elev * (103.4 + elev * (-12.79 + elev * 0.711)))
    else:
        r = -20.772 / math.tan(rad(elev))
    return az, elev, elev + r / 3600, dec, eot


# 1. The whole day, minute by minute ----------------------------------------------------
day = datetime(2009, 8, 16, tzinfo=timezone.utc)
rows = []
events = {}
prev = None
for k in range(1440):
    t = day + timedelta(minutes=k)
    az, el, app, dec, eot = sun(t)
    if el > -0.833:
        phase = "day"
    elif el > -6:
        phase = "civil twilight"
    elif el > -12:
        phase = "nautical twilight"
    elif el > -18:
        phase = "astronomical twilight"
    else:
        phase = "night"
    shadow = "readable shadow (sun 3° or higher)" if app >= 3 else ("sun up, too low" if el > -0.833 else "sun down")
    moment = "any other minute"
    if k == 18 * 60 + 37:
        moment = "20:37 CEST, the biomechanics manuscript"
    elif 19 * 60 + 30 <= k <= 19 * 60 + 40:
        moment = "claim window 21:30–21:40 CEST"
    rows.append([round(k / 60, 4), round(k / 60 + 2, 4), f"{(k // 60 + 2) % 24:02d}:{k % 60:02d}",
                 round(az, 3), round(el, 3), round(app, 3), phase, shadow,
                 round((az + 180) % 360, 2) if app >= 3 else "",
                 round(1 / math.tan(rad(app)), 3) if app >= 3 else "", moment])
    if prev is not None and k > 720:
        for name, lim, now, before in (("sunset", -0.833, el, prev[0]), ("civil dusk", -6, el, prev[0]),
                                       ("nautical dusk", -12, el, prev[0]), ("astronomical dusk", -18, el, prev[0]),
                                       ("last readable shadow", 3, app, prev[1])):
            if before > lim >= now:
                events[name] = t
    prev = (el, app)
write("18-sun.csv", ["utc_h", "cest_h", "cest", "azimuth_deg", "elevation_deg", "elevation_apparent_deg",
                     "phase", "shadow", "shadow_bearing_deg", "shadow_length_per_height", "moment"], rows)
for k, v in events.items():
    print(k, v.strftime("%H:%M UTC"))
for hh, mm in ((16, 0), (18, 0), (18, 30), (18, 37), (19, 0), (19, 30), (19, 35), (19, 40), (20, 0), (21, 0)):
    az, el, app, dec, eot = sun(day.replace(hour=hh, minute=mm))
    print(f"{hh:02d}:{mm:02d} UTC az {az:.2f} el {el:.2f} app {app:.2f} dec {dec:.2f} eot {eot:.2f}")
noon = max(range(1440), key=lambda k: sun(day + timedelta(minutes=k))[1])
print("culmination", (day + timedelta(minutes=noon)).strftime("%H:%M"), round(sun(day + timedelta(minutes=noon))[1], 2))

# 2. A place's radius as a clock error --------------------------------------------------
R_E, OMEGA = 6371000.0, 7.2921e-5
rows = []
for lat, lab in ((0.0, "equator"), (30.0, "30° N"), (52.51, "52.5° N, Berlin"), (70.0, "70° N")):
    for i in range(61):
        r = 10 ** (i / 20)                       # 1 m to 1 km
        rows.append([round(r, 3), lab, round(1000 * r / (R_E * OMEGA * math.cos(rad(lat))), 3)])
write("18-place-clock.csv", ["radius_m", "latitude", "clock_ms"], rows)
print("150 m at 52.51 N:", round(150 / (R_E * OMEGA * math.cos(rad(52.51))), 3), "s;",
      "1 m at the equator:", round(1000 / (R_E * OMEGA), 3), "ms")

# 3. Star-bearing bands: width ~ 2 (b + eta) / omega, eta = 1" + r / R ---------------------
rows = []
for r, lab in ((1.0, "1 m (a surveyed point)"), (150.0, "150 m (the Bolt claim)"), (1000.0, "1 km")):
    eta = 1.0 + r / R_E * 206264.8
    for i in range(61):
        b = 0.1 * 10 ** (i / 20 * 1.5)            # 0.1" to ~100"
        rows.append([round(b, 3), lab, round(2 * (b + eta) / 15.041, 3)])
write("18-stars.csv", ["bearing_halfwidth_arcsec", "place", "band_s"], rows)

# 4. The claim, expanded through the catalogue --------------------------------------------
CLAIM = "Claim: Olympiastadion ±150 m, first frame 19:30–19:40 UTC"
G_DS = "Dataset: grid frequency, Continental Europe (placeholder)"
S_DS = "Dataset: solar ephemeris (computed)"
GRID = "Emitter: Continental Europe grid, 50 Hz"
SUN = "Emitter: the Sun"
HUM, FLK, SHD = "Signature: enf_hum (audio)", "Signature: enf_flicker (image)", "Signature: shadow_azimuth (image)"
S_HUM, S_FLK, S_SHD = ("System: hum track against the grid record", "System: flicker against the grid record",
                       "System: shadow bearing against the ephemeris")
GAP, PRE = "Outcome: dataset_gap", "Outcome: precondition_unmet"
NODE, VERD = "Node first_frame: undecided", "Verdict: claim undecided"
edges = [(CLAIM, G_DS, "coverage"), (CLAIM, S_DS, "coverage"), (G_DS, GRID, "records"), (S_DS, SUN, "records"),
         (GRID, HUM, "imprints"), (GRID, FLK, "imprints"), (SUN, SHD, "imprints"),
         (HUM, S_HUM, "read by"), (FLK, S_FLK, "read by"), (SHD, S_SHD, "read by"),
         (S_HUM, GAP, "outcome"), (S_FLK, GAP, "outcome"), (S_SHD, PRE, "outcome"),
         (GAP, NODE, "solution"), (GAP, NODE, "solution"), (PRE, NODE, "solution"), (NODE, VERD, "decision")]
write("18-claim.csv", ["source", "target", "step"], edges)

# 5. The corroboration rule on synthetic bands (seconds after 19:35:00 UTC) ------------------
S = [
    ("1. hum alone", "hum (ENF match)", "microphone", -1.8, 2.1, "open"),
    ("1. hum alone", "value", "none", None, None, "undecided"),
    ("2. hum and shadow", "hum (ENF match)", "microphone", -1.8, 2.1, "corroborating"),
    ("2. hum and shadow", "shadow bearing", "image sensor", -40.0, 35.0, "corroborating"),
    ("2. hum and shadow", "value", "intersection", -1.8, 2.1, "solved value"),
    ("3. hum and stars", "hum (ENF match)", "microphone", -1.8, 2.1, "corroborating"),
    ("3. hum and stars", "star bearings", "image sensor", 0.4, 0.9, "corroborating"),
    ("3. hum and stars", "value", "intersection", 0.4, 0.9, "solved value"),
    ("4. two harmonics, one microphone", "hum, 2nd harmonic", "microphone", -1.8, 2.1, "open"),
    ("4. two harmonics, one microphone", "hum, 3rd harmonic", "microphone", -2.5, 1.2, "open"),
    ("4. two harmonics, one microphone", "value", "none", None, None, "undecided"),
    ("5. an outlier", "hum (ENF match)", "microphone", -1.8, 2.1, "corroborating"),
    ("5. an outlier", "star bearings", "image sensor", 0.4, 0.9, "corroborating"),
    ("5. an outlier", "second camera's stars", "camera 2", 31.0, 33.5, "declined"),
    ("5. an outlier", "value", "intersection", 0.4, 0.9, "solved value"),
    ("6. two cliques tie", "hum (ENF match)", "microphone", -1.8, 2.1, "open"),
    ("6. two cliques tie", "star bearings", "image sensor", 0.4, 0.9, "open"),
    ("6. two cliques tie", "second recording's hum", "microphone 2", 60.5, 63.0, "open"),
    ("6. two cliques tie", "second recording's stars", "camera 2", 61.0, 61.8, "open"),
    ("6. two cliques tie", "value", "none", None, None, "undecided"),
    ("7. a shared error", "hum (record 30 s late)", "microphone", 28.2, 32.1, "corroborating"),
    ("7. a shared error", "stars (clock 30 s late)", "image sensor", 30.4, 30.9, "corroborating"),
    ("7. a shared error", "value", "intersection", 30.4, 30.9, "solved value"),
]
write("18-decision.csv", ["case", "system", "sensor", "low_s", "high_s", "role"],
      [[a, b, c, "" if d is None else d, "" if e is None else e, f] for a, b, c, d, e, f in S])

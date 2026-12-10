"""Products page 05 figures: the geocoding and Earth-rotation extension of geodcat-ap-plus-consumer.

1. The decision rule on eight synthetic nodes (interval graph, cliques, corroboration, roles).
2. Time and longitude: the floor a claim's radius puts under a star clock, r / (R ω cos φ).
3. E7b: band width against bearing half-width, measured (from the experiment's published
   medians) and the manuscript's approximation 2(h + η0)/ω.
4. E7c: one camera, a wrong clock (rows rebuilt from the published counts, 100 per error).
5. The 62 zonal-tide terms of IERS Conventions (2010) Table 8.1: period and amplitude.
6. A year of zonal tides (2026): their effect on the length of day, term group by term group.
7. Day-length bands from merged nights: width against the spacing of the nights.
8. The tidal envelope against a record that runs fast: the book's re-computation over the
   two-day spans of E8's four months, with the tides of item 5.

The tide series is a port of the system's own tides.rs (a translation of the IERS routine
RG_ZONT2); the port is checked against the IERS test case below. Everything else is the
system's published numbers or a direct evaluation of its stated formulas. Standard library only.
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


# ---------------------------------------------------------------------------------------
# 1. The decision rule on eight synthetic nodes
# ---------------------------------------------------------------------------------------
# Times are seconds after the start of a claimed window of 600 s; the first frame is truly
# at 210 s, except in case F, where the recording was made at 708 s, outside the claim. Each band: (label, system, sensors, low, high).
CASES = {
    "A two sensors agree": [
        ("hum", "hum", {"microphone"}, 195, 235),
        ("shadow", "shadow bearing", {"image sensor"}, 150, 290),
        ("stars", "star position", {"image sensor"}, 204, 216),
    ],
    "B one sensor only": [
        ("hum", "hum", {"microphone"}, 195, 235),
    ],
    "C two systems, one sensor": [
        ("shadow", "shadow bearing", {"image sensor"}, 150, 290),
        ("stars", "star position", {"image sensor"}, 204, 216),
    ],
    "D an outlier declined": [
        ("hum", "hum", {"microphone"}, 195, 235),
        ("stars", "star position", {"image sensor"}, 204, 216),
        ("hum, other lag", "hum", {"microphone"}, 470, 520),
    ],
    "E common shift of 40 s": [
        ("hum", "hum", {"microphone"}, 235, 275),
        ("shadow", "shadow bearing", {"image sensor"}, 190, 330),
        ("stars", "star position", {"image sensor"}, 244, 256),
    ],
    "F solved outside the window": [
        ("hum", "hum", {"microphone"}, 690, 730),
        ("stars", "star position", {"image sensor"}, 702, 714),
    ],
    "G a wide partner passes an error": [
        ("shadow", "shadow bearing", {"image sensor"}, 150, 290),
        ("hum", "hum", {"microphone"}, 238, 248),
    ],
    "H two cliques tie": [
        ("hum", "hum", {"microphone"}, 100, 130),
        ("stars", "star position", {"image sensor"}, 110, 122),
        ("hum, other lag", "hum", {"microphone"}, 400, 430),
        ("shadow", "shadow bearing", {"image sensor"}, 405, 470),
    ],
}
WINDOW = (0.0, 600.0)
TRUTH = 210.0


def maximal_cliques(bands):
    """Maximal cliques of an interval graph by a sweep over sorted endpoints; touching
    intervals overlap (starts sort before ends at equal coordinates)."""
    events = []
    for i, b in enumerate(bands):
        events.append((b[3], 0, i))
        events.append((b[4], 1, i))
    events.sort()
    active, cliques, grew = set(), [], False
    for _, kind, i in events:
        if kind == 0:
            active.add(i)
            grew = True
        else:
            if grew:
                cliques.append(frozenset(active))
            grew = False
            active.discard(i)
    return cliques


def corroborated(clique, bands):
    members = sorted(clique)
    return any(not (bands[i][2] & bands[j][2]) for k, i in enumerate(members) for j in members[k + 1:])


def decide(bands):
    cliques = maximal_cliques(bands)
    good = [c for c in cliques if corroborated(c, bands)]
    if good:
        size = max(len(c) for c in good)
        top = [c for c in good if len(c) == size]
        if len(top) == 1:
            k = top[0]
            lo = max(bands[i][3] for i in k)
            hi = min(bands[i][4] for i in k)
            roles = []
            hw_v = (hi - lo) / 2
            for i, b in enumerate(bands):
                if i in k:
                    roles.append(("corroborating", ""))
                else:
                    gap = b[3] - hi if b[3] > hi else lo - b[4]
                    margin = gap / ((b[4] - b[3]) / 2 + hw_v)
                    roles.append(("declined", f"{margin:.1f}"))
            return "solved", (lo, hi), roles
    return "undecided", None, [("open", "") for _ in bands]


def verdict(status, value):
    if status != "solved":
        return "undecided"
    lo, hi = value
    return "consistent" if hi >= WINDOW[0] and lo <= WINDOW[1] else "contradicted"


rows = []
for case, bands in CASES.items():
    status, value, roles = decide(bands)
    v = verdict(status, value)
    for b, (role, margin) in zip(bands, roles):
        rows.append([case, f"{case[0]} {b[0]}", b[1], " + ".join(sorted(b[2])), b[3], b[4], role, margin,
                     status, v])
    if value:
        truth = 708.0 if case.startswith("F") else TRUTH  # in F the claim itself is wrong
        holds = "holds the truth" if value[0] <= truth <= value[1] else "misses the truth"
        rows.append([case, f"{case[0]} value V", "value", "", value[0], value[1], f"value, {holds}", "",
                     status, v])
    print(case, status, value, v)
write("05-decision.csv", ["case", "band", "system", "sensors", "low_s", "high_s", "role", "margin",
                          "status", "verdict"], rows)

# ---------------------------------------------------------------------------------------
# 2. Time and longitude: r / (R ω cos φ)
# ---------------------------------------------------------------------------------------
R_EARTH = 6_371_008.8
OMEGA = 15.041 / 3600 * math.pi / 180  # rad per second of UT1 (15.041 arcsec/s)
rows = []
for radius in (1, 10, 150, 1000):
    for i in range(0, 171):
        lat = -85 + i
        floor = radius / (R_EARTH * OMEGA * math.cos(math.radians(lat)))
        rows.append([radius and f"{radius} m", lat, round(floor, 5), round(math.log10(floor), 4)])
write("05-time-longitude.csv", ["radius", "latitude_deg", "floor_s", "log10_floor_s"], rows)
print("1 m, equator:", 1 / (R_EARTH * OMEGA), "s; 150 m at 52.51 N:",
      150 / (R_EARTH * OMEGA * math.cos(math.radians(52.51))), "s")

# ---------------------------------------------------------------------------------------
# 3. E7b: medians published in validation/results/dev/e7.json
# ---------------------------------------------------------------------------------------
E7B = {  # h arcsec: (first_frame median width, contains %, ut1_minus_utc median width, contains %)
    0.3: (0.180, 100, 0.200, 100),
    1.0: (0.240, 100, 0.260, 100),
    3.0: (0.420, 99, 0.440, 100),
    10.0: (0.800, 90, 0.820, 91),
    30.0: (1.720, 85.3, 1.380, 86.2),
}
ETA0 = 1.0
OMEGA_ARCSEC = 15.041
rows = []
for h, (ff, ffc, ut, utc) in E7B.items():
    rows.append(["E7b first_frame", h, round(math.log10(h), 4), ff, ffc])
    rows.append(["E7b ut1_minus_utc", h, round(math.log10(h), 4), ut, utc])
for i in range(0, 201):
    h = 10 ** (math.log10(0.2) + i * (math.log10(40) - math.log10(0.2)) / 200)
    rows.append(["2(h + η0)/ω", round(h, 4), round(math.log10(h), 4), round(2 * (h + ETA0) / OMEGA_ARCSEC, 4), ""])
write("05-e7b.csv", ["series", "half_width_arcsec", "log10_half_width", "median_width_s", "contains_pct"], rows)

# ---------------------------------------------------------------------------------------
# 4. E7c: one camera, a wrong clock; 100 recordings per clock error, published counts
# ---------------------------------------------------------------------------------------
E7C = {0.0: (100, 0, 0), 0.1: (80, 20, 0), 0.3: (0, 100, 0), 0.5: (0, 100, 0), 0.8: (0, 97, 3),
       1.2: (0, 0, 100), 1.6: (0, 0, 100)}
rows = []
for c, (good, bad, excl) in E7C.items():
    k = 0
    for outcome, n in (("band holds the truth", good), ("band misses the truth", bad),
                       ("recording excluded", excl)):
        for _ in range(n):
            k += 1
            rows.append([f"{c:.1f} s", c, k, outcome])
write("05-e7c.csv", ["clock_error", "clock_error_s", "recording", "outcome"], rows)

# ---------------------------------------------------------------------------------------
# 5. Zonal tides: a port of tides.rs (IERS Conventions 2010, Table 8.1; RG_ZONT2)
# ---------------------------------------------------------------------------------------
ARCSEC = 2 * math.pi / 1_296_000.0
J2000 = 2_451_545.0
POLY = [
    (485_868.249036, 1_717_915_923.2178, 31.8792, 0.051635, -0.00024470),
    (1_287_104.79305, 129_596_581.0481, -0.5532, 0.000136, -0.00001149),
    (335_779.526232, 1_739_527_262.8478, -12.7512, -0.001037, 0.00000417),
    (1_072_260.70369, 1_602_961_601.2090, -6.3706, 0.006593, -0.00003169),
    (450_160.398036, -6_962_890.5431, 7.4722, 0.007702, -0.00005939),
]
TERMS = [
    ((1, 0, 2, 2, 2), (-0.0235, 0.0000, 0.2617, 0.0000)), ((2, 0, 2, 0, 1), (-0.0404, 0.0000, 0.3706, 0.0000)),
    ((2, 0, 2, 0, 2), (-0.0987, 0.0000, 0.9041, 0.0000)), ((0, 0, 2, 2, 1), (-0.0508, 0.0000, 0.4499, 0.0000)),
    ((0, 0, 2, 2, 2), (-0.1231, 0.0000, 1.0904, 0.0000)), ((1, 0, 2, 0, 0), (-0.0385, 0.0000, 0.2659, 0.0000)),
    ((1, 0, 2, 0, 1), (-0.4108, 0.0000, 2.8298, 0.0000)), ((1, 0, 2, 0, 2), (-0.9926, 0.0000, 6.8291, 0.0000)),
    ((3, 0, 0, 0, 0), (-0.0179, 0.0000, 0.1222, 0.0000)), ((-1, 0, 2, 2, 1), (-0.0818, 0.0000, 0.5384, 0.0000)),
    ((-1, 0, 2, 2, 2), (-0.1974, 0.0000, 1.2978, 0.0000)), ((1, 0, 0, 2, 0), (-0.0761, 0.0000, 0.4976, 0.0000)),
    ((2, 0, 2, -2, 2), (0.0216, 0.0000, -0.1060, 0.0000)), ((0, 1, 2, 0, 2), (0.0254, 0.0000, -0.1211, 0.0000)),
    ((0, 0, 2, 0, 0), (-0.2989, 0.0000, 1.3804, 0.0000)), ((0, 0, 2, 0, 1), (-3.1873, 0.2010, 14.6890, 0.9266)),
    ((0, 0, 2, 0, 2), (-7.8468, 0.5320, 36.0910, 2.4469)), ((2, 0, 0, 0, -1), (0.0216, 0.0000, -0.0988, 0.0000)),
    ((2, 0, 0, 0, 0), (-0.3384, 0.0000, 1.5433, 0.0000)), ((2, 0, 0, 0, 1), (0.0179, 0.0000, -0.0813, 0.0000)),
    ((0, -1, 2, 0, 2), (-0.0244, 0.0000, 0.1082, 0.0000)), ((0, 0, 0, 2, -1), (0.0470, 0.0000, -0.2004, 0.0000)),
    ((0, 0, 0, 2, 0), (-0.7341, 0.0000, 3.1240, 0.0000)), ((0, 0, 0, 2, 1), (-0.0526, 0.0000, 0.2235, 0.0000)),
    ((0, -1, 0, 2, 0), (-0.0508, 0.0000, 0.2073, 0.0000)), ((1, 0, 2, -2, 1), (0.0498, 0.0000, -0.1312, 0.0000)),
    ((1, 0, 2, -2, 2), (0.1006, 0.0000, -0.2640, 0.0000)), ((1, 1, 0, 0, 0), (0.0395, 0.0000, -0.0968, 0.0000)),
    ((-1, 0, 2, 0, 0), (0.0470, 0.0000, -0.1099, 0.0000)), ((-1, 0, 2, 0, 1), (0.1767, 0.0000, -0.4115, 0.0000)),
    ((-1, 0, 2, 0, 2), (0.4352, 0.0000, -1.0093, 0.0000)), ((1, 0, 0, 0, -1), (0.5339, 0.0000, -1.2224, 0.0000)),
    ((1, 0, 0, 0, 0), (-8.4046, 0.2500, 19.1647, 0.5701)), ((1, 0, 0, 0, 1), (0.5443, 0.0000, -1.2360, 0.0000)),
    ((0, 0, 0, 1, 0), (0.0470, 0.0000, -0.1000, 0.0000)), ((1, -1, 0, 0, 0), (-0.0555, 0.0000, 0.1169, 0.0000)),
    ((-1, 0, 0, 2, -1), (0.1175, 0.0000, -0.2332, 0.0000)), ((-1, 0, 0, 2, 0), (-1.8236, 0.0000, 3.6018, 0.0000)),
    ((-1, 0, 0, 2, 1), (0.1316, 0.0000, -0.2587, 0.0000)), ((1, 0, -2, 2, -1), (0.0179, 0.0000, -0.0344, 0.0000)),
    ((-1, -1, 0, 2, 0), (-0.0855, 0.0000, 0.1542, 0.0000)), ((0, 2, 2, -2, 2), (-0.0573, 0.0000, 0.0395, 0.0000)),
    ((0, 1, 2, -2, 1), (0.0329, 0.0000, -0.0173, 0.0000)), ((0, 1, 2, -2, 2), (-1.8847, 0.0000, 0.9726, 0.0000)),
    ((0, 0, 2, -2, 0), (0.2510, 0.0000, -0.0910, 0.0000)), ((0, 0, 2, -2, 1), (1.1703, 0.0000, -0.4135, 0.0000)),
    ((0, 0, 2, -2, 2), (-49.7174, 0.4330, 17.1056, 0.1490)), ((0, 2, 0, 0, 0), (-0.1936, 0.0000, 0.0666, 0.0000)),
    ((2, 0, 0, -2, -1), (0.0489, 0.0000, -0.0154, 0.0000)), ((2, 0, 0, -2, 0), (-0.5471, 0.0000, 0.1670, 0.0000)),
    ((2, 0, 0, -2, 1), (0.0367, 0.0000, -0.0108, 0.0000)), ((0, -1, 2, -2, 1), (-0.0451, 0.0000, 0.0082, 0.0000)),
    ((0, 1, 0, 0, -1), (0.0921, 0.0000, -0.0167, 0.0000)), ((0, -1, 2, -2, 2), (0.8281, 0.0000, -0.1425, 0.0000)),
    ((0, 1, 0, 0, 0), (-15.8887, 0.1530, 2.7332, 0.0263)), ((0, 1, 0, 0, 1), (-0.1382, 0.0000, 0.0225, 0.0000)),
    ((1, 0, 0, -1, 0), (0.0348, 0.0000, -0.0053, 0.0000)), ((2, 0, -2, 0, 0), (-0.1372, 0.0000, -0.0079, 0.0000)),
    ((-2, 0, 2, 0, 1), (0.4211, 0.0000, -0.0203, 0.0000)), ((-1, 1, 0, 1, 0), (-0.0404, 0.0000, 0.0008, 0.0000)),
    ((0, 0, 0, 0, 2), (7.8998, 0.0000, 0.1460, 0.0000)), ((0, 0, 0, 0, 1), (-1617.2681, 0.0000, -14.9471, 0.0000)),
]
assert len(TERMS) == 62


def fundamental_arguments(t):
    out = []
    for c in POLY:
        v = c[0] + t * (c[1] + t * (c[2] + t * (c[3] + t * c[4])))
        out.append((v % 1_296_000.0) * ARCSEC)
    return out


def zonal(jd_tt, select=None):
    a = fundamental_arguments((jd_tt - J2000) / 36_525.0)
    dut = dlod = 0.0
    for k, (n, c) in enumerate(TERMS):
        if select is not None and k not in select:
            continue
        arg = sum(n[i] * a[i] for i in range(5)) % (2 * math.pi)
        s, co = math.sin(arg), math.cos(arg)
        dut += c[0] * s + c[1] * co
        dlod += c[2] * co + c[3] * s
    return dut * 1e-4, dlod * 1e-5


# The IERS test case, reproduced by the system's unit tests.
dut, dlod = zonal(J2000 + 0.07995893223819302 * 36_525.0)
print("IERS test case: dut1", dut, "(expected 0.07983287678576557); dlod", dlod, "(expected 5.035331113978199e-05)")
assert abs(dut - 0.07983287678576557) < 1e-12 and abs(dlod - 5.035331113978199e-05) < 1e-12

RATE = [p[1] for p in POLY]  # arcsec per Julian century


def period_days(n):
    rate = sum(n[i] * RATE[i] for i in range(5))
    return abs(1_296_000.0 / rate * 36_525.0)


def group_of(p):
    if p < 10:
        return "shorter than 10 days"
    if p < 20:
        return "fortnightly (9–20 days)"
    if p < 40:
        return "monthly (20–40 days)"
    if p < 300:
        return "semi-annual and longer"
    if p < 400:
        return "annual"
    return "9.3 and 18.6 years"


GROUPS = ["shorter than 10 days", "fortnightly (9–20 days)", "monthly (20–40 days)",
          "semi-annual and longer", "annual", "9.3 and 18.6 years"]
rows = []
term_group = {}
for k, (n, c) in enumerate(TERMS):
    p = period_days(n)
    g = group_of(p)
    term_group[k] = g
    ut1_amp_ms = math.hypot(c[0], c[1]) * 0.1
    lod_amp_ms = math.hypot(c[2], c[3]) * 0.01
    rows.append([k + 1, " ".join(f"{x:+d}" for x in n), round(p, 3), round(math.log10(p), 4), g,
                 round(ut1_amp_ms, 4), round(lod_amp_ms, 5)])
write("05-tide-terms.csv", ["term", "multipliers_l_lp_F_D_Om", "period_days", "log10_period_days", "group",
                            "ut1_amplitude_ms", "lod_amplitude_ms"], rows)

# 6. A year of tides, 2026, every 6 hours, by group ------------------------------------
UNIX_2026 = 1_767_225_600  # 2026-01-01T00:00:00Z
TT_MINUS_UTC = 37 + 32.184  # s, valid through 2026 (no leap second announced)


def jd_tt(unix):
    return unix / 86_400.0 + 2_440_587.5 + TT_MINUS_UTC / 86_400.0


rows = []
selects = {g: {k for k, v in term_group.items() if v == g} for g in GROUPS}
for step in range(0, 365 * 4 + 1):
    t = UNIX_2026 + step * 6 * 3600
    day = step / 4
    jd = jd_tt(t)
    dut_all, dlod_all = zonal(jd)
    rows.append([round(day, 2), "all 62 terms", round(dlod_all * 1e3, 5), round(dut_all * 1e3, 4)])
    for g in ("fortnightly (9–20 days)", "monthly (20–40 days)", "shorter than 10 days"):
        dg, lg = zonal(jd, selects[g])
        rows.append([round(day, 2), g, round(lg * 1e3, 5), round(dg * 1e3, 4)])
write("05-tides-2026.csv", ["day_of_2026", "terms", "dlod_ms", "dut1_ms"], rows)

# ---------------------------------------------------------------------------------------
# 7. Day-length bands from merged nights against the nights' spacing
# ---------------------------------------------------------------------------------------
MEMBERS = {  # full width of one night's band, s (E8b medians)
    "two cameras (night 0.24 s)": 0.24,
    "four cameras (night 0.22 s)": 0.22,
    "a camera and the record (night 0.2 ms)": 0.0002,
}
rows = []
for name, w in MEMBERS.items():
    for i in range(0, 161):
        spacing = 10 ** (i / 160 * 3.3)  # 1 to ~2000 days
        width_ms = 2 * w / spacing * 1e3
        rows.append([name, round(spacing, 3), round(math.log10(spacing), 4), round(width_ms, 5),
                     round(math.log10(width_ms), 4), "narrower than 1 ms" if width_ms < 1 else "1 ms or wider"])
write("05-night-spacing.csv", ["members", "spacing_days", "log10_spacing_days", "lod_band_width_ms",
                               "log10_width_ms", "resolves_1ms"], rows)
print("cameras alone resolve 1 ms beyond", 2 * 0.22 / 1e-3, "days")

# ---------------------------------------------------------------------------------------
# 8. The tidal envelope against a record that runs fast (book's re-computation)
# ---------------------------------------------------------------------------------------
# E8's synthetic Earth: excess LOD 1 ms + the tides. Four months from 2026-01-01, 15 nights
# two days apart at 20:00-21:00 UTC. A record of half-width 0.1 ms whose drift adds `rate`
# ms per day to the measured excess. Envelope = mean of the tides over the span + [-1.5, 4.5].
rng = random.Random(20261030)
spans = []
for m in range(4):
    start = UNIX_2026 + 30 * m * 86_400 + 20 * 3600
    nights = [start + 2 * k * 86_400 + rng.uniform(0, 3600) for k in range(15)]
    for a, b in zip(nights, nights[1:]):
        mean = -(zonal(jd_tt(b))[0] - zonal(jd_tt(a))[0]) / ((b - a) / 86_400) * 1e3
        spans.append((m + 1, a, b, mean))
means = [s[3] for s in spans]
print("tides' mean over the two-day spans:", round(min(means), 3), "to", round(max(means), 3),
      "ms (E8 reports -0.79 to 0.66)")
rows = []
for i in range(0, 121):
    rate = i * 0.25
    for month, a, b, tm in spans:
        measured = 1.0 + tm + rate
        lo, hi = measured - 0.1, measured + 0.1
        env_lo, env_hi = tm - 1.5, tm + 4.5
        role = "corroborating" if hi >= env_lo and lo <= env_hi else "declined"
        truth = "holds the truth" if rate == 0 else "wrong"
        rows.append([rate, f"month {month}", round((a - UNIX_2026) / 86_400, 2), round(tm, 4),
                     round(measured - tm, 4), round(measured, 4), round(env_lo, 4), round(env_hi, 4), role, truth])
write("05-envelope.csv", ["rate_ms_per_day", "month", "start_day", "tides_mean_ms", "unexplained_ms",
                          "measured_ms", "envelope_low_ms", "envelope_high_ms", "envelope_role", "day_length"], rows)
first_declined = min(r[0] for r in rows if r[8] == "declined")
print("smallest rate declined:", first_declined, "ms/day")

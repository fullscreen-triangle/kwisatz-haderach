"""Chapter 17 figures: reading mains hum from sound and sliding it along a grid record.

Everything is synthetic and seeded. The grid is the AR(1) model of chapter 15 (300 s, 20 mHz).
The hum reader follows the published recipe of the programme's audio reader in outline:
heterodyne each harmonic to a ~20 Hz baseband, 4 s Hann frames at a 1 s hop, a zoom spectrum
on a 0.005 Hz grid, a parabola through the log power at the peak. The matching follows the
geocoder's stated tests (chi-square, per-frame count, level) and its delta-chi-square band.
This is an independent re-computation for the book, not the programme's code.
Standard library only; the matching takes a couple of minutes.
"""
import cmath
import csv
import math
import random
import statistics
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent / "data"


def write(name, header, rows):
    with open(DATA / name, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(rows)
    print(name, len(rows), "rows")


TAU, SIGMA = 300.0, 20.0


def ar1(n, seed, dt=1.0):
    rng = random.Random(seed)
    a = math.exp(-dt / TAU)
    s = SIGMA * math.sqrt(1 - a * a)
    x = rng.gauss(0, SIGMA)
    out = []
    for _ in range(n):
        out.append(x)
        x = a * x + s * rng.gauss(0, 1)
    return out


# 1. Harmonics move together ----------------------------------------------------------
grid = ar1(300, 1712)
other = ar1(300, 1799)
rng = random.Random(1701)
noise_at_harmonic = {1: 15.0, 2: 3.0, 3: 5.0, 4: 12.0}   # mHz, at the harmonic itself
read = {}
for k, s in noise_at_harmonic.items():
    read[k] = [grid[t] + rng.gauss(0, s) / k for t in range(300)]
unrelated = [other[t] + rng.gauss(0, 5.0) / 3 for t in range(300)]
steady = read[2]
rows = []
for t in range(300):
    for k in (1, 2, 3, 4):
        rows.append([t, f"harmonic {k} ({50 * k} Hz)", "grid hum", round(steady[t], 2), round(read[k][t], 2)])
    rows.append([t, "tone near 150 Hz", "unrelated tone", round(steady[t], 2), round(unrelated[t], 2)])
write("17-harmonics.csv", ["t_s", "track", "source", "steadier_mhz", "reading_mhz"], rows)


def slope(x, y):
    mx, my = statistics.fmean(x), statistics.fmean(y)
    return sum((a - mx) * (b - my) for a, b in zip(x, y)) / sum((a - mx) ** 2 for a in x)


print("steadier track sd %.1f mHz" % statistics.pstdev(steady))
for k in (1, 3, 4):
    rmsd = math.sqrt(statistics.fmean([(a - b) ** 2 for a, b in zip(read[k], steady)]))
    print("harmonic", k, "rms diff %.1f mHz slope %.2f" % (rmsd, slope(steady, read[k])))
print("unrelated slope %.2f" % slope(steady, unrelated))

# 2. One frame's zoom spectrum and the parabola -----------------------------------------
FS, N = 20.0, 80
HANN = [math.sin(math.pi * (n + 0.5) / N) ** 2 for n in range(N)]
GRID = [round(-0.6 + 0.005 * i, 3) for i in range(241)]
KERN = [[HANN[n] * cmath.exp(-2j * math.pi * g * n / FS) for n in range(N)] for g in GRID]


def frame(d, snr_db, rng):
    sig = 1.0
    nz = sig / math.sqrt(10 ** (snr_db / 10))
    ph = rng.uniform(0, 2 * math.pi)
    return [sig * cmath.exp(1j * (2 * math.pi * d * n / FS + ph)) +
            complex(rng.gauss(0, nz / math.sqrt(2)), rng.gauss(0, nz / math.sqrt(2))) for n in range(N)]


def spectrum(x):
    return [abs(sum(k[n] * x[n] for n in range(N))) ** 2 for k in KERN]


def peak(P):
    i = max(range(1, len(P) - 1), key=lambda j: P[j])
    lm, l0, lp = (math.log(P[i - 1]), math.log(P[i]), math.log(P[i + 1]))
    den = lm - 2 * l0 + lp
    off = 0.5 * (lm - lp) / den if den else 0.0
    est = GRID[i] + off * 0.005
    far = [P[j] for j in range(len(P)) if abs(GRID[j] - GRID[i]) > 0.5]
    snr = 10 * math.log10(P[i] / statistics.median(far)) if far else 99.0
    iso = 10 * math.log10(P[i] / max(far)) if far else 99.0
    return i, est, snr, iso


rng = random.Random(1702)
rows = []
true_d = 0.0374  # Hz at the second harmonic: a 50 Hz grid 18.7 mHz high
for snr_db in (-5, 5, 15):
    x = frame(true_d, snr_db, rng)
    P = spectrum(x)
    i, est, snr, iso = peak(P)
    med = statistics.median(P)
    for j, g in enumerate(GRID):
        role = "peak and neighbours" if abs(j - i) <= 1 else "zoom grid"
        rows.append([f"{snr_db:+d} dB per sample", g, round(10 * math.log10(P[j] / med), 2), role,
                     round(true_d * 1000, 1), round(est * 1000, 2)])
    print("snr", snr_db, "estimate %.2f mHz (true %.1f), peak over far median %.1f dB, isolation %.1f dB"
          % (est * 1000, true_d * 1000, snr, iso))
write("17-zoom.csv", ["frame", "offset_hz", "power_db", "role", "true_mhz", "estimate_mhz"], rows)

# 3. How precise one frame is, against signal-to-noise -----------------------------------
rng = random.Random(1703)
rows = []
for snr_db in range(-25, 31):
    for trial in range(50):
        d = rng.uniform(-0.2, 0.2)
        P = spectrum(frame(d, snr_db, rng))
        i, est, snr, iso = peak(P)
        ok = snr >= 10 and iso >= 6
        err = (est - d) * 1000
        rows.append([snr_db, trial, round(err, 3), round(min(abs(err), 400), 3), "read" if ok else "not read",
                     round(snr, 2)])
write("17-precision.csv", ["snr_db", "trial", "error_mhz", "abs_error_mhz", "frame", "peak_over_median_db"], rows)
for s in (-20, -15, -10, -5, 0, 5, 10, 15, 20, 25, 30):
    errs = [r[2] for r in rows if r[0] == s and r[4] == "read"]
    nread = len(errs)
    print("snr", s, "read", nread, "/50", "rms err %.2f mHz" % (math.sqrt(statistics.fmean([e * e for e in errs])) if errs else float("nan")))

# 4. Sliding a track along the record -------------------------------------------------
H_REF, A, C, Q, KAPPA_F0, E = 1.0, 3.0, 3.0, 0.9, 5.0, 3.0   # mHz; f0*kappa = 50 Hz * 100 ppm
HW = [math.sin(math.pi * (i + 0.5) / 8) ** 2 for i in range(8)]
HWS = sum(HW)
SEARCH = 3600.0


def make_case(L, seed):
    rec = ar1(int(2 * (2 * SEARCH + L + 40)), seed, dt=0.5)          # 0.5 s samples
    ref = [sum(HW[j] * rec[i + j] for j in range(8)) / HWS for i in range(len(rec) - 8)]
    s0 = int(2 * (SEARCH + 10))                                        # true start index
    r = random.Random(seed + 7)
    n = int(L) - 3
    track = [ref[s0 + 2 * i] + r.gauss(0, 3.0) for i in range(n)]
    return ref, s0, track


def match(ref, s0, track, L, step):
    n = len(track)
    m = L / 4.0
    d4 = statistics.fmean([(track[i + 4] - track[i]) ** 2 for i in range(n - 4)])
    d8 = statistics.fmean([(track[i + 8] - track[i]) ** 2 for i in range(n - 8)]) if n > 8 else d4
    sig = math.sqrt(max(d4 - d8 / 2, 0.25 * 3.0 ** 2))
    rms_lim = sig * math.sqrt(1 + A * math.sqrt(2 / m)) + H_REF
    frame_lim = C * sig + H_REF
    lvl_lim = KAPPA_F0 + 1.25 * A * sig / math.sqrt(m) + H_REF
    out = []
    span = int(2 * SEARCH)
    for j in range(-span, span + 1, step):
        base = s0 + j
        res = [track[i] - ref[base + 2 * i] for i in range(n)]
        b = statistics.median(res)
        dev = [v - b for v in res]
        ms = sum(v * v for v in dev) / n
        cnt = sum(1 for v in dev if abs(v) <= frame_lim)
        fits = math.sqrt(ms) <= rms_lim and cnt >= Q * n and abs(b) <= lvl_lim
        out.append((j / 2.0, ms, fits, b))
    fit_ms = [o[1] for o in out if o[2]]
    band = []
    if fit_ms:
        best = min(fit_ms)
        lim = best + (E * sig) ** 2 / m
        band = [o[0] for o in out if o[2] and o[1] <= lim]
    runs = 0
    prev = None
    for lag in band:
        if prev is None or lag - prev > step / 2.0 + 1e-9:
            runs += 1
        prev = lag
    return out, band, runs, sig


rows = []
for L in (42, 120, 300):
    for seed in (1, 2, 3):
        ref, s0, track = make_case(L, 1740 + seed)
        out, band, runs, sig = match(ref, s0, track, L, 1)
        bset = set(band)
        for lag, ms, fits, b in out:
            if abs(lag) > 120 and int(lag * 2) % 8:
                continue                                    # 4 s spacing far from the truth
            rows.append([lag, f"{L} s clip", f"seed {seed}", round(math.sqrt(ms), 3), round(b, 2),
                         "fits" if fits else "does not fit", "in band" if lag in bset else "outside"])
        print("L", L, "seed", seed, "sigma %.2f" % sig, "band", (min(band), max(band)) if band else None,
              "runs", runs, "fitting lags", sum(1 for o in out if o[2]))
write("17-match.csv", ["lag_s", "clip", "seed", "rms_mhz", "level_mhz", "fit", "band"], rows)

rows = []
for L in (30, 42, 60, 90, 120, 180, 300, 600):
    for seed in range(1, 7):
        ref, s0, track = make_case(L, 1760 + 10 * L + seed)
        out, band, runs, sig = match(ref, s0, track, L, 2)
        if band:
            lo, hi = min(band) - 0.5 - 0.1, max(band) + 0.5 + 0.1
            rows.append([L, f"seed {seed}", f"{L} s", round(lo, 1), round(hi, 1), round(hi - lo, 1), runs,
                         "contains the truth" if lo <= 0 <= hi else "misses the truth",
                         sum(1 for o in out if o[2])])
        else:
            rows.append([L, f"seed {seed}", f"{L} s", "", "", "", 0, "no fitting lag", 0])
        print(rows[-1])
write("17-bands.csv", ["clip_s", "seed", "clip", "band_low_s", "band_high_s", "band_width_s", "runs",
                       "truth", "fitting_lags"], rows)

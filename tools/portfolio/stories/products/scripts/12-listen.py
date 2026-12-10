"""Chapter 12 figures: machtig's tempo search and tsuchi's hum test, on the book's synthetic input.

1. Tempo (heihachi micro-kernel/daemon/src/machtig/analysis.rs, `grid`). machtig reads tempo
   from an onset envelope at 44100/512 frames a second: coarsely, by autocorrelation combed
   over four beat multiples for every tempo from 60 to 200 BPM in steps of 0.05, folded into
   100-200 BPM; finely, by the summed magnitude of the envelope's Fourier components at the
   beat, its eighths and its sixteenths, scanned within +-1 % at 0.01 BPM and refined by golden
   section. The book applies the same two steps to a synthetic onset envelope it builds: one
   minute of a two-step drum pattern at 174 BPM (kick on 1 and the and of 3, snare on 2 and 4,
   hats on every eighth), each onset a short decaying spike, plus uniform noise. Nothing here
   is a measurement of a recording.
2. Hum (tsuchi/src/hum.rs and systems.rs). Tracks are frame-by-frame frequency estimates of
   each mains harmonic, referred to the fundamental (divided by k), one frame a second. Two
   harmonics whose tracks differ by more than 10 mHz RMS are tested further: when the steadier
   varies less than 5 mHz (standard deviation) agreement is untested; otherwise, if the noisier
   regressed on the steadier has a slope below 0.5 the hum is incoherent ("move
   independently"). A track of 30 s or more that spans less than 1 mHz is incoherent too. The
   book draws synthetic tracks for three cases (one grid with estimation noise that grows for
   weaker harmonics; four tones wandering independently; a tone held constant) and applies the
   thresholds. The random walk standing in for a grid's wander is the book's, not tsuchi's.

Standard library only; writes stories/products/data/12-{tempo,tempo-fine,hum}.csv.
"""
import cmath
import csv
import math
import random
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent / "data"


def write(name, rows):
    with open(DATA / name, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    print(f"{name}: {len(rows)} rows")


# ------------------------------------------------------------------ tempo
FPS = 44100 / 512
BPM_TRUE = 174.0


def envelope(seconds=60.0, seed=11):
    rnd = random.Random(seed)
    n = int(seconds * FPS)
    env = [rnd.random() * 0.12 for _ in range(n)]
    beat = 60.0 / BPM_TRUE
    hits = []
    b = 0
    while b * beat < seconds:
        pos = b % 4
        if pos in (0,):
            hits.append((b * beat, 1.0))          # kick on 1
        if pos == 2:
            hits.append(((b + 0.5) * beat, 0.9))  # kick on the and of 3
        if pos in (1, 3):
            hits.append((b * beat, 0.85))         # snare on 2 and 4
        hits.append((b * beat, 0.25))             # hats on the eighths
        hits.append(((b + 0.5) * beat, 0.2))
        b += 1
    for t, a in hits:
        x = t * FPS
        i = int(x)
        fr = x - i
        for d in range(4):
            v = a * math.exp(-d / 1.2)
            if i + d < n:
                env[i + d] += v * (1 - fr)
            if i + d + 1 < n:
                env[i + d + 1] += v * fr
    return env


def acf_at(acf, lag):
    i = math.floor(lag)
    if i + 1 >= len(acf):
        return 0.0
    f = lag - i
    return acf[i] * (1 - f) + acf[i + 1] * f


def component(env, f):
    step = cmath.exp(-2j * math.pi * f / FPS)
    z = 1 + 0j
    acc = 0j
    for v in env:
        acc += z * v
        z *= step
    return acc


def tempo_rows(env):
    max_lag = int(FPS * 60 / 50) * 4 + 2
    m = len(env)
    acf = [sum(env[k] * env[k + l] for k in range(m - l)) for l in range(min(max_lag, m))]
    coarse_rows = []
    best = (0.0, 120.0)
    k = 0
    while True:
        bpm = 60.0 + 0.05 * k
        if bpm >= 200.0:
            break
        lag = FPS * 60 / bpm
        s = sum(acf_at(acf, lag * h) for h in range(1, 5))
        coarse_rows.append((bpm, s))
        if s > best[0]:
            best = (s, bpm)
        k += 1
    raw = best[1]
    coarse = raw
    while coarse < 100:
        coarse *= 2
    while coarse >= 200:
        coarse /= 2
    top = max(s for _, s in coarse_rows)
    rows = []
    for bpm, s in coarse_rows:
        folded = bpm
        while folded < 100:
            folded *= 2
        while folded >= 200:
            folded /= 2
        rows.append({"bpm": round(bpm, 2), "comb_score": round(s / top, 5),
                     "folds_to": round(folded, 2),
                     "range": "100-200 BPM (kept)" if 100 <= bpm < 200 else "below 100 BPM (folded up)",
                     "peak": "the comb's maximum" if abs(bpm - raw) < 1e-9 else "other tempi"})
    print(f"coarse: comb maximum at {raw:.2f} BPM, folded to {coarse:.2f}")

    def strengths(bpm):
        return [abs(component(env, h * bpm / 60)) for h in (1.0, 2.0, 4.0)]

    fine = []
    b = coarse - coarse * 0.01
    while b <= coarse + coarse * 0.01 + 1e-9:
        fine.append((b, strengths(b)))
        b += 0.01
    best_b = max(fine, key=lambda r: sum(r[1]))[0]
    lo, hi = best_b - 0.01, best_b + 0.01
    g = 0.61803398875
    x1, x2 = hi - g * (hi - lo), lo + g * (hi - lo)
    f1, f2 = sum(strengths(x1)), sum(strengths(x2))
    while hi - lo > 1e-4:
        if f1 > f2:
            hi, x2, f2 = x2, x1, f1
            x1 = hi - g * (hi - lo)
            f1 = sum(strengths(x1))
        else:
            lo, x1, f1 = x1, x2, f2
            x2 = lo + g * (hi - lo)
            f2 = sum(strengths(x2))
    tempo = 0.5 * (lo + hi)
    print(f"fine: {tempo:.4f} BPM (true {BPM_TRUE})")
    tops = [max(r[1][i] for r in fine) for i in range(3)]
    tsum = max(sum(r[1]) for r in fine)
    frows = []
    for bpm, s in fine:
        for name, v in (("beat (174 BPM component)", s[0] / tops[0]),
                        ("eighths (x2)", s[1] / tops[1]),
                        ("sixteenths (x4)", s[2] / tops[2]),
                        ("sum, as machtig scores it", sum(s) / tsum)):
            frows.append({"bpm": round(bpm, 2), "offset_bpm": round(bpm - BPM_TRUE, 2),
                          "component": name, "strength": round(v, 5)})
    return rows, frows, raw, coarse, tempo


# ------------------------------------------------------------------ hum
MAX_RMS = 0.010
MIN_SLOPE = 0.5
MIN_MOTION = 0.005
MIN_WANDER = 0.001


def walk(rnd, n, step, keep):
    v, out = 0.0, []
    for _ in range(n):
        v = v * keep + rnd.gauss(0, step)
        out.append(v)
    return out


def stats(a, b):
    n = len(a)
    ma, mb = sum(a) / n, sum(b) / n
    saa = sum((x - ma) ** 2 for x in a)
    sbb = sum((y - mb) ** 2 for y in b)
    sab = sum((x - ma) * (y - mb) for x, y in zip(a, b))
    r = sab / math.sqrt(saa * sbb) if saa > 0 and sbb > 0 else float("nan")
    sa, sb = math.sqrt(saa / n), math.sqrt(sbb / n)
    slope = r * sb / sa if sa <= sb else r * sa / sb
    rms = math.sqrt(sum((x - y) ** 2 for x, y in zip(a, b)) / n)
    return rms, slope, min(sa, sb)


def hum_rows(trials=150, frames=60, seed=5):
    rnd = random.Random(seed)
    rows = []
    for case in ("one grid", "independent tones", "held constant"):
        for trial in range(trials):
            noise = [rnd.uniform(0.0003, 0.002)]  # the strongest harmonic, Hz
            for _ in range(3):
                noise.append(noise[0] * rnd.uniform(1.0, 12.0))
            if case == "one grid":
                w = walk(rnd, frames, rnd.uniform(0.002, 0.006), 0.97)
                tracks = [[50 + v + rnd.gauss(0, s) for v in w] for s in noise]
            elif case == "independent tones":
                tracks = []
                for s in noise:
                    w = walk(rnd, frames, rnd.uniform(0.002, 0.006), 0.97)
                    tracks.append([50 + v + rnd.gauss(0, s) for v in w])
            else:
                tracks = [[50 + rnd.gauss(0, s * 0.05) for _ in range(frames)] for s in noise]
            best = tracks[0]
            span = max(best) - min(best)
            track_reading = "present"
            pair_rows = []
            for h in range(1, 4):
                rms, slope, motion = stats(best, tracks[h])
                if rms <= MAX_RMS:
                    outcome = "agrees (RMS within 10 mHz)"
                elif motion < MIN_MOTION:
                    outcome = "untested (steadier varies < 5 mHz)"
                elif not slope >= MIN_SLOPE:
                    outcome = "moves independently"
                    track_reading = "incoherent"
                else:
                    outcome = "moves with it (noise in the weaker)"
                pair_rows.append((h, rms, slope, motion, outcome))
            wander = "wanders" if span >= MIN_WANDER else "held still (< 1 mHz over 60 s)"
            if span < MIN_WANDER:
                track_reading = "incoherent"
            for h, rms, slope, motion, outcome in pair_rows:
                rows.append({
                    "case": case, "trial": trial, "pair": f"harmonic 1 vs {h + 1}",
                    "rms_mhz": round(rms * 1000, 3),
                    "slope": round(max(min(slope, 2.5), -1.5), 4) if slope == slope else 0.0,
                    "steadier_sd_mhz": round(motion * 1000, 3),
                    "weaker_noise_mhz": round(noise[h] * 1000, 3),
                    "outcome": outcome,
                    "wander": wander,
                    "reading": track_reading,
                })
    for case in ("one grid", "independent tones", "held constant"):
        rs = [r for r in rows if r["case"] == case and r["pair"] == "harmonic 1 vs 2"]
        inc = sum(r["reading"] == "incoherent" for r in rs)
        print(f"hum, {case}: {inc} of {len(rs)} trials incoherent")
    return rows


if __name__ == "__main__":
    env = envelope()
    rows, frows, raw, coarse, tempo = tempo_rows(env)
    write("12-tempo.csv", rows)
    write("12-tempo-fine.csv", frows)
    write("12-hum.csv", hum_rows())

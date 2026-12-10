"""Chapter 12 figures: the pad and sangoma's operators, recomputed from sangoma-dsp.

Everything here is ported from heihachi's `micro-kernel/sangoma-dsp/src` (the crate the pad's
AudioWorklet and the kernel's renders share):

1. `pad.rs`, `params_of`: where each of the ten pad programs puts X and Y, in the operator's
   own units, and how much of the operator's catalogued range (`catalogue.rs`) the sweep
   covers, measured in the parameter's own scale (log for frequencies and rates).
2. `ops.rs`, `Svf`: the trapezoidal state-variable filter (after Simper). Its response is the
   bilinear transform of the analogue prototype with the pre-warped coefficient
   g = tan(pi fc / fs); the book evaluates that closed form and checks it against a
   sample-by-sample port of `Svf::run` (impulse response, then a direct DFT).
3. `ops.rs`, `Reverb` and `Delay`: a sample-by-sample port of the Schroeder-Moorer room (eight
   damped combs and four allpasses a side) and of the ping-pong delay, driven by an impulse.
   The tails are reported as energy in 10 ms windows.
4. `catalogue.rs`, `OPERATORS`: every parameter of every operator, as a table.

Standard library only; writes stories/products/data/12-{pad,filter,tails,catalogue}.csv.
"""
import cmath
import csv
import math
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent / "data"


def write(name, rows):
    with open(DATA / name, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    print(f"{name}: {len(rows)} rows")


def js_round(x):
    return math.floor(x + 0.5)


# ---------------------------------------------------------------- catalogue (catalogue.rs)
# name, unit, min, max, default, resolution, scale
CATALOGUE = [
    ("filter", "audio", "audio", True, "state-variable filter, 12 dB/octave", [
        ("cutoff", "Hz", 20.0, 20000.0, 1000.0, 1.0, "log"),
        ("q", "", 0.5, 16.0, 0.707, 0.01, "log")]),
    ("delay", "audio", "audio", True, "ping-pong delay synced to the song's tempo", [
        ("beats", "beats", 0.0625, 4.0, 0.75, 0.001, "step"),
        ("feedback", "", 0.0, 0.95, 0.35, 0.01, "linear"),
        ("mix", "", 0.0, 1.0, 1.0, 0.01, "linear")]),
    ("reverb", "audio", "audio", True, "Schroeder-Moorer room", [
        ("size", "", 0.7, 0.98, 0.84, 0.001, "linear"),
        ("mix", "", 0.0, 1.0, 0.3, 0.01, "linear")]),
    ("flanger", "audio", "audio", True, "swept short delay with feedback", [
        ("rate", "Hz", 0.05, 6.0, 0.5, 0.01, "log"),
        ("depth", "", 0.0, 1.0, 0.5, 0.01, "linear")]),
    ("repeat", "audio", "audio", True, "beat repeat on the song's grid", [
        ("beats", "beats", 0.0625, 2.0, 0.25, 0.001, "step"),
        ("gate", "", 0.15, 1.0, 1.0, 0.01, "linear")]),
    ("slice", "audio", "audio", True, "tempo-synced gate", [
        ("beats", "beats", 0.0625, 1.0, 0.25, 0.001, "step"),
        ("depth", "", 0.0, 1.0, 1.0, 0.01, "linear")]),
    ("crush", "audio", "audio", True, "sample-rate and bit-depth reduction", [
        ("hold", "frames", 1.0, 64.0, 1.0, 0.01, "log"),
        ("bits", "bits", 2.0, 16.0, 16.0, 0.01, "linear")]),
    ("ring", "audio", "audio", True, "ring modulation by a sine", [
        ("frequency", "Hz", 30.0, 3000.0, 300.0, 0.1, "log"),
        ("mix", "", 0.0, 1.0, 1.0, 0.01, "linear")]),
    ("drive", "audio", "audio", False, "soft saturation", [
        ("amount", "", 0.0, 1.0, 0.3, 0.01, "linear")]),
    ("width", "audio", "audio", False, "mid/side width", [
        ("amount", "", 0.0, 2.0, 1.0, 0.01, "linear")]),
    ("pitch", "audio", "audio", False, "pitch shift without changing length", [
        ("semitones", "st", -24.0, 24.0, 0.0, 0.01, "linear")]),
    ("formant", "audio", "audio", False, "vowel filter bank", [
        ("mix", "", 0.0, 1.0, 1.0, 0.01, "linear")]),
    ("follow", "audio", "control", False, "reads pitch and level from audio", []),
    ("species", "control", "audio", False, "plays a declared species from pitch and level", []),
]
ON = ("on", "", 0.0, 1.0, 1.0, 0.01, "linear")
PAD_OPS = {"filter", "delay", "reverb", "flanger", "repeat", "slice", "crush", "ring"}


def param(op, name):
    for o in CATALOGUE:
        if o[0] == op:
            for p in o[5] + ([ON] if o[5] else []):
                if p[0] == name:
                    return p
    raise KeyError((op, name))


def catalogue_rows():
    rows = []
    for name, reads, writes, renders, about, params in CATALOGUE:
        for p in params + ([ON] if params else []):
            pname, unit, lo, hi, default, res, scale = p
            rows.append({
                "operator": name,
                "parameter": f"{name}.{pname}",
                "unit": unit if unit else "(no unit)",
                "min": lo, "max": hi, "default": default, "resolution": res,
                "scale": scale,
                "renders": "renders" if renders else "checked, not yet rendered",
                "pad": "on the pad" if name in PAD_OPS else "not on the pad",
                "signal": f"{reads} to {writes}",
                "log10_steps": round(math.log10((hi - lo) / res + 1), 3),
            })
    return rows


# ---------------------------------------------------------------- the pad (pad.rs)
PROGRAMS = [  # id, name, operator, mode, X param, Y param, X label, Y label
    ("lpf", "Low-pass", "filter", "low", "cutoff", "q", "cutoff", "resonance"),
    ("hpf", "High-pass", "filter", "high", "cutoff", "q", "cutoff", "resonance"),
    ("bpf", "Band-pass", "filter", "band", "cutoff", "q", "centre", "narrow"),
    ("delay", "Delay", "delay", None, "beats", "feedback", "time", "feedback"),
    ("reverb", "Reverb", "reverb", None, "size", "mix", "size", "wet"),
    ("flanger", "Flanger", "flanger", None, "rate", "depth", "rate", "depth"),
    ("repeat", "Repeat", "repeat", None, "beats", "gate", "length", "gate"),
    ("slicer", "Slicer", "slice", None, "beats", "depth", "rate", "depth"),
    ("crush", "Crush", "crush", None, "hold", "bits", "rate down", "bits down"),
    ("ring", "Ring mod", "ring", None, "frequency", "mix", "frequency", "wet"),
]


def params_of(p, x, y, beat):
    def exp(lo, hi, t):
        return lo * (hi / lo) ** t

    def pick(lst, t):
        n = len(lst)
        i = min(max(math.floor(t * n), 0), n - 1)
        return lst[int(i)]

    if p == 0:
        return exp(40, 18000, x), exp(0.5, 14, y), 0
    if p == 1:
        return exp(20, 10000, x), exp(0.5, 14, y), 0
    if p == 2:
        return exp(80, 8000, x), exp(0.7, 16, y), 0
    if p == 3:
        n = pick([0.25, 0.5, 0.75, 1.0, 1.5, 2.0], x)
        return n, 0.92 * y, n * beat
    if p == 4:
        return 0.7 + 0.28 * x, y, 0
    if p == 5:
        return exp(0.05, 6.0, x), y, 0
    if p == 6:
        n = pick([2.0, 1.0, 0.5, 0.25, 0.125, 0.0625], x)
        return n, 1.0 - 0.85 * y, n * beat
    if p == 7:
        n = pick([1.0, 0.5, 0.25, 0.125, 0.0625], x)
        return n, y, n * beat
    if p == 8:
        return exp(1.0, 64.0, x), 16.0 - 14.0 * y, 0
    if p == 9:
        return exp(30.0, 3000.0, x), y, 0
    return 0, 0, 0


def fraction(op, pname, v):
    _, _, lo, hi, _, _, scale = param(op, pname)
    if scale == "log":
        return math.log(v / lo) / math.log(hi / lo)
    return (v - lo) / (hi - lo)


def pad_rows():
    beat = 44100 * 60 / 174
    rows = []
    for i, (pid, name, op, mode, xp, yp, xl, yl) in enumerate(PROGRAMS):
        for k in range(51):
            t = k / 50
            for axis, pname, label, (x, y) in (("X", xp, xl, (t, 0.5)), ("Y", yp, yl, (0.5, t))):
                a, b, _ = params_of(i, x, y, beat)
                v = a if axis == "X" else b
                unit = param(op, pname)[1]
                rows.append({
                    "program": name,
                    "axis": axis,
                    "drives": f"{axis}: {label} = {op}.{pname}",
                    "position": round(t, 3),
                    "value": round(v, 6),
                    "unit": unit if unit else "(no unit)",
                    "range_fraction": round(fraction(op, pname, v), 5),
                    "kind": "send" if pid in ("delay", "reverb") else "insert",
                })
    return rows


# ---------------------------------------------------------------- the filter (ops.rs, Svf)
SR = 48000.0


def svf_coefficient(cutoff, sr):
    return math.tan(math.pi * min(cutoff, sr * 0.45) / sr)


class Svf:
    def __init__(self):
        self.f1 = 0.0
        self.f2 = 0.0

    def run(self, mode, g, k, v0):
        a1 = 1.0 / (1.0 + g * (g + k))
        a2 = g * a1
        a3 = g * a2
        v3 = v0 - self.f2
        v1 = a1 * self.f1 + a2 * v3
        v2 = self.f2 + a2 * self.f1 + a3 * v3
        self.f1 = 2.0 * v1 - self.f1
        self.f2 = 2.0 * v2 - self.f2
        if mode == "low":
            return v2
        if mode == "high":
            return v0 - k * v1 - v2
        return v1 * k


def svf_response(mode, g, k, f, sr):
    """Closed form: the analogue prototype under s = (1/g)(z-1)/(z+1)."""
    z = cmath.exp(1j * 2 * math.pi * f / sr)
    s = (z - 1) / (z + 1) / g
    den = s * s + k * s + 1
    num = {"low": 1, "high": s * s, "band": k * s}[mode]
    return num / den


def check_closed_form():
    worst = 0.0
    for mode, fc, q in (("low", 848.5, 2.646), ("high", 447.2, 0.5), ("band", 3185.0, 16.0)):
        g, k = svf_coefficient(fc, SR), 1 / q
        s = Svf()
        h = [s.run(mode, g, k, 1.0 if n == 0 else 0.0) for n in range(48000)]
        for f in (50.0, 300.0, fc, 2000.0, 9000.0):
            w = -2j * math.pi * f / SR
            dft = sum(v * cmath.exp(w * n) for n, v in enumerate(h))
            worst = max(worst, abs(dft - svf_response(mode, g, k, f, SR)))
    print(f"closed form against the sample-by-sample port: worst |difference| {worst:.2e}")


def filter_rows():
    rows = []
    for pi, mode in ((0, "low"), (1, "high"), (2, "band")):
        for x in (0.2, 0.5, 0.8):
            for y in (0.0, 0.25, 0.5, 1.0):
                fc, q, _ = params_of(pi, x, y, 0)
                g, k = svf_coefficient(fc, SR), 1 / q
                for j in range(121):
                    lf = math.log10(20) + j * (math.log10(20000) - math.log10(20)) / 120
                    f = 10 ** lf
                    h = svf_response(mode, g, k, f, SR)
                    rows.append({
                        "mode": {"low": "low-pass", "high": "high-pass", "band": "band-pass"}[mode],
                        "pad_x": f"x = {x}",
                        "cutoff_hz": round(fc, 1),
                        "q": f"q = {q:.2f}",
                        "log10_hz": round(lf, 4),
                        "hz": round(f, 1),
                        "gain_db": round(max(20 * math.log10(max(abs(h), 1e-12)), -60.0), 3),
                    })
    return rows


# ---------------------------------------------------------------- tails (ops.rs, Reverb, Delay)
class Comb:
    def __init__(self, n):
        self.buf = [0.0] * max(n, 1)
        self.i = 0
        self.store = 0.0


class Allpass:
    def __init__(self, n):
        self.buf = [0.0] * max(n, 1)
        self.i = 0


COMBS = [1116, 1188, 1277, 1356, 1422, 1491, 1557, 1617]
ALLPASSES = [556, 441, 341, 225]


def reverb_tail(sr, size, seconds, window):
    s = sr / 44100.0
    sides = []
    for spread in (0, 23):
        combs = [Comb(js_round((c + spread) * s)) for c in COMBS]
        aps = [Allpass(js_round((a + spread) * s)) for a in ALLPASSES]
        sides.append((combs, aps))
    n = int(sr * seconds)
    out = []
    acc = 0.0
    for t in range(n):
        inp = (2.0 if t == 0 else 0.0) * 0.015  # an impulse in both channels, touch held
        e = 0.0
        for combs, aps in sides:
            v = 0.0
            for c in combs:
                y = c.buf[c.i]
                c.store = y * 0.7 + c.store * 0.3
                c.buf[c.i] = inp + c.store * size
                c.i += 1
                if c.i == len(c.buf):
                    c.i = 0
                v += y
            for a in aps:
                b = a.buf[a.i]
                a.buf[a.i] = v + b * 0.5
                a.i += 1
                if a.i == len(a.buf):
                    a.i = 0
                v = b - v
            v *= 3.0  # wet = 1
            e += v * v
        acc += e
        if (t + 1) % window == 0:
            out.append(acc)
            acc = 0.0
    return out


def delay_tail(sr, bpm, note, feedback, seconds, window):
    n_line = int(sr * 4)
    line = [[0.0] * n_line, [0.0] * n_line]
    lp = [0.0, 0.0]
    w = 0
    frames = note * sr * 60 / bpm
    out = []
    acc = [0.0, 0.0]
    for t in range(int(sr * seconds)):
        x = (1.0 if t == 0 else 0.0, 0.0)  # an impulse in the left channel only
        r = w - frames
        while r < 0:
            r += n_line
        r0 = math.floor(r)
        fr = r - r0
        r0 = int(r0) % n_line
        r1 = (r0 + 1) % n_line
        yl = line[0][r0] * (1 - fr) + line[0][r1] * fr
        yr = line[1][r0] * (1 - fr) + line[1][r1] * fr
        lp[0] += (yl - lp[0]) * 0.35
        lp[1] += (yr - lp[1]) * 0.35
        line[0][w] = x[0] + lp[1] * feedback
        line[1][w] = x[1] + lp[0] * feedback
        w += 1
        if w >= n_line:
            w = 0
        acc[0] += (yl * 0.8) ** 2
        acc[1] += (yr * 0.8) ** 2
        if (t + 1) % window == 0:
            out.append(tuple(acc))
            acc = [0.0, 0.0]
    return out


def db(e, ref):
    return round(max(10 * math.log10(max(e, 1e-30) / ref), -90.0), 2)


def tails_rows():
    rows = []
    sr = 44100
    win = sr // 100  # 10 ms
    fits = []
    for size in (0.70, 0.77, 0.84, 0.91, 0.98):
        env = reverb_tail(sr, size, 3.0, win)
        ref = max(env)
        levels = [db(e, ref) for e in env]
        # straight-line fit of the decay in dB from 50 ms to the end (or to -60 dB)
        pts = [(i * 0.01, L) for i, L in enumerate(levels) if i >= 5 and L > -60]
        n = len(pts)
        mx = sum(p[0] for p in pts) / n
        my = sum(p[1] for p in pts) / n
        slope = sum((p[0] - mx) * (p[1] - my) for p in pts) / sum((p[0] - mx) ** 2 for p in pts)
        t60_fit = -60 / slope
        loop = sum(c / sr for c in COMBS) / len(COMBS)
        t60_theory = -3 * loop / math.log10(size)
        fits.append((size, t60_theory, t60_fit))
        for i, L in enumerate(levels):
            rows.append({"operator": "reverb", "setting": f"size {size:.2f}", "channel": "both",
                         "t_s": round((i + 0.5) * 0.01, 3), "level_db": L,
                         "t60_comb_theory_s": round(t60_theory, 2)})
    for size, th, fit in fits:
        print(f"reverb size {size}: T60 from the comb loop gain {th:.2f} s, fitted to the tail {fit:.2f} s")
    # the delay: a dotted eighth at 174 BPM, three feedbacks the pad can reach
    for fb in (0.35, 0.6, 0.92):
        env = delay_tail(sr, 174, 0.75, fb, 6.0, win)
        ref = max(max(e) for e in env)
        for i, (el, er) in enumerate(env):
            for ch, e in (("left", el), ("right", er)):
                rows.append({"operator": "delay", "setting": f"feedback {fb:.2f}", "channel": ch,
                             "t_s": round((i + 0.5) * 0.01, 3), "level_db": db(e, ref),
                             "t60_comb_theory_s": 0})
    return rows


if __name__ == "__main__":
    check_closed_form()
    write("12-catalogue.csv", catalogue_rows())
    write("12-pad.csv", pad_rows())
    write("12-filter.csv", filter_rows())
    write("12-tails.csv", tails_rows())

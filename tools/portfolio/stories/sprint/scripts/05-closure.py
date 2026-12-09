"""Chapter 05 figures: the Puchheim lap as sighthound's later work re-read it.

Reads, from a checkout of github.com/fullscreen-triangle/sighthound:
  validation/results/complete_circular_validation.json
      original fixes of both watches, their S-entropy coordinates (S_k, S_t, S_e) and the
      positions re-derived from those coordinates (the "circular closure" test)
  cynegeticus/public/comprehensive_gps_multiprecision_20251013_053445.geojson
      the eight-level timing "precision cascade" applied to the same 141 fixes

Writes to ../data:
  05-closure.csv    one row per fix: local metres, S-coordinates, speed as the file has it,
                    and the distance between the fix and its re-derived position
  05-cascade.csv    one row per fix and precision level: log10 of the stated position uncertainty

Privacy: positions are written as metres east/north of the median of watch 1's fixes; no
latitude or longitude is written. Standard library only:  python 05-closure.py [path-to-sighthound]
"""
import csv
import json
import math
import os
import sys
from pathlib import Path

REPO = Path(sys.argv[1] if len(sys.argv) > 1 else os.environ.get(
    "SIGHTHOUND", Path.home() / "Documents" / "physics" / "sighthound"))
DATA = Path(__file__).resolve().parent.parent / "data"
R = 6_371_000.0
WATCH = {"watch1": "Watch 1 (Coros, 93 fixes)", "watch2": "Watch 2 (Garmin, 48 fixes)"}


def write(name, header, rows):
    with open(DATA / name, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(header)
        for r in rows:
            w.writerow(["" if v is None else (round(v, 4) if isinstance(v, float) else v) for v in r])
    print(f"{name}: {len(rows)} rows")


def median(xs):
    s = sorted(xs)
    n = len(s)
    return s[n // 2] if n % 2 else 0.5 * (s[n // 2 - 1] + s[n // 2])


v = json.loads((REPO / "validation/results/complete_circular_validation.json").read_text(encoding="utf-8"))["results"]
w1 = v["original_gps"]["watch1"]
lat0, lon0 = median([p["lat"] for p in w1]), median([p["lon"] for p in w1])


def local(lat, lon):
    return (R * math.radians(lon - lon0) * math.cos(math.radians(lat0)), R * math.radians(lat - lat0))


rows, errs = [], []
derived = {t["watch"]: t["positions"] for t in v["derived_gps"]["trajectories"]}
for w in ("watch1", "watch2"):
    for o, s, d in zip(v["original_gps"][w], v["atmospheric_from_gps"][w], derived[w]):
        e, n = local(o["lat"], o["lon"])
        de, dn = local(d["lat"], d["lon"])
        err = math.hypot(de - e, dn - n)
        errs.append(err)
        rows.append([WATCH[w], o["point_index"], e, n, s["S_k"], s["S_t"], s["S_e"], s["velocity"], err])
write("05-closure.csv", ["watch", "fix", "east_m", "north_m", "S_k", "S_t", "S_e", "speed_file_ms",
                         "closure_error_m"], rows)
nz = [(r[0], r[1], round(r[-1], 2)) for r in rows if r[-1] > 0]
print(f"  closure: RMS {math.sqrt(sum(x * x for x in errs) / len(errs)):.3f} m over {len(errs)} fixes; "
      f"non-zero: {nz}")

g = json.loads((REPO / "cynegeticus/public/comprehensive_gps_multiprecision_20251013_053445.geojson")
               .read_text(encoding="utf-8"))
cas = []
for f in g["features"]:
    if f["geometry"]["type"] != "Point":
        continue
    p = f["properties"]
    u = p["position_uncertainty_m"]
    if u <= 0:            # stationary fixes carry zero uncertainty; a logarithm has no place for them
        continue
    w = "watch1" if p["watch_index"] == 0 else "watch2"
    cas.append([WATCH[w], p["point_index"], p["precision_level"].replace("_", " "), p["precision_order"],
                math.log10(p["time_precision_s"]), math.log10(u), p["velocity_ms"]])
write("05-cascade.csv", ["watch", "fix", "level", "order", "log10_dt_s", "log10_sigma_m", "speed_file_ms"], cas)
meta = g["metadata"]
print(f"  cascade: mean speed watch1 {meta['watch1']['mean_velocity_ms']:.2f}, "
      f"watch2 {meta['watch2']['mean_velocity_ms']:.2f} m/s")

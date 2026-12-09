"""Chapter 05 figures: the Olympic men's 400 m data in sighthound's public/olympics/.

Reads, from a checkout of github.com/fullscreen-triangle/sighthound:
  public/olympics/processed_athlete_data_with_predictions.json   1,057 Olympians, 1896-2016
  public/olympics/decomposition_results.json                     "rambling"/"trembling" amplitudes
  public/olympics/olympics_lane_correction.json                  Paris 2024 heats, lane-corrected
  public/olympics/paris_olympics.json                            Paris 2024 heats, semi-finals and final
  public/olympics/race_analysis_20241114_020450.json             a second, smaller lane model
  public/TrackRun20220204183213.fit, activity_8716659574.tcx     the two recorded training laps

Writes to ../data:
  05-olympians.csv   one row per athlete: body measures and the repository's derived quantities
  05-paris.csv       one row per heat runner (lane, time, lane-corrected time, mean speed), plus
                     two rows for the recorded training laps placed on the same speed axis

Athletes' names are public results; they are kept only in the Paris table, where a reader needs
them. Standard library only:  python 05-olympics.py [path-to-sighthound]
"""
import csv
import json
import os
import re
import sys
from pathlib import Path

REPO = Path(sys.argv[1] if len(sys.argv) > 1 else os.environ.get(
    "SIGHTHOUND", Path.home() / "Documents" / "physics" / "sighthound"))
DATA = Path(__file__).resolve().parent.parent / "data"
OLY = REPO / "public" / "olympics"


def write(name, header, rows):
    with open(DATA / name, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(header)
        for r in rows:
            w.writerow(["" if v is None else (round(v, 3) if isinstance(v, float) else v) for v in r])
    print(f"{name}: {len(rows)} rows")


def num(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return None


ath = json.loads((OLY / "processed_athlete_data_with_predictions.json").read_text(encoding="utf-8"))
dec = {d["Name"]: d for d in json.loads((OLY / "decomposition_results.json").read_text(encoding="utf-8"))}
MEDAL = {"0": "no medal", "Gold": "gold", "Silver": "silver", "Bronze": "bronze"}
rows = []
for a in ath:
    cont = a.get("CONTINENT") or "unmatched"
    if cont == 0:
        cont = "unmatched"
    era = f"{(a['Year'] // 20) * 20}s–{(a['Year'] // 20) * 20 + 19}"
    d = dec.get(a["Name"], {})
    rows.append([a["Year"], era, MEDAL.get(str(a["Medal"]), str(a["Medal"])), cont, a["Age"], a["Height"],
                 a["Weight"], a["bmi"], a["skeletal_muscle_mass"], a["body_fat_percentage"], a["leg_length"],
                 a["predicted_step_length"], a["theoretical_max_speed"], a["leg_stiffness"],
                 a["peak_power_estimate"], a["performance_index"], d.get("Rambling Amplitude"),
                 d.get("Trembling Amplitude")])
write("05-olympians.csv", ["year", "era", "medal", "continent", "age", "height_cm", "weight_kg", "bmi",
                           "skeletal_muscle_kg", "body_fat_pct", "leg_length_cm", "step_length_cm",
                           "theoretical_max_speed", "leg_stiffness", "peak_power_w", "performance_index",
                           "rambling", "trembling"], rows)

# Paris 2024: heat results joined with the lane correction
heats = json.loads((OLY / "paris_olympics.json").read_text(encoding="utf-8"))
corr = {(c["Athlete"], c["Heat"]): c for c in json.loads((OLY / "olympics_lane_correction.json")
                                                          .read_text(encoding="utf-8"))}
small = json.loads(sorted(OLY.glob("race_analysis_*.json"))[0].read_text(encoding="utf-8"))["metadata"]["lane_advantages"]
par = []
for t in heats:
    rnd = "heats" if t["table"].startswith("Heat") else "semi-finals" if t["table"].startswith("Semi") else "final"
    for r in t["rows"]:
        time = num(r.get("Time"))
        if time is None:
            continue
        c = corr.get((r["Athlete"], t["table"]))
        adj = num(c["Adjusted_Time"]) if c else None
        adv = num(c["Lane_Advantage"]) if c else None
        par.append([f"Paris 2024 {rnd}", t["table"], r["Athlete"], r["Nation"], r["Lane"], r["Rank"],
                    time, adj, min(time, adj) if adj else None, max(time, adj) if adj else None, adv,
                    small.get(str(r["Lane"])), 400.0 / time])
print(f"  Paris: {len(par)} runs, {sum(1 for p in par if p[7])} with a lane correction; "
      f"tables: {[t['table'] for t in heats]}")

# The two recorded laps, on the same mean-speed axis (training laps, not races)
tcx = (REPO / "public" / "activity_8716659574.tcx").read_text(encoding="utf-8")
g_t = float(re.search(r"<TotalTimeSeconds>([\d.]+)", tcx)[1])
g_d = float(re.search(r"<DistanceMeters>([\d.]+)", tcx)[1])
par.append(["Recorded training laps", "Puchheim, 2022-04-27", "Garmin lap", "", "", "", g_t, None, None, None,
            None, None, g_d / g_t])
par.append(["Recorded training laps", "Freising, 2022-02-04", "Coros track-mode lap", "", "", "", 107.0, None,
            None, None, None, None, 411.8 / 107.0])
write("05-paris.csv", ["group", "heat", "athlete", "nation", "lane", "rank", "time_s", "adjusted_s", "low_s",
                       "high_s", "lane_advantage_s", "lane_term_race_analysis_s", "mean_speed_ms"], par)

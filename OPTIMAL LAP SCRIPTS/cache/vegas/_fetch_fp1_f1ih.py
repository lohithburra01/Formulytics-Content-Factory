"""2026 Las Vegas FP1 from F1InsightsHub (OpenF1 laps not published yet): top-10 fastest laps + fastest lap car trace CSV."""
import sys, json, numpy as np, pandas as pd
sys.path.insert(0, "LAP COMPARISON"); import hifi_delta_v2 as H
ses, meet = H._f1ih_session(2026, "Las Vegas", "Practice 1")
code = {x["driver_number"]: x["name_acronym"] for x in H._drivers(ses)}
best = {}
for l in H._laps(ses):
    if l.get("lap_duration") and (l["driver_number"] not in best or l["lap_duration"] < best[l["driver_number"]]["lap_duration"]):
        best[l["driver_number"]] = l
top = sorted(best.values(), key=lambda l: l["lap_duration"])
for l in top[:10]: print(code[l["driver_number"]], l["lap_number"], l["lap_duration"], [l.get(f"duration_sector_{i}") for i in (1, 2, 3)])
out = []
for l in top[:5]:
    car = H._get(H.F1IH_CAR, {"driver_number": l["driver_number"], "lap_number": l["lap_number"],
                              "session_key": f"2026|{meet['meeting_name']}|{ses['session_name']}"})
    t = pd.to_datetime([c["date"] for c in car], format="ISO8601").asi8 / 1e9; t -= t[0]
    df = pd.DataFrame(dict(frame=range(len(car)), time_s=t, distance=[c["distance"] for c in car], speed=[c["speed"] for c in car],
                           throttle=[c["throttle"] for c in car], brake=[c["brake"] for c in car], gear=[c["n_gear"] for c in car],
                           rpm=[c["rpm"] for c in car], ers_deploy=0))
    f = f"cache/vegas/fp1_{code[l['driver_number']]}.csv"; df.to_csv(f, index=False); out.append(f)
    print("wrote", f, len(df), "rows, dist", round(df.distance.iloc[-1]), "vmax", df.speed.max())
import shutil; shutil.copy(out[0], "F1_Pipeline_Assets/exports/reference_2026_vegas_fp1.csv")
json.dump(dict(session=ses["session_key"], top10=[(code[l["driver_number"]], l["lap_number"], l["lap_duration"]) for l in top[:10]]),
          open("cache/vegas/fp1_facts.json", "w"), indent=1)

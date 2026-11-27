"""Qatar refs from F1InsightsHub (OpenF1 live-locked): 2025 Q pole lap -> reference_2025_qatar_q.csv; also 2026 sessions listing."""
import sys, json, pandas as pd
sys.path.insert(0, "LAP COMPARISON"); import hifi_delta_v2 as H
def best_laps(year, sess):
    ses, meet = H._f1ih_session(year, "Qatar", sess)
    code = {x["driver_number"]: x["name_acronym"] for x in H._drivers(ses)}
    best = {}
    for l in H._laps(ses):
        if l.get("lap_duration") and (l["driver_number"] not in best or l["lap_duration"] < best[l["driver_number"]]["lap_duration"]):
            best[l["driver_number"]] = l
    return ses, meet, code, sorted(best.values(), key=lambda l: l["lap_duration"])
def trace(year, meet, ses, l, out):
    car = H._get(H.F1IH_CAR, {"driver_number": l["driver_number"], "lap_number": l["lap_number"],
                              "session_key": f"{year}|{meet['meeting_name']}|{ses['session_name']}"})
    t = pd.to_datetime([c["date"] for c in car], format="ISO8601").asi8 / 1e9; t -= t[0]
    df = pd.DataFrame(dict(frame=range(len(car)), time_s=t, distance=[c["distance"] for c in car], speed=[c["speed"] for c in car],
                           throttle=[c["throttle"] for c in car], brake=[c["brake"] for c in car], gear=[c["n_gear"] for c in car],
                           rpm=[c["rpm"] for c in car], ers_deploy=0))
    df.to_csv(out, index=False); print("wrote", out, len(df), "rows dist", round(df.distance.iloc[-1]), "vmax", df.speed.max(), "t", round(t[-1],3))
year, sess = int(sys.argv[1]), sys.argv[2]
ses, meet, code, top = best_laps(year, sess)
for l in top[:10]: print(code[l["driver_number"]], l["lap_number"], l["lap_duration"], [l.get(f"duration_sector_{i}") for i in (1, 2, 3)])
tag = "q" if sess == "Qualifying" else sess.lower().replace(" ", "")
trace(year, meet, ses, top[0], f"F1_Pipeline_Assets/exports/reference_{year}_qatar_{tag}.csv")
json.dump(dict(session=ses["session_key"], top10=[(code[l["driver_number"]], l["lap_number"], l["lap_duration"]) for l in top[:10]]),
          open(f"cache/qatar/facts_{year}_{tag}.json", "w"), indent=1)

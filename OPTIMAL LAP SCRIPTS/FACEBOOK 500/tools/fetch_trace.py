"""Real quali lap trace from F1IH backend car_data -> <prefix>_car_data.json (raw) + <prefix>_q.csv
(frame,time_s,distance,speed,mode) with timestamps scaled to the official lap time.
mode: BRAKING from brake, DRS when flap open (channel >= 10).
  python fetch_trace.py "2019|Monaco Grand Prix|Qualifying" 44 27 70.166 OUT_PREFIX"""
import csv, json, os, sys
from datetime import datetime
import numpy as np, requests
sk, drv, lap, clock, pre = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), float(sys.argv[4]), sys.argv[5]
raw = pre + "_car_data.json"
if not os.path.exists(raw):
    c = requests.get("https://backend.f1insightshub.com/fastf1/car_data", timeout=120,
                     params=dict(driver_number=drv, lap_number=lap, session_key=sk)).json()
    json.dump(c, open(raw, "w"))
c = json.load(open(raw))
t0 = datetime.fromisoformat(c[0]["date"])
t = np.array([(datetime.fromisoformat(x["date"]) - t0).total_seconds() for x in c])
d = np.array([x["distance"] for x in c], float); v = np.array([x["speed"] for x in c], float)
print(f"{sk} #{drv} lap {lap}: {len(c)} rows, raw {t[-1]:.3f} s -> clock {clock}, {d[-1]:.0f} m, v {v.min():.0f}-{v.max():.0f} km/h")
t = t * clock / t[-1]
with open(pre + "_q.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f); w.writerow(["frame", "time_s", "distance", "speed", "mode"])
    for i, x in enumerate(c):
        m = "BRAKING" if x["brake"] else ("DRS" if int(x.get("drs") or 0) >= 10 else "")
        w.writerow([i, round(t[i], 4), round(d[i], 3), round(v[i], 2), m])

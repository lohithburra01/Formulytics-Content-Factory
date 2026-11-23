"""Car fitted to one real quali trace (same method as LAP COMPARISON/sao_paulo_2018_vs_2026/_car2018.py):
era-2017 car model (sim_2017_car, never edited), given mass + rho, DRS zones from the real DRS channel,
cda bisected to the real top speed, cl to the real lap time on LINE.
  python fit_car.py PREFIX LINE_rl.json MASS RHO LAP OUT.json"""
import json, os, sys, contextlib, io
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT); sys.path.insert(0, os.path.join(ROOT, "cache", "era2017"))
import sim_2017_car as C
pre, line, mass, rho, LAP, out = sys.argv[1], sys.argv[2], float(sys.argv[3]), float(sys.argv[4]), float(sys.argv[5]), sys.argv[6]
c = json.load(open(pre + "_car_data.json"))
d = np.array([x["distance"] for x in c], float); f = d / d[-1]
on = np.array([int(x.get("drs") or 0) >= 10 for x in c]); drs, i = [], 0
while i < len(on):
    if on[i]:
        j = i
        while j + 1 < len(on) and on[j + 1]: j += 1
        drs.append([round(float(f[i]), 4), round(float(f[j]), 4)]); i = j + 1
    else: i += 1
VTOP = float(max(x["speed"] for x in c))
def sim(rl, car):
    with contextlib.redirect_stdout(io.StringIO()): return C.simulate(rl, car, drs, smooth=True)
rl = np.asarray(json.load(open(line))["raceline"])[:, :2]
car = dict(json.load(open(os.path.join(ROOT, "cache", "era2017", "sepang_2017_report.json")))["car_untrimmed"])
car.update(mass=mass, rho=rho); print("DRS zones:", drs, "top", VTOP)
for it in range(4):
    lo, hi = 0.4, 2.4
    for _ in range(30):
        m = 0.5 * (lo + hi); v = sim(rl, dict(car, cda=m))["v"].max() * 3.6
        lo, hi = (m, hi) if v > VTOP else (lo, m)
    car["cda"] = m; lo, hi = 1.0, 12.0
    for _ in range(30):
        m = 0.5 * (lo + hi); t = sim(rl, dict(car, cl=m))["lap"]
        lo, hi = (m, hi) if t > LAP else (lo, m)
    car["cl"] = m; r = sim(rl, car)
    print(f"it{it}: cda {car['cda']:.4f} cl {car['cl']:.4f} -> lap {r['lap']:.3f} top {r['v'].max()*3.6:.1f} min {r['v'].min()*3.6:.1f}", flush=True)
json.dump(dict(car=car, drs=drs, line=line, lap=r["lap"]), open(out, "w"), indent=1)
q = np.genfromtxt(pre + "_q.csv", delimiter=",", names=True, dtype=None, encoding="utf-8")
fs = np.linspace(0, 1, len(r["v"]), endpoint=False); sv = np.interp(q["distance"] / q["distance"][-1], fs, r["v"] * 3.6)
print(f"speed corr vs real {np.corrcoef(sv, q['speed'])[0,1]:.3f}, RMSE {np.sqrt(np.mean((sv-q['speed'])**2)):.1f} km/h")

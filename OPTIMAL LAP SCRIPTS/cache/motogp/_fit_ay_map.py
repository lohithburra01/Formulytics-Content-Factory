"""Per-corner lateral-grip factors (AY_MAP) so the bike sim's corner minima hit the REAL onboard minima (bike line fixed).
Same idea as the F1 GRIP_MAP. Factors bounded 0.6-1.4.  python -I _fit_ay_map.py <raceline.json>"""
import json, sys, numpy as np, pandas as pd
from scipy.signal import find_peaks
sys.path.insert(0, "."); import bike_sim as BS
SHIFT = 0.961
HW = 20.0                                   # apex half-window (m): grip factor acts at the apex, not on the exit
rl = json.load(open(sys.argv[1]))["raceline"]
b = pd.read_csv("bike_pole_trace.csv")
fr = (b.distance / b.distance.iloc[-1] + SHIFT) % 1; o = np.argsort(fr.to_numpy())
FR, VR = fr.to_numpy()[o], b.speed.to_numpy()[o]
p = BS.load_params(); p["AY_MAP"] = []
for it in range(6):
    r = BS.simulate(rl, p); L = r["L"]; vs = r["v"] * 3.6
    mi, _ = find_peaks(-vs, prominence=8)
    rows = []
    for m in mi:
        x = r["s"][m] / L; w = np.abs(((FR - x + 0.5) % 1) - 0.5) < 60 / L
        if w.any(): rows.append((r["s"][m], vs[m], VR[w].min()))
    print(f"it{it}: lap {r['lap']:.3f}  " + "  ".join(f"{s:.0f}m {a:.0f}->{t:.0f}" for s, a, t in rows), flush=True)
    if all(abs(a - t) <= 3 for _, a, t in rows): break
    old = {round(a0 + HW): f for a0, a1, f in p["AY_MAP"]}
    new = []
    for s, a, t in rows:
        key = min(old, key=lambda q: abs(q - s)) if old else None
        f0 = old[key] if key is not None and abs(key - s) < 40 else 1.0
        new.append((s - HW, s + HW, float(np.clip(f0 * (t / a) ** 2, 0.5, 1.4))))
    p["AY_MAP"] = new
lat = json.load(open("bike_lat_fit.json")); lat["AY_MAP"] = p["AY_MAP"]; json.dump(lat, open("bike_lat_fit.json", "w"), indent=1)
print("AY_MAP", " ".join(f"{a:.0f}-{b:.0f}:{f:.2f}" for a, b, f in p["AY_MAP"]))

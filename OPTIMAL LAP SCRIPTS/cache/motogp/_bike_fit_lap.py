"""Joint fit of ALL bike parameters (A_W, P_M, K, B_T, KB, AY) so the simulated lap on a given line reproduces the
REAL onboard speed trace (by lap fraction; bike trace S/F shift 0.961 measured against the F1 corner positions).
  python -I _bike_fit_lap.py <raceline.json> -> bike_long_fit.json (updated) + bike_lat_fit.json + probe/fit_<tag>.png"""
import json, sys, numpy as np, pandas as pd
from scipy.optimize import least_squares
sys.path.insert(0, "."); import bike_sim as BS
SHIFT = 0.961
rl = json.load(open(sys.argv[1]))["raceline"]; tag = sys.argv[2] if len(sys.argv) > 2 else "fit"
b = pd.read_csv("bike_pole_trace.csv")
fr = (b.distance / b.distance.iloc[-1] + SHIFT) % 1; o = np.argsort(fr.to_numpy())
FR, VR = fr.to_numpy()[o], b.speed.to_numpy()[o]
grid = np.linspace(0, 1, 1000, endpoint=False); vreal = np.interp(grid, FR, VR, period=1)
LAPR = 110.028
NAMES = ["A_W", "P_M", "K", "B_T", "KB", "AY", "QE"]
import os
QE_FIX = float(os.environ["QE_FIX"]) if os.environ.get("QE_FIX") else None
PM_FIX = float(os.environ["PM_FIX"]) if os.environ.get("PM_FIX") else None   # ~300 hp / 227 kg (bike 157 + rider)
KEEP_MAP = os.environ.get("KEEP_MAP") == "1"           # hold the per-corner AY_MAP (and the global AY it scales)
_lat = json.load(open("bike_lat_fit.json")) if os.path.exists("bike_lat_fit.json") else {}
def run(x):
    p = dict(zip(NAMES, x)); p["AY_MAP"] = _lat.get("AY_MAP", []) if KEEP_MAP else []
    if KEEP_MAP: p["AY"] = _lat["AY"]
    if QE_FIX is not None: p["QE"] = QE_FIX
    if PM_FIX is not None: p["P_M"] = PM_FIX
    return BS.simulate(rl, p)
from scipy.signal import find_peaks
_rm, _ = find_peaks(-vreal, prominence=8)                   # real corner minima (lap fraction)
RMIN = grid[_rm]
def warped_real(vs):
    """Real trace re-mapped so each real corner minimum sits on the matching sim minimum (lines differ:
    a bike's V-line reaches its slowest point earlier than the line we drive) -> per-corner comparison."""
    sm, _ = find_peaks(-vs, prominence=8); SMIN = grid[sm]
    pairs = []
    for x in RMIN:
        if len(SMIN):
            y = SMIN[np.argmin(np.abs(((SMIN - x + 0.5) % 1) - 0.5))]
            if abs(((y - x + 0.5) % 1) - 0.5) < 100 / 5380: pairs.append((x, y))
    pairs = sorted(pairs)
    if len(pairs) < 3: return vreal
    xr = np.array([p[0] for p in pairs]); ys = np.array([p[1] for p in pairs])
    ys = xr + (((ys - xr) + 0.5) % 1 - 0.5)                  # small signed shifts
    xr = np.concatenate([xr - 1, xr, xr + 1]); ys = np.concatenate([ys - 1, ys, ys + 1])
    src = np.interp(grid, ys, xr)                            # sim fraction -> real fraction
    return np.interp(src % 1, grid, vreal, period=1)
def resid(x):
    r = run(x); vs = np.interp(grid, r["s"] / r["L"], r["v"] * 3.6, period=1)
    return np.concatenate([(vs - warped_real(vs)) / 5.0, [(r["lap"] - LAPR) * 6.0]])
x0 = [9.0, 900.0, 5e-4, 8.0, 8e-4, 15.5, 1.5]
lo = [5.0, 300.0, 1e-4, 3.0, 0.0, 11.0, 0.7]; hi = [14.0, 2000.0, 1.5e-3, 16.0, 2.5e-3, 20.0, 3.0]
f = least_squares(resid, x0, bounds=(lo, hi), diff_step=1e-3)
p = dict(zip(NAMES, f.x)); p["AY"] = _lat["AY"] if KEEP_MAP else p["AY"]; p["QE"] = QE_FIX if QE_FIX is not None else p["QE"]
p["P_M"] = PM_FIX if PM_FIX is not None else p["P_M"]; r = run(f.x)
vs = np.interp(grid, r["s"] / r["L"], r["v"] * 3.6, period=1)
rms0 = float(np.sqrt(np.mean((vs - vreal) ** 2))); vw = warped_real(vs)
rms = float(np.sqrt(np.mean((vs - vw) ** 2))); corr = float(np.corrcoef(vs, vw)[0, 1])
print(f"(unwarped rms {rms0:.1f} km/h)")
print(f"lap {r['lap']:.3f} (real {LAPR})  rms {rms:.1f} km/h  corr {corr:.3f}  vmax {r['v'].max()*3.6:.0f}  vmin {r['v'].min()*3.6:.0f}  lean max {r['lean'].max():.0f}")
print(f"A_W {p['A_W']/9.81:.2f} g | P/m {p['P_M']:.0f} W/kg (~{p['P_M']*227/745.7:.0f} hp @227 kg) | drag-vmax {(p['P_M']/p['K'])**(1/3)*3.6:.0f} | "
      f"brake {(p['B_T']+p['KB']*(150/3.6)**2)/9.81:.2f} g @150, {(p['B_T']+p['KB']*(300/3.6)**2)/9.81:.2f} g @300 | AY {p['AY']/9.81:.2f} g (lean {np.degrees(np.arctan(p['AY']/9.81)):.0f} deg) | g-g shape QE {p['QE']:.2f}")
lf = json.load(open("bike_long_fit.json")); lf.update({k: float(p[k]) for k in ["A_W", "P_M", "K", "B_T", "KB", "QE"]}); lf["lap_fit"] = dict(line=sys.argv[1], rms=rms, corr=corr)
json.dump(lf, open("bike_long_fit.json", "w"), indent=1); json.dump(dict(AY=float(_lat["AY"] if KEEP_MAP else p["AY"]), AY_MAP=_lat.get("AY_MAP", []) if KEEP_MAP else []), open("bike_lat_fit.json", "w"), indent=1)
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
plt.figure(figsize=(18, 5)); plt.plot(grid * 5380, vw, label="real BEZ 1:50.028 (onboard HUD, corner-aligned)"); plt.plot(grid * 5380, vs, label=f"bike sim {r['lap']:.3f}s")
plt.legend(); plt.grid(alpha=.3); plt.ylabel("km/h"); plt.savefig(f"probe/fit_{tag}.png", dpi=70, bbox_inches="tight")

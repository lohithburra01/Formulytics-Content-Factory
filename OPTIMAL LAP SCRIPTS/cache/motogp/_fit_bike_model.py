"""Fit bike_model.py limits from the REAL onboard trace (bike_pole_trace.csv: HUD speed + lean). Line-independent:
uses only v(t) and lean(t). Upper envelopes per speed bin (95th pct of the hard-acceleration/braking samples)."""
import json, numpy as np, pandas as pd
from scipy.ndimage import gaussian_filter1d as gf
from scipy.optimize import least_squares
G = 9.81
d = pd.read_csv("bike_pole_trace.csv"); t = d.time_s.values; v = gf(d.speed.values / 3.6, 10); a = np.gradient(v, t)
lean = d.lean_deg.values; rr = np.abs(np.gradient(gf(lean, 5), t))
bins = np.arange(20, 100, 5.0); acc, brk = [], []
for lo in bins:
    m = (v >= lo) & (v < lo + 5)
    if m.sum() < 20: continue
    if (a[m] > 0).sum() > 10: acc.append((lo + 2.5, np.percentile(a[m][a[m] > 0], 95)))
    if (a[m] < 0).sum() > 10: brk.append((lo + 2.5, np.percentile(-a[m][a[m] < 0], 95)))
acc, brk = np.array(acc), np.array(brk)
PM = 970.0   # W/kg pinned (power and drag are not separable from one lap; same pin as bike_long_fit.json)
def r_acc(x):
    AW, K = x; return np.minimum(AW, PM / acc[:, 0]) - K * acc[:, 0] ** 2 - acc[:, 1]
fa = least_squares(r_acc, [12, 0.001], bounds=([5, 0], [20, 0.01])); fa.x = np.array([fa.x[0], PM, fa.x[1]])
def r_brk(x):
    B0, KB = x; return B0 + KB * brk[:, 0] ** 2 - brk[:, 1]
fb = least_squares(r_brk, [10, 0.001], bounds=([3, 0], [20, 0.01]))
phi = np.percentile(lean, 99)
p = dict(AY=float(G * np.tan(np.radians(phi))), PHI_MAX=float(phi), A_W=float(fa.x[0]), P_M=float(fa.x[1]), K=float(fa.x[2]),
         B0=float(fb.x[0]), KB=float(fb.x[1]), RR=float(np.percentile(rr, 99)),
         src="bike_pole_trace.csv (BEZ 2026 Lusail Q pole onboard HUD); _fit_bike_model.py",
         acc_rms=float(np.sqrt(np.mean(fa.fun ** 2))), brk_rms=float(np.sqrt(np.mean(fb.fun ** 2))),
         vtop_kmh=float(3.6 * (fa.x[1] / fa.x[2]) ** (1 / 3)))
json.dump(p, open("bike_model_params.json", "w"), indent=1); print(json.dumps(p, indent=1))

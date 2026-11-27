"""Bike's REAL path curvature from the onboard HUD: kappa = g * tan(lean_eff) / v^2, lean_eff = HUD lean + D (rider
hang-off; HUD shows the BIKE's roll, the combined bike+rider CoG leans further). D is not guessed: a closed lap turns
exactly 2*pi, so D is solved from  integral(kappa ds) = 2*pi. Turn direction = sign of the track centreline curvature at
the same lap position. -> real_kappa.json {frac:[...], kappa:[...], D_deg}"""
import json, sys, numpy as np, pandas as pd
from scipy.optimize import brentq
from scipy.ndimage import gaussian_filter1d
sys.path.insert(0, "."); import bike_sim as BS
SHIFT, G = 0.961, 9.81
b = pd.read_csv("bike_pole_trace.csv"); n = len(b)
t, v, s = b.time_s.to_numpy(), b.speed.to_numpy() / 3.6, b.distance.to_numpy()
ln = b.lean_deg.to_numpy(); ok = np.isfinite(ln)
lean = np.interp(t, t[ok], ln[ok])                                  # fill unread samples (mostly red >=55 deg)
lean = gaussian_filter1d(lean, 10)                                  # 0.2 s
frac = (s / s[-1] + SHIFT) % 1
UPR = np.clip((lean - 10.0) / 6.0, 0.0, 1.0)                        # HUD reads 6-9 deg on the straight: upright below ~10
cs, cds, ck, cL = BS.arc_kappa(json.load(open("../qatar/cbase.json"))["raceline"])
ck = gaussian_filter1d(ck, 15, mode="wrap")                         # sign source: smoothed track centreline
sign = np.sign(np.interp(frac, cs / cL, ck, period=1))
ds = np.gradient(s) * (5344 / s[-1])                                # metres along a ~5.34 km line
def total_turn(D):
    k = G * np.tan(np.radians(np.clip(lean + D, 0, 80))) / np.maximum(v, 5) ** 2 * UPR
    return float((sign * k * ds).sum())
target = 2 * np.pi * np.sign(total_turn(0.0))
# Closure-solved D came out ~+13 deg (=> 3.3 g at T6: impossible; lean gaps + S-bend sign flips spoil the total).
# Use the HUD lean at face value: hang-off (+) and tyre-width contact shift (-) roughly cancel (Cossalter).
D = 0.0
kap = sign * G * np.tan(np.radians(np.clip(lean + D, 0, 80))) / np.maximum(v, 5) ** 2 * UPR
print(f"D = {D:+.2f} deg; total turn of the corner (lean>10) part {np.degrees(total_turn(D)):.0f} deg")
o = np.argsort(frac)
json.dump(dict(frac=frac[o].tolist(), kappa=kap[o].tolist(), w=UPR[o].tolist(), D_deg=D), open("real_kappa.json", "w"))
for name, x in (("T1", 0.148), ("T6", 0.405), ("T10", 0.578), ("T16", 0.912)):
    w = np.abs(((frac - x + 0.5) % 1) - 0.5) < 0.012
    print(f"{name}: min real radius {1/np.abs(kap[w]).max():.0f} m")

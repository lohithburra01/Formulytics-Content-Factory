"""Video telemetry for the bike = Bezzecchi's REAL lap (onboard HUD speed vs time), re-timed to start at S/F, moving
along the bike line fitted to his real curvature (bike_real2_rl.json; same lap-fraction mapping, SHIFT 0.961).
-> F1_Pipeline_Assets/exports/motogp_bez_2026_lusail_real.csv + tracks/qatar_motogp_raceline.json"""
import json, numpy as np, pandas as pd
SHIFT, LAP, FPS = 0.961, 110.028, 30
b = pd.read_csv("bike_pole_trace.csv")
t, s, v = b.time_s.to_numpy(), b.distance.to_numpy(), b.speed.to_numpy()
fr = (s / s[-1] + SHIFT) % 1
k = int(np.argmax(np.diff(fr) < -0.5)) + 1                   # first sample after crossing S/F
t2 = np.concatenate([t[k:] - t[k], t[1:k] + (t[-1] - t[k])]); f2 = np.concatenate([fr[k:], fr[1:k]])            # fr[1:k] is already the last part of the lap (0.961..1)
v2 = np.concatenate([v[k:], v[1:k]])
import sys; LINE = sys.argv[1] if len(sys.argv) > 1 else "bike_real2_rl.json"; print("line:", LINE)
rl = np.array(json.load(open(LINE))["raceline"])[:, :2]
L = float(np.linalg.norm(np.roll(rl, -1, 0) - rl, axis=1).sum())
tt = np.arange(0, t2[-1], 1 / FPS)
d = np.interp(tt, t2, f2) * L; vv = np.interp(tt, t2, v2)
a = np.gradient(vv / 3.6, tt); br = a < -2.0
out = pd.DataFrame(dict(frame=np.arange(len(tt)), time_s=tt, distance=d.round(3), speed=vv.round(2),
                        throttle=np.where(br, 0, 100), brake=np.where(br, 100, 0), gear=0, rpm=0,
                        mode=np.where(br, "BRAKING", "")))
out.to_csv("../../F1_Pipeline_Assets/exports/motogp_bez_2026_lusail_real.csv", index=False)
json.dump({"raceline": rl.tolist()}, open("../../F1_Pipeline_Assets/tracks/qatar_motogp_raceline.json", "w"))
print(f"lap {t2[-1]:.3f}s (real {LAP})  line L {L:.0f} m  vmax {vv.max():.0f}  vmin {vv.min():.0f}  rows {len(out)}")

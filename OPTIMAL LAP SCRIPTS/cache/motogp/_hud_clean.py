"""Stage 3: clean the HUD speed trace (continuity outlier rejection) and cut the pole lap window.
Lap time 110.028 s (motogp.com onboard caption; verify vs timing PDF). Window start t0 chosen so the
lap begins and ends at the same straight-line speed (S/F on the main straight)."""
import numpy as np, pandas as pd
LAP = 110.028
df = pd.read_csv("hud_trace_raw.csv")
t, v = df.t_video.to_numpy(), df.speed_kmh.to_numpy()
good = np.isfinite(v) & (v >= 55)
for _ in range(3):                                      # rolling-median continuity filter
    tg, vg = t[good], v[good]
    med = np.array([np.median(vg[(tg > x - 0.6) & (tg < x + 0.6)]) for x in t])
    good &= np.abs(v - med) < 9
print(f"kept {good.mean():.3f} of samples")
tt = np.arange(t[good][0], t[good][-1], 0.02)
vv = np.interp(tt, t[good], v[good])
k = np.ones(9) / 9; vs = np.convolve(np.pad(vv, 4, mode="edge"), k, "valid")    # 0.18 s box smoothing
best = None
for t0 in np.arange(tt[0], tt[-1] - LAP, 0.02):
    a, b = np.interp([t0, t0 + LAP], tt, vs)
    if best is None or abs(a - b) < best[1]:
        best = (t0, abs(a - b), a, b)
t0 = best[0]; m = (tt >= t0) & (tt <= t0 + LAP)
lt, lv = tt[m] - t0, vs[m]
dist = np.concatenate([[0], np.cumsum(np.diff(lt) * (lv[1:] + lv[:-1]) / 2 / 3.6)])
print(f"lap window t0={t0:.2f}s..{t0+LAP:.2f}s  v_start {best[2]:.1f} v_end {best[3]:.1f}  "
      f"distance {dist[-1]:.0f} m  vmax {lv.max():.0f}  vmin {lv.min():.0f}")
# lean on the same clock (sparse; NaN where unread)
ln = df.lean_deg.to_numpy(); lm = np.isfinite(ln)
gaps = np.diff(t[good]); print("longest speed gap in lap (s):", round(float(gaps[(t[good][1:] > t0) & (t[good][:-1] < t0 + LAP)].max()), 2))
out = pd.DataFrame(dict(frame=np.arange(len(lt)), time_s=lt, distance=dist, speed=lv))
out["lean_deg"] = np.interp(lt + t0, t[lm], ln[lm], left=np.nan, right=np.nan)
out.to_csv("bike_pole_trace.csv", index=False); print("wrote bike_pole_trace.csv", len(out))

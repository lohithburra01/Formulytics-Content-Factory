"""Measure the bike's longitudinal limits from the REAL onboard trace (bike_pole_trace.csv):
accel and brake upper envelopes vs speed, upright samples only (|lean| < 20 deg or lean unknown on straights).
-> bike_envelopes.json  {v_kmh:[...], acc_ms2:[...], brk_ms2:[...]} + probe/envelopes.png"""
import json, numpy as np, pandas as pd, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
b = pd.read_csv("bike_pole_trace.csv")
t, v = b.time_s.to_numpy(), b.speed.to_numpy() / 3.6
k = 25                                                  # 0.5 s central difference (trace is 50 Hz interpolated)
a = (np.roll(v, -k) - np.roll(v, k)) / (np.roll(t, -k) - np.roll(t, k)); a[:k] = a[-k:] = np.nan
lean = b.lean_deg.to_numpy(); up = ~(lean > 20)
bins = np.arange(60, 361, 20); vc = (bins[:-1] + bins[1:]) / 2
acc, brk = [], []
for lo, hi in zip(bins[:-1], bins[1:]):
    m = up & (b.speed >= lo) & (b.speed < hi) & np.isfinite(a)
    ap, an = a[m & (a > 0)], -a[m & (a < 0)]
    acc.append(float(np.percentile(ap, 95)) if len(ap) > 10 else np.nan)
    brk.append(float(np.percentile(an, 95)) if len(an) > 10 else np.nan)
acc, brk = np.array(acc), np.array(brk)
fill = lambda y: np.interp(vc, vc[np.isfinite(y)], y[np.isfinite(y)])
acc, brk = fill(acc), fill(brk)
json.dump(dict(v_kmh=vc.tolist(), acc_ms2=acc.round(3).tolist(), brk_ms2=brk.round(3).tolist()), open("bike_envelopes.json", "w"), indent=1)
for x, p, q in zip(vc, acc, brk): print(f"{x:5.0f} km/h  acc {p:5.2f} m/s2 ({p/9.81:.2f} g)   brake {q:5.2f} m/s2 ({q/9.81:.2f} g)")
plt.figure(figsize=(10, 5)); plt.scatter(b.speed[up], a[up], s=2, alpha=.3, label="upright samples")
plt.plot(vc, acc, "g-o", label="accel envelope (p95)"); plt.plot(vc, -brk, "r-o", label="brake envelope (p95)")
plt.xlabel("km/h"); plt.ylabel("m/s2"); plt.grid(alpha=.3); plt.legend(); plt.savefig("probe/envelopes.png", dpi=70, bbox_inches="tight")

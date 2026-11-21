import json, sys, numpy as np, pandas as pd, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
sim = pd.read_csv(sys.argv[1]); ref = pd.read_csv("F1_Pipeline_Assets/exports/reference_2024_vegas_q.csv")
tr = json.load(open("cache/transfer_2026.json")); L = sim.distance.iloc[-1]
xr = ref.distance / ref.distance.iloc[-1] * L; vt = ref.speed * np.interp(ref.speed, tr["knots_v25"], tr["r_knots"])
fig, ax = plt.subplots(2, 1, figsize=(16, 9), sharex=True, gridspec_kw=dict(height_ratios=[3, 1]))
ax[0].plot(xr, ref.speed, color="0.6", label="2024 Q RUS 1:32.312 (real)")
ax[0].plot(xr, vt, "b--", lw=1, label="2026 target (2024 x transfer)")
ax[0].plot(sim.distance, sim.speed, "r", label=f"2026 sim {sim.time_s.iloc[-1]:.3f}s")
ax[0].legend(); ax[0].grid(alpha=.3); ax[0].set_ylabel("km/h")
tref = np.interp(sim.distance, xr, ref.time_s if "time_s" in ref else np.linspace(0, 92.312, len(ref)))
ax[1].plot(sim.distance, sim.time_s - tref, "k"); ax[1].set_ylabel("sim - 2024 [s]"); ax[1].grid(alpha=.3); ax[1].set_xlabel("m")
for x in range(0, int(L), 500): ax[0].annotate(str(x), (x, 60), fontsize=7)
plt.tight_layout(); plt.savefig(sys.argv[2], dpi=75)

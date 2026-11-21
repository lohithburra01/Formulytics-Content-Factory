"""Fast direction/S-F probe: physics-lite speed from centreline curvature vs 2024 Q trace (seconds, not a sim)."""
import json, numpy as np, pandas as pd
from scipy.ndimage import gaussian_filter1d
ref = pd.read_csv("F1_Pipeline_Assets/exports/reference_2024_vegas_q.csv"); N = 1000
def prof(d, v): return np.interp(np.linspace(0, 1, N, endpoint=False), d / d[-1], v)
r = prof(ref["distance"].to_numpy(float), ref["speed"].to_numpy(float)); rz = (r - r.mean()) / r.std()
for k in ("orig", "rev", "mir", "mirrev"):
    o = json.load(open(f"cache/vegas/outline_{k}.json")); c = (np.array(o["outer"]) + np.array(o["inner"])) / 2
    ds = np.linalg.norm(np.diff(c, axis=0, append=c[:1]), axis=1); s = np.r_[0, np.cumsum(ds)[:-1]]
    h = np.unwrap(np.arctan2(*np.gradient(c, axis=0).T[::-1])); kap = gaussian_filter1d(np.gradient(h) / ds, 3, mode="wrap")
    v = np.minimum(np.sqrt(3.5 * 9.81 / np.maximum(abs(kap), 1e-4)), 95.0)          # grip-limited, capped
    for _ in range(3):                                                              # accel / brake limits
        for i in range(1, len(v)): v[i] = min(v[i], np.sqrt(v[i-1]**2 + 2 * 12 * ds[i-1]))
        for i in range(len(v) - 2, -1, -1): v[i] = min(v[i], np.sqrt(v[i+1]**2 + 2 * 40 * ds[i]))
    p = prof(np.r_[s, s[-1] + ds[-1]], np.r_[v, v[0]] * 3.6); pz = (p - p.mean()) / p.std()
    cc = np.real(np.fft.ifft(np.fft.fft(rz) * np.conj(np.fft.fft(pz)))) / N; j = int(np.argmax(cc))
    print(f"{k:7s} corr {cc[j]:.3f}  S/F shift {j/N*100:5.1f}% of lap ({j/N*s[-1]:.0f} m)  zero-shift {cc[0]:.3f}")

# overlay for the winning direction
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
o = json.load(open("cache/vegas/outline_orig.json")); c = (np.array(o["outer"]) + np.array(o["inner"])) / 2
ds = np.linalg.norm(np.diff(c, axis=0, append=c[:1]), axis=1); s = np.r_[0, np.cumsum(ds)[:-1]]; L = s[-1] + ds[-1]
h = np.unwrap(np.arctan2(*np.gradient(c, axis=0).T[::-1])); kap = gaussian_filter1d(np.gradient(h) / ds, 3, mode="wrap")
v = np.minimum(np.sqrt(3.5 * 9.81 / np.maximum(abs(kap), 1e-4)), 95.0)
for _ in range(3):
    for i in range(1, len(v)): v[i] = min(v[i], np.sqrt(v[i-1]**2 + 2 * 12 * ds[i-1]))
    for i in range(len(v) - 2, -1, -1): v[i] = min(v[i], np.sqrt(v[i+1]**2 + 2 * 40 * ds[i]))
p = prof(np.r_[s, L], np.r_[v, v[0]] * 3.6); j = 736
fig, ax = plt.subplots(2, 1, figsize=(13, 9))
x = np.linspace(0, 1, N, endpoint=False)
ax[0].plot(x * 6201, r, "k", label="2024 Q RUS"); ax[0].plot(x * 6201, np.roll(p, j), "r", label="curvature-only, outline shifted"); ax[0].legend()
sf = int(round((-j % N) / N * len(c)))
ax[1].plot(c[:, 0], c[:, 1], "k-"); ax[1].plot(*c[sf], "go", ms=10); ax[1].annotate("ref d=0", c[sf])
ax[1].plot(*c[(sf + 30) % len(c)], "r>", ms=10); ax[1].set_aspect("equal")
print("S/F index on orig outline:", sf)
plt.savefig("cache/vegas/dir_overlay.png", dpi=80)

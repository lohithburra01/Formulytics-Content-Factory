"""Place the Sphere (157 m dia) from the user's SVG outline only (real orientation, no API x/y).
It goes in the infield notch enclosed by the Sphere-section corners (lap ~1,900-2,250 m), as close as possible
to the wiggle that wraps it, with >= 5 m clearance from every road edge (asserted)."""
import json, numpy as np, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from matplotlib.path import Path
T = "F1_Pipeline_Assets/tracks/"
o = json.load(open(T + "las_vegas_grand_prix_outline.json")); O, I = np.array(o["outer"]), np.array(o["inner"])
rl = json.load(open(T + "las_vegas_grand_prix_raceline.json")); R = np.array(rl["raceline"])[:, :2]
s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(R, axis=0), axis=1))]
R_M, CLEAR = 78.5, 5.0
sec = R[(s > 1900) & (s < 2250)]                                  # the Sphere-section corners
edges = np.vstack([O, I])
xs, ys = np.meshgrid(np.arange(sec[:, 0].min() - 400, sec[:, 0].max() + 400, 2.0),
                     np.arange(sec[:, 1].min() - 400, sec[:, 1].max() + 400, 2.0))
P = np.c_[xs.ravel(), ys.ravel()]
inside = Path(I).contains_points(P) | Path(O).contains_points(P)    # infield = inside the inner/outer loop
inside &= Path(I).contains_points(P) if Path(I).contains_point(R.mean(0)) else inside
from scipy.spatial import cKDTree
d_edge = cKDTree(edges).query(P)[0]
ok = (d_edge >= R_M + CLEAR) & Path(I if abs(np.cross(*np.diff(I[:3], axis=0))) >= 0 else O).contains_points(P)
ok &= Path(I).contains_points(P) & Path(O).contains_points(P)       # strictly inside both edges = infield
d_sec = cKDTree(sec).query(P)[0]
k = np.argmin(np.where(ok, d_sec, np.inf)); c = P[k]
assert ok[k], "no infield spot with clearance near the Sphere section"
print(f"sphere centre ({c[0]:.1f}, {c[1]:.1f})  edge clearance {d_edge[k] - R_M:.1f} m  nearest Sphere-section line {d_sec[k] - R_M:.1f} m")
json.dump(dict(sphere=dict(x=round(float(c[0]), 2), y=round(float(c[1]), 2), diameter_m=157.0, height_m=112.0,
                           source="user SVG outline (real orientation); infield next to lap 1900-2250 m")),
          open("cache/vegas/landmarks.json", "w"), indent=1)
fig, ax = plt.subplots(figsize=(12, 8))
ax.fill(O[:, 0], O[:, 1], color="0.85"); ax.fill(I[:, 0], I[:, 1], color="white"); ax.plot(R[:, 0], R[:, 1], "r-", lw=.8)
ax.add_patch(plt.Circle(c, R_M, color="#6a3df0", alpha=.6)); ax.annotate("SPHERE", c, ha="center", color="white", weight="bold")
for m in range(0, int(s[-1]), 250):
    j = np.argmin(abs(s - m)); ax.plot(*R[j], "k.", ms=3); ax.annotate(str(m), R[j], fontsize=6)
ax.set_aspect("equal"); ax.set_title("Las Vegas: Sphere placement (157 m) on the SVG road"); plt.savefig("cache/vegas/sphere_place.png", dpi=110, bbox_inches="tight")

"""Check two car lines on the track: length, Rmin, off-track points, gap between lines; plot.
  python check_lines.py OUTLINE.json A_rl.json B_rl.json OUT.png "A label" "B label" """
import json, sys, numpy as np, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from matplotlib.path import Path
from scipy.spatial import cKDTree
o = json.load(open(sys.argv[1])); out, inn = np.array(o["outer"]), np.array(o["inner"])
L = [np.array(json.load(open(p))["raceline"])[:, :2] for p in sys.argv[2:4]]; lab = sys.argv[5:7]
def rad(X, h=3):
    a, b, c = np.roll(X, h, 0), X, np.roll(X, -h, 0); ab, bc, ac = b - a, c - b, c - a
    k = 2 * np.abs(ab[:, 0] * bc[:, 1] - ab[:, 1] * bc[:, 0]) / (np.linalg.norm(ab, axis=1) * np.linalg.norm(bc, axis=1) * np.linalg.norm(ac, axis=1) + 1e-12)
    return 1 / np.maximum(k, 1e-9)
po, pi = Path(out), Path(inn); big, small = (po, pi) if abs(np.cross(out[:-1], out[1:]).sum()) > abs(np.cross(inn[:-1], inn[1:]).sum()) else (pi, po)
fig, ax = plt.subplots(figsize=(24, 17))
ax.fill(*np.vstack([out, out[:1]]).T, color="#d9d9d9"); ax.fill(*np.vstack([inn, inn[:1]]).T, color="white")
for X, l, col in zip(L, lab, ("#d62728", "#1f77b4")):
    ins = big.contains_points(X) & ~small.contains_points(X)
    print(f"{l}: len {np.sum(np.linalg.norm(np.diff(X, axis=0), axis=1)):.0f} m, Rmin {rad(X).min():.1f} m, off-track {(~ins).sum()}")
    ax.plot(*np.vstack([X, X[:1]]).T, color=col, lw=1.0, label=l)
    if (~ins).any(): ax.plot(X[~ins, 0], X[~ins, 1], "ko", ms=3)
g, _ = cKDTree(L[1]).query(L[0]); print(f"gap between lines: mean {g.mean():.2f} m, max {g.max():.2f} m")
ax.set_aspect("equal"); ax.axis("off"); ax.legend(fontsize=13, loc="lower left")
ax.set_title(f"gap mean {g.mean():.2f} m, max {g.max():.2f} m", fontsize=15); fig.savefig(sys.argv[4], dpi=150, bbox_inches="tight")

"""Apex gap report for a raceline vs the road edges (any frame): per corner (|kappa| peak, R<250 m), the min distance
from the line to the INSIDE road edge within +-25 m, plus the line's min radius (spike check).
  python cache/vegas/_apex_report.py OUTLINE.json RL.json"""
import json, sys, numpy as np
from scipy.signal import find_peaks
from scipy.spatial import cKDTree
o = json.load(open(sys.argv[1])); O, I = np.array(o["outer"]), np.array(o["inner"])
R = np.array(json.load(open(sys.argv[2]))["raceline"], float)[:, :2]
s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(R, axis=0), axis=1))]
st = 6; n = len(R); k = np.zeros(n)
for i in range(n):
    p0, p1, p2 = R[i - st], R[i], R[(i + st) % n]; u, v = p1 - p0, p2 - p1
    k[i] = 2 * (u[0] * v[1] - u[1] * v[0]) / (np.linalg.norm(u) * np.linalg.norm(v) * np.linalg.norm(p2 - p0))
pk, _ = find_peaks(np.abs(k), height=1 / 250, distance=int(80 / (s[-1] / n)))
tO, tI = cKDTree(O), cKDTree(I)
C = (O + I) / 2; tC = cKDTree(C)
rows = []
for p in pk:
    w = np.abs(((s - s[p] + s[-1] / 2) % s[-1]) - s[-1] / 2) < 25
    j = tC.query(R[p])[1]; t = C[(j + 1) % len(C)] - C[j - 1]; nl = np.array([-t[1], t[0]])   # left normal
    inside_left = k[p] > 0
    edge = O if np.dot((O[j] - C[j]), nl) * (1 if inside_left else -1) > 0 else I
    gap = cKDTree(edge).query(R[w])[0].min()
    rows.append((s[p], 1 / abs(k[p]), gap))
print(f"{'lap m':>7} {'R m':>6} {'apex gap m':>10}")
for a, r, g in rows: print(f"{a:7.0f} {r:6.0f} {g:10.2f}{'  <-- wide' if g > 1.0 else ''}")
g = np.array([r[2] for r in rows]); print(f"corners {len(rows)}  gap mean {g.mean():.2f}  max {g.max():.2f}  line Rmin {1/np.abs(k).max():.1f} m")

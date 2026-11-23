"""Spike: naive 'hug the inside' line for Canada, same corridor as the optimiser (1 m inset)."""
import json, os, numpy as np
from scipy.ndimage import gaussian_filter1d
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
T = os.path.join(ROOT, "F1_Pipeline_Assets", "tracks")
o = json.load(open(os.path.join(T, "canadian_grand_prix_outline.json")))
R = np.array(json.load(open(os.path.join(T, "canadian_grand_prix_raceline.json")))["raceline"])
O, I = np.array(o["outer"]), np.array(o["inner"])
C = ((O + I) / 2)[::-1]; HW = (np.linalg.norm(O - I, axis=1) / 2)[::-1]
C = np.roll(C, -np.linalg.norm(C - R[0], axis=1).argmin(), 0); HW = np.roll(HW, -np.linalg.norm(((O+I)/2)[::-1] - R[0], axis=1).argmin())
# resample at 2 m
seg = np.linalg.norm(np.diff(np.vstack([C, C[:1]]), axis=0), axis=1); s = np.r_[0, np.cumsum(seg)]
L = s[-1]; ss = np.arange(0, L, 2.0)
Cx = np.interp(ss, s, np.r_[C[:, 0], C[0, 0]]); Cy = np.interp(ss, s, np.r_[C[:, 1], C[0, 1]]); hw = np.interp(ss, s, np.r_[HW, HW[0]])
P = np.c_[Cx, Cy]
def curv(P, sig):
    x = gaussian_filter1d(P[:, 0], sig, mode="wrap"); y = gaussian_filter1d(P[:, 1], sig, mode="wrap")
    dx, dy = np.gradient(x), np.gradient(y); ddx, ddy = np.gradient(dx), np.gradient(dy)
    return (dx * ddy - dy * ddx) / (dx**2 + dy**2) ** 1.5, dx, dy
k, dx, dy = curv(P, 6)
nrm = np.c_[-dy, dx] / np.hypot(dx, dy)[:, None]          # left normal
n = len(ss); corner = np.abs(k) > 1 / 250.0
side = np.zeros(n)
idx = np.where(corner)[0]
for i in range(n):
    if corner[i]: side[i] = np.sign(k[i]); continue
    # distance to previous / next corner point (wrap)
    nxt = idx[np.argmin((idx - i) % n)]; prv = idx[np.argmin((i - idx) % n)]
    side[i] = np.sign(k[nxt]) if (nxt - i) % n <= (i - prv) % n else np.sign(k[prv])
d = gaussian_filter1d(side * (hw - 1.0), 10, mode="wrap")
line = P + d[:, None] * nrm
json.dump({"raceline": line.tolist()}, open(os.path.join(os.path.dirname(__file__), "canada_inside_line.json"), "w"))
print("inside line pts", len(line), "len", L)

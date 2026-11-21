"""Direction + chirality + S/F from the 2024 Q position trace (API x/y used ONLY for S/F/direction, per user rule).
Similarity fit (with reflection) of the API lap shape onto the outline centreline over all circular shifts x both directions."""
import json, numpy as np
N = 600
P = json.load(open("cache/vegas/path_samples.json")); P = [r for r in P if r["drv"] == 63]
a = np.array([[r["x"], r["y"]] for r in sorted(P, key=lambda r: r["t"])], float)
def resample(p, closed):
    q = np.vstack([p, p[:1]]) if closed else p
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]
    u = np.linspace(0, s[-1], N, endpoint=False)
    return np.c_[np.interp(u, s, q[:, 0]), np.interp(u, s, q[:, 1])], s[-1]
A, La = resample(a, False)
o = json.load(open("cache/vegas/outline_orig.json")); c = (np.array(o["outer"]) + np.array(o["inner"])) / 2
C, Lc = resample(c, True)
def proc(X, Y, reflect):            # fit Y ~ s*R*X + t ; return rms
    X0, Y0 = X - X.mean(0), Y - Y.mean(0)
    U, S, Vt = np.linalg.svd(X0.T @ Y0); d = np.sign(np.linalg.det(U @ Vt))
    D = np.diag([1, d if not reflect else -d]) if True else None
    R = U @ D @ Vt; s = np.trace(np.diag(S) @ D) / (X0 ** 2).sum()
    return np.sqrt((((s * X0 @ R) - Y0) ** 2).sum(1).mean())
best = []
for dirn in (1, -1):
    Cd = C[::dirn]
    for refl in (False, True):
        res = [(proc(A, np.roll(Cd, -k, axis=0), refl), k) for k in range(0, N, 2)]
        r, k = min(res); best.append((r, dirn, refl, k))
        print(f"dir {'as-outline' if dirn == 1 else 'reversed'} reflect={refl}: rms {r:.1f} m at shift {k}")
r, dirn, refl, k = min(best)
idx = int(round((k if dirn == 1 else (-k) % N) / N * len(c))) % len(c)
print(f"BEST rms {r:.1f} m: drive {'outline order (CCW as built)' if dirn == 1 else 'REVERSED'}, mirrored-svg={refl}, S/F at outline index {idx}")
json.dump(dict(dirn=dirn, reflect=refl, sf_index=idx, rms_m=r), open("cache/vegas/sf_fit.json", "w"))

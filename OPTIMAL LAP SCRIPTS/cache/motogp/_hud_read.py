"""Stage 2: glyph clusters (labelled by eye from probe/clusters.png) -> speed / lean time series.
  python -I _hud_read.py  -> hud_trace.csv (t_video, speed_kmh, lean_deg; NaN where unreadable)"""
import numpy as np, pandas as pd
LABEL = {1: 4, 2: 1, 3: 8, 4: 7, 5: 5, 6: 0, 7: 2, 8: 6, 9: 3, 10: 3, 11: 2, 12: 5, 13: 4, 14: 8, 15: 1, 16: 9,
         18: 5, 19: 9, 20: 0, 23: 7}                     # clusters 0, 17, 21, 22 = background junk
d0 = np.load("glyphs_v1.npz"); lab0 = np.load("glyph_clusters.npy"); d = np.load("glyphs.npz")
G0 = d0["g"].reshape(len(lab0), -1).astype(float) / 255
T = {c: G0[lab0 == c].mean(0) for c in LABEL}
G = d["g"].reshape(len(d["g"]), -1).astype(float) / 255
digit = np.full(len(G), -1); dist = np.zeros(len(G))
for i, g in enumerate(G):
    c, e = min(((c, np.mean((g - t) ** 2)) for c, t in T.items()), key=lambda q: q[1])
    digit[i], dist[i] = LABEL[c], e
ok = dist < 0.06
rows = {}
for t in np.unique(d["t"]):
    rec = {}
    for kind, name, nmin, nmax in ((0, "speed_kmh", 2, 3), (1, "lean_deg", 1, 2)):
        m = (d["t"] == t) & (d["kind"] == kind)
        xs, ds, good = d["x"][m], digit[m], ok[m]
        o = np.argsort(xs); xs, ds, good = xs[o], ds[o], good[o]
        rec[name] = float("".join(map(str, ds))) if nmin <= len(ds) <= nmax and good.all() else np.nan
        if kind == 0 and len(ds) == 2 and not (50 <= xs[0] <= 80):      # 3-digit speed with a digit lost
            rec[name] = np.nan
    if np.isnan(rec["lean_deg"]):                                  # red (>= ~55 deg) readout
        m = (d["t"] == t) & (d["kind"] == 2)
        xs, ds, good = d["x"][m], digit[m], ok[m]; o = np.argsort(xs)
        if len(ds) == 2 and good.all():
            v = float("".join(map(str, ds[o])))
            rec["lean_deg"] = v if 50 <= v <= 70 else np.nan
    rows[t] = rec
df = pd.DataFrame.from_dict(rows, orient="index"); df.index.name = "t_video"
df.to_csv("hud_trace_raw.csv")
print(df.describe().round(1)); print("readable speed", df.speed_kmh.notna().mean().round(3), "lean", df.lean_deg.notna().mean().round(3))

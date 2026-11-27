"""Quasi-steady-state MotoGP lap simulator (point mass, g-g-v envelope) on a fixed line.

Longitudinal limits are MEASURED from the real onboard trace (bike_long_fit.json, _bike_fit_long.py):
  drive  a = min(A_W, P_M / v) * e - K v^2       brake  a = -(B_T * e + KB v^2)
Lateral: a_y <= AY (no downforce on a bike -> speed-independent), AY fitted to the trace's corner minima.
Combined: superellipse e = (1 - (a_y / AY)^QE)^(1/QE) scales the TYRE part only (drag always acts);
QE fitted (2 = car-like ellipse; a leaned bike on the tyre shoulder is closer to a diamond, QE ~1).
Lean (for checking against the HUD) = atan(a_y / g).

  import bike_sim as BS; r = BS.simulate(rl_xy, BS.load_params())     # r: s, v, t, ay, lean, lap
  python -I bike_sim.py <raceline.json> <out.csv> [--ay 15.0]          # CSV in the renderer's telemetry schema
"""
import json, math, os, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
G = 9.81


def load_params(ay=None, ay_map=None):
    p = json.load(open(os.path.join(HERE, "bike_long_fit.json")))
    fp = os.path.join(HERE, "bike_lat_fit.json")
    lat = json.load(open(fp)) if os.path.exists(fp) else {}
    p["AY"] = ay if ay is not None else lat.get("AY", 15.0)
    p["AY_MAP"] = ay_map if ay_map is not None else lat.get("AY_MAP", [])
    return p


def arc_kappa(rl):
    rl = np.asarray(rl, float)[:, :2]
    d = np.roll(rl, -1, 0) - rl; ds = np.linalg.norm(d, axis=1)
    s = np.concatenate([[0.0], np.cumsum(ds)])[:-1]; L = float(ds.sum())
    x, y = rl[:, 0], rl[:, 1]
    h = np.maximum(ds, 1e-6)
    dx = (np.roll(x, -1) - np.roll(x, 1)) / (h + np.roll(h, 1)); dy = (np.roll(y, -1) - np.roll(y, 1)) / (h + np.roll(h, 1))
    ddx = (np.roll(x, -1) - 2 * x + np.roll(x, 1)) / (h * np.roll(h, 1)); ddy = (np.roll(y, -1) - 2 * y + np.roll(y, 1)) / (h * np.roll(h, 1))
    k = (dx * ddy - dy * ddx) / np.maximum((dx * dx + dy * dy) ** 1.5, 1e-9)
    w = 5; k = np.convolve(np.pad(k, w, mode="wrap"), np.ones(2 * w + 1) / (2 * w + 1), "valid")   # ~10 m smoothing
    return s, ds, k, L


def simulate(rl, p):
    s, ds, k, L = arc_kappa(rl)
    n = len(s); ak = np.abs(k) + 1e-9
    AY = np.full(n, p["AY"])
    for a0, a1, f in p.get("AY_MAP", []):                 # per-corner grip factors (fitted, bounded)
        AY[(s >= a0) & (s < a1)] *= f
    vmax = np.sqrt(AY / ak)
    vtop = (p["P_M"] / p["K"]) ** (1 / 3)
    vmax = np.minimum(vmax, vtop)
    QE = p.get("QE", 2.0)                                   # g-g shape: 2 = ellipse, 1 = diamond (bike at lean)
    def e_of(v, i):
        r = min(v * v * ak[i] / AY[i], 1.0)
        return max(1.0 - r ** QE, 0.0) ** (1.0 / QE)
    def drive(v, i):
        return min(p["A_W"], p["P_M"] / max(v, 1.0)) * e_of(v, i) - p["K"] * v * v
    def brake(v, i):
        return p["B_T"] * e_of(v, i) + p.get("KB", p["K"]) * v * v
    v = vmax.copy()
    i0 = int(np.argmin(vmax))                               # start the passes at the slowest point (closed loop)
    for _ in range(2):
        for q in range(1, n + 1):                           # forward (acceleration-limited)
            i, j = (i0 + q - 1) % n, (i0 + q) % n
            v[j] = min(v[j], math.sqrt(max(v[i] ** 2 + 2 * drive(v[i], i) * ds[i], 0.0)))
        for q in range(1, n + 1):                           # backward (braking-limited)
            j, i = (i0 - q + 1) % n, (i0 - q) % n
            v[i] = min(v[i], math.sqrt(v[j] ** 2 + 2 * brake(v[j], j) * ds[i]))
    dt = ds / np.maximum((v + np.roll(v, -1)) / 2, 1.0)
    t = np.concatenate([[0.0], np.cumsum(dt)])[:-1]
    ay = v * v * k
    return dict(s=s, v=v, t=t, ay=ay, lean=np.degrees(np.arctan(np.abs(ay) / G)), lap=float(dt.sum()), L=L,
                acc=np.gradient(v, t))


def lap_of(rl, p):
    return simulate(rl, p)["lap"]


def write_csv(r, path, fps=30):
    """Telemetry CSV in the renderer's schema (frame,time_s,distance,speed,throttle,brake,gear,rpm,mode)."""
    tt = np.arange(0.0, r["lap"], 1.0 / fps)
    d = np.interp(tt, r["t"], r["s"]); v = np.interp(tt, r["t"], r["v"]) * 3.6
    a = np.interp(tt, r["t"], r["acc"])
    with open(path, "w") as f:
        f.write("frame,time_s,distance,speed,throttle,brake,gear,rpm,lean_deg,mode\n")
        ln = np.interp(tt, r["t"], r["lean"])
        for i, (x, y, z, w, l) in enumerate(zip(tt, d, v, a, ln)):
            br = w < -2.0
            f.write(f"{i},{x:.4f},{y:.3f},{z:.2f},{0 if br else 100},{100 if br else 0},0,0,{l:.1f},{'BRAKING' if br else ''}\n")


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser(); ap.add_argument("raceline"); ap.add_argument("out"); ap.add_argument("--ay", type=float, default=None)
    a = ap.parse_args()
    rl = json.load(open(a.raceline))["raceline"]; p = load_params(a.ay)
    r = simulate(rl, p); write_csv(r, a.out)
    print(f"[bike] lap {r['lap']:.3f}s  L {r['L']:.0f} m  v {r['v'].min()*3.6:.0f}-{r['v'].max()*3.6:.0f} km/h  max lean {r['lean'].max():.0f} deg")

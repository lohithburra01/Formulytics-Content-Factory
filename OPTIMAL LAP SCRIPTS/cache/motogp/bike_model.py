"""MotoGP bike physics model v3 (2026-11-27) - the bike analogue of the F1 car model, used the SAME way:
calibrate the vehicle on real data, then let the min-lap-time line optimiser find the line. The onboard
NEVER shapes the line; it only calibrates the bike's limits (like F1 telemetry calibrates the car).

Quasi-steady-state, single track (Cossalter, "Motorcycle Dynamics" 2nd ed. 2006, ch. 1-2; Lot & Biral 2014,
"A curvilinear abscissa approach for the lap time optimization of racing vehicles", IFAC):
  lateral   : steady turn  tan(phi) = a_y / g  -> a_y <= g tan(PHI_MAX)   (no downforce, speed-independent)
  drive     : a_x <= min(wheelie limit A_W, power P_M / v) * e - drag K v^2
  brake     : a_x >= -(B0 * e + KB v^2)       (stoppie/tyre limit + aero drag)
  combined  : friction ellipse  e = sqrt(1 - (a_y/AY)^2)  (trail-braking at ~38 deg lean is in the real trace)
  roll rate : |d phi / dt| <= RR  - a bike must physically roll from one side to the other; a car has no
              such state. Enforced as a speed limit by iterating the QSS profile (see simulate()).
All parameters UNIFORM over the lap (no per-corner grip factors). Fitted by _fit_bike_model.py -> bike_model_params.json.
"""
import json, math, os
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
G = 9.81
PFILE = os.path.join(HERE, "bike_model_params.json")


def load_params(path=PFILE):
    p = json.load(open(path))
    if os.environ.get("BIKE_RR"): p["RR"] = float(os.environ["BIKE_RR"])   # diagnostics only
    return p


def arc_kappa(rl):
    rl = np.asarray(rl, float)[:, :2]
    d = np.roll(rl, -1, 0) - rl; ds = np.linalg.norm(d, axis=1)
    s = np.concatenate([[0.0], np.cumsum(ds)])[:-1]; L = float(ds.sum())
    x, y = rl[:, 0], rl[:, 1]; h = np.maximum(ds, 1e-6)
    dx = (np.roll(x, -1) - np.roll(x, 1)) / (h + np.roll(h, 1)); dy = (np.roll(y, -1) - np.roll(y, 1)) / (h + np.roll(h, 1))
    ddx = (np.roll(x, -1) - 2 * x + np.roll(x, 1)) / (h * np.roll(h, 1)); ddy = (np.roll(y, -1) - 2 * y + np.roll(y, 1)) / (h * np.roll(h, 1))
    k = (dx * ddy - dy * ddx) / np.maximum((dx * dx + dy * dy) ** 1.5, 1e-9)
    w = 5; k = np.convolve(np.pad(k, w, mode="wrap"), np.ones(2 * w + 1) / (2 * w + 1), "valid")   # ~10 m smoothing
    return s, ds, k, L


def _qss(ds, ak, vcap, p):
    n = len(ds); AY = p["AY"]
    v = vcap.copy()
    def e_of(v, i):
        r = min(v * v * ak[i] / AY, 1.0)
        return math.sqrt(max(1.0 - r * r, 0.0))
    i0 = int(np.argmin(vcap))
    for _ in range(2):
        for q in range(1, n + 1):
            i, j = (i0 + q - 1) % n, (i0 + q) % n
            a = min(p["A_W"], p["P_M"] / max(v[i], 1.0)) * e_of(v[i], i) - p["K"] * v[i] ** 2
            v[j] = min(v[j], math.sqrt(max(v[i] ** 2 + 2 * a * ds[i], 0.0)))
        for q in range(1, n + 1):
            j, i = (i0 - q + 1) % n, (i0 - q) % n
            b = p["B0"] * e_of(v[j], j) + p["KB"] * v[j] ** 2
            v[i] = min(v[i], math.sqrt(v[j] ** 2 + 2 * b * ds[i]))
    return v


def simulate(rl, p, roll_iters=6):
    s, ds, k, L = arc_kappa(rl)
    ak = np.abs(k) + 1e-9
    vcap = np.minimum(np.sqrt(p["AY"] / ak), (p["P_M"] / p["K"]) ** (1 / 3))
    RR = math.radians(p["RR"])
    for _ in range(roll_iters):
        v = _qss(ds, ak, vcap, p)
        phi = np.arctan(v * v * k / G)                       # signed lean
        dphi = np.abs(np.roll(phi, -1) - phi)                # rad per segment
        need = dphi * v / np.maximum(ds, 1e-6)               # rad/s actually demanded
        bad = need > RR * 1.001
        if not bad.any(): break
        # rolling too fast -> that stretch must be taken slower: cap speed so the roll takes RR
        vnew = RR * ds / np.maximum(dphi, 1e-9)
        vcap = vcap.copy(); vcap[bad] = np.minimum(vcap[bad], np.maximum(vnew[bad], 0.9 * v[bad]))
    dt = ds / np.maximum((v + np.roll(v, -1)) / 2, 1.0)
    t = np.concatenate([[0.0], np.cumsum(dt)])[:-1]
    ay = v * v * k
    return dict(s=s, v=v, t=t, ay=ay, lean=np.degrees(np.arctan(np.abs(ay) / G)), lap=float(dt.sum()), L=L,
                roll_rate=np.degrees(need), acc=np.gradient(v, t))


def lap_of(rl, p):
    return simulate(rl, p)["lap"]

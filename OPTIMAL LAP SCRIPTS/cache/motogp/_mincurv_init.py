"""Vehicle-NEUTRAL start for the line optimiser: minimum-curvature line (sum kappa^2 ds) inside the same corridor/knots
(_opt_line_2017 setup, margin 0.3, every 12). Geometry only - no car, no bike, no onboard. -> mincurv_knots.npy"""
import sys, os, json, numpy as np
from scipy.optimize import minimize
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(R, "cache", "era2017")); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _opt_line_2017 as O, bike_model as BM
O.setup(os.path.join(R, "cache/qatar/cbase.json"), os.path.join(R, "cache/qatar/outline_raw.json"), None, None, 0.3, 12)
G = O.G; K = len(G["kidx"]); lo, hi = G["lo"][G["kidx"]], G["hi"][G["kidx"]]
def f(k):
    rl, viol = O.line_of(k); s, ds, kap, L = BM.arc_kappa(rl)
    return float((kap ** 2 * ds).sum()) * 1e3 + 50 * float(viol)
res = minimize(f, np.zeros(K), method="L-BFGS-B", bounds=list(zip(lo, hi)), options=dict(maxiter=5000, maxfun=400000))
print(res.message, "cost", res.fun)
np.save(os.path.join(os.path.dirname(os.path.abspath(__file__)), "mincurv_knots.npy"), res.x)
rl, viol = O.line_of(res.x); json.dump({"raceline": rl.tolist()}, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "mincurv_rl.json"), "w"))
print("viol", viol, "bike lap on min-curv line", round(BM.lap_of(rl, BM.load_params()), 3))

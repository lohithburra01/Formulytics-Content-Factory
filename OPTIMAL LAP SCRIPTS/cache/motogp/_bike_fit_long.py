"""Fit the bike's longitudinal model to every REAL acceleration and braking phase of the onboard trace.
  accel:  a = min(A_W, P_M / v) - K v^2        (A_W wheelie/traction cap, P_M = power/mass, K = drag/mass)
  brake:  a = -(B_T + KB v^2)                  (B_T tyre/stoppie cap; KB = drag + winglet load + engine braking)
Phases: corner minimum -> next maximum (accel) and maximum -> 1.35 x next minimum (straight-line part of braking).
Each phase is integrated from its real start speed and compared to the real v(t). -> bike_long_fit.json"""
import json, numpy as np, pandas as pd
from scipy.signal import find_peaks
from scipy.optimize import least_squares
b = pd.read_csv("bike_pole_trace.csv")
LAP = float(b.time_s.iloc[-1])                     # the lap is periodic: two laps back to back so the
t = np.concatenate([b.time_s.to_numpy(), b.time_s.to_numpy()[1:] + LAP])   # main straight (which wraps
v = np.concatenate([b.speed.to_numpy(), b.speed.to_numpy()[1:]]) / 3.6      # the window edge) is a phase
_lean = np.concatenate([b.lean_deg.to_numpy(), b.lean_deg.to_numpy()[1:]])
mx, _ = find_peaks(v, prominence=4); mn, _ = find_peaks(-v, prominence=4)
acc_ph, brk_ph = [], []
n1 = len(b)                                        # keep phases that START in lap 1 only (no double counting)
lean = _lean
for i in mn:
    j = mx[mx > i]
    if not len(j): continue
    seg = np.arange(i, j[0])                       # start once the bike is (nearly) upright on the exit
    upr = seg[(lean[seg] < 25) & (v[seg] > 1.15 * v[i])]
    if len(upr) and upr[0] < n1 and t[j[0]] - t[upr[0]] > 1.0: acc_ph.append((upr[0], j[0]))
for i in mx:
    j = mn[mn > i]
    if len(j):
        e = i + int(np.argmax(v[i:j[0]] < 1.35 * v[j[0]])) if (v[i:j[0]] < 1.35 * v[j[0]]).any() else j[0]
        if i < n1 and t[e] - t[i] > 0.6: brk_ph.append((i, e))
def integ(i, e, f):
    vv = [v[i]]
    for q in range(i, e):
        dt = t[q + 1] - t[q]; vv.append(max(vv[-1] + f(vv[-1]) * dt, 5.0))
    return np.array(vv)
def resid(p):
    A_W, P_M, K, B_T, KB = p
    r = []
    for i, e in acc_ph: r.append(integ(i, e, lambda x: min(A_W, P_M / max(x, 1)) - K * x * x) - v[i:e + 1])
    for i, e in brk_ph: r.append(integ(i, e, lambda x: -(B_T + KB * x * x)) - v[i:e + 1])
    return np.concatenate(r)
fit = least_squares(resid, [10.0, 900.0, 3e-4, 12.0, 3e-4], bounds=([3, 100, 0, 3, 0], [20, 3000, 2e-3, 25, 3e-3]))
A_W, P_M, K, B_T, KB = fit.x; rms = float(np.sqrt(np.mean(fit.fun ** 2))) * 3.6
print(f"phases: {len(acc_ph)} accel, {len(brk_ph)} brake   rms {rms:.2f} km/h")
print(f"A_W {A_W:.2f} m/s2 ({A_W/9.81:.2f} g)  P/m {P_M:.0f} W/kg  K {K:.2e} 1/m  B_T {B_T:.2f} m/s2 ({B_T/9.81:.2f} g)")
vt = P_M / K; print(f"implied: drag-limited vmax {(vt)**(1/3)*3.6:.0f} km/h; braking at 300 km/h {(B_T+KB*(300/3.6)**2)/9.81:.2f} g, at 150 {(B_T+KB*(150/3.6)**2)/9.81:.2f} g; "
      f"power at ~227 kg bike+rider ~{P_M*227/1000:.0f} kW ({P_M*227/745.7:.0f} hp)")
json.dump(dict(A_W=A_W, P_M=P_M, K=K, B_T=B_T, KB=KB, rms_kmh=rms, n_acc=len(acc_ph), n_brk=len(brk_ph)), open("bike_long_fit.json", "w"), indent=1)

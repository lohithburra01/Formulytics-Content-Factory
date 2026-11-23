"""THROWAWAY SPIKE - 'the circle' format look test (Canada, hairpin section).

Two cars, same 2026 car physics (sim_2026_lap.py, default knobs), different lines:
  A = optimiser racing line   B = naive hug-the-inside line
Each car carries its osculating circle (R = 1/kappa), the radius 'string' to the
circle centre, and a tracking box. Apex circles stay behind as ghosts. No text.
Camera is pre-computed and zero-phase smoothed so nothing ever jerks.

  python cache/circle_format/render_circle_spike.py [--out file.mp4] [--seconds-cap N]
"""
import argparse, json, os, subprocess
import numpy as np, pandas as pd, cv2
from scipy.ndimage import gaussian_filter1d
from scipy.signal import find_peaks

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
W, H, FPS = 1080, 1920, 60
SH = 4; SC = 1 << SH                                  # cv2 sub-pixel shift (smooth motion)
BG = np.array([12, 10, 8], np.uint8)                  # BGR near-black
ROAD = (26, 23, 20); EDGE = (70, 66, 62)
COL = {"A": (255, 214, 90), "B": (90, 120, 255)}      # A cool cyan-gold-ish, B coral (BGR)
COL = {"A": (250, 220, 110), "B": (80, 110, 255)}
D_START, D_END = 2150.0, 3330.0                       # optimal-line distance window (hairpin ~2650)
PULL_S = 5.0                                          # closing pull-out to the whole track


def load_car(tag):
    rl = json.load(open(os.path.join(HERE, f"{tag}_rl.json")))
    P = np.asarray(rl["raceline"], float)[:, :2]
    seg = np.linalg.norm(np.diff(np.vstack([P, P[:1]]), axis=0), axis=1)
    s = np.r_[0, np.cumsum(seg)]
    x = gaussian_filter1d(P[:, 0], 4, mode="wrap"); y = gaussian_filter1d(P[:, 1], 4, mode="wrap")
    dx, dy = np.gradient(x), np.gradient(y); ddx, ddy = np.gradient(dx), np.gradient(dy)
    k = (dx * ddy - dy * ddx) / (dx ** 2 + dy ** 2) ** 1.5
    k = gaussian_filter1d(k, 3, mode="wrap")
    df = pd.read_csv(os.path.join(HERE, f"{tag}.csv"))
    return dict(P=P, s=s, L=s[-1], k=k, t=df.time_s.to_numpy(), d=df.distance.to_numpy(), v=df.speed.to_numpy())


def at(car, dist):
    """position, heading, curvature at arc distance (wrapped)."""
    s, P, L = car["s"], car["P"], car["L"]
    dd = np.mod(dist, L)
    x = np.interp(dd, s, np.r_[P[:, 0], P[0, 0]]); y = np.interp(dd, s, np.r_[P[:, 1], P[0, 1]])
    x2 = np.interp(np.mod(dist + 2, L), s, np.r_[P[:, 0], P[0, 0]]); y2 = np.interp(np.mod(dist + 2, L), s, np.r_[P[:, 1], P[0, 1]])
    k = np.interp(dd, s[:-1], car["k"])
    h = np.arctan2(y2 - y, x2 - x)
    return np.c_[x, y], h, k


def nearest_s(car, p):
    return car["s"][np.argmin(np.linalg.norm(car["P"] - p, axis=1))]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=os.path.join(HERE, "circle_spike_canada_hairpin.mp4"))
    ap.add_argument("--seconds-cap", type=float, default=None)
    a = ap.parse_args()

    out = json.load(open(os.path.join(ROOT, "F1_Pipeline_Assets/tracks/canadian_grand_prix_outline.json")))
    OUT, INN = np.array(out["outer"]), np.array(out["inner"])
    A, B = load_car("opt"), load_car("inside")

    # sync: both cars cross the same track cross-section at clip t=0
    pA0, _, _ = at(A, np.array([D_START])); sB0 = nearest_s(B, pA0[0])
    tA0 = np.interp(D_START, A["d"], A["t"]); tB0 = np.interp(sB0, B["d"], B["t"])
    tA1 = np.interp(D_END, A["d"], A["t"])
    T_run = tA1 - tA0; T = T_run + PULL_S
    if a.seconds_cap: T = min(T, a.seconds_cap)
    n = int(T * FPS); tau = np.arange(n) / FPS
    cars = {}
    for tag, c, t0 in (("A", A, tA0), ("B", B, tB0)):
        dist = np.interp(t0 + tau, c["t"], c["d"])
        p, h, k = at(c, dist)
        cars[tag] = dict(c=c, dist=dist, p=p, h=h, k=k)
        # apexes this car passes in the clip: local minima of R with R < 160 m
        dense = np.arange(dist[0], dist[-1], 1.0)
        _, _, kd = at(c, dense)
        pk, _ = find_peaks(np.abs(kd), height=1 / 160.0, distance=40)
        cars[tag]["apex"] = [(dense[j], kd[j]) for j in pk]

    # ---------------- camera (pre-computed, zero-phase smoothed) ----------------
    pa, pb = cars["A"]["p"], cars["B"]["p"]
    mid = (pa + pb) / 2
    span = np.linalg.norm(pa - pb, axis=1)
    # fit both cars plus the A circle's near part when it is tight
    RA = np.minimum(1 / np.maximum(np.abs(cars["A"]["k"]), 1e-6), 400)
    need = np.maximum(span * 1.25, np.minimum(RA * 2.2, 260)) + 90.0   # metres visible across width
    zoom = W / need
    zoom = np.exp(gaussian_filter1d(np.log(zoom), FPS * 0.9, mode="nearest"))
    cam = np.c_[gaussian_filter1d(mid[:, 0], FPS * 0.5, mode="nearest"), gaussian_filter1d(mid[:, 1], FPS * 0.5, mode="nearest")]
    # closing pull-out: ease to whole-track framing
    allp = np.vstack([OUT, INN]); tc = (allp.max(0) + allp.min(0)) / 2
    zfull = min(W * 0.9 / np.ptp(allp[:, 0]), H * 0.8 / np.ptp(allp[:, 1]))
    i0 = int(T_run * FPS) - int(1.0 * FPS)
    for i in range(max(i0, 0), n):
        u = min(1.0, (i - i0) / (FPS * (PULL_S - 0.5))); e = u * u * (3 - 2 * u)
        zoom[i] = np.exp(np.log(zoom[i]) * (1 - e) + np.log(zfull) * e)
        cam[i] = cam[i] * (1 - e) + tc * e

    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgr24",
                           "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-crf", "16",
                           "-preset", "medium", "-pix_fmt", "yuv420p", a.out], stdin=subprocess.PIPE)

    def w2s(P, i):
        P = np.atleast_2d(P)
        sx = W / 2 + (P[:, 0] - cam[i, 0]) * zoom[i]; sy = H / 2 - (P[:, 1] - cam[i, 1]) * zoom[i]
        return np.round(np.c_[sx, sy] * SC).astype(np.int32)

    def poly(img, pts, col, th=1, closed=False):
        cv2.polylines(img, [pts.reshape(-1, 1, 2)], closed, col, th, cv2.LINE_AA, SH)

    def circle_pts(c, R, ang0, span_ang, m=240):
        a_ = ang0 + np.linspace(-span_ang / 2, span_ang / 2, m)
        return np.c_[c[0] + R * np.cos(a_), c[1] + R * np.sin(a_)]

    def scale(col, f):
        return tuple(int(min(255, x * f)) for x in col)

    ghosts = {"A": [], "B": []}       # (frame_born, centre, R)
    road_poly = np.vstack([OUT, INN[::-1]])
    for i in range(n):
        base = np.empty((H, W, 3), np.uint8); base[:] = BG
        fx = np.zeros((H, W, 3), np.uint8)
        # road
        cv2.fillPoly(base, [w2s(OUT, i).reshape(-1, 1, 2)], ROAD, cv2.LINE_AA, SH)
        cv2.fillPoly(base, [w2s(INN, i).reshape(-1, 1, 2)], tuple(int(x) for x in BG), cv2.LINE_AA, SH)
        poly(base, w2s(OUT, i), EDGE, 2, True); poly(base, w2s(INN, i), EDGE, 2, True)
        diag_m = np.hypot(W, H) / zoom[i]
        for tag in ("B", "A"):
            C = cars[tag]; col = COL[tag]; p = C["p"][i]; k = C["k"][i]; h = C["h"][i]
            # ghost stamps at apexes
            for (sa, ka) in C["apex"]:
                if C["dist"][i] >= sa and not any(abs(g[3] - sa) < 1 for g in ghosts[tag]):
                    pp, hh, _ = at(C["c"], np.array([sa]))
                    nrm = np.array([-np.sin(hh[0]), np.cos(hh[0])])
                    ghosts[tag].append((i, pp[0] + nrm / ka, abs(1 / ka), sa))
            for (fb, gc, gr, _) in ghosts[tag]:
                f = min(1.0, (i - fb) / (FPS * 0.6))
                gl = scale(col, 0.18 + 0.5 * (1 - f))
                poly(fx, w2s(circle_pts(gc, gr, 0, 2 * np.pi, 180), i), gl, 1, True)
            # trail (last 2.5 s), fading
            j0 = max(0, i - int(2.5 * FPS))
            tr = C["p"][j0:i + 1]
            if len(tr) > 2:
                pts = w2s(tr, i); m = len(pts)
                for q in range(0, m - 1, 2):
                    f = (q + 1) / m
                    cv2.line(fx, tuple(pts[q]), tuple(pts[min(q + 2, m - 1)]), scale(col, 0.15 + 0.85 * f ** 2),
                             max(1, int(1 + 3 * f)), cv2.LINE_AA, SH)
            # osculating circle
            R = 1 / max(abs(k), 1e-5); sgn = np.sign(k) if k != 0 else 1.0
            R = min(R, 20000.0)
            nrm = np.array([-np.sin(h), np.cos(h)]) * sgn
            cen = p + nrm * R
            ang0 = np.arctan2(p[1] - cen[1], p[0] - cen[0])
            span_ang = min(2 * np.pi, 2.2 * diag_m / R)
            tight = np.clip((300 - R) / 250, 0, 1)                 # 0 on straights -> 1 in tight corners
            cc = scale(col, 0.45 + 0.55 * tight)
            poly(fx, w2s(circle_pts(cen, R, ang0, span_ang, 360), i), cc, 2 if tight > 0.3 else 1, span_ang >= 2 * np.pi)
            if R < diag_m * 0.8:
                # ticks every 15 deg + centre crosshair + radius string (dashed)
                for t_ in np.arange(0, 2 * np.pi, np.pi / 12):
                    q1 = cen + R * np.array([np.cos(t_), np.sin(t_)]); q2 = cen + R * 0.94 * np.array([np.cos(t_), np.sin(t_)])
                    poly(fx, w2s(np.vstack([q1, q2]), i), scale(cc, 0.8), 1)
                cs = w2s(cen, i)[0]; L_ = 10 * SC
                cv2.line(fx, (cs[0] - L_, cs[1]), (cs[0] + L_, cs[1]), cc, 1, cv2.LINE_AA, SH)
                cv2.line(fx, (cs[0], cs[1] - L_), (cs[0], cs[1] + L_), cc, 1, cv2.LINE_AA, SH)
                segs = np.linspace(0, 1, 25)
                for q in range(0, 24, 2):
                    a1 = p + (cen - p) * segs[q]; a2 = p + (cen - p) * segs[q + 1]
                    poly(fx, w2s(np.vstack([a1, a2]), i), scale(cc, 0.7), 1)
            # car: tracking box (corner brackets) + heading chevron + core dot
            fz = float(np.clip(zoom[i] / zoom[max(i0, 0)], 0.45, 1.0)) if i >= i0 else 1.0
            ps = w2s(p, i)[0]; b = int(26 * SC * fz); e = int(10 * SC * fz)
            for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                cx_, cy_ = ps[0] + sx * b, ps[1] + sy * b
                cv2.line(fx, (cx_, cy_), (cx_ - sx * e, cy_), col, 2, cv2.LINE_AA, SH)
                cv2.line(fx, (cx_, cy_), (cx_, cy_ - sy * e), col, 2, cv2.LINE_AA, SH)
            fwd = np.array([np.cos(h), -np.sin(h)]); lft = np.array([-fwd[1], fwd[0]])
            tri = np.array([ps + fwd * 16 * SC * fz, ps - fwd * 9 * SC * fz + lft * 8 * SC * fz, ps - fwd * 9 * SC * fz - lft * 8 * SC * fz]).astype(np.int32)
            cv2.fillPoly(fx, [tri.reshape(-1, 1, 2)], (255, 255, 255), cv2.LINE_AA, SH)
            cv2.circle(fx, tuple(ps), int(5 * SC * fz), col, -1, cv2.LINE_AA, SH)
        glow = cv2.GaussianBlur(fx, (0, 0), 9)
        frame = cv2.add(cv2.add(base, fx), cv2.addWeighted(glow, 1.2, glow, 0, 0))
        ff.stdin.write(frame.tobytes())
        if i % 120 == 0: print(f"frame {i}/{n}", flush=True)
    ff.stdin.close(); ff.wait()
    print("wrote", a.out, f"{n} frames, {T:.1f} s; A lap-window {T_run:.2f} s; "
          f"B behind at end by {np.interp(tA1 - tA0 + tB0, B['t'], B['d']) - nearest_s(B, cars['A']['p'][int(T_run*FPS)-1]):.0f} m")


if __name__ == "__main__":
    main()

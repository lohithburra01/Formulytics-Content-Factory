"""F1 vs MotoGP 'section chase' video (user spec 2026-11-27).

Camera follows ONLY car B (the F1 car), exactly like dual_lap_video_v3 (same look: heatmap trails, dots,
HUD columns, minimap). Car A (the bike) is NOT run as one continuous lap: at each section start
(--sections, metres of B's lap distance) A re-spawns level with B - A's clock jumps to the time at which A
itself reached that spot (nearest point on A's own line), its trail is cleared, and from then on both run in
real time until the next section. The flow never stops: no cuts, no captions, no section deltas.

Only additions vs v3: an optional small photo above each HUD column (--a-photo / --b-photo, PNG with alpha).
The centre GAP readout is OFF by default (it would reset at every section); --show-gap turns it on.

  python cache/motogp/section_chase_video.py --outline O.json --a-csv bike.csv --a-raceline bike_rl.json
      --b-csv f1.csv --b-raceline f1_rl.json --sections 0,1000,... --out X.mp4 [--frames 300,600]
"""
import argparse, json, math, os, sys
import numpy as np, cv2
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, ROOT); sys.path.insert(0, os.path.join(ROOT, "cache", "era2017"))
import raceline_video as RV
from dual_lap_video import Car, MODE_TXT, fmt_lap

W, H = RV.WIDTH, RV.HEIGHT
CAM_Y = int(H * RV.CAMERA_Y_FRAC)
MAP_X, MAP_Y = W - RV.MAP_SIZE - RV.MAP_X_RIGHT_INSET, 1360
TRAIL_ALPHA = 0.70
TAG_ALPHA = 155
WHITE = (255, 255, 255)
MODE_COL = dict(RV.MODE_COLORS, DRS=(40, 230, 90))
PHOTO_BOX = (220, 110)          # max w, h of each HUD photo (px)
PHOTO_CY = 915                  # photo centre y, just above the column label (y 990)
FADE_S = 0.4                    # bike fade-in after each re-spawn (s)


def dull(c):
    g = sum(c) / 3.0
    return tuple(int(0.55 * (0.6 * ch + 0.4 * g)) + 20 for ch in c)


def load_photo(path):
    if not path:
        return None
    im = Image.open(path).convert("RGBA"); im.thumbnail(PHOTO_BOX, Image.LANCZOS)
    return im


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--outline", required=True)
    ap.add_argument("--a-csv", required=True); ap.add_argument("--a-raceline", required=True)
    ap.add_argument("--a-label", default="MOTOGP"); ap.add_argument("--a-lap", type=float, default=None)
    ap.add_argument("--b-csv", required=True); ap.add_argument("--b-raceline", required=True)
    ap.add_argument("--b-label", default="F1 2026"); ap.add_argument("--b-lap", type=float, default=None)
    ap.add_argument("--a-tag", default="MotoGP"); ap.add_argument("--b-tag", default="F1")
    ap.add_argument("--a-photo", default=None); ap.add_argument("--b-photo", default=None)
    ap.add_argument("--title", default="THE OPTIMAL LAP"); ap.add_argument("--track-name", default="Qatar Grand Prix")
    ap.add_argument("--sections", required=True, help="comma list of B lap distances (m) where A re-spawns")
    ap.add_argument("--zoom", type=float, default=28.0); ap.add_argument("--fps", type=int, default=30)
    ap.add_argument("--tag-size", type=int, default=22); ap.add_argument("--hold-s", type=float, default=2.0)
    ap.add_argument("--show-gap", action="store_true")
    ap.add_argument("--out", required=True)
    ap.add_argument("--frames", default=None, help="debug: comma list of frame indices to PNG")
    a = ap.parse_args()

    data = json.load(open(a.outline))
    outer = RV.smooth_resample_loop(np.array(data["outer"], float), RV.N_VISUAL_POINTS, RV.VISUAL_SMOOTH_S)
    inner = RV.smooth_resample_loop(np.array(data["inner"], float), RV.N_VISUAL_POINTS, RV.VISUAL_SMOOTH_S)
    outer, inner = RV.align_loops(outer, inner)
    ok = RV.compute_kerb_polygons(outer, is_outer=True); ik = RV.compute_kerb_polygons(inner, is_outer=False)

    A = Car(a.a_csv, a.a_raceline, a.a_label, None); B = Car(a.b_csv, a.b_raceline, a.b_label, None)
    A.show = a.a_lap or A.lap; B.show = a.b_lap or B.lap
    A.dull, B.dull = True, False
    A.tag, B.tag = a.a_tag, a.b_tag
    photos = {id(A): load_photo(a.a_photo), id(B): load_photo(a.b_photo)}
    n_frames = int(math.ceil((B.lap + a.hold_s) * a.fps))

    # section schedule: (t_B at section start, A clock at that moment)
    secs = sorted(float(x) for x in a.sections.split(","))
    sched = []
    for s in secs:
        tb = float(np.interp(s, B.d, B.t)) if s > 0 else 0.0
        pb = B.pos(s / B.D)
        j = int(np.argmin(np.linalg.norm(A.rl - pb, axis=1)))          # same spot on the bike's own line
        fa = A.arc[j] / A.L
        ta = float(np.interp(fa * A.D, A.d, A.t)) if s > 0 else 0.0
        sched.append((tb, ta))
    print("[chase] sections (t_F1 -> t_bike):", ", ".join(f"{tb:.2f}->{ta:.2f}" for tb, ta in sched))

    def a_clock(t):
        k = max(i for i, (tb, _) in enumerate(sched) if tb <= t + 1e-9) if t >= sched[0][0] else 0
        tb, ta = sched[k]
        return k, ta + (t - tb)

    v_lo = min(A.v.min(), B.v.min()); v_span = max(max(A.v.max(), B.v.max()) - v_lo, 1e-6)
    def col(car, v):
        c = RV.speed_color_bgr((v - v_lo) / v_span)
        return dull(c) if car.dull else c

    allp = np.vstack([outer, inner])
    scale = (min(W, H * 0.5) / max(np.ptp(allp[:, 0]), np.ptp(allp[:, 1]))) * a.zoom
    rot = math.radians(45.0); c_, s_ = math.cos(rot), math.sin(rot)
    mcx, mcy = (allp[:, 0].max() + allp[:, 0].min()) / 2, (allp[:, 1].max() + allp[:, 1].min()) / 2
    def mrot(p):
        dx, dy = p[0] - mcx, p[1] - mcy
        return dx * c_ - dy * s_, dx * s_ + dy * c_
    R_all = np.array([mrot(p) for p in allp])
    rcx, rcy = (R_all[:, 0].max() + R_all[:, 0].min()) / 2, (R_all[:, 1].max() + R_all[:, 1].min()) / 2
    msc = RV.MAP_SIZE / max(np.ptp(R_all[:, 0]), np.ptp(R_all[:, 1])) * 0.95
    def w2map(p):
        rx, ry = mrot(p)
        return int(MAP_X + RV.MAP_SIZE / 2 + (rx - rcx) * msc), int(MAP_Y + RV.MAP_SIZE / 2 - (ry - rcy) * msc)
    map_o = np.array([w2map(p) for p in outer], np.int32); map_i = np.array([w2map(p) for p in inner], np.int32)

    f_title = RV.load_font(42, True); f_sub = RV.load_font(26, False); f_spd = RV.load_font(64, True)
    f_unit = RV.load_font(24, False); f_lab = RV.load_font(26, True); f_wm = RV.load_font(24, True)
    f_small = RV.load_font(20, False); f_gap = RV.load_font(34, True); f_tag = RV.load_font(a.tag_size, True)

    dbg = set(int(x) for x in a.frames.split(",")) if a.frames else None
    vw = None if dbg else cv2.VideoWriter(a.out, cv2.VideoWriter_fourcc(*"mp4v"), a.fps, (W, H))
    A.trail, B.trail = [], []
    cur_k = -1
    for fr in range(n_frames):
        t = fr / a.fps
        k, ta = a_clock(t)
        if k != cur_k:
            A.trail = []; cur_k = k                                    # bike re-spawns: fresh trail
        fb, vb, mb = B.state(t)
        if ta >= A.lap:                                                # bike wraps past its own S/F
            fa = A.frac_of_t(ta - A.lap)
            va = float(np.interp(ta - A.lap, A.t, A.v)); ma = ""
        else:
            fa, va, ma = A.state(ta)
        pa, pb = A.pos(fa), B.pos(fb)
        for car, p, v in ((A, pa, va), (B, pb, vb)):
            car.trail.append((float(p[0]), float(p[1]), v)); car.trail = car.trail[-RV.DEFAULT_TRAIL:]
        if dbg is not None and fr not in dbg:
            if fr > max(dbg): break
            continue
        cam = pb
        def w2s(p):
            return int(W / 2 + (p[0] - cam[0]) * scale), int(CAM_Y - (p[1] - cam[1]) * scale)
        img = np.zeros((H, W, 3), np.uint8)
        os_ = np.array([w2s(p) for p in outer], np.int32); is_ = np.array([w2s(p) for p in inner], np.int32)
        cv2.fillPoly(img, [os_], RV.TRACK_FILL); cv2.fillPoly(img, [is_], (0, 0, 0))
        for polys in (ok, ik):
            for poly in polys:
                cv2.fillPoly(img, [np.array([w2s(p) for p in poly], np.int32)], RV.KERB_COLOR, cv2.LINE_AA)
        cv2.polylines(img, [os_], True, RV.TRACK_EDGE, RV.EDGE_THICKNESS, cv2.LINE_AA)
        cv2.polylines(img, [is_], True, RV.TRACK_EDGE, RV.EDGE_THICKNESS, cv2.LINE_AA)
        for car, g in ((B, RV.RACELINE_COLOR), (A, (60, 60, 60))):
            cv2.polylines(img, [np.array([w2s(p) for p in car.rl], np.int32)], True, g, 3, cv2.LINE_AA)
        cv2.fillPoly(img, [map_o], RV.TRACK_FILL); cv2.fillPoly(img, [map_i], (0, 0, 0))
        cv2.polylines(img, [map_o], True, (120, 120, 120), 2, cv2.LINE_AA)
        cv2.polylines(img, [map_i], True, (120, 120, 120), 2, cv2.LINE_AA)
        for car, p, v in ((A, pa, va), (B, pb, vb)):
            m = w2map(p); cv2.circle(img, m, 9, col(car, v), -1, cv2.LINE_AA); cv2.circle(img, m, 9, WHITE, 2, cv2.LINE_AA)
        # leader = further along since the last re-spawn; trailing vehicle's trail on top at 70 %
        da = float(np.interp(ta, A.t, A.d)) if ta < A.lap else A.D
        db = float(np.interp(t, B.t, B.d)) if t < B.lap else B.D
        a_ahead = (da - float(np.interp(sched[k][1], A.t, A.d))) > (db - float(np.interp(sched[k][0], B.t, B.d)))
        lead, trail_car = (A, B) if a_ahead else (B, A)
        def draw_trail(dst, car):
            tr = car.trail
            for q in range(len(tr) - 1):
                cv2.line(dst, w2s(tr[q]), w2s(tr[q + 1]), col(car, 0.5 * (tr[q][2] + tr[q + 1][2])),
                         RV.TRAIL_THICKNESS, cv2.LINE_AA)
        # bike fades in over FADE_S after each re-spawn (no pop): draw the scene without it, then with it, blend
        fade = 1.0 if k == 0 else min(1.0, (t - sched[k][0]) / FADE_S)
        st = {id(A): (pa, va), id(B): (pb, vb)}
        def vehicles(dst, with_a):
            order = [c for c in (lead, trail_car) if with_a or c is not A]
            draw_trail(dst, order[0])
            if len(order) > 1:
                ov = dst.copy(); draw_trail(ov, order[1])
                dst = cv2.addWeighted(ov, TRAIL_ALPHA, dst, 1.0 - TRAIL_ALPHA, 0)
            for car in order:
                p, v = st[id(car)]; x, y = w2s(p)
                cv2.circle(dst, (x, y), RV.DOT_RADIUS, col(car, v), -1, cv2.LINE_AA)
                cv2.circle(dst, (x, y), RV.DOT_RADIUS, WHITE, 4, cv2.LINE_AA)
            return dst
        full = vehicles(img.copy(), True)
        img = full if fade >= 1.0 else cv2.addWeighted(full, fade, vehicles(img.copy(), False), 1.0 - fade, 0)
        dots = {car.tag: w2s(st[id(car)][0]) for car in (lead, trail_car)}

        pil = Image.fromarray(cv2.cvtColor(img, cv2.COLOR_BGR2RGB))
        tag_layer = Image.new("RGBA", pil.size, (0, 0, 0, 0)); td = ImageDraw.Draw(tag_layer)
        for tag, (x, y) in dots.items():
            td.text((x + RV.DOT_RADIUS * 0.75, y - RV.DOT_RADIUS * 1.75), tag, font=f_tag, fill=(255, 255, 255, int(TAG_ALPHA * (fade if tag == A.tag else 1.0))))
        pil = Image.alpha_composite(pil.convert("RGBA"), tag_layer)
        for car, x in ((A, W // 4), (B, 3 * W // 4)):
            ph = photos[id(car)]
            if ph is not None:
                pil.alpha_composite(ph, (x - ph.width // 2, PHOTO_CY - ph.height // 2))
        pil = pil.convert("RGB"); dr = ImageDraw.Draw(pil)
        RV.draw_centered(dr, W // 2, RV.TITLE_Y_1, a.title, f_title, WHITE)
        RV.draw_centered(dr, W // 2, RV.TITLE_Y_2, a.track_name.upper(), f_sub, WHITE)
        for car, x, v, m in ((A, W // 4, va, ma), (B, 3 * W // 4, vb, mb)):
            RV.draw_centered(dr, x, 990, car.label, f_lab, WHITE)
            if m:
                RV.draw_centered(dr, x, 1040, MODE_TXT.get(m, m), f_small, MODE_COL.get(m, WHITE))
            RV.draw_centered(dr, x, 1112, f"{int(round(v * 3.6))}", f_spd, WHITE)
            RV.draw_centered(dr, x, 1180, "KM/H", f_unit, WHITE)
            RV.draw_centered(dr, x, 1240, fmt_lap(car.show), f_sub, WHITE)
        if a.show_gap:
            # time the bike still needs to reach the F1 car's current spot (since this section's re-spawn)
            gap = float(np.interp(db - float(np.interp(sched[k][0], B.t, B.d)) + float(np.interp(sched[k][1], A.t, A.d)),
                                A.d, A.t)) - ta
            RV.draw_centered(dr, W // 2, 1112, f"{abs(gap):.2f}s", f_gap, WHITE)
            RV.draw_centered(dr, W // 2, 1160, "GAP", f_small, WHITE)
        RV.draw_centered(dr, W // 2, RV.WATERMARK_Y, RV.WATERMARK_TEXT, f_wm, WHITE)
        out = cv2.cvtColor(np.array(pil), cv2.COLOR_RGB2BGR)
        if dbg is not None:
            cv2.imwrite(f"{os.path.splitext(a.out)[0]}_f{fr:05d}.png", out)
        else:
            vw.write(out)
            if (fr + 1) % 300 == 0: print(f"  frame {fr + 1}/{n_frames}", flush=True)
    if vw is not None:
        vw.release(); print(f"[chase] saved -> {a.out}  ({n_frames} frames)")


if __name__ == "__main__":
    main()

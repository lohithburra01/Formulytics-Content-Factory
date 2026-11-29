"""OPTIMAL x QUALI - TOP N (3..6 drivers) lap comparison with an F1-broadcast-style timing tower on the left.

Same data, delta engine (hifi_delta_v2 via lap_compare_optimal), road and heatmap trails as optimal_x_quali.py
(the 2-driver duel, untouched). Differences:
  * N drivers (default TOP5 of the session), each on his OWN optimiser line: same recipe command, CdA/CL/margin
    changed very slightly. Direction from the data, as the duel: drivers ranked by cornering character
    (corner-min-speed ratio / top-speed ratio vs P1) and spread evenly from -1 (straight-line car: -drag,
    -downforce, -margin) to +1 (cornering car). All N runs go in parallel; cached per driver afterwards.
  * HUD = timing tower (white text only): position, driver, gap to the current leader (leader row = his
    running lap time). Rows slide to their new place when the order changes.

  python optimal_x_quali_topn.py --track Qatar --year 2026 --session Q --drivers TOP5 --zoom 28
  python optimal_x_quali_topn.py ... --mockup 600,1500      (PNG stills only)
"""
import argparse, hashlib, json, os, subprocess, sys
import numpy as np
import cv2
from PIL import Image, ImageDraw
from scipy.interpolate import interp1d

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import optimal_x_quali as OX
import character_lines as CL
LCO, OL, RV = OX.LCO, OX.OL, OX.RV
WIDTH, HEIGHT, WHITE = OX.WIDTH, OX.HEIGHT, OX.WHITE

HUE_STEP_DEG = 7.0       # P(k+1)'s heatmap = ramp rotated k*7 deg (the duel used 10 for P2)
SWAP_FRAMES = 12         # row slide length (as the duel's name exchange)
SWAP_HYST_M = 0.5        # an overtake only counts once the car is this far ahead (no flicker when level)
WORKERS = 6              # per optimiser run
PARALLEL = 2             # optimiser runs at once

# tower geometry: centred under the camera car, in the duel's gap-counter slot (lap-comparison look, no side panel)
TW = 430; TX = (WIDTH - TW) // 2; TY = RV.SPEED_Y - 70
ROW_H, ROW_GAP = 44, 2
ROW_BG = (0, 0, 0, 110)                  # faint: the road and chasing cars stay visible through it
SEP = (255, 255, 255, 40)                # hairline between rows
RING_IN, RING_W, RING_OUT = 3, 4, 3      # dot borders: white / team colour / white (px)


# ------------------------------------------------------------------ data
def load_traces(track, year, session, spec, log=print):
    ses = OX.load_session(year, track, session)
    spec = spec.strip().upper()
    if spec.startswith("TOP"):
        codes = OX.top_n(ses, int(spec[3:] or 5))
    else:
        codes = [c.strip().upper() for c in spec.split(",") if c.strip()]
    log(f"Drivers: {', '.join(codes)}")
    traces = []
    for d in codes:
        tr = OX.clean_trace(ses, d)
        tr['label'], tr['year'], tr['session'] = d, int(year), session
        traces.append(tr); log(f"   {d}: {tr['lap_time']:.3f}s")
    traces.sort(key=lambda tr: tr['lap_time'])        # fastest = P1 = timing reference + camera
    return traces, ses['event']


# ------------------------------------------------------------------ one optimiser line per driver
def per_driver_lines(recipe, traces, log=print):
    opt, ref = recipe['optimiser'], traces[0]
    score = {tr['label']: 1.0 for tr in traces}
    for tr in traces[1:]:
        ch = CL.character(ref, tr); score[tr['label']] = ch['min_ratio'] / ch['top_ratio']
    ranked = sorted(score, key=score.get)              # straight-line car first ... cornering car last
    sgn = dict(zip(ranked, np.linspace(-1.0, 1.0, len(ranked))))
    cdir = os.path.join(HERE, "lines", recipe['slug'], "per_driver"); os.makedirs(cdir, exist_ok=True)
    jobs, out = [], {}
    for tr in traces:
        u, sg = tr['label'], float(sgn[tr['label']])
        cda = opt['cda'] * (1 + sg * CL.D_CDA); cl = opt['cl'] * (1 + sg * CL.D_CL); margin = opt['margin'] + sg * CL.D_MARGIN
        h = hashlib.sha1(open(recipe['raceline'], 'rb').read() +
                         json.dumps([opt, round(cda, 4), round(cl, 4), round(margin, 3)]).encode()).hexdigest()[:10]
        stem = os.path.join(cdir, f"{u}_{h}")
        log(f"[lines] {u}: character x{score[u]:.4f} -> s {sg:+.2f}: CdA {cda:.4f}, CL {cl:.4f}, margin {margin:.3f}")
        if not os.path.exists(stem + "_rl.json"):
            jobs.append((u, stem, cda, cl, margin))
        out[u] = (stem, cda, cl, margin)
    # at most PARALLEL runs at once, starts staggered: 5 simultaneous launches hung at startup on 2026-11-29
    import time
    running = []
    while jobs or running:
        while jobs and len(running) < PARALLEL:
            u, stem, cda, cl, margin = jobs.pop(0)
            log(f"[lines] {u}: optimiser run ({WORKERS} workers) -> {stem}.log")
            running.append((u, stem, OL._launch(opt, 1, cda, cl, margin, stem, WORKERS)))
            time.sleep(20)
        for item in list(running):
            u, stem, p = item
            if p.poll() is not None:
                running.remove(item)
                if p.returncode != 0 or not os.path.exists(stem + "_rl.json"):
                    raise SystemExit(f"optimiser failed for {u}, see {stem}.log")
                log(f"[lines] {u}: done")
        time.sleep(5)
    paths = {}
    for u, (stem, cda, cl, margin) in out.items():
        pts = np.array(json.load(open(stem + "_rl.json"))['raceline'], float)
        if opt.get('mirror'):
            pts = pts * [-1.0, 1.0]
        json.dump({"raceline": pts.tolist(), "cda": cda, "cl": cl, "margin": margin}, open(stem + "_line.json", "w"))
        paths[u] = stem + "_line.json"
    return paths


# ------------------------------------------------------------------ tower
def fmt_laptime(t):
    m = int(t // 60); return f"{m}:{t - 60 * m:06.3f}"


def draw_fixed(d, x_right, cy, txt, font, cell):
    """Right-aligned text with every character in a fixed-width cell (tabular figures): no jitter as digits change."""
    x = x_right - cell * len(txt)
    for ch in txt:
        w = cell * (0.5 if ch in ".:" else 1.0)
        d.text((x + w / 2, cy), ch, font=font, fill=WHITE, anchor="mm"); x += w


def draw_tower(img, F, rows):
    """rows = [(y, pos, code, gap_text)]; y = animated row top. White text only, faint rows, no side panel."""
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    cell = d.textbbox((0, 0), "0", font=F['gap'])[2] + 1
    for y, pos, code, gap in sorted(rows, key=lambda r: -r[0]):        # upper rows painted last (on top while sliding)
        d.rectangle([TX, y, TX + TW, y + ROW_H], fill=ROW_BG)
        d.line([TX + 12, y + ROW_H, TX + TW - 12, y + ROW_H], fill=SEP, width=1)
        cy = y + ROW_H / 2
        d.text((TX + 34, cy), str(pos), font=F['pos'], fill=WHITE, anchor="mm")
        d.text((TX + 70, cy), code, font=F['code'], fill=WHITE, anchor="lm")
        if gap[0] == "+":
            draw_fixed(d, TX + TW - 18, cy, gap, F['gap'], cell)
        else:
            d.text((TX + TW - 18, cy), gap, font=F['lead'], fill=WHITE, anchor="rm")
    img.alpha_composite(lay)


DOT_STYLE = os.environ.get("DOT_STYLE", "halostripe")   # user pick 2026-11-29: glow (5) + tag stripe (6)


def draw_dot(frame, c, heat, team, style):
    """All styles keep the duel dot's outer size (radius DOT_RADIUS + 2)."""
    R = RV.DOT_RADIUS + 2; A = cv2.LINE_AA
    if style == "plain":            # the duel dot
        cv2.circle(frame, c, RV.DOT_RADIUS, heat, -1, A); cv2.circle(frame, c, RV.DOT_RADIUS, WHITE, 4, A)
    elif style == "teamfill":       # solid team colour, white edge
        cv2.circle(frame, c, R, WHITE, -1, A); cv2.circle(frame, c, R - 4, team, -1, A)
    elif style == "teamborder":     # heat centre, thick team edge, no white
        cv2.circle(frame, c, R, team, -1, A); cv2.circle(frame, c, R - 7, heat, -1, A)
    elif style in ("halo", "halostripe"):   # duel dot + soft team-colour glow around it
        r2 = R + 22; x0, y0 = c[0] - r2, c[1] - r2
        if x0 >= 0 and y0 >= 0 and x0 + 2 * r2 < frame.shape[1] and y0 + 2 * r2 < frame.shape[0]:
            g = np.zeros((2 * r2, 2 * r2), np.float32); cv2.circle(g, (r2, r2), R + 6, 1.0, -1)
            g = cv2.GaussianBlur(g, (0, 0), 8) * 0.9
            roi = frame[y0:y0 + 2 * r2, x0:x0 + 2 * r2].astype(np.float32)
            roi = roi * (1 - g[..., None]) + np.array(team, np.float32) * g[..., None]
            frame[y0:y0 + 2 * r2, x0:x0 + 2 * r2] = roi.astype(np.uint8)
        draw_dot(frame, c, heat, team, "plain")
    elif style == "codedot":        # black disc, team ring, driver code drawn inside (PIL pass)
        cv2.circle(frame, c, R, team, -1, A); cv2.circle(frame, c, R - 4, (0, 0, 0), -1, A)
    elif style == "tagstripe":      # duel dot; identity on the name tag's stripe
        draw_dot(frame, c, heat, team, "plain")
    else:                           # "triple": white | team | white | heat
        cv2.circle(frame, c, R, WHITE, -1, A); cv2.circle(frame, c, R - RING_OUT, team, -1, A)
        cv2.circle(frame, c, R - RING_OUT - RING_W, WHITE, -1, A)
        cv2.circle(frame, c, R - RING_OUT - RING_W - RING_IN, heat, -1, A)


def ring_colours(uids):
    """Team colour per driver (team-mates share it, as on TV)."""
    return {u: LCO.team_bgr(u) for u in uids}


def _ease(a):
    a = min(max(a, 0.0), 1.0); return a * a * (3 - 2 * a)


# ------------------------------------------------------------------ render
def render(traces, outline_path, line_paths, out_path, title1, title2, header, zoom=28.0, trail_frames=60, fps=30,
           max_seconds=None, still=None, log=print):
    ref = traces[0]; uids = [tr['label'] for tr in traces]; N = len(uids)
    master_len = ref['dist'][-1]
    tmap, dfun = {}, {}
    for tr in traces:                                  # timing: the notebook's bake() mapping, unchanged
        if tr is ref:
            mapped = ref['time']; dfun[tr['label']] = lambda d: 0.0
        else:
            _, fd = LCO.calculate_hifi_delta(ref, tr)
            mapped = ref['time'] + fd
            dfun[tr['label']] = interp1d(ref['dist'], fd, fill_value="extrapolate")
            log(f"[delta] {tr['label']}: final {fd[-1]:+.3f}s (lap time diff {tr['lap_time'] - ref['lap_time']:+.3f}s)")
        tmap[tr['label']] = np.maximum.accumulate(mapped)
    finish = {u: float(tmap[u][-1]) for u in uids}
    total_frames = int((max(finish.values()) + 2.0) * fps)          # hold 2 s on the final classification
    if max_seconds: total_frames = min(total_frames, int(max_seconds * fps))
    spd = {tr['label']: (tr['dist'] * master_len / tr['dist'].max(), tr['speed']) for tr in traces}
    vmin = min(float(tr['speed'].min()) for tr in traces); vspan = max(max(float(tr['speed'].max()) for tr in traces) - vmin, 1e-6)
    hue = {u: i * HUE_STEP_DEG for i, u in enumerate(uids)}

    o = json.load(open(outline_path, encoding="utf-8"))
    outer = RV.smooth_resample_loop(np.array(o["outer"], float), RV.N_VISUAL_POINTS, RV.VISUAL_SMOOTH_S)
    inner = RV.smooth_resample_loop(np.array(o["inner"], float), RV.N_VISUAL_POINTS, RV.VISUAL_SMOOTH_S)
    outer, inner = RV.align_loops(outer, inner)
    kerbs = RV.compute_kerb_polygons(outer, is_outer=True) + RV.compute_kerb_polygons(inner, is_outer=False)
    rails = {u: LCO.LineRail(json.load(open(line_paths[u], encoding="utf-8"))["raceline"]) for u in uids}
    all_pts = np.vstack([outer, inner])
    scale = (min(WIDTH, HEIGHT * 0.5) / max(np.ptp(all_pts[:, 0]), np.ptp(all_pts[:, 1]))) * zoom

    def w2s(P, cam):
        P = np.atleast_2d(P)
        return np.column_stack([WIDTH / 2 + (P[:, 0] - cam[0]) * scale,
                                HEIGHT * RV.CAMERA_Y_FRAC - (P[:, 1] - cam[1]) * scale]).astype(np.int32)

    MAP, MX, MY = RV.MAP_SIZE, WIDTH - RV.MAP_SIZE - RV.MAP_X_RIGHT_INSET, RV.MAP_Y_TOP
    c, s_ = np.cos(np.radians(45)), np.sin(np.radians(45))
    ctr = (all_pts.max(0) + all_pts.min(0)) / 2
    rot = lambda P: np.column_stack([(P[:, 0] - ctr[0]) * c - (P[:, 1] - ctr[1]) * s_,
                                     (P[:, 0] - ctr[0]) * s_ + (P[:, 1] - ctr[1]) * c])
    R = rot(all_pts); rc = (R.max(0) + R.min(0)) / 2; mscale = MAP / max(np.ptp(R[:, 0]), np.ptp(R[:, 1])) * 0.95
    w2map = lambda P: np.column_stack([MX + MAP / 2 + (rot(np.atleast_2d(P))[:, 0] - rc[0]) * mscale,
                                       MY + MAP / 2 - (rot(np.atleast_2d(P))[:, 1] - rc[1]) * mscale]).astype(np.int32)
    map_outer, map_inner = w2map(outer), w2map(inner)
    ring = ring_colours(uids)

    F = dict(title=RV.load_font(42, True), sub=RV.load_font(26, False), car=RV.load_font(20, True),
             wm=RV.load_font(24, True), pos=RV.load_font(24, True), code=RV.load_font(26, True),
             gap=RV.load_font(24, False), lead=RV.load_font(20, True), dotcode=RV.load_font(15, True))

    row_y = lambda i: TY + i * (ROW_H + ROW_GAP)
    trails = {u: [] for u in uids}
    order = list(uids)                                            # start order = classification (all at 0 m)
    anim = {u: (row_y(i), row_y(i), -999) for i, u in enumerate(order)}   # from_y, to_y, start frame
    cur_y = lambda u, f: anim[u][0] + (anim[u][1] - anim[u][0]) * _ease((f - anim[u][2]) / SWAP_FRAMES)
    vw = None if still else cv2.VideoWriter(out_path, cv2.VideoWriter_fourcc(*'mp4v'), fps, (WIDTH, HEIGHT))
    log(f"[render] {total_frames} frames -> {out_path}")
    for f in range(total_frames):
        t = f / fps
        dist = {u: float(np.interp(t, tmap[u], ref['dist'])) for u in uids}
        v = {u: float(np.interp(dist[u], *spd[u])) for u in uids}
        pos = {u: rails[u].at(dist[u] / master_len) for u in uids}
        cam = pos[ref['label']]

        new = list(order)                                         # adjacent swaps with hysteresis
        for _ in range(N):
            for i in range(N - 1):
                if dist[new[i + 1]] - dist[new[i]] > SWAP_HYST_M:
                    new[i], new[i + 1] = new[i + 1], new[i]
        if new != order:
            for i, u in enumerate(new):
                if order.index(u) != i:
                    anim[u] = (cur_y(u, f), row_y(i), f)
            order = new

        draw_order = sorted(uids, key=lambda u: dist[u])
        for u in draw_order:
            trails[u].append((pos[u].copy(), v[u]))
            if len(trails[u]) > trail_frames: trails[u].pop(0)
        if still and f not in still:
            if f > max(still): break
            continue

        frame = np.zeros((HEIGHT, WIDTH, 3), dtype=np.uint8)
        os_, is_ = w2s(outer, cam), w2s(inner, cam)
        cv2.fillPoly(frame, [os_], RV.TRACK_FILL); cv2.fillPoly(frame, [is_], (0, 0, 0))
        for poly in kerbs:
            cv2.fillPoly(frame, [w2s(np.asarray(poly)[:, :2], cam)], RV.KERB_COLOR, lineType=cv2.LINE_AA)
        cv2.polylines(frame, [os_.reshape(-1, 1, 2)], True, RV.TRACK_EDGE, RV.EDGE_THICKNESS, cv2.LINE_AA)
        cv2.polylines(frame, [is_.reshape(-1, 1, 2)], True, RV.TRACK_EDGE, RV.EDGE_THICKNESS, cv2.LINE_AA)
        for u in uids:
            cv2.polylines(frame, [w2s(rails[u].pts, cam).reshape(-1, 1, 2)], True, RV.RACELINE_COLOR, 3, cv2.LINE_AA)
        for u in draw_order:
            if len(trails[u]) > 1:
                S = w2s(np.array([p for p, _ in trails[u]]), cam)
                for k in range(len(S) - 1):
                    col = OX.shifted_heat((0.5 * (trails[u][k][1] + trails[u][k + 1][1]) - vmin) / vspan, hue[u])
                    cv2.line(frame, tuple(map(int, S[k])), tuple(map(int, S[k + 1])), col, RV.TRAIL_THICKNESS, cv2.LINE_AA)

        cv2.fillPoly(frame, [map_outer], RV.TRACK_FILL); cv2.fillPoly(frame, [map_inner], (0, 0, 0))
        cv2.polylines(frame, [map_outer.reshape(-1, 1, 2)], True, (120, 120, 120), 2, cv2.LINE_AA)
        cv2.polylines(frame, [map_inner.reshape(-1, 1, 2)], True, (120, 120, 120), 2, cv2.LINE_AA)
        for u in draw_order:
            col = OX.shifted_heat((v[u] - vmin) / vspan, hue[u])
            sx, sy = w2s(pos[u], cam)[0]; mx, my = w2map(pos[u])[0]
            draw_dot(frame, (int(sx), int(sy)), col, ring[u], DOT_STYLE)
            cv2.circle(frame, (int(mx), int(my)), 12, WHITE, -1, cv2.LINE_AA)
            cv2.circle(frame, (int(mx), int(my)), 10, ring[u], -1, cv2.LINE_AA)
            cv2.circle(frame, (int(mx), int(my)), 7, col, -1, cv2.LINE_AA)

        img = Image.fromarray(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)).convert("RGBA"); draw = ImageDraw.Draw(img)
        RV.draw_centered(draw, WIDTH // 2, RV.TITLE_Y_1, title1, F['title'], WHITE)
        RV.draw_centered(draw, WIDTH // 2, RV.TITLE_Y_2, title2, F['sub'], WHITE)
        placed = []                                               # name tags: stack upwards instead of overlapping
        for u in sorted(uids, key=lambda u: -w2s(pos[u], cam)[0][1]):
            sx, sy = w2s(pos[u], cam)[0]
            bb = draw.textbbox((0, 0), u, font=F['car']); tw, th = bb[2] - bb[0], bb[3] - bb[1]; ly = sy - 55
            hw, hh = tw / 2 + 8, th / 2 + 6
            moved = True
            while moved:
                moved = False
                for (px, py, pw, ph) in placed:
                    if abs(px - sx) < pw + hw + 2 and abs(py - ly) < ph + hh + 2:
                        ly = py - ph - hh - 4; moved = True
            placed.append((sx, ly, hw, hh))
            if DOT_STYLE == "codedot":                              # code sits inside the dot, no tag
                draw.text((sx, sy), u, font=F['dotcode'], fill=WHITE, anchor="mm"); continue
            draw.rectangle([sx - hw, ly - hh, sx + hw, ly + hh], fill=(0, 0, 0))
            if DOT_STYLE in ("tagstripe", "halostripe"):                            # TV-style team stripe on the tag's left edge
                b_, g_, r_ = ring[u]; draw.rectangle([sx - hw, ly - hh, sx - hw + 5, ly + hh], fill=(r_, g_, b_))
            RV.draw_centered(draw, sx, ly, u, F['car'], WHITE)
        RV.draw_centered(draw, WIDTH // 2, row_y(N) + 40, RV.WATERMARK_TEXT, F['wm'], WHITE)

        rows = []                                                 # F1 race-tower convention: interval to the car ahead
        for i, u in enumerate(order):
            if i == 0:
                gap = "INTERVAL"
            else:
                ahead = order[i - 1]
                g = max(0.0, float(dfun[u](dist[u])) - float(dfun[ahead](dist[u])))
                gap = f"+{g:.3f}"
            rows.append((cur_y(u, f), i + 1, u, gap))
        draw_tower(img, F, rows)

        out = img.convert("RGB")
        if still:
            png = f"{os.path.splitext(out_path)[0]}_f{f}.png"; out.save(png); log(f"[mockup] {png}")
            continue
        vw.write(cv2.cvtColor(np.array(out), cv2.COLOR_RGB2BGR))
        if (f + 1) % 300 == 0: log(f"  frame {f + 1}/{total_frames}")
    if vw: vw.release()
    log(f"[render] saved -> {out_path}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--track", default="Qatar"); ap.add_argument("--year", type=int, default=2026)
    ap.add_argument("--session", default="Q"); ap.add_argument("--drivers", default="TOP5")
    ap.add_argument("--zoom", type=float, default=28.0); ap.add_argument("--trail-frames", type=int, default=60)
    ap.add_argument("--fps", type=int, default=30); ap.add_argument("--out", default=None)
    ap.add_argument("--mockup", default=None); ap.add_argument("--max-seconds", type=float, default=None)
    ap.add_argument("--lines-only", action="store_true")
    ap.add_argument("--lines", default=None, help="explicit lines, e.g. RUS=lines/x_rl.json,PIA=OPTIMAL")
    ap.add_argument("--shared-line", action="store_true", help="all cars on the shipped optimal line (no optimiser runs)")
    a = ap.parse_args()
    session = a.session.upper()
    traces, event = load_traces(a.track, a.year, session, a.drivers)
    recipe = OL.load_recipe(event)
    if a.lines:                                       # explicit per-driver lines: no optimiser runs at all
        line_paths = {}
        for item in a.lines.split(","):
            k, v = item.split("=", 1)
            v = v.strip(); v = recipe['raceline'] if v.upper() == "OPTIMAL" else (v if os.path.isabs(v) else os.path.join(HERE, v))
            line_paths[k.strip().upper()] = v
        missing = [tr['label'] for tr in traces if tr['label'] not in line_paths]
        if missing: raise SystemExit(f"--lines has no line for {missing}")
        for u, v in line_paths.items():
            if v.endswith("_rl.json") and not os.path.exists(v.replace("_rl.json", "_line.json")):
                print(f"[lines] {u}: {os.path.basename(v)}")
    else:
        line_paths = (per_driver_lines(recipe, traces) if recipe.get('optimiser') and not a.shared_line
                      else {tr['label']: recipe['raceline'] for tr in traces})
    if a.lines_only:
        return
    title2 = f"{a.year} {OX.SESSION_NAMES.get(session, session)}"
    header = {"Q": "Q3", "SQ": "SQ3"}.get(session, OX.SESSION_NAMES.get(session, session))
    out = a.out or os.path.join(HERE, f"{OL.slug(event)}_{a.year}_{session.lower()}_top{len(traces)}.mp4")
    render(traces, recipe['outline'], line_paths, out, event.upper(), title2, header, zoom=a.zoom,
           trail_frames=a.trail_frames, fps=a.fps, max_seconds=a.max_seconds,
           still=[int(x) for x in a.mockup.split(',')] if a.mockup else None)


if __name__ == "__main__":
    main()

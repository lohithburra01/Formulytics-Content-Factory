"""Read the official MotoGP onboard HUD (speed km/h, lean deg) frame by frame -> digit glyphs.
Stage 1 (this file, --collect): sample 10 Hz, segment digits, save glyph arrays for clustering.
  python -I _hud_extract.py dl_onboard/onboard_pole.mp4 glyphs.npz"""
import sys, numpy as np, cv2
SPD = (800, 925, 1030, 1005)     # x0, y0, x1, y1 full-res
LEAN = (860, 780, 1060, 865)
G = (24, 36)
PITCH = 61                        # digit advance (px)                      # glyph normalised size (w, h)

def mask_speed(c):  # white text
    return (c.min(axis=2) > 205).astype(np.uint8)
def mask_lean(c):   # white / yellow / orange / red-orange text, not the red logo
    b, g, r = c[..., 0].astype(int), c[..., 1].astype(int), c[..., 2].astype(int)
    return ((r > 215) & (g > 95)).astype(np.uint8)
def mask_red(c):    # lean >= ~55 deg is drawn bright red; the Dainese logo behind it is a darker red
    b, g, r = c[..., 0].astype(int), c[..., 1].astype(int), c[..., 2].astype(int)
    return ((r > 225) & (g < 80) & (b < 80)).astype(np.uint8)

def glyphs(m, hmin, hmax):
    n, lab, st, _ = cv2.connectedComponentsWithStats(m, 8)
    out = []
    for i in range(1, n):
        x, y, w, h, a = st[i]
        if hmin <= h <= hmax and 6 <= w and a > 120:
            k = max(1, int(round(w / PITCH)))                    # merged neighbours -> equal split
            for j in range(k):
                xs = x + j * w // k; xe = x + (j + 1) * w // k
                g = (lab[y:y + h, xs:xe] == i).astype(np.uint8) * 255
                out.append((xs, y, cv2.resize(g, G, interpolation=cv2.INTER_AREA)))
    return sorted(out, key=lambda q: q[0])

if __name__ == "__main__":
    cap = cv2.VideoCapture(sys.argv[1]); fps = cap.get(cv2.CAP_PROP_FPS); i = 0
    recs = []
    while True:
        ok, f = cap.read()
        if not ok: break
        if i % 5 == 0:
            x0, y0, x1, y1 = SPD; gs = glyphs(mask_speed(f[y0:y1, x0:x1]), 38, 56)
            X0, Y0, X1, Y1 = LEAN; gl = glyphs(mask_lean(f[Y0:Y1, X0:X1]), 38, 60)
            for k, (x, y, g) in enumerate(gs): recs.append((i / fps, 0, x, y, g))
            for k, (x, y, g) in enumerate(gl): recs.append((i / fps, 1, x, y, g))
            gr = glyphs(mask_red(f[Y0:Y1, X0:X1]), 38, 60)
            for k, (x, y, g) in enumerate(gr): recs.append((i / fps, 2, x, y, g))
        i += 1
    np.savez_compressed(sys.argv[2], t=np.array([r[0] for r in recs]), kind=np.array([r[1] for r in recs]),
                        x=np.array([r[2] for r in recs]), y=np.array([r[3] for r in recs]),
                        g=np.stack([r[4] for r in recs]))
    print("frames", i, "fps", fps, "glyphs", len(recs))

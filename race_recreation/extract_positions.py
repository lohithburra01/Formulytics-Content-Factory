"""Clicks JSON(s) from annotator.html -> 20 Hz positions CSV for the animation.

usage: python extract_positions.py clicks1.json [clicks2.json ...] --track centreline.csv
       --f 1000 --height 1.05 --pitch-deg 1.0 [--width 12] [--out positions.csv]
centreline.csv: x,y[,width] in metres, in driving order (closed loop).
"""
import argparse, csv
import numpy as np

from vidpos.camera import Camera
from vidpos.clicks import load, trajectories
from vidpos.track import Track


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("clicks", nargs="+")
    ap.add_argument("--track", required=True)
    ap.add_argument("--width", type=float, default=12.0)
    ap.add_argument("--f", type=float, required=True, help="focal length, px")
    ap.add_argument("--height", type=float, default=1.05)
    ap.add_argument("--pitch-deg", type=float, default=0.0)
    ap.add_argument("--rate", type=float, default=20)
    ap.add_argument("--out", default="positions.csv")
    a = ap.parse_args(argv)

    pts = np.loadtxt(a.track, delimiter=",", skiprows=1)
    track = Track(pts[:, :2], width=pts[:, 2] if pts.shape[1] > 2 else a.width)
    rows = []
    for path in a.clicks:
        data = load(path)
        cam = Camera(a.f, data.get("width", 1280) / 2, data.get("height", 720) / 2,
                     a.height, np.radians(a.pitch_deg))
        for drv, r in trajectories(data, cam, a.rate, track).items():
            for i in range(len(r["t"])):
                rows.append((drv, path, r["t"][i], r["s"][i], r["fraction"][i], r["x"][i], r["y"][i]))
    with open(a.out, "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["driver", "source", "t_session", "s_m", "fraction", "x_m", "y_m"])
        w.writerows(rows)
    print(f"wrote {len(rows)} rows for {len({r[0] for r in rows})} cars -> {a.out}")


if __name__ == "__main__":
    main()

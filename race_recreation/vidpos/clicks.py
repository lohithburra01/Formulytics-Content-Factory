"""Annotator JSON (clicks) -> per-driver keyframes -> 20 Hz trajectories."""
import json
from collections import defaultdict

import numpy as np
from scipy.interpolate import PchipInterpolator

from .observe import edge_fraction, own_car_pose, other_car_from_wheels
from .fuse import fuse_keyframes


def keyframes_from_clicks(data, camera):
    """Returns {driver: (t[], s[], fraction[])}.

    Own-car s comes from landmark anchors (>= 2), interpolated in time.
    Other cars: fraction from edges on the wheel row (calibration-free),
    s = own s + distance ahead along own heading.
    """
    frames = data["frames"]
    anchors = [(f["t_session"], f["landmark_s"]) for f in frames if f.get("landmark_s") is not None]
    if len(anchors) < 2:
        raise ValueError("need at least 2 landmark frames to place the clip along the lap")
    at, as_ = map(np.array, zip(*sorted(anchors)))
    own_s = PchipInterpolator(at, as_, extrapolate=True)

    kf = defaultdict(list)
    own = data["own_driver"]
    for f in frames:
        t = f["t_session"]
        heading = 0.0
        if len(f.get("own_rows", [])) >= 2:
            pose = own_car_pose(camera, f["own_rows"])
            heading = pose.heading
            kf[own].append((t, float(own_s(t)), pose.fraction))
        for o in f.get("others", []):
            u_mid = (o["wheel_left"][0] + o["wheel_right"][0]) / 2
            frac = edge_fraction(u_mid, o["edge_left"][0], o["edge_right"][0])
            car = other_car_from_wheels(camera, o["wheel_left"], o["wheel_right"])
            along = car.ahead * np.cos(heading) - car.lateral * np.sin(heading)
            kf[o["driver"]].append((t, float(own_s(t)) + along, frac))
    out = {}
    for d, rows in kf.items():
        rows.sort()
        out[d] = tuple(np.array(c) for c in zip(*rows))
    return out


def trajectories(data, camera, rate_hz=20, track=None):
    """{driver: dict(t, s, fraction[, x, y])} sampled at rate_hz."""
    res = {}
    for d, (t, s, f) in keyframes_from_clicks(data, camera).items():
        if len(t) < 2:
            continue
        tt, ss, ff = fuse_keyframes(t, s, f, rate_hz)
        r = dict(t=tt, s=ss, fraction=ff)
        if track is not None:
            xy = np.array([track.to_world(a, b) for a, b in zip(ss, ff)])
            r["x"], r["y"] = xy[:, 0], xy[:, 1]
        res[d] = r
    return res


def load(path):
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)

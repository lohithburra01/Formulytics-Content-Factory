"""End-to-end: synthetic overtake on a straight -> clicks JSON -> trajectories."""
import math
import numpy as np
import pytest

from vidpos.camera import Camera
from vidpos.clicks import trajectories

W = 12.0
cam = Camera(f=1100, cx=960, cy=540, height=0.95, pitch=math.radians(3))


def scene():
    """Own car NOR at fraction 0.35 doing 80 m/s; PIA ahead moving from
    fraction 0.5 to 0.9 (squeezed to the right edge), gap closing 20 -> 8 m."""
    frames = []
    for i, t in enumerate(np.linspace(100.0, 102.0, 5)):
        s_own = 1000 + 80 * (t - 100)
        off = (0.35 - 0.5) * W
        def px(z, y_road):  # road-frame lateral (from centre, right +) -> pixel
            return list(cam.project(z, y_road - off))
        own_rows = [[px(10, -W/2), px(10, W/2)], [px(30, -W/2), px(30, W/2)]]
        gap = 20 - 6 * (t - 100)
        frac = 0.5 + 0.2 * (t - 100)
        yc = (frac - 0.5) * W
        wl, wr = px(gap, yc - 0.8), px(gap, yc + 0.8)
        el, er = px(gap, -W/2), px(gap, W/2)
        f = dict(frame=i, t_session=float(t), own_rows=own_rows,
                 others=[dict(driver="PIA", wheel_left=wl, wheel_right=wr, edge_left=el, edge_right=er)],
                 landmark_s=float(s_own) if i in (0, 4) else None)
        frames.append(f)
    return dict(own_driver="NOR", fps=50, frames=frames)


def test_trajectories_recover_scene():
    tr = trajectories(scene(), cam, rate_hz=20)
    nor, pia = tr["NOR"], tr["PIA"]
    assert np.allclose(nor["fraction"], 0.35, atol=1e-3)
    assert nor["s"][0] == pytest.approx(1000, abs=1e-6)
    assert nor["s"][-1] == pytest.approx(1160, abs=1e-6)
    i = int(np.argmin(np.abs(pia["t"] - 101.0)))
    assert pia["fraction"][i] == pytest.approx(0.7, abs=1e-3)
    assert pia["s"][i] - nor["s"][i] == pytest.approx(14.0, abs=0.05)
    assert pia["fraction"][-1] == pytest.approx(0.9, abs=1e-3)


def test_needs_two_landmarks():
    d = scene()
    for f in d["frames"][1:]:
        f["landmark_s"] = None
    with pytest.raises(ValueError):
        trajectories(d, cam)

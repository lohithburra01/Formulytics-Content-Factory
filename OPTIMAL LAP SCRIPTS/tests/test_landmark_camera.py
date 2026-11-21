import json
import os
import sys

import numpy as np
import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import landmark_camera as LC  # noqa: E402

W, H, CYF, S = 1080, 1920, 0.45, 25.0


def w2s(p, cx, cy):
    return W / 2 + (p[0] - cx) * S, H * CYF - (p[1] - cy) * S


def test_ground_projection_equals_w2s():
    rng = np.random.default_rng(0)
    for _ in range(50):
        cam = rng.uniform(-1000, 1000, 2)
        p = cam + rng.uniform(-40, 40, 2)
        sx, sy = LC.pinhole_project((p[0], p[1], 0.0), cam, S, W, H, CYF, 400.0)
        ex, ey = w2s(p, *cam)
        assert abs(sx - ex) < 1e-9 and abs(sy - ey) < 1e-9


def test_elevated_point_has_parallax():
    cam = (0.0, 0.0)
    sx, sy = LC.pinhole_project((10.0, 4.0, 100.0), cam, S, W, H, CYF, 400.0)
    assert sx - W / 2 == pytest.approx(10.0 * S * 400 / 300)
    assert H * CYF - sy == pytest.approx(4.0 * S * 400 / 300)


def _cams(frames):
    return dict(fps=30, total_frames=len(frames), width=W, height=H, cam_scale=S, cam_y_frac=CYF,
                outline="x_outline.json", frames=[list(f) for f in frames])


def test_visible_frames_partial_overlap():
    # disc radius 60 px at z=0 (hc huge -> no magnification); centre 30 px left of the left edge
    r_m = 60 / S
    centre = (-(W / 2 + 30) / S, 0.0)
    assert LC.visible_frames(_cams([(0.0, 0.0)]), centre, r_m, 0.0, 1e6, margin_px=0) == [0]


def test_visible_frames_far_away_not_visible():
    assert LC.visible_frames(_cams([(0.0, 0.0)]), (5000.0, 0.0), 78.5, 112.0, 400.0) == []


def test_export_rejects_mirror_outline(tmp_path):
    with pytest.raises(ValueError):
        LC.export_cameras(str(tmp_path / "c.json"), [(0, 0)], S, W, H, CYF, 30, "las_vegas_grand_prix_mirror_outline.json")


def test_export_writes_contract(tmp_path):
    p = tmp_path / "c.json"
    LC.export_cameras(str(p), [(1.0, 2.0), (3.0, 4.0)], S, W, H, CYF, 30, "las_vegas_grand_prix_outline.json")
    d = json.load(open(p))
    assert d["total_frames"] == 2 and d["fps"] == 30 and d["frames"][1] == [3.0, 4.0] and d["cam_scale"] == S


def test_eye_yaw_points_at_car_and_zero_vector_keeps_previous():
    assert LC.eye_yaw((0, 0), (0, 10)) == pytest.approx(np.pi / 2)
    assert LC.eye_yaw((5, 5), (5, 5), prev=1.25) == 1.25


def _sphere_on_screen(cam, centre, r, zc, hc):
    """Ground truth: does any sampled point of the (ground-truncated) sphere surface project inside the frame?"""
    u, v = np.meshgrid(np.linspace(0, 2 * np.pi, 120), np.linspace(-np.pi / 2, np.pi / 2, 60))
    x = centre[0] + r * np.cos(v) * np.cos(u); y = centre[1] + r * np.cos(v) * np.sin(u); z = zc + r * np.sin(v)
    m = z >= 0
    for px, py, pz in zip(x[m], y[m], z[m]):
        sx, sy = LC.pinhole_project((px, py, pz), cam, S, W, H, CYF, 400.0)
        if 0 <= sx <= W and 0 <= sy <= H:
            return True
    return False


def test_visible_frames_never_misses_a_partly_visible_sphere():
    # reviewer finding: centre projected at top height overshot the equator silhouette -> pop-in frames
    frames = [(-60.0 - k * 4.0, 0.0) for k in range(40)] + [(0.0, 60.0 + k * 4.0) for k in range(40)]
    cams = _cams(frames)
    got = set(LC.visible_frames(cams, (0.0, 0.0), 78.5, 112.0, 400.0, margin_px=0))
    for i, cam in enumerate(frames):
        if _sphere_on_screen(cam, (0.0, 0.0), 78.5, 33.5, 400.0):
            assert i in got, f"frame {i} shows the sphere but is not rendered"

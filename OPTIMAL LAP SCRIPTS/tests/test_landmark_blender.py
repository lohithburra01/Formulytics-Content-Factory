"""Blender landmark renderer: tracking contract (ground marker lands on the w2s pixel), manifest, transparency.
Runs Blender headless; skipped when blender.exe is not installed."""
import json
import os
import subprocess
import sys

import numpy as np
import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
import landmark_camera as LC  # noqa: E402

BLENDER = r"C:\Program Files\Blender Foundation\Blender 4.5\blender.exe"
pytestmark = pytest.mark.skipif(not os.path.exists(BLENDER), reason="Blender 4.5 not installed")
W, H, CYF, S = 1080, 1920, 0.45, 13.41925


def _run(tmp_path, cams, landmarks, extra):
    cj, lj, out = tmp_path / "cam.json", tmp_path / "lm.json", tmp_path / "out"
    cj.write_text(json.dumps(cams)); lj.write_text(json.dumps(landmarks))
    cmd = [BLENDER, "-b", "--factory-startup", "--python-exit-code", "1", "-P", os.path.join(ROOT, "blender", "landmark_render.py"), "--",
           "--cams", str(cj), "--landmarks", str(lj), "--out", str(out)] + extra
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=600)
    assert r.returncode == 0, r.stdout[-2000:] + r.stderr[-2000:]
    return out


def _cams(frames):
    return dict(fps=30, total_frames=len(frames), width=W, height=H, cam_scale=S, cam_y_frac=CYF,
                outline="las_vegas_grand_prix_outline.json", frames=[list(f) for f in frames])


def _alpha(path):
    import cv2
    img = cv2.imread(str(path), cv2.IMREAD_UNCHANGED)
    assert img is not None and img.shape == (H, W, 4)
    return img[:, :, 3].astype(float) / 255.0


@pytest.mark.parametrize("cam,marker", [((0.0, 0.0), (12.0, 7.0)), ((-492.0, 300.0), (-520.0, 285.0))])
def test_marker_lands_on_w2s_pixel(tmp_path, cam, marker):
    out = _run(tmp_path, _cams([cam]), {"sphere": {"x": 5000, "y": 5000, "diameter_m": 157, "height_m": 112}},
               [f"--marker={marker[0]},{marker[1]}", "--frames", "0:1"])
    a = _alpha(out / "frame_00000.png")
    ys, xs = np.nonzero(a > 0.5)
    assert len(xs) > 20, "marker not rendered"
    ex, ey = W / 2 + (marker[0] - cam[0]) * S, H * CYF - (marker[1] - cam[1]) * S
    assert abs(xs.mean() + 0.5 - ex) <= 1.0 and abs(ys.mean() + 0.5 - ey) <= 1.0, (xs.mean(), ys.mean(), ex, ey)


def test_manifest_matches_visible_frames(tmp_path):
    frames = [(0.0, 0.0), (-300.0, 300.0), (-492.0, 300.0)]
    lm = {"sphere": {"x": -492.9, "y": 422.4, "diameter_m": 157, "height_m": 112}}
    out = _run(tmp_path, _cams(frames), lm, ["--res-pct", "10"])
    man = json.loads((out / "manifest.json").read_text())
    exp = LC.visible_frames(_cams(frames), (-492.9, 422.4), 78.5, 112.0, 400.0)
    assert man["frames"] == exp and man["fps"] == 30 and man["total_frames"] == 3 and man["hc"] == 400.0
    for f in exp:
        assert (out / f"frame_{f:05d}.png").exists()


def test_background_fully_transparent(tmp_path):
    out = _run(tmp_path, _cams([(0.0, 0.0)]), {"sphere": {"x": 5000, "y": 5000, "diameter_m": 157, "height_m": 112}},
               ["--marker", "12.0,7.0", "--frames", "0:1"])
    a = _alpha(out / "frame_00000.png")
    ex, ey = int(W / 2 + 12 * S), int(H * CYF - 7 * S)
    a[ey - 40:ey + 40, ex - 40:ex + 40] = 0
    assert a.max() == 0

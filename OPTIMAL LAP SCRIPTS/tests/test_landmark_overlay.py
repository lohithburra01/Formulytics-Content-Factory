import json
import os
import sys

import cv2
import numpy as np
import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import landmark_overlay as LO  # noqa: E402

H, W = 40, 30


def _dir(tmp_path, frames, fps=30, total=10, write=True, rgba=(255, 255, 255, 128)):
    d = tmp_path / "lm"; d.mkdir()
    (d / "manifest.json").write_text(json.dumps(dict(frames=frames, hc=400.0, fps=fps, total_frames=total)))
    if write:
        for f in frames:
            img = np.zeros((H, W, 4), np.uint8); img[:] = rgba
            cv2.imwrite(str(d / f"frame_{f:05d}.png"), img)
    return str(d)


def test_blend_half_alpha(tmp_path):
    ov = LO.load(_dir(tmp_path, [3]), 30, 10)
    fr = np.zeros((H, W, 3), np.uint8)
    ov.apply(fr, 3)
    assert int(fr[0, 0, 0]) in (127, 128)


def test_noop_outside_manifest(tmp_path):
    ov = LO.load(_dir(tmp_path, [3]), 30, 10)
    fr = np.full((H, W, 3), 7, np.uint8)
    ov.apply(fr, 4)
    assert (fr == 7).all()


def test_missing_png_raises(tmp_path):
    with pytest.raises(FileNotFoundError):
        LO.load(_dir(tmp_path, [3], write=False), 30, 10)


def test_fps_mismatch_raises(tmp_path):
    with pytest.raises(ValueError):
        LO.load(_dir(tmp_path, [3], fps=25), 30, 10)


def test_preview_render_shorter_than_manifest_is_accepted(tmp_path):
    # reviewer finding: PREVIEW (--max-seconds) renders fewer frames than the full-lap export
    ov = LO.load(_dir(tmp_path, [3], total=10), 30, 6)
    fr = np.zeros((H, W, 3), np.uint8); ov.apply(fr, 3)
    assert fr.max() > 0


def test_render_longer_than_manifest_raises(tmp_path):
    with pytest.raises(ValueError):
        LO.load(_dir(tmp_path, [3], total=10), 30, 12)

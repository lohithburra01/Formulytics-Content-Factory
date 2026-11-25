import numpy as np
import pytest

from vidpos.homography import fit_homography, apply
from tests.test_geometry import circle_track


def test_homography_recovers_world_points():
    true = np.array([[0.8, 0.1, 50], [-0.05, 1.2, 20], [2e-4, 5e-4, 1.0]])
    world = np.array([[0, 0], [40, 0], [40, 15], [0, 15], [20, 7], [10, 3]], float)
    img = apply(np.linalg.inv(true), world)
    h = fit_homography(img[:4], world[:4])
    assert np.allclose(apply(h, img), world, atol=1e-6)


def test_track_project_inverts_to_world():
    t = circle_track()
    for s, f in [(100, 0.5), (700, 0.1), (1200, 0.95), (300, -0.2)]:
        s2, f2 = t.project(t.to_world(s, f))
        assert s2 == pytest.approx(s, abs=0.05)
        assert f2 == pytest.approx(f, abs=1e-3)

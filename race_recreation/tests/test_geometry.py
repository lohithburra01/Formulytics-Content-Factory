"""Tests for the onboard-video -> track-position geometry core.

Every test builds a synthetic scene with a known camera and known ground truth,
projects it to pixels (what the user would click), then checks that the
inverse functions recover the truth.
"""
import math

import numpy as np
import pytest

from vidpos.camera import Camera, calibrate_from_straight
from vidpos.observe import (
    edge_fraction,
    own_car_pose,
    other_car_from_wheels,
    distance_from_width,
)
from vidpos.track import Track
from vidpos.fuse import fuse_keyframes

F = 1100.0          # focal length, px (1920x1080 frame)
CX, CY = 960.0, 540.0
H = 0.95            # camera height, m
PITCH = math.radians(3.0)
W_ROAD = 12.0


def cam():
    return Camera(f=F, cx=CX, cy=CY, height=H, pitch=PITCH)


# ---------------------------------------------------------------- camera

def test_project_unproject_roundtrip():
    c = cam()
    for z, y in [(5, 0), (10, -3.2), (30, 4.0), (80, -6.0)]:
        u, v = c.project(z, y)
        z2, y2 = c.unproject(u, v)
        assert z2 == pytest.approx(z, rel=1e-9)
        assert y2 == pytest.approx(y, abs=1e-9)


def test_unproject_above_horizon_raises():
    c = cam()
    with pytest.raises(ValueError):
        c.unproject(CX, c.horizon_v() - 5)


def test_calibrate_from_straight_recovers_height_and_pitch():
    c = cam()
    # user clicks two points on each white line of a straight, 12 m wide, car 1.5 m right of centre
    yl, yr = -W_ROAD / 2 - 1.5, W_ROAD / 2 - 1.5
    left = [c.project(8, yl), c.project(40, yl)]
    right = [c.project(8, yr), c.project(40, yr)]
    est = calibrate_from_straight(left, right, road_width=W_ROAD, f=F, cx=CX, cy=CY)
    assert est.height == pytest.approx(H, rel=1e-6)
    assert est.pitch == pytest.approx(PITCH, abs=1e-9)


# ---------------------------------------------------------------- observe

def test_edge_fraction_is_calibration_free():
    c = cam()
    # car ahead's centre 2 m left of road centre, 25 m ahead
    yl, yr, yc = -6.0, 6.0, -2.0
    ul, v = c.project(25, yl)
    ur, _ = c.project(25, yr)
    uc, _ = c.project(25, yc)
    assert edge_fraction(uc, ul, ur) == pytest.approx((yc - yl) / (yr - yl))


def test_edge_fraction_off_track_goes_outside_unit_interval():
    assert edge_fraction(90, 100, 300) < 0
    assert edge_fraction(310, 100, 300) > 1


def test_own_car_pose_lateral_and_heading():
    c = cam()
    off = 2.5                      # own car 2.5 m right of road centre
    psi = math.radians(4.0)        # car yawed 4 deg left of road direction

    def edges_at(z):
        # road edges in car frame when car is offset and yawed
        out = []
        for y_road in (-W_ROAD / 2, W_ROAD / 2):
            # road point (along=z_road, across=y_road) -> car frame
            dy = y_road - off
            zc = z * math.cos(psi) + dy * math.sin(psi)
            yc = -z * math.sin(psi) + dy * math.cos(psi)
            out.append(c.project(zc, yc))
        return out

    rows = [edges_at(10), edges_at(30)]
    pose = own_car_pose(c, rows)
    assert pose.offset_from_centre == pytest.approx(off, abs=0.05)
    assert pose.heading == pytest.approx(psi, abs=math.radians(0.3))
    assert pose.road_width == pytest.approx(W_ROAD, rel=0.02)
    assert pose.fraction == pytest.approx(0.5 + off / W_ROAD, abs=0.01)


def test_other_car_from_wheel_contacts():
    c = cam()
    z, y = 22.0, -1.8
    half = 0.8                    # rear-wheel contact half-track
    wl = c.project(z, y - half)
    wr = c.project(z, y + half)
    obs = other_car_from_wheels(c, wl, wr)
    assert obs.ahead == pytest.approx(z, rel=1e-6)
    assert obs.lateral == pytest.approx(y, abs=1e-6)


def test_distance_from_apparent_width():
    z = 30.0
    w_px = F * 1.9 / z
    assert distance_from_width(F, w_px, car_width=1.9) == pytest.approx(z)


# ---------------------------------------------------------------- track

def circle_track(r=200.0, w=12.0, n=2000):
    a = np.linspace(0, 2 * math.pi, n, endpoint=False)
    xy = np.c_[r * np.cos(a), r * np.sin(a)]   # counter-clockwise
    return Track(xy, width=w, closed=True)


def test_track_length_and_centre_point():
    t = circle_track()
    assert t.length == pytest.approx(2 * math.pi * 200, rel=1e-4)
    p = t.to_world(0.0, 0.5)
    assert np.allclose(p, [200, 0], atol=1e-6)


def test_track_fraction_maps_left_and_right_edges():
    t = circle_track()
    # driving CCW at angle 0 heading +y: left side is towards the centre (inside)
    left = t.to_world(0.0, 0.0)
    right = t.to_world(0.0, 1.0)
    assert np.linalg.norm(left) == pytest.approx(194.0, abs=1e-3)
    assert np.linalg.norm(right) == pytest.approx(206.0, abs=1e-3)


def test_track_wraps_s():
    t = circle_track()
    assert np.allclose(t.to_world(t.length + 10, 0.5), t.to_world(10, 0.5))


# ---------------------------------------------------------------- fuse

def test_fuse_keyframes_interpolates_monotone_s_and_smooth_fraction():
    kt = np.array([0.0, 0.5, 1.0, 1.5, 2.0])
    ks = 80.0 * kt                       # 80 m/s constant
    kf = np.array([0.2, 0.3, 0.5, 0.7, 0.8])
    t, s, f = fuse_keyframes(kt, ks, kf, rate_hz=20)
    assert len(t) == 41
    assert np.all(np.diff(s) > 0)
    assert s[20] == pytest.approx(80.0, abs=1e-6)
    assert f[0] == pytest.approx(0.2, abs=0.02)
    assert f[-1] == pytest.approx(0.8, abs=0.02)

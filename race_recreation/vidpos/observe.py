"""Measurements from user clicks on one onboard frame."""
from dataclasses import dataclass
import math


def edge_fraction(u, u_left, u_right):
    """Fraction across the road (0 = left edge, 1 = right edge) of pixel column u,
    using edge clicks on the SAME image row. Needs no camera calibration:
    everything on one row is at one depth, so image x is linear in ground y."""
    return (u - u_left) / (u_right - u_left)


@dataclass(frozen=True)
class OwnPose:
    offset_from_centre: float  # m, + = right of road centre
    heading: float             # rad, + = car yawed left of road direction
    road_width: float          # m
    fraction: float            # 0 left edge .. 1 right edge


def own_car_pose(camera, rows) -> OwnPose:
    """rows: two (or more) [(u_left, v), (u_right, v)] edge-click pairs at
    different image rows. Assumes the road is locally straight between them."""
    pts = [(camera.unproject(*l), camera.unproject(*r)) for l, r in rows]
    mids = [((l[0] + r[0]) / 2, (l[1] + r[1]) / 2) for l, r in pts]
    (z1, y1), (z2, y2) = mids[0], mids[-1]
    n = math.hypot(z2 - z1, y2 - y1)
    d = ((z2 - z1) / n, (y2 - y1) / n)
    right = (-d[1], d[0])
    offset = -(z1 * right[0] + y1 * right[1])
    widths = [(r[0] - l[0]) * right[0] + (r[1] - l[1]) * right[1] for l, r in pts]
    w = sum(widths) / len(widths)
    return OwnPose(offset, -math.atan2(d[1], d[0]), w, 0.5 + offset / w)


@dataclass(frozen=True)
class OtherCar:
    ahead: float    # m forward of own camera
    lateral: float  # m right of own camera


def other_car_from_wheels(camera, wheel_left, wheel_right) -> OtherCar:
    """Car in view from its two rear-wheel ground-contact clicks."""
    a = camera.unproject(*wheel_left)
    b = camera.unproject(*wheel_right)
    return OtherCar((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)


def distance_from_width(f, width_px, car_width=1.9):
    """Range to a car from its apparent width (pinhole, ignores pitch)."""
    return f * car_width / width_px

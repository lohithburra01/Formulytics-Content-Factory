"""Pinhole model of a forward-facing onboard camera over flat ground.

Car frame: z forward, y right (metres), ground at height 0, camera at height h,
pitched down by `pitch` radians, zero roll. Image: u right, v down (pixels).
"""
from dataclasses import dataclass
import math


@dataclass(frozen=True)
class Camera:
    f: float          # focal length, px
    cx: float         # principal point, px
    cy: float
    height: float     # m above ground
    pitch: float      # rad, positive = nose of camera down

    def horizon_v(self) -> float:
        return self.cy - self.f * math.tan(self.pitch)

    def project(self, z: float, y: float):
        s, c = math.sin(self.pitch), math.cos(self.pitch)
        zc = z * c + self.height * s
        yc = -z * s + self.height * c
        if zc <= 0:
            raise ValueError("point behind camera")
        return self.cx + self.f * y / zc, self.cy + self.f * yc / zc

    def unproject(self, u: float, v: float):
        """Pixel -> ground point (z ahead, y right) in metres."""
        a = (u - self.cx) / self.f
        b = (v - self.cy) / self.f
        s, c = math.sin(self.pitch), math.cos(self.pitch)
        denom = s + b * c
        if denom <= 1e-9:
            raise ValueError("pixel at or above the horizon")
        t = self.height / denom
        return t * (c - b * s), t * a


def _line_x_at_row(p, q, v):
    (u1, v1), (u2, v2) = p, q
    return u1 + (u2 - u1) * (v - v1) / (v2 - v1)


def _intersect(p1, p2, q1, q2):
    (x1, y1), (x2, y2) = p1, p2
    (x3, y3), (x4, y4) = q1, q2
    d = (x1 - x2) * (y3 - y4) - (y1 - y2) * (x3 - x4)
    if abs(d) < 1e-12:
        raise ValueError("edge lines are parallel in the image")
    a = x1 * y2 - y1 * x2
    b = x3 * y4 - y3 * x4
    return (a * (x3 - x4) - (x1 - x2) * b) / d, (a * (y3 - y4) - (y1 - y2) * b) / d


def calibrate_from_straight(left, right, road_width, f, cx, cy) -> Camera:
    """Camera height and pitch from two clicked points on each white line of a
    straight of known width. Focal length f comes from the lens FOV."""
    _, v_vp = _intersect(left[0], left[1], right[0], right[1])
    pitch = math.atan((cy - v_vp) / f)
    unit = Camera(f, cx, cy, 1.0, pitch)
    v = max(left[0][1], left[1][1], right[0][1], right[1][1])
    pl = unit.unproject(_line_x_at_row(*left, v), v)
    pr = unit.unproject(_line_x_at_row(*right, v), v)
    # road direction from the vanishing point is the same for both lines
    vp_dir = _road_dir(unit, left)
    rn = (-vp_dir[1], vp_dir[0])
    width_unit = (pr[0] - pl[0]) * rn[0] + (pr[1] - pl[1]) * rn[1]
    return Camera(f, cx, cy, road_width / width_unit, pitch)


def _road_dir(camera, line):
    a = camera.unproject(*line[0])
    b = camera.unproject(*line[1])
    dz, dy = b[0] - a[0], b[1] - a[1]
    n = math.hypot(dz, dy)
    return dz / n, dy / n

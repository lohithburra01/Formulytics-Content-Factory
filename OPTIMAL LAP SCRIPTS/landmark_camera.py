"""Camera contract between raceline_video.py (2D, top-down) and Blender (3D landmarks).

The video camera is north-up, translation-only, constant scale:
    sx = W/2 + (x - cam_x) * s        sy = H*cyf - (y - cam_y) * s
A perspective camera at height hc above (cam_x, cam_y), looking straight down, with focal length
f_px = s*hc and principal point (W/2, H*cyf) maps the z=0 plane identically, and gives anything
above the ground true parallax (spec docs/superpowers/specs/2026-11-20-vegas-sphere-3d-design.md).
No bpy import here: used by both the renderer and the Blender script.
"""
from __future__ import annotations

import json
import math


def pinhole_project(p_world, cam_xy, cam_scale, width, height, cam_y_frac, hc):
    """World point (x, y, z) -> screen (sx, sy) px for the down-looking camera at (cam_xy, hc)."""
    x, y, z = p_world
    if z >= hc:
        raise ValueError(f"point z={z} at/above camera height {hc}")
    k = cam_scale * hc / (hc - z)
    return width / 2 + (x - cam_xy[0]) * k, height * cam_y_frac - (y - cam_xy[1]) * k


def blender_intrinsics(cam_scale, width, height, cam_y_frac, hc, sensor_w_mm=36.0):
    """Blender camera settings that reproduce pinhole_project (sensor_fit HORIZONTAL: shifts in units of width)."""
    return dict(lens_mm=cam_scale * hc * sensor_w_mm / width, sensor_w_mm=sensor_w_mm, sensor_fit="HORIZONTAL",
                shift_x=0.0, shift_y=(cam_y_frac - 0.5) * height / width)


def export_cameras(path, frames, cam_scale, width, height, cam_y_frac, fps, outline_path):
    """Write the per-frame camera (= car position) JSON consumed by blender/landmark_render.py."""
    if "_mirror_outline" in str(outline_path):
        raise ValueError("camera export must use the real-orientation outline, not the mirrored sim frame")
    d = dict(fps=int(fps), total_frames=len(frames), width=int(width), height=int(height),
             cam_scale=float(cam_scale), cam_y_frac=float(cam_y_frac), outline=str(outline_path),
             frames=[[float(a), float(b)] for a, b in frames])
    with open(path, "w", encoding="utf-8") as f:
        json.dump(d, f)


def visible_frames(cams, centre_xy, radius_m, top_z, hc, margin_px=8):
    """Frames where the landmark's bounding box [x+-r] x [y+-r] x [0, top_z] projects onto the frame (+margin).
    A pinhole maps the box's convex hull to the hull of its 8 projected corners, so no partly-visible frame is missed."""
    W, H, s, cyf = cams["width"], cams["height"], cams["cam_scale"], cams["cam_y_frac"]
    corners = [(centre_xy[0] + dx, centre_xy[1] + dy, z)
               for dx in (-radius_m, radius_m) for dy in (-radius_m, radius_m) for z in (0.0, top_z)]
    out = []
    for i, cam in enumerate(cams["frames"]):
        pts = [pinhole_project(c, cam, s, W, H, cyf, hc) for c in corners]
        xs, ys = [p[0] for p in pts], [p[1] for p in pts]
        if max(xs) >= -margin_px and min(xs) <= W + margin_px and max(ys) >= -margin_px and min(ys) <= H + margin_px:
            out.append(i)
    return out


def eye_yaw(centre_xy, car_xy, prev=0.0):
    """Heading (rad, world frame, 0 = +x) from the landmark centre to the car; prev when coincident."""
    dx, dy = car_xy[0] - centre_xy[0], car_xy[1] - centre_xy[1]
    if math.hypot(dx, dy) < 1e-6:
        return prev
    return math.atan2(dy, dx)

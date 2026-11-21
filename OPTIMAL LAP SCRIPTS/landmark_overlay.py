"""Composite Blender landmark frames (blender/landmark_render.py) into raceline_video.py's render loop.

DIR/manifest.json {"frames", "hc", "fps", "total_frames"} + DIR/frame_%05d.png (RGBA, straight alpha).
load() checks the frame contract up front so a mismatched export or a missing frame fails before encoding.
"""
from __future__ import annotations

import json
import os

import cv2
import numpy as np


class Overlay:
    def __init__(self, directory, frames):
        self.dir, self.frames = directory, set(frames)

    def apply(self, frame_bgr, f):
        """Alpha-blend landmark frame f onto frame_bgr in place; no-op for frames without a landmark."""
        if f not in self.frames:
            return
        img = cv2.imread(os.path.join(self.dir, f"frame_{f:05d}.png"), cv2.IMREAD_UNCHANGED)
        if img is None or img.shape[:2] != frame_bgr.shape[:2] or img.shape[2] != 4:
            raise ValueError(f"landmark frame {f}: bad image {None if img is None else img.shape}")
        a = img[:, :, 3:4].astype(np.float32) / 255.0
        frame_bgr[:] = np.clip(img[:, :, :3] * a + frame_bgr * (1.0 - a) + 0.5, 0, 255).astype(np.uint8)


def load(directory, fps, total_frames):
    with open(os.path.join(directory, "manifest.json"), encoding="utf-8") as f:
        man = json.load(f)
    # a preview (--max-seconds) may stop early; frame indices still match the full-lap export
    if int(man["fps"]) != int(fps) or int(total_frames) > int(man["total_frames"]):
        raise ValueError(f"landmark frames are for {man['fps']} fps / {man['total_frames']} frames, "
                         f"render is {fps} fps / {total_frames} frames: re-export the camera")
    missing = [f for f in man["frames"] if not os.path.exists(os.path.join(directory, f"frame_{f:05d}.png"))]
    if missing:
        raise FileNotFoundError(f"{len(missing)} landmark frames missing in {directory}, first {missing[0]}")
    print(f"[landmark] {len(man['frames'])} frames from {directory} (hc {man['hc']} m)")
    return Overlay(directory, man["frames"])

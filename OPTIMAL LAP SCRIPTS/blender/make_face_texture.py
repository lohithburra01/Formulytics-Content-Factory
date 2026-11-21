"""Equirectangular texture of the Sphere's yellow emoji face (2 eyes, brows, smirk), centred on the face axis.
u = longitude around the face axis (-180..180 deg, face centre at the image centre), v = latitude (+90 top).
Pupils sit low in the eyes: the face is aimed above the car, so the eyes look down at it.

  python blender/make_face_texture.py [out.png]
"""
import os
import sys

import cv2
import numpy as np

W, H = 4096, 2048
PX = W / 360.0                                     # px per degree (both axes)
YELLOW, WHITE, BLACK = (0, 205, 255), (255, 255, 255), (20, 20, 20)   # BGR


def at(lon, lat):
    return int(round(W / 2 + lon * PX)), int(round(H / 2 - lat * PX))


def main(out):
    img = np.zeros((H, W, 3), np.uint8); img[:] = YELLOW
    aa = cv2.LINE_AA
    for side in (-1, 1):
        ex, ey = 13.0 * side, 4.0
        cv2.ellipse(img, at(ex, ey), (int(6.5 * PX), int(6.0 * PX)), 0, 0, 360, BLACK, -1, aa)      # outline
        cv2.ellipse(img, at(ex, ey), (int(5.8 * PX), int(5.3 * PX)), 0, 0, 360, WHITE, -1, aa)      # eye white
        cv2.circle(img, at(ex, ey - 0.4), int(3.0 * PX), BLACK, -1, aa)                                # pupil, centred like the real Sphere face
        x0, y0 = at(ex - 6.0, 13.0); x1, y1 = at(ex + 6.0, 14.5 if side > 0 else 13.0)
        cv2.line(img, (x0, y0 if side > 0 else y1), (x1, y1 if side > 0 else y0), BLACK, int(1.8 * PX), aa)  # brows
    cv2.ellipse(img, at(1.0, -9.0), (int(3.2 * PX), int(1.4 * PX)), 0, 20, 160, BLACK, int(0.9 * PX), aa)     # smirk
    cv2.imwrite(out, img)
    print(f"[face] wrote {out}")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "sphere_face.png"))

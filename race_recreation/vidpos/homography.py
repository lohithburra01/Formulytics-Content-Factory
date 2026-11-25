"""Broadcast/helicopter shots: image -> track plane via a homography fitted to
4+ clicked track features whose SVG/world positions are known."""
import numpy as np


def fit_homography(img_pts, world_pts):
    """DLT with normalisation. img_pts, world_pts: (N,2), N >= 4."""
    a, b = np.asarray(img_pts, float), np.asarray(world_pts, float)
    if len(a) < 4:
        raise ValueError("need at least 4 point pairs")

    def norm(p):
        m, s = p.mean(0), np.sqrt(2) / np.mean(np.linalg.norm(p - p.mean(0), axis=1))
        return np.array([[s, 0, -s * m[0]], [0, s, -s * m[1]], [0, 0, 1]])

    ta, tb = norm(a), norm(b)
    ah = (ta @ np.c_[a, np.ones(len(a))].T).T
    bh = (tb @ np.c_[b, np.ones(len(b))].T).T
    rows = []
    for (x, y, _), (u, v, _) in zip(ah, bh):
        rows.append([-x, -y, -1, 0, 0, 0, u * x, u * y, u])
        rows.append([0, 0, 0, -x, -y, -1, v * x, v * y, v])
    h = np.linalg.svd(np.array(rows))[2][-1].reshape(3, 3)
    h = np.linalg.inv(tb) @ h @ ta
    return h / h[2, 2]


def apply(h, pts):
    p = np.c_[np.asarray(pts, float), np.ones(len(pts))] @ h.T
    return p[:, :2] / p[:, 2:]

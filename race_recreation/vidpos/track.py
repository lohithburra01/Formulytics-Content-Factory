"""Track as a centreline polyline + width; (s, fraction) -> world xy."""
import numpy as np


class Track:
    def __init__(self, xy, width, closed=True):
        xy = np.asarray(xy, float)
        if closed:
            xy = np.vstack([xy, xy[:1]])
        self.xy = xy
        self.closed = closed
        seg = np.diff(xy, axis=0)
        self.seg_len = np.hypot(seg[:, 0], seg[:, 1])
        self.s = np.r_[0.0, np.cumsum(self.seg_len)]
        self.length = float(self.s[-1])
        tang = seg / self.seg_len[:, None]
        self.left = np.c_[-tang[:, 1], tang[:, 0]]
        w = np.broadcast_to(np.asarray(width, float), (len(xy),)) if np.ndim(width) == 0 \
            else np.r_[np.asarray(width, float), np.asarray(width, float)[:1]] if closed \
            else np.asarray(width, float)
        self.width = np.asarray(w, float)

    def _locate(self, s):
        s = float(s) % self.length if self.closed else float(np.clip(s, 0, self.length))
        i = min(int(np.searchsorted(self.s, s, side="right")) - 1, len(self.seg_len) - 1)
        return i, (s - self.s[i]) / self.seg_len[i]

    def to_world(self, s, fraction):
        """fraction 0 = left edge, 0.5 = centre, 1 = right edge (driving direction)."""
        i, a = self._locate(s)
        c = self.xy[i] + a * (self.xy[i + 1] - self.xy[i])
        w = self.width[i] + a * (self.width[i + 1] - self.width[i])
        return c + (0.5 - fraction) * w * self.left[i]

    def project(self, xy):
        """World point -> (s, fraction). Nearest point on the centreline."""
        p = np.asarray(xy, float)
        a, b = self.xy[:-1], self.xy[1:]
        d = b - a
        t = np.clip(np.einsum("ij,ij->i", p - a, d) / (self.seg_len ** 2), 0, 1)
        foot = a + t[:, None] * d
        i = int(np.argmin(np.linalg.norm(p - foot, axis=1)))
        lat = float(np.dot(p - foot[i], self.left[i]))   # + = left of centre
        w = self.width[i] + t[i] * (self.width[i + 1] - self.width[i])
        return float(self.s[i] + t[i] * self.seg_len[i]), 0.5 - lat / w

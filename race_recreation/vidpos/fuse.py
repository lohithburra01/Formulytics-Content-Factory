"""Keyframes (time, s, fraction) -> evenly sampled trajectory."""
import numpy as np
from scipy.interpolate import PchipInterpolator


def fuse_keyframes(kt, ks, kf, rate_hz=20):
    kt, ks, kf = (np.asarray(a, float) for a in (kt, ks, kf))
    t = np.arange(kt[0], kt[-1] + 1e-9, 1.0 / rate_hz)
    s = PchipInterpolator(kt, ks)(t)          # monotone: no going backwards
    f = PchipInterpolator(kt, kf)(t)          # no overshoot between clicks
    return t, s, f

"""Traveltime metrics: cross-correlation lag and first-break picking."""
from __future__ import annotations

import numpy as np


def xcorr_lag(a, b, dt: float) -> float:
    """Time lag (s) of ``a`` relative to ``b`` by full cross-correlation.

    Positive lag means ``a`` arrives *later* than ``b`` (i.e. a(t) ~ b(t - lag)).
    Sub-sample precision via parabolic interpolation around the correlation
    peak — adequate for the <1% traveltime gates on band-limited wavelets.
    """
    a = np.asarray(a, float).ravel()
    b = np.asarray(b, float).ravel()
    c = np.correlate(a, b, mode="full")
    k = int(np.argmax(c))
    shift = k - (len(b) - 1)
    delta = 0.0
    if 0 < k < len(c) - 1:
        denom = c[k - 1] - 2.0 * c[k] + c[k + 1]
        if denom != 0.0:
            delta = 0.5 * (c[k - 1] - c[k + 1]) / denom
    return (shift + delta) * dt


def first_break(trace, dt: float, frac: float = 0.05) -> float:
    """First time (s) |trace| exceeds ``frac`` of its maximum.

    Linear interpolation to the threshold crossing. A threshold pick is biased
    late by the wavelet onset — use it for causality/arrival checks, and
    ``xcorr_lag`` against a reference for quantitative traveltime gates.
    """
    x = np.abs(np.asarray(trace, float).ravel())
    peak = float(x.max())
    if peak == 0.0:
        return float("nan")
    thr = frac * peak
    idx = int(np.argmax(x >= thr))
    if idx == 0:
        return 0.0
    x0, x1 = x[idx - 1], x[idx]
    fr = (thr - x0) / (x1 - x0) if x1 != x0 else 0.0
    return (idx - 1 + fr) * dt

"""Amplitude metrics: band-limited peak/RMS/spectral ratios."""
from __future__ import annotations

import numpy as np
from scipy.signal import butter, sosfiltfilt


def bandpass(x, dt: float, band, order: int = 4):
    """Zero-phase Butterworth bandpass; ``band`` = (f_lo, f_hi) in Hz."""
    sos = butter(order, band, btype="bandpass", fs=1.0 / dt, output="sos")
    return sosfiltfilt(sos, np.asarray(x, float), axis=-1)


def rms(x) -> float:
    x = np.asarray(x, float).ravel()
    return float(np.sqrt(np.mean(x * x))) if x.size else 0.0


def inband_peak_ratio(a, b, dt: float, band=None) -> float:
    """max|a| / max|b|, optionally after a common bandpass.

    Serves the <5% in-band peak amplitude gate as |ratio - 1|; band-limiting
    keeps out-of-band numerical noise from deciding the comparison.
    """
    if band is not None:
        a, b = bandpass(a, dt, band), bandpass(b, dt, band)
    pb = float(np.max(np.abs(b)))
    return float(np.max(np.abs(a))) / pb if pb else float("inf")


def rms_ratio(a, b) -> float:
    rb = rms(b)
    return rms(a) / rb if rb else float("inf")


def spectral_ratio(a, b, dt: float, band=None) -> float:
    """Ratio of band-mean amplitude spectra (a over b).

    The mean is taken per spectrum before dividing (never a mean of pointwise
    ratios, which explodes at spectral notches).
    """
    a = np.asarray(a, float).ravel()
    b = np.asarray(b, float).ravel()
    freqs = np.fft.rfftfreq(len(b), dt)
    sa, sb = np.abs(np.fft.rfft(a)), np.abs(np.fft.rfft(b))
    if band is not None:
        mask = (freqs >= band[0]) & (freqs <= band[1])
        sa, sb = sa[mask], sb[mask]
    mb = float(np.mean(sb))
    return float(np.mean(sa)) / mb if mb else float("inf")

"""Waveform misfit metrics: NRMS, NCC, and the Kristekova time-frequency
envelope/phase misfits and goodness-of-fit scores.

Pure numpy/scipy by design — this module imports nothing from any research
repository, so it can serve as the *independent* metric implementation for
cross-checks (handbook ch. 01; Manuscript-2 validation plan §4.3). The Morlet
CWT is implemented here directly (scipy removed ``signal.cwt`` in 1.15).
"""
from __future__ import annotations

import numpy as np


def nrms(a, b) -> float:
    """Normalized RMS difference in percent (Kragh & Christie 2002).

    ``200 * rms(a - b) / (rms(a) + rms(b))``: 0 = identical, 200 = anti-equal.
    """
    a = np.asarray(a, float).ravel()
    b = np.asarray(b, float).ravel()
    _rms = lambda x: np.sqrt(np.mean(x * x))  # noqa: E731
    denom = _rms(a) + _rms(b)
    return float(200.0 * _rms(a - b) / denom) if denom else 0.0


def ncc(a, b) -> float:
    """Zero-lag normalized cross-correlation: 1 = same shape+polarity."""
    a = np.asarray(a, float).ravel()
    b = np.asarray(b, float).ravel()
    na, nb = np.linalg.norm(a), np.linalg.norm(b)
    if na == 0.0 or nb == 0.0:
        return 1.0 if na == nb else 0.0
    return float(np.dot(a, b) / (na * nb))


def morlet_cwt(x, dt: float, freqs, w0: float = 6.0):
    """Continuous wavelet transform with an analytic Morlet wavelet.

    Frequency-domain implementation: for each target frequency f the scale is
    ``s = w0 / (2 pi f)`` and the (analytic, positive-frequency) Morlet is
    ``pi^-1/4 exp(-(s w - w0)^2 / 2)``. Absolute normalization is arbitrary
    but identical across signals, which is all the misfit ratios require.
    Returns complex array of shape (len(freqs), len(x)).
    """
    x = np.asarray(x, float).ravel()
    n = x.size
    X = np.fft.fft(x)
    omega = 2.0 * np.pi * np.fft.fftfreq(n, dt)
    out = np.empty((len(freqs), n), dtype=complex)
    for i, f in enumerate(np.asarray(freqs, float)):
        s = w0 / (2.0 * np.pi * f)
        psi_hat = np.pi ** -0.25 * np.exp(-0.5 * (s * omega - w0) ** 2)
        psi_hat[omega <= 0] = 0.0
        out[i] = np.fft.ifft(X * psi_hat)
    return out


def tf_misfit(a, b, dt: float, fband, nf: int = 64, w0: float = 6.0) -> dict:
    """Kristekova time-frequency envelope/phase misfit and goodness-of-fit.

    ``b`` is the REFERENCE signal (Kristekova et al. 2006 eqs.; 2009 GOF
    mapping ``10 * exp(-misfit)``, so 10 = perfect; 8-10 excellent, 6-8 good,
    4-6 fair, <4 poor). Envelope misfit (em) responds to amplitude errors,
    phase misfit (pm) to timing/shape errors — report both; they discriminate
    failure modes a single number cannot.

    Returns {"em", "pm", "eg", "pg"}.
    """
    freqs = np.geomspace(fband[0], fband[1], nf)
    wa = morlet_cwt(a, dt, freqs, w0)
    wb = morlet_cwt(b, dt, freqs, w0)
    ea, eb = np.abs(wa), np.abs(wb)
    denom = float(np.sum(eb * eb))
    if denom == 0.0:
        return {"em": 0.0, "pm": 0.0, "eg": 10.0, "pg": 10.0}
    de = ea - eb
    dp = eb * np.angle(wa * np.conj(wb)) / np.pi
    em = float(np.sqrt(np.sum(de * de) / denom))
    pm = float(np.sqrt(np.sum(dp * dp) / denom))
    return {"em": em, "pm": pm,
            "eg": float(10.0 * np.exp(-em)), "pg": float(10.0 * np.exp(-pm))}

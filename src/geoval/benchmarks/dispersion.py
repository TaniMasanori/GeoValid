"""Surface-wave dispersion references (handbook ch. 07d).

Two anchors:
- ``halfspace_rayleigh_velocity``: dependency-free closed-form root of the
  Rayleigh function for a homogeneous half-space (V_R ~= 0.9194 Vs at
  Poisson's ratio 0.25) — also used to cross-check disba itself.
- ``layered_rayleigh_dispersion``: disba wrap (surf96 family) for layered
  models. SI units in and out; the disba unit convention (km, km/s, g/cm^3,
  periods) is converted here exactly once — a register-row convention that
  must never leak to callers.

If disba is absent, ``BackendUnavailable`` is raised with the install hint;
check scripts convert it to a SKIP status, never a crash.
"""
from __future__ import annotations

import numpy as np
from scipy.optimize import brentq


class BackendUnavailable(RuntimeError):
    """Optional benchmark backend missing — callers report SKIP with reason."""


def rayleigh_function(c: float, vp: float, vs: float) -> float:
    """Rayleigh secular function; its root in (0, vs) is the Rayleigh velocity."""
    return ((2.0 - c**2 / vs**2) ** 2
            - 4.0 * np.sqrt(1.0 - c**2 / vp**2) * np.sqrt(1.0 - c**2 / vs**2))


def halfspace_rayleigh_velocity(vp: float, vs: float) -> float:
    """Exact Rayleigh-wave velocity for a homogeneous half-space (m/s)."""
    if vs <= 0 or vp <= vs:
        raise ValueError(f"need vp > vs > 0, got vp={vp}, vs={vs}")
    return brentq(rayleigh_function, 0.5 * vs, vs * (1.0 - 1e-12), args=(vp, vs))


def layered_rayleigh_dispersion(thickness, vp, vs, rho, freqs, mode: int = 0):
    """Fundamental (or higher) mode Rayleigh phase velocity for a layered model.

    All arguments SI: thickness (m, last layer = half-space, its thickness is
    ignored), vp/vs (m/s), rho (kg/m^3), freqs (Hz). Returns phase velocity
    (m/s) aligned with ``freqs``; frequencies where the mode does not exist
    come back NaN.
    """
    try:
        from disba import PhaseDispersion
    except ImportError as exc:
        raise BackendUnavailable(
            "disba not installed (make install-extras)") from exc

    thickness = np.asarray(thickness, float) / 1000.0     # m -> km
    vp = np.asarray(vp, float) / 1000.0                   # m/s -> km/s
    vs = np.asarray(vs, float) / 1000.0
    rho = np.asarray(rho, float) / 1000.0                 # kg/m^3 -> g/cm^3
    freqs = np.asarray(freqs, float)

    pd = PhaseDispersion(thickness, vp, vs, rho)
    periods = np.sort(1.0 / freqs)
    result = pd(periods, mode=mode, wave="rayleigh")
    # disba drops periods where the mode doesn't exist; re-align on freqs
    out = np.full(freqs.shape, np.nan)
    got = {round(1.0 / p, 9): v * 1000.0                  # km/s -> m/s
           for p, v in zip(result.period, result.velocity)}
    for i, f in enumerate(freqs):
        key = round(f, 9)
        if key in got:
            out[i] = got[key]
    return out

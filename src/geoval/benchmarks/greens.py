"""Homogeneous full-space Green's functions (handbook ch. 07a).

Closed forms from Aki & Richards (2002) ch. 4, implemented in pure numpy and
cross-checked against pyrocko's ``ahfullgreen`` in the extras test suite
("verify the verifier"). Conventions are declared here once and tested:

- The scalar solutions solve  (1/c^2) u_tt - lap(u) = delta(x) s(t),
  with ``s`` the source time function (callable of time in seconds).
- ``offsets`` are source-receiver distances r > 0 in meters.
- Returned traces have shape (nt, nr), matching gather layout elsewhere.
"""
from __future__ import annotations

import numpy as np


def ricker(f0: float, t0: float | None = None):
    """Return a Ricker wavelet callable with peak frequency ``f0`` (Hz).

    ``t0`` defaults to 1.5/f0 so the onset is effectively zero at t=0
    (causality tests rely on this).
    """
    t0 = 1.5 / f0 if t0 is None else t0

    def s(t):
        arg = (np.pi * f0 * (np.asarray(t, float) - t0)) ** 2
        return (1.0 - 2.0 * arg) * np.exp(-arg)

    return s


def acoustic_3d(offsets, t, wavelet, c: float):
    """3D scalar wave equation, point source: u(r,t) = s(t - r/c) / (4 pi r).

    Tests: kinematics (arrival exactly at r/c), spherical 1/r spreading,
    source shape and units. Returns (t, traces(nt, nr), meta).
    """
    t = np.asarray(t, float)
    offsets = np.atleast_1d(np.asarray(offsets, float))
    traces = np.empty((t.size, offsets.size))
    for j, r in enumerate(offsets):
        traces[:, j] = wavelet(t - r / c) / (4.0 * np.pi * r)
    meta = {"solution": "acoustic_3d point source, Aki & Richards ch. 4",
            "c": c, "offsets": offsets.tolist(),
            "convention": "(1/c^2) u_tt - lap(u) = delta(x) s(t)"}
    return t, traces, meta


def acoustic_2d(offsets, t, wavelet, c: float, nxi: int = 400):
    """2D scalar wave equation, line source.

    G_2D = H(t - r/c) / (2 pi sqrt(t^2 - r^2/c^2)); the convolution with s is
    evaluated with the substitution tau = (r/c) cosh(xi), which absorbs the
    integrable singularity at the wavefront:

        u(r,t) = (1/2 pi) \\int_0^{arccosh(ct/r)} s(t - (r/c) cosh xi) dxi

    Tests: kinematics, cylindrical ~1/sqrt(r) spreading, and the algebraic
    tail (2D has no sharp trailing edge — a classic convention trap when
    comparing against 3D intuition).
    """
    t = np.asarray(t, float)
    offsets = np.atleast_1d(np.asarray(offsets, float))
    traces = np.zeros((t.size, offsets.size))
    for j, r in enumerate(offsets):
        tau0 = r / c
        causal = t > tau0
        ximax = np.arccosh(np.clip(t[causal] / tau0, 1.0, None))
        # fixed relative grid: xi = ximax * q, q in [0, 1]
        q = np.linspace(0.0, 1.0, nxi)
        xi = np.outer(ximax, q)
        integrand = wavelet(t[causal, None] - tau0 * np.cosh(xi))
        traces[causal, j] = np.trapezoid(integrand, xi, axis=1) / (2.0 * np.pi)
    meta = {"solution": "acoustic_2d line source via cosh substitution",
            "c": c, "offsets": offsets.tolist(), "nxi": nxi,
            "convention": "(1/c^2) u_tt - lap(u) = delta(x) s(t)"}
    return t, traces, meta


def elastic_3d_force(positions, t, wavelet, vp: float, vs: float, rho: float,
                     force_dir=(0.0, 0.0, 1.0), ntau: int = 200):
    """Displacement from a point force in a homogeneous elastic full space.

    Stokes solution, Aki & Richards (2002) eq. 4.29: near-field (the
    tau-weighted integral between the P and S arrivals) plus far-field P and
    S terms. ``positions`` is (nr, 3) receiver coordinates relative to the
    source; ``force_dir`` the unit force direction. Returns
    (t, traces(nt, nr, 3), meta).

    Tests: P and S kinematics, radiation pattern (gamma products), near-field
    presence, and the i<->j source-receiver symmetry u_i(e_j) == u_j(e_i).
    """
    t = np.asarray(t, float)
    positions = np.atleast_2d(np.asarray(positions, float))
    e = np.asarray(force_dir, float)
    e = e / np.linalg.norm(e)
    traces = np.empty((t.size, positions.shape[0], 3))
    for k, x in enumerate(positions):
        r = float(np.linalg.norm(x))
        gamma = x / r
        # near-field integral I(t) = int_{r/vp}^{r/vs} tau * s(t - tau) dtau
        tau = np.linspace(r / vp, r / vs, ntau)
        integrand = tau[None, :] * wavelet(t[:, None] - tau[None, :])
        near = np.trapezoid(integrand, tau, axis=1)
        s_p = wavelet(t - r / vp)
        s_s = wavelet(t - r / vs)
        gg = np.outer(gamma, gamma)
        coeff_near = (3.0 * gg - np.eye(3)) / r**3
        coeff_p = gg / (vp**2 * r)
        coeff_s = -(gg - np.eye(3)) / (vs**2 * r)
        u = (np.outer(near, coeff_near @ e)
             + np.outer(s_p, coeff_p @ e)
             + np.outer(s_s, coeff_s @ e)) / (4.0 * np.pi * rho)
        traces[:, k, :] = u
    meta = {"solution": "elastic_3d point force (Stokes), Aki & Richards eq. 4.29",
            "vp": vp, "vs": vs, "rho": rho,
            "force_dir": e.tolist(), "ntau": ntau}
    return t, traces, meta

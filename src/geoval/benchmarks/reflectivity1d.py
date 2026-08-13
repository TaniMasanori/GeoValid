"""1D normal-incidence layered reflectivity on a Goupillaud medium (ch. 07c).

Exact discrete-time simulation of down/up-going waves through equal-traveltime
cells: all primaries, all internal and surface multiples, and transmission
losses, with no approximation beyond the Goupillaud resampling itself.
Sufficient to gate interface two-way times and primary/multiple amplitudes of
a layered solver run; oblique-incidence elastic reflectivity is deliberately
out of scope (wrap QSEIS/fomosto if ever needed — handbook ch. 07).

Conventions (declared once, tested in tests/test_reflectivity.py):
- impedance Z = rho * c; interface coefficient r = (Z_below - Z_above) /
  (Z_below + Z_above) for downgoing incidence; upgoing incidence sees -r and
  transmission (1 -+ r) accordingly.
- the source is a unit downgoing impulse injected at the surface at t=0; the
  output is the upgoing wavefield arriving back at the surface.
- ``surface_rc=0`` (default) models a transparent surface (matching a solver
  run without a free surface); ``surface_rc=-1.0`` adds free-surface multiples.
"""
from __future__ import annotations

import numpy as np


def goupillaud_resample(velocity, density, thickness, dt: float):
    """Resample a layered model into equal one-way-traveltime (dt/2) cells.

    Layer boundaries are rounded to the nearest whole cell — a timing
    quantization of at most dt/4 per interface, which callers must include
    in their gate error budget. The last input layer is the half-space and
    contributes the terminating impedance only.
    """
    velocity = np.asarray(velocity, float)
    density = np.asarray(density, float)
    thickness = np.asarray(thickness, float)
    cells_v, cells_d = [], []
    for v, d, h in zip(velocity[:-1], density[:-1], thickness[:-1]):
        n = max(1, round(2.0 * h / (v * dt)))
        cells_v += [v] * n
        cells_d += [d] * n
    cells_v.append(velocity[-1])
    cells_d.append(density[-1])
    return np.array(cells_v), np.array(cells_d)


def impulse_response(velocity, density, thickness, dt: float, nt: int,
                     surface_rc: float = 0.0):
    """Surface reflection response to a unit downgoing impulse.

    Half-step recursion with state D[k] (downgoing wave at the top of cell k)
    and U[k] (upgoing wave at the bottom of cell k); per half-step dt/2 each
    wave traverses its cell and scatters at the interface it meets. Energy
    transmitted through the deepest interface exits into the half-space and
    never returns. A wave reflected at the bottom of cell m returns to the
    surface after 2(m+1) half-steps, i.e. exactly at its two-way time.
    """
    cv, cd = goupillaud_resample(velocity, density, thickness, dt)
    z = cv * cd
    rc = (z[1:] - z[:-1]) / (z[1:] + z[:-1])   # interface at the bottom of cell k
    ncell = len(cv) - 1
    down = np.zeros(ncell)
    up = np.zeros(ncell)
    down[0] = 1.0
    out = np.zeros(nt)
    for hs in range(2 * nt):
        new_down = np.zeros(ncell)
        new_up = np.zeros(ncell)
        # downgoing waves scatter at their bottom interface
        new_up += down * rc
        new_down[1:] += (down * (1.0 + rc))[:-1]
        # upgoing waves scatter at their top interface (cells 1..N-1)
        if ncell > 1:
            new_down[1:] += -rc[:-1] * up[1:]
            new_up[:-1] += (1.0 - rc[:-1]) * up[1:]
        # cell 0's upgoing wave reaches the surface at the end of this half-step
        arrived = up[0]
        t_idx = (hs + 1) // 2
        if (hs + 1) % 2 == 0 and t_idx < nt:
            out[t_idx] += arrived
        new_down[0] += surface_rc * arrived
        down, up = new_down, new_up
    return out


def synthetic(velocity, density, thickness, dt: float, nt: int,
              wavelet_samples, surface_rc: float = 0.0):
    """Impulse response convolved with a sampled wavelet, truncated to nt."""
    imp = impulse_response(velocity, density, thickness, dt, nt, surface_rc)
    return np.convolve(imp, np.asarray(wavelet_samples, float))[:nt]

#!/usr/bin/env python
"""Devito homogeneous 2D acoustic run for the Green's-function benchmark.

Runs in the `devito` conda env (standalone: numpy + devito only — geoval is
NOT importable there; solver and verifier stay deliberately decoupled):

    conda run -n devito python benchmarks/greens_homog/run_devito_homog.py

No absorbing boundaries are used. Instead the domain is sized by the
handbook ch. 02 rule: the earliest boundary-reflected arrival at the farthest
receiver (src->edge->receiver = 2800 m -> 1.40 s, plus the 0.15 s wavelet
delay) lands after TMAX = 1.3 s, so the recorded window is reflection-free by
construction. That sizing argument is part of the benchmark's declaration.

Output: benchmarks/greens_homog/out/devito_shot.npz
"""
import json
from pathlib import Path

import numpy as np
from devito import Eq, Grid, Operator, SparseTimeFunction, TimeFunction, solve

OUT = Path(__file__).parent / "out"

# --- declared benchmark geometry (mirrored by the compare script) ---------
C = 2000.0          # m/s
F0 = 10.0           # Hz ricker peak frequency
T0 = 1.5 / F0       # wavelet delay: onset effectively at t=0
EXTENT = 4000.0     # m, square domain; src at center
DX = 5.0            # m  -> 40 points per wavelength at f0: dispersion-safe
TMAX = 1.3          # s  (< 1.40 s earliest boundary echo, see module docstring)
OFFSETS = np.array([300.0, 600.0, 900.0, 1200.0])
SPACE_ORDER = 8


def ricker(t):
    arg = (np.pi * F0 * (t - T0)) ** 2
    return (1.0 - 2.0 * arg) * np.exp(-arg)


def main():
    n = int(EXTENT / DX) + 1
    grid = Grid(shape=(n, n), extent=(EXTENT, EXTENT))
    dt = 0.4 * DX / C                      # CFL number 0.4: stable for so=8
    nt = int(TMAX / dt) + 1
    tvec = np.arange(nt) * dt

    u = TimeFunction(name="u", grid=grid, time_order=2, space_order=SPACE_ORDER)
    pde = u.dt2 / C**2 - u.laplace
    stencil = Eq(u.forward, solve(pde, u.forward))

    src = SparseTimeFunction(name="src", grid=grid, npoint=1, nt=nt,
                             coordinates=[[EXTENT / 2, EXTENT / 2]])
    src.data[:, 0] = ricker(tvec)
    rec = SparseTimeFunction(
        name="rec", grid=grid, npoint=len(OFFSETS), nt=nt,
        coordinates=[[EXTENT / 2 + off, EXTENT / 2] for off in OFFSETS])

    op = Operator([stencil]
                  + src.inject(field=u.forward, expr=src * dt**2 * C**2)
                  + rec.interpolate(expr=u))
    op.apply(time_M=nt - 2, dt=dt)

    OUT.mkdir(exist_ok=True)
    np.savez(OUT / "devito_shot.npz", t=tvec, traces=np.array(rec.data),
             offsets=OFFSETS)
    meta = {"c": C, "f0": F0, "t0": T0, "dx": DX, "dt": dt, "tmax": TMAX,
            "extent": EXTENT, "space_order": SPACE_ORDER,
            "offsets": OFFSETS.tolist(),
            "boundary": "none (domain sized so echoes arrive after TMAX)",
            "solver": "devito 2nd-order-time acoustic, no damping"}
    (OUT / "devito_meta.json").write_text(json.dumps(meta, indent=2))
    print(f"wrote {OUT / 'devito_shot.npz'}  ({nt} steps, dt={dt*1e3:.3f} ms)")


if __name__ == "__main__":
    main()

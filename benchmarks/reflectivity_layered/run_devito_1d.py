#!/usr/bin/env python
"""Devito 1D two-layer acoustic run for the reflectivity benchmark.

Runs in the `devito` conda env (standalone — geoval not importable there):

    conda run -n devito python benchmarks/reflectivity_layered/run_devito_1d.py

Geometry (ch. 02 sizing rule applied — both grid-edge echoes land after TMAX):
- domain z in [0, 3000] m, dx = 1 m, Dirichlet edges (reflecting, unused)
- c = 2000 m/s above the interface at z = 1900 m, 3000 m/s below
- source at z = 1400 m, receiver at z = 1300 m, ricker f0 = 25 Hz
- events at the receiver: direct 100/2000 = 0.050 s (+ wavelet delay),
  interface reflection (500 + 600)/2000 = 0.550 s
- edge echoes: top (1400+1300)/2000 = 1.350 s; bottom via the slow/fast path
  0.25 + 0.3667 + 0.3667 + 0.30 = 1.283 s  -> TMAX = 0.9 s is echo-free

Output: benchmarks/reflectivity_layered/out/devito_shot1d.npz
"""
import json
from pathlib import Path

import numpy as np
from devito import Eq, Function, Grid, Operator, SparseTimeFunction, TimeFunction, solve

OUT = Path(__file__).parent / "out"

C1, C2 = 2000.0, 3000.0
Z_INTERFACE, Z_SRC, Z_REC = 1900.0, 1400.0, 1300.0
EXTENT, DX = 3000.0, 1.0
F0 = 25.0
T0 = 1.5 / F0
TMAX = 0.9
SPACE_ORDER = 8


def ricker(t):
    arg = (np.pi * F0 * (t - T0)) ** 2
    return (1.0 - 2.0 * arg) * np.exp(-arg)


def main():
    n = int(EXTENT / DX) + 1
    grid = Grid(shape=(n,), extent=(EXTENT,))
    dt = 1.0e-4                     # CFL number c2*dt/dx = 0.3
    nt = int(TMAX / dt) + 1
    tvec = np.arange(nt) * dt

    m = Function(name="m", grid=grid)
    z = np.linspace(0.0, EXTENT, n)
    m.data[:] = 1.0 / C1**2
    m.data[z >= Z_INTERFACE] = 1.0 / C2**2

    u = TimeFunction(name="u", grid=grid, time_order=2, space_order=SPACE_ORDER)
    stencil = Eq(u.forward, solve(m * u.dt2 - u.laplace, u.forward))

    src = SparseTimeFunction(name="src", grid=grid, npoint=1, nt=nt,
                             coordinates=[[Z_SRC]])
    src.data[:, 0] = ricker(tvec)
    rec = SparseTimeFunction(name="rec", grid=grid, npoint=1, nt=nt,
                             coordinates=[[Z_REC]])

    op = Operator([stencil]
                  + src.inject(field=u.forward, expr=src * dt**2 / m)
                  + rec.interpolate(expr=u))
    op.apply(time_M=nt - 2, dt=dt)

    OUT.mkdir(exist_ok=True)
    np.savez(OUT / "devito_shot1d.npz", t=tvec, trace=np.array(rec.data)[:, 0])
    meta = {"c1": C1, "c2": C2, "z_interface": Z_INTERFACE, "z_src": Z_SRC,
            "z_rec": Z_REC, "dx": DX, "dt": dt, "f0": F0, "t0": T0,
            "tmax": TMAX, "space_order": SPACE_ORDER, "density": "constant",
            "solver": "devito 1D acoustic, Dirichlet edges (echo-free window)"}
    (OUT / "devito_meta.json").write_text(json.dumps(meta, indent=2))
    print(f"wrote {OUT / 'devito_shot1d.npz'}  ({nt} steps)")


if __name__ == "__main__":
    main()

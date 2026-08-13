#!/usr/bin/env python
"""Compute the disba fundamental-mode Rayleigh curve for the reference model
(runs in the geoval venv; no Devito needed):

    venv/bin/python benchmarks/dispersion_layered/run_disba_layered.py

Model: a 20 m Vs=500 m/s layer over a Vs=1000 m/s half-space — the program's
near-surface low-velocity-layer context. Both are Poisson solids (nu = 0.25,
vp = sqrt(3)*vs). The frequency axis spans both asymptotes: 0.05 Hz is the
dedicated low-frequency limit point (h/lambda ~ 1e-3, curve -> half-space
Rayleigh velocity) and 100 Hz the high-frequency point (h/lambda ~ 4,
curve -> layer Rayleigh velocity).

Writes out/disba_curve.npz (freqs, c) and out/disba_meta.json. If disba is
absent the meta records status "skipped" with the reason and no curve is
written — the comparer turns that into a SKIP report (never a crash).
"""
import json
import sys
from importlib import metadata
from pathlib import Path

import numpy as np

from geoval.benchmarks.dispersion import BackendUnavailable, layered_rayleigh_dispersion

OUT = Path(__file__).parent / "out"

THICKNESS = [20.0, 0.0]                      # m; last layer = half-space
VS = [500.0, 1000.0]                         # m/s
VP = [v * np.sqrt(3.0) for v in VS]          # Poisson solids (nu = 0.25)
RHO = [1800.0, 2000.0]                       # kg/m^3
MODE = 0
F_LO, F_HI = 0.05, 100.0
FREQS = np.unique(np.concatenate([[F_LO], np.geomspace(0.5, F_HI, 60)]))


def main():
    OUT.mkdir(exist_ok=True)
    meta = {
        "model": {"thickness_m": THICKNESS, "vp_m_s": VP, "vs_m_s": VS,
                  "rho_kg_m3": RHO},
        "mode": MODE, "f_lo_hz": F_LO, "f_hi_hz": F_HI, "nfreq": int(FREQS.size),
    }
    try:
        c = layered_rayleigh_dispersion(THICKNESS, VP, VS, RHO, FREQS, mode=MODE)
    except BackendUnavailable as exc:
        meta["status"] = "skipped"
        meta["reason"] = str(exc)
        (OUT / "disba_meta.json").write_text(json.dumps(meta, indent=2))
        print(f"SKIP: {exc}")
        return 0

    meta["status"] = "ok"
    meta["disba_version"] = metadata.version("disba")
    np.savez(OUT / "disba_curve.npz", freqs=FREQS, c=c)
    (OUT / "disba_meta.json").write_text(json.dumps(meta, indent=2))
    print(f"wrote {OUT / 'disba_curve.npz'} ({FREQS.size} frequencies)")
    return 0


if __name__ == "__main__":
    sys.exit(main())

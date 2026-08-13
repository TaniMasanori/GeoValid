#!/usr/bin/env python
"""Minimal geoval example: two checks -> a verification report.

    venv/bin/python examples/minimal_report/make_report.py

Compares a 'simulated' trace (analytic Green's function + weak noise) against
its analytic reference, plus a Δ=0 null test, and writes out/report.{md,json}.
Use this file as the template for real verification scripts.
"""
from pathlib import Path

import numpy as np

from geoval.benchmarks.greens import acoustic_3d, ricker
from geoval.checks import Report
from geoval.checks.library import AnalyticComparisonCheck, NullTestCheck

t = np.arange(0, 1.0, 0.001)
_, ref, _ = acoustic_3d([800.0], t, ricker(f0=15.0), c=2000.0)
ref = ref[:, 0]
rng = np.random.default_rng(0)
sim = ref + 1e-4 * np.max(np.abs(ref)) * rng.standard_normal(ref.size)

report = Report("minimal example", Path(__file__).parent / "out")
report.add(AnalyticComparisonCheck(
    "simulated vs analytic Green's function", sim, ref, dt=0.001,
    ref_traveltime=800.0 / 2000.0, band=(5, 40)).run())
report.add(NullTestCheck("determinism (Δ=0)", sim, sim.copy()).run())
paths = report.write(command="venv/bin/python examples/minimal_report/make_report.py",
                     params={"seed": 0, "noise_rel": 1e-4})
print(f"{report.overall}: {paths['md']}")

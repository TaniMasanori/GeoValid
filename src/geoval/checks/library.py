"""Reusable concrete checks.

Each check generalizes a pattern from the handbook (and usually from an
existing gate script); each ships with default tolerances whose rationales are
recorded here, and every default can be overridden with study-specific
tolerances. Every check in this module has at least one mutation test in
``tests/test_library.py`` proving it can FAIL (handbook ch. 08).
"""
from __future__ import annotations

import numpy as np

from ..metrics.amplitude import inband_peak_ratio
from ..metrics.traveltime import xcorr_lag
from ..metrics.waveform import ncc, nrms
from .core import Check, CheckResult, Tolerance


class AnalyticComparisonCheck(Check):
    """Simulated trace vs analytical/independent reference (handbook ch. 07).

    Default gates are the cross-solver bands of the Manuscript-2 validation
    plan: traveltime error < 1% of the reference traveltime, in-band peak
    amplitude error < 5%, plus NCC >= 0.99 for waveform shape.

    ``ref_traveltime`` is the theoretical arrival used to normalize the lag;
    ``band`` (f_lo, f_hi in Hz) restricts the amplitude comparison to the
    band actually excited.
    """

    def __init__(self, name, sim, ref, dt, ref_traveltime,
                 band=None, tolerances=None, figures=(), details=""):
        self.name = name
        self.sim, self.ref, self.dt = np.asarray(sim, float), np.asarray(ref, float), dt
        self.ref_traveltime = float(ref_traveltime)
        self.band = band
        self.figures, self.details = figures, details
        self.tolerances = tolerances or [
            Tolerance("traveltime_rel_err", "<", 0.01,
                      "cross-solver traveltime band (<1%), Manuscript-2 "
                      "validation plan §4.1 / handbook ch. 07"),
            Tolerance("inband_amp_rel_err", "<", 0.05,
                      "cross-solver in-band peak amplitude band (<5%), "
                      "Manuscript-2 validation plan §4.1 / handbook ch. 07"),
            Tolerance("ncc", ">=", 0.99,
                      "waveform-shape floor: below 0.99 zero-lag correlation, "
                      "shape disagreement is visible by eye at this program's "
                      "bandwidths (handbook ch. 08 source iii)"),
        ]

    def run(self) -> CheckResult:
        lag = xcorr_lag(self.sim, self.ref, self.dt)
        amp_ratio = inband_peak_ratio(self.sim, self.ref, self.dt, self.band)
        metrics = {
            "traveltime_lag_s": lag,
            "traveltime_rel_err": abs(lag) / self.ref_traveltime,
            "inband_amp_ratio": amp_ratio,
            "inband_amp_rel_err": abs(amp_ratio - 1.0),
            "ncc": ncc(self.sim, self.ref),
            "nrms_pct": nrms(self.sim, self.ref),
        }
        return self.evaluate(self.name, metrics, self.tolerances,
                             self.figures, self.details)


class IdentityCheck(Check):
    """Two quantities that must agree by a physics identity (ch. 03).

    Generalizes ``strain_xcheck.py`` (d(SXX)/dt vs d(FXX)/dx): both sides are
    computed from the same run by independent paths, so agreement gates both.
    """

    def __init__(self, name, a, b, tolerances=None, figures=(), details=""):
        self.name = name
        self.a, self.b = np.asarray(a, float), np.asarray(b, float)
        self.figures, self.details = figures, details
        self.tolerances = tolerances or [
            Tolerance("ncc", ">=", 0.99,
                      "identity paths share physics and discretization; only "
                      "operator error separates them (strain_xcheck precedent)"),
            Tolerance("std_ratio_err", "<", 0.05,
                      "amplitude consistency of the two identity paths within "
                      "5% (strain_xcheck precedent)"),
        ]

    def run(self) -> CheckResult:
        sa, sb = float(np.std(self.a)), float(np.std(self.b))
        metrics = {
            "ncc": ncc(self.a.ravel(), self.b.ravel()),
            "std_ratio": sa / sb if sb else np.inf,
            "std_ratio_err": abs(sa / sb - 1.0) if sb else np.inf,
            "nrms_pct": nrms(self.a.ravel(), self.b.ravel()),
        }
        return self.evaluate(self.name, metrics, self.tolerances,
                             self.figures, self.details)


class NullTestCheck(Check):
    """Δ=0 null test: identical inputs must produce bit-identical outputs.

    Any nonzero difference indicates hidden state, seeding, or order
    dependence (handbook ch. 03; Manuscript-2 validation plan §4.6).
    """

    def __init__(self, name, a, b, figures=(), details=""):
        self.name = name
        self.a, self.b = np.asarray(a), np.asarray(b)
        self.figures, self.details = figures, details
        self.tolerances = [
            Tolerance("max_abs_diff", "<=", 0.0,
                      "a null test is bit-exact by construction; any nonzero "
                      "difference means hidden state, seeding, or "
                      "order-dependence (handbook ch. 03)"),
        ]

    def run(self) -> CheckResult:
        if self.a.shape != self.b.shape:
            return CheckResult(self.name, "FAIL",
                               metrics={"max_abs_diff": float("inf")},
                               tolerances=self.tolerances,
                               details=f"shape mismatch {self.a.shape} vs {self.b.shape}")
        diff = float(np.max(np.abs(self.a - self.b))) if self.a.size else 0.0
        return self.evaluate(self.name, {"max_abs_diff": diff},
                             self.tolerances, self.figures, self.details)


class ReciprocityCheck(Check):
    """Source↔receiver swap must agree within a stated floor (ch. 02).

    The floor and its rationale are the caller's: reciprocity holds exactly in
    the continuum, so the tolerance is the measured numerical repeatability of
    the solver (handbook ch. 08 source ii) and cannot be defaulted here.
    """

    def __init__(self, name, ab, ba, nrms_floor_pct, floor_rationale,
                 figures=(), details=""):
        self.name = name
        self.ab, self.ba = np.asarray(ab, float), np.asarray(ba, float)
        self.figures, self.details = figures, details
        self.tolerances = [
            Tolerance("nrms_pct", "<=", float(nrms_floor_pct), floor_rationale),
            Tolerance("ncc", ">=", 0.999,
                      "reciprocity is an exact continuum identity; shape must "
                      "agree to numerical precision (handbook ch. 02)"),
        ]

    def run(self) -> CheckResult:
        metrics = {"nrms_pct": nrms(self.ab, self.ba), "ncc": ncc(self.ab, self.ba)}
        return self.evaluate(self.name, metrics, self.tolerances,
                             self.figures, self.details)


class ConvergenceCheck(Check):
    """Two-resolution refinement gate (generalizes ``validate_f0_20_xzfine.py``).

    ``err_coarse`` and ``err_fine`` are the same error proxy (e.g. out-of-band
    late-coda RMS) at two resolutions with a *matched* source band; a real
    discretization artifact must drop by at least ``min_reduction`` under
    refinement.
    """

    def __init__(self, name, err_coarse, err_fine, min_reduction=2.0,
                 rationale=None, figures=(), details=""):
        self.name = name
        self.err_coarse, self.err_fine = float(err_coarse), float(err_fine)
        self.figures, self.details = figures, details
        self.tolerances = [
            Tolerance("fine_over_coarse", "<=", 1.0 / float(min_reduction),
                      rationale or
                      "refinement must cut the artifact >=2x, else the energy "
                      "is not discretization error (validate_f0_20_xzfine "
                      "precedent; handbook ch. 02)"),
        ]

    def run(self) -> CheckResult:
        ratio = self.err_fine / self.err_coarse if self.err_coarse else float("inf")
        metrics = {"err_coarse": self.err_coarse, "err_fine": self.err_fine,
                   "fine_over_coarse": ratio}
        return self.evaluate(self.name, metrics, self.tolerances,
                             self.figures, self.details)

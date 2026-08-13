"""Library checks: each must PASS on clean input and FAIL on the corruption
it claims to detect (the mutation principle, handbook ch. 08)."""

import numpy as np

from geoval.benchmarks.greens import ricker
from geoval.checks.library import (
    AnalyticComparisonCheck,
    ConvergenceCheck,
    IdentityCheck,
    NullTestCheck,
    ReciprocityCheck,
)

DT = 0.001
T = np.arange(0, 1.0, DT)
W = ricker(f0=15.0)
REF = W(T - 0.3)
REF_TT = 0.3


def test_analytic_comparison_pass_on_identical():
    res = AnalyticComparisonCheck("ac", REF, REF, DT, REF_TT, band=(5, 40)).run()
    assert res.status == "PASS"


def test_analytic_comparison_fails_on_time_shift():
    shifted = W(T - 0.3 - 0.02)   # 6.7% traveltime error >> 1% gate
    res = AnalyticComparisonCheck("ac", shifted, REF, DT, REF_TT, band=(5, 40)).run()
    assert res.status == "FAIL"
    assert res.metrics["traveltime_rel_err"] > 0.01


def test_analytic_comparison_fails_on_amplitude_error():
    res = AnalyticComparisonCheck("ac", 1.2 * REF, REF, DT, REF_TT, band=(5, 40)).run()
    assert res.status == "FAIL"
    assert res.metrics["inband_amp_rel_err"] > 0.05


def test_identity_pass_and_sign_flip_mutation():
    noisy = REF + 1e-4 * np.max(np.abs(REF)) * np.sin(40 * T)
    assert IdentityCheck("id", noisy, REF).run().status in ("PASS", "WARN")
    assert IdentityCheck("id", -REF, REF).run().status == "FAIL"


def test_null_test_bit_exact_only():
    assert NullTestCheck("null", REF, REF.copy()).run().status == "PASS"
    perturbed = REF.copy()
    perturbed[100] += 1e-14
    assert NullTestCheck("null", perturbed, REF).run().status == "FAIL"


def test_null_test_shape_mismatch_fails():
    assert NullTestCheck("null", REF, REF[:-1]).run().status == "FAIL"


def test_reciprocity_floor_and_mutation():
    ok = ReciprocityCheck("rec", REF, REF * 1.0005, nrms_floor_pct=1.0,
                          floor_rationale="synthetic repeatability floor for test").run()
    assert ok.status == "PASS"
    bad = ReciprocityCheck("rec", REF, W(T - 0.35), nrms_floor_pct=1.0,
                           floor_rationale="synthetic repeatability floor for test").run()
    assert bad.status == "FAIL"


def test_convergence_ratio_gate():
    assert ConvergenceCheck("conv", err_coarse=1.0, err_fine=0.3).run().status == "PASS"
    assert ConvergenceCheck("conv", err_coarse=1.0, err_fine=0.8).run().status == "FAIL"
    # zero coarse error means the proxy measured nothing — must not pass
    assert ConvergenceCheck("conv", err_coarse=0.0, err_fine=0.0).run().status == "FAIL"

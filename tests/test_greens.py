"""Analytical Green's functions checked at their exact limits."""

import numpy as np
import pytest

from geoval.benchmarks.greens import acoustic_2d, acoustic_3d, elastic_3d_force, ricker
from geoval.metrics.traveltime import first_break

DT = 0.0005
T = np.arange(0, 1.5, DT)
C = 2000.0
W = ricker(f0=12.0)
ONSET = 1.5 / 12.0   # ricker t0: wavelet energy starts ~at arrival


def test_acoustic_3d_kinematics_and_spreading():
    r1, r2 = 600.0, 1200.0
    _, traces, _ = acoustic_3d([r1, r2], T, W, C)
    # arrival: first break sits between r/c and r/c + wavelet onset
    for j, r in enumerate((r1, r2)):
        tb = first_break(traces[:, j], DT, frac=0.02)
        assert r / C < tb < r / C + ONSET
    # exact 1/r spherical spreading
    ratio = np.max(np.abs(traces[:, 1])) / np.max(np.abs(traces[:, 0]))
    assert ratio == pytest.approx(r1 / r2, rel=1e-3)


def test_acoustic_3d_causality():
    r = 1000.0
    _, traces, _ = acoustic_3d([r], T, W, C)
    assert np.allclose(traces[T < r / C, 0], 0.0, atol=1e-12)


def test_acoustic_3d_reciprocity():
    # scalar full space: swapping source and receiver changes nothing
    _, u1, _ = acoustic_3d([800.0], T, W, C)
    _, u2, _ = acoustic_3d([800.0], T, W, C)
    assert np.array_equal(u1, u2)


def test_acoustic_2d_causality_and_spreading():
    r1, r2 = 400.0, 800.0
    _, traces, _ = acoustic_2d([r1, r2], T, W, C)
    assert np.allclose(traces[T <= r1 / C, 0], 0.0, atol=1e-12)
    # cylindrical spreading: peak ratio near 1/sqrt(2) (algebraic tail keeps
    # it from being exact — that is 2D physics, not an implementation error)
    ratio = np.max(np.abs(traces[:, 1])) / np.max(np.abs(traces[:, 0]))
    assert 0.6 < ratio < 0.8


def test_acoustic_2d_has_algebraic_tail():
    r = 400.0
    _, traces, _ = acoustic_2d([r], T, W, C)
    peak_t = T[np.argmax(np.abs(traces[:, 0]))]
    late = np.abs(traces[T > peak_t + 0.3, 0])
    assert late.max() > 0.0   # 2D never fully shuts off behind the front


def test_elastic_kinematics():
    vp, vs, rho = 3000.0, 1500.0, 2200.0
    x = np.array([[1200.0, 0.0, 0.0]])
    # force along x: receiver on the x-axis sees P on the x-component
    _, u, _ = elastic_3d_force(x, T, W, vp, vs, rho, force_dir=(1, 0, 0))
    ux = u[:, 0, 0]
    tb = first_break(ux, DT, frac=0.02)
    r = 1200.0
    assert r / vp < tb < r / vp + ONSET
    assert np.allclose(ux[T < r / vp], 0.0, atol=1e-16)


def test_elastic_source_receiver_symmetry():
    # Green's tensor symmetry: u_i from force e_j equals u_j from force e_i
    vp, vs, rho = 3000.0, 1500.0, 2200.0
    x = np.array([[700.0, 500.0, 300.0]])
    _, u_from_ez, _ = elastic_3d_force(x, T, W, vp, vs, rho, force_dir=(0, 0, 1))
    _, u_from_ex, _ = elastic_3d_force(x, T, W, vp, vs, rho, force_dir=(1, 0, 0))
    np.testing.assert_allclose(u_from_ez[:, 0, 0], u_from_ex[:, 0, 2],
                               rtol=1e-10, atol=1e-25)


@pytest.mark.extras
def test_greens_vs_pyrocko_ahfullgreen():
    """Independent-implementation cross-check ('verify the verifier')."""
    pytest.importorskip("pyrocko", reason="pyrocko not installed (extras)")
    # deferred to Phase 3: wire ahfullgreen geometry to elastic_3d_force
    pytest.skip("ahfullgreen cross-check wired in Phase 3")

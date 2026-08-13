"""Dispersion and 1D-reflectivity references checked at their exact limits."""

import numpy as np
import pytest

from geoval.benchmarks.dispersion import (
    BackendUnavailable,
    halfspace_rayleigh_velocity,
    layered_rayleigh_dispersion,
    rayleigh_function,
)
from geoval.benchmarks.greens import ricker
from geoval.benchmarks.reflectivity1d import impulse_response, synthetic

# --- half-space Rayleigh root (dependency-free anchor) --------------------


def test_halfspace_rayleigh_poisson_solid():
    # Poisson solid (vp/vs = sqrt(3)): V_R/Vs = 0.9194 (Aki & Richards)
    vs = 500.0
    vr = halfspace_rayleigh_velocity(vs * np.sqrt(3.0), vs)
    assert vr / vs == pytest.approx(0.9194, abs=2e-4)
    assert rayleigh_function(vr, vs * np.sqrt(3.0), vs) == pytest.approx(0.0, abs=1e-9)


def test_halfspace_rayleigh_rejects_bad_input():
    with pytest.raises(ValueError):
        halfspace_rayleigh_velocity(500.0, 800.0)


@pytest.mark.extras
def test_disba_halfspace_limit_matches_closed_form():
    """Cross-check disba against the in-house closed form (verify the verifier)."""
    pytest.importorskip("disba", reason="disba not installed (extras)")
    vp, vs, rho = 866.0, 500.0, 1800.0
    freqs = np.array([5.0, 10.0, 20.0])
    # a uniform 'layered' model IS a half-space: dispersion must be flat at V_R
    c = layered_rayleigh_dispersion([100.0, 0.0], [vp, vp], [vs, vs],
                                    [rho, rho], freqs)
    vr = halfspace_rayleigh_velocity(vp, vs)
    np.testing.assert_allclose(c, vr, rtol=2e-3)


def test_layered_dispersion_skips_cleanly_without_disba(monkeypatch):
    import builtins
    real_import = builtins.__import__

    def no_disba(name, *args, **kwargs):
        if name == "disba":
            raise ImportError("disba hidden for test")
        return real_import(name, *args, **kwargs)

    monkeypatch.setattr(builtins, "__import__", no_disba)
    with pytest.raises(BackendUnavailable, match="install-extras"):
        layered_rayleigh_dispersion([100.0, 0.0], [866.0, 866.0],
                                    [500.0, 500.0], [1800.0, 1800.0],
                                    np.array([10.0]))


# --- 1D Goupillaud reflectivity -------------------------------------------

DT = 0.001


def test_single_interface_primary():
    # 100 m of 2000 m/s over a faster half-space: two-way time 0.1 s
    v = [2000.0, 3000.0]
    d = [2000.0, 2400.0]
    h = [100.0, 0.0]
    imp = impulse_response(v, d, h, DT, nt=300)
    z1, z2 = v[0] * d[0], v[1] * d[1]
    r = (z2 - z1) / (z2 + z1)
    k = int(np.argmax(np.abs(imp)))
    assert k == int(round(2 * 100.0 / 2000.0 / DT))      # exact two-way time
    assert imp[k] == pytest.approx(r, rel=1e-12)
    assert np.count_nonzero(imp) == 1                     # transparent surface: no multiples


def test_free_surface_multiple():
    v = [2000.0, 3000.0]
    d = [2000.0, 2400.0]
    h = [100.0, 0.0]
    imp = impulse_response(v, d, h, DT, nt=400, surface_rc=-1.0)
    z1, z2 = v[0] * d[0], v[1] * d[1]
    r = (z2 - z1) / (z2 + z1)
    k = int(round(0.1 / DT))
    assert imp[k] == pytest.approx(r, rel=1e-12)          # primary
    assert imp[2 * k] == pytest.approx(-r * r, rel=1e-12)  # 1st surface multiple


def test_two_interface_transmission_loss():
    v = [2000.0, 3000.0, 2000.0]
    d = [2000.0, 2400.0, 2600.0]
    h = [100.0, 150.0, 0.0]
    imp = impulse_response(v, d, h, DT, nt=500)
    z = np.array(v) * np.array(d)
    r1 = (z[1] - z[0]) / (z[1] + z[0])
    r2 = (z[2] - z[1]) / (z[2] + z[1])
    k1 = int(round(2 * 100.0 / 2000.0 / DT))
    k2 = k1 + int(round(2 * 150.0 / 3000.0 / DT))
    assert imp[k1] == pytest.approx(r1, rel=1e-12)
    # primary 2 carries two-way transmission through interface 1
    assert imp[k2] == pytest.approx((1 + r1) * r2 * (1 - r1), rel=1e-12)


def test_synthetic_is_impulse_convolved():
    v, d, h = [2000.0, 3000.0], [2000.0, 2400.0], [100.0, 0.0]
    t = np.arange(0, 0.3, DT)
    w = ricker(f0=25.0)(t)
    syn = synthetic(v, d, h, DT, nt=300, wavelet_samples=w)
    imp = impulse_response(v, d, h, DT, nt=300)
    np.testing.assert_allclose(syn, np.convolve(imp, w)[:300], atol=1e-15)

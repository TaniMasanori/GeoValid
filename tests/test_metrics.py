"""Closed-form unit tests for the metrics (handbook 'verifying the verifier').

Every expected value is known exactly from construction — shifted/scaled
copies of a Ricker wavelet — so these tests verify the metrics, not merely
exercise them.
"""

import numpy as np
import pytest

from geoval.benchmarks.greens import ricker
from geoval.metrics.amplitude import inband_peak_ratio, rms_ratio, spectral_ratio
from geoval.metrics.traveltime import first_break, xcorr_lag
from geoval.metrics.waveform import ncc, nrms, tf_misfit

DT = 0.001
T = np.arange(0, 1.0, DT)
W = ricker(f0=15.0)
A = W(T)


def test_xcorr_lag_integer_shift():
    shift = 13 * DT
    b = W(T - shift)
    assert xcorr_lag(b, A, DT) == pytest.approx(shift, abs=0.05 * DT)


def test_xcorr_lag_subsample_shift():
    shift = 12.5 * DT
    b = W(T - shift)   # sampled analytically, so the true lag is exact
    assert xcorr_lag(b, A, DT) == pytest.approx(shift, abs=0.25 * DT)


def test_xcorr_lag_sign_convention():
    # positive lag = first argument arrives LATER
    assert xcorr_lag(W(T - 0.02), A, DT) > 0
    assert xcorr_lag(A, W(T - 0.02), DT) < 0


def test_first_break_on_delayed_wavelet():
    delay = 0.3
    tb = first_break(W(T - delay), DT, frac=0.05)
    # threshold picks are late by part of the onset, never early
    onset = 1.5 / 15.0   # ricker t0
    assert delay < tb + onset
    assert tb < delay + onset


def test_nrms_closed_forms():
    assert nrms(A, A) == pytest.approx(0.0, abs=1e-12)
    # scaled copy: 200*rms(0.1a)/(rms(a)+rms(1.1a)) = 200*0.1/2.1
    assert nrms(1.1 * A, A) == pytest.approx(200 * 0.1 / 2.1, rel=1e-9)
    assert nrms(-A, A) == pytest.approx(200.0, rel=1e-9)


def test_ncc_closed_forms():
    assert ncc(A, A) == pytest.approx(1.0)
    assert ncc(3.0 * A, A) == pytest.approx(1.0)   # scale-invariant
    assert ncc(-A, A) == pytest.approx(-1.0)       # polarity-sensitive


def test_amplitude_ratios():
    assert inband_peak_ratio(2.0 * A, A, DT, band=(5, 40)) == pytest.approx(2.0, rel=1e-6)
    assert rms_ratio(2.0 * A, A) == pytest.approx(2.0, rel=1e-9)
    assert spectral_ratio(2.0 * A, A, DT, band=(5, 40)) == pytest.approx(2.0, rel=1e-6)


def test_tf_misfit_identical_is_perfect():
    gof = tf_misfit(A, A, DT, fband=(5, 40))
    assert gof["em"] == pytest.approx(0.0, abs=1e-12)
    assert gof["pm"] == pytest.approx(0.0, abs=1e-12)
    assert gof["eg"] == pytest.approx(10.0)
    assert gof["pg"] == pytest.approx(10.0)


def test_tf_misfit_discriminates_amplitude_vs_phase():
    # pure amplitude error: envelope misfit responds, phase stays clean
    scaled = tf_misfit(1.3 * A, A, DT, fband=(5, 40))
    assert scaled["em"] > 0.1
    assert scaled["pm"] == pytest.approx(0.0, abs=1e-9)
    # pure time shift: phase misfit responds strongly
    shifted = tf_misfit(W(T - 0.01), A, DT, fband=(5, 40))
    assert shifted["pm"] > 0.1
    assert shifted["pg"] < scaled["pg"]

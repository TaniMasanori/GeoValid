#!/usr/bin/env python
"""Gate the Devito 1D two-layer run against closed-form reflectivity.

    venv/bin/python benchmarks/reflectivity_layered/compare_reflectivity.py

Gates (constant density, so r = (c2-c1)/(c2+c1) = 0.2 exactly):
- reflection arrival: within 1% of (2*z_i - z_s - z_rec)/c1 relative to direct
- reflection/direct peak ratio vs r: < 5% (injection-scale-free)
- shape: direct and reflection events NCC >= 0.99 (same waveform in 1D)
- Goupillaud tie-in: timing/amplitude also cross-checked against
  geoval.benchmarks.reflectivity1d on the equivalent-path layer stack

Register row exercised here (ch. 06): the 1D Green's function is a STEP
response — the recorded waveform is the time-integral of the wavelet, checked
explicitly as an ungated NCC diagnostic against cumsum(ricker).
"""
import json
import sys
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "scripts"))
import figstyle  # noqa: E402

from geoval.benchmarks.greens import ricker  # noqa: E402
from geoval.benchmarks.reflectivity1d import impulse_response  # noqa: E402
from geoval.checks import Check, Report, Tolerance  # noqa: E402
from geoval.metrics.traveltime import xcorr_lag  # noqa: E402
from geoval.metrics.waveform import ncc  # noqa: E402

OUT = Path(__file__).parent / "out"


def event_segment(trace, t, t_pred, dt, half):
    """Equal-length segment centered on the event's own |peak| near t_pred.

    Peak-centering (rather than window-edge slicing) keeps the two events'
    segments aligned for NCC — the first version of this script sliced on
    predicted windows, clipped at t=0, and the shape gate correctly FAILed
    on the resulting misalignment.
    """
    m = (t >= t_pred - half) & (t < t_pred + half)
    idx = np.where(m)[0]
    k = idx[np.argmax(np.abs(trace[idx]))]
    n = int(half / dt)
    if k - n < 0 or k + n > trace.size:
        raise ValueError(f"event at sample {k} too close to the record edge "
                         f"for a +-{half:.3f}s segment")
    return trace[k - n: k + n], k


def main():
    shot = np.load(OUT / "devito_shot1d.npz")
    meta = json.loads((OUT / "devito_meta.json").read_text())
    t, trace = shot["t"], shot["trace"]
    c1, c2, dt = meta["c1"], meta["c2"], meta["dt"]
    t0 = meta["t0"]

    t_direct = abs(meta["z_src"] - meta["z_rec"]) / c1
    path_refl = (2.0 * meta["z_interface"] - meta["z_src"] - meta["z_rec"])
    t_refl = path_refl / c1
    r_expected = (c2 - c1) / (c2 + c1)

    # equal-length segments centered on each event's own peak; half = t0
    # covers the integrated-wavelet bump (whose |peak| sits BEFORE t_pred + t0
    # — the 1D step-response effect again) without spilling past t=0
    half = 1.0 * t0
    w_dir, k_dir = event_segment(trace, t, t_direct + t0, dt, half)
    w_ref, k_ref = event_segment(trace, t, t_refl + t0, dt, half)

    # timing: peak-to-peak spacing refined by sub-sample xcorr of the
    # peak-aligned segments
    lag = (k_ref - k_dir) * dt + xcorr_lag(w_ref, w_dir, dt)
    metrics_t = {"t_refl_measured": lag + t_direct,
                 "t_refl_expected": t_refl,
                 "traveltime_rel_err": abs((lag + t_direct) - t_refl) / t_refl}

    # amplitude: reflection/direct peak ratio (injection scale cancels)
    ratio = np.max(np.abs(w_ref)) / np.max(np.abs(w_dir))
    metrics_a = {"refl_over_direct": ratio, "r_expected": r_expected,
                 "amp_rel_err": abs(ratio / r_expected - 1.0)}

    # shape: both events are the same (integrated) waveform in 1D
    shape_ncc = ncc(w_dir, w_ref)
    # register-row diagnostic: 1D Green's function is a step response
    integral = np.cumsum(ricker(meta["f0"], t0)(t)) * dt
    w_int, _ = event_segment(integral, t, t_direct + t0, dt, half)
    step_ncc = ncc(w_dir, w_int)

    # Goupillaud tie-in: equivalent-path layer stack reproduces the event
    eq_thickness = path_refl / 2.0
    imp = impulse_response([c1, c2], [1.0, 1.0], [eq_thickness, 0.0],
                           dt, nt=t.size)
    k = int(np.argmax(np.abs(imp)))
    metrics_g = {"goupillaud_t": k * dt, "goupillaud_amp": imp[k],
                 "goupillaud_t_err": abs(k * dt - t_refl) / t_refl,
                 "goupillaud_amp_err": abs(imp[k] / r_expected - 1.0)}

    report = Report("1D layered: Devito vs closed-form reflectivity", OUT)
    report.add(Check.evaluate(
        "reflection traveltime", metrics_t,
        [Tolerance("traveltime_rel_err", "<", 0.01,
                   "cross-solver traveltime band (<1%), Manuscript-2 "
                   "validation plan §4.1")]))
    report.add(Check.evaluate(
        "reflection coefficient", metrics_a,
        [Tolerance("amp_rel_err", "<", 0.05,
                   "in-band amplitude band (<5%) on the injection-scale-free "
                   "reflection/direct ratio, Manuscript-2 plan §4.1")]))
    report.add(Check.evaluate(
        "event waveform shape", {"shape_ncc": shape_ncc, "step_ncc": step_ncc},
        [Tolerance("shape_ncc", ">=", 0.99,
                   "1D: direct and reflected events must share a waveform; "
                   "disagreement means dispersion or windowing error")],
        details="step_ncc is the ungated register-row diagnostic: the 1D "
                "Green's function is a step response, so the recorded event "
                "should correlate with the time-integrated wavelet."))
    report.add(Check.evaluate(
        "Goupillaud module cross-check", metrics_g,
        [Tolerance("goupillaud_t_err", "<", 0.01,
                   "geoval.reflectivity1d must reproduce the closed-form "
                   "event it is trusted to predict elsewhere"),
         Tolerance("goupillaud_amp_err", "<", 1e-9,
                   "Goupillaud amplitude is exact by construction; any "
                   "deviation is a module bug, not physics")]))

    figstyle.apply("paper")
    import matplotlib.pyplot as plt  # noqa: E402
    fig, (ax_a, ax_b) = plt.subplots(2, 1, figsize=(6.5, 6))

    # panel A: full trace with predicted event times and Goupillaud amplitude
    ax_a.plot(t, trace / np.max(np.abs(w_dir)), color=figstyle.COLORS["pred"],
              label="Devito trace (direct-peak normalized)")
    ax_a.axvline(t_direct + t0, color=figstyle.COLORS["true"], linestyle="--",
                 label="predicted direct / reflection")
    ax_a.axvline(t_refl + t0, color=figstyle.COLORS["true"], linestyle="--")
    ax_a.plot(t_refl + t0, r_expected, "o", color=figstyle.COLORS["true"],
              markerfacecolor="none",
              label=f"Goupillaud: r = {r_expected:.1f}")
    ax_a.set_xlabel("Time (s)")
    ax_a.set_ylabel("Amplitude (normalized)")
    ax_a.legend(loc="upper right")

    # panel B: peak-aligned, peak-normalized event segments (shape evidence);
    # the integrated wavelet is the step-response register-row diagnostic
    t_rel = (np.arange(w_dir.size) - w_dir.size // 2) * dt
    ax_b.plot(t_rel, w_dir / np.max(np.abs(w_dir)),
              color=figstyle.COLORS["pred"], label="direct event")
    ax_b.plot(t_rel, w_ref / np.max(np.abs(w_ref)),
              color=figstyle.COLORS["das"],
              label=f"reflection (NCC={shape_ncc:.5f})")
    ax_b.plot(t_rel, w_int / np.max(np.abs(w_int)),
              color=figstyle.COLORS["true"], linestyle="--",
              label="integrated wavelet (step response)")
    ax_b.set_xlabel("Time relative to event peak (s)")
    ax_b.set_ylabel("Amplitude (normalized)")
    ax_b.legend(loc="upper right")

    fig.suptitle("1D layered: Devito vs closed-form reflectivity")
    fig_path = figstyle.save(
        fig, report.figures_dir / "fig_trace_events.png",
        command="venv/bin/python benchmarks/reflectivity_layered/compare_reflectivity.py",
        inputs={"devito_shot1d": str(OUT / "devito_shot1d.npz")},
        params=meta, mode="paper", image_heavy=False)
    report.results[0].figures.append(fig_path)

    paths = report.write(
        command="venv/bin/python benchmarks/reflectivity_layered/compare_reflectivity.py",
        inputs={"devito_shot1d": OUT / "devito_shot1d.npz",
                "devito_meta": OUT / "devito_meta.json"},
        params=meta)
    print(f"{report.overall}: {paths['md']}")
    sys.exit(0 if report.overall in ("PASS", "WARN") else 2)


if __name__ == "__main__":
    main()

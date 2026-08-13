#!/usr/bin/env python
"""Gate the disba reference dispersion curve against closed-form anchors
(runs in the geoval venv):

    venv/bin/python benchmarks/dispersion_layered/compare_dispersion.py

This verifies the *reference curve itself* (verify-the-verifier): before any
MASW pick can be gated against the disba forward curve (the Phase-4 pilot
item), the curve must be shown to obey the physics it is trusted to encode.

Gates (rationales inline; measured values in README.md):
- mode existence & physical bounds: no NaNs; V_R(layer) <= c(f) <= V_R(halfspace)
- low-frequency limit:  c(0.05 Hz) within 0.5% of the half-space Rayleigh velocity
- high-frequency limit: c(100 Hz) within 0.2% of the layer Rayleigh velocity
- normal dispersion: c(f) monotone decreasing (up to measured root-finder noise)
"""
import json
import sys
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "scripts"))
import figstyle  # noqa: E402

from geoval.benchmarks.dispersion import halfspace_rayleigh_velocity  # noqa: E402
from geoval.checks import Check, Report, Tolerance  # noqa: E402

OUT = Path(__file__).parent / "out"
COMMAND = "venv/bin/python benchmarks/dispersion_layered/compare_dispersion.py"


def main():
    meta = json.loads((OUT / "disba_meta.json").read_text())
    report = Report("layered dispersion: disba curve vs closed-form anchors", OUT)

    if meta["status"] == "skipped":
        report.add(Check.skip("disba layered dispersion curve", meta["reason"]))
        paths = report.write(command=COMMAND,
                             inputs={"disba_meta": OUT / "disba_meta.json"},
                             params=meta)
        print(f"{report.overall}: {paths['md']}")
        return 0

    curve = np.load(OUT / "disba_curve.npz")
    freqs, c = curve["freqs"], curve["c"]
    model = meta["model"]
    vr_layer = halfspace_rayleigh_velocity(model["vp_m_s"][0], model["vs_m_s"][0])
    vr_hs = halfspace_rayleigh_velocity(model["vp_m_s"][-1], model["vs_m_s"][-1])

    report.add(Check.evaluate(
        "mode existence and physical bounds",
        {"nan_frac": float(np.mean(np.isnan(c))),
         "bound_low_rel": float((np.nanmin(c) - vr_layer) / vr_layer),
         "bound_high_rel": float((np.nanmax(c) - vr_hs) / vr_hs),
         "vr_layer": vr_layer, "vr_halfspace": vr_hs},
        [Tolerance("nan_frac", "<=", 0.0,
                   "the fundamental mode exists across the sampled band for "
                   "this model (measured); a NaN means the disba call or the "
                   "frequency re-alignment in geoval.benchmarks.dispersion "
                   "broke — a harness gate, not physics"),
         Tolerance("bound_low_rel", ">=", -1e-3,
                   "fundamental-mode phase velocity is bounded below by the "
                   "layer Rayleigh velocity; 1e-3 slack covers measured disba "
                   "root noise (handbook ch. 08 source ii)"),
         Tolerance("bound_high_rel", "<=", 1e-3,
                   "phase velocity is bounded above by the half-space Rayleigh "
                   "velocity, same measured-noise slack (ch. 08 source ii)")]))

    i_lo = int(np.argmin(np.abs(freqs - meta["f_lo_hz"])))
    i_hi = int(np.argmin(np.abs(freqs - meta["f_hi_hz"])))
    report.add(Check.evaluate(
        "low-frequency limit (half-space Rayleigh velocity)",
        {"lowf_rel_err": float(abs(c[i_lo] / vr_hs - 1.0)),
         "c_at_f_lo": float(c[i_lo]), "vr_halfspace": vr_hs},
        [Tolerance("lowf_rel_err", "<", 0.005,
                   "0.2% disba-vs-closed-form band (extras cross-check, "
                   "tests/test_dispersion_reflectivity.py) plus the measured "
                   "~0.1% finite-wavelength bias at h/lambda ~ 1e-3, with "
                   "margin (handbook ch. 08 source ii)")]))
    report.add(Check.evaluate(
        "high-frequency limit (layer Rayleigh velocity)",
        {"highf_rel_err": float(abs(c[i_hi] / vr_layer - 1.0)),
         "c_at_f_hi": float(c[i_hi]), "vr_layer": vr_layer},
        [Tolerance("highf_rel_err", "<", 0.002,
                   "the 0.2% disba-vs-closed-form agreement measured by the "
                   "extras cross-check (handbook ch. 08 source ii)")]))

    report.add(Check.evaluate(
        "normal dispersion (monotonicity)",
        {"max_upstep_rel": float(max(0.0, float(np.max(np.diff(c))))
                                 / np.nanmin(c))},
        [Tolerance("max_upstep_rel", "<=", 1e-3,
                   "c(f) must decrease for this stiffening-with-depth model; "
                   "measured disba root-finder noise at the flat asymptote is "
                   "7e-7 relative, so 1e-3 still fails any real mode-crossing "
                   "artifact (ch. 08 source ii)")]))

    figstyle.apply("paper")
    import matplotlib.pyplot as plt  # noqa: E402
    fig, ax = plt.subplots(figsize=(6.5, 4))
    ax.semilogx(freqs, c, color=figstyle.COLORS["pred"],
                label="disba fundamental mode")
    ax.axhline(vr_hs, color=figstyle.COLORS["true"], linestyle="--",
               label=f"closed-form $V_R$ half-space = {vr_hs:.1f} m/s")
    ax.axhline(vr_layer, color=figstyle.COLORS["true"], linestyle=":",
               label=f"closed-form $V_R$ layer = {vr_layer:.1f} m/s")
    ax.set_xlabel("Frequency (Hz)")
    ax.set_ylabel("Phase velocity (m/s)")
    ax.set_title("Rayleigh dispersion: 20 m Vs=500 layer over Vs=1000 half-space")
    ax.legend(loc="center left")
    fig_path = figstyle.save(
        fig, report.figures_dir / "fig_dispersion_curve.png",
        command=COMMAND,
        inputs={"disba_curve": str(OUT / "disba_curve.npz")},
        params=meta, mode="paper", image_heavy=False)
    report.results[0].figures.append(fig_path)

    paths = report.write(command=COMMAND,
                         inputs={"disba_curve": OUT / "disba_curve.npz",
                                 "disba_meta": OUT / "disba_meta.json"},
                         params=meta)
    print(f"{report.overall}: {paths['md']}")
    # SKIP exits 0 here (unlike greens): a missing optional backend is the
    # documented outcome, not a make failure. The promote guard refuses SKIP
    # reports, so a skipped run can never be published to results/.
    return 0 if report.overall in ("PASS", "WARN", "SKIP") else 2


if __name__ == "__main__":
    sys.exit(main())

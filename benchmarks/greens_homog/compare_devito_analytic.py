#!/usr/bin/env python
"""Compare the Devito homogeneous run against the analytic 2D line-source
solution and write the verification report (runs in the geoval venv):

    venv/bin/python benchmarks/greens_homog/compare_devito_analytic.py

Gates (rationales inline; see also README.md):
- traveltime: xcorr lag between simulated and analytic trace < 1% of r/c
- waveform shape: NCC >= 0.99 per offset (scale-invariant)
- cylindrical spreading: peak(far)/peak(near) vs analytic ratio, < 5%

Absolute amplitude is deliberately NOT gated: the source-injection
normalization is a solver convention (an assumptions-register row, handbook
ch. 06), so the amplitude evidence is carried by the injection-scale-free
spreading ratio. The measured global scale is reported as a diagnostic.
"""
import json
import sys
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "scripts"))
import figstyle  # noqa: E402

from geoval.benchmarks.greens import acoustic_2d, ricker  # noqa: E402
from geoval.checks import Check, Report, Tolerance  # noqa: E402
from geoval.metrics.traveltime import xcorr_lag  # noqa: E402
from geoval.metrics.waveform import ncc  # noqa: E402

HERE = Path(__file__).parent
OUT = HERE / "out"


def main():
    shot = np.load(OUT / "devito_shot.npz")
    meta = json.loads((OUT / "devito_meta.json").read_text())
    t, sim, offsets = shot["t"], shot["traces"], shot["offsets"]
    c, dt = meta["c"], meta["dt"]

    wavelet = ricker(meta["f0"], meta["t0"])
    _, ana, _ = acoustic_2d(offsets, t, wavelet, c)

    report = Report("homogeneous 2D acoustic: Devito vs analytic line source", OUT)

    tt_tol = Tolerance("traveltime_rel_err", "<", 0.01,
                       "cross-solver traveltime band (<1%), Manuscript-2 "
                       "validation plan §4.1")
    ncc_tol = Tolerance("ncc", ">=", 0.99,
                        "waveform-shape floor (handbook ch. 08 source iii); "
                        "scale-invariant, so unaffected by injection scaling")
    for j, r in enumerate(offsets):
        lag = xcorr_lag(sim[:, j], ana[:, j], dt)
        metrics = {"traveltime_rel_err": abs(lag) / (r / c),
                   "traveltime_lag_ms": lag * 1e3,
                   "ncc": ncc(sim[:, j], ana[:, j])}
        report.add(Check.evaluate(f"trace @ {r:.0f} m", metrics,
                                  [tt_tol, ncc_tol]))

    peaks_sim = np.max(np.abs(sim), axis=0)
    peaks_ana = np.max(np.abs(ana), axis=0)
    ratio_sim = peaks_sim[-1] / peaks_sim[0]
    ratio_ana = peaks_ana[-1] / peaks_ana[0]
    scale = float(np.mean(peaks_sim / peaks_ana))
    cell_area = meta["dx"] ** 2
    report.add(Check.evaluate(
        "cylindrical spreading",
        {"spreading_rel_err": abs(ratio_sim / ratio_ana - 1.0),
         "ratio_sim": ratio_sim, "ratio_ana": ratio_ana,
         "global_scale_sim_over_ana": scale,
         "scale_over_cell_area": scale / cell_area},
        [Tolerance("spreading_rel_err", "<", 0.05,
                   "in-band amplitude band (<5%) applied to the "
                   "injection-scale-free far/near peak ratio, Manuscript-2 "
                   "validation plan §4.1")],
        details="global scale is a solver injection convention (register row): "
                "measured scale equals the grid cell area dx·dz to ~0.1%, i.e. "
                "Devito's inject corresponds to a continuum source of strength "
                "(dx·dz)·s(t)·δ(x) under this PDE form. Deliberately ungated; "
                "scale_over_cell_area ≈ 1 records the measured convention."))

    figstyle.apply("paper")
    import matplotlib.pyplot as plt
    fig, axes = plt.subplots(len(offsets), 1, figsize=(6.5, 7), sharex=True)
    for j, (ax, r) in enumerate(zip(axes, offsets)):
        ax.plot(t, sim[:, j] / peaks_sim[j], color=figstyle.COLORS["pred"],
                label="Devito (normalized)")
        ax.plot(t, ana[:, j] / peaks_ana[j], color=figstyle.COLORS["true"],
                linestyle="--", label="analytic (normalized)")
        ax.set_ylabel(f"{r:.0f} m")
        if j == 0:
            ax.legend(loc="upper right")
    axes[-1].set_xlabel("Time (s)")
    fig.suptitle("Homogeneous 2D acoustic: Devito vs analytic")
    fig_path = figstyle.save(
        fig, report.figures_dir / "fig_overlay_traces.png",
        command="venv/bin/python benchmarks/greens_homog/compare_devito_analytic.py",
        inputs={"devito_shot": str(OUT / "devito_shot.npz")},
        params=meta, mode="paper", image_heavy=False)
    report.results[0].figures.append(fig_path)

    paths = report.write(
        command="venv/bin/python benchmarks/greens_homog/compare_devito_analytic.py",
        inputs={"devito_shot": OUT / "devito_shot.npz",
                "devito_meta": OUT / "devito_meta.json"},
        params=meta)
    print(f"{report.overall}: {paths['md']}")
    sys.exit(0 if report.overall in ("PASS", "WARN") else 2)


if __name__ == "__main__":
    main()

"""figstyle — one shared style for every manuscript figure.

Single source of truth in code for the figure spec
(``references/figure-style-spec.md``). Import this from any figure-generation
script instead of copy-pasting ``plt.rcParams.update({...})`` blocks.

Typical use::

    import figstyle
    figstyle.apply("paper")            # or "presentation"
    fig, ax = plt.subplots()
    ax.plot(t, das, color=figstyle.COLORS["das"], alpha=0.25, label="DAS input")
    ax.plot(t, pred, color=figstyle.COLORS["pred"], label="Prediction")
    figstyle.save(fig, "figures/Figure09_x.pdf",
                  command="python scripts/plot_x.py --shot 9",
                  inputs={"raw": "/data/shot009.npy"},
                  params={"shot": 9}, mode="paper", image_heavy=False)

The two modes and all numbers below are kept in lockstep with
``references/figure-style-spec.md`` — change both together.

Dependencies: matplotlib (required). plotly is optional and imported lazily;
only ``plotly_template`` / saving a plotly figure needs it.
"""
from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path

import matplotlib as mpl
import matplotlib.pyplot as plt

# --------------------------------------------------------------------------- #
# Spec constants (mirror references/figure-style-spec.md)
# --------------------------------------------------------------------------- #

FONT_FAMILY = "DejaVu Sans"

#: rcParams overrides per mode, layered on top of paper.mplstyle.
MODES = {
    "paper": {
        "font.family": FONT_FAMILY,
        "font.size": 8,
        "axes.titlesize": 9,
        "axes.titleweight": "normal",
        "axes.labelsize": 9,
        "axes.linewidth": 0.8,
        "xtick.labelsize": 8,
        "ytick.labelsize": 8,
        "legend.fontsize": 8,
        "lines.linewidth": 1.0,
        "savefig.dpi": 300,
    },
    "presentation": {
        "font.family": FONT_FAMILY,
        "font.size": 18,
        "axes.titlesize": 22,
        "axes.titleweight": "bold",
        "axes.labelsize": 20,
        "axes.linewidth": 1.0,
        "xtick.labelsize": 18,
        "ytick.labelsize": 18,
        "legend.fontsize": 18,
        "lines.linewidth": 2.6,
        "savefig.dpi": 200,
    },
}

#: Colormap by data type — pick from the data, not by habit.
CMAP = {
    "image": "viridis",     # sequential magnitude (velocity, spectra)
    "seismic": "seismic",   # zero-symmetric amplitude
    "diff": "RdBu",         # zero-centered residual / difference
}

#: Deprecated colormaps the linter flags (rule F2).
DEPRECATED_CMAPS = ("jet",)

#: Trace color convention (DAS / prediction / true geophone).
COLORS = {
    "das": "royalblue",
    "pred": "red",
    "true": "green",
}

#: Default DAS-input transparency.
DAS_ALPHA = 0.25

_STYLE_FILE = Path(__file__).resolve().parent / "paper.mplstyle"


# --------------------------------------------------------------------------- #
# Style application
# --------------------------------------------------------------------------- #

def apply(mode: str = "paper") -> dict:
    """Apply the project figure style for ``mode`` ('paper' or 'presentation').

    Loads ``paper.mplstyle`` as the base (if present next to this module) and
    layers the mode overrides on top. Returns the override dict that was applied.
    """
    if mode not in MODES:
        raise ValueError(f"unknown mode {mode!r}; expected one of {list(MODES)}")
    if _STYLE_FILE.exists():
        plt.style.use(str(_STYLE_FILE))
    overrides = MODES[mode]
    mpl.rcParams.update(overrides)
    return dict(overrides)


def symmetric_clip(data, pct: float = 97.0):
    """Return ``(vmin, vmax)`` clipped symmetrically about zero.

    Use for seismic-amplitude and difference displays so zero maps to the
    colormap centre. ``pct`` is the percentile of |data| used as the limit.
    """
    import numpy as np

    a = np.abs(np.asarray(data, dtype=float))
    a = a[np.isfinite(a)]
    v = float(np.percentile(a, pct)) if a.size else 1.0
    if v == 0.0:
        v = 1.0
    return -v, v


def plotly_template(mode: str = "paper"):
    """Return (and register) a plotly template matching ``mode``.

    Registered under the name ``mode`` in ``plotly.io.templates`` so callers can
    also do ``fig.update_layout(template="paper")``. Requires plotly.
    """
    import plotly.graph_objects as go
    import plotly.io as pio

    m = MODES[mode]
    base = int(m["font.size"])
    tmpl = go.layout.Template(
        layout=dict(
            font=dict(family=FONT_FAMILY, size=base),
            title=dict(font=dict(size=int(m["axes.titlesize"]))),
            xaxis=dict(
                title=dict(font=dict(size=int(m["axes.labelsize"]))),
                tickfont=dict(size=int(m["xtick.labelsize"])),
            ),
            yaxis=dict(
                title=dict(font=dict(size=int(m["axes.labelsize"]))),
                tickfont=dict(size=int(m["ytick.labelsize"])),
            ),
            legend=dict(font=dict(size=int(m["legend.fontsize"]))),
            colorway=[COLORS["pred"], COLORS["das"], COLORS["true"]],
            paper_bgcolor="white",
            plot_bgcolor="white",
        )
    )
    pio.templates[mode] = tmpl
    return tmpl


# --------------------------------------------------------------------------- #
# Saving (figure + JSON sidecar, always together)
# --------------------------------------------------------------------------- #

def _is_plotly(fig) -> bool:
    return type(fig).__module__.startswith("plotly")


def save(fig, out_path, *, command: str, inputs: dict | None = None,
         params: dict | None = None, mode: str = "paper",
         image_heavy: bool = True, colormap: str | None = None,
         script: str | None = None) -> Path:
    """Save ``fig`` and write its reproducibility JSON sidecar in one call.

    Works for both a matplotlib ``Figure`` and a plotly ``Figure`` (dispatched
    on type). The sidecar has the same basename as the figure and records
    everything needed to regenerate the *identical* figure later — the exact
    ``command``, the ``script`` path, every input under ``inputs`` (input_files),
    every option under ``params`` (parameters), and the style under plot_settings
    (see references/figure-style-spec.md §7). Pass the full invocation as
    ``command`` and every result-affecting option in ``params`` so the figure is
    truly reproducible. Saving this way means the sidecar can never be forgotten.

    ``out_path`` extension is honoured if given; otherwise ``.pdf`` is used for
    paper line-heavy figures and ``.png`` everywhere else.
    """
    out_path = Path(out_path)
    if out_path.suffix.lower() not in (".pdf", ".png"):
        ext = ".pdf" if (mode == "paper" and not image_heavy) else ".png"
        out_path = out_path.with_suffix(ext)
    out_path.parent.mkdir(parents=True, exist_ok=True)

    dpi = int(MODES[mode]["savefig.dpi"])

    if _is_plotly(fig):
        # plotly: dpi-equivalent via scale (assume ~100 px/in baseline)
        fig.write_image(str(out_path), scale=max(1, dpi // 100))
        size = [fig.layout.width, fig.layout.height]
    else:
        fig.savefig(str(out_path), dpi=dpi, bbox_inches="tight",
                    facecolor="white")
        size = [round(float(x), 3) for x in fig.get_size_inches()]

    meta = {
        "generation": {
            "command": command,
            "script": script or _caller_script(),
            "timestamp_utc": datetime.now(timezone.utc).isoformat(),
            "output_figure": str(out_path.resolve()),
        },
        "input_files": inputs or {},
        "parameters": params or {},
        "plot_settings": {
            "mode": mode,
            "dpi": dpi,
            "figure_size_inches": size,
            "colormap": colormap,
        },
    }
    sidecar = out_path.with_suffix(".json")
    with open(sidecar, "w") as fh:
        json.dump(meta, fh, indent=2)
    return out_path


def _caller_script() -> str:
    """Best-effort absolute path of the script that called save()."""
    import inspect

    for frame in inspect.stack():
        fn = frame.filename
        if fn and Path(fn).name != "figstyle.py" and not fn.startswith("<"):
            return str(Path(fn).resolve())
    return ""

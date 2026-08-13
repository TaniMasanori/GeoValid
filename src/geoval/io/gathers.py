"""Loaders for converted .npy gathers (the GeoDAS OUTPUT_Converted layout).

geoval only *reads* converted data — the conversion itself lives in GeoDAS
and is verified there by its golden-master suite.
"""
from __future__ import annotations

from pathlib import Path

import numpy as np

#: filename stems of the GeoDAS OUTPUT_Converted per-shot artifact set
_GEODAS_STEMS = (
    "das_strain_rate",
    "data_geo_velocity",
    "data_das_coords_xyz",
    "data_das_metadata",
    "geophone_labels",
)


def load_converted(outdir, index: int) -> dict:
    """Load one shot's converted arrays: {stem: array} for the files present.

    ``index`` is the shot number in the 3-digit filename convention
    (``das_strain_rate_001.npy``). Raises if *nothing* is found — an empty
    result must be visible, not an empty dict quietly passed downstream.
    """
    outdir = Path(outdir)
    found = {}
    for stem in _GEODAS_STEMS:
        f = outdir / f"{stem}_{index:03d}.npy"
        if f.exists():
            found[stem] = np.load(f, allow_pickle=False)
    if not found:
        raise FileNotFoundError(f"no *_{index:03d}.npy arrays in {outdir}")
    return found

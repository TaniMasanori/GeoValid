"""SPECFEM output readers: .semv seismograms and STATIONS files.

Behavior-pinned against GeoDAS ``das_utils.load_semv_file`` (column 0 = time,
column 1 = value) by fixture tests. The STATIONS reader takes an explicit
``dims`` argument because the 2D and 3D file layouts put x in different
columns — a documented convention hazard (handbook ch. 06 register):

- 2D (SPECFEM2D):  name  network  x  z ...              -> x at index 2
- 3D (SPECFEM3D):  name  network  y(lat)  x(lon)  elev  burial -> x at index 3
"""
from __future__ import annotations

from pathlib import Path

import numpy as np


def read_semv(path):
    """Read one SPECFEM ascii seismogram; returns (t, v).

    Note the physics trap: files under a network named "DAS" still hold
    particle velocity — the network name is a label, not a unit statement
    (handbook ch. 06).
    """
    data = np.loadtxt(path)
    if data.ndim != 2 or data.shape[1] < 2:
        raise ValueError(f"{path}: expected 2-column time/value ascii, "
                         f"got shape {data.shape}")
    return data[:, 0], data[:, 1]


def read_stations(path, dims: int):
    """Parse a STATIONS file; returns {station_name: info dict}.

    ``dims`` must be 2 or 3 and is deliberately not guessed from the file —
    both layouts parse silently under the wrong assumption, corrupting every
    offset downstream.
    """
    if dims not in (2, 3):
        raise ValueError(f"dims must be 2 or 3, got {dims!r}")
    stations = {}
    for line in Path(path).read_text().splitlines():
        p = line.split()
        if len(p) < 4 or line.lstrip().startswith("#"):
            continue
        if dims == 2:
            info = {"network": p[1], "x": float(p[2]), "z": float(p[3])}
        else:
            info = {"network": p[1], "y": float(p[2]), "x": float(p[3])}
            if len(p) >= 6:
                info["elevation"] = float(p[4])
                info["burial"] = float(p[5])
        stations[p[0]] = info
    return stations


def load_gather(rundir, dims: int, network: str = "DAS",
                component: str = "BXX", suffix: str = "semv",
                src_x: float = 0.0, stations_path=None):
    """Assemble an offset-sorted gather from a SPECFEM run directory.

    Looks for ``OUTPUT_FILES/{network}.{station}.{component}.{suffix}`` for
    every station of ``network`` in DATA/STATIONS (or ``stations_path``).
    Returns (offsets, t, gather(nt, nch)); missing per-station files are
    skipped, but zero matched files raises — an empty gather must never
    silently look like a quiet one.
    """
    rundir = Path(rundir)
    stations_path = Path(stations_path) if stations_path else rundir / "DATA" / "STATIONS"
    stations = read_stations(stations_path, dims)
    records = []
    for name, info in stations.items():
        if info["network"] != network:
            continue
        f = rundir / "OUTPUT_FILES" / f"{network}.{name}.{component}.{suffix}"
        if f.exists():
            records.append((info["x"] - src_x, f))
    if not records:
        raise FileNotFoundError(
            f"no {network}.*.{component}.{suffix} files under {rundir}/OUTPUT_FILES "
            f"matching STATIONS ({stations_path})")
    records.sort()
    t, first = read_semv(records[0][1])
    gather = np.empty((t.size, len(records)))
    gather[:, 0] = first
    offsets = np.empty(len(records))
    offsets[0] = records[0][0]
    for j, (off, f) in enumerate(records[1:], start=1):
        _, v = read_semv(f)
        gather[:, j] = v[: t.size]
        offsets[j] = off
    return offsets, t, gather

"""Lamb's problem via Gar6more2D, wrapped as an external tool (ch. 07b).

Gar6more2D (Diaz & Ezziani, INRIA) computes analytical 2D solutions for
homogeneous and bi-layered media with a free or coupled interface via
Cagniard-de Hoop — the same solution family SPECFEM validates against.
It is a Fortran code treated like any external solver: geoval locates a
built executable and parses its output, and reports SKIP-with-reason until
one exists. Deliberately NOT reimplemented in-house: a hand-written
Cagniard-de Hoop code would itself need validating against Gar6more2D.

Build instructions: benchmarks/lamb_halfspace/README.md. Point
``GAR6MORE2D_BIN`` (env var or argument) at the built executable.
"""
from __future__ import annotations

import os
import shutil
from pathlib import Path

from .dispersion import BackendUnavailable


def find_executable(exe: str | os.PathLike | None = None) -> Path:
    """Locate the Gar6more2D executable or raise BackendUnavailable."""
    candidates = [exe, os.environ.get("GAR6MORE2D_BIN"),
                  shutil.which("Gar6more2D")]
    for c in candidates:
        if c and Path(c).is_file():
            return Path(c)
    raise BackendUnavailable(
        "Gar6more2D not built/found: set GAR6MORE2D_BIN or see "
        "benchmarks/lamb_halfspace/README.md for build instructions")


def run_halfspace(config: dict, exe: str | os.PathLike | None = None):
    """Run Gar6more2D for an elastic half-space Lamb configuration.

    Not yet wired: the input-deck writer and output parser are written
    against a *built* Gar6more2D so the format is verified against the real
    tool rather than assumed from documentation (the ch. 06 rule: measure
    conventions, don't assert them). Until then this raises
    BackendUnavailable, which check scripts convert to SKIP-with-reason.
    """
    find_executable(exe)   # raises with the build hint if absent
    raise BackendUnavailable(
        "Gar6more2D executable found, but the geoval input/output adapter is "
        "not yet wired (Phase 3 follow-up: verify deck format and column "
        "layout against the built tool before parsing).")

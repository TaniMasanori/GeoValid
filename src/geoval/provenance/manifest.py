"""RunManifest: machine-written provenance for verification reports.

Field names follow the figstyle figure-sidecar contract (``generation`` /
``input_files`` / ``parameters``) so a report's manifest and a figure's sidecar
share one schema — see handbook ch. 05. Manifests are written by machines and
reconciled against by machines; nothing here is assembled by hand.
"""
from __future__ import annotations

import hashlib
import platform
import socket
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

_TRACKED_PACKAGES = ("geoval", "numpy", "scipy", "matplotlib")


def sha256_file(path: str | Path, chunk: int = 1 << 20) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        while True:
            block = fh.read(chunk)
            if not block:
                break
            h.update(block)
    return h.hexdigest()


def git_info(start: str | Path) -> dict | None:
    """Return {"root", "sha", "dirty"} for the repo containing ``start``, else None."""
    p = Path(start).resolve()
    if p.is_file():
        p = p.parent
    for parent in [p, *p.parents]:
        if (parent / ".git").exists():
            try:
                run = lambda *args: subprocess.run(  # noqa: E731
                    ["git", "-C", str(parent), *args],
                    capture_output=True, text=True, check=True,
                ).stdout.strip()
                return {
                    "root": str(parent),
                    "sha": run("rev-parse", "HEAD"),
                    "dirty": bool(run("status", "--porcelain")),
                }
            except (subprocess.CalledProcessError, OSError):
                return {"root": str(parent), "sha": None, "dirty": None}
    return None


def _package_versions() -> dict:
    from importlib.metadata import PackageNotFoundError, version

    out = {}
    for name in _TRACKED_PACKAGES:
        try:
            out[name] = version(name)
        except PackageNotFoundError:
            out[name] = None
    return out


def capture(command: str | None = None,
            inputs: dict[str, str | Path] | None = None,
            params: dict | None = None) -> dict:
    """Capture a run manifest.

    ``inputs`` maps a label to a file/directory path; files are sha256-hashed
    and each input's containing git repo (SHA + dirty flag) is recorded. A
    missing input is recorded as ``{"missing": true}`` rather than raising —
    the report layer surfaces it; provenance capture must never kill a run.
    """
    input_files: dict[str, dict] = {}
    for label, path in (inputs or {}).items():
        p = Path(path)
        entry: dict = {"path": str(p.resolve())}
        if p.is_file():
            entry["sha256"] = sha256_file(p)
            entry["bytes"] = p.stat().st_size
        elif p.is_dir():
            entry["directory"] = True
        else:
            entry["missing"] = True
        repo = git_info(p if p.exists() else p.parent)
        if repo:
            entry["git"] = repo
        input_files[label] = entry

    self_repo = git_info(Path(__file__))
    generation = {
        "command": command or " ".join(sys.argv),
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "host": socket.gethostname(),
        "python": platform.python_version(),
        "packages": _package_versions(),
        "geoval_git": self_repo,
    }
    return {
        "generation": generation,
        "input_files": input_files,
        "parameters": params or {},
    }

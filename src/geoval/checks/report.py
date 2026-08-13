"""Report: aggregate CheckResults into report.md + report.json (+ figures/).

``report.json`` is machine-readable and embeds the run manifest under the same
field names as the figstyle figure sidecar (generation / input_files /
parameters). ``report.md`` is the human artifact attached to a result. The
overall status is the worst member status — see handbook chs. 00 and 08.
"""
from __future__ import annotations

import json
from pathlib import Path

from ..provenance import manifest as _manifest
from .core import CheckResult, worst_status

_BADGE = {"PASS": "✅", "WARN": "⚠️", "SKIP": "⏭️", "FAIL": "❌"}


class Report:
    def __init__(self, title: str, outdir: str | Path):
        self.title = title
        self.outdir = Path(outdir)
        self.outdir.mkdir(parents=True, exist_ok=True)
        self.results: list[CheckResult] = []

    @property
    def figures_dir(self) -> Path:
        d = self.outdir / "figures"
        d.mkdir(parents=True, exist_ok=True)
        return d

    def add(self, result: CheckResult) -> "Report":
        self.results.append(result)
        return self

    @property
    def overall(self) -> str:
        return worst_status(r.status for r in self.results)

    def write(self, command: str | None = None,
              inputs: dict | None = None, params: dict | None = None) -> dict:
        """Write report.json and report.md; returns their paths."""
        man = _manifest.capture(command=command, inputs=inputs, params=params)
        payload = {
            "title": self.title,
            "overall": self.overall,
            "checks": [r.to_dict() for r in self.results],
            **man,
        }
        json_path = self.outdir / "report.json"
        json_path.write_text(json.dumps(payload, indent=2, default=str) + "\n")

        md_path = self.outdir / "report.md"
        md_path.write_text(self._markdown(man))
        return {"md": md_path, "json": json_path}

    def _markdown(self, man: dict) -> str:
        gen = man["generation"]
        lines = [
            f"# Verification report — {self.title}",
            "",
            f"**Overall: {_BADGE[self.overall]} {self.overall}**",
            "",
            f"- Generated: {gen['timestamp_utc']} on {gen['host']}",
            f"- Command: `{gen['command']}`",
        ]
        repo = gen.get("geoval_git") or {}
        if repo.get("sha"):
            dirty = " (dirty)" if repo.get("dirty") else ""
            lines.append(f"- geoval: {repo['sha'][:12]}{dirty}")
        if man["input_files"]:
            lines.append("- Inputs:")
            for label, entry in man["input_files"].items():
                tag = entry.get("sha256", "")[:12] if entry.get("sha256") else \
                    ("directory" if entry.get("directory") else "MISSING")
                lines.append(f"  - {label}: `{entry['path']}` ({tag})")
        lines += ["", "## Summary", "",
                  "| Check | Status | Details |", "|---|---|---|"]
        for r in self.results:
            detail = r.details.splitlines()[0] if r.details else ""
            lines.append(f"| {r.name} | {_BADGE[r.status]} {r.status} | {detail} |")

        for r in self.results:
            lines += ["", f"## {r.name} — {_BADGE[r.status]} {r.status}", ""]
            if r.details:
                lines += [r.details, ""]
            if r.tolerances:
                lines += ["| Metric | Value | Gate | Status | Rationale |",
                          "|---|---|---|---|---|"]
                for tol in r.tolerances:
                    value = r.metrics.get(tol.metric)
                    shown = f"{value:.4g}" if isinstance(value, float) else str(value)
                    lines.append(
                        f"| {tol.metric} | {shown} | {tol.op} {tol.value:g} "
                        f"| {tol.check(value)} | {tol.rationale} |")
                extra = {k: v for k, v in r.metrics.items()
                         if k not in {t.metric for t in r.tolerances}}
                if extra:
                    shown = ", ".join(f"{k}={v:.4g}" if isinstance(v, float)
                                      else f"{k}={v}" for k, v in extra.items())
                    lines += ["", f"Ungated diagnostics: {shown}"]
            for fig in r.figures:
                rel = Path(fig)
                try:
                    rel = rel.relative_to(self.outdir)
                except ValueError:
                    pass
                lines += ["", f"![{rel.stem}]({rel})"]
        lines.append("")
        return "\n".join(lines)

#!/usr/bin/env python3
"""
figure_lint.py — audit figure-generation scripts against the project figure spec.

Purpose
-------
The project figure standard lives in references/figure-style-spec.md and in the
shared module figstyle.py. This linter turns that standard into a command so
drift (hardcoded fonts, jet colormaps, missing colorbars/sidecars) is caught
instead of slipping into the figure set. Advisory only — it never edits files.
Standard library only; designed to be copied into the project.

Checks (each finding cites file:line and a rule tag)
----------------------------------------------------
  F1  Hardcoded style: `plt.rcParams.update(` / `rcParams[...] =` / `font.size`
      literals in a script that does not call `figstyle.apply(...)`.
  F2  Deprecated colormap: cmap='jet' (and other entries in DEPRECATED_CMAPS).
  F3  Magic figsize/dpi: `figsize=(...)` or `dpi=<int>` literals (prefer the mode
      defaults via figstyle). Reported as a soft hint.
  F4  Missing sidecar: a `savefig(` / `write_image(` with no JSON sidecar written
      in the same file (neither `figstyle.save(` nor `json.dump(`).
  F5  Missing colorbar: a `pcolormesh(`/`imshow(` with no `colorbar(` in the file.

Usage
-----
  python3 figure_lint.py scripts/visualization/*.py
  python3 figure_lint.py --only F2,F4 scripts/plot_patch_creation_manuscript.py
  python3 figure_lint.py            # default glob: scripts/**/plot_*.py + visualization

Exit code is the number of findings (capped at 250), so it can gate a build.
"""
from __future__ import annotations

import argparse
import glob
import re
import sys

DEPRECATED_CMAPS = ("jet",)

DEFAULT_GLOBS = ["scripts/**/plot_*.py", "scripts/visualization/*.py"]

ALL_RULES = ["F1", "F2", "F3", "F4", "F5"]

# --- regexes -------------------------------------------------------------- #
RE_RCPARAMS = re.compile(r"rcParams\s*(\.update\s*\(|\[)")
RE_FONTSIZE = re.compile(r"""['"]?font\.size['"]?\s*[:=]\s*\d""")
RE_APPLY = re.compile(r"figstyle\.apply\s*\(")
RE_CMAP_JET = re.compile(r"""cmap\s*=\s*['"]([A-Za-z_]+)['"]""")
RE_FIGSIZE = re.compile(r"figsize\s*=\s*\(")
RE_DPI = re.compile(r"\bdpi\s*=\s*\d")
RE_SAVE = re.compile(r"\.savefig\s*\(|\.write_image\s*\(")
RE_SIDECAR = re.compile(r"figstyle\.save\s*\(|json\.dump\s*\(")
RE_IMAGE = re.compile(r"\.(pcolormesh|imshow)\s*\(")
RE_COLORBAR = re.compile(r"colorbar\s*\(")


class Finding:
    __slots__ = ("path", "line", "rule", "msg")

    def __init__(self, path, line, rule, msg):
        self.path = path
        self.line = line
        self.rule = rule
        self.msg = msg

    def __str__(self):
        return f"{self.path}:{self.line}: [{self.rule}] {self.msg}"


def lint_file(path, rules):
    findings = []
    try:
        with open(path, "r", encoding="utf-8", errors="replace") as fh:
            lines = fh.readlines()
    except OSError as e:
        return [Finding(path, 0, "ERR", f"cannot read: {e}")]

    text = "".join(lines)
    uses_apply = bool(RE_APPLY.search(text))
    has_sidecar = bool(RE_SIDECAR.search(text))
    has_colorbar = bool(RE_COLORBAR.search(text))

    for i, line in enumerate(lines, 1):
        stripped = line.strip()
        if stripped.startswith("#"):
            continue

        if "F1" in rules and not uses_apply:
            if RE_RCPARAMS.search(line) or RE_FONTSIZE.search(line):
                findings.append(Finding(path, i, "F1",
                    "hardcoded style; call figstyle.apply('paper'|'presentation') instead"))

        if "F2" in rules:
            m = RE_CMAP_JET.search(line)
            if m and m.group(1) in DEPRECATED_CMAPS:
                findings.append(Finding(path, i, "F2",
                    f"deprecated colormap {m.group(1)!r}; use viridis (or figstyle.CMAP)"))

        if "F3" in rules and not uses_apply:
            if RE_FIGSIZE.search(line) or RE_DPI.search(line):
                findings.append(Finding(path, i, "F3",
                    "magic figsize/dpi literal; prefer the mode default via figstyle"))

        if "F4" in rules and RE_SAVE.search(line) and not has_sidecar:
            findings.append(Finding(path, i, "F4",
                "figure saved with no JSON sidecar; use figstyle.save() or write a .json"))

        if "F5" in rules and RE_IMAGE.search(line) and not has_colorbar:
            findings.append(Finding(path, i, "F5",
                "image plot (pcolormesh/imshow) with no colorbar() in file"))

    return findings


def main():
    p = argparse.ArgumentParser(description=__doc__,
                                formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("files", nargs="*", help="scripts to lint (globs ok)")
    p.add_argument("--only", default="", help="comma list of rules, e.g. F2,F4")
    args = p.parse_args()

    rules = [r.strip().upper() for r in args.only.split(",") if r.strip()] or ALL_RULES

    patterns = args.files or DEFAULT_GLOBS
    paths = []
    for pat in patterns:
        paths.extend(sorted(glob.glob(pat, recursive=True)))
    # de-dup, keep .py only
    seen = set()
    paths = [x for x in paths if x.endswith(".py") and not (x in seen or seen.add(x))]

    if not paths:
        print("no files matched", file=sys.stderr)
        return 0

    all_findings = []
    for path in paths:
        all_findings.extend(lint_file(path, rules))

    by_rule = {}
    for f in all_findings:
        by_rule.setdefault(f.rule, []).append(f)

    for rule in ALL_RULES + ["ERR"]:
        items = by_rule.get(rule)
        if not items:
            continue
        print(f"\n=== {rule} ({len(items)}) ===")
        for f in items:
            print(f)

    n = len(all_findings)
    print(f"\n{n} finding(s) across {len(paths)} file(s).")
    if n == 0:
        print("clean — all scanned scripts conform to the figure spec.")
    return min(n, 250)


if __name__ == "__main__":
    sys.exit(main())

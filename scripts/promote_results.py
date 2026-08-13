#!/usr/bin/env python
"""Promote benchmark outputs from gitignored out/ into the committed results/ tree.

    venv/bin/python scripts/promote_results.py [family ...]

For each family, copies report.md, report.json, and figures/*.png with their
same-basename .json sidecars from benchmarks/<family>/out/ to results/<family>/.
Input binaries (.npz) are not promoted — report.json carries their sha256, so
the provenance chain survives without the data.

A snapshot is only publishable if it would not mislead, so promotion REFUSES
unless the report:
- has overall PASS or WARN (a SKIP or FAIL is not a result to publish),
- was generated from a clean git tree (manifest dirty flag is false —
  otherwise the recorded SHA does not identify the code that ran),
- comes with at least one .png figure (committed figures are the point).

Absolute paths inside the promoted report.json and figure sidecars are kept
as-is: they are provenance records of the generating run, and rewriting them
would falsify the manifest.
"""
import json
import shutil
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
FAMILIES = ("greens_homog", "reflectivity_layered", "dispersion_layered")


def promote(out_dir: Path, dest_dir: Path) -> list[Path]:
    """Copy one family's report + figures; raise ValueError on any refusal."""
    report_json = out_dir / "report.json"
    if not report_json.is_file():
        raise ValueError(f"{report_json} not found — run the benchmark first")
    report = json.loads(report_json.read_text())

    overall = report.get("overall")
    if overall not in ("PASS", "WARN"):
        raise ValueError(f"overall is {overall!r}, need PASS or WARN")
    if report["generation"]["geoval_git"].get("dirty") is not False:
        raise ValueError("manifest records a dirty git tree — re-run this "
                         "benchmark from a clean tree")
    figures = sorted((out_dir / "figures").glob("*.png"))
    if not figures:
        raise ValueError("no .png figures in out/figures/")

    if dest_dir.exists():
        shutil.rmtree(dest_dir)
    (dest_dir / "figures").mkdir(parents=True)
    copied = []
    for name in ("report.md", "report.json"):
        copied.append(shutil.copy2(out_dir / name, dest_dir / name))
    for fig in figures:
        copied.append(shutil.copy2(fig, dest_dir / "figures" / fig.name))
        sidecar = fig.with_suffix(".json")
        if sidecar.is_file():
            copied.append(shutil.copy2(sidecar,
                                       dest_dir / "figures" / sidecar.name))
    return [Path(p) for p in copied]


def main(argv):
    families = argv or list(FAMILIES)
    unknown = set(families) - set(FAMILIES)
    if unknown:
        print(f"unknown families: {sorted(unknown)}; expected {FAMILIES}")
        return 1
    failed = False
    for fam in families:
        try:
            copied = promote(REPO / "benchmarks" / fam / "out",
                             REPO / "results" / fam)
        except ValueError as exc:
            print(f"REFUSED {fam}: {exc}")
            failed = True
        else:
            print(f"promoted {fam}: {len(copied)} files -> results/{fam}/")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

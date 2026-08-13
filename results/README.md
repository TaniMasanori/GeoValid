# results/ — curated benchmark snapshots

Committed snapshots of the benchmark verification reports and their figures,
promoted from the gitignored per-run `benchmarks/*/out/` directories. The
repo's position stands: `out/` holds per-run artifacts and stays untracked;
this tree holds the *curated* results the README and handbook cite.

Regenerate and re-promote with:

```
make benchmarks    # runs greens (conda devito), reflectivity (conda devito),
                   # dispersion (venv only)
make results       # promote out/ -> results/
```

Promotion (`scripts/promote_results.py`) refuses a snapshot unless the report

- has overall **PASS** or **WARN** (SKIP and FAIL are not results to publish),
- was generated from a **clean git tree** (the manifest's dirty flag is false,
  so the recorded SHA identifies the code that actually ran),
- comes with at least one `.png` figure.

Each family directory carries `report.md` (human-readable, figure links are
relative so they render here), `report.json` (the machine manifest: host,
timestamps, package versions, git SHA, sha256 of every input), and
`figures/*.png` with their same-basename `.json` reproducibility sidecars.

Input binaries (`.npz`) are not promoted; `report.json` records their sha256,
so a regenerated input can be verified byte-identical. Absolute paths inside
the promoted manifests and sidecars are kept as-is — they are provenance
records of the generating run, and rewriting them would falsify the manifest.

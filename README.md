# GeoValid

**Trust your geophysics results: a practical verification & validation (V&V) handbook and
Python toolkit that gate wave simulations, processing chains, and inversion/ML pipelines
against analytical solutions and independent tools — so every result carries evidence it
is numerically and physically sound before it is interpreted.**

GeoValid (package name `geoval`) covers the four stages of a computational-geophysics
workflow: forward simulation, data processing, inversion/ML, and reproducibility.

**Core axiom** (adopted from the Manuscript-2 validation plan): *every calculation is verified
against an established, publicly used independent tool or an analytical solution — never only
against this project's own code.*

The goal is that every simulation, processing, or inversion result carries evidence that it is
numerically and physically sound before it is interpreted.

## What lives here

| Part | Path | What it is |
|---|---|---|
| Handbook | `handbook/` | The methodology: per-stage V&V protocols as checklists + decision trees, grounded in the formal V&V literature (Oberkampf & Roy; Roache; ASME V&V 10/20) |
| Toolkit | `src/geoval/` | Checks/gates framework, comparison metrics, analytical benchmarks, IO adapters, provenance manifests |
| Benchmarks | `benchmarks/` | Runnable solver-vs-analytic comparisons (Green's functions, dispersion, reflectivity, Lamb's problem) |
| Results | `results/` | Curated snapshots of the benchmark reports + figures, promoted from clean-tree runs |
| Examples | `examples/` | `minimal_report/` (20-line intro) and `overthrust_pilot/` (retrofit of the SPECFEM Overthrust study) |

## Quickstart

```bash
make venv install    # python3 -m venv venv + requirements + pip install -e .
make test            # pytest
make lint            # ruff check
```

A verification run is a plain Python script: build `Check`s, add their results to a `Report`,
and `Report.write()` emits `report.md` + `report.json` + figures (each with a JSON sidecar).
Every `Tolerance` carries a mandatory `rationale` — see `handbook/08_gate_design.md` for why.

## Benchmark results

Curated snapshots of the verification reports live in [`results/`](results/), promoted
from clean-tree runs by `make benchmarks results`. Per-run `out/` stays untracked; the
promote step refuses dirty-tree, SKIP, or FAIL reports, so every committed snapshot is a
PASS/WARN from identifiable code.

| family | headline gates (measured) | report |
|---|---|---|
| Homogeneous 2D acoustic: Devito vs analytic line source | traveltime 0.025%, NCC ≥ 0.9999, spreading ratio 0.18% | [report](results/greens_homog/report.md) |
| 1D two-layer: Devito vs closed-form reflectivity | traveltime 0.10%, reflection coefficient 0.44%, shape NCC 0.99998 | [report](results/reflectivity_layered/report.md) |
| Layered Rayleigh dispersion: disba vs closed-form anchors | limit errors 0.105% (0.05 Hz) and 1.5e-7 (100 Hz), monotone | [report](results/dispersion_layered/report.md) |

![Devito vs analytic trace overlay](results/greens_homog/figures/fig_overlay_traces.png)

*Devito vs analytic line-source traces at 300–1200 m offsets (`greens_homog`).*

![Rayleigh dispersion curve vs closed-form anchors](results/dispersion_layered/figures/fig_dispersion_curve.png)

*disba fundamental mode for a 20 m Vs=500 layer over a Vs=1000 half-space, pinned by the
closed-form Rayleigh velocities at both frequency limits (`dispersion_layered`).*

## Handbook table of contents

- [00 How to use](handbook/00_how_to_use.md) — the minimum V&V per result; PASS/FAIL/WARN/SKIP vocabulary
- [01 Concepts & taxonomy](handbook/01_concepts_and_taxonomy.md) — verification vs validation vs UQ; error taxonomy
- [02 Forward simulation](handbook/02_stage1_forward_simulation.md) — benchmarks, convergence, boundary gates, reciprocity
- [03 Data processing](handbook/03_stage2_data_processing.md) — closed-form inputs, identities, adjoint/null tests, golden masters
- [04 Inversion / ML](handbook/04_stage3_inversion_ml.md) — gradient tests, inverse-crime avoidance, leakage, baselines
- [05 Reproducibility & provenance](handbook/05_stage4_reproducibility_provenance.md) — manifests, sidecars, tiered audits
- [06 Assumptions audit](handbook/06_assumptions_audit.md) — auditing a theory/package before trusting it
- [07 Benchmark catalog](handbook/07_benchmark_catalog.md) — the four analytical solution families
- [08 Gate design](handbook/08_gate_design.md) — how to choose quantitative acceptance criteria
- [09 When results look wrong](handbook/09_when_results_look_wrong.md) — debugging decision tree
- [References](handbook/references.md)

## Roadmap

Done (v0.1, 2026-08):

- Handbook: core chapters in full (concepts/taxonomy, assumptions audit, benchmark
  catalog, gate design); per-stage chapters as working checklists + decision trees
- Toolkit: checks/report framework (every tolerance requires a written rationale;
  reports carry a provenance manifest), independent metrics (traveltime, band-limited
  amplitude, NRMS/NCC, Kristeková time-frequency GOF), analytical Green's functions,
  exact 1D Goupillaud reflectivity, disba dispersion wrap, SPECFEM IO adapters
- Benchmarks passing end-to-end vs Devito: homogeneous 2D acoustic vs analytic line
  source (traveltime 0.025%, spreading 0.18%); 1D two-layer vs closed-form
  reflectivity (traveltime 0.10%, reflection coefficient 0.44%)
- Dispersion benchmark: disba reference curve verified against the closed-form
  half-space Rayleigh anchors at both frequency limits (0.105% / 1.5e-7), plus
  bounds and monotonicity gates; pyrocko `ahfullgreen` cross-check of the in-house
  Green's functions (extras test)
- Committed `results/` snapshots with figures, promoted by a guard that refuses
  dirty-tree, SKIP, or FAIL reports
- 59-test suite incl. mutation tests proving every gate can FAIL

Next:

- Lamb's problem adapter for Gar6more2D (Cagniard–de Hoop reference; build docs in
  `benchmarks/lamb_halfspace/`)
- MASW-extraction gate against the committed disba reference curve (pick the
  fundamental mode from a simulated gather; `benchmarks/dispersion_layered/README.md`)
- Pilot retrofit on a production SPECFEM3D study (boundary-accuracy, mesh-refinement,
  strain-identity, and dispersion gates as `geoval` checks)
- Deepen the per-stage handbook chapters from pilot experience
- CI, tutorials, and PyPI packaging for outside users

## Relationship to other repos

- `~/DASGeo_Optimization/docs/manuscript2/VALIDATION_PLAN_20260813.md` — a *project instance*
  of this methodology; that file stays the ledger of record for DASGeo and is never edited here.
- `~/Specfem_Kaetsu/scripts/` gate scripts (`post2d_gate.py`, `validate_f0_20_xzfine.py`,
  `strain_xcheck.py`, `post2d_dispersion.py`) — the originals this toolkit generalizes; each
  generalized check is equivalence-tested against the original's printed numbers.
- `~/GeoDAS` — reference `.semv` reader (`das_utils.load_semv_file`) and the golden-master
  test pattern.

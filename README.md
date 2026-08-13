# GeoValification

A verification & validation (V&V) methodology handbook and Python toolkit (`geoval`) for
computational geophysics research: forward simulation, data processing, inversion/ML, and
reproducibility.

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

## Relationship to other repos

- `~/DASGeo_Optimization/docs/manuscript2/VALIDATION_PLAN_20260813.md` — a *project instance*
  of this methodology; that file stays the ledger of record for DASGeo and is never edited here.
- `~/Specfem_Kaetsu/scripts/` gate scripts (`post2d_gate.py`, `validate_f0_20_xzfine.py`,
  `strain_xcheck.py`, `post2d_dispersion.py`) — the originals this toolkit generalizes; each
  generalized check is equivalence-tested against the original's printed numbers.
- `~/GeoDAS` — reference `.semv` reader (`das_utils.load_semv_file`) and the golden-master
  test pattern.

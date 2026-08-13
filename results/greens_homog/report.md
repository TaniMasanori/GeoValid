# Verification report — homogeneous 2D acoustic: Devito vs analytic line source

**Overall: ✅ PASS**

- Generated: 2026-08-13T22:55:33.787944+00:00 on masa-System-Product-Name
- Command: `venv/bin/python benchmarks/greens_homog/compare_devito_analytic.py`
- geoval: 179dc4bd7e9f
- Inputs:
  - devito_shot: `/home/masa/GeoValification/benchmarks/greens_homog/out/devito_shot.npz` (3ab8625a60d3)
  - devito_meta: `/home/masa/GeoValification/benchmarks/greens_homog/out/devito_meta.json` (4d206e416fa9)

## Summary

| Check | Status | Details |
|---|---|---|
| trace @ 300 m | ✅ PASS |  |
| trace @ 600 m | ✅ PASS |  |
| trace @ 900 m | ✅ PASS |  |
| trace @ 1200 m | ✅ PASS |  |
| cylindrical spreading | ✅ PASS | global scale is a solver injection convention (register row): measured scale equals the grid cell area dx·dz to ~0.1%, i.e. Devito's inject corresponds to a continuum source of strength (dx·dz)·s(t)·δ(x) under this PDE form. Deliberately ungated; scale_over_cell_area ≈ 1 records the measured convention. |

## trace @ 300 m — ✅ PASS

| Metric | Value | Gate | Status | Rationale |
|---|---|---|---|---|
| traveltime_rel_err | 0.0002494 | < 0.01 | PASS | cross-solver traveltime band (<1%), Manuscript-2 validation plan §4.1 |
| ncc | 1 | >= 0.99 | PASS | waveform-shape floor (handbook ch. 08 source iii); scale-invariant, so unaffected by injection scaling |

Ungated diagnostics: traveltime_lag_ms=-0.03741

![fig_overlay_traces](figures/fig_overlay_traces.png)

## trace @ 600 m — ✅ PASS

| Metric | Value | Gate | Status | Rationale |
|---|---|---|---|---|
| traveltime_rel_err | 0.00025 | < 0.01 | PASS | cross-solver traveltime band (<1%), Manuscript-2 validation plan §4.1 |
| ncc | 1 | >= 0.99 | PASS | waveform-shape floor (handbook ch. 08 source iii); scale-invariant, so unaffected by injection scaling |

Ungated diagnostics: traveltime_lag_ms=-0.07501

## trace @ 900 m — ✅ PASS

| Metric | Value | Gate | Status | Rationale |
|---|---|---|---|---|
| traveltime_rel_err | 0.0002497 | < 0.01 | PASS | cross-solver traveltime band (<1%), Manuscript-2 validation plan §4.1 |
| ncc | 1 | >= 0.99 | PASS | waveform-shape floor (handbook ch. 08 source iii); scale-invariant, so unaffected by injection scaling |

Ungated diagnostics: traveltime_lag_ms=-0.1124

## trace @ 1200 m — ✅ PASS

| Metric | Value | Gate | Status | Rationale |
|---|---|---|---|---|
| traveltime_rel_err | 0.0002491 | < 0.01 | PASS | cross-solver traveltime band (<1%), Manuscript-2 validation plan §4.1 |
| ncc | 0.9999 | >= 0.99 | PASS | waveform-shape floor (handbook ch. 08 source iii); scale-invariant, so unaffected by injection scaling |

Ungated diagnostics: traveltime_lag_ms=-0.1495

## cylindrical spreading — ✅ PASS

global scale is a solver injection convention (register row): measured scale equals the grid cell area dx·dz to ~0.1%, i.e. Devito's inject corresponds to a continuum source of strength (dx·dz)·s(t)·δ(x) under this PDE form. Deliberately ungated; scale_over_cell_area ≈ 1 records the measured convention.

| Metric | Value | Gate | Status | Rationale |
|---|---|---|---|---|
| spreading_rel_err | 0.001818 | < 0.05 | PASS | in-band amplitude band (<5%) applied to the injection-scale-free far/near peak ratio, Manuscript-2 validation plan §4.1 |

Ungated diagnostics: ratio_sim=0.49798744916915894, ratio_ana=0.4989, global_scale_sim_over_ana=24.97, scale_over_cell_area=0.9986

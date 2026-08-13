# dispersion_layered — planned MASW-vs-disba comparison

Status: **module + cross-checks done; runnable comparison lands with the
Overthrust pilot (Phase 4).**

Already in place:

- `geoval.benchmarks.dispersion.halfspace_rayleigh_velocity` — dependency-free
  Rayleigh-equation root (V_R/Vs = 0.9194 at ν = 0.25, tested).
- `geoval.benchmarks.dispersion.layered_rayleigh_dispersion` — disba wrap,
  SI units in/out (the disba km/g-cm⁻³/period convention is converted exactly
  once, inside the wrapper — register row).
- Cross-check test: disba's uniform-model limit matches the closed-form root
  to 0.2% (`tests/test_dispersion_reflectivity.py`, extras).

Planned comparison (generalizes `post2d_dispersion.py`'s single-number
0.92·Vs check to the full curve):

1. MASW phase-shift dispersion image from a simulated gather
   (`tune30_lvl500_stwide` DAS/geophone, or a dedicated layered Devito run).
2. Pick the fundamental mode across the well-excited band.
3. Gate: picked phase velocity within 2% of the disba forward curve for the
   model actually simulated (2% = picking repeatability of the phase-shift
   transform at this aperture; handbook ch. 08 source ii).

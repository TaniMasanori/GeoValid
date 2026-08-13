# dispersion_layered — disba reference curve vs closed-form anchors

Status: **runnable (reference-curve verification).**

```
make benchmark-dispersion       # venv only; no Devito needed
```

This family verifies the *reference curve itself* (verify-the-verifier):
before any MASW pick can be gated against the disba forward curve — the
Phase-4 pilot item, kept below — the curve must be shown to obey the physics
it is trusted to encode. If disba is absent the run reports SKIP with the
install hint and exits 0 (a missing optional backend is a documented outcome,
not a make failure); the promote step refuses SKIP reports, so a skipped run
can never be published to `results/`.

## Model

A 20 m low-velocity layer over a stiffer half-space (the program's Vs=500
near-surface context); both Poisson solids (ν = 0.25, vp = √3·vs).

| layer | thickness (m) | Vs (m/s) | Vp (m/s) | ρ (kg/m³) |
|---|---|---|---|---|
| 1 | 20 | 500 | 866 | 1800 |
| half-space | — | 1000 | 1732 | 2000 |

Frequencies: 0.05 Hz (dedicated low-f limit point, h/λ ≈ 1e-3) plus 60
log-spaced points over 0.5–100 Hz (100 Hz: h/λ ≈ 4). Closed-form anchors from
`geoval.benchmarks.dispersion.halfspace_rayleigh_velocity`:
V_R(layer) = 459.7 m/s, V_R(half-space) = 919.4 m/s.

## Gates

| check | metric | gate | measured | rationale (handbook ch. 08) |
|---|---|---|---|---|
| existence & bounds | `nan_frac` | ≤ 0 | 0 | mode must exist across the band; a NaN is a wrap/backend break (harness gate) |
| existence & bounds | `bound_low_rel` | ≥ −1e-3 | −5.1e-7 | c bounded below by layer V_R; slack = measured disba root noise (source ii) |
| existence & bounds | `bound_high_rel` | ≤ 1e-3 | −1.0e-3 | c bounded above by half-space V_R, same slack (source ii) |
| low-f limit | `lowf_rel_err` @ 0.05 Hz | < 0.005 | 0.105% | 0.2% disba-vs-closed-form band (extras cross-check) + measured ~0.1% finite-wavelength bias, with margin (source ii) |
| high-f limit | `highf_rel_err` @ 100 Hz | < 0.002 | 1.5e-7 | the 0.2% disba-vs-closed-form agreement of the extras cross-check (source ii) |
| normal dispersion | `max_upstep_rel` | ≤ 1e-3 | 6.6e-7 | measured root-finder noise at the flat asymptote is 7e-7 rel; 1e-3 still fails any real mode-crossing artifact (source ii) |

Already in place underneath:

- `geoval.benchmarks.dispersion.halfspace_rayleigh_velocity` — dependency-free
  Rayleigh-equation root (V_R/Vs = 0.9194 at ν = 0.25, tested).
- `geoval.benchmarks.dispersion.layered_rayleigh_dispersion` — disba wrap,
  SI units in/out (the disba km/g-cm⁻³/period convention is converted exactly
  once, inside the wrapper — register row).
- Cross-check test: disba's uniform-model limit matches the closed-form root
  to 0.2% (`tests/test_dispersion_reflectivity.py`, extras).

## Planned next (Phase 4): MASW-vs-disba comparison

Generalizes `post2d_dispersion.py`'s single-number 0.92·Vs check to the full
curve, using the curve verified above as the reference:

1. MASW phase-shift dispersion image from a simulated gather
   (`tune30_lvl500_stwide` DAS/geophone, or a dedicated layered Devito run).
2. Pick the fundamental mode across the well-excited band.
3. Gate: picked phase velocity within 2% of the disba forward curve for the
   model actually simulated (2% = picking repeatability of the phase-shift
   transform at this aperture; handbook ch. 08 source ii).

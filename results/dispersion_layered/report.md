# Verification report — layered dispersion: disba curve vs closed-form anchors

**Overall: ✅ PASS**

- Generated: 2026-08-13T22:55:39.801540+00:00 on masa-System-Product-Name
- Command: `venv/bin/python benchmarks/dispersion_layered/compare_dispersion.py`
- geoval: 179dc4bd7e9f
- Inputs:
  - disba_curve: `/home/masa/GeoValification/benchmarks/dispersion_layered/out/disba_curve.npz` (8035d69d72b1)
  - disba_meta: `/home/masa/GeoValification/benchmarks/dispersion_layered/out/disba_meta.json` (cf7f819771d1)

## Summary

| Check | Status | Details |
|---|---|---|
| mode existence and physical bounds | ✅ PASS |  |
| low-frequency limit (half-space Rayleigh velocity) | ✅ PASS |  |
| high-frequency limit (layer Rayleigh velocity) | ✅ PASS |  |
| normal dispersion (monotonicity) | ✅ PASS |  |

## mode existence and physical bounds — ✅ PASS

| Metric | Value | Gate | Status | Rationale |
|---|---|---|---|---|
| nan_frac | 0 | <= 0 | PASS | the fundamental mode exists across the sampled band for this model (measured); a NaN means the disba call or the frequency re-alignment in geoval.benchmarks.dispersion broke — a harness gate, not physics |
| bound_low_rel | -5.127e-07 | >= -0.001 | PASS | fundamental-mode phase velocity is bounded below by the layer Rayleigh velocity; 1e-3 slack covers measured disba root noise (handbook ch. 08 source ii) |
| bound_high_rel | -0.001049 | <= 0.001 | PASS | phase velocity is bounded above by the half-space Rayleigh velocity, same measured-noise slack (ch. 08 source ii) |

Ungated diagnostics: vr_layer=459.7, vr_halfspace=919.4

![fig_dispersion_curve](figures/fig_dispersion_curve.png)

## low-frequency limit (half-space Rayleigh velocity) — ✅ PASS

| Metric | Value | Gate | Status | Rationale |
|---|---|---|---|---|
| lowf_rel_err | 0.001049 | < 0.005 | PASS | 0.2% disba-vs-closed-form band (extras cross-check, tests/test_dispersion_reflectivity.py) plus the measured ~0.1% finite-wavelength bias at h/lambda ~ 1e-3, with margin (handbook ch. 08 source ii) |

Ungated diagnostics: c_at_f_lo=918.4, vr_halfspace=919.4

## high-frequency limit (layer Rayleigh velocity) — ✅ PASS

| Metric | Value | Gate | Status | Rationale |
|---|---|---|---|---|
| highf_rel_err | 1.511e-07 | < 0.002 | PASS | the 0.2% disba-vs-closed-form agreement measured by the extras cross-check (handbook ch. 08 source ii) |

Ungated diagnostics: c_at_f_hi=459.7, vr_layer=459.7

## normal dispersion (monotonicity) — ✅ PASS

| Metric | Value | Gate | Status | Rationale |
|---|---|---|---|---|
| max_upstep_rel | 6.639e-07 | <= 0.001 | PASS | c(f) must decrease for this stiffening-with-depth model; measured disba root-finder noise at the flat asymptote is 7e-7 relative, so 1e-3 still fails any real mode-crossing artifact (ch. 08 source ii) |

# Verification report — 1D layered: Devito vs closed-form reflectivity

**Overall: ✅ PASS**

- Generated: 2026-08-13T22:55:37.544816+00:00 on masa-System-Product-Name
- Command: `venv/bin/python benchmarks/reflectivity_layered/compare_reflectivity.py`
- geoval: 179dc4bd7e9f
- Inputs:
  - devito_shot1d: `/home/masa/GeoValification/benchmarks/reflectivity_layered/out/devito_shot1d.npz` (88298d8058b6)
  - devito_meta: `/home/masa/GeoValification/benchmarks/reflectivity_layered/out/devito_meta.json` (c696f78c6473)

## Summary

| Check | Status | Details |
|---|---|---|
| reflection traveltime | ✅ PASS |  |
| reflection coefficient | ✅ PASS |  |
| event waveform shape | ✅ PASS | step_ncc is the ungated register-row diagnostic: the 1D Green's function is a step response, so the recorded event should correlate with the time-integrated wavelet. |
| Goupillaud module cross-check | ✅ PASS |  |

## reflection traveltime — ✅ PASS

| Metric | Value | Gate | Status | Rationale |
|---|---|---|---|---|
| traveltime_rel_err | 0.0009684 | < 0.01 | PASS | cross-solver traveltime band (<1%), Manuscript-2 validation plan §4.1 |

Ungated diagnostics: t_refl_measured=0.5495, t_refl_expected=0.55

![fig_trace_events](figures/fig_trace_events.png)

## reflection coefficient — ✅ PASS

| Metric | Value | Gate | Status | Rationale |
|---|---|---|---|---|
| amp_rel_err | 0.0043969154 | < 0.05 | PASS | in-band amplitude band (<5%) on the injection-scale-free reflection/direct ratio, Manuscript-2 plan §4.1 |

Ungated diagnostics: refl_over_direct=0.20087939500808716, r_expected=0.2

## event waveform shape — ✅ PASS

step_ncc is the ungated register-row diagnostic: the 1D Green's function is a step response, so the recorded event should correlate with the time-integrated wavelet.

| Metric | Value | Gate | Status | Rationale |
|---|---|---|---|---|
| shape_ncc | 1 | >= 0.99 | PASS | 1D: direct and reflected events must share a waveform; disagreement means dispersion or windowing error |

Ungated diagnostics: step_ncc=1

## Goupillaud module cross-check — ✅ PASS

| Metric | Value | Gate | Status | Rationale |
|---|---|---|---|---|
| goupillaud_t_err | 0 | < 0.01 | PASS | geoval.reflectivity1d must reproduce the closed-form event it is trusted to predict elsewhere |
| goupillaud_amp_err | 0 | < 1e-09 | PASS | Goupillaud amplitude is exact by construction; any deviation is a module bug, not physics |

Ungated diagnostics: goupillaud_t=0.55, goupillaud_amp=0.2

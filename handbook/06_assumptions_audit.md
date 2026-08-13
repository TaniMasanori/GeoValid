# 06 — Assumptions Audit

Auditing a theory, package, or file format *before* trusting it. Usage errors — correct
code driven outside its envelope, or read with the wrong convention — are the most
common failure class in research computing (ch. 01), and no test suite belonging to the
package itself will catch them, because the package is doing exactly what it was told.

## Checklist (run once per tool/theory adopted, revisit when its use changes)

- [ ] Governing equations and stated assumptions enumerated from the tool's paper/manual
      (not from folklore or a colleague's summary).
- [ ] Applicability envelope written down: frequency band, geometry, material models,
      boundary conditions, source types the tool was designed and *validated* for.
- [ ] Convention checklist (below) answered for every data interface crossed.
- [ ] Each assumption that matters for the current use is either **verified by a named
      check** or explicitly recorded as **NOT VERIFIED** (a limitation, visible in the
      register — never silently assumed).
- [ ] Register rows written into the project's assumptions register.

## The convention checklist

Every arrow in a processing chain (file → array, array → transform, package → package)
crosses conventions. For each interface, answer:

| Convention | Question | Classic failure |
|---|---|---|
| Sign / phase | Fourier kernel `e^{-iωt}` or `e^{+iωt}`? Z up or down? Compression positive? | conjugate spectra, flipped polarities |
| Units | SI or field units? velocity vs displacement vs strain rate? | 10³ amplitude errors that "look fine" after normalization |
| FFT normalization | `1/N` on forward, inverse, or split? | amplitudes wrong by `N` or `√N` after a round trip |
| Coordinates & components | axis order, component naming (X/Y/Z vs E/N/Z vs 1/2/3), 0- vs 1-based indexing | swapped horizontal components |
| Sampling & layout | row/column meaning, time-major or channel-major, header offsets | transposed gathers that still plot plausibly |
| Normalization state | raw, per-trace, per-shot, or globally normalized? | comparing normalized to unnormalized amplitudes |

Verify conventions with the cheapest targeted probe that has a known answer: a single
impulse, a plane wave, one round trip. Ten minutes per interface; each probe becomes a
permanent regression test (ch. 03).

## The register schema

One table per project (or one shared file), one row per assumption/convention:

| Tool / theory | Assumption or convention | Envelope | How verified | Limitation if violated | Source |
|---|---|---|---|---|---|

Rules: "How verified" names a check, script, or reference — or reads **NOT VERIFIED**.
Rows are never deleted; superseded rows are struck through with a pointer to the new
row, so the audit trail survives (same discipline as the error log).

## Worked example — the SPECFEM → DAS chain

Rows from the current research program, including two hazards that were caught in
practice:

| Tool / theory | Assumption or convention | Envelope | How verified | Limitation if violated | Source |
|---|---|---|---|---|---|
| SPECFEM3D (SEM) | mesh resolves shortest wavelength (≈5 GLL pts/λ); dt satisfies CFL | source band × slowest Vs (the Vs=500 LVL is the binding case) | mesh-refinement gate: matched-f0 refined run must cut >30 Hz coda RMS ≥2× (`validate_f0_20_xzfine.py`) | numerical dispersion masquerading as scattered surface waves | SPECFEM manual; Komatitsch & Tromp (1999) |
| Stacey absorbing boundary | plane-wave, near-normal incidence absorption | reflections grow with obliquity and surface-wave content | enlarged-reference differencing: corrected boundary artifact < 0.01 of reference peak (`post2d_gate.py`, `runA_reference_sizing.py`) | boundary reflections read as geology | Stacey (1988); ch. 02 |
| C-PML | stability assumptions violated by the Vs=500 LVL free-surface corner | — | **fails**: documented instability (E-021) → production uses Stacey + gate above | run blows up late in the coda | project error log |
| DAS gauge response | strain averaged over gauge length L → `sinc(k·L/2)` wavenumber filter | wavelengths ≳ L | analytic plane-wave test vs closed form; cross-check vs `theory_numbers.py` | short-wavelength (surface-wave) amplitudes silently attenuated | Manuscript-2 validation plan §4.2 |
| Strain-rate proxy | `ε̇_xx ≈ ∂v_x/∂x` from finite-differencing adjacent channels | channel spacing ≪ wavelength | physics identity: `d(SXX)/dt ≡ d(FXX)/dx` on the same run (`strain_xcheck.py`) | derivative-operator bias at high k (1-sample diff `2·sin(πk·dx)/dx` vs ideal `2πk`) | `theory_numbers.py` |
| STATIONS file | **2D: x in column 3 (index 2); 3D: x in column 4 (index 3)** | — | reader takes an explicit `dims` argument; fixture tests both layouts | every offset silently wrong; gathers still look plausible | caught across `post2d_gate.py` vs `strain_xcheck.py` |
| `.semv` outputs | files under a network named "DAS" hold **particle velocity**, not strain rate — the network name is a label, not a physics statement | — | documented in `geodas_fk_separation.py`; unit probe on one trace | processing velocity as strain rate, wrong by a spatial derivative | Separate_SurfaceWaves docs |

The last two rows are the archetype: nothing was *broken*, both would pass any test the
packages ship with, and either would have silently corrupted every downstream result.
That is what this chapter's ten-minute probes are for.

## When to re-audit

Re-open the register whenever: the frequency band or geometry changes (envelope may no
longer contain the use), the tool is upgraded (conventions do change between versions),
or a chain gains a new interface. The register row's "Source" column should let a future
reader — including you at defense time — reconstruct why each assumption was believed.

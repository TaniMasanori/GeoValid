# 07 — Benchmark Catalog

The four analytical/semi-analytical solution families this program uses for code
verification (hierarchy rung 1–3, ch. 01). For each: what it tests, what it does *not*
test, implementations, and default tolerances. The tolerances here are defaults with
recorded rationales (ch. 08); a specific study may justify tighter or looser ones.

## Choosing a benchmark

What does the simulation you need to trust actually contain?

```
free surface / surface waves?        → Lamb's problem            (b)
layer interfaces / multiples?        → layered reflectivity      (c)
dispersion accuracy in layered LVL?  → dispersion curves         (d)
none of the above (kernel + source)? → homogeneous Green's fn    (a)
```

Run (a) first regardless: it is the cheapest and isolates kernel, source, units, and
spreading before any structural complexity enters. A code that fails (a) will fail the
rest uninformatively.

## (a) Homogeneous full-space Green's functions

**What it tests.** The propagation kernel, source implementation and scaling, geometric
spreading (1/√r in 2D, 1/r in 3D), arrival time `r/c`, units end-to-end.

**What it does not test.** Interfaces, free surface, absorbing boundaries,
heterogeneity, anisotropy, attenuation.

**Solutions.** 2D/3D acoustic point source; 3D elastic point force (Stokes solution
with near-, intermediate-, and far-field terms) — Aki & Richards (2002) ch. 4. The 2D
elastic line source has a closed form as well but is rarely needed if Lamb's problem
is run.

**Implementation.** `geoval.benchmarks.greens` (in-house, pure numpy, formulas cited in
docstrings), cross-checked against pyrocko's `ahfullgreen` when installed — the
verifier itself gets an independent reference.

**Default gates.** Traveltime error < 1% (cross-correlation lag); in-band peak
amplitude error < 5%; both per the cross-solver bands in the Manuscript-2 validation
plan. Rationale: below these levels, kernel/source errors are indistinguishable from
windowing choices for this program's uses.

## (b) Lamb's problem

**What it tests.** The free surface: Rayleigh-wave existence, velocity, and amplitude;
P and S body waves and their surface conversions; near-field terms. This is *the*
benchmark for any study whose signal of interest includes surface waves — directly
relevant to the Vs=500 LVL program, where the ground roll is both the noise and, for
DAS, most of the recorded energy.

**What it does not test.** Heterogeneity, layer multiples, absorbing boundaries
(design the domain so boundary arrivals stay outside the comparison window — the
`runA_reference_sizing.py` logic).

**Solutions.** Lamb (1904); modern exact evaluations via Cagniard–de Hoop (Cagniard
1939; de Hoop 1960). Reference implementation: **Gar6more2D** (Diaz & Ezziani, INRIA)
— analytical 2D solutions for homogeneous and bi-layered acoustic/elastic media with a
free or coupled interface. This is the same solution family the SPECFEM papers
themselves validate against (Komatitsch & Vilotte 1998).

**Implementation.** `geoval.benchmarks.lamb` wraps Gar6more2D as an *external tool*
(runner + output parser; build instructions in `benchmarks/lamb_halfspace/README.md`).
Deliberately not reimplemented in-house: a hand-written Cagniard–de Hoop code would
itself need validating against Gar6more2D. Until the Fortran tool is compiled, the
check reports `SKIP` with that reason.

**Default gates.** Rayleigh-wave arrival within 1% of theoretical `V_R`
(for a Poisson solid, `V_R ≈ 0.9194·Vs`); waveform agreement in the surface-wave window
Kristeková GOF ≥ 8 ("excellent"); body-wave traveltime < 1%.

## (c) Layered-medium reflectivity

**What it tests.** Interface reflection/transmission coefficients, transmission losses,
multiples, interference — the parts of a layered simulation that homogeneous benchmarks
cannot see.

**What it does not test.** Lateral heterogeneity; (in the 1D normal-incidence form)
AVO/obliquity and converted waves.

**Solutions.** Full elastic reflectivity / wavenumber integration for stratified media
(Kennett 1983). Minimal form: 1D normal-incidence impedance recursion on a Goupillaud
(equal-traveltime) layering — exact, and sufficient to gate interface traveltimes and
primary/multiple amplitudes.

**Implementation.** `geoval.benchmarks.reflectivity1d` (in-house Goupillaud recursion,
primaries + all internal multiples). If oblique-incidence elastic reference seismograms
become necessary, wrap an established reflectivity code (QSEIS via pyrocko's fomosto)
rather than building one.

**Default gates.** Interface two-way traveltimes < 1%; primary reflection amplitude
ratios < 5% in-band.

## (d) Surface-wave dispersion curves

**What it tests.** Phase/group velocity of Rayleigh (and Love) modes in a layered
model — the sharpest available probe of how well a simulation propagates surface waves
through the LVL, and the natural gate for MASW-style processing.

**What it does not test.** Amplitudes, body waves, attenuation (unless Q is modeled).

**Solutions.** Haskell–Thomson / Dunkin propagator methods (Thomson 1950; Haskell
1953). Reference implementation: **disba** (pip-installable, pure Python/numba port of
the Computer Programs in Seismology surf96 family). Closed-form limit: the homogeneous
half-space Rayleigh equation root (`V_R/Vs` from the Rayleigh function; ≈0.9194 at
ν = 0.25) — implemented in-house so the module has a dependency-free anchor, and used
to cross-check disba itself.

**Implementation.** `geoval.benchmarks.dispersion` (disba wrap + in-house half-space
root). Gate pattern: extract a dispersion image from the simulated gather (MASW
phase-shift, as in `post2d_dispersion.py`), pick the fundamental mode, compare to the
disba forward curve for the model actually simulated.

**Default gates.** Picked fundamental-mode phase velocity within 2% of the theoretical
curve across the well-excited band. Rationale: 2% is the typical picking repeatability
of the phase-shift transform at this program's aperture; demanding less gates the
picker, not the simulation.

## Coverage map

| | kernel/source/units | free surface / Rayleigh | interfaces / multiples | dispersion in layers |
|---|---|---|---|---|
| (a) Green's functions | ✔ | — | — | — |
| (b) Lamb's problem | ✔ | ✔ | — | — |
| (c) reflectivity | ✔ | — | ✔ | — |
| (d) dispersion curves | — | ✔ (velocity only) | — | ✔ |

No single benchmark covers a realistic run; the set does. What remains uncovered —
lateral heterogeneity, absorbing boundaries — is handled by solution-verification
gates instead (convergence, enlarged-reference differencing; ch. 02), which is exactly
why both kinds of check exist.

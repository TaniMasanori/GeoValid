# 02 — Stage 1: Forward Simulation

> Checklist + decision tree now; prose will deepen from the Overthrust pilot (Phase 4).

Verification protocol for wave-propagation runs (SPECFEM3D/2D, Devito). Code
verification once per code/feature via the benchmark catalog (ch. 07); solution
verification per production configuration via the gates below.

## Checklist — before trusting a production run

**Once per code/configuration family (code verification):**
- [ ] Homogeneous Green's-function benchmark passed (ch. 07a) — kernel, source, units.
- [ ] If surface waves matter: Lamb's problem vs Gar6more2D (ch. 07b).
- [ ] If layers matter: reflectivity comparison (ch. 07c) and/or dispersion-curve gate
      (ch. 07d) for the actual layered model.

**Per production configuration (solution verification):**
- [ ] **Resolution**: ≥ ~5 GLL points (SEM) / package-appropriate points-per-wavelength
      at f_max in the *slowest* material (the LVL is the binding case); dt satisfies CFL.
- [ ] **Refinement gate**: matched-f0 refined control run; out-of-band late-coda RMS
      must drop ≥ 2× (refined/coarse ≤ 0.5) — generalizes `validate_f0_20_xzfine.py`.
      A matched source band is essential: refining the mesh *and* raising f0 confounds
      the comparison.
- [ ] **Boundary-accuracy gate**: production run minus enlarged-reference run (interior
      mesh bit-identical, boundaries pushed out so their arrivals exit the comparison
      window — `runA_reference_sizing.py`); corrected artifact below the ch.-08 source-(i)
      threshold — generalizes `post2d_gate.py`.
- [ ] **Reciprocity**: source↔receiver swap agrees within the seed/repeatability floor
      (cheap, catches source- and receiver-side implementation asymmetries).
- [ ] **Source verification**: the source time function actually injected (spectrum,
      onset, amplitude scaling) matches the declared one — read it back from the run
      directory, don't trust the input file you *think* was used.
- [ ] Run manifest captured (ch. 05); assumptions-register rows exist for solver,
      boundary condition, and any proxy (ch. 06).

## Decision tree — choosing the boundary treatment gate

```
absorbing boundary needed?
├─ no (domain large enough that boundary arrivals exit the window)
│    → document the sizing argument (fastest velocity × record length); no gate needed
└─ yes
     ├─ PML stable for this model?  (LVL + free-surface corner: historically NO, E-021)
     │    ├─ yes → use PML; still run the enlarged-reference gate once per config
     │    └─ no  → Stacey (or sponge); the enlarged-reference gate is MANDATORY,
     │             because first-order boundaries reflect obliquely-incident and
     │             surface-wave energy
     └─ either way: gate threshold from ch. 08 source (i) — below the weakest
        reflection you will interpret
```

## Known gotchas (seed list — extend from the error log)

- **SPECFEM**: 2D vs 3D STATIONS column layouts differ (ch. 06 register); `.semv`
  under a "DAS" network is particle velocity; single-precision output sets a hard
  late-coda floor (`diagnose_floor.py`) — don't gate below it.
- **Devito**: absorbing "damping" layers are weaker than PML — size the domain
  accordingly before using it as a cross-solver reference.
- **Cross-solver comparisons**: match source wavelet definition (peak vs central
  frequency), source injection convention (force vs moment; point vs distributed),
  and output quantity (displacement/velocity/strain) *before* comparing waveforms —
  these three account for most "solver disagreement."

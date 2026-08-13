# greens_homog — homogeneous 2D acoustic: Devito vs analytic line source

The cheapest rung-1 benchmark (handbook ch. 07a): a Devito finite-difference
run in a homogeneous medium compared against the exact 2D line-source solution
(`geoval.benchmarks.greens.acoustic_2d`). Verifies kinematics, waveform shape,
and cylindrical spreading before any structural complexity enters.

## Run

```bash
make benchmark-greens
# equivalently:
conda run -n devito python benchmarks/greens_homog/run_devito_homog.py
venv/bin/python      benchmarks/greens_homog/compare_devito_analytic.py
```

Output: `out/report.md`, `out/report.json`, `out/figures/`.

## Design notes

- **No absorbing boundaries.** The domain is sized so the earliest
  boundary-reflected arrival (src → edge → farthest receiver = 2800 m ≈ 1.40 s
  + 0.15 s wavelet delay) lands after the 1.3 s record — the handbook ch. 02
  reference-sizing rule applied to the benchmark itself.
- **Solver and verifier decoupled.** The Devito script runs in the `devito`
  conda env and cannot import geoval; the compare script runs in the geoval
  venv and reads only the saved `.npz`. Cross-toolchain independence is the
  point of the benchmark.
- **Absolute amplitude is not gated** (assumptions-register row): the
  point-source injection normalization is a solver convention, not physics.
  Amplitude evidence comes from the injection-scale-free far/near spreading
  ratio (< 5%). The *measured* convention is recorded as the ungated
  `scale_over_cell_area ≈ 1` diagnostic: the simulated field is dx·dz times
  the analytic solution, i.e. Devito's inject corresponds to a continuum
  source of strength (dx·dz)·s(t)·δ(x) under this PDE form. (First drafted
  here as the *assumed* reciprocal convention — the diagnostic falsified the
  assumption on the first run, which is precisely why conventions are
  measured and recorded rather than asserted; handbook ch. 06.)

## Gates

| Gate | Tolerance | Rationale source (ch. 08) |
|---|---|---|
| traveltime (per offset) | < 1% of r/c | (iii) Manuscript-2 plan §4.1 band |
| waveform NCC (per offset) | ≥ 0.99 | (iii) shape floor |
| far/near spreading ratio | < 5% | (iii) amplitude band, scale-free form |

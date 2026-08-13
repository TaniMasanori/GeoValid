# References

## Formal V&V

- Oberkampf, W.L. & Roy, C.J. (2010). *Verification and Validation in Scientific
  Computing.* Cambridge University Press. — The comprehensive treatment; source of the
  error taxonomy (ch. 01) and the code-vs-solution verification split.
- Roache, P.J. (1998). *Verification and Validation in Computational Science and
  Engineering.* Hermosa Publishers.
- Roache, P.J. (1994). Perspective: A method for uniform reporting of grid refinement
  studies. *ASME J. Fluids Eng.* 116(3), 405–413. — The Grid Convergence Index (GCI).
- Roache, P.J. (2002). Code verification by the method of manufactured solutions.
  *ASME J. Fluids Eng.* 124(1), 4–10.
- ASME V&V 10-2019. *Standard for Verification and Validation in Computational Solid
  Mechanics.* ASME.
- ASME V&V 20-2009 (R2021). *Standard for Verification and Validation in Computational
  Fluid Dynamics and Heat Transfer.* ASME.
- Salari, K. & Knupp, P. (2000). *Code Verification by the Method of Manufactured
  Solutions.* Sandia National Laboratories, SAND2000-1444.

## Inverse problems / inverse crime

- Colton, D. & Kress, R. (2019). *Inverse Acoustic and Electromagnetic Scattering
  Theory,* 4th ed. Springer. — Origin of the "inverse crime" discussion.
- Wirgin, A. (2004). The inverse crime. arXiv:math-ph/0401050.

## Waveform comparison metrics

- Kristeková, M., Kristek, J., Moczo, P. & Day, S.M. (2006). Misfit criteria for
  quantitative comparison of seismograms. *Bull. Seismol. Soc. Am.* 96(5), 1836–1850.
- Kristeková, M., Kristek, J. & Moczo, P. (2009). Time-frequency misfit and
  goodness-of-fit criteria for quantitative comparison of time signals. *Geophys. J.
  Int.* 178(2), 813–825. — The GOF scale used in ch. 08 (8–10 excellent, 6–8 good,
  4–6 fair, < 4 poor).
- Kragh, E. & Christie, P. (2002). Seismic repeatability, normalized RMS, and
  predictability. *The Leading Edge* 21(7), 640–647. — NRMS.

## Analytical solutions and theory

- Aki, K. & Richards, P.G. (2002). *Quantitative Seismology,* 2nd ed. University
  Science Books. — Ch. 4: full-space Green's functions (the ch. 07a closed forms).
- Lamb, H. (1904). On the propagation of tremors over the surface of an elastic solid.
  *Phil. Trans. R. Soc. Lond. A* 203, 1–42.
- Cagniard, L. (1939). *Réflexion et réfraction des ondes séismiques progressives.*
  Gauthier-Villars. de Hoop, A.T. (1960). A modification of Cagniard's method for
  solving seismic pulse problems. *Appl. Sci. Res. B* 8, 349–356.
- Diaz, J. & Ezziani, A. (2010). Analytical solution for waves propagation in
  heterogeneous acoustic/porous media. Part I: the 2D case. *Commun. Comput. Phys.*
  7(1), 171–194. — The Gar6more2D solution family.
- Kennett, B.L.N. (1983; 2009 reissue). *Seismic Wave Propagation in Stratified
  Media.* Cambridge University Press / ANU E Press. — Reflectivity for layered media.
- Thomson, W.T. (1950). Transmission of elastic waves through a stratified solid
  medium. *J. Appl. Phys.* 21, 89–93. Haskell, N.A. (1953). The dispersion of surface
  waves on multilayered media. *Bull. Seismol. Soc. Am.* 43(1), 17–34.
- Stacey, R. (1988). Improved transparent boundary formulations for the elastic-wave
  equation. *Bull. Seismol. Soc. Am.* 78(6), 2089–2097.

## Solver validation lineage

- Komatitsch, D. & Vilotte, J.-P. (1998). The spectral element method: An efficient
  tool to simulate the seismic response of 2D and 3D geological structures. *Bull.
  Seismol. Soc. Am.* 88(2), 368–392. — SPECFEM's own Lamb's-problem validation.
- Komatitsch, D. & Tromp, J. (1999). Introduction to the spectral element method for
  three-dimensional seismic wave propagation. *Geophys. J. Int.* 139(3), 806–822.

## Software referenced

- **Gar6more2D** — INRIA (Diaz & Ezziani): analytical 2D solutions (Cagniard–de Hoop)
  for homogeneous/bi-layered media. External Fortran tool; see
  `benchmarks/lamb_halfspace/README.md`.
- **disba** (K. Luu) — pure-Python/numba surface-wave dispersion (surf96 family).
- **pyrocko** — `ahfullgreen` analytical full-space Green's function; fomosto/QSEIS
  reflectivity backends.
- **Devito** — finite-difference DSL; the local cross-solver reference
  (conda env `devito`).

## Project-internal precedents

- `~/DASGeo_Optimization/docs/manuscript2/VALIDATION_PLAN_20260813.md` — the tiered
  audit ledger this methodology generalizes (ch. 05); source of the < 1% traveltime /
  < 5% in-band amplitude bands and the `max(2%, floor)` rule.
- `~/Specfem_Kaetsu/scripts/` — `post2d_gate.py`, `runA_reference_sizing.py`,
  `validate_f0_20_xzfine.py`, `strain_xcheck.py`, `post2d_dispersion.py`,
  `diagnose_floor.py` — the original gates (chs. 02, 08).
- `~/DASGeo_Optimization/dasgeo-train/scripts/analysis/mechanism/theory_numbers.py` —
  analytic gauge/derivative/aperture formulas (chs. 03, 06).
- `~/GeoDAS/tests/test_golden_b_convert.py` — the golden-master pattern (ch. 03).

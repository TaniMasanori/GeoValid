# 01 — Concepts and Taxonomy

## Checklist

- [ ] I can state, for the claim at hand, which parts are **verification** questions and
      which are **validation** questions.
- [ ] I know which error sources in the taxonomy below could plausibly affect this result,
      and each is either bounded by a check or listed as a limitation.
- [ ] The evidence for correctness does not reduce to "it matches my expectation" or
      "it matches another run of the same code."
- [ ] The strongest available rung of the verification hierarchy (below) has been used.

## Verification, validation, UQ

The definitions are standard across the V&V literature (Roache 1998; Oberkampf & Roy
2010; ASME V&V 10, V&V 20):

- **Verification** — *solving the equations right*. A mathematics/software question:
  does the code correctly solve the model equations it claims to solve, and how large
  is the numerical error for this particular run? Reality does not enter.
- **Validation** — *solving the right equations*. A physics question: does the model
  (equations + parameters + geometry) represent the real system well enough for the
  intended use? Field/lab data enter here, and only here.
- **Uncertainty quantification** — propagating input/model uncertainty to outputs.
  Out of scope for this handbook except where noise floors set gate tolerances (ch. 08).

The order matters: validating with an unverified code is meaningless, because agreement
with data can come from compensating errors. Verify first, then validate.

Verification itself splits into two activities (Oberkampf & Roy, chs. 5–6):

- **Code verification** — done once per code/feature: demonstrate the implementation
  solves the equations correctly, ideally by showing the *observed order of accuracy*
  matches the theoretical order against an exact solution.
- **Solution verification** — done per production run: estimate the numerical error of
  *this* calculation (grid/timestep convergence, iterative convergence, boundary
  artifacts). A verified code can still produce a badly under-resolved solution.

Most day-to-day gates in this handbook are solution verification; the benchmark
catalog (ch. 07) serves code verification.

## Error taxonomy

Every wrong number has a source. Naming the source is what turns "the result looks off"
into a targeted check. The taxonomy (after Oberkampf & Roy ch. 3), with examples from
this research program:

| Error class | Definition | Local examples |
|---|---|---|
| **Model-form** | The equations omit or misrepresent physics | acoustic instead of elastic; isotropy where anisotropy matters; no attenuation; DAS modeled as point strain instead of gauge-averaged |
| **Discretization** | Finite grid/timestep truncation | numerical dispersion of surface waves on a coarse mesh (the `validate_f0_20_xzfine.py` case); insufficient points per wavelength in the Vs=500 LVL |
| **Boundary/domain** | Artificial truncation of the domain | Stacey absorbing-boundary reflections (the `post2d_gate.py` case); C-PML instability in the LVL |
| **Iterative** | Solver stopped before convergence | unconverged linear/nonlinear solves; early-stopped training treated as converged |
| **Round-off** | Finite precision | float32 late-coda noise floor (the `diagnose_floor.py` case) |
| **Coding** | The implementation does not match the intended algorithm | sign error in a source term; off-by-one in a window |
| **Usage** | Correct code, wrong inputs/conventions | wrong units in a Par_file; 2D-vs-3D STATIONS column mixup; a "DAS" channel that actually holds particle velocity |

Model-form errors are validation territory; the rest are verification territory.
Usage errors deserve emphasis: in practice they are the most common class in research
computing, they produce no warnings, and they are exactly what the assumptions audit
(ch. 06) and convention checks (ch. 03) target.

## Why "it looks right" is not verification

Expectation-matching fails silently in both directions: plausible-looking wrong results
pass (compensating errors, luck), and correct results that contradict intuition get
"fixed" until they are wrong. The remedy is *independence* — the reference must not
share the code path, and preferably not the author's assumptions, with the thing being
tested. Hence the core axiom, and hence why `geoval.metrics` imports nothing from any
research repository it is used to check.

The same logic ranks the possible references:

## The verification hierarchy

From strongest to weakest evidence:

1. **Exact analytical solution** — closed form for the actual equations (ch. 07).
   Strongest: independent of all code.
2. **Manufactured solution** — pick a solution, derive the source term that makes it
   exact, run the code on it (Roache 2002). Verifies the code on equations *with* the
   full terms active, but requires source-term injection support.
3. **Semi-analytical / established independent solver** — reflectivity for layered
   media, Gar6more2D for Lamb's problem, a different, publicly validated code
   (SPECFEM vs Devito). Independence is the point: same-family codes sharing a kernel
   do not count.
4. **Convergence behavior** — no reference solution, but the observed self-convergence
   rate matches theory (Richardson; GCI, Roache 1994). Necessary but not sufficient:
   a code can converge to the wrong answer.
5. **Internal consistency** — physics identities (reciprocity, `d(ε_xx)/dt ≡ d(v_x)/dx`),
   null tests (Δ=0), symmetry. Cheap and sharp at catching specific bugs, but blind to
   errors that respect the identity.
6. **Code-to-code with a sibling / eyeball** — weakest. Never sufficient alone.

Use the strongest rung the problem admits; use lower rungs as cheap continuous guards,
not as the primary evidence.

## Where each research stage sits

- **Forward simulation** (ch. 02): code verification via rungs 1–3, solution
  verification via rungs 4–5, per run.
- **Processing** (ch. 03): operators are mostly linear and known in closed form —
  rung 1 is usually available (plane waves through a filter) plus rung 5 identities.
- **Inversion/ML** (ch. 04): the forward operator inherits the above; the
  inversion-specific risks (gradient bugs, inverse crime, leakage) have their own
  named tests — all are instances of demanding independence between the thing tested
  and the thing used as reference.

## References for this chapter

Roache (1998); Oberkampf & Roy (2010) chs. 2–6; ASME V&V 10-2019; ASME V&V 20-2009;
Roache (1994, 2002). Full citations in [references.md](references.md).

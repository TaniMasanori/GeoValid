# 08 — Gate Design

How to choose the number in a pass/fail criterion. This chapter exists because the
number is where verification either means something or degenerates into theater: a
tolerance nobody can justify is a tolerance that will be quietly widened the first time
it fails.

## Checklist (per gate)

- [ ] The tolerance has a **written rationale** from one of the three legitimate sources
      below — never a round number chosen for comfort.
- [ ] The metric, window, and any correction factors are declared alongside the number.
- [ ] The gate has been shown **able to fail** (mutation test: corrupt the input, watch
      it FAIL).
- [ ] Relative vs absolute, one-sided vs two-sided, and the normalization state of both
      signals are explicit.
- [ ] If the gate is waived for a specific run, the waiver and its reason are recorded
      in the report — the gate is not deleted or widened.

## The three legitimate sources of a tolerance

**(i) The weakest signal of scientific interest.** The artifact must sit below the
smallest real feature you intend to interpret. Exemplar: the boundary-accuracy gate
(`post2d_gate.py`) requires the corrected boundary artifact < 0.01 of the reference
peak *because the weakest real reflection in the model is ≈1% of that peak* — any
larger and a boundary reflection could be read as geology. This source produces the
most defensible gates, because the number is derived from the science, not from the
numerics.

**(ii) A measured noise / repeatability floor.** Demanding agreement below the level at
which the pipeline reproduces *itself* gates the noise, not the physics. Exemplars: the
DASGeo seed rule — a difference is real only if it exceeds `max(2%, measured
seed-replicate floor)`; the dispersion-picking gate at 2% because that is the picker's
repeatability (ch. 07d); the float32 round-off floor identified by `diagnose_floor.py`
as the hard bottom for late-coda comparisons. Measure the floor (repeat runs, seed
replicates, re-picks), then set the gate a safe factor above it.

**(iii) A literature-standard band.** When the community has converged on acceptance
bands, adopt them and cite them: < 1% traveltime and < 5% in-band amplitude for
cross-solver waveform comparison (the Manuscript-2 validation-plan bands); Kristeková
time-frequency goodness-of-fit ≥ 8 for "excellent" agreement (Kristeková et al. 2006,
2009: 8–10 excellent, 6–8 good, 4–6 fair, < 4 poor). This source is weakest alone —
pair it with (i) or (ii) when the result is load-bearing.

In the toolkit this policy is structural: `Tolerance(metric, op, value, rationale)`
has no default for `rationale`.

## Declaring a gate

A gate is the whole declaration, not just the number:

```
metric:      max |E2 − E3| / max |E3|            (per channel, then max over channels)
window:      0.5–1.7 s  (body-wave window; excludes direct + boundary-late coda)
correction:  × sqrt(r_p / r_b)   (2D cylindrical → 3D spherical spreading, ratio-only)
tolerance:   < 0.01
rationale:   weakest real reflection ≈ 1% of reference peak (source i)
reference:   post2d_gate.py; handbook ch. 02
```

Window choices and correction factors change results by more than most tolerance
debates; they are part of the gate and get written down with it. When a signal's
amplitude spans orders of magnitude, say which normalization the ratio is taken in.

**WARN margins.** Declare a warning band (default: within 2× of the threshold on the
passing side). A gate that passes at 0.0099 against 0.01 is telling you something; WARN
makes it visible without failing the run.

## The gate must be able to fail

A gate that cannot fail verifies nothing — it is the unit-testing mutation principle
applied to physics checks. For every gate, corrupt the input in the way the gate claims
to detect (time-shift beyond tolerance, sign flip, wrong dx, swapped channels,
amplitude scale error) and confirm FAIL. Every check in `geoval.checks.library` ships
with at least one such mutation test, and any hand-rolled gate deserves the same
five-minute exercise. This catches the classic silent failures: comparing an array to
itself, a window that misses the signal, a normalization that divides out the error.

## Anti-patterns

- **Round-number tolerances** ("10% seems reasonable") — unfalsifiable and
  indefensible under review. Derive or cite.
- **Tolerance archaeology** — widening the tolerance until the run passes, then
  treating the pass as evidence. If a gate fails, either the run is wrong or the gate's
  rationale was wrong; both outcomes are findings and go in the report or the error log.
- **Max-amplitude-only comparison** — two waveforms can match at the peak and disagree
  everywhere else. Use windowed, band-limited metrics (NRMS, NCC, time-frequency GOF)
  matched to what the result actually relies on.
- **Global norms hiding local failures** — an L2 norm over a whole gather dilutes a
  channel-level failure below any threshold. Gate at the granularity you interpret at
  (per channel, per window), then aggregate with max, not mean.
- **Silent SKIP** — a check that didn't run because a reference was missing must appear
  as SKIP-with-reason in the report. An absent check reads as "nothing to see here,"
  which is precisely the wrong message.

## Composing gates into a verdict

A report's overall status is the worst member status (ch. 00). Resist scoring schemes
(weighted averages of gates): they reintroduce the global-norm anti-pattern one level
up. A result is verified when every applicable gate passes and every skip has a reason
someone signed off on — nothing softer aggregates honestly.

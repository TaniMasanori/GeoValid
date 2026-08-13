# 03 — Stage 2: Data Processing

> Checklist + decision tree now; prose will deepen from the pilot.

Verification for processing chains: filters, F-K separation, DAS conversion,
interferometry. Processing operators are mostly linear with known closed-form behavior,
so rung-1 references (ch. 01) are almost always available — the cheapest verification
of any stage.

## Checklist — per operator in the chain

- [ ] **Closed-form input recovery**: feed a signal with an exactly known answer —
      a plane wave through the F-K filter (known velocity: kept or killed), an impulse
      through a bandpass (impulse response matches design), a monochromatic strain field
      through the DAS conversion (gauge response = `sinc(k·L/2)`, cf. `theory_numbers.py`).
- [ ] **Round trip**: transform → inverse recovers input to numerical precision
      (FFT normalization, padding, and windowing conventions all verified at once).
- [ ] **Physics identity** where one exists: e.g. `d(SXX)/dt ≡ d(FXX)/dx` validates
      SPECFEM strain output and the DAS proxy against each other (`strain_xcheck.py`).
- [ ] **Adjoint / dot-product test** for any linear operator used in an inversion or
      migration: `⟨Ax, y⟩ = ⟨x, Aᵀy⟩` to near machine precision, random x, y.
- [ ] **Null test (Δ = 0)**: identical inputs through the full chain → exactly zero
      difference. Catches hidden state, seeded randomness, order-dependence.
- [ ] **Golden-master regression**: pin a small fixture's output bit-exactly
      (`GeoDAS tests/test_golden_b_convert.py` pattern; regenerate only via an explicit
      env flag). Catches *unintended* change; the closed-form tests catch *wrong*.
- [ ] **Amplitude fidelity declared**: does the chain claim to preserve amplitudes?
      If yes, gate it (scaled input → scaled output); if no, record it as a limitation
      in the register (ch. 06).
- [ ] Convention checklist run at every interface (ch. 06).

## Decision tree — "the processed gather looks wrong"

```
wrong everywhere or wrong in a region (offsets/times/band)?
├─ everywhere → convention suspect first: units, normalization, transpose,
│               component swap  → run the ch. 06 probes before touching the algorithm
└─ regional
     ├─ band-limited artifact       → filter design / edge effects: re-run impulse test
     │                                with the production window and padding
     ├─ offset-dependent            → geometry: STATIONS parsing, dx assumption,
     │                                aliasing (check f-k spectrum against Nyquist k)
     └─ time-localized              → windowing/taper; or the input itself (go to ch. 02)
```

## Silent-no-op prevention

The most dangerous processing bug is the step that does nothing: a gain whose
condition never triggers, a filter applied to a copy, a parameter that dies before
use. Two standing rules: every processing step's *effect* is asserted (output ≠ input
for a non-identity operator — a one-line check), and every configuration parameter is
covered by a test that fails when the parameter is ignored. Both belong in the
operator's regression suite, not in per-run vigilance.

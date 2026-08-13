# reflectivity_layered — Devito 1D two-layer run vs closed-form reflectivity

`make benchmark-reflectivity` runs a 1D two-layer acoustic Devito shot
(`devito` conda env) and gates it against exact normal-incidence reflectivity:

| Gate | Tolerance | Measured (first run) |
|---|---|---|
| reflection traveltime | < 1% | 0.10% |
| reflection coefficient vs r = (Z₂−Z₁)/(Z₂+Z₁) = 0.2 | < 5% | 0.44% |
| direct/reflected waveform NCC | ≥ 0.99 | 0.99998 |
| `geoval.benchmarks.reflectivity1d` cross-check | timing < 1%, amplitude exact | exact |

Design notes:

- **No absorbing boundaries**: grid-edge echoes land after the 0.9 s record by
  the ch. 02 sizing rule (see the runner docstring for the arithmetic).
- **Register row (ch. 06)**: the 1D Green's function is a *step* response —
  the recorded event is the time-integral of the wavelet. Checked as the
  ungated `step_ncc` diagnostic (measured 0.99998).
- **Lesson kept on purpose**: the first version of the compare script sliced
  events on predicted windows, clipped at t = 0, and the shape gate FAILed on
  the misalignment while all physics gates passed — the gate localized a
  harness bug exactly as ch. 09 prescribes. Events are now peak-centered
  (`event_segment`), and the failure mode is documented in that function.

# 09 — When Results Look Wrong

> Decision tree now; case studies accumulate from the error log.

A systematic path from "this looks off" to a localized cause. The goal is to replace
ad-hoc trial and error with three classifying observations — spectral content, moveout
geometry, and scaling behavior — that each cut the hypothesis space roughly in half.

## First: protect the evidence

Before changing anything, snapshot the failing state (manifest, inputs, exact command).
A bug you can no longer reproduce is a bug you cannot prove fixed. Then check the
project error log — the symptom may already have an entry.

## The classification tree

```
1. WHERE does the anomaly live?
├─ everywhere (all channels, all times, all runs)
│    → convention/usage error until proven otherwise (ch. 06 probes):
│      units, normalization, transpose, component swap, wrong file read
├─ one interface of the chain (fine before step k, wrong after)
│    → bisect the chain with the ch. 03 closed-form probes at each interface
└─ localized in time / offset / band → continue

2. WHAT is its spectral + moveout signature?
├─ high-frequency, late-coda, grows with record length
│    → numerical dispersion (discretization): curved, source-emanating moveout;
│      shrinks ≥2× under mesh refinement (ch. 02 refinement gate)
├─ linear moveout tracking a domain edge, onset consistent with edge distance / velocity
│    → absorbing-boundary artifact: run the enlarged-reference differencing gate
├─ flat, stationary noise floor independent of physics parameters
│    → round-off / precision floor (float32): confirm by comparing early-time
│      dynamic range; do not gate below it
└─ band-limited ringing at a filter's corner → processing edge effects (ch. 03)

3. HOW does it scale under a controlled change?
├─ scales with source amplitude        → in the physics/linear chain
├─ does NOT scale with source          → additive: numerical floor, contamination,
│                                        or a constant convention offset
├─ moves with a parameter it should be independent of (e.g. domain size)
│                                      → boundary/domain artifact
└─ invariant under everything          → you are looking at a plotting/IO bug,
                                         not a simulation bug (check the figure's
                                         own pipeline first)
```

## Convention bug vs physics bug vs discretization bug

| Symptom | Likely class | First probe |
|---|---|---|
| wrong by an exact factor (2, π, N, 1000) | convention | round-trip / unit probe (ch. 06) |
| wrong polarity, right shape | convention | sign/Fourier-kernel check |
| right kinematics, wrong amplitudes | physics/model-form or spreading correction | Green's-function benchmark (ch. 07a) |
| right early, degrading late | discretization or boundary | refinement + enlarged-reference gates |
| irreproducible between identical runs | hidden state / seeds | Δ=0 null test (ch. 03) |

## When the anomaly survives localization

If three classifying observations and the targeted probes all pass but the result
still contradicts expectation, treat the *expectation* as the hypothesis under test:
re-derive it (the ch. 07 closed forms are the usual arbiter). Some of the most
valuable findings in this program were anomalies that were correct.

## Closing the loop

Every diagnosed anomaly ends with: an error-log entry (search-first rule), a
regression test or gate that would have caught it (chs. 03/08 — the mutation
principle), and, if the cause was an assumption, a register row (ch. 06). For
recurring or high-cost failures, run a full five-whys and link it from the log entry.

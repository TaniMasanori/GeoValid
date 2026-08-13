# 04 — Stage 3: Inversion and ML

> Checklist + decision tree now; prose will deepen from the pilot.

Verification for FWI-style inversion and learned reconstruction. Everything from
chs. 02–03 applies to the forward operator; this chapter adds the failure modes unique
to fitting: gradient bugs, self-referential data, leakage, and metrics that flatter.

## Checklist — physics-based inversion

- [ ] **Adjoint/dot-product test** on the forward–adjoint pair (near machine precision;
      random vectors; run at production discretization, not just a toy).
- [ ] **Gradient test**: finite-difference directional derivative vs adjoint gradient —
      Taylor remainder decays at the correct order as the step shrinks; report the
      convergence plot, not one number.
- [ ] **Inverse-crime avoidance** (Colton & Kress; Wirgin 2004): synthetic data
      generated with a *different* solver/mesh/discretization than the inversion uses
      (different NEX, different code family), plus noise; never invert data the same
      operator produced exactly.
- [ ] **Recovery test**: known target model recovered to a stated tolerance from
      crime-free data; report resolution limits (checkerboard or point-spread) rather
      than implying uniform fidelity.
- [ ] **Trivial-model baseline**: the starting model's misfit and a smoothed-truth
      misfit bracket the claim — "the inversion improved X%" is only meaningful against
      both.

## Checklist — learned models (the DASGeo class)

- [ ] **Leakage disjointness**: train/val/test split disjoint at the *physical* unit
      (shot, not trace); split fingerprints frozen, machine-checked at load time.
- [ ] **Overfit-one-batch sanity**: the model can drive one batch's loss to ~0 —
      verifies the training loop before any capacity/data conclusion is drawn.
- [ ] **Trivial baselines reported**: zero predictor, identity (input copied to
      output), linear/deterministic physics baseline (e.g. the k-domain conversion) —
      a learned model that beats none of them is measuring the metric, not learning.
- [ ] **Seed-replicate floor**: N-seed spread measured; differences claimed only above
      `max(2%, measured floor)` (ch. 08 source ii).
- [ ] **Checkpoint truth from state_dict**: architecture facts re-detected from the
      weights, never trusted from a stored config (the `ffn_type` incident: config
      said "gelu" for every gated-FFN run).
- [ ] **Train/eval parity**: standalone evaluation reproduces the trainer's logged
      metric on the same checkpoint + data (DASGeo precedent: rel. diff < 1e-4);
      masking/wrapping conventions are part of parity (the CLS row-0 vs row-1 case
      cost +11% silently).
- [ ] **Metric cross-verification**: headline metrics recomputed by an independent
      implementation importing nothing from the training codebase (`geoval.metrics`
      qualifies by construction).
- [ ] Ablation discipline: one factor per comparison; protocol fields
      (loss schedule, splits, normalization) asserted homogeneous before pooling runs.

## Decision tree — "the model/inversion looks too good"

```
too good relative to what?
├─ beats physics bounds (resolves below aperture/bandwidth limits)
│    → leakage or inverse crime until proven otherwise:
│      re-derive split disjointness from raw data; regenerate data with a
│      different solver; check the metric's normalization
├─ beats baselines by a margin >> seed floor, but only on aggregate metrics
│    → look at per-sample distribution: a few easy samples can carry a mean;
│      inspect worst-decile examples by eye
└─ great on val, collapses on test (or on field data)
     → distribution shift or val-side tuning leakage: freeze test, audit how many
       decisions consumed val, report the gap rather than re-tuning it away
```

## Standing rule

Data that trains or tunes anything is spent for verification. Every verification
artifact in this chapter — the crime-free synthetic, the frozen test split, the
independent metric implementation — exists to keep at least one reference the model
has never touched.

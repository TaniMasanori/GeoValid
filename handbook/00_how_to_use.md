# 00 — How to Use This Handbook

This handbook exists so that **every result carries evidence it is numerically and
physically sound before it is interpreted**. It is written for day-to-day use: each
chapter opens with a one-page checklist you can apply directly, followed by the
reasoning and literature for when you need to defend a choice (in a paper, a review
response, or a defense).

The core axiom, adopted from the Manuscript-2 validation plan and applied everywhere:

> Every calculation is verified against an established, publicly used independent tool
> or an analytical solution — never only against this project's own code.

## The minimum V&V per result

Before any figure or number is interpreted, cited, or shown to others, it must have:

1. **A run manifest** — code version (SHA + dirty flag), environment, input files
   (hashed), and every result-affecting parameter. The toolkit writes this into every
   `report.json`; figures get it via the figstyle JSON sidecar. (Ch. 05)
2. **Its stage checklist consulted** — the front-matter checklist of ch. 02, 03, or 04,
   whichever stages the result passed through.
3. **Applicable gates PASS** — quantitative checks with declared tolerances and written
   rationales. A gate that was not run is a visible `SKIP` with a reason, never an
   unstated omission. (Ch. 08)
4. **An assumptions-register row for every tool in the chain** — what the tool assumes,
   whether that assumption was verified for this use, and the limitation if violated.
   (Ch. 06)

This is deliberately small. It is the floor, not the ceiling: the per-stage chapters
add checks proportional to how load-bearing the result is.

## Status vocabulary

Every check in this methodology reports exactly one of four statuses. The words are
chosen so that a report can be scanned in seconds and so that absence of evidence is
never silent:

| Status | Meaning | Semantics |
|---|---|---|
| `PASS` | Metric satisfies its declared tolerance | Evidence recorded (metric value, tolerance, rationale) |
| `FAIL` | Metric violates its tolerance | The result must not be interpreted until resolved or the gate is explicitly waived with a written reason |
| `WARN` | Passes, but within the declared warning margin of the threshold, or passes with a caveat | Interpret with the caveat attached; consider tightening the experiment |
| `SKIP` | Check not run | The reason is mandatory (missing reference run, external tool not built, not applicable). A `SKIP` is visible in the report — it marks a known gap, not a pass |

A report's overall status is the worst status of its members (`FAIL` > `SKIP` > `WARN` >
`PASS`). A report containing a `SKIP` is not fully verified, and says so.

## How the handbook maps to a research workflow

| You are doing… | Read | Typical gates |
|---|---|---|
| Running a wave simulation (SPECFEM, Devito) | Ch. 02, 07 | analytical benchmark, grid/dt convergence, boundary accuracy, reciprocity |
| Building or running a processing chain (filtering, F-K, DAS conversion) | Ch. 03 | closed-form input recovery, physics identity, adjoint test, Δ=0 null, golden master |
| Training/inverting (FWI, ML reconstruction) | Ch. 04 | gradient test, inverse-crime separation, leakage disjointness, baselines, seed floors |
| Adopting a new package or theory | Ch. 06 | assumptions register + targeted convention checks |
| Choosing a tolerance for any of the above | Ch. 08 | — |
| Staring at a result that looks wrong | Ch. 09 | — |
| Packaging evidence for a paper/defense | Ch. 05 | manifest + claim-traceability matrix |

## Using the toolkit

A verification run is a plain Python script — no configuration language:

```python
from geoval.checks import Report
from geoval.checks.library import AnalyticComparisonCheck

report = Report("homogeneous Green's function benchmark", outdir="out/")
report.add(AnalyticComparisonCheck(...).run())
report.write()   # -> out/report.md, out/report.json, out/figures/*
```

`report.json` is machine-readable and carries the manifest; `report.md` is the human
artifact you attach to a result. Chapter 08 governs every tolerance that appears in a
check; the `Tolerance` dataclass refuses to exist without a `rationale` string for
that reason.

## Reading order

First time: 01 (concepts) → 08 (gate design) → your stage chapter. Afterwards the
front-matter checklists are the working interface; the prose is for when a choice
needs defending.

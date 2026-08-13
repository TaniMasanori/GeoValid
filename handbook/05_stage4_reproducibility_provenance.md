# 05 — Stage 4: Reproducibility and Provenance

> Checklist + patterns now; prose will deepen from the pilot.

Provenance is what makes the other chapters' evidence durable: a gate that passed on
an unrecorded configuration proves nothing six months later. The unit of provenance
here is the **run manifest**, and the design rule is that manifests are *written by
machines, reconciled against by machines* — hand-maintained records drift.

## Checklist — per result that leaves the project (figure, table, claim)

- [ ] **Run manifest exists**: timestamp, host, package versions, git SHA + dirty flag
      of every involved repo, sha256 of every input file, every result-affecting
      parameter. Written automatically by `Report.write()`; never assembled by hand.
- [ ] **Figures carry sidecars**: same-basename `.json` with `generation` /
      `input_files` / `parameters` / `plot_settings` (the figstyle contract —
      `geoval`'s report manifest uses the same field names, one schema for both).
- [ ] **Golden fingerprints for frozen artifacts**: datasets/splits/checkpoints that
      claims depend on are hashed, and the hash is *re-verified from the artifact at
      use time* — a fingerprint copied forward from a config is a label, not a check
      (the test-set-identity lesson: the pickle actually loaded was never re-hashed).
- [ ] **Claim-traceability row**: each manuscript claim maps to the run(s), report(s),
      and figures that support it (table template below).
- [ ] **Environment reproducible**: `requirements.txt` floors + the manifest's exact
      versions; conda envs named in the manifest when a step runs outside the venv
      (e.g. the Devito env).

## Claim-traceability matrix (template)

| Claim (manuscript §) | Result artifact | Report (gates) | Runs (manifest) | Status |
|---|---|---|---|---|
| "boundary artifact < weakest reflection" | Fig. NN | `overthrust_pilot/report.json` → BoundaryAccuracy PASS | E2/E3 run dirs + SHAs | ✔ |

One row per claim, filled as the claim is written, not at submission time. A claim
whose row cannot be completed is not ready to make.

## The tiered-audit pattern (generalized from the Manuscript-2 validation plan)

When verifying an existing body of results (rather than one new run), order the audit
by leverage, as a checklist ledger with `[ ]`/`[x]`/`[-]`(waived + reason) states:

- **Tier 0 — trust anchors**: list what is *already* validated and must not be redone;
  audits build on anchors, not around them. Also list settled/rebutted concerns so
  they are not re-litigated.
- **Tier 1 — headline numbers**: independently recompute the numbers claims rest on
  (cheapest, highest value).
- **Tier 2 — artifact integrity**: re-verify the intermediate artifacts everything
  loads (fingerprints re-hashed from disk, configs cross-checked against weights,
  sidecars reconciled with aggregates).
- **Tier 3 — process gates**: the automation that keeps future runs honest (launch
  hooks, gates-green markers, parse gates on the files hooks read).
- **Tier 4 — physics/analytical validation**: the ch. 07 benchmarks and ch. 02/03
  gates applied to the pipeline as built.

The plan file itself is the ledger of record: prescriptions checked off in place, with
date + evidence per item. GeoValification provides the pattern and the tooling; each
project keeps its own ledger.

## Standing rules

- **State the truth's location once.** For every fact (architecture, split, dataset
  version) there is exactly one authoritative source (state_dict, hashed artifact,
  manifest) and everything else is derived, or labeled as a copy.
- **Records that machines read get parse gates.** A hook or check that greps a
  hand-edited file must have a test asserting the file still parses (the
  GOLDEN_REFS/R8 lesson: a formatting edit silently disarmed a launch gate).
- **Relative dates and "current" pointers rot.** Manifests carry absolute timestamps
  and immutable identifiers (SHA, hash), never "latest".

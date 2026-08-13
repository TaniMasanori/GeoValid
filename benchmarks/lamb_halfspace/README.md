# lamb_halfspace — Lamb's problem vs Gar6more2D (external tool)

Status: **SKIP until Gar6more2D is built** — `geoval.benchmarks.lamb` reports
SKIP-with-reason from every check script until then. The input/output adapter
is deliberately left unwired until a built executable exists, so the deck
format and output column layout are *verified against the real tool*, never
assumed (handbook ch. 06).

## Building Gar6more2D

Gar6more2D is Fortran (Diaz & Ezziani, INRIA — analytical Cagniard–de Hoop
solutions for 2D homogeneous/bi-layered acoustic/elastic/poroelastic media
with free or coupled interfaces).

```bash
# source: https://gitlab.inria.fr/jdiaz/gar6more2d
git clone https://gitlab.inria.fr/jdiaz/gar6more2d.git
cd gar6more2d
# needs gfortran + cmake (see the repo's README for current instructions)
mkdir build && cd build && cmake .. && make
export GAR6MORE2D_BIN=$PWD/Gar6more2D   # then re-run the benchmark
```

## Planned comparison (handbook ch. 07b)

Elastic half-space, vertical point force at the free surface, receivers on
the surface at several offsets — the SPECFEM validation configuration
(Komatitsch & Vilotte 1998):

| Gate | Tolerance | Rationale |
|---|---|---|
| Rayleigh arrival | < 1% of r/V_R (V_R from `halfspace_rayleigh_velocity`) | ch. 08 source iii |
| surface-wave window GOF | Kristeková ≥ 8 | ch. 08 source iii |
| P arrival | < 1% of r/vp | ch. 08 source iii |

Wiring checklist once the executable exists: run the repo's own example deck
first, pin the output format in a fixture test, then write the deck
writer/parser in `geoval.benchmarks.lamb` against that fixture.

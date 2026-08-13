"""Analytical/reference solutions: homogeneous Green's functions, layered
dispersion (disba wrap), 1D reflectivity, Lamb's problem (Gar6more2D wrap).

Uniform API: each family exposes functions returning (t, traces, meta) for a
declared geometry. Optional backends degrade to a clear "not available" error
that callers convert to a SKIP check status, never a hard crash.
"""

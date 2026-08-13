"""IO adapters: SPECFEM .semv/STATIONS readers and .npy gather loaders.

Behavior-pinned against GeoDAS (das_utils.load_semv_file) via fixture tests —
geoval only reads simulation outputs, it never re-implements conversions.
"""

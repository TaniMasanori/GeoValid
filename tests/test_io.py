"""IO adapters against real fixtures cut from the GeoDAS tune30 run, plus a
behavior-pin against GeoDAS's own reader when that repo is importable."""

import sys
from pathlib import Path

import numpy as np
import pytest

from geoval.io.gathers import load_converted
from geoval.io.specfem import load_gather, read_semv, read_stations

FIXTURES = Path(__file__).parent / "fixtures"


def test_read_semv_real_fixture():
    t, v = read_semv(FIXTURES / "DAS.mini.FXX.semv")
    assert t.shape == v.shape == (400,)
    dt = np.diff(t)
    # the ascii time column is rounded, so dt jitters at ~1e-8 s; sampling is
    # uniform only to that precision — never reconstruct t from diffs
    assert np.allclose(dt, dt[0], atol=1e-6)


def test_read_semv_behavior_pinned_against_geodas():
    """geoval.io must return exactly what GeoDAS's reader returns."""
    geodas = Path("/home/masa/GeoDAS")
    if not (geodas / "das_utils.py").exists():
        pytest.skip("GeoDAS repo not present on this machine")
    sys.path.insert(0, str(geodas))
    try:
        try:
            from das_utils import load_semv_file
        except ImportError as exc:
            pytest.skip(f"das_utils not importable here: {exc}")
        theirs = load_semv_file(str(FIXTURES / "DAS.mini.FXX.semv"))
    finally:
        sys.path.remove(str(geodas))
    _, ours = read_semv(FIXTURES / "DAS.mini.FXX.semv")
    np.testing.assert_array_equal(ours, theirs)


def test_read_stations_2d_vs_3d_column_difference():
    """The x-column moves between 2D and 3D layouts (handbook ch. 06)."""
    s3 = read_stations(FIXTURES / "STATIONS_3d", dims=3)
    assert s3["DAS00001"]["x"] == 400.5    # 3D: x at index 3
    assert s3["DAS00001"]["y"] == 500.0
    s2 = read_stations(FIXTURES / "STATIONS_2d", dims=2)
    assert s2["S0001"]["x"] == 400.5       # 2D: x at index 2
    assert s2["S0001"]["z"] == 0.0
    with pytest.raises(ValueError, match="dims"):
        read_stations(FIXTURES / "STATIONS_2d", dims=4)


def _make_mini_run(tmp_path):
    (tmp_path / "DATA").mkdir()
    (tmp_path / "OUTPUT_FILES").mkdir()
    (tmp_path / "DATA" / "STATIONS").write_text(
        "S2 DAS 120.0 0.0\nS1 DAS 110.0 0.0\nG1 GE 500.0 0.0\n")
    t = np.linspace(0, 0.1, 11)
    for name, scale in (("S1", 1.0), ("S2", 2.0)):
        np.savetxt(tmp_path / "OUTPUT_FILES" / f"DAS.{name}.BXX.semv",
                   np.column_stack([t, scale * np.sin(t)]))
    return t


def test_load_gather_sorts_by_offset(tmp_path):
    t_in = _make_mini_run(tmp_path)
    offsets, t, gather = load_gather(tmp_path, dims=2, src_x=100.0)
    np.testing.assert_allclose(offsets, [10.0, 20.0])   # sorted, src-relative
    assert gather.shape == (t_in.size, 2)
    np.testing.assert_allclose(gather[:, 1], 2.0 * np.sin(t))


def test_load_gather_empty_raises(tmp_path):
    _make_mini_run(tmp_path)
    with pytest.raises(FileNotFoundError, match="no "):
        load_gather(tmp_path, dims=2, component="BXZ")


def test_load_converted_raises_on_empty(tmp_path):
    with pytest.raises(FileNotFoundError):
        load_converted(tmp_path, 1)
    np.save(tmp_path / "das_strain_rate_001.npy", np.zeros((3, 3)))
    out = load_converted(tmp_path, 1)
    assert out["das_strain_rate"].shape == (3, 3)

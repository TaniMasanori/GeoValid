"""The promote guard must publish clean PASS runs and refuse everything else.

These are the mutation-test-style proofs for the new gate machinery: a
promotion step that cannot refuse verifies nothing.
"""
import json
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "scripts"))
import promote_results  # noqa: E402


def make_out(tmp_path, overall="PASS", dirty=False, with_fig=True):
    out = tmp_path / f"family_{overall}_{dirty}_{with_fig}" / "out"
    (out / "figures").mkdir(parents=True)
    (out / "report.json").write_text(json.dumps(
        {"overall": overall, "generation": {"geoval_git": {"dirty": dirty}}}))
    (out / "report.md").write_text("# report\n\n![fig](figures/fig_x.png)\n")
    if with_fig:
        (out / "figures" / "fig_x.png").write_bytes(b"\x89PNG")
        (out / "figures" / "fig_x.json").write_text("{}")
    return out


def test_promotes_clean_pass(tmp_path):
    out = make_out(tmp_path)
    dest = tmp_path / "results" / "family"
    copied = promote_results.promote(out, dest)
    assert (dest / "report.md").is_file()
    assert (dest / "report.json").is_file()
    assert (dest / "figures" / "fig_x.png").is_file()
    assert (dest / "figures" / "fig_x.json").is_file()
    assert len(copied) == 4


def test_refuses_fail_and_skip(tmp_path):
    dest = tmp_path / "results" / "family"
    for overall in ("FAIL", "SKIP"):
        out = make_out(tmp_path, overall=overall)
        with pytest.raises(ValueError, match="PASS or WARN"):
            promote_results.promote(out, dest)
        assert not dest.exists()


def test_refuses_dirty_tree(tmp_path):
    out = make_out(tmp_path, dirty=True)
    dest = tmp_path / "results" / "family"
    with pytest.raises(ValueError, match="dirty"):
        promote_results.promote(out, dest)
    assert not dest.exists()


def test_refuses_missing_figures(tmp_path):
    out = make_out(tmp_path, with_fig=False)
    dest = tmp_path / "results" / "family"
    with pytest.raises(ValueError, match="figures"):
        promote_results.promote(out, dest)
    assert not dest.exists()

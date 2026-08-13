"""Report writing and provenance manifest: schema, overall status, hashing."""

import hashlib
import json

from geoval.checks import Check, Report, Tolerance
from geoval.provenance import manifest


def _pass_result():
    return Check.evaluate("demo-pass", {"x": 0.001},
                          [Tolerance("x", "<", 0.01, "test rationale")])


def test_report_writes_md_and_json(tmp_path):
    report = Report("unit demo", tmp_path / "out")
    report.add(_pass_result())
    report.add(Check.skip("demo-skip", "reference run not local"))
    paths = report.write(command="pytest", params={"seed": 0})

    payload = json.loads(paths["json"].read_text())
    # sidecar-aligned manifest keys (figstyle contract, handbook ch. 05)
    for key in ("title", "overall", "checks", "generation",
                "input_files", "parameters"):
        assert key in payload
    assert payload["overall"] == "SKIP"      # worst member: SKIP > PASS
    assert payload["parameters"] == {"seed": 0}
    assert payload["generation"]["command"] == "pytest"

    md = paths["md"].read_text()
    assert "unit demo" in md
    assert "reference run not local" in md   # SKIP reasons are visible
    assert "test rationale" in md            # rationales travel with gates


def test_report_overall_fail_dominates(tmp_path):
    report = Report("fail demo", tmp_path / "out")
    report.add(_pass_result())
    report.add(Check.evaluate("demo-fail", {"x": 5.0},
                              [Tolerance("x", "<", 0.01, "r")]))
    assert report.overall == "FAIL"


def test_manifest_hashes_inputs(tmp_path):
    f = tmp_path / "input.npy"
    f.write_bytes(b"geoval test bytes")
    man = manifest.capture(command="cmd", inputs={"data": f}, params={"a": 1})
    entry = man["input_files"]["data"]
    assert entry["sha256"] == hashlib.sha256(b"geoval test bytes").hexdigest()
    assert entry["bytes"] == 17
    assert man["parameters"] == {"a": 1}


def test_manifest_missing_input_recorded_not_raised(tmp_path):
    man = manifest.capture(inputs={"gone": tmp_path / "nope.npy"})
    assert man["input_files"]["gone"]["missing"] is True


def test_manifest_captures_geoval_git():
    man = manifest.capture()
    repo = man["generation"]["geoval_git"]
    assert repo and repo["sha"], "geoval repo SHA should be captured"

"""Gate framework: tolerance semantics, status aggregation, SKIP discipline."""

import pytest

from geoval.checks import FAIL, PASS, SKIP, WARN, Check, Tolerance, worst_status


def test_tolerance_ops():
    tol = Tolerance("x", "<", 0.01, "test rationale")
    assert tol.check(0.001) == PASS
    assert tol.check(0.02) == FAIL
    assert Tolerance("x", ">=", 8.0, "r").check(9.0) == PASS
    assert Tolerance("x", ">=", 8.0, "r").check(7.9) == FAIL


def test_tolerance_requires_rationale():
    with pytest.raises(ValueError, match="rationale"):
        Tolerance("x", "<", 0.01, "")
    with pytest.raises(ValueError, match="rationale"):
        Tolerance("x", "<", 0.01, "   ")


def test_tolerance_rejects_unknown_op():
    with pytest.raises(ValueError, match="op"):
        Tolerance("x", "==", 0.0, "r")


def test_warn_band():
    tol = Tolerance("x", "<", 0.01, "r", warn=0.005)
    assert tol.check(0.001) == PASS
    assert tol.check(0.007) == WARN
    assert tol.check(0.02) == FAIL
    # warn threshold must sit on the passing side of the gate
    with pytest.raises(ValueError, match="passing side"):
        Tolerance("x", "<", 0.01, "r", warn=0.02)


def test_nonfinite_metric_fails():
    tol = Tolerance("x", "<", 0.01, "r")
    assert tol.check(float("nan")) == FAIL
    assert tol.check(float("inf")) == FAIL
    assert tol.check(None) == FAIL


def test_worst_status_ordering():
    assert worst_status([PASS, WARN]) == WARN
    assert worst_status([PASS, SKIP, WARN]) == SKIP
    assert worst_status([PASS, SKIP, FAIL]) == FAIL
    assert worst_status([]) == SKIP


def test_evaluate_aggregates_worst():
    tols = [Tolerance("a", "<", 1.0, "r"), Tolerance("b", "<", 1.0, "r")]
    res = Check.evaluate("demo", {"a": 0.5, "b": 2.0}, tols)
    assert res.status == FAIL
    per = {t["metric"]: t["status"] for t in res.to_dict()["tolerances"]}
    assert per == {"a": PASS, "b": FAIL}


def test_evaluate_refuses_gateless_check():
    with pytest.raises(ValueError, match="cannot .*fail|no tolerances"):
        Check.evaluate("demo", {"a": 1.0}, [])


def test_evaluate_missing_metric_raises():
    with pytest.raises(KeyError, match="missing"):
        Check.evaluate("demo", {"a": 1.0}, [Tolerance("b", "<", 1.0, "r")])


def test_skip_requires_reason():
    res = Check.skip("demo", "external tool not built")
    assert res.status == SKIP and "not built" in res.details
    with pytest.raises(ValueError, match="reason"):
        Check.skip("demo", "")

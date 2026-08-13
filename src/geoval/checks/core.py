"""Check / Tolerance / CheckResult: the gate framework.

A check computes metrics and evaluates them against declared tolerances; every
tolerance carries a mandatory written rationale (handbook ch. 08). Statuses
follow the handbook ch. 00 vocabulary: PASS / WARN / SKIP / FAIL, and a set of
results aggregates to the *worst* member status — never a score.
"""
from __future__ import annotations

import math
import operator
from dataclasses import dataclass, field

PASS, WARN, SKIP, FAIL = "PASS", "WARN", "SKIP", "FAIL"

#: aggregation severity: a report is only as good as its worst check
_SEVERITY = {PASS: 0, WARN: 1, SKIP: 2, FAIL: 3}

_OPS = {"<": operator.lt, "<=": operator.le, ">": operator.gt, ">=": operator.ge}


def worst_status(statuses) -> str:
    statuses = list(statuses)
    if not statuses:
        return SKIP
    return max(statuses, key=_SEVERITY.__getitem__)


@dataclass(frozen=True)
class Tolerance:
    """A declared acceptance criterion: ``metric  op  value``.

    ``rationale`` is required and has no default: a tolerance nobody can
    justify is a tolerance that will be quietly widened the first time it
    fails (handbook ch. 08). ``warn`` is an optional second threshold on the
    passing side of ``value``; metrics past ``warn`` (toward the threshold)
    report WARN instead of PASS.
    """

    metric: str
    op: str
    value: float
    rationale: str
    warn: float | None = None

    def __post_init__(self):
        if self.op not in _OPS:
            raise ValueError(f"unknown op {self.op!r}; expected one of {sorted(_OPS)}")
        if not self.rationale or not self.rationale.strip():
            raise ValueError(
                "Tolerance requires a written rationale (handbook ch. 08): "
                "derive it from the weakest signal of interest, a measured "
                "noise floor, or a cited literature band."
            )
        if self.warn is not None:
            # the warn threshold must sit on the passing side of the gate
            if not _OPS[self.op](self.warn, self.value):
                raise ValueError(
                    f"warn={self.warn} is not on the passing side of "
                    f"{self.op} {self.value}"
                )

    def check(self, x: float) -> str:
        if x is None or not math.isfinite(x):
            return FAIL
        if not _OPS[self.op](x, self.value):
            return FAIL
        if self.warn is not None and not _OPS[self.op](x, self.warn):
            return WARN
        return PASS

    def to_dict(self) -> dict:
        return {"metric": self.metric, "op": self.op, "value": self.value,
                "warn": self.warn, "rationale": self.rationale}


@dataclass
class CheckResult:
    name: str
    status: str
    metrics: dict = field(default_factory=dict)
    tolerances: list = field(default_factory=list)
    figures: list = field(default_factory=list)
    details: str = ""

    def to_dict(self) -> dict:
        tols = []
        for tol in self.tolerances:
            d = tol.to_dict()
            value = self.metrics.get(tol.metric)
            d["metric_value"] = value
            d["status"] = tol.check(value)
            tols.append(d)
        return {
            "name": self.name,
            "status": self.status,
            "metrics": {k: _jsonable(v) for k, v in self.metrics.items()},
            "tolerances": tols,
            "figures": [str(f) for f in self.figures],
            "details": self.details,
        }


def _jsonable(v):
    try:
        return float(v)
    except (TypeError, ValueError):
        return v


class Check:
    """Base class: subclasses implement ``run() -> CheckResult``.

    ``evaluate`` is the shared gate logic; ``skip`` is the only way a check
    should report "not run" — a SKIP without a reason is not representable.
    """

    name: str = "check"

    def run(self) -> CheckResult:
        raise NotImplementedError

    @staticmethod
    def evaluate(name: str, metrics: dict, tolerances: list,
                 figures=(), details: str = "") -> CheckResult:
        if not tolerances:
            raise ValueError(
                f"check {name!r} declares no tolerances; a check that cannot "
                "fail verifies nothing (handbook ch. 08). For diagnostics-only "
                "output construct a CheckResult explicitly."
            )
        statuses = []
        for tol in tolerances:
            if tol.metric not in metrics:
                raise KeyError(f"check {name!r}: tolerance references missing "
                               f"metric {tol.metric!r}")
            statuses.append(tol.check(metrics[tol.metric]))
        return CheckResult(name=name, status=worst_status(statuses),
                           metrics=dict(metrics), tolerances=list(tolerances),
                           figures=list(figures), details=details)

    @staticmethod
    def skip(name: str, reason: str) -> CheckResult:
        if not reason or not reason.strip():
            raise ValueError("SKIP requires a reason (handbook ch. 00)")
        return CheckResult(name=name, status=SKIP, details=reason)

PY      ?= python3
VENV    := venv
VPY     := $(VENV)/bin/python
VPIP    := $(VENV)/bin/pip

.PHONY: venv install test test-extras lint figlint clean

venv:
	$(PY) -m venv $(VENV)

install:
	$(VPIP) install -U pip
	$(VPIP) install -r requirements.txt
	$(VPIP) install -e .

install-extras:
	$(VPIP) install -r requirements-extras.txt

test:
	$(VPY) -m pytest

# includes cross-checks against optional backends (disba, pyrocko); those
# tests skip themselves when the backend is absent
test-extras:
	$(VPY) -m pytest -m extras

lint:
	$(VENV)/bin/ruff check src tests benchmarks examples

figlint:
	$(VPY) scripts/figure_lint.py "benchmarks/**/*.py" "examples/**/*.py"

clean:
	rm -rf .pytest_cache .ruff_cache src/geoval.egg-info
	find . -name __pycache__ -type d -not -path "./venv/*" -exec rm -rf {} +

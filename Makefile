PY      ?= python3
VENV    := venv
VPY     := $(VENV)/bin/python
VPIP    := $(VENV)/bin/pip

CONDA   ?= /home/masa/miniconda3/bin/conda

.PHONY: venv install install-extras test test-extras lint figlint clean \
        benchmark-greens benchmark-reflectivity benchmark-dispersion \
        benchmarks results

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

# first end-to-end verification report: Devito (conda env) vs analytic (venv)
benchmark-greens:
	$(CONDA) run -n devito python benchmarks/greens_homog/run_devito_homog.py
	$(VPY) benchmarks/greens_homog/compare_devito_analytic.py

benchmark-reflectivity:
	$(CONDA) run -n devito python benchmarks/reflectivity_layered/run_devito_1d.py
	$(VPY) benchmarks/reflectivity_layered/compare_reflectivity.py

# venv-only (no Devito): disba reference curve vs closed-form anchors
benchmark-dispersion:
	$(VPY) benchmarks/dispersion_layered/run_disba_layered.py
	$(VPY) benchmarks/dispersion_layered/compare_dispersion.py

benchmarks: benchmark-greens benchmark-reflectivity benchmark-dispersion

# promote clean PASS/WARN reports + figures from out/ into the committed
# results/ tree (refuses dirty-tree or SKIP/FAIL reports)
results:
	$(VPY) scripts/promote_results.py

clean:
	rm -rf .pytest_cache .ruff_cache src/geoval.egg-info
	find . -name __pycache__ -type d -not -path "./venv/*" -exec rm -rf {} +

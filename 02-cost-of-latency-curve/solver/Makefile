# Run from this folder.
PY := .venv/bin/python

env:
	python3.12 -m venv .venv && $(PY) -m pip install -r requirements.txt

test:
	$(PY) -m pytest -q tests

# the cache, about a quarter of an hour on two cores
table:
	$(PY) run_checks.py table

# every check in PREDICTIONS.md, then results/checks.json and results/perf.json; exits 1 if any check fails
checks:
	$(PY) run_checks.py units
	$(PY) run_checks.py report

# the whole set again from scratch, compared with the first run
repeat:
	cp results/checks.json .cache/checks_first.json
	rm -rf .cache/units
	$(PY) run_checks.py units
	-$(PY) run_checks.py report
	cmp results/checks.json .cache/checks_first.json && echo "same results twice"

all: test table checks

.PHONY: env test table checks repeat all

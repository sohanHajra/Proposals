# Run from this folder. `make all` rebuilds everything in results/ from scratch.
PY := .venv/bin/python

env:
	python3.12 -m venv .venv && $(PY) -m pip install -r requirements.txt

algebra:
	$(PY) algebra/check.py

dp:
	$(PY) sim/run.py dp

# two workers share the batches
mc:
	$(PY) sim/run.py mc --worker 0 --workers 2 & $(PY) sim/run.py mc --worker 1 --workers 2; wait

aggregate:
	$(PY) sim/run.py aggregate

figures:
	$(PY) sim/figures.py

# the follow up on the D0 arms, about two minutes
d0check:
	$(PY) sim/d0_check.py

all: algebra dp mc aggregate figures d0check

.PHONY: env algebra dp mc aggregate figures d0check all

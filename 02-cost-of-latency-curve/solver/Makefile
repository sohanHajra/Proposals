# Run from this folder.
PY := .venv/bin/python

env:
	python3.12 -m venv .venv && $(PY) -m pip install -r requirements.txt

test:
	$(PY) -m pytest -q tests

.PHONY: env test

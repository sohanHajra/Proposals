# Run from this folder.
PY := .venv/bin/python

env:
	python3.12 -m venv .venv && $(PY) -m pip install -r requirements.txt

test:
	$(PY) -m pytest -q tests

# the cache, two workers share the rows
table:
	$(PY) run_checks.py table --worker 0 --workers 2 & $(PY) run_checks.py table --worker 1 --workers 2; wait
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

# where the two failing checks fail, and whether a simulation agrees with the solver there
followup:
	$(PY) followup.py

# the buyer chance checks in PREDICTIONS_fill_chance.md, then results/fill_chance.json
fill_chance:
	for s in P2 P3 P4 P5 P7 P8; do $(PY) fill_chance.py $$s || exit 1; done
	for ms in 500 100 10 1 0.1 0.01; do for r in per_slot poisson; do $(PY) fill_chance.py P6_$${ms}_$$r || exit 1; done; done
	$(PY) fill_chance.py report

# the tick model checks in PREDICTIONS_tick.md, then results/tick_checks.json
tick:
	$(PY) tick_checks.py

# the check on (D.5) with four slot models, then results/tick_slot_models.json
tick_slots:
	$(PY) tick_slot_checks.py

all: test table checks followup

.PHONY: env test table checks repeat followup fill_chance tick tick_slots all

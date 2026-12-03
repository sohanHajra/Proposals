# Run from the proposal folder. Step 0 uses the 01 environment as pinned at tag v0.1-signal-to-fill.
PY := ../01-signal-to-fill/.venv/bin/python
DAY ?= 2026-11-01

env:
	$(MAKE) -C ../01-signal-to-fill env

# every symbol in that day's universe, then the summary
step0:
	STEP0_DAY=$(subst -,/,$(DAY)) $(PY) step0/step0.py results/step0/$(DAY)/universe.txt 0 1
	$(PY) step0/summarize.py $(DAY)

# the summary alone, from the committed per symbol table
summary:
	$(PY) step0/summarize.py $(DAY)

verify:
	cd .. && python3 -m claimcheck $(notdir $(CURDIR))

.PHONY: env step0 summary verify

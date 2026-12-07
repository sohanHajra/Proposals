# Run from the proposal folder. The 01 Python setup and code are reused as they are at tag v0.1-signal-to-fill
# (checked as code, docstrings and comments aside), and the 01.b code is copied into src/s2fc from tag
# v0.1-signal-cost-confirm (tests/test_frozen.py lists exactly which files differ).
PY := ../01-signal-to-fill/.venv/bin/python
export PYTHONPATH := src
B01DATA := ../01b-signal-cost-confirm/data

env:
	$(MAKE) -C ../01-signal-to-fill env

test:
	$(PY) -m pytest -q tests

# the four units on 2026-09-01, read from 01.b's converted files, each once
build_day:
	S2FC_DATA=$(B01DATA) $(PY) -m s2fc.run cryptostruct BTCUSDT 2026-09-01 next
	S2FC_DATA=$(B01DATA) $(PY) -m s2fc.run cryptostruct BTCUSDT 2026-09-01 next
	S2FC_DATA=$(B01DATA) $(PY) -m s2fc.run cryptostruct BTCUSDT 2026-09-01 next
	S2FC_DATA=$(B01DATA) $(PY) -m s2fc.run cryptostruct BTCUSDT 2026-09-01 next

# C1 on 2026-09-01 through this runner against 01.b's stored build result, every number
identity:
	$(PY) -m s2fc.identity

power:
	$(PY) -m s2fc.power

# the next unit of one listed day, e.g. make next DAY=2026-12-09
next:
	$(PY) -m s2fc.run cryptostruct BTCUSDT $(DAY) next

status:
	$(PY) -m s2fc.run cryptostruct BTCUSDT $(DAY) status

verdict:
	$(PY) -m s2fc.verdict

verify:
	cd .. && python3 -m claimcheck $(notdir $(CURDIR))

.PHONY: env test build_day identity power next status verdict verify

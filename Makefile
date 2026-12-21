PYTHON ?= python3.12
export PYTHONPATH := src

.PHONY: test simulate scenarios sensitivity validate preview report clean

test:
	$(PYTHON) -m pytest -q

simulate:
	$(PYTHON) -m uhi simulate

scenarios:
	$(PYTHON) -m uhi scenarios

sensitivity:
	$(PYTHON) -m uhi sensitivity

validate:
	$(PYTHON) -m uhi validate

preview:
	$(PYTHON) tools/make_preview.py

report:
	$(PYTHON) -m uhi report --output report.md

clean:
	find . -name __pycache__ -type d -prune -exec rm -rf {} +
	rm -rf .pytest_cache

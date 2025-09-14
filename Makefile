.PHONY: install render clean
PYTHON := $(if $(wildcard .venv/bin/python),.venv/bin/python,python3)
PIP := $(PYTHON) -m pip

install:
	@test -d .venv || python3 -m venv .venv
	$(PIP) install -U pip
	$(PIP) install -r requirements.txt

render:
	QUARTO_PYTHON=.venv/bin/python quarto render workflow.qmd

clean:
	rm -rf _site

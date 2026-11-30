.PHONY: install install-dev test

install:
	python3 -m pip install -r requirements.txt

install-dev:
	python3 -m pip install -r requirements.txt -r requirements-dev.txt

test:
	python3 -m pytest -q

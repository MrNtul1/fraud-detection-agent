.PHONY: install check format test lint typecheck

install:
	python -m pip install -e ".[dev]"

check: lint format test typecheck

lint:
	ruff check .

format:
	black --check .

test:
	pytest

typecheck:
	mypy

.PHONY: help install install-dev test lint format clean run-login init

help:
	@echo "AstroEmpires Automation Framework"
	@echo ""
	@echo "Available commands:"
	@echo "  make install       - Install dependencies"
	@echo "  make install-dev   - Install dependencies with dev tools"
	@echo "  make test          - Run tests"
	@echo "  make lint          - Run linting checks"
	@echo "  make format        - Format code with black and isort"
	@echo "  make clean         - Clean up generated files"
	@echo "  make init          - Initialize .env configuration"
	@echo "  make login         - Run login smoke test"
	@echo "  make login-debug   - Run login test in debug mode with browser visible"

install:
	poetry install
	poetry run playwright install

install-dev:
	poetry install --with dev
	poetry run playwright install

test:
	poetry run pytest -v

lint:
	poetry run black --check astroempires tests
	poetry run isort --check astroempires tests
	poetry run flake8 astroempires tests

format:
	poetry run black astroempires tests
	poetry run isort astroempires tests

clean:
	find . -type d -name __pycache__ -exec rm -rf {} +
	find . -type f -name "*.pyc" -delete
	rm -rf .pytest_cache
	rm -rf .mypy_cache
	rm -rf build dist *.egg-info

init:
	poetry run astroempires-automation init

login:
	poetry run astroempires-automation login --log-level=INFO

login-debug:
	poetry run astroempires-automation login --headless=false --log-level=DEBUG

.PHONY: help install install-dev test lint format clean build publish

# Default target
help:
	@echo "PDF Chapter Splitter - Development Commands"
	@echo "=========================================="
	@echo ""
	@echo "Installation:"
	@echo "  install      - Install production dependencies"
	@echo "  install-dev  - Install development dependencies"
	@echo ""
	@echo "Development:"
	@echo "  test         - Run tests"
	@echo "  lint         - Run linting checks"
	@echo "  format       - Format code with Black"
	@echo "  type-check   - Run type checking with mypy"
	@echo ""
	@echo "Build & Release:"
	@echo "  build        - Build package"
	@echo "  clean        - Clean build artifacts"
	@echo "  publish      - Build and publish to PyPI"
	@echo ""
	@echo "Quality:"
	@echo "  check-all    - Run all quality checks"
	@echo "  coverage     - Run tests with coverage"

# Installation
install:
	pip install -r requirements.txt

install-dev:
	pip install -r requirements.txt
	pip install -e ".[dev]"

# Development
test:
	pytest tests/ -v --cov=. --cov-report=html --cov-report=term-missing

lint:
	flake8 . --count --select=E9,F63,F7,F82 --show-source --statistics
	flake8 . --count --exit-zero --max-complexity=10 --max-line-length=88 --statistics

format:
	black . --line-length=88

type-check:
	mypy . --ignore-missing-imports

# Quality checks
check-all: format lint type-check test

coverage:
	pytest tests/ --cov=. --cov-report=html --cov-report=term-missing

# Build and release
build:
	python setup.py sdist bdist_wheel

clean:
	rm -rf build/
	rm -rf dist/
	rm -rf *.egg-info/
	rm -rf htmlcov/
	rm -rf .pytest_cache/
	rm -rf .mypy_cache/
	find . -type d -name __pycache__ -delete
	find . -type f -name "*.pyc" -delete

publish: clean build
	twine upload dist/*

# Documentation
docs:
	@echo "Building documentation..."
	# Add documentation building commands here

# Development helpers
dev-setup: install-dev
	pre-commit install

run-example:
	python main.py "examples/sample_input.pdf"

# Git helpers
git-hooks:
	pre-commit install

# Docker (if needed)
docker-build:
	docker build -t pdf-splitter .

docker-run:
	docker run -v $(PWD):/app pdf-splitter python main.py "examples/sample_input.pdf"

# Quick test
quick-test:
	python -c "import fitz; import pytesseract; import PIL; print('All dependencies imported successfully!')"

# Show project info
info:
	@echo "PDF Chapter Splitter v1.0.0"
	@echo "Python version: $(shell python --version)"
	@echo "Pip version: $(shell pip --version)"
	@echo "Tesseract version: $(shell tesseract --version 2>/dev/null | head -1 || echo 'Tesseract not found')" 
#!/usr/bin/env just --justfile

# Default recipe - show available commands
default:
    @just --list

# Install dependencies
install:
    uv sync --all-extras

# Run in development mode with auto-reload
dev port="8001":
    @echo "Starting development server with auto-reload on port {{port}}..."
    uv run uvicorn src.server:app --reload --host 0.0.0.0 --port {{port}}

# Run tests
test:
    @echo "Running tests..."
    uv run pytest tests/

# Lint code with ruff and ty
lint:
    @echo "Running linting..."
    uv run ruff check src/ tests/
    uv run ty check

# Format code with ruff (fix issues)
format:
    @echo "Formatting code..."
    uv run ruff check --fix src/ tests/
    uv run ruff format src/ tests/
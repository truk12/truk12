"""Pytest configuration and fixtures."""

import os
from pathlib import Path

# Ensure test environment is set up
os.environ.setdefault("LOG_LEVEL", "DEBUG")

# Create test data directory
test_data_dir = Path(__file__).parent / "data" / "test"
test_data_dir.mkdir(parents=True, exist_ok=True)

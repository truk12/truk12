"""Tests for configuration management."""

from pathlib import Path

from astroempires.config import Settings


def test_settings_defaults():
    """Test that settings have appropriate defaults."""
    settings = Settings()

    assert settings.username == ""
    assert settings.password == ""
    assert settings.universe == 1
    assert settings.headless is True
    assert settings.browser_type == "chromium"
    assert settings.timeout == 30000
    assert settings.log_level == "INFO"


def test_settings_creates_directories():
    """Test that settings creates necessary directories."""
    settings = Settings()

    assert settings.cookies_dir.exists()
    assert settings.logs_dir.exists()

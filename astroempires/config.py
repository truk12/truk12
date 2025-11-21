"""Configuration management for AstroEmpires automation."""

from pathlib import Path
from typing import Optional

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application settings loaded from environment variables and .env file."""

    # Credentials
    username: str = ""
    password: str = ""

    # Game configuration
    universe: int = 1
    planet: Optional[int] = None

    # Browser configuration
    headless: bool = True
    browser_type: str = "chromium"  # chromium, firefox, webkit
    timeout: int = 30000  # milliseconds

    # Proxy configuration (optional)
    proxy_url: Optional[str] = None

    # Logging
    log_level: str = "INFO"

    # Paths
    cookies_dir: Path = Path("./data/cookies")
    logs_dir: Path = Path("./logs")

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"

    def __init__(self, **data):
        super().__init__(**data)
        # Create necessary directories
        self.cookies_dir.mkdir(parents=True, exist_ok=True)
        self.logs_dir.mkdir(parents=True, exist_ok=True)


def get_settings() -> Settings:
    """Get application settings."""
    return Settings()

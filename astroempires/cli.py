"""Command-line interface for AstroEmpires automation."""

import asyncio
import sys
from pathlib import Path

import click
from loguru import logger

from astroempires.config import get_settings
from astroempires.session import GameSession


def setup_logging(log_level: str) -> None:
    """Setup logging configuration.

    Args:
        log_level: Logging level (DEBUG, INFO, WARNING, ERROR)
    """
    # Remove default handler
    logger.remove()

    # Add file handler
    settings = get_settings()
    log_file = settings.logs_dir / "automation.log"

    logger.add(
        log_file,
        format="{time:YYYY-MM-DD HH:mm:ss} | {level: <8} | {name}:{function}:{line} - {message}",
        level=log_level,
    )

    # Add console handler
    logger.add(
        sys.stderr,
        format="{time:HH:mm:ss} | {level: <8} | {message}",
        level=log_level,
    )

    logger.info(f"Logging initialized at level {log_level}")


@click.group()
@click.pass_context
def cli(ctx):
    """AstroEmpires Automation Framework CLI."""
    pass


@cli.command()
@click.option(
    "--headless",
    type=bool,
    default=True,
    help="Run browser in headless mode",
)
@click.option(
    "--log-level",
    type=click.Choice(["DEBUG", "INFO", "WARNING", "ERROR"]),
    default="INFO",
    help="Logging level",
)
def login(headless: bool, log_level: str) -> None:
    """Perform login test (smoke test).

    Tests the authentication flow and verifies the framework is working.
    """
    setup_logging(log_level)

    try:
        settings = get_settings()
        settings.headless = headless

        logger.info("Starting login smoke test")
        logger.debug(f"Configuration: username={settings.username}, "
                    f"universe={settings.universe}, headless={settings.headless}")

        # Run async login test
        success = asyncio.run(_run_login_test(settings))

        if success:
            logger.info("✓ Smoke test passed - login successful")
            click.echo("\n✓ Login successful! Framework is working correctly.")
            sys.exit(0)
        else:
            logger.error("✗ Smoke test failed - login unsuccessful")
            click.echo("\n✗ Login failed! Check logs for details.")
            sys.exit(1)

    except Exception as e:
        logger.exception(f"Smoke test failed with exception: {e}")
        click.echo(f"\n✗ Error: {e}")
        sys.exit(1)


async def _run_login_test(settings) -> bool:
    """Run the actual login test.

    Args:
        settings: Application settings

    Returns:
        True if login successful, False otherwise
    """
    session = GameSession(settings)

    try:
        await session.start()
        success = await session.ensure_authenticated()

        if success:
            # Try to navigate to game
            nav_success = await session.navigate_to_universe()
            if nav_success:
                logger.info("Successfully navigated to game universe")
                return True
            else:
                logger.warning("Login successful but failed to navigate to universe")
                return True  # Login itself was successful

        return success

    finally:
        await session.close()


@cli.command()
def init() -> None:
    """Initialize project configuration."""
    env_template_path = Path(".env.example")
    env_path = Path(".env")

    if env_path.exists():
        logger.warning(".env file already exists")
        click.echo(".env file already exists. Skipping initialization.")
        return

    # Create example .env if it doesn't exist
    if not env_template_path.exists():
        _create_env_template(env_template_path)
        click.echo(f"✓ Created {env_template_path}")

    # Create .env from template
    with open(env_template_path, "r") as src:
        with open(env_path, "w") as dst:
            dst.write(src.read())

    click.echo(f"✓ Created {env_path} from template")
    click.echo(f"✓ Please edit {env_path} with your credentials")


def _create_env_template(path: Path) -> None:
    """Create .env.example template file.

    Args:
        path: Path to create template at
    """
    template = """# AstroEmpires Automation Configuration
# Copy this file to .env and fill in your credentials

# Game Credentials
USERNAME=
PASSWORD=

# Game Configuration
UNIVERSE=1
PLANET=1

# Browser Configuration
HEADLESS=true
BROWSER_TYPE=chromium
TIMEOUT=30000

# Optional Proxy (leave empty if not needed)
PROXY_URL=

# Logging
LOG_LEVEL=INFO
"""

    with open(path, "w") as f:
        f.write(template)


def main() -> None:
    """Entry point for CLI."""
    cli()


if __name__ == "__main__":
    main()

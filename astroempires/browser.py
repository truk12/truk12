"""Browser session management for AstroEmpires."""

import asyncio
from pathlib import Path
from typing import Optional

from playwright.async_api import (
    Browser,
    BrowserContext,
    Page,
    async_playwright,
)
from loguru import logger

from astroempires.config import Settings


class BrowserSession:
    """Manages browser instance and page for AstroEmpires automation."""

    ASTROEMPIRES_URL = "https://www.astroempires.com"

    def __init__(self, settings: Settings):
        """Initialize browser session.

        Args:
            settings: Application settings
        """
        self.settings = settings
        self.browser: Optional[Browser] = None
        self.context: Optional[BrowserContext] = None
        self.page: Optional[Page] = None
        self._playwright = None

    async def start(self) -> Page:
        """Start browser and return page.

        Returns:
            Playwright Page instance
        """
        logger.info(f"Starting {self.settings.browser_type} browser")
        self._playwright = await async_playwright().start()

        # Get browser based on configuration
        if self.settings.browser_type == "firefox":
            browser_launcher = self._playwright.firefox
        elif self.settings.browser_type == "webkit":
            browser_launcher = self._playwright.webkit
        else:  # chromium
            browser_launcher = self._playwright.chromium

        # Launch browser with optional proxy
        launch_kwargs = {
            "headless": self.settings.headless,
        }
        if self.settings.proxy_url:
            launch_kwargs["proxy"] = {"server": self.settings.proxy_url}

        self.browser = await browser_launcher.launch(**launch_kwargs)
        logger.debug(f"Browser launched: {self.settings.browser_type}")

        # Create context with cookie persistence
        cookies_path = self.settings.cookies_dir / "cookies.json"
        context_kwargs = {}

        # Load existing cookies if available
        if cookies_path.exists():
            logger.debug(f"Loading cookies from {cookies_path}")
            with open(cookies_path, "r") as f:
                import json
                cookies = json.load(f)
                context_kwargs["cookies"] = cookies

        self.context = await self.browser.new_context(**context_kwargs)

        # Create page
        self.page = await self.context.new_page()
        self.page.set_default_timeout(self.settings.timeout)
        self.page.set_default_navigation_timeout(self.settings.timeout)

        logger.info("Browser session started successfully")
        return self.page

    async def close(self) -> None:
        """Close browser session gracefully."""
        if self.page:
            await self.page.close()
            logger.debug("Page closed")

        if self.context:
            # Save cookies before closing
            await self._save_cookies()
            await self.context.close()
            logger.debug("Context closed")

        if self.browser:
            await self.browser.close()
            logger.debug("Browser closed")

        if self._playwright:
            await self._playwright.stop()
            logger.debug("Playwright stopped")

        logger.info("Browser session closed")

    async def _save_cookies(self) -> None:
        """Save cookies to file for persistence."""
        if not self.context:
            return

        try:
            cookies = await self.context.cookies()
            cookies_path = self.settings.cookies_dir / "cookies.json"
            import json
            with open(cookies_path, "w") as f:
                json.dump(cookies, f, indent=2)
            logger.debug(f"Cookies saved to {cookies_path}")
        except Exception as e:
            logger.warning(f"Failed to save cookies: {e}")

    async def navigate(self, url: str) -> None:
        """Navigate to URL with error handling.

        Args:
            url: Target URL to navigate to
        """
        if not self.page:
            raise RuntimeError("Browser not started")

        logger.debug(f"Navigating to {url}")
        try:
            await self.page.goto(url, wait_until="networkidle")
            logger.debug(f"Successfully navigated to {url}")
        except Exception as e:
            logger.error(f"Failed to navigate to {url}: {e}")
            raise

    async def navigate_to_game(self) -> None:
        """Navigate to AstroEmpires game."""
        await self.navigate(self.ASTROEMPIRES_URL)

    async def wait_for_navigation(self) -> None:
        """Wait for page navigation to complete."""
        if not self.page:
            raise RuntimeError("Browser not started")

        try:
            await self.page.wait_for_load_state("networkidle")
            logger.debug("Navigation completed")
        except Exception as e:
            logger.warning(f"Wait for navigation encountered: {e}")

"""Session management with login flow for AstroEmpires."""

from typing import Optional

from playwright.async_api import Page
from loguru import logger

from astroempires.browser import BrowserSession
from astroempires.config import Settings


class GameSession:
    """Manages authenticated session with AstroEmpires."""

    LOGIN_URL = "https://www.astroempires.com/login"

    def __init__(self, settings: Settings):
        """Initialize game session.

        Args:
            settings: Application settings
        """
        self.settings = settings
        self.browser_session = BrowserSession(settings)
        self.page: Optional[Page] = None

    async def start(self) -> Page:
        """Start session and perform login if needed.

        Returns:
            Authenticated page instance
        """
        self.page = await self.browser_session.start()
        logger.info("Game session started")
        return self.page

    async def close(self) -> None:
        """Close session gracefully."""
        await self.browser_session.close()
        logger.info("Game session closed")

    async def ensure_authenticated(self) -> bool:
        """Ensure user is authenticated, perform login if necessary.

        Returns:
            True if authenticated, False otherwise
        """
        if not self.page:
            raise RuntimeError("Session not started")

        if await self._is_authenticated():
            logger.info("Already authenticated")
            return True

        logger.info("Not authenticated, performing login")
        return await self._perform_login()

    async def _is_authenticated(self) -> bool:
        """Check if current session is authenticated.

        Returns:
            True if authenticated, False otherwise
        """
        if not self.page:
            return False

        try:
            await self.browser_session.navigate_to_game()
            # Check if we're redirected to login or already in game
            current_url = self.page.url
            if "login" in current_url.lower():
                return False
            # If we can see game content, we're authenticated
            return True
        except Exception as e:
            logger.warning(f"Error checking authentication: {e}")
            return False

    async def _perform_login(self) -> bool:
        """Perform login flow.

        Returns:
            True if login successful, False otherwise
        """
        if not self.page:
            raise RuntimeError("Page not available")

        if not self.settings.username or not self.settings.password:
            logger.error("Username or password not configured")
            return False

        try:
            logger.info(f"Logging in as {self.settings.username}")
            await self.browser_session.navigate(self.LOGIN_URL)

            # Wait for login form
            await self.page.wait_for_selector('input[name="username"]', timeout=5000)

            # Fill login credentials
            await self.page.fill('input[name="username"]', self.settings.username)
            await self.page.fill('input[name="password"]', self.settings.password)

            # Submit login form
            await self.page.click('button[type="submit"]')

            # Wait for navigation after login
            await self.page.wait_for_load_state("networkidle")

            # Verify login success by checking if we're still on login page
            current_url = self.page.url
            if "login" in current_url.lower():
                logger.error("Login failed - still on login page")
                return False

            logger.info("Login successful")
            return True

        except Exception as e:
            logger.error(f"Login failed: {e}")
            return False

    async def navigate_to_universe(self) -> bool:
        """Navigate to configured universe and planet.

        Returns:
            True if navigation successful, False otherwise
        """
        if not self.page:
            raise RuntimeError("Session not started")

        try:
            if not await self.ensure_authenticated():
                logger.error("Cannot navigate - not authenticated")
                return False

            # Navigate to game and let it load
            await self.browser_session.navigate_to_game()
            await self.page.wait_for_load_state("networkidle")

            logger.info(
                f"Successfully navigated to universe {self.settings.universe}, "
                f"planet {self.settings.planet}"
            )
            return True

        except Exception as e:
            logger.error(f"Failed to navigate to universe: {e}")
            return False

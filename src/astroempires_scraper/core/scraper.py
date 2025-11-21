"""
Core scraping functionality for AstroEmpires resources and buildings.
"""

import time
from datetime import datetime
from typing import Optional, Dict, Any
import requests
from bs4 import BeautifulSoup
import logging

from ..models import ResourceData, BuildingInfo, BuildingState, GameState
from ..utils import (
    AstroEmpiresSelectors,
    SelectorUtils,
    RetryManager,
    SCRAPING_RETRY_CONFIG,
    NETWORK_RETRY_CONFIG
)


class ScrapingError(Exception):
    """Base exception for scraping errors."""
    pass


class PageLoadError(ScrapingError):
    """Exception raised when page fails to load properly."""
    pass


class ParseError(ScrapingError):
    """Exception raised when parsing fails."""
    pass


class ResourceScraper:
    """Main scraper class for AstroEmpires resources and buildings."""
    
    def __init__(
        self,
        base_url: str = "https://astroempires.com",
        session: Optional[requests.Session] = None,
        timeout: int = 30,
        user_agent: str = "AE-Resource-Scraper/1.0"
    ):
        self.base_url = base_url.rstrip('/')
        self.timeout = timeout
        self.logger = logging.getLogger(self.__class__.__name__)
        
        # Initialize session
        self.session = session or requests.Session()
        self.session.headers.update({
            'User-Agent': user_agent,
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.5',
            'Accept-Encoding': 'gzip, deflate',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1',
        })
        
        # Initialize retry managers
        self.network_retry_manager = RetryManager(NETWORK_RETRY_CONFIG)
        self.scraping_retry_manager = RetryManager(SCRAPING_RETRY_CONFIG)
        
        # Selectors
        self.selectors = AstroEmpiresSelectors()
    
    def _fetch_page(self, url: str, params: Optional[Dict[str, Any]] = None) -> BeautifulSoup:
        """Fetch and parse a web page with retry logic."""
        
        def _fetch():
            response = self.session.get(
                url,
                params=params,
                timeout=self.timeout
            )
            response.raise_for_status()
            
            # Check if page loaded successfully
            soup = BeautifulSoup(response.content, 'lxml')
            self._validate_page_load(soup)
            
            return soup
        
        try:
            return self.network_retry_manager.execute_with_retry(_fetch)
        except Exception as e:
            raise PageLoadError(f"Failed to fetch page {url}: {e}")
    
    def _validate_page_load(self, soup: BeautifulSoup) -> None:
        """Validate that the page loaded correctly."""
        
        # Check for error messages
        error_selectors = self.selectors.get_page_state_selectors()
        error_selector = error_selectors["error_message"]
        
        error_elements = soup.select(error_selector.css_selector)
        if error_elements:
            error_text = error_elements[0].get_text(strip=True)
            if error_text:
                raise PageLoadError(f"Page shows error: {error_text}")
        
        # Check if page is still loading
        loading_selector = error_selectors["loading_indicator"]
        loading_elements = soup.select(loading_selector.css_selector)
        if loading_elements:
            # Wait a moment and check again
            time.sleep(1)
            # In a real implementation, you might need to handle JavaScript loading
            self.logger.warning("Page may still be loading")
    
    def _extract_resource_value(self, soup: BeautifulSoup, resource_name: str) -> float:
        """Extract a specific resource value from the page."""
        
        resource_selectors = self.selectors.get_resource_selectors()
        selector = resource_selectors[resource_name]
        
        # Try primary selector
        elements = soup.select(selector.css_selector)
        if not elements and selector.fallback_selector:
            # Try fallback selector
            elements = soup.select(selector.fallback_selector)
        
        if not elements:
            raise ParseError(f"Could not find element for resource: {resource_name}")
        
        element = elements[0]
        
        # Extract text or attribute
        if selector.attribute == "text":
            text = element.get_text(strip=True)
        elif selector.attribute:
            text = element.get(selector.attribute, "")
        else:
            text = element.get_text(strip=True)
        
        # Extract numeric value using regex if specified
        if selector.regex_pattern:
            return SelectorUtils.extract_numeric_value(text, selector.regex_pattern)
        else:
            return SelectorUtils.extract_numeric_value(text)
    
    def get_resources(self, page_url: Optional[str] = None) -> ResourceData:
        """Scrape current resource data from AstroEmpires."""
        
        if page_url is None:
            page_url = f"{self.base_url}/account.aspx"  # Default account page
        
        def _scrape_resources():
            soup = self._fetch_page(page_url)
            
            # Extract all resources
            resources = {}
            for resource_name in ["energy", "metal", "crystal", "credits"]:
                try:
                    value = self._extract_resource_value(soup, resource_name)
                    resources[resource_name] = value
                except ParseError as e:
                    self.logger.warning(f"Failed to extract {resource_name}: {e}")
                    resources[resource_name] = 0.0
            
            return ResourceData(**resources)
        
        try:
            return self.scraping_retry_manager.execute_with_retry(_scrape_resources)
        except Exception as e:
            raise ScrapingError(f"Failed to scrape resources: {e}")
    
    def _extract_building_info(self, building_element) -> BuildingInfo:
        """Extract information from a single building element."""
        
        building_selectors = self.selectors.get_building_selectors()
        
        # Extract building name
        name_selector = building_selectors["building_name"]
        name_elements = building_element.select(name_selector.css_selector)
        if not name_elements and name_selector.fallback_selector:
            name_elements = building_element.select(name_selector.fallback_selector)
        
        if not name_elements:
            raise ParseError("Could not find building name")
        
        name = name_elements[0].get_text(strip=True)
        
        # Extract building level
        level_selector = building_selectors["building_level"]
        level_elements = building_element.select(level_selector.css_selector)
        if not level_elements and level_selector.fallback_selector:
            level_elements = building_element.select(level_selector.fallback_selector)
        
        level = 0
        if level_elements:
            level_text = level_elements[0].get_text(strip=True)
            level = SelectorUtils.extract_level(level_text)
        
        # Extract building status
        status_selector = building_selectors["building_status"]
        status_elements = building_element.select(status_selector.css_selector)
        if not status_elements and status_selector.fallback_selector:
            status_elements = building_element.select(status_selector.fallback_selector)
        
        status_text = ""
        is_upgrading = False
        upgrade_completion = None
        
        if status_elements:
            status_text = status_elements[0].get_text(strip=True)
            is_upgrading = SelectorUtils.is_upgrading(status_text)
            
            # If upgrading, try to extract completion time
            if is_upgrading:
                timer_selector = building_selectors["upgrade_timer"]
                timer_elements = building_element.select(timer_selector.css_selector)
                if not timer_elements and timer_selector.fallback_selector:
                    timer_elements = building_element.select(timer_selector.fallback_selector)
                
                if timer_elements:
                    timer_text = timer_elements[0].get_text(strip=True)
                    timer_value = SelectorUtils.parse_timer(timer_text)
                    # In a real implementation, you'd parse this into a datetime
                    # For now, we'll store the raw timer text
                    upgrade_completion = datetime.now()  # Placeholder
        
        return BuildingInfo(
            name=name,
            level=level,
            is_upgrading=is_upgrading,
            upgrade_completion=upgrade_completion
        )
    
    def get_buildings(self, page_url: Optional[str] = None) -> BuildingState:
        """Scrape current building state from AstroEmpires."""
        
        if page_url is None:
            page_url = f"{self.base_url}/base.aspx"  # Default base page
        
        def _scrape_buildings():
            soup = self._fetch_page(page_url)
            
            building_selectors = self.selectors.get_building_selectors()
            
            # Find building container
            container_selector = building_selectors["building_list"]
            container_elements = soup.select(container_selector.css_selector)
            if not container_elements and container_selector.fallback_selector:
                container_elements = soup.select(container_selector.fallback_selector)
            
            if not container_elements:
                raise ParseError("Could not find building container")
            
            container = container_elements[0]
            
            # Find all building items
            item_selector = building_selectors["building_item"]
            building_elements = container.select(item_selector.css_selector)
            if not building_elements and item_selector.fallback_selector:
                building_elements = container.select(item_selector.fallback_selector)
            
            if not building_elements:
                raise ParseError("Could not find any building elements")
            
            # Extract building information
            buildings = {}
            for element in building_elements:
                try:
                    building_info = self._extract_building_info(element)
                    buildings[building_info.name] = building_info
                except ParseError as e:
                    self.logger.warning(f"Failed to parse building element: {e}")
                    continue
            
            return BuildingState(buildings=buildings)
        
        try:
            return self.scraping_retry_manager.execute_with_retry(_scrape_buildings)
        except Exception as e:
            raise ScrapingError(f"Failed to scrape buildings: {e}")
    
    def get_game_state(self, account_url: Optional[str] = None, base_url: Optional[str] = None) -> GameState:
        """Get complete game state including resources and buildings."""
        
        # Scrape resources and buildings concurrently if possible
        resources = self.get_resources(account_url)
        buildings = self.get_buildings(base_url)
        
        return GameState(
            resources=resources,
            buildings=buildings
        )
    
    def close(self) -> None:
        """Close the scraper session."""
        if self.session:
            self.session.close()
    
    def __enter__(self):
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        self.close()

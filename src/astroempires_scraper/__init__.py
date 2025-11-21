"""
AstroEmpires Resource Scraper

A Python library for scraping live resource data and building states from AstroEmpires
with retry logic, timestamping, and monitoring capabilities.
"""

from .core import ResourceScraper, ScrapingError, PageLoadError, ParseError
from .models import ResourceData, BuildingInfo, BuildingState, GameState
from .services import MonitoringService
from .utils import (
    AstroEmpiresSelectors,
    SelectorUtils,
    RetryManager,
    RetryConfig,
    NETWORK_RETRY_CONFIG,
    PARSING_RETRY_CONFIG,
    SCRAPING_RETRY_CONFIG
)

__version__ = "0.1.0"
__author__ = "Developer"
__email__ = "dev@example.com"

__all__ = [
    # Core functionality
    "ResourceScraper",
    "ScrapingError",
    "PageLoadError", 
    "ParseError",
    
    # Data models
    "ResourceData",
    "BuildingInfo",
    "BuildingState",
    "GameState",
    
    # Services
    "MonitoringService",
    
    # Utilities
    "AstroEmpiresSelectors",
    "SelectorUtils",
    "RetryManager",
    "RetryConfig",
    "NETWORK_RETRY_CONFIG",
    "PARSING_RETRY_CONFIG",
    "SCRAPING_RETRY_CONFIG"
]

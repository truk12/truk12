"""
Tests for core scraper functionality with mocks.
"""

import pytest
from unittest.mock import Mock, patch, MagicMock
from datetime import datetime
import requests
from bs4 import BeautifulSoup

from astroempires_scraper.core import ResourceScraper, ScrapingError, PageLoadError, ParseError
from astroempires_scraper.models import ResourceData, BuildingInfo, BuildingState


class TestResourceScraper:
    """Test ResourceScraper class."""
    
    def setup_method(self):
        """Set up test fixtures."""
        self.scraper = ResourceScraper(base_url="https://test.astroempires.com")
    
    def test_scraper_initialization(self):
        """Test scraper initialization."""
        assert self.scraper.base_url == "https://test.astroempires.com"
        assert self.scraper.timeout == 30
        assert isinstance(self.scraper.session, requests.Session)
        assert self.scraper.session.headers['User-Agent'] == "AE-Resource-Scraper/1.0"
    
    def test_scraper_with_custom_session(self):
        """Test scraper with custom session."""
        custom_session = requests.Session()
        scraper = ResourceScraper(session=custom_session)
        
        assert scraper.session is custom_session
    
    @patch('requests.Session.get')
    def test_fetch_page_success(self, mock_get):
        """Test successful page fetching."""
        # Mock successful response
        mock_response = Mock()
        mock_response.raise_for_status.return_value = None
        mock_response.content = b'<html><body class="loaded">Test page</body></html>'
        mock_get.return_value = mock_response
        
        soup = self.scraper._fetch_page("https://test.com")
        
        assert isinstance(soup, BeautifulSoup)
        mock_get.assert_called_once_with(
            "https://test.com",
            params=None,
            timeout=30
        )
    
    @patch('requests.Session.get')
    def test_fetch_page_with_error(self, mock_get):
        """Test page fetching with error message."""
        # Mock response with error message
        mock_response = Mock()
        mock_response.raise_for_status.return_value = None
        mock_response.content = b'<html><body><div class="error-message">Login required</div></body></html>'
        mock_get.return_value = mock_response
        
        with pytest.raises(PageLoadError, match="Login required"):
            self.scraper._fetch_page("https://test.com")
    
    @patch('requests.Session.get')
    def test_extract_resource_value(self, mock_get):
        """Test extracting resource values."""
        # Mock HTML with resource data
        html = """
        <html>
            <body>
                <div class="resource-energy">1,000</div>
                <div class="resource-metal">2,500.5</div>
            </body>
        </html>
        """
        mock_response = Mock()
        mock_response.raise_for_status.return_value = None
        mock_response.content = html.encode()
        mock_get.return_value = mock_response
        
        soup = self.scraper._fetch_page("https://test.com")
        
        # Test energy extraction
        energy = self.scraper._extract_resource_value(soup, "energy")
        assert energy == 1000.0
        
        # Test metal extraction
        metal = self.scraper._extract_resource_value(soup, "metal")
        assert metal == 2500.5
    
    @patch('requests.Session.get')
    def test_extract_resource_value_fallback(self, mock_get):
        """Test resource extraction with fallback selector."""
        # Mock HTML with fallback selector
        html = """
        <html>
            <body>
                <div class="energy-count">1,000</div>
            </body>
        </html>
        """
        mock_response = Mock()
        mock_response.raise_for_status.return_value = None
        mock_response.content = html.encode()
        mock_get.return_value = mock_response
        
        soup = self.scraper._fetch_page("https://test.com")
        
        # Should use fallback selector
        energy = self.scraper._extract_resource_value(soup, "energy")
        assert energy == 1000.0
    
    @patch('requests.Session.get')
    def test_extract_resource_value_not_found(self, mock_get):
        """Test resource extraction when element not found."""
        html = "<html><body>No resources here</body></html>"
        mock_response = Mock()
        mock_response.raise_for_status.return_value = None
        mock_response.content = html.encode()
        mock_get.return_value = mock_response
        
        soup = self.scraper._fetch_page("https://test.com")
        
        with pytest.raises(ParseError, match="Could not find element for resource: energy"):
            self.scraper._extract_resource_value(soup, "energy")
    
    @patch('requests.Session.get')
    @patch.object(ResourceScraper, '_extract_resource_value')
    def test_get_resources_success(self, mock_extract, mock_get):
        """Test successful resource scraping."""
        # Mock page fetch
        mock_response = Mock()
        mock_response.raise_for_status.return_value = None
        mock_response.content = b'<html><body class="loaded">Test</body></html>'
        mock_get.return_value = mock_response
        
        # Mock resource extraction
        mock_extract.side_effect = [1000.0, 2000.0, 500.0, 10000.0]  # energy, metal, crystal, credits
        
        resources = self.scraper.get_resources()
        
        assert isinstance(resources, ResourceData)
        assert resources.energy == 1000.0
        assert resources.metal == 2000.0
        assert resources.crystal == 500.0
        assert resources.credits == 10000.0
        assert isinstance(resources.timestamp, datetime)
        
        # Verify all resources were extracted
        assert mock_extract.call_count == 4
    
    @patch('requests.Session.get')
    def test_extract_building_info(self, mock_get):
        """Test extracting building information."""
        # Mock HTML with building data
        html = """
        <html>
            <body>
                <div class="building-item">
                    <div class="building-name">Solar Plant</div>
                    <div class="building-level">Level 5</div>
                    <div class="building-status">Complete</div>
                </div>
            </body>
        </html>
        """
        mock_response = Mock()
        mock_response.raise_for_status.return_value = None
        mock_response.content = html.encode()
        mock_get.return_value = mock_response
        
        soup = self.scraper._fetch_page("https://test.com")
        building_element = soup.select_one(".building-item")
        
        building_info = self.scraper._extract_building_info(building_element)
        
        assert building_info.name == "Solar Plant"
        assert building_info.level == 5
        assert building_info.is_upgrading is False
        assert building_info.upgrade_completion is None
    
    @patch('requests.Session.get')
    def test_extract_building_info_upgrading(self, mock_get):
        """Test extracting upgrading building information."""
        # Mock HTML with upgrading building
        html = """
        <html>
            <body>
                <div class="building-item">
                    <div class="building-name">Metal Mine</div>
                    <div class="building-level">Level 3</div>
                    <div class="building-status">Upgrading to level 4</div>
                    <div class="upgrade-timer">02:30:00</div>
                </div>
            </body>
        </html>
        """
        mock_response = Mock()
        mock_response.raise_for_status.return_value = None
        mock_response.content = html.encode()
        mock_get.return_value = mock_response
        
        soup = self.scraper._fetch_page("https://test.com")
        building_element = soup.select_one(".building-item")
        
        building_info = self.scraper._extract_building_info(building_element)
        
        assert building_info.name == "Metal Mine"
        assert building_info.level == 3
        assert building_info.is_upgrading is True
        assert building_info.upgrade_completion is not None
    
    @patch('requests.Session.get')
    @patch.object(ResourceScraper, '_extract_building_info')
    def test_get_buildings_success(self, mock_extract, mock_get):
        """Test successful building scraping."""
        # Mock page fetch
        html = """
        <html>
            <body>
                <div class="building-list">
                    <div class="building-item">Building 1</div>
                    <div class="building-item">Building 2</div>
                </div>
            </body>
        </html>
        """
        mock_response = Mock()
        mock_response.raise_for_status.return_value = None
        mock_response.content = html.encode()
        mock_get.return_value = mock_response
        
        # Mock building extraction
        building1 = BuildingInfo(name="Solar Plant", level=5)
        building2 = BuildingInfo(name="Metal Mine", level=3, is_upgrading=True)
        mock_extract.side_effect = [building1, building2]
        
        buildings = self.scraper.get_buildings()
        
        assert isinstance(buildings, BuildingState)
        assert len(buildings.buildings) == 2
        assert "Solar Plant" in buildings.buildings
        assert "Metal Mine" in buildings.buildings
        assert buildings.get_building("Solar Plant").level == 5
        assert buildings.get_building("Metal Mine").is_upgrading is True
    
    @patch('requests.Session.get')
    def test_get_buildings_no_container(self, mock_get):
        """Test building scraping when container not found."""
        html = "<html><body>No buildings here</body></html>"
        mock_response = Mock()
        mock_response.raise_for_status.return_value = None
        mock_response.content = html.encode()
        mock_get.return_value = mock_response
        
        with pytest.raises(ScrapingError, match="Failed to scrape buildings"):
            self.scraper.get_buildings()
    
    @patch.object(ResourceScraper, 'get_resources')
    @patch.object(ResourceScraper, 'get_buildings')
    def test_get_game_state(self, mock_buildings, mock_resources):
        """Test getting complete game state."""
        # Mock resource and building data
        resources = ResourceData(energy=1000, metal=2000, crystal=500, credits=10000)
        buildings = BuildingState(buildings={
            "Solar Plant": BuildingInfo(name="Solar Plant", level=5)
        })
        
        mock_resources.return_value = resources
        mock_buildings.return_value = buildings
        
        game_state = self.scraper.get_game_state()
        
        assert game_state.resources == resources
        assert game_state.buildings == buildings
        assert isinstance(game_state.timestamp, datetime)
        
        mock_resources.assert_called_once_with(None)
        mock_buildings.assert_called_once_with(None)
    
    def test_context_manager(self):
        """Test scraper as context manager."""
        with patch.object(self.scraper, 'close') as mock_close:
            with self.scraper:
                pass
            
            mock_close.assert_called_once()
    
    def test_close_session(self):
        """Test closing scraper session."""
        with patch.object(self.scraper.session, 'close') as mock_close:
            self.scraper.close()
            mock_close.assert_called_once()


class TestScraperErrors:
    """Test scraper error handling."""
    
    def setup_method(self):
        """Set up test fixtures."""
        self.scraper = ResourceScraper()
    
    @patch('requests.Session.get')
    def test_network_error_handling(self, mock_get):
        """Test handling of network errors."""
        mock_get.side_effect = ConnectionError("Network error")
        
        with pytest.raises(PageLoadError, match="Failed to fetch page"):
            self.scraper._fetch_page("https://test.com")
    
    @patch('requests.Session.get')
    def test_http_error_handling(self, mock_get):
        """Test handling of HTTP errors."""
        mock_response = Mock()
        mock_response.raise_for_status.side_effect = requests.HTTPError("404 Not Found")
        mock_get.return_value = mock_response
        
        with pytest.raises(PageLoadError, match="Failed to fetch page"):
            self.scraper._fetch_page("https://test.com")
    
    @patch.object(ResourceScraper, '_fetch_page')
    def test_scraping_error_propagation(self, mock_fetch):
        """Test that scraping errors are properly wrapped."""
        mock_fetch.side_effect = ParseError("Parsing failed")
        
        with pytest.raises(ScrapingError, match="Failed to scrape resources"):
            self.scraper.get_resources()

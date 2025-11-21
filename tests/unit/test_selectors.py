"""
Tests for selector utilities.
"""

import pytest
from bs4 import BeautifulSoup

from astroempires_scraper.utils.selectors import (
    DOMSelector,
    AstroEmpiresSelectors,
    SelectorUtils
)


class TestDOMSelector:
    """Test DOMSelector class."""
    
    def test_dom_selector_creation(self):
        """Test creating DOM selector."""
        selector = DOMSelector(
            css_selector=".resource-energy",
            attribute="text",
            regex_pattern=r"[\d,]+",
            fallback_selector=".energy"
        )
        
        assert selector.css_selector == ".resource-energy"
        assert selector.attribute == "text"
        assert selector.regex_pattern == r"[\d,]+"
        assert selector.fallback_selector == ".energy"
    
    def test_dom_selector_minimal(self):
        """Test creating minimal DOM selector."""
        selector = DOMSelector(css_selector=".test")
        
        assert selector.css_selector == ".test"
        assert selector.attribute is None
        assert selector.regex_pattern is None
        assert selector.fallback_selector is None


class TestAstroEmpiresSelectors:
    """Test AstroEmpiresSelectors class."""
    
    def test_resource_selectors(self):
        """Test resource selectors are properly configured."""
        selectors = AstroEmpiresSelectors.get_resource_selectors()
        
        assert "energy" in selectors
        assert "metal" in selectors
        assert "crystal" in selectors
        assert "credits" in selectors
        
        # Check each selector has required fields
        for name, selector in selectors.items():
            assert isinstance(selector, DOMSelector)
            assert selector.css_selector
            assert selector.attribute == "text"
            assert selector.regex_pattern
            assert selector.fallback_selector
    
    def test_building_selectors(self):
        """Test building selectors are properly configured."""
        selectors = AstroEmpiresSelectors.get_building_selectors()
        
        required_selectors = [
            "building_list", "building_item", "building_name",
            "building_level", "building_status", "upgrade_timer"
        ]
        
        for selector_name in required_selectors:
            assert selector_name in selectors
            assert isinstance(selectors[selector_name], DOMSelector)
    
    def test_page_state_selectors(self):
        """Test page state selectors are properly configured."""
        selectors = AstroEmpiresSelectors.get_page_state_selectors()
        
        required_selectors = ["page_loaded", "error_message", "loading_indicator"]
        
        for selector_name in required_selectors:
            assert selector_name in selectors
            assert isinstance(selectors[selector_name], DOMSelector)


class TestSelectorUtils:
    """Test SelectorUtils class."""
    
    def test_extract_numeric_value(self):
        """Test extracting numeric values from text."""
        # Test basic numbers
        assert SelectorUtils.extract_numeric_value("123") == 123.0
        assert SelectorUtils.extract_numeric_value("45.67") == 45.67
        
        # Test numbers with commas
        assert SelectorUtils.extract_numeric_value("1,234") == 1234.0
        assert SelectorUtils.extract_numeric_value("1,234.56") == 1234.56
        
        # Test text with numbers
        assert SelectorUtils.extract_numeric_value("Energy: 1,000") == 1000.0
        assert SelectorUtils.extract_numeric_value("Metal: 2,500.5 units") == 2500.5
        
        # Test empty/invalid text
        assert SelectorUtils.extract_numeric_value("") == 0.0
        assert SelectorUtils.extract_numeric_value("no numbers") == 0.0
        assert SelectorUtils.extract_numeric_value(None) == 0.0
    
    def test_extract_numeric_value_with_custom_pattern(self):
        """Test extracting numeric values with custom regex pattern."""
        text = "Energy: 1,000 Metal: 2,500 Crystal: 750"
        
        # Extract first number
        pattern = r"[\d,]+"
        result = SelectorUtils.extract_numeric_value(text, pattern)
        assert result == 1000.0
    
    def test_extract_level(self):
        """Test extracting building levels."""
        # Test various level formats
        assert SelectorUtils.extract_level("Level 10") == 10
        assert SelectorUtils.extract_level("Lvl 5") == 5
        assert SelectorUtils.extract_level("level 3") == 3
        assert SelectorUtils.extract_level("7") == 7
        assert SelectorUtils.extract_level("Metal Mine Level 12") == 12
        
        # Test invalid formats
        assert SelectorUtils.extract_level("") == 0
        assert SelectorUtils.extract_level("No level here") == 0
        assert SelectorUtils.extract_level("Level") == 0
    
    def test_parse_timer(self):
        """Test parsing timer values."""
        # Test valid timer formats
        assert SelectorUtils.parse_timer("Upgrade completes in 02:30:45") == "02:30:45"
        assert SelectorUtils.parse_timer("Time left: 01:15:30") == "01:15:30"
        assert SelectorUtils.parse_timer("00:45:00 remaining") == "00:45:00"
        
        # Test invalid formats
        assert SelectorUtils.parse_timer("") is None
        assert SelectorUtils.parse_timer("no timer here") is None
        assert SelectorUtils.parse_timer("2:30") is None  # Missing seconds
    
    def test_is_upgrading(self):
        """Test checking if building is upgrading."""
        # Test positive cases
        assert SelectorUtils.is_upgrading("Upgrading to level 5")
        assert SelectorUtils.is_upgrading("Upgrade in progress")
        assert SelectorUtils.is_upgrading("Under construction")
        assert SelectorUtils.is_upgrading("Building level 3")
        assert SelectorUtils.is_upgrading("CONSTRUCTING")  # Case insensitive
        
        # Test negative cases
        assert not SelectorUtils.is_upgrading("Level 5")
        assert not SelectorUtils.is_upgrading("Complete")
        assert not SelectorUtils.is_upgrading("Idle")
        assert not SelectorUtils.is_upgrading("")
        assert not SelectorUtils.is_upgrading(None)
    
    def test_with_beautiful_soup(self):
        """Test utilities with BeautifulSoup elements."""
        html = """
        <div class="resources">
            <div class="resource-energy">1,000</div>
            <div class="resource-metal">2,500.5</div>
            <div class="building-item">
                <div class="building-name">Solar Plant</div>
                <div class="building-level">Level 5</div>
                <div class="building-status">Upgrading to level 6</div>
                <div class="upgrade-timer">02:30:00</div>
            </div>
        </div>
        """
        
        soup = BeautifulSoup(html, 'lxml')
        
        # Test extracting from elements
        energy_elem = soup.select_one(".resource-energy")
        energy_value = SelectorUtils.extract_numeric_value(energy_elem.get_text())
        assert energy_value == 1000.0
        
        metal_elem = soup.select_one(".resource-metal")
        metal_value = SelectorUtils.extract_numeric_value(metal_elem.get_text())
        assert metal_value == 2500.5
        
        # Test building info extraction
        name_elem = soup.select_one(".building-name")
        level_elem = soup.select_one(".building-level")
        status_elem = soup.select_one(".building-status")
        timer_elem = soup.select_one(".upgrade-timer")
        
        name = name_elem.get_text(strip=True)
        level = SelectorUtils.extract_level(level_elem.get_text())
        is_upgrading = SelectorUtils.is_upgrading(status_elem.get_text())
        timer = SelectorUtils.parse_timer(timer_elem.get_text())
        
        assert name == "Solar Plant"
        assert level == 5
        assert is_upgrading is True
        assert timer == "02:30:00"

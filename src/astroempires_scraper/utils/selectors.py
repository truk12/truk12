"""
DOM selectors and parsing utilities for AstroEmpires pages.
"""

from typing import Dict, List, Optional
from dataclasses import dataclass


@dataclass
class DOMSelector:
    """Normalized DOM selector configuration."""
    
    css_selector: str
    attribute: Optional[str] = None  # e.g., 'text', 'href', 'value'
    regex_pattern: Optional[str] = None  # For extracting specific values
    fallback_selector: Optional[str] = None  # Backup selector if primary fails


class AstroEmpiresSelectors:
    """Normalized DOM selectors for AstroEmpires pages."""
    
    # Resource selectors
    RESOURCES = {
        "energy": DOMSelector(
            css_selector=".resource-energy, #energy, [data-resource='energy']",
            attribute="text",
            regex_pattern=r"[\d,]+\.?\d*",
            fallback_selector=".energy-count"
        ),
        "metal": DOMSelector(
            css_selector=".resource-metal, #metal, [data-resource='metal']",
            attribute="text",
            regex_pattern=r"[\d,]+\.?\d*",
            fallback_selector=".metal-count"
        ),
        "crystal": DOMSelector(
            css_selector=".resource-crystal, #crystal, [data-resource='crystal']",
            attribute="text",
            regex_pattern=r"[\d,]+\.?\d*",
            fallback_selector=".crystal-count"
        ),
        "credits": DOMSelector(
            css_selector=".resource-credits, #credits, [data-resource='credits']",
            attribute="text",
            regex_pattern=r"[\d,]+\.?\d*",
            fallback_selector=".credits-count"
        )
    }
    
    # Building selectors
    BUILDINGS = {
        "building_list": DOMSelector(
            css_selector=".building-list, #buildings, .structures",
            fallback_selector=".buildings-container"
        ),
        "building_item": DOMSelector(
            css_selector=".building-item, .structure, .building",
            fallback_selector="tr.building"
        ),
        "building_name": DOMSelector(
            css_selector=".building-name, .structure-name, .name",
            attribute="text",
            fallback_selector="td:first-child"
        ),
        "building_level": DOMSelector(
            css_selector=".building-level, .level, .lvl",
            attribute="text",
            regex_pattern=r"(\d+)",
            fallback_selector=".level-indicator"
        ),
        "building_status": DOMSelector(
            css_selector=".building-status, .status, .upgrade-status",
            attribute="text",
            fallback_selector=".status-indicator"
        ),
        "upgrade_timer": DOMSelector(
            css_selector=".upgrade-timer, .timer, .countdown",
            attribute="text",
            regex_pattern=r"(\d{1,2}:\d{2}:\d{2})",
            fallback_selector=".completion-time"
        )
    }
    
    # Page state selectors
    PAGE_STATE = {
        "page_loaded": DOMSelector(
            css_selector="body.loaded, .page-ready, [data-page-loaded='true']",
            fallback_selector="body"
        ),
        "error_message": DOMSelector(
            css_selector=".error-message, .alert-error, .notification.error",
            attribute="text",
            fallback_selector=".error"
        ),
        "loading_indicator": DOMSelector(
            css_selector=".loading, .spinner, .loading-indicator",
            fallback_selector="[data-loading='true']"
        )
    }
    
    @classmethod
    def get_resource_selectors(cls) -> Dict[str, DOMSelector]:
        """Get all resource selectors."""
        return cls.RESOURCES.copy()
    
    @classmethod
    def get_building_selectors(cls) -> Dict[str, DOMSelector]:
        """Get all building selectors."""
        return cls.BUILDINGS.copy()
    
    @classmethod
    def get_page_state_selectors(cls) -> Dict[str, DOMSelector]:
        """Get page state selectors."""
        return cls.PAGE_STATE.copy()


class SelectorUtils:
    """Utilities for working with DOM selectors."""
    
    @staticmethod
    def extract_numeric_value(text: str, pattern: Optional[str] = None) -> float:
        """Extract numeric value from text using regex pattern."""
        import re
        
        if not text:
            return 0.0
        
        # Default pattern for numbers
        if pattern is None:
            pattern = r"[\d,]+\.?\d*"
        
        match = re.search(pattern, text.replace(",", ""))
        if match:
            try:
                return float(match.group())
            except ValueError:
                return 0.0
        
        return 0.0
    
    @staticmethod
    def extract_level(text: str) -> int:
        """Extract building level from text."""
        import re
        
        if not text:
            return 0
        
        # Look for patterns like "Level 10", "Lvl 5", "10"
        patterns = [
            r"level\s*(\d+)",
            r"lvl\s*(\d+)",
            r"^(\d+)$",
            r"level\s*(\d+)",
        ]
        
        for pattern in patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                try:
                    return int(match.group(1))
                except ValueError:
                    continue
        
        return 0
    
    @staticmethod
    def parse_timer(text: str) -> Optional[str]:
        """Extract timer value from text."""
        import re
        
        if not text:
            return None
        
        # Look for HH:MM:SS format
        match = re.search(r"(\d{1,2}:\d{2}:\d{2})", text)
        if match:
            return match.group(1)
        
        return None
    
    @staticmethod
    def is_upgrading(status_text: str) -> bool:
        """Check if building is upgrading based on status text."""
        if not status_text:
            return False
        
        upgrading_keywords = [
            "upgrading", "upgrade", "under construction", 
            "in progress", "building", "constructing"
        ]
        
        status_lower = status_text.lower()
        return any(keyword in status_lower for keyword in upgrading_keywords)

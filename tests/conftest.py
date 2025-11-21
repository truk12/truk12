"""
Test configuration and fixtures.
"""

import pytest
from unittest.mock import Mock


@pytest.fixture
def mock_logger():
    """Mock logger fixture."""
    from unittest.mock import Mock
    return Mock()


@pytest.fixture
def sample_html_resources():
    """Sample HTML with resource data."""
    return """
    <html>
        <body class="loaded">
            <div class="resources">
                <div class="resource-energy">1,234.5</div>
                <div class="resource-metal">2,567.8</div>
                <div class="resource-crystal">890.1</div>
                <div class="resource-credits">15,000</div>
            </div>
        </body>
    </html>
    """


@pytest.fixture
def sample_html_buildings():
    """Sample HTML with building data."""
    return """
    <html>
        <body class="loaded">
            <div class="building-list">
                <div class="building-item">
                    <div class="building-name">Solar Plant</div>
                    <div class="building-level">Level 8</div>
                    <div class="building-status">Complete</div>
                </div>
                <div class="building-item">
                    <div class="building-name">Metal Mine</div>
                    <div class="building-level">Level 6</div>
                    <div class="building-status">Upgrading to level 7</div>
                    <div class="upgrade-timer">01:45:30</div>
                </div>
            </div>
        </body>
    </html>
    """


@pytest.fixture
def sample_html_error():
    """Sample HTML with error message."""
    return """
    <html>
        <body>
            <div class="error-message">Server maintenance in progress</div>
        </body>
    </html>
    """

"""
Integration tests for the complete scraping and monitoring workflow.
"""

import pytest
from unittest.mock import Mock, patch
from datetime import datetime, timedelta

from astroempires_scraper import ResourceScraper, MonitoringService
from astroempires_scraper.models import ResourceData, BuildingState, BuildingInfo, GameState


class TestIntegration:
    """Integration tests for the complete system."""
    
    def test_full_scraping_workflow(self):
        """Test complete scraping workflow with mocked HTML."""
        
        # Mock HTML response for resources
        resource_html = """
        <html>
            <body class="loaded">
                <div class="resources">
                    <div class="resource-energy">1,250.5</div>
                    <div class="resource-metal">2,750</div>
                    <div class="resource-crystal">825.25</div>
                    <div class="resource-credits">12,500</div>
                </div>
            </body>
        </html>
        """
        
        # Mock HTML response for buildings
        building_html = """
        <html>
            <body class="loaded">
                <div class="building-list">
                    <div class="building-item">
                        <div class="building-name">Solar Plant</div>
                        <div class="building-level">Level 6</div>
                        <div class="building-status">Complete</div>
                    </div>
                    <div class="building-item">
                        <div class="building-name">Metal Mine</div>
                        <div class="building-level">Level 4</div>
                        <div class="building-status">Upgrading to level 5</div>
                        <div class="upgrade-timer">02:30:00</div>
                    </div>
                    <div class="building-item">
                        <div class="building-name">Crystal Mine</div>
                        <div class="building-level">Level 3</div>
                        <div class="building-status">Complete</div>
                    </div>
                </div>
            </body>
        </html>
        """
        
        with patch('requests.Session.get') as mock_get:
            # Set up mock responses
            mock_response = Mock()
            mock_response.raise_for_status.return_value = None
            
            scraper = ResourceScraper()
            
            # Test resource scraping
            mock_response.content = resource_html.encode()
            mock_get.return_value = mock_response
            
            resources = scraper.get_resources()
            
            assert isinstance(resources, ResourceData)
            assert resources.energy == 1250.5
            assert resources.metal == 2750.0
            assert resources.crystal == 825.25
            assert resources.credits == 12500.0
            
            # Test building scraping
            mock_response.content = building_html.encode()
            buildings = scraper.get_buildings()
            
            assert isinstance(buildings, BuildingState)
            assert len(buildings.buildings) == 3
            
            # Check specific buildings
            solar_plant = buildings.get_building("Solar Plant")
            assert solar_plant.level == 6
            assert solar_plant.is_upgrading is False
            
            metal_mine = buildings.get_building("Metal Mine")
            assert metal_mine.level == 4
            assert metal_mine.is_upgrading is True
            
            crystal_mine = buildings.get_building("Crystal Mine")
            assert crystal_mine.level == 3
            assert crystal_mine.is_upgrading is False
    
    def test_monitoring_service_integration(self):
        """Test monitoring service integration with scraper."""
        
        # Create mock scraper
        mock_scraper = Mock()
        
        # Mock game state
        initial_state = GameState(
            resources=ResourceData(energy=1000, metal=2000, crystal=500, credits=10000),
            buildings=BuildingState(buildings={
                "Solar Plant": BuildingInfo(name="Solar Plant", level=5)
            })
        )
        
        updated_state = GameState(
            resources=ResourceData(energy=1100, metal=2100, crystal=550, credits=10500),
            buildings=BuildingState(buildings={
                "Solar Plant": BuildingInfo(name="Solar Plant", level=5),
                "Metal Mine": BuildingInfo(name="Metal Mine", level=3, is_upgrading=True)
            })
        )
        
        mock_scraper.get_game_state.side_effect = [initial_state, updated_state]
        
        # Create monitoring service
        monitor = MonitoringService(mock_scraper)
        
        # Test subscription
        resource_updates = []
        building_updates = []
        state_updates = []
        
        def on_resource_update(resources):
            resource_updates.append(resources)
        
        def on_building_update(buildings):
            building_updates.append(buildings)
        
        def on_state_update(state):
            state_updates.append(state)
        
        resource_sub = monitor.subscribe(on_resource_update, 'resource_updates')
        building_sub = monitor.subscribe(on_building_update, 'building_updates')
        state_sub = monitor.subscribe(on_state_update, 'state_updates')
        
        # Initial update
        result = monitor.update_state()
        
        assert result is True
        assert monitor.get_current_state() == initial_state
        assert len(resource_updates) == 1
        assert len(building_updates) == 1
        assert len(state_updates) == 1
        
        # Second update with changes
        result = monitor.update_state()
        
        assert result is True
        assert monitor.get_current_state() == updated_state
        assert len(resource_updates) == 2  # Resources changed
        assert len(building_updates) == 2  # Buildings changed
        assert len(state_updates) == 2  # Overall state changed
        
        # Test trend analysis
        energy_trend = monitor.get_resource_trend('energy', hours=1)
        assert energy_trend['trend'] == 'increasing'
        assert energy_trend['change'] == 100
        
        # Test upgrading buildings
        upgrading = monitor.get_upgrading_buildings()
        assert len(upgrading) == 1
        assert upgrading[0]['name'] == 'Metal Mine'
        
        # Test unsubscribe
        assert monitor.unsubscribe(resource_sub) is True
        assert monitor.unsubscribe(building_sub) is True
        assert monitor.unsubscribe(state_sub) is True
    
    def test_error_handling_integration(self):
        """Test error handling across the integration."""
        
        with patch('requests.Session.get') as mock_get:
            mock_response = Mock()
            mock_response.raise_for_status.return_value = None
            mock_response.content = b'<html><body><div class="error-message">Maintenance mode</div></body></html>'
            mock_get.return_value = mock_response
            
            scraper = ResourceScraper()
            
            # Should raise PageLoadError due to error message
            with pytest.raises(Exception):  # Should be wrapped by retry logic
                scraper.get_resources()
    
    def test_retry_logic_integration(self):
        """Test retry logic in real scenarios."""
        
        call_count = 0
        
        def mock_get(*args, **kwargs):
            nonlocal call_count
            call_count += 1
            
            mock_response = Mock()
            
            if call_count == 1:
                # First call fails
                raise ConnectionError("Temporary network error")
            elif call_count == 2:
                # Second call succeeds
                mock_response.raise_for_status.return_value = None
                mock_response.content = b'<html><body class="loaded"><div class="resource-energy">1000</div></body></html>'
            
            return mock_response
        
        with patch('requests.Session.get', side_effect=mock_get):
            scraper = ResourceScraper()
            
            # Should succeed after retry
            resources = scraper.get_resources()
            
            assert resources.energy == 1000.0
            assert call_count == 2  # Initial call + retry
    
    def test_context_managers_integration(self):
        """Test context manager usage in integration."""
        
        with patch('requests.Session.get') as mock_get:
            mock_response = Mock()
            mock_response.raise_for_status.return_value = None
            mock_response.content = b'<html><body class="loaded"><div class="resource-energy">1000</div></body></html>'
            mock_get.return_value = mock_response
            
            # Test scraper context manager
            with ResourceScraper() as scraper:
                resources = scraper.get_resources()
                assert resources.energy == 1000.0
            
            # Session should be closed automatically
        
        # Test monitoring service context manager
        mock_scraper = Mock()
        mock_scraper.get_game_state.return_value = GameState(
            resources=ResourceData(energy=1000, metal=2000, crystal=500, credits=10000),
            buildings=BuildingState(buildings={})
        )
        
        with MonitoringService(mock_scraper) as monitor:
            monitor.start_monitoring(interval=0.1)
            
            # Should stop monitoring when exiting context
            pass  # Context manager handles cleanup
    
    def test_data_consistency_integration(self):
        """Test data consistency across the system."""
        
        # Mock consistent data
        resources = ResourceData(energy=1500.75, metal=3000.5, crystal=750.25, credits=15000)
        buildings = BuildingState(buildings={
            "Solar Plant": BuildingInfo(name="Solar Plant", level=7),
            "Metal Mine": BuildingInfo(name="Metal Mine", level=5, is_upgrading=True),
            "Crystal Mine": BuildingInfo(name="Crystal Mine", level=4)
        })
        
        game_state = GameState(resources=resources, buildings=buildings)
        
        # Test serialization consistency
        state_dict = game_state.to_dict()
        
        assert state_dict['resources']['energy'] == 1500.75
        assert state_dict['resources']['metal'] == 3000.5
        assert len(state_dict['buildings']['buildings']) == 3
        
        # Test timestamp consistency
        timestamp_str = state_dict['timestamp']
        parsed_timestamp = datetime.fromisoformat(timestamp_str.replace('Z', '+00:00'))
        assert isinstance(parsed_timestamp, datetime)
        
        # Test model reconstruction
        reconstructed_state = GameState(**state_dict)
        assert reconstructed_state.resources.energy == resources.energy
        assert reconstructed_state.buildings.get_building("Solar Plant").level == 7

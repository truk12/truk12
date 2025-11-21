"""
Tests for monitoring service.
"""

import pytest
import time
from unittest.mock import Mock, patch, MagicMock
from datetime import datetime, timedelta

from astroempires_scraper.services.monitoring import MonitoringService
from astroempires_scraper.core import ResourceScraper
from astroempires_scraper.models import GameState, ResourceData, BuildingState, BuildingInfo


class TestMonitoringService:
    """Test MonitoringService class."""
    
    def setup_method(self):
        """Set up test fixtures."""
        self.mock_scraper = Mock(spec=ResourceScraper)
        self.monitor = MonitoringService(self.mock_scraper, max_history=50, default_interval=1)
    
    def test_monitoring_initialization(self):
        """Test monitoring service initialization."""
        assert self.monitor.scraper == self.mock_scraper
        assert self.monitor.max_history == 50
        assert self.monitor.default_interval == 1
        assert self.monitor._current_state is None
        assert len(self.monitor._state_history) == 0
        assert self.monitor._monitoring_active is False
    
    def test_subscribe_and_unsubscribe(self):
        """Test subscription management."""
        callback = Mock()
        
        # Subscribe
        subscription_id = self.monitor.subscribe(callback, 'state_updates')
        
        subscription_ids = [sub_id for sub_id, _ in self.monitor._subscribers['state_updates']]
        assert subscription_id in subscription_ids
        assert len(self.monitor._subscribers['state_updates']) == 1
        
        # Unsubscribe
        result = self.monitor.unsubscribe(subscription_id)
        
        assert result is True
        assert len(self.monitor._subscribers['state_updates']) == 0
    
    def test_subscribe_invalid_event_type(self):
        """Test subscribing to invalid event type."""
        callback = Mock()
        
        with pytest.raises(ValueError, match="Invalid event type"):
            self.monitor.subscribe(callback, 'invalid_event')
    
    def test_unsubscribe_nonexistent(self):
        """Test unsubscribing non-existent subscription."""
        result = self.monitor.unsubscribe("nonexistent_id")
        assert result is False
    
    def test_get_current_state(self):
        """Test getting current state."""
        # Initially None
        assert self.monitor.get_current_state() is None
        
        # Set state
        state = GameState(
            resources=ResourceData(energy=1000, metal=2000, crystal=500, credits=10000),
            buildings=BuildingState(buildings={})
        )
        self.monitor._current_state = state
        
        assert self.monitor.get_current_state() == state
    
    def test_get_resources(self):
        """Test getting current resources."""
        # Initially None
        assert self.monitor.get_resources() is None
        
        # Set state with resources
        resources = ResourceData(energy=1000, metal=2000, crystal=500, credits=10000)
        state = GameState(
            resources=resources,
            buildings=BuildingState(buildings={})
        )
        self.monitor._current_state = state
        
        assert self.monitor.get_resources() == resources
    
    def test_get_buildings(self):
        """Test getting current buildings."""
        # Initially None
        assert self.monitor.get_buildings() is None
        
        # Set state with buildings
        buildings = BuildingState(buildings={"Solar Plant": BuildingInfo(name="Solar Plant", level=5)})
        state = GameState(
            resources=ResourceData(energy=1000, metal=2000, crystal=500, credits=10000),
            buildings=buildings
        )
        self.monitor._current_state = state
        
        assert self.monitor.get_buildings() == buildings
    
    def test_get_state_history(self):
        """Test getting state history."""
        # Initially empty
        assert self.monitor.get_state_history() == []
        
        # Add some history
        state1 = GameState(
            resources=ResourceData(energy=1000, metal=2000, crystal=500, credits=10000),
            buildings=BuildingState(buildings={})
        )
        state2 = GameState(
            resources=ResourceData(energy=1100, metal=2100, crystal=600, credits=11000),
            buildings=BuildingState(buildings={})
        )
        
        self.monitor._state_history.extend([state1, state2])
        
        history = self.monitor.get_state_history()
        assert len(history) == 2
        assert history[0] == state1
        assert history[1] == state2
        
        # Test with limit
        limited_history = self.monitor.get_state_history(limit=1)
        assert len(limited_history) == 1
        assert limited_history[0] == state2
    
    def test_get_last_update_time(self):
        """Test getting last update time."""
        # Initially None
        assert self.monitor.get_last_update_time() is None
        
        # Set update time
        update_time = datetime.now()
        self.monitor._last_update = update_time
        
        assert self.monitor.get_last_update_time() == update_time
    
    @patch.object(MonitoringService, '_notify_subscribers')
    def test_update_state_success(self, mock_notify):
        """Test successful state update."""
        # Mock scraper
        new_state = GameState(
            resources=ResourceData(energy=1000, metal=2000, crystal=500, credits=10000),
            buildings=BuildingState(buildings={})
        )
        self.mock_scraper.get_game_state.return_value = new_state
        
        result = self.monitor.update_state()
        
        assert result is True
        assert self.monitor._current_state == new_state
        assert len(self.monitor._state_history) == 1
        assert isinstance(self.monitor._last_update, datetime)
        
        # Should notify subscribers
        mock_notify.assert_called()
    
    @patch.object(MonitoringService, '_notify_subscribers')
    def test_update_state_with_changes(self, mock_notify):
        """Test state update with change detection."""
        # Set initial state
        old_state = GameState(
            resources=ResourceData(energy=1000, metal=2000, crystal=500, credits=10000),
            buildings=BuildingState(buildings={"Solar Plant": BuildingInfo(name="Solar Plant", level=5)})
        )
        self.monitor._current_state = old_state
        
        # Mock new state with changes
        new_state = GameState(
            resources=ResourceData(energy=1100, metal=2000, crystal=500, credits=10000),  # Energy changed
            buildings=BuildingState(buildings={"Solar Plant": BuildingInfo(name="Solar Plant", level=6)})  # Level changed
        )
        self.mock_scraper.get_game_state.return_value = new_state
        
        result = self.monitor.update_state()
        
        assert result is True
        
        # Should notify all subscribers due to changes
        assert mock_notify.call_count >= 2  # resource_updates and state_updates at minimum
    
    @patch.object(MonitoringService, '_notify_subscribers')
    def test_update_state_no_changes(self, mock_notify):
        """Test state update with no changes."""
        # Set initial state
        old_state = GameState(
            resources=ResourceData(energy=1000, metal=2000, crystal=500, credits=10000),
            buildings=BuildingState(buildings={})
        )
        self.monitor._current_state = old_state
        
        # Mock same state
        self.mock_scraper.get_game_state.return_value = old_state
        
        result = self.monitor.update_state(force_notify=False)
        
        assert result is True
        
        # Should not notify subscribers if no changes and not forced
        mock_notify.assert_not_called()
    
    @patch.object(MonitoringService, '_notify_subscribers')
    def test_update_state_force_notify(self, mock_notify):
        """Test state update with forced notification."""
        # Set initial state
        old_state = GameState(
            resources=ResourceData(energy=1000, metal=2000, crystal=500, credits=10000),
            buildings=BuildingState(buildings={})
        )
        self.monitor._current_state = old_state
        
        # Mock same state
        self.mock_scraper.get_game_state.return_value = old_state
        
        result = self.monitor.update_state(force_notify=True)
        
        assert result is True
        
        # Should notify subscribers even with no changes when forced
        mock_notify.assert_called()
    
    @patch.object(MonitoringService, '_notify_subscribers')
    def test_update_state_failure(self, mock_notify):
        """Test state update failure."""
        with patch.object(self.monitor.logger, 'error') as mock_error:
            # Mock scraper failure
            self.mock_scraper.get_game_state.side_effect = Exception("Scraping failed")
            
            result = self.monitor.update_state()
            
            assert result is False
            mock_error.assert_called()
    
    def test_notify_subscribers(self):
        """Test subscriber notification."""
        callback1 = Mock()
        callback2 = Mock()
        
        # Add subscribers
        self.monitor._subscribers['state_updates'].extend([
            ('sub1', callback1),
            ('sub2', callback2)
        ])
        
        test_data = {"test": "data"}
        self.monitor._notify_subscribers('state_updates', test_data)
        
        # Both callbacks should be called
        callback1.assert_called_once_with(test_data)
        callback2.assert_called_once_with(test_data)
    
    def test_notify_subscribers_with_error(self):
        """Test subscriber notification with callback error."""
        callback1 = Mock()
        callback2 = Mock(side_effect=Exception("Callback error"))
        error_callback = Mock()
        
        # Add subscribers including error handler
        self.monitor._subscribers['state_updates'].extend([
            ('sub1', callback1),
            ('sub2', callback2)
        ])
        self.monitor._subscribers['errors'].append(('error_sub', error_callback))
        
        test_data = {"test": "data"}
        self.monitor._notify_subscribers('state_updates', test_data)
        
        # First callback should succeed, second should fail
        callback1.assert_called_once_with(test_data)
        callback2.assert_called_once_with(test_data)
        
        # Error callback should be notified
        error_callback.assert_called()
        error_args = error_callback.call_args[0][0]
        assert error_args['subscription_id'] == 'sub2'
        assert 'error' in error_args
    
    def test_get_resource_trend(self):
        """Test resource trend calculation."""
        # Create historical data
        now = datetime.now()
        past = now - timedelta(hours=1)
        
        old_state = GameState(
            resources=ResourceData(energy=1000, metal=2000, crystal=500, credits=10000),
            buildings=BuildingState(buildings={})
        )
        old_state.timestamp = past
        
        new_state = GameState(
            resources=ResourceData(energy=1100, metal=2100, crystal=500, credits=10000),
            buildings=BuildingState(buildings={})
        )
        new_state.timestamp = now
        
        self.monitor._state_history.extend([old_state, new_state])
        self.monitor._current_state = new_state
        
        # Test energy trend
        trend = self.monitor.get_resource_trend('energy', hours=2)
        
        assert trend['resource'] == 'energy'
        assert trend['current'] == 1100
        assert trend['trend'] == 'increasing'
        assert trend['change'] == 100
        assert trend['rate'] == 100  # 100 change over 1 hour
        assert trend['data_points'] == 2
        
        # Test stable resource
        trend = self.monitor.get_resource_trend('crystal', hours=2)
        assert trend['trend'] == 'stable'
        assert trend['change'] == 0
    
    def test_get_resource_trend_insufficient_data(self):
        """Test resource trend with insufficient data."""
        # Set current state but no history
        current_state = GameState(
            resources=ResourceData(energy=1000, metal=2000, crystal=500, credits=10000),
            buildings=BuildingState(buildings={})
        )
        self.monitor._current_state = current_state
        
        trend = self.monitor.get_resource_trend('energy', hours=1)
        
        assert trend['trend'] == 'insufficient_data'
        assert trend['change'] == 0
        assert trend['rate'] == 0
    
    def test_get_upgrading_buildings(self):
        """Test getting upgrading buildings."""
        # Set up buildings with some upgrading
        buildings = BuildingState(buildings={
            "Solar Plant": BuildingInfo(name="Solar Plant", level=5, is_upgrading=False),
            "Metal Mine": BuildingInfo(name="Metal Mine", level=3, is_upgrading=True, 
                                     upgrade_completion=datetime.now() + timedelta(hours=2)),
            "Crystal Mine": BuildingInfo(name="Crystal Mine", level=2, is_upgrading=True)
        })
        
        state = GameState(
            resources=ResourceData(energy=1000, metal=2000, crystal=500, credits=10000),
            buildings=buildings
        )
        self.monitor._current_state = state
        
        upgrading = self.monitor.get_upgrading_buildings()
        
        assert len(upgrading) == 2
        assert upgrading[0]['name'] == 'Metal Mine'
        assert upgrading[0]['level'] == 3
        assert upgrading[1]['name'] == 'Crystal Mine'
        assert upgrading[1]['level'] == 2
    
    def test_get_upgrading_buildings_no_buildings(self):
        """Test getting upgrading buildings when no buildings exist."""
        assert self.monitor.get_upgrading_buildings() == []
    
    @patch('threading.Thread')
    def test_start_monitoring(self, mock_thread):
        """Test starting monitoring."""
        mock_thread_instance = Mock()
        mock_thread.return_value = mock_thread_instance
        
        self.monitor.start_monitoring(interval=5)
        
        assert self.monitor._monitoring_active is True
        mock_thread.assert_called_once()
        mock_thread_instance.start.assert_called_once()
    
    def test_start_monitoring_already_active(self):
        """Test starting monitoring when already active."""
        self.monitor._monitoring_active = True
        
        with patch.object(self.monitor.logger, 'warning') as mock_warning:
            self.monitor.start_monitoring()
            mock_warning.assert_called_with("Monitoring is already active")
    
    @patch('threading.Thread')
    def test_stop_monitoring(self, mock_thread):
        """Test stopping monitoring."""
        # Start monitoring first
        mock_thread_instance = Mock()
        mock_thread_instance.is_alive.return_value = True
        mock_thread.return_value = mock_thread_instance
        
        self.monitor.start_monitoring()
        
        # Stop monitoring
        self.monitor.stop_monitoring()
        
        assert self.monitor._monitoring_active is False
        assert self.monitor._stop_event.is_set()
        mock_thread_instance.join.assert_called_once_with(timeout=5.0)
    
    def test_stop_monitoring_not_active(self):
        """Test stopping monitoring when not active."""
        with patch.object(self.monitor.logger, 'warning') as mock_warning:
            self.monitor.stop_monitoring()
            mock_warning.assert_called_with("Monitoring is not active")
    
    def test_context_manager(self):
        """Test monitoring service as context manager."""
        with patch.object(self.monitor, 'stop_monitoring') as mock_stop:
            with self.monitor:
                pass
            
            mock_stop.assert_called_once()

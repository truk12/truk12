"""
Monitoring service for resource and building state updates.
"""

import time
import threading
from datetime import datetime, timedelta
from typing import Callable, Dict, List, Optional, Any
from collections import deque
import logging

from ..core import ResourceScraper
from ..models import GameState, ResourceData, BuildingState


class MonitoringService:
    """Service for monitoring AstroEmpires game state and providing updates."""
    
    def __init__(
        self,
        scraper: ResourceScraper,
        max_history: int = 100,
        default_interval: int = 60
    ):
        self.scraper = scraper
        self.max_history = max_history
        self.default_interval = default_interval
        self.logger = logging.getLogger(self.__class__.__name__)
        
        # State tracking
        self._current_state: Optional[GameState] = None
        self._state_history: deque = deque(maxlen=max_history)
        self._last_update: Optional[datetime] = None
        
        # Subscription management
        self._subscribers: Dict[str, List[Callable]] = {
            'resource_updates': [],
            'building_updates': [],
            'state_updates': [],
            'errors': []
        }
        
        # Monitoring control
        self._monitoring_active = False
        self._monitoring_thread: Optional[threading.Thread] = None
        self._stop_event = threading.Event()
        
        # Lock for thread safety
        self._state_lock = threading.RLock()
    
    def subscribe(self, callback: Callable, event_type: str = 'state_updates') -> str:
        """
        Subscribe to monitoring events.
        
        Args:
            callback: Function to call when event occurs
            event_type: Type of event to subscribe to
            
        Returns:
            Subscription ID for unsubscribing later
        """
        if event_type not in self._subscribers:
            raise ValueError(f"Invalid event type: {event_type}")
        
        with self._state_lock:
            subscription_id = f"{event_type}_{len(self._subscribers[event_type])}_{int(time.time())}"
            self._subscribers[event_type].append((subscription_id, callback))
            
        self.logger.info(f"Added subscription {subscription_id} for {event_type}")
        return subscription_id
    
    def unsubscribe(self, subscription_id: str) -> bool:
        """
        Unsubscribe from monitoring events.
        
        Args:
            subscription_id: ID returned by subscribe()
            
        Returns:
            True if subscription was found and removed, False otherwise
        """
        with self._state_lock:
            for event_type, callbacks in self._subscribers.items():
                for i, (sub_id, _) in enumerate(callbacks):
                    if sub_id == subscription_id:
                        callbacks.pop(i)
                        self.logger.info(f"Removed subscription {subscription_id}")
                        return True
        
        return False
    
    def _notify_subscribers(self, event_type: str, data: Any) -> None:
        """Notify all subscribers of an event."""
        
        if event_type not in self._subscribers:
            return
        
        # Create a copy to avoid modification during iteration
        callbacks = list(self._subscribers[event_type])
        
        for subscription_id, callback in callbacks:
            try:
                callback(data)
            except Exception as e:
                self.logger.error(
                    f"Error in subscriber {subscription_id} for {event_type}: {e}"
                )
                # Notify error subscribers
                self._notify_subscribers('errors', {
                    'subscription_id': subscription_id,
                    'event_type': event_type,
                    'error': e,
                    'timestamp': datetime.now()
                })
    
    def get_current_state(self) -> Optional[GameState]:
        """Get the current game state."""
        with self._state_lock:
            return self._current_state
    
    def get_resources(self) -> Optional[ResourceData]:
        """Get current resource data."""
        with self._state_lock:
            return self._current_state.resources if self._current_state else None
    
    def get_buildings(self) -> Optional[BuildingState]:
        """Get current building state."""
        with self._state_lock:
            return self._current_state.buildings if self._current_state else None
    
    def get_state_history(self, limit: Optional[int] = None) -> List[GameState]:
        """Get historical game states."""
        with self._state_lock:
            history = list(self._state_history)
            if limit:
                return history[-limit:]
            return history
    
    def get_last_update_time(self) -> Optional[datetime]:
        """Get the timestamp of the last update."""
        with self._state_lock:
            return self._last_update
    
    def update_state(self, force_notify: bool = False) -> bool:
        """
        Manually trigger a state update.
        
        Args:
            force_notify: Whether to notify subscribers even if state hasn't changed
            
        Returns:
            True if update was successful, False otherwise
        """
        try:
            # Get new state from scraper
            new_state = self.scraper.get_game_state()
            
            with self._state_lock:
                old_state = self._current_state
                self._current_state = new_state
                self._state_history.append(new_state)
                self._last_update = datetime.now()
            
            # Determine what changed
            resource_changed = (
                not old_state or 
                old_state.resources.energy != new_state.resources.energy or
                old_state.resources.metal != new_state.resources.metal or
                old_state.resources.crystal != new_state.resources.crystal or
                old_state.resources.credits != new_state.resources.credits
            )
            
            building_changed = (
                not old_state or
                old_state.buildings.buildings != new_state.buildings.buildings
            )
            
            # Notify subscribers
            if force_notify or resource_changed:
                self._notify_subscribers('resource_updates', new_state.resources)
            
            if force_notify or building_changed:
                self._notify_subscribers('building_updates', new_state.buildings)
            
            if force_notify or resource_changed or building_changed:
                self._notify_subscribers('state_updates', new_state)
            
            self.logger.debug("State updated successfully")
            return True
            
        except Exception as e:
            self.logger.error(f"Failed to update state: {e}")
            self._notify_subscribers('errors', {
                'error': e,
                'timestamp': datetime.now(),
                'context': 'state_update'
            })
            return False
    
    def start_monitoring(self, interval: Optional[int] = None) -> None:
        """
        Start automatic monitoring at specified intervals.
        
        Args:
            interval: Update interval in seconds (uses default if None)
        """
        if self._monitoring_active:
            self.logger.warning("Monitoring is already active")
            return
        
        interval = interval or self.default_interval
        
        self._monitoring_active = True
        self._stop_event.clear()
        
        self._monitoring_thread = threading.Thread(
            target=self._monitoring_loop,
            args=(interval,),
            daemon=True
        )
        
        self._monitoring_thread.start()
        self.logger.info(f"Started monitoring with {interval}s interval")
    
    def stop_monitoring(self) -> None:
        """Stop automatic monitoring."""
        if not self._monitoring_active:
            self.logger.warning("Monitoring is not active")
            return
        
        self._monitoring_active = False
        self._stop_event.set()
        
        if self._monitoring_thread and self._monitoring_thread.is_alive():
            self._monitoring_thread.join(timeout=5.0)
        
        self.logger.info("Stopped monitoring")
    
    def _monitoring_loop(self, interval: int) -> None:
        """Main monitoring loop running in separate thread."""
        
        # Do initial update
        self.update_state()
        
        while self._monitoring_active and not self._stop_event.is_set():
            try:
                # Wait for the interval or stop event
                if self._stop_event.wait(interval):
                    break
                
                # Update state
                self.update_state()
                
            except Exception as e:
                self.logger.error(f"Error in monitoring loop: {e}")
                # Continue monitoring despite errors
    
    def get_resource_trend(self, resource_name: str, hours: int = 1) -> Dict[str, Any]:
        """
        Get trend information for a specific resource.
        
        Args:
            resource_name: Name of resource ('energy', 'metal', 'crystal', 'credits')
            hours: Number of hours to look back
            
        Returns:
            Dictionary with trend information
        """
        with self._state_lock:
            cutoff_time = datetime.now() - timedelta(hours=hours)
            relevant_states = [
                state for state in self._state_history
                if state.timestamp >= cutoff_time
            ]
        
        if len(relevant_states) < 2:
            return {
                'resource': resource_name,
                'hours': hours,
                'current': getattr(self.get_resources(), resource_name, 0) if self.get_resources() else 0,
                'trend': 'insufficient_data',
                'change': 0,
                'rate': 0
            }
        
        # Calculate trend
        oldest = relevant_states[0]
        newest = relevant_states[-1]
        
        old_value = getattr(oldest.resources, resource_name, 0)
        new_value = getattr(newest.resources, resource_name, 0)
        
        change = new_value - old_value
        time_diff = (newest.timestamp - oldest.timestamp).total_seconds() / 3600  # hours
        
        rate = change / time_diff if time_diff > 0 else 0
        
        trend = 'increasing' if change > 0 else 'decreasing' if change < 0 else 'stable'
        
        return {
            'resource': resource_name,
            'hours': hours,
            'current': new_value,
            'trend': trend,
            'change': change,
            'rate': rate,
            'data_points': len(relevant_states)
        }
    
    def get_upgrading_buildings(self) -> List[Dict[str, Any]]:
        """Get list of currently upgrading buildings."""
        buildings = self.get_buildings()
        if not buildings:
            return []
        
        upgrading = buildings.get_upgrading_buildings()
        
        return [
            {
                'name': building.name,
                'level': building.level,
                'upgrade_completion': building.upgrade_completion.isoformat() if building.upgrade_completion else None
            }
            for building in upgrading
        ]
    
    def __enter__(self):
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        self.stop_monitoring()

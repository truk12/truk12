"""
Control manager for pause/resume functionality.
"""

import os
import json
import logging
from pathlib import Path
from typing import Dict, Any, Optional
from src.log_utils import get_logger
import threading
from datetime import datetime


class ControlManager:
    """Manages pause/resume controls for the automation system."""
    
    def __init__(self, control_file: str = ".automation_control", logger: Optional[logging.Logger] = None):
        """
        Initialize control manager.
        
        Args:
            control_file: Path to control file
            logger: Logger instance
        """
        self.control_file = Path(control_file)
        self.logger = logger or get_logger(__name__)
        
        # Control state
        self.is_paused = False
        self.pause_reason = None
        self.pause_timestamp = None
        
        # Thread safety
        self.lock = threading.Lock()
        
        # Load existing control state
        self._load_control_state()
    
    def _load_control_state(self) -> None:
        """Load control state from file."""
        try:
            if self.control_file.exists():
                with open(self.control_file, 'r', encoding='utf-8') as f:
                    state = json.load(f)
                
                self.is_paused = state.get('paused', False)
                self.pause_reason = state.get('reason')
                pause_ts = state.get('timestamp')
                if pause_ts:
                    self.pause_timestamp = datetime.fromisoformat(pause_ts)
                
                self.logger.info(f"Loaded control state: paused={self.is_paused}")
        except Exception as e:
            self.logger.error(f"Error loading control state: {e}")
            # Reset to default state
            self.is_paused = False
            self.pause_reason = None
            self.pause_timestamp = None
    
    def _save_control_state(self) -> None:
        """Save control state to file."""
        try:
            state = {
                'paused': self.is_paused,
                'reason': self.pause_reason,
                'timestamp': self.pause_timestamp.isoformat() if self.pause_timestamp else None,
                'last_updated': datetime.now().isoformat()
            }
            
            with open(self.control_file, 'w', encoding='utf-8') as f:
                json.dump(state, f, indent=2)
                
        except Exception as e:
            self.logger.error(f"Error saving control state: {e}")
    
    def pause(self, reason: Optional[str] = None) -> bool:
        """
        Pause the automation system.
        
        Args:
            reason: Reason for pausing
            
        Returns:
            True if pause was successful
        """
        with self.lock:
            if self.is_paused:
                self.logger.warning("System is already paused")
                return False
            
            self.is_paused = True
            self.pause_reason = reason
            self.pause_timestamp = datetime.now()
            
            self._save_control_state()
            
            self.logger.info(f"System paused. Reason: {reason or 'No reason provided'}")
            return True
    
    def resume(self) -> bool:
        """
        Resume the automation system.
        
        Returns:
            True if resume was successful
        """
        with self.lock:
            if not self.is_paused:
                self.logger.warning("System is not paused")
                return False
            
            pause_duration = None
            if self.pause_timestamp:
                pause_duration = datetime.now() - self.pause_timestamp
            
            self.is_paused = False
            self.pause_reason = None
            self.pause_timestamp = None
            
            self._save_control_state()
            
            duration_str = f" (duration: {pause_duration})" if pause_duration else ""
            self.logger.info(f"System resumed{duration_str}")
            return True
    
    def toggle(self) -> bool:
        """
        Toggle pause/resume state.
        
        Returns:
            True if toggled to paused, False if toggled to resumed
        """
        if self.is_paused:
            self.resume()
            return False
        else:
            self.pause("Manual toggle")
            return True
    
    def is_system_paused(self) -> bool:
        """
        Check if system is paused.
        
        Returns:
            True if system is paused
        """
        with self.lock:
            return self.is_paused
    
    def get_pause_info(self) -> Dict[str, Any]:
        """
        Get pause information.
        
        Returns:
            Pause information dictionary
        """
        with self.lock:
            info = {
                'paused': self.is_paused,
                'reason': self.pause_reason,
                'timestamp': self.pause_timestamp.isoformat() if self.pause_timestamp else None
            }
            
            if self.pause_timestamp:
                info['duration_seconds'] = (datetime.now() - self.pause_timestamp).total_seconds()
            
            return info
    
    def create_pause_command_file(self, command: str, reason: Optional[str] = None) -> None:
        """
        Create a command file for external control.
        
        Args:
            command: Command to execute (pause/resume/toggle)
            reason: Reason for the command
        """
        command_file = self.control_file.with_suffix('.cmd')
        
        try:
            command_data = {
                'command': command,
                'reason': reason,
                'timestamp': datetime.now().isoformat()
            }
            
            with open(command_file, 'w', encoding='utf-8') as f:
                json.dump(command_data, f, indent=2)
            
            self.logger.info(f"Created command file: {command}")
            
        except Exception as e:
            self.logger.error(f"Error creating command file: {e}")
    
    def process_command_file(self) -> bool:
        """
        Process command file if it exists.
        
        Returns:
            True if a command was processed
        """
        command_file = self.control_file.with_suffix('.cmd')
        
        if not command_file.exists():
            return False
        
        try:
            with open(command_file, 'r', encoding='utf-8') as f:
                command_data = json.load(f)
            
            command = command_data.get('command')
            reason = command_data.get('reason')
            
            if command == 'pause':
                self.pause(reason)
            elif command == 'resume':
                self.resume()
            elif command == 'toggle':
                self.toggle()
            else:
                self.logger.warning(f"Unknown command: {command}")
                return False
            
            # Remove command file after processing
            command_file.unlink()
            return True
            
        except Exception as e:
            self.logger.error(f"Error processing command file: {e}")
            return False
    
    def get_control_status(self) -> Dict[str, Any]:
        """
        Get comprehensive control status.
        
        Returns:
            Control status dictionary
        """
        with self.lock:
            return {
                'paused': self.is_paused,
                'reason': self.pause_reason,
                'timestamp': self.pause_timestamp.isoformat() if self.pause_timestamp else None,
                'control_file': str(self.control_file),
                'last_updated': datetime.now().isoformat()
            }

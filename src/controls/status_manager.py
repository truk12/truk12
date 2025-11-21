"""
Status manager for tracking and reporting automation system status.
"""

import os
import json
import logging
from pathlib import Path
from typing import Dict, Any, Optional
from src.log_utils import get_logger
import threading
from datetime import datetime, timedelta


class StatusManager:
    """Manages status information for the automation system."""
    
    def __init__(self, status_file: str = ".automation_status", logger: Optional[logging.Logger] = None):
        """
        Initialize status manager.
        
        Args:
            status_file: Path to status file
            logger: Logger instance
        """
        self.status_file = Path(status_file)
        self.logger = logger or get_logger(__name__)
        
        # Status data
        self.status_data = {
            'system': {
                'started_at': None,
                'last_heartbeat': None,
                'uptime_seconds': 0,
                'version': '1.0.0'
            },
            'automation': {
                'enabled': False,
                'paused': False,
                'last_cycle': None,
                'total_cycles': 0,
                'errors': 0
            },
            'scheduler': {
                'running': False,
                'active_tasks': 0,
                'queued_tasks': 0,
                'completed_tasks': 0,
                'failed_tasks': 0
            },
            'resources': {
                'last_refresh': None,
                'colonies_count': 0,
                'total_resources': {}
            },
            'performance': {
                'cpu_percent': 0,
                'memory_percent': 0,
                'disk_percent': 0
            },
            'health': {
                'status': 'unknown',
                'last_check': None,
                'issues': []
            }
        }
        
        # Thread safety
        self.lock = threading.Lock()
        
        # Initialize status file
        self._initialize_status_file()
    
    def _initialize_status_file(self) -> None:
        """Initialize status file with current data."""
        try:
            # Create directory if it doesn't exist
            self.status_file.parent.mkdir(parents=True, exist_ok=True)
            
            # Load existing status if file exists
            if self.status_file.exists():
                with open(self.status_file, 'r', encoding='utf-8') as f:
                    existing_data = json.load(f)
                
                # Preserve some existing data
                if 'system' in existing_data and 'started_at' in existing_data['system']:
                    self.status_data['system']['started_at'] = existing_data['system']['started_at']
            
            self.save_status()
            
        except Exception as e:
            self.logger.error(f"Error initializing status file: {e}")
    
    def save_status(self) -> None:
        """Save current status to file."""
        try:
            with self.lock:
                status_copy = json.loads(json.dumps(self.status_data, default=str))
                
                with open(self.status_file, 'w', encoding='utf-8') as f:
                    json.dump(status_copy, f, indent=2)
                    
        except Exception as e:
            self.logger.error(f"Error saving status: {e}")
    
    def update_system_status(self, **kwargs) -> None:
        """
        Update system status.
        
        Args:
            **kwargs: System status fields to update
        """
        with self.lock:
            for key, value in kwargs.items():
                if key in self.status_data['system']:
                    self.status_data['system'][key] = value
            
            # Update uptime if started_at is set
            if self.status_data['system']['started_at']:
                start_time = datetime.fromisoformat(self.status_data['system']['started_at'])
                uptime = datetime.now() - start_time
                self.status_data['system']['uptime_seconds'] = uptime.total_seconds()
            
            self.status_data['system']['last_heartbeat'] = datetime.now().isoformat()
    
    def update_automation_status(self, **kwargs) -> None:
        """
        Update automation status.
        
        Args:
            **kwargs: Automation status fields to update
        """
        with self.lock:
            for key, value in kwargs.items():
                if key in self.status_data['automation']:
                    self.status_data['automation'][key] = value
    
    def update_scheduler_status(self, **kwargs) -> None:
        """
        Update scheduler status.
        
        Args:
            **kwargs: Scheduler status fields to update
        """
        with self.lock:
            for key, value in kwargs.items():
                if key in self.status_data['scheduler']:
                    self.status_data['scheduler'][key] = value
    
    def update_resources_status(self, **kwargs) -> None:
        """
        Update resources status.
        
        Args:
            **kwargs: Resources status fields to update
        """
        with self.lock:
            for key, value in kwargs.items():
                if key in self.status_data['resources']:
                    self.status_data['resources'][key] = value
    
    def update_performance_status(self, **kwargs) -> None:
        """
        Update performance status.
        
        Args:
            **kwargs: Performance status fields to update
        """
        with self.lock:
            for key, value in kwargs.items():
                if key in self.status_data['performance']:
                    self.status_data['performance'][key] = value
    
    def update_health_status(self, status: str, issues: Optional[list] = None) -> None:
        """
        Update health status.
        
        Args:
            status: Health status (healthy, warning, error, unknown)
            issues: List of health issues
        """
        with self.lock:
            self.status_data['health']['status'] = status
            self.status_data['health']['last_check'] = datetime.now().isoformat()
            self.status_data['health']['issues'] = issues or []
    
    def record_cycle(self) -> None:
        """Record an automation cycle."""
        with self.lock:
            self.status_data['automation']['last_cycle'] = datetime.now().isoformat()
            self.status_data['automation']['total_cycles'] += 1
    
    def record_error(self, error_type: str, error_message: str) -> None:
        """
        Record an error.
        
        Args:
            error_type: Type of error
            error_message: Error message
        """
        with self.lock:
            self.status_data['automation']['errors'] += 1
            
            # Add to health issues if not already present
            issue = f"{error_type}: {error_message}"
            if issue not in self.status_data['health']['issues']:
                self.status_data['health']['issues'].append(issue)
    
    def clear_errors(self) -> None:
        """Clear error count and health issues."""
        with self.lock:
            self.status_data['automation']['errors'] = 0
            self.status_data['health']['issues'] = []
    
    def get_status(self) -> Dict[str, Any]:
        """
        Get current status.
        
        Returns:
            Current status dictionary
        """
        with self.lock:
            return json.loads(json.dumps(self.status_data, default=str))
    
    def get_system_info(self) -> Dict[str, Any]:
        """
        Get system information.
        
        Returns:
            System information dictionary
        """
        with self.lock:
            return self.status_data['system'].copy()
    
    def get_automation_info(self) -> Dict[str, Any]:
        """
        Get automation information.
        
        Returns:
            Automation information dictionary
        """
        with self.lock:
            return self.status_data['automation'].copy()
    
    def get_health_info(self) -> Dict[str, Any]:
        """
        Get health information.
        
        Returns:
            Health information dictionary
        """
        with self.lock:
            return self.status_data['health'].copy()
    
    def is_healthy(self) -> bool:
        """
        Check if system is healthy.
        
        Returns:
            True if system is healthy
        """
        with self.lock:
            return self.status_data['health']['status'] == 'healthy'
    
    def get_uptime_string(self) -> str:
        """
        Get formatted uptime string.
        
        Returns:
            Formatted uptime string
        """
        with self.lock:
            uptime_seconds = self.status_data['system']['uptime_seconds']
            
            if uptime_seconds < 60:
                return f"{uptime_seconds:.0f}s"
            elif uptime_seconds < 3600:
                minutes = uptime_seconds / 60
                return f"{minutes:.0f}m"
            elif uptime_seconds < 86400:
                hours = uptime_seconds / 3600
                return f"{hours:.0f}h"
            else:
                days = uptime_seconds / 86400
                return f"{days:.0f}d"
    
    def create_status_report(self) -> str:
        """
        Create a formatted status report.
        
        Returns:
            Formatted status report string
        """
        status = self.get_status()
        
        report = f"""
Automation System Status Report
==============================

System:
- Version: {status['system']['version']}
- Started: {status['system']['started_at']}
- Uptime: {self.get_uptime_string()}
- Last Heartbeat: {status['system']['last_heartbeat']}

Automation:
- Enabled: {status['automation']['enabled']}
- Paused: {status['automation']['paused']}
- Total Cycles: {status['automation']['total_cycles']}
- Last Cycle: {status['automation']['last_cycle']}
- Errors: {status['automation']['errors']}

Scheduler:
- Running: {status['scheduler']['running']}
- Active Tasks: {status['scheduler']['active_tasks']}
- Queued Tasks: {status['scheduler']['queued_tasks']}
- Completed Tasks: {status['scheduler']['completed_tasks']}
- Failed Tasks: {status['scheduler']['failed_tasks']}

Resources:
- Colonies: {status['resources']['colonies_count']}
- Last Refresh: {status['resources']['last_refresh']}

Performance:
- CPU: {status['performance']['cpu_percent']:.1f}%
- Memory: {status['performance']['memory_percent']:.1f}%
- Disk: {status['performance']['disk_percent']:.1f}%

Health:
- Status: {status['health']['status']}
- Last Check: {status['health']['last_check']}
- Issues: {len(status['health']['issues'])}

"""
        
        if status['health']['issues']:
            report += "Health Issues:\n"
            for issue in status['health']['issues']:
                report += f"- {issue}\n"
        
        return report.strip()

"""
Configuration manager for YAML configuration files with environment variable substitution.
"""

import os
import yaml
from typing import Dict, Any, Optional
from pathlib import Path
import re

from .environment import EnvironmentConfig


class ConfigManager:
    """Manages configuration from YAML files with environment variable substitution."""
    
    def __init__(self, config_file: str = "config/config.yaml", env_file: Optional[str] = None):
        """
        Initialize configuration manager.
        
        Args:
            config_file: Path to YAML configuration file
            env_file: Path to .env file for environment variables
        """
        self.config_file = Path(config_file)
        self.env_config = EnvironmentConfig(env_file)
        self._config: Dict[str, Any] = {}
        self._load_config()
    
    def _substitute_env_vars(self, value: Any) -> Any:
        """
        Substitute environment variables in configuration values.
        
        Args:
            value: Configuration value that may contain environment variables
            
        Returns:
            Value with environment variables substituted
        """
        if isinstance(value, str):
            # Replace ${VAR_NAME} patterns with environment variable values
            pattern = r'\$\{([^}]+)\}'
            def replace_var(match):
                var_name = match.group(1)
                return self.env_config.get(var_name, '')
            return re.sub(pattern, replace_var, value)
        elif isinstance(value, dict):
            return {k: self._substitute_env_vars(v) for k, v in value.items()}
        elif isinstance(value, list):
            return [self._substitute_env_vars(item) for item in value]
        else:
            return value
    
    def _load_config(self) -> None:
        """Load configuration from YAML file."""
        if not self.config_file.exists():
            raise FileNotFoundError(f"Configuration file not found: {self.config_file}")
        
        try:
            with open(self.config_file, 'r', encoding='utf-8') as f:
                raw_config = yaml.safe_load(f)
                self._config = self._substitute_env_vars(raw_config)
        except yaml.YAMLError as e:
            raise ValueError(f"Error parsing YAML configuration: {e}")
        except Exception as e:
            raise ValueError(f"Error loading configuration: {e}")
    
    def get(self, key: str, default: Any = None) -> Any:
        """
        Get configuration value using dot notation.
        
        Args:
            key: Configuration key (supports dot notation like 'scheduler.interval_seconds')
            default: Default value if key not found
            
        Returns:
            Configuration value or default
        """
        keys = key.split('.')
        value = self._config
        
        try:
            for k in keys:
                value = value[k]
            return value
        except (KeyError, TypeError):
            return default
    
    def get_colonies(self) -> list:
        """
        Get list of configured colonies.
        
        Returns:
            List of colony configurations
        """
        return self.get('colonies', [])
    
    def get_build_priorities(self) -> list:
        """
        Get build priorities configuration.
        
        Returns:
            List of build priority configurations
        """
        return self.get('build_priorities', [])
    
    def get_upgrade_priorities(self) -> list:
        """
        Get upgrade priorities configuration.
        
        Returns:
            List of upgrade priority configurations
        """
        return self.get('upgrade_priorities', [])
    
    def get_scheduler_config(self) -> Dict[str, Any]:
        """
        Get scheduler configuration.
        
        Returns:
            Scheduler configuration dictionary
        """
        return self.get('scheduler', {})
    
    def get_account_config(self) -> Dict[str, Any]:
        """
        Get account configuration.
        
        Returns:
            Account configuration dictionary
        """
        return self.get('account', {})
    
    def get_logging_config(self) -> Dict[str, Any]:
        """
        Get logging configuration.
        
        Returns:
            Logging configuration dictionary
        """
        return self.get('logging', {})
    
    def get_metrics_config(self) -> Dict[str, Any]:
        """
        Get metrics configuration.
        
        Returns:
            Metrics configuration dictionary
        """
        return self.get('metrics', {})
    
    def is_automation_enabled(self) -> bool:
        """
        Check if automation is enabled.
        
        Returns:
            True if automation is enabled
        """
        return self.get('automation.enabled', True)
    
    def is_scheduler_enabled(self) -> bool:
        """
        Check if scheduler is enabled.
        
        Returns:
            True if scheduler is enabled
        """
        return self.get('scheduler.enabled', True)
    
    def get_max_concurrent_tasks(self) -> int:
        """
        Get maximum concurrent tasks.
        
        Returns:
            Maximum number of concurrent tasks
        """
        return self.get('automation.max_concurrent_tasks', 3)
    
    def get_scheduler_interval(self) -> int:
        """
        Get scheduler interval in seconds.
        
        Returns:
            Scheduler interval in seconds
        """
        return self.get('scheduler.interval_seconds', 60)
    
    def get_task_schedules(self) -> list:
        """
        Get task schedules.
        
        Returns:
            List of task schedule configurations
        """
        return self.get('scheduler.tasks', [])
    
    def reload(self) -> None:
        """Reload configuration from file."""
        self._load_config()
    
    def get_all_config(self) -> Dict[str, Any]:
        """
        Get entire configuration dictionary.
        
        Returns:
            Complete configuration dictionary
        """
        return self._config.copy()

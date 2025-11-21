"""
Environment configuration management using .env files.
"""

import os
from typing import Optional, Dict, Any
from dotenv import load_dotenv


class EnvironmentConfig:
    """Manages environment configuration from .env files."""
    
    def __init__(self, env_file: Optional[str] = None):
        """
        Initialize environment configuration.
        
        Args:
            env_file: Path to .env file. If None, looks for .env in current directory.
        """
        self.env_file = env_file or '.env'
        self._load_environment()
    
    def _load_environment(self) -> None:
        """Load environment variables from .env file."""
        if os.path.exists(self.env_file):
            load_dotenv(self.env_file)
    
    def get(self, key: str, default: Optional[Any] = None) -> Optional[str]:
        """
        Get environment variable value.
        
        Args:
            key: Environment variable name
            default: Default value if key not found
            
        Returns:
            Environment variable value or default
        """
        return os.getenv(key, default)
    
    def get_bool(self, key: str, default: bool = False) -> bool:
        """
        Get boolean environment variable.
        
        Args:
            key: Environment variable name
            default: Default value if key not found
            
        Returns:
            Boolean value
        """
        value = self.get(key, str(default)).lower()
        return value in ('true', '1', 'yes', 'on')
    
    def get_int(self, key: str, default: int = 0) -> int:
        """
        Get integer environment variable.
        
        Args:
            key: Environment variable name
            default: Default value if key not found
            
        Returns:
            Integer value
        """
        try:
            return int(self.get(key, str(default)))
        except ValueError:
            return default
    
    def get_float(self, key: str, default: float = 0.0) -> float:
        """
        Get float environment variable.
        
        Args:
            key: Environment variable name
            default: Default value if key not found
            
        Returns:
            Float value
        """
        try:
            return float(self.get(key, str(default)))
        except ValueError:
            return default
    
    def get_all(self) -> Dict[str, str]:
        """
        Get all environment variables.
        
        Returns:
            Dictionary of all environment variables
        """
        return dict(os.environ)
    
    def validate_required(self, required_keys: list) -> None:
        """
        Validate that required environment variables are set.
        
        Args:
            required_keys: List of required environment variable names
            
        Raises:
            ValueError: If any required key is missing
        """
        missing_keys = [key for key in required_keys if not self.get(key)]
        if missing_keys:
            raise ValueError(f"Missing required environment variables: {missing_keys}")

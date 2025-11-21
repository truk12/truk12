"""
Test configuration management.
"""

import unittest
import tempfile
import os
import yaml
from pathlib import Path

from src.config import ConfigManager, EnvironmentConfig


class TestEnvironmentConfig(unittest.TestCase):
    """Test environment configuration."""
    
    def setUp(self):
        """Set up test environment."""
        self.temp_dir = tempfile.mkdtemp()
        self.env_file = os.path.join(self.temp_dir, '.env')
        
        # Create test .env file
        with open(self.env_file, 'w') as f:
            f.write("TEST_VAR=test_value\n")
            f.write("TEST_NUMBER=42\n")
            f.write("TEST_BOOL=true\n")
    
    def tearDown(self):
        """Clean up test environment."""
        import shutil
        shutil.rmtree(self.temp_dir)
    
    def test_get_string(self):
        """Test getting string environment variable."""
        env_config = EnvironmentConfig(self.env_file)
        self.assertEqual(env_config.get('TEST_VAR'), 'test_value')
        self.assertEqual(env_config.get('MISSING_VAR', 'default'), 'default')
    
    def test_get_int(self):
        """Test getting integer environment variable."""
        env_config = EnvironmentConfig(self.env_file)
        self.assertEqual(env_config.get_int('TEST_NUMBER'), 42)
        self.assertEqual(env_config.get_int('MISSING_NUMBER', 10), 10)
    
    def test_get_bool(self):
        """Test getting boolean environment variable."""
        env_config = EnvironmentConfig(self.env_file)
        self.assertTrue(env_config.get_bool('TEST_BOOL'))
        self.assertFalse(env_config.get_bool('MISSING_BOOL', False))


class TestConfigManager(unittest.TestCase):
    """Test configuration manager."""
    
    def setUp(self):
        """Set up test configuration."""
        self.temp_dir = tempfile.mkdtemp()
        self.config_dir = os.path.join(self.temp_dir, 'config')
        os.makedirs(self.config_dir)
        
        self.env_file = os.path.join(self.temp_dir, '.env')
        self.config_file = os.path.join(self.config_dir, 'config.yaml')
        
        # Create test .env file
        with open(self.env_file, 'w') as f:
            f.write("ACCOUNT_USERNAME=test_user\n")
            f.write("ACCOUNT_PASSWORD=test_pass\n")
        
        # Create test config file
        config_data = {
            'automation': {
                'enabled': True,
                'max_concurrent_tasks': 5
            },
            'account': {
                'username': '${ACCOUNT_USERNAME}',
                'password': '${ACCOUNT_PASSWORD}'
            },
            'colonies': [
                {
                    'id': 'test_colony',
                    'name': 'Test Colony',
                    'priority': 1
                }
            ]
        }
        
        with open(self.config_file, 'w') as f:
            yaml.dump(config_data, f)
    
    def tearDown(self):
        """Clean up test configuration."""
        import shutil
        shutil.rmtree(self.temp_dir)
    
    def test_load_config(self):
        """Test loading configuration."""
        config_manager = ConfigManager(self.config_file, self.env_file)
        
        self.assertTrue(config_manager.is_automation_enabled())
        self.assertEqual(config_manager.get_max_concurrent_tasks(), 5)
    
    def test_env_substitution(self):
        """Test environment variable substitution."""
        config_manager = ConfigManager(self.config_file, self.env_file)
        
        account_config = config_manager.get_account_config()
        self.assertEqual(account_config['username'], 'test_user')
        self.assertEqual(account_config['password'], 'test_pass')
    
    def test_get_colonies(self):
        """Test getting colonies configuration."""
        config_manager = ConfigManager(self.config_file, self.env_file)
        
        colonies = config_manager.get_colonies()
        self.assertEqual(len(colonies), 1)
        self.assertEqual(colonies[0]['id'], 'test_colony')
    
    def test_dot_notation(self):
        """Test getting configuration values with dot notation."""
        config_manager = ConfigManager(self.config_file, self.env_file)
        
        self.assertEqual(config_manager.get('automation.enabled'), True)
        self.assertEqual(config_manager.get('automation.max_concurrent_tasks'), 5)
        self.assertEqual(config_manager.get('missing.key', 'default'), 'default')


if __name__ == '__main__':
    unittest.main()

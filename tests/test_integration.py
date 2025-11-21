"""
Integration tests for the automation system.
"""

import unittest
import tempfile
import os
import time
import yaml
from pathlib import Path

from src.main import AutomationSystem


class TestIntegration(unittest.TestCase):
    """Integration tests for the complete system."""
    
    def setUp(self):
        """Set up test environment."""
        self.temp_dir = tempfile.mkdtemp()
        
        # Create test config directory
        config_dir = os.path.join(self.temp_dir, 'config')
        os.makedirs(config_dir)
        
        # Create test .env file
        self.env_file = os.path.join(self.temp_dir, '.env')
        with open(self.env_file, 'w') as f:
            f.write("ACCOUNT_USERNAME=test_user\n")
            f.write("ACCOUNT_PASSWORD=test_pass\n")
            f.write("SCHEDULER_ENABLED=true\n")
            f.write("LOG_LEVEL=INFO\n")
        
        # Create minimal test config
        self.config_file = os.path.join(config_dir, 'config.yaml')
        config_data = {
            'automation': {
                'enabled': True,
                'max_concurrent_tasks': 2
            },
            'account': {
                'username': '${ACCOUNT_USERNAME}',
                'password': '${ACCOUNT_PASSWORD}'
            },
            'colonies': [
                {
                    'id': 'test_colony',
                    'name': 'Test Colony',
                    'priority': 1,
                    'auto_upgrade': True,
                    'auto_build': True
                }
            ],
            'build_priorities': [],
            'upgrade_priorities': [],
            'scheduler': {
                'enabled': True,
                'interval_seconds': 5,
                'max_retries': 2,
                'tasks': [
                    {
                        'name': 'resource_refresh',
                        'schedule': '*/1 * * * *',  # Every minute for testing
                        'enabled': True
                    }
                ]
            },
            'logging': {
                'level': 'INFO',
                'format': '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
                'file': os.path.join(self.temp_dir, 'test.log')
            },
            'metrics': {
                'enabled': True,
                'collection_interval': 10
            },
            'controls': {
                'pause_resume_file': os.path.join(self.temp_dir, '.test_control'),
                'status_file': os.path.join(self.temp_dir, '.test_status')
            }
        }
        
        with open(self.config_file, 'w') as f:
            yaml.dump(config_data, f)
    
    def tearDown(self):
        """Clean up test environment."""
        import shutil
        shutil.rmtree(self.temp_dir)
    
    def test_system_initialization(self):
        """Test system initialization."""
        system = AutomationSystem(self.config_file, self.env_file)
        
        # Check that components are initialized
        self.assertIsNotNone(system.config_manager)
        self.assertIsNotNone(system.control_manager)
        self.assertIsNotNone(system.status_manager)
        self.assertIsNotNone(system.metrics_collector)
        self.assertIsNotNone(system.performance_monitor)
        self.assertIsNotNone(system.automation_loop)
        
        # Check initial state
        self.assertFalse(system.is_running)
    
    def test_system_start_stop(self):
        """Test system start and stop."""
        system = AutomationSystem(self.config_file, self.env_file)
        
        # Start system
        system.start()
        self.assertTrue(system.is_running)
        
        # Wait a moment for initialization
        time.sleep(1)
        
        # Stop system
        system.stop()
        self.assertFalse(system.is_running)
    
    def test_configuration_loading(self):
        """Test configuration loading."""
        system = AutomationSystem(self.config_file, self.env_file)
        
        # Test configuration values
        self.assertTrue(system.config_manager.is_automation_enabled())
        self.assertEqual(system.config_manager.get_max_concurrent_tasks(), 2)
        
        colonies = system.config_manager.get_colonies()
        self.assertEqual(len(colonies), 1)
        self.assertEqual(colonies[0]['id'], 'test_colony')
    
    def test_control_functionality(self):
        """Test pause/resume controls."""
        system = AutomationSystem(self.config_file, self.env_file)
        
        # Test initial state
        self.assertFalse(system.control_manager.is_system_paused())
        
        # Test pause
        result = system.control_manager.pause("Test pause")
        self.assertTrue(result)
        self.assertTrue(system.control_manager.is_system_paused())
        
        # Test resume
        result = system.control_manager.resume()
        self.assertTrue(result)
        self.assertFalse(system.control_manager.is_system_paused())
    
    def test_status_reporting(self):
        """Test status reporting."""
        system = AutomationSystem(self.config_file, self.env_file)
        
        # Get status
        status = system.get_status()
        
        # Check status structure
        self.assertIn('system', status)
        self.assertIn('automation', status)
        self.assertIn('control', status)
        self.assertIn('health', status)
        self.assertIn('loop', status)
        
        # Check system status
        self.assertEqual(status['system']['version'], '1.0.0')
    
    def test_metrics_collection(self):
        """Test metrics collection."""
        system = AutomationSystem(self.config_file, self.env_file)
        
        # Start metrics collection
        system.metrics_collector.start_collection()
        
        # Wait a moment for metrics collection
        time.sleep(2)
        
        # Get metrics
        metrics = system.metrics_collector.get_metrics()
        
        # Check metrics structure
        self.assertIn('system', metrics)
        self.assertIn('tasks', metrics)
        self.assertIn('performance', metrics)
        self.assertIn('errors', metrics)
        
        # Stop metrics collection
        system.metrics_collector.stop_collection()


if __name__ == '__main__':
    unittest.main()

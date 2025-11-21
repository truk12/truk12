"""
Test control components.
"""

import unittest
import tempfile
import os
import json
import time
from pathlib import Path

from src.controls import ControlManager, StatusManager


class TestControlManager(unittest.TestCase):
    """Test control manager."""
    
    def setUp(self):
        """Set up test control manager."""
        self.temp_dir = tempfile.mkdtemp()
        self.control_file = os.path.join(self.temp_dir, '.automation_control')
        self.control_manager = ControlManager(self.control_file)
    
    def tearDown(self):
        """Clean up test control manager."""
        import shutil
        shutil.rmtree(self.temp_dir)
    
    def test_initial_state(self):
        """Test initial control state."""
        self.assertFalse(self.control_manager.is_system_paused())
        self.assertIsNone(self.control_manager.pause_reason)
        self.assertIsNone(self.control_manager.pause_timestamp)
    
    def test_pause(self):
        """Test pausing the system."""
        result = self.control_manager.pause("Test pause")
        
        self.assertTrue(result)
        self.assertTrue(self.control_manager.is_system_paused())
        self.assertEqual(self.control_manager.pause_reason, "Test pause")
        self.assertIsNotNone(self.control_manager.pause_timestamp)
        
        # Check control file was created
        self.assertTrue(os.path.exists(self.control_file))
    
    def test_pause_already_paused(self):
        """Test pausing when already paused."""
        self.control_manager.pause("First pause")
        result = self.control_manager.pause("Second pause")
        
        self.assertFalse(result)
        self.assertEqual(self.control_manager.pause_reason, "First pause")
    
    def test_resume(self):
        """Test resuming the system."""
        self.control_manager.pause("Test pause")
        result = self.control_manager.resume()
        
        self.assertTrue(result)
        self.assertFalse(self.control_manager.is_system_paused())
        self.assertIsNone(self.control_manager.pause_reason)
        self.assertIsNone(self.control_manager.pause_timestamp)
    
    def test_resume_not_paused(self):
        """Test resuming when not paused."""
        result = self.control_manager.resume()
        
        self.assertFalse(result)
    
    def test_toggle(self):
        """Test toggle functionality."""
        # Toggle to paused
        result = self.control_manager.toggle()
        self.assertTrue(result)
        self.assertTrue(self.control_manager.is_system_paused())
        
        # Toggle to resumed
        result = self.control_manager.toggle()
        self.assertFalse(result)
        self.assertFalse(self.control_manager.is_system_paused())
    
    def test_command_file(self):
        """Test command file processing."""
        # Create pause command file
        self.control_manager.create_pause_command_file("pause", "Command file test")
        
        # Process command file
        result = self.control_manager.process_command_file()
        
        self.assertTrue(result)
        self.assertTrue(self.control_manager.is_system_paused())
        self.assertEqual(self.control_manager.pause_reason, "Command file test")
    
    def test_get_pause_info(self):
        """Test getting pause information."""
        info = self.control_manager.get_pause_info()
        
        self.assertFalse(info['paused'])
        self.assertIsNone(info['reason'])
        self.assertIsNone(info['timestamp'])
        
        # Pause and check info
        self.control_manager.pause("Test pause")
        info = self.control_manager.get_pause_info()
        
        self.assertTrue(info['paused'])
        self.assertEqual(info['reason'], "Test pause")
        self.assertIsNotNone(info['timestamp'])
        self.assertIn('duration_seconds', info)


class TestStatusManager(unittest.TestCase):
    """Test status manager."""
    
    def setUp(self):
        """Set up test status manager."""
        self.temp_dir = tempfile.mkdtemp()
        self.status_file = os.path.join(self.temp_dir, '.automation_status')
        self.status_manager = StatusManager(self.status_file)
    
    def tearDown(self):
        """Clean up test status manager."""
        import shutil
        shutil.rmtree(self.temp_dir)
    
    def test_initial_status(self):
        """Test initial status."""
        status = self.status_manager.get_status()
        
        self.assertIn('system', status)
        self.assertIn('automation', status)
        self.assertIn('scheduler', status)
        self.assertIn('resources', status)
        self.assertIn('performance', status)
        self.assertIn('health', status)
    
    def test_update_system_status(self):
        """Test updating system status."""
        self.status_manager.update_system_status(
            started_at="2023-01-01T00:00:00",
            version="1.0.0"
        )
        
        system_info = self.status_manager.get_system_info()
        self.assertEqual(system_info['started_at'], "2023-01-01T00:00:00")
        self.assertEqual(system_info['version'], "1.0.0")
    
    def test_update_automation_status(self):
        """Test updating automation status."""
        self.status_manager.update_automation_status(
            enabled=True,
            paused=False,
            total_cycles=10
        )
        
        automation_info = self.status_manager.get_automation_info()
        self.assertTrue(automation_info['enabled'])
        self.assertFalse(automation_info['paused'])
        self.assertEqual(automation_info['total_cycles'], 10)
    
    def test_record_cycle(self):
        """Test recording automation cycles."""
        initial_cycles = self.status_manager.get_automation_info()['total_cycles']
        
        self.status_manager.record_cycle()
        
        new_cycles = self.status_manager.get_automation_info()['total_cycles']
        self.assertEqual(new_cycles, initial_cycles + 1)
        self.assertIsNotNone(self.status_manager.get_automation_info()['last_cycle'])
    
    def test_record_error(self):
        """Test recording errors."""
        initial_errors = self.status_manager.get_automation_info()['errors']
        
        self.status_manager.record_error("test_error", "Test error message")
        
        new_errors = self.status_manager.get_automation_info()['errors']
        self.assertEqual(new_errors, initial_errors + 1)
        
        health_info = self.status_manager.get_health_info()
        self.assertIn("test_error: Test error message", health_info['issues'])
    
    def test_clear_errors(self):
        """Test clearing errors."""
        self.status_manager.record_error("test_error", "Test error message")
        self.status_manager.clear_errors()
        
        automation_info = self.status_manager.get_automation_info()
        health_info = self.status_manager.get_health_info()
        
        self.assertEqual(automation_info['errors'], 0)
        self.assertEqual(len(health_info['issues']), 0)
    
    def test_health_status(self):
        """Test health status updates."""
        # Test healthy status
        self.status_manager.update_health_status('healthy', [])
        self.assertTrue(self.status_manager.is_healthy())
        
        # Test warning status
        self.status_manager.update_health_status('warning', ['Test issue'])
        self.assertFalse(self.status_manager.is_healthy())
        
        health_info = self.status_manager.get_health_info()
        self.assertEqual(health_info['status'], 'warning')
        self.assertEqual(health_info['issues'], ['Test issue'])
    
    def test_uptime_string(self):
        """Test uptime string formatting."""
        # Test different uptime values
        self.status_manager.update_system_status(started_at="2023-01-01T00:00:00")
        
        # This will show current uptime, so just check format
        uptime = self.status_manager.get_uptime_string()
        self.assertIsInstance(uptime, str)
        self.assertRegex(uptime, r'^\d+[smhd]$')
    
    def test_status_report(self):
        """Test status report generation."""
        self.status_manager.update_system_status(version="1.0.0")
        self.status_manager.update_automation_status(enabled=True, total_cycles=5)
        
        report = self.status_manager.create_status_report()
        
        self.assertIn("Automation System Status Report", report)
        self.assertIn("Version: 1.0.0", report)
        self.assertIn("Total Cycles: 5", report)
        self.assertIn("Enabled: True", report)


if __name__ == '__main__':
    unittest.main()

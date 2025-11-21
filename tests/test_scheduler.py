"""
Test scheduler components.
"""

import unittest
import time
from unittest.mock import Mock, patch

from src.scheduler import Task, TaskStatus, TaskPriority, TaskScheduler


class TestTask(unittest.TestCase):
    """Test task functionality."""
    
    def test_task_creation(self):
        """Test task creation."""
        def dummy_func():
            return "test"
        
        task = Task(name="test_task", function=dummy_func)
        
        self.assertEqual(task.name, "test_task")
        self.assertEqual(task.status, TaskStatus.PENDING)
        self.assertEqual(task.priority, TaskPriority.NORMAL)
        self.assertIsNotNone(task.task_id)
        self.assertIsNotNone(task.created_at)
    
    def test_task_lifecycle(self):
        """Test task lifecycle."""
        def dummy_func():
            return "test"
        
        task = Task(name="test_task", function=dummy_func)
        
        # Start task
        task.start()
        self.assertEqual(task.status, TaskStatus.RUNNING)
        self.assertIsNotNone(task.started_at)
        
        # Complete task
        task.complete("result")
        self.assertEqual(task.status, TaskStatus.COMPLETED)
        self.assertEqual(task.result, "result")
        self.assertIsNotNone(task.completed_at)
        
        # Test duration
        duration = task.duration()
        self.assertIsNotNone(duration)
        self.assertGreaterEqual(duration, 0)
    
    def test_task_retry(self):
        """Test task retry logic."""
        def dummy_func():
            raise Exception("Test error")
        
        task = Task(name="test_task", function=dummy_func, max_retries=3)
        
        # Fail task
        task.fail("Test error")
        self.assertEqual(task.status, TaskStatus.FAILED)
        self.assertEqual(task.error, "Test error")
        
        # Test retry capability
        self.assertTrue(task.can_retry())
        
        # Retry task
        task.retry()
        self.assertEqual(task.status, TaskStatus.RETRYING)
        self.assertEqual(task.retry_count, 1)
        self.assertIsNone(task.started_at)
        self.assertIsNone(task.error)
        
        # Test max retries
        task.retry_count = 3
        self.assertFalse(task.can_retry())


class TestTaskScheduler(unittest.TestCase):
    """Test task scheduler."""
    
    def setUp(self):
        """Set up test scheduler."""
        self.scheduler = TaskScheduler(max_workers=2)
    
    def tearDown(self):
        """Clean up test scheduler."""
        self.scheduler.stop()
    
    def test_add_task(self):
        """Test adding tasks to scheduler."""
        def dummy_func():
            return "test"
        
        task = Task(name="test_task", function=dummy_func)
        task_id = self.scheduler.add_task(task)
        
        self.assertEqual(task_id, task.task_id)
        self.assertIn(task_id, self.scheduler.tasks)
        self.assertIn(task, self.scheduler.task_queue)
        self.assertEqual(self.scheduler.stats['total_tasks'], 1)
    
    def test_remove_task(self):
        """Test removing tasks from scheduler."""
        def dummy_func():
            return "test"
        
        task = Task(name="test_task", function=dummy_func)
        task_id = self.scheduler.add_task(task)
        
        # Remove task
        result = self.scheduler.remove_task(task_id)
        
        self.assertTrue(result)
        self.assertNotIn(task_id, self.scheduler.tasks)
        self.assertNotIn(task, self.scheduler.task_queue)
        self.assertEqual(task.status, TaskStatus.CANCELLED)
    
    def test_pause_resume(self):
        """Test pause/resume functionality."""
        self.assertFalse(self.scheduler.is_paused)
        
        # Pause scheduler
        self.scheduler.pause()
        self.assertTrue(self.scheduler.is_paused)
        
        # Resume scheduler
        self.scheduler.resume()
        self.assertFalse(self.scheduler.is_paused)
    
    def test_task_execution(self):
        """Test task execution."""
        def dummy_func():
            return "test_result"
        
        task = Task(name="test_task", function=dummy_func)
        self.scheduler.add_task(task)
        
        # Start scheduler
        self.scheduler.start()
        
        # Wait for task to complete
        time.sleep(2)
        
        # Check task status
        updated_task = self.scheduler.get_task(task.task_id)
        self.assertEqual(updated_task.status, TaskStatus.COMPLETED)
        self.assertEqual(updated_task.result, "test_result")
        self.assertEqual(self.scheduler.stats['completed_tasks'], 1)
    
    def test_task_failure(self):
        """Test task failure handling."""
        def failing_func():
            raise Exception("Test error")
        
        task = Task(name="failing_task", function=failing_func, max_retries=1)
        self.scheduler.add_task(task)
        
        # Start scheduler
        self.scheduler.start()
        
        # Wait for task to fail
        time.sleep(2)
        
        # Check task status
        updated_task = self.scheduler.get_task(task.task_id)
        self.assertEqual(updated_task.status, TaskStatus.FAILED)
        self.assertEqual(updated_task.error, "Test error")
        self.assertEqual(self.scheduler.stats['failed_tasks'], 1)
    
    def test_get_tasks_by_status(self):
        """Test getting tasks by status."""
        def dummy_func():
            return "test"
        
        # Add tasks with different statuses
        task1 = Task(name="task1", function=dummy_func)
        task2 = Task(name="task2", function=dummy_func)
        
        self.scheduler.add_task(task1)
        self.scheduler.add_task(task2)
        
        # Cancel one task
        task2.cancel()
        
        # Get tasks by status
        pending_tasks = self.scheduler.get_tasks_by_status(TaskStatus.PENDING)
        cancelled_tasks = self.scheduler.get_tasks_by_status(TaskStatus.CANCELLED)
        
        self.assertEqual(len(pending_tasks), 1)
        self.assertEqual(len(cancelled_tasks), 1)
        self.assertEqual(pending_tasks[0].name, "task1")
        self.assertEqual(cancelled_tasks[0].name, "task2")
    
    def test_queue_status(self):
        """Test queue status reporting."""
        def dummy_func():
            return "test"
        
        # Add tasks
        for i in range(3):
            task = Task(name=f"task{i}", function=dummy_func)
            self.scheduler.add_task(task)
        
        status = self.scheduler.get_queue_status()
        
        self.assertEqual(status['queued_tasks'], 3)
        self.assertEqual(status['running_tasks'], 0)
        self.assertEqual(status['total_tasks'], 3)


if __name__ == '__main__':
    unittest.main()

"""
Task scheduler for automation system.
"""

import asyncio
import logging
import threading
import time
from src.log_utils import get_logger
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Callable
from concurrent.futures import ThreadPoolExecutor, Future
import schedule

from .task import Task, TaskStatus, TaskPriority


class TaskScheduler:
    """Task scheduler with pause/resume controls and concurrent execution."""
    
    def __init__(self, max_workers: int = 3, logger: Optional[logging.Logger] = None):
        """
        Initialize task scheduler.
        
        Args:
            max_workers: Maximum number of concurrent workers
            logger: Logger instance
        """
        self.max_workers = max_workers
        self.logger = logger or get_logger(__name__)
        
        # Task management
        self.tasks: Dict[str, Task] = {}
        self.task_queue: List[Task] = []
        self.running_tasks: Dict[str, Future] = {}
        
        # Execution control
        self.is_paused = False
        self.is_running = False
        self.executor = ThreadPoolExecutor(max_workers=max_workers)
        self.scheduler_thread: Optional[threading.Thread] = None
        
        # Statistics
        self.stats = {
            'total_tasks': 0,
            'completed_tasks': 0,
            'failed_tasks': 0,
            'cancelled_tasks': 0,
            'running_tasks': 0
        }
    
    def add_task(self, task: Task) -> str:
        """
        Add a task to the scheduler.
        
        Args:
            task: Task to add
            
        Returns:
            Task ID
        """
        self.tasks[task.task_id] = task
        self.task_queue.append(task)
        self.stats['total_tasks'] += 1
        
        self.logger.info(f"Added task {task.task_id} ({task.name}) to scheduler")
        return task.task_id
    
    def remove_task(self, task_id: str) -> bool:
        """
        Remove a task from the scheduler.
        
        Args:
            task_id: Task ID to remove
            
        Returns:
            True if task was removed, False if not found
        """
        if task_id in self.tasks:
            task = self.tasks[task_id]
            
            # Cancel if running
            if task_id in self.running_tasks:
                self.running_tasks[task_id].cancel()
                del self.running_tasks[task_id]
                self.stats['running_tasks'] -= 1
            
            # Cancel task
            task.cancel()
            self.stats['cancelled_tasks'] += 1
            
            # Remove from queue
            if task in self.task_queue:
                self.task_queue.remove(task)
            
            del self.tasks[task_id]
            self.logger.info(f"Removed task {task_id} from scheduler")
            return True
        
        return False
    
    def get_task(self, task_id: str) -> Optional[Task]:
        """
        Get a task by ID.
        
        Args:
            task_id: Task ID
            
        Returns:
            Task instance or None if not found
        """
        return self.tasks.get(task_id)
    
    def get_tasks_by_status(self, status: TaskStatus) -> List[Task]:
        """
        Get tasks by status.
        
        Args:
            status: Task status to filter by
            
        Returns:
            List of tasks with specified status
        """
        return [task for task in self.tasks.values() if task.status == status]
    
    def pause(self) -> None:
        """Pause the scheduler."""
        self.is_paused = True
        self.logger.info("Scheduler paused")
    
    def resume(self) -> None:
        """Resume the scheduler."""
        self.is_paused = False
        self.logger.info("Scheduler resumed")
    
    def stop(self) -> None:
        """Stop the scheduler."""
        self.is_running = False
        
        # Cancel all running tasks
        for task_id, future in self.running_tasks.items():
            future.cancel()
            task = self.tasks.get(task_id)
            if task:
                task.cancel()
        
        self.running_tasks.clear()
        self.executor.shutdown(wait=True)
        
        if self.scheduler_thread and self.scheduler_thread.is_alive():
            self.scheduler_thread.join(timeout=5)
        
        self.logger.info("Scheduler stopped")
    
    def _execute_task(self, task: Task) -> None:
        """
        Execute a task.
        
        Args:
            task: Task to execute
        """
        if self.is_paused:
            return
        
        try:
            task.start()
            self.stats['running_tasks'] += 1
            self.logger.info(f"Starting task {task.task_id} ({task.name})")
            
            # Execute the task function
            if asyncio.iscoroutinefunction(task.function):
                # Handle async functions
                loop = asyncio.new_event_loop()
                asyncio.set_event_loop(loop)
                try:
                    result = loop.run_until_complete(task.function())
                finally:
                    loop.close()
            else:
                # Handle sync functions
                result = task.function()
            
            task.complete(result)
            self.stats['completed_tasks'] += 1
            self.logger.info(f"Completed task {task.task_id} ({task.name})")
            
        except Exception as e:
            error_msg = str(e)
            task.fail(error_msg)
            self.logger.error(f"Task {task.task_id} ({task.name}) failed: {error_msg}")
            
            # Retry logic
            if task.can_retry():
                task.retry()
                self.logger.info(f"Retrying task {task.task_id} (attempt {task.retry_count + 1})")
                self.task_queue.append(task)
            else:
                self.stats['failed_tasks'] += 1
        
        finally:
            self.stats['running_tasks'] -= 1
            if task.task_id in self.running_tasks:
                del self.running_tasks[task.task_id]
    
    def _process_queue(self) -> None:
        """Process the task queue."""
        # Sort queue by priority
        self.task_queue.sort(key=lambda t: t.priority.value, reverse=True)
        
        # Execute tasks while we have capacity
        while (len(self.running_tasks) < self.max_workers and 
               self.task_queue and 
               not self.is_paused):
            
            task = self.task_queue.pop(0)
            if task.status == TaskStatus.PENDING:
                future = self.executor.submit(self._execute_task, task)
                self.running_tasks[task.task_id] = future
    
    def _scheduler_loop(self) -> None:
        """Main scheduler loop."""
        self.logger.info("Scheduler started")
        
        while self.is_running:
            try:
                if not self.is_paused:
                    self._process_queue()
                
                # Clean up completed futures
                completed_tasks = []
                for task_id, future in self.running_tasks.items():
                    if future.done():
                        completed_tasks.append(task_id)
                
                for task_id in completed_tasks:
                    del self.running_tasks[task_id]
                
                time.sleep(1)  # Small delay to prevent busy waiting
                
            except Exception as e:
                self.logger.error(f"Scheduler loop error: {e}")
                time.sleep(5)  # Wait before retrying
        
        self.logger.info("Scheduler loop ended")
    
    def start(self) -> None:
        """Start the scheduler."""
        if self.is_running:
            return
        
        self.is_running = True
        self.scheduler_thread = threading.Thread(target=self._scheduler_loop, daemon=True)
        self.scheduler_thread.start()
    
    def get_stats(self) -> Dict[str, int]:
        """
        Get scheduler statistics.
        
        Returns:
            Dictionary with scheduler statistics
        """
        return self.stats.copy()
    
    def get_queue_status(self) -> Dict[str, int]:
        """
        Get queue status.
        
        Returns:
            Dictionary with queue information
        """
        return {
            'queued_tasks': len(self.task_queue),
            'running_tasks': len(self.running_tasks),
            'total_tasks': len(self.tasks)
        }

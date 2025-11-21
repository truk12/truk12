"""
Main automation loop that coordinates resource refresh, planning, and action dispatch.
"""

import time
import logging
import threading
from datetime import datetime
from typing import Dict, List, Any, Optional
from croniter import croniter

from .task import Task, TaskPriority, TaskStatus
from .task_scheduler import TaskScheduler
from src.config.config_manager import ConfigManager
from src.log_utils import get_logger


class AutomationLoop:
    """Main automation loop with cron-based scheduling."""
    
    def __init__(self, config_manager: ConfigManager, logger: Optional[logging.Logger] = None):
        """
        Initialize automation loop.
        
        Args:
            config_manager: Configuration manager instance
            logger: Logger instance
        """
        self.config_manager = config_manager
        self.logger = logger or get_logger(__name__)
        
        # Scheduler
        max_workers = config_manager.get_max_concurrent_tasks()
        self.scheduler = TaskScheduler(max_workers=max_workers, logger=self.logger)
        
        # Automation control
        self.is_running = False
        self.is_paused = False
        self.loop_thread: Optional[threading.Thread] = None
        
        # Task schedules from config
        self.task_schedules = {}
        self._load_task_schedules()
        
        # Metrics
        self.metrics = {
            'last_resource_refresh': None,
            'last_planner_decision': None,
            'last_action_dispatch': None,
            'total_cycles': 0,
            'errors': 0
        }
    
    def _load_task_schedules(self) -> None:
        """Load task schedules from configuration."""
        schedules = self.config_manager.get_task_schedules()
        for task_config in schedules:
            if task_config.get('enabled', True):
                self.task_schedules[task_config['name']] = {
                    'schedule': task_config['schedule'],
                    'last_run': None,
                    'next_run': self._get_next_run_time(task_config['schedule'])
                }
    
    def _get_next_run_time(self, cron_expression: str) -> datetime:
        """
        Get next run time from cron expression.
        
        Args:
            cron_expression: Cron expression
            
        Returns:
            Next run datetime
        """
        cron = croniter(cron_expression, datetime.now())
        return cron.get_next(datetime)
    
    def _should_run_task(self, task_name: str) -> bool:
        """
        Check if a task should run based on its schedule.
        
        Args:
            task_name: Name of the task
            
        Returns:
            True if task should run
        """
        if task_name not in self.task_schedules:
            return False
        
        schedule_info = self.task_schedules[task_name]
        now = datetime.now()
        
        return now >= schedule_info['next_run']
    
    def _update_task_schedule(self, task_name: str) -> None:
        """
        Update task schedule after execution.
        
        Args:
            task_name: Name of the task
        """
        if task_name in self.task_schedules:
            schedule_info = self.task_schedules[task_name]
            schedule_info['last_run'] = datetime.now()
            schedule_info['next_run'] = self._get_next_run_time(schedule_info['schedule'])
    
    def _resource_refresh_task(self) -> Dict[str, Any]:
        """
        Refresh resources for all colonies.
        
        Returns:
            Resource refresh results
        """
        self.logger.info("Starting resource refresh")
        
        try:
            colonies = self.config_manager.get_colonies()
            results = []
            
            for colony in colonies:
                colony_id = colony['id']
                colony_name = colony['name']
                
                # Simulate resource refresh
                self.logger.debug(f"Refreshing resources for {colony_name} ({colony_id})")
                
                # In a real implementation, this would call the game API
                result = {
                    'colony_id': colony_id,
                    'colony_name': colony_name,
                    'timestamp': datetime.now().isoformat(),
                    'resources': {
                        'energy': 8500,
                        'minerals': 4200,
                        'food': 2800
                    },
                    'success': True
                }
                results.append(result)
            
            self.metrics['last_resource_refresh'] = datetime.now()
            self.logger.info(f"Resource refresh completed for {len(results)} colonies")
            
            return {
                'task': 'resource_refresh',
                'results': results,
                'timestamp': datetime.now().isoformat()
            }
            
        except Exception as e:
            self.logger.error(f"Resource refresh failed: {e}")
            self.metrics['errors'] += 1
            raise
    
    def _planner_decision_task(self) -> Dict[str, Any]:
        """
        Run planner to make upgrade/build decisions.
        
        Returns:
            Planner decision results
        """
        self.logger.info("Starting planner decision")
        
        try:
            colonies = self.config_manager.get_colonies()
            build_priorities = self.config_manager.get_build_priorities()
            upgrade_priorities = self.config_manager.get_upgrade_priorities()
            
            decisions = []
            
            for colony in colonies:
                if not colony.get('auto_upgrade', False) and not colony.get('auto_build', False):
                    continue
                
                colony_id = colony['id']
                colony_name = colony['name']
                
                # Simulate planning logic
                self.logger.debug(f"Planning for {colony_name} ({colony_id})")
                
                # In a real implementation, this would analyze resources and make decisions
                decision = {
                    'colony_id': colony_id,
                    'colony_name': colony_name,
                    'timestamp': datetime.now().isoformat(),
                    'build_actions': [
                        {
                            'type': 'energy_generator',
                            'action': 'build',
                            'priority': 1,
                            'estimated_cost': {'energy': 500, 'minerals': 200}
                        }
                    ],
                    'upgrade_actions': [
                        {
                            'type': 'mineral_extractor',
                            'action': 'upgrade',
                            'from_level': 3,
                            'to_level': 4,
                            'estimated_cost': {'energy': 1000, 'minerals': 500}
                        }
                    ],
                    'success': True
                }
                decisions.append(decision)
            
            self.metrics['last_planner_decision'] = datetime.now()
            self.logger.info(f"Planner decisions completed for {len(decisions)} colonies")
            
            return {
                'task': 'planner_decision',
                'decisions': decisions,
                'timestamp': datetime.now().isoformat()
            }
            
        except Exception as e:
            self.logger.error(f"Planner decision failed: {e}")
            self.metrics['errors'] += 1
            raise
    
    def _dispatch_actions_task(self) -> Dict[str, Any]:
        """
        Dispatch queued actions to the game.
        
        Returns:
            Action dispatch results
        """
        self.logger.info("Starting action dispatch")
        
        try:
            # In a real implementation, this would process an action queue
            # For now, we'll simulate dispatching actions
            
            dispatched_actions = [
                {
                    'action_id': 'action_001',
                    'type': 'build',
                    'target': 'energy_generator',
                    'colony_id': 'colony_001',
                    'status': 'dispatched',
                    'timestamp': datetime.now().isoformat()
                },
                {
                    'action_id': 'action_002',
                    'type': 'upgrade',
                    'target': 'mineral_extractor',
                    'colony_id': 'colony_002',
                    'status': 'dispatched',
                    'timestamp': datetime.now().isoformat()
                }
            ]
            
            self.metrics['last_action_dispatch'] = datetime.now()
            self.logger.info(f"Dispatched {len(dispatched_actions)} actions")
            
            return {
                'task': 'dispatch_actions',
                'actions': dispatched_actions,
                'timestamp': datetime.now().isoformat()
            }
            
        except Exception as e:
            self.logger.error(f"Action dispatch failed: {e}")
            self.metrics['errors'] += 1
            raise
    
    def _cleanup_task(self) -> Dict[str, Any]:
        """
        Perform cleanup operations.
        
        Returns:
            Cleanup results
        """
        self.logger.info("Starting cleanup")
        
        try:
            # Clean up old logs, temporary files, etc.
            # In a real implementation, this would handle actual cleanup
            
            cleanup_stats = {
                'old_logs_removed': 5,
                'temp_files_cleared': 12,
                'memory_freed_mb': 25
            }
            
            self.logger.info(f"Cleanup completed: {cleanup_stats}")
            
            return {
                'task': 'cleanup',
                'stats': cleanup_stats,
                'timestamp': datetime.now().isoformat()
            }
            
        except Exception as e:
            self.logger.error(f"Cleanup failed: {e}")
            self.metrics['errors'] += 1
            raise
    
    def _create_and_schedule_task(self, task_name: str, task_function: callable) -> None:
        """
        Create and schedule a task.
        
        Args:
            task_name: Name of the task
            task_function: Function to execute
        """
        task = Task(
            name=task_name,
            function=task_function,
            priority=TaskPriority.NORMAL,
            max_retries=3
        )
        
        self.scheduler.add_task(task)
        self._update_task_schedule(task_name)
    
    def _automation_loop(self) -> None:
        """Main automation loop."""
        self.logger.info("Automation loop started")
        
        while self.is_running:
            try:
                if not self.is_paused:
                    # Check and schedule tasks based on cron schedules
                    if self._should_run_task('resource_refresh'):
                        self._create_and_schedule_task('resource_refresh', self._resource_refresh_task)
                    
                    if self._should_run_task('planner_decision'):
                        self._create_and_schedule_task('planner_decision', self._planner_decision_task)
                    
                    if self._should_run_task('dispatch_actions'):
                        self._create_and_schedule_task('dispatch_actions', self._dispatch_actions_task)
                    
                    if self._should_run_task('cleanup'):
                        self._create_and_schedule_task('cleanup', self._cleanup_task)
                    
                    self.metrics['total_cycles'] += 1
                
                # Sleep for a short interval before next check
                time.sleep(10)
                
            except Exception as e:
                self.logger.error(f"Automation loop error: {e}")
                self.metrics['errors'] += 1
                time.sleep(30)  # Wait longer after an error
        
        self.logger.info("Automation loop ended")
    
    def start(self) -> None:
        """Start the automation loop."""
        if self.is_running:
            self.logger.warning("Automation loop is already running")
            return
        
        self.is_running = True
        self.is_paused = False
        
        # Start the task scheduler
        self.scheduler.start()
        
        # Start the automation loop
        self.loop_thread = threading.Thread(target=self._automation_loop, daemon=True)
        self.loop_thread.start()
        
        self.logger.info("Automation loop started")
    
    def stop(self) -> None:
        """Stop the automation loop."""
        self.is_running = False
        
        # Stop the scheduler
        self.scheduler.stop()
        
        # Wait for the loop thread to finish
        if self.loop_thread and self.loop_thread.is_alive():
            self.loop_thread.join(timeout=10)
        
        self.logger.info("Automation loop stopped")
    
    def pause(self) -> None:
        """Pause the automation loop."""
        self.is_paused = True
        self.scheduler.pause()
        self.logger.info("Automation loop paused")
    
    def resume(self) -> None:
        """Resume the automation loop."""
        self.is_paused = False
        self.scheduler.resume()
        self.logger.info("Automation loop resumed")
    
    def get_status(self) -> Dict[str, Any]:
        """
        Get automation loop status.
        
        Returns:
            Status dictionary
        """
        return {
            'is_running': self.is_running,
            'is_paused': self.is_paused,
            'metrics': self.metrics,
            'scheduler_stats': self.scheduler.get_stats(),
            'queue_status': self.scheduler.get_queue_status(),
            'task_schedules': self.task_schedules
        }

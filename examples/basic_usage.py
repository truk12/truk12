#!/usr/bin/env python3
"""
Basic usage example for the automation system.
"""

import time
import logging
from src.config import ConfigManager
from src.scheduler import Task, TaskPriority, TaskScheduler
from src.controls import ControlManager, StatusManager
from src.log_utils import setup_logging, get_logger


def example_task():
    """Example task function."""
    logger = get_logger('example')
    logger.info("Executing example task...")
    time.sleep(2)  # Simulate work
    logger.info("Example task completed")
    return "Task completed successfully"


def failing_task():
    """Example task that fails."""
    logger = get_logger('example')
    logger.info("Executing failing task...")
    raise Exception("This task is designed to fail")


def main():
    """Main example function."""
    print("=== Automation System Basic Usage Example ===\n")
    
    # Setup logging
    logging_config = {
        'level': 'INFO',
        'format': '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        'file': 'logs/example.log'
    }
    logger = setup_logging(logging_config)
    
    print("1. Loading configuration...")
    try:
        config_manager = ConfigManager('config/config.yaml', '.env.example')
        print("✓ Configuration loaded successfully")
    except Exception as e:
        print(f"✗ Error loading configuration: {e}")
        return
    
    print("\n2. Setting up control manager...")
    control_manager = ControlManager('.example_control', logger)
    print("✓ Control manager initialized")
    
    print("\n3. Setting up status manager...")
    status_manager = StatusManager('.example_status', logger)
    print("✓ Status manager initialized")
    
    print("\n4. Setting up task scheduler...")
    scheduler = TaskScheduler(max_workers=2, logger=logger)
    print("✓ Task scheduler initialized")
    
    print("\n5. Creating and adding tasks...")
    
    # Create tasks
    task1 = Task(
        name="example_task_1",
        function=example_task,
        priority=TaskPriority.HIGH
    )
    
    task2 = Task(
        name="example_task_2", 
        function=example_task,
        priority=TaskPriority.NORMAL
    )
    
    task3 = Task(
        name="failing_task",
        function=failing_task,
        priority=TaskPriority.LOW,
        max_retries=2
    )
    
    # Add tasks to scheduler
    scheduler.add_task(task1)
    scheduler.add_task(task2)
    scheduler.add_task(task3)
    
    print(f"✓ Added 3 tasks to scheduler")
    
    print("\n6. Starting scheduler...")
    scheduler.start()
    print("✓ Scheduler started")
    
    print("\n7. Monitoring task execution...")
    
    # Monitor for a while
    for i in range(15):  # Monitor for 15 seconds
        queue_status = scheduler.get_queue_status()
        stats = scheduler.get_stats()
        
        print(f"   Time {i+1}s: Queued={queue_status['queued_tasks']}, "
              f"Running={queue_status['running_tasks']}, "
              f"Completed={stats['completed_tasks']}, "
              f"Failed={stats['failed_tasks']}")
        
        time.sleep(1)
    
    print("\n8. Testing pause/resume functionality...")
    
    # Pause scheduler
    print("   Pausing scheduler...")
    scheduler.pause()
    time.sleep(2)
    
    print(f"   Status: Paused={scheduler.is_paused}")
    
    # Resume scheduler
    print("   Resuming scheduler...")
    scheduler.resume()
    time.sleep(2)
    
    print(f"   Status: Paused={scheduler.is_paused}")
    
    print("\n9. Testing control manager...")
    
    # Test control manager
    print("   Pausing via control manager...")
    control_manager.pause("Example pause")
    print(f"   System paused: {control_manager.is_system_paused()}")
    
    time.sleep(1)
    
    print("   Resuming via control manager...")
    control_manager.resume()
    print(f"   System paused: {control_manager.is_system_paused()}")
    
    print("\n10. Getting final status...")
    
    # Wait for all tasks to complete
    time.sleep(5)
    
    # Get final statistics
    final_stats = scheduler.get_stats()
    final_queue = scheduler.get_queue_status()
    
    print(f"   Final Statistics:")
    print(f"   - Total tasks: {final_stats['total_tasks']}")
    print(f"   - Completed: {final_stats['completed_tasks']}")
    print(f"   - Failed: {final_stats['failed_tasks']}")
    print(f"   - Cancelled: {final_stats['cancelled_tasks']}")
    print(f"   - Queued: {final_queue['queued_tasks']}")
    print(f"   - Running: {final_queue['running_tasks']}")
    
    print("\n11. Updating status manager...")
    
    # Update status with example data
    status_manager.update_system_status(
        started_at="2024-01-01T00:00:00",
        version="1.0.0"
    )
    
    status_manager.update_automation_status(
        enabled=True,
        paused=False,
        total_cycles=1,
        errors=0
    )
    
    status_manager.update_health_status('healthy', [])
    
    print("✓ Status updated")
    
    print("\n12. Generating status report...")
    
    # Generate and display status report
    report = status_manager.create_status_report()
    print("\n" + "="*50)
    print(report)
    print("="*50)
    
    print("\n13. Stopping scheduler...")
    scheduler.stop()
    print("✓ Scheduler stopped")
    
    print("\n=== Example completed successfully! ===")
    print("\nFiles created:")
    print("- logs/example.log - Application logs")
    print("- .example_control - Control state file")
    print("- .example_status - Status file")


if __name__ == '__main__':
    main()

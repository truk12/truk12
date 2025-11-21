"""
Main entry point for the automation system.
"""

import signal
import sys
import time
import argparse
from pathlib import Path

from src.config import ConfigManager
from src.log_utils import setup_logging, get_logger
from src.scheduler import AutomationLoop
from src.metrics import MetricsCollector, PerformanceMonitor
from src.controls import ControlManager, StatusManager


class AutomationSystem:
    """Main automation system orchestrator."""
    
    def __init__(self, config_file: str = "config/config.yaml", env_file: str = ".env"):
        """
        Initialize automation system.
        
        Args:
            config_file: Path to configuration file
            env_file: Path to environment file
        """
        # Load configuration
        self.config_manager = ConfigManager(config_file, env_file)
        
        # Setup logging
        logging_config = self.config_manager.get_logging_config()
        self.logger = setup_logging(logging_config)
        self.logger.info("Automation system initializing...")
        
        # Initialize components
        self.control_manager = ControlManager(
            self.config_manager.get('controls.pause_resume_file', '.automation_control'),
            self.logger
        )
        
        self.status_manager = StatusManager(
            self.config_manager.get('controls.status_file', '.automation_status'),
            self.logger
        )
        
        self.metrics_collector = MetricsCollector(
            self.config_manager.get_metrics_config(),
            self.logger
        )
        
        self.performance_monitor = PerformanceMonitor(
            self.metrics_collector,
            self.logger
        )
        
        self.automation_loop = AutomationLoop(
            self.config_manager,
            self.logger
        )
        
        # System state
        self.is_running = False
        
        # Setup signal handlers
        self._setup_signal_handlers()
        
        self.logger.info("Automation system initialized")
    
    def _setup_signal_handlers(self) -> None:
        """Setup signal handlers for graceful shutdown."""
        def signal_handler(signum, frame):
            self.logger.info(f"Received signal {signum}, initiating shutdown...")
            self.stop()
        
        signal.signal(signal.SIGINT, signal_handler)
        signal.signal(signal.SIGTERM, signal_handler)
    
    def start(self) -> None:
        """Start the automation system."""
        if self.is_running:
            self.logger.warning("Automation system is already running")
            return
        
        try:
            self.logger.info("Starting automation system...")
            
            # Update status
            self.status_manager.update_system_status(
                started_at=time.time(),
                version="1.0.0"
            )
            self.status_manager.update_automation_status(enabled=True)
            
            # Start metrics collection
            self.metrics_collector.start_collection()
            
            # Start automation loop
            if self.config_manager.is_automation_enabled():
                self.automation_loop.start()
                self.status_manager.update_scheduler_status(running=True)
            
            self.is_running = True
            self.logger.info("Automation system started successfully")
            
            # Main monitoring loop
            self._monitoring_loop()
            
        except Exception as e:
            self.logger.error(f"Failed to start automation system: {e}")
            self.stop()
            sys.exit(1)
    
    def stop(self) -> None:
        """Stop the automation system."""
        if not self.is_running:
            return
        
        self.logger.info("Stopping automation system...")
        
        try:
            # Stop automation loop
            self.automation_loop.stop()
            self.status_manager.update_scheduler_status(running=False)
            
            # Stop metrics collection
            self.metrics_collector.stop_collection()
            
            # Update status
            self.status_manager.update_automation_status(enabled=False)
            
            self.is_running = False
            self.logger.info("Automation system stopped")
            
        except Exception as e:
            self.logger.error(f"Error during shutdown: {e}")
    
    def _monitoring_loop(self) -> None:
        """Main monitoring loop."""
        while self.is_running:
            try:
                # Process control commands
                self.control_manager.process_command_file()
                
                # Check pause/resume state
                if self.control_manager.is_system_paused():
                    if not self.automation_loop.is_paused:
                        self.automation_loop.pause()
                        self.status_manager.update_automation_status(paused=True)
                else:
                    if self.automation_loop.is_paused:
                        self.automation_loop.resume()
                        self.status_manager.update_automation_status(paused=False)
                
                # Update status with current information
                self._update_system_status()
                
                # Save status periodically
                self.status_manager.save_status()
                
                # Sleep before next iteration
                time.sleep(10)
                
            except KeyboardInterrupt:
                self.logger.info("Received keyboard interrupt")
                break
            except Exception as e:
                self.logger.error(f"Error in monitoring loop: {e}")
                time.sleep(30)  # Wait before retrying
    
    def _update_system_status(self) -> None:
        """Update system status with current information."""
        try:
            # Get automation loop status
            loop_status = self.automation_loop.get_status()
            
            # Update scheduler status
            scheduler_stats = loop_status.get('scheduler_stats', {})
            queue_status = loop_status.get('queue_status', {})
            
            self.status_manager.update_scheduler_status(
                running=loop_status.get('is_running', False),
                active_tasks=queue_status.get('running_tasks', 0),
                queued_tasks=queue_status.get('queued_tasks', 0),
                completed_tasks=scheduler_stats.get('completed_tasks', 0),
                failed_tasks=scheduler_stats.get('failed_tasks', 0)
            )
            
            # Update automation status
            metrics = loop_status.get('metrics', {})
            self.status_manager.update_automation_status(
                paused=loop_status.get('is_paused', False),
                total_cycles=metrics.get('total_cycles', 0),
                errors=metrics.get('errors', 0)
            )
            
            # Update performance metrics
            system_metrics = self.metrics_collector.get_metrics().get('system', {})
            if system_metrics:
                self.status_manager.update_performance_status(
                    cpu_percent=system_metrics.get('cpu_percent', 0),
                    memory_percent=system_metrics.get('memory', {}).get('percent', 0),
                    disk_percent=system_metrics.get('disk', {}).get('percent', 0)
                )
            
            # Update resources status
            colonies = self.config_manager.get_colonies()
            self.status_manager.update_resources_status(
                colonies_count=len(colonies),
                last_refresh=metrics.get('last_resource_refresh')
            )
            
            # Update health status
            errors = metrics.get('errors', 0)
            if errors == 0:
                health_status = 'healthy'
                issues = []
            elif errors < 5:
                health_status = 'warning'
                issues = [f"System has {errors} errors"]
            else:
                health_status = 'error'
                issues = [f"System has {errors} errors - attention required"]
            
            self.status_manager.update_health_status(health_status, issues)
            
        except Exception as e:
            self.logger.error(f"Error updating system status: {e}")
    
    def get_status(self) -> dict:
        """
        Get comprehensive system status.
        
        Returns:
            System status dictionary
        """
        return {
            'system': self.status_manager.get_system_info(),
            'automation': self.status_manager.get_automation_info(),
            'control': self.control_manager.get_control_status(),
            'health': self.status_manager.get_health_info(),
            'loop': self.automation_loop.get_status()
        }


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(description="Automation System for Colony Management")
    parser.add_argument(
        '--config',
        default='config/config.yaml',
        help='Path to configuration file'
    )
    parser.add_argument(
        '--env',
        default='.env',
        help='Path to environment file'
    )
    parser.add_argument(
        '--command',
        choices=['start', 'pause', 'resume', 'status'],
        default='start',
        help='Command to execute'
    )
    
    args = parser.parse_args()
    
    # Handle commands
    if args.command == 'status':
        try:
            system = AutomationSystem(args.config, args.env)
            status = system.get_status()
            print(system.status_manager.create_status_report())
        except Exception as e:
            print(f"Error getting status: {e}")
            sys.exit(1)
    
    elif args.command == 'pause':
        try:
            control_manager = ControlManager()
            control_manager.pause("Manual pause command")
            print("System paused")
        except Exception as e:
            print(f"Error pausing system: {e}")
            sys.exit(1)
    
    elif args.command == 'resume':
        try:
            control_manager = ControlManager()
            control_manager.resume()
            print("System resumed")
        except Exception as e:
            print(f"Error resuming system: {e}")
            sys.exit(1)
    
    elif args.command == 'start':
        # Start the automation system
        system = AutomationSystem(args.config, args.env)
        
        try:
            system.start()
        except KeyboardInterrupt:
            print("\nReceived interrupt signal")
        except Exception as e:
            print(f"Error: {e}")
            sys.exit(1)
        finally:
            system.stop()


if __name__ == '__main__':
    main()

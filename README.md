# Automation System for Colony Management

A comprehensive automation system for managing colonies with configuration management, scheduling, and monitoring capabilities.

## Features

- **Configuration Management**: YAML-based configuration with environment variable substitution
- **Task Scheduling**: Cron-based scheduling with priority-based execution
- **Resource Management**: Automated resource refresh and monitoring
- **Build/Upgrade Planning**: Intelligent decision-making for colony development
- **Pause/Resume Controls**: External control files for system management
- **Logging & Metrics**: Comprehensive logging and performance monitoring
- **Health Monitoring**: System health checks and status reporting

## Quick Start

### 1. Installation

```bash
# Install dependencies
pip install -r requirements.txt
```

### 2. Configuration

Copy the example configuration files:

```bash
cp .env.example .env
# Edit .env with your account credentials and settings
```

### 3. Configure Colonies

Edit `config/config.yaml` to define your colonies and priorities:

```yaml
colonies:
  - id: "colony_001"
    name: "Alpha Colony"
    priority: 1
    auto_upgrade: true
    auto_build: true
    resource_targets:
      energy: 10000
      minerals: 5000
      food: 3000
```

### 4. Run the System

```bash
# Start the automation system
python src/main.py

# Or with custom config
python src/main.py --config custom_config.yaml --env custom.env
```

## Commands

### System Control

```bash
# Start the system
python src/main.py start

# Pause the system
python src/main.py pause

# Resume the system
python src/main.py resume

# Check status
python src/main.py status
```

### External Control

You can also control the system using command files:

```bash
# Create pause command
echo '{"command": "pause", "reason": "Maintenance"}' > .automation_control.cmd

# Create resume command
echo '{"command": "resume"}' > .automation_control.cmd
```

## Configuration

### Environment Variables (.env)

```bash
# Account Credentials
ACCOUNT_USERNAME=your_username
ACCOUNT_PASSWORD=your_password
ACCOUNT_API_KEY=your_api_key

# Scheduler Configuration
SCHEDULER_ENABLED=true
SCHEDULER_INTERVAL_SECONDS=60
SCHEDULER_MAX_CONCURRENT_TASKS=3

# Logging Configuration
LOG_LEVEL=INFO
LOG_FILE=logs/automation.log
```

### Main Configuration (config/config.yaml)

The main configuration file includes:

- **Automation Settings**: Enable/disable features, concurrency limits
- **Account Configuration**: Credentials and API settings
- **Colony Definitions**: Target colonies with priorities and settings
- **Build/Upgrade Priorities**: Define what to build and upgrade
- **Scheduler Settings**: Task schedules and intervals
- **Logging & Metrics**: Configure monitoring and logging

## Task Scheduling

The system uses cron expressions for scheduling tasks:

```yaml
scheduler:
  tasks:
    - name: "resource_refresh"
      schedule: "*/5 * * * *"  # Every 5 minutes
      enabled: true
      
    - name: "planner_decision"
      schedule: "*/15 * * * *"  # Every 15 minutes
      enabled: true
```

### Available Tasks

1. **resource_refresh**: Refreshes resources for all colonies
2. **planner_decision**: Makes build/upgrade decisions
3. **dispatch_actions**: Dispatches queued actions to the game
4. **cleanup**: Performs maintenance and cleanup operations

## Monitoring

### Logging

Logs are written to both console and file (configurable in config):

```
logs/automation.log
```

### Metrics

System metrics are collected and stored in:

```
metrics/automation_metrics.json
```

### Status Files

- `.automation_control`: Current pause/resume state
- `.automation_status`: System status and statistics

## Performance Tuning

### Scheduler Settings

- `max_concurrent_tasks`: Number of parallel tasks (default: 3)
- `interval_seconds`: Main loop interval (default: 60)

### Task Priorities

Tasks are prioritized as follows:

1. **URGENT** (5): Critical system tasks
2. **CRITICAL** (4): High-priority automation tasks
3. **HIGH** (3): Important tasks
4. **NORMAL** (2): Standard tasks
5. **LOW** (1): Background tasks

### Resource Management

Configure thresholds for resource management:

```yaml
resource_management:
  thresholds:
    low: 20      # Alert when below 20%
    medium: 50    # Warning when below 50%
    high: 80      # Good when above 80%
```

## Development

### Project Structure

```
├── src/
│   ├── config/          # Configuration management
│   ├── scheduler/       # Task scheduling and execution
│   ├── logging/         # Logging setup and utilities
│   ├── metrics/         # Performance monitoring
│   ├── controls/        # Pause/resume and status management
│   └── main.py         # Main entry point
├── config/
│   └── config.yaml     # Main configuration file
├── logs/               # Log files
├── metrics/            # Metrics storage
└── .env                # Environment variables
```

### Adding New Tasks

1. Create a task function in the appropriate module
2. Add the task to the scheduler configuration
3. Use the performance monitor decorator:

```python
from src.metrics import PerformanceMonitor

@performance_monitor.monitor_performance("my_custom_task")
def my_custom_task():
    # Task implementation
    pass
```

### Extending Configuration

Add new configuration sections to `config/config.yaml` and access them:

```python
from src.config import ConfigManager

config = ConfigManager()
my_setting = config.get('my_section.my_setting', 'default_value')
```

## Troubleshooting

### Common Issues

1. **Configuration Errors**: Check YAML syntax and environment variables
2. **Permission Issues**: Ensure write access to logs/ and metrics/ directories
3. **Resource Limits**: Adjust `max_concurrent_tasks` if system is overloaded

### Debug Mode

Enable debug logging:

```bash
LOG_LEVEL=DEBUG python src/main.py
```

### Health Checks

Monitor system health:

```bash
python src/main.py status
```

## API Integration

The system is designed to integrate with game APIs. To add API support:

1. Configure API settings in config.yaml
2. Implement API client classes
3. Replace mock functions in task implementations

## License

This project is licensed under the MIT License.

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## Support

For issues and questions:
1. Check the troubleshooting section
2. Review the configuration examples
3. Check logs for error messages
4. Create an issue with detailed information

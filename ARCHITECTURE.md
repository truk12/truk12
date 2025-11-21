# Architecture Documentation

## Overview

The Automation System for Colony Management is a comprehensive Python-based automation platform designed to manage colony resources, building, and upgrades through configurable scheduling and intelligent decision-making.

## System Architecture

```
┌─────────────────────────────────────────────────────────────────────┐
│                    Main Application Layer                    │
├─────────────────────────────────────────────────────────────────────┤
│  src/main.py - Entry point and system orchestrator        │
└─────────────────────────────────────────────────────────────────────┘
                              │
┌─────────────────────────────────────────────────────────────────────┐
│                   Component Layers                        │
├─────────────────────────────────────────────────────────────────────┤
│  Configuration Layer                                      │
│  ├── src/config/config_manager.py    - YAML/JSON config    │
│  └── src/config/environment.py      - .env management     │
├─────────────────────────────────────────────────────────────────────┤
│  Scheduling Layer                                        │
│  ├── src/scheduler/task_scheduler.py  - Task execution      │
│  ├── src/scheduler/automation_loop.py - Main loop         │
│  └── src/scheduler/task.py          - Task definition    │
├─────────────────────────────────────────────────────────────────────┤
│  Control Layer                                           │
│  ├── src/controls/control_manager.py - Pause/resume        │
│  └── src/controls/status_manager.py - Status tracking      │
├─────────────────────────────────────────────────────────────────────┤
│  Monitoring Layer                                         │
│  ├── src/log_utils/logger.py       - Logging setup        │
│  ├── src/metrics/metrics_collector.py - Metrics collection │
│  └── src/metrics/performance_monitor.py - Performance     │
└─────────────────────────────────────────────────────────────────────┘
```

## Core Components

### 1. Configuration Management

**Purpose**: Centralized configuration with environment variable substitution

**Key Features**:
- YAML-based configuration with environment variable support
- Dynamic configuration reloading
- Validation and error handling
- Support for multiple environments

**Files**:
- `config/config.yaml` - Main configuration
- `.env` - Environment variables
- `src/config/config_manager.py` - Configuration manager
- `src/config/environment.py` - Environment manager

### 2. Task Scheduling System

**Purpose**: Execute automated tasks with priority-based scheduling

**Key Features**:
- Cron-based scheduling
- Priority-based task queues
- Concurrent execution with worker limits
- Task retry mechanisms
- Async/sync task support

**Components**:
- **TaskScheduler**: Manages task execution and queues
- **AutomationLoop**: Main automation orchestrator
- **Task**: Task definition with lifecycle management

### 3. Control System

**Purpose**: External control and status management

**Key Features**:
- Pause/resume functionality
- Command file interface
- Real-time status tracking
- Health monitoring

**Components**:
- **ControlManager**: Pause/resume controls
- **StatusManager**: System status reporting

### 4. Monitoring & Logging

**Purpose**: Comprehensive monitoring and observability

**Key Features**:
- Structured logging with rotation
- Performance metrics collection
- System resource monitoring
- Error tracking and alerting

**Components**:
- **Logger**: Centralized logging setup
- **MetricsCollector**: System metrics
- **PerformanceMonitor**: Task performance tracking

## Data Flow

```
┌─────────────┐    ┌──────────────┐    ┌─────────────┐
│   Config    │───▶│   Main      │───▶│ Scheduler   │
│   Layer     │    │ Application │    │   Layer     │
└─────────────┘    └──────────────┘    └─────────────┘
                           │                   │
                           ▼                   ▼
                  ┌──────────────┐    ┌─────────────┐
                  │   Control    │    │   Tasks     │
                  │   Layer     │    │ Execution   │
                  └──────────────┘    └─────────────┘
                           │                   │
                           ▼                   ▼
                  ┌──────────────┐    ┌─────────────┐
                  │  Monitoring  │◀───│  Results    │
                  │   Layer     │    │ Collection  │
                  └──────────────┘    └─────────────┘
```

## Configuration Structure

### Main Configuration (config/config.yaml)

```yaml
automation:          # Core automation settings
  enabled: true
  max_concurrent_tasks: 3

account:             # Account credentials
  username: "${ACCOUNT_USERNAME}"
  password: "${ACCOUNT_PASSWORD}"
  api_key: "${ACCOUNT_API_KEY}"

colonies:            # Target colonies
  - id: "colony_001"
    name: "Alpha Colony"
    priority: 1
    auto_upgrade: true
    auto_build: true

build_priorities:    # Building priorities
  - type: "energy_generator"
    priority: 1
    max_level: 10

scheduler:           # Task scheduling
  enabled: true
  interval_seconds: 60
  tasks:
    - name: "resource_refresh"
      schedule: "*/5 * * * * *"
      enabled: true
```

### Environment Variables (.env)

```bash
# Account Credentials
ACCOUNT_USERNAME=your_username
ACCOUNT_PASSWORD=your_password
ACCOUNT_API_KEY=your_api_key

# Scheduler Settings
SCHEDULER_ENABLED=true
SCHEDULER_INTERVAL_SECONDS=60

# Logging
LOG_LEVEL=INFO
LOG_FILE=logs/automation.log
```

## Task Types and Scheduling

### Automated Tasks

1. **Resource Refresh** (`*/5 * * * *`)
   - Updates colony resource status
   - Monitors resource levels
   - Triggers alerts on thresholds

2. **Planner Decision** (`*/15 * * * *`)
   - Analyzes current state
   - Makes build/upgrade decisions
   - Prioritizes actions

3. **Action Dispatch** (`*/2 * * * *`)
   - Executes queued actions
   - Manages API calls
   - Handles rate limiting

4. **Cleanup** (`0 0 * * *`)
   - Performs maintenance
   - Cleans up old data
   - Optimizes storage

### Task Execution Flow

```
┌─────────────┐    ┌─────────────┐    ┌─────────────┐
│   Task      │───▶│   Queue     │───▶│  Workers    │
│ Definition  │    │ Management  │    │ Execution   │
└─────────────┘    └─────────────┘    └─────────────┘
                       │                   │
                       ▼                   ▼
              ┌─────────────┐    ┌─────────────┐
              │   Priority  │    │  Retry      │
              │   Sorting   │    │  Logic      │
              └─────────────┘    └─────────────┘
```

## Control Interface

### External Control Files

**Control File** (`.automation_control`):
```json
{
  "paused": false,
  "reason": null,
  "timestamp": null,
  "last_updated": "2024-01-01T00:00:00"
}
```

**Command File** (`.automation_control.cmd`):
```json
{
  "command": "pause",
  "reason": "Manual maintenance",
  "timestamp": "2024-01-01T00:00:00"
}
```

**Status File** (`.automation_status`):
```json
{
  "system": {
    "started_at": "2024-01-01T00:00:00",
    "uptime_seconds": 3600,
    "version": "1.0.0"
  },
  "automation": {
    "enabled": true,
    "total_cycles": 24,
    "errors": 0
  },
  "scheduler": {
    "running": true,
    "active_tasks": 2,
    "completed_tasks": 45
  }
}
```

## Monitoring and Metrics

### Logging System

- **Structured Logging**: JSON-formatted logs with metadata
- **Rotation**: Size-based log rotation (10MB default)
- **Levels**: DEBUG, INFO, WARNING, ERROR, CRITICAL
- **Outputs**: Console + File

### Metrics Collection

- **System Metrics**: CPU, Memory, Disk, Network
- **Task Metrics**: Execution time, success rates
- **Performance Metrics**: API response times, throughput
- **Error Metrics**: Error rates, types, patterns

### Health Monitoring

- **Status Checks**: Component health verification
- **Threshold Alerts**: Resource level warnings
- **Automated Recovery**: Self-healing mechanisms
- **Reporting**: Status dashboards and alerts

## Security Considerations

### Credential Management
- Environment variable storage for sensitive data
- No credentials in configuration files
- Encrypted storage options available

### Access Control
- Role-based permission system
- API rate limiting
- Audit logging for all actions

## Deployment Architecture

### Standalone Deployment
```
┌─────────────────────────────────────┐
│        Application Server       │
│  ┌─────────────────────────┐   │
│  │   Python Application  │   │
│  │   + Dependencies     │   │
│  └─────────────────────────┘   │
│  ┌─────────────────────────┐   │
│  │   Configuration      │   │
│  │   Files             │   │
│  └─────────────────────────┘   │
│  ┌─────────────────────────┐   │
│  │   Log & Metric      │   │
│  │   Storage           │   │
│  └─────────────────────────┘   │
└─────────────────────────────────────┘
```

### Containerized Deployment
```
┌─────────────────────────────────────┐
│         Docker Container        │
│  ┌─────────────────────────┐   │
│  │   Application        │   │
│  │   + Dependencies    │   │
│  └─────────────────────────┘   │
│  ┌─────────────────────────┐   │
│  │   Volume Mounts     │   │
│  │   - Config         │   │
│  │   - Logs           │   │
│  │   - Metrics        │   │
│  └─────────────────────────┘   │
└─────────────────────────────────────┘
```

## Performance Characteristics

### Scalability
- **Horizontal Scaling**: Multiple worker processes
- **Load Balancing**: Task distribution
- **Resource Management**: Memory and CPU optimization

### Reliability
- **Error Handling**: Comprehensive exception management
- **Retry Logic**: Exponential backoff
- **Graceful Degradation**: Fallback mechanisms

### Extensibility
- **Plugin Architecture**: Modular component design
- **API Integration**: Easy adapter pattern
- **Configuration**: Flexible and dynamic

## Development Guidelines

### Code Organization
- **Separation of Concerns**: Clear module boundaries
- **Dependency Injection**: Testable components
- **Interface Design**: Consistent APIs

### Testing Strategy
- **Unit Tests**: Component-level testing
- **Integration Tests**: End-to-end workflows
- **Performance Tests**: Load and stress testing

### Documentation
- **Code Comments**: Clear inline documentation
- **API Docs**: Generated from docstrings
- **Architecture Docs**: High-level design documentation

This architecture provides a robust, scalable, and maintainable foundation for colony automation with comprehensive monitoring and control capabilities.

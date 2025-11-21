#!/bin/bash

# Automation System Control Script

# Set script directory
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_DIR="$(dirname "$SCRIPT_DIR")"

# Change to project directory
cd "$PROJECT_DIR"

# Function to show usage
usage() {
    echo "Usage: $0 {start|stop|pause|resume|status|restart}"
    echo "  start   - Start the automation system"
    echo "  stop    - Stop the automation system"
    echo "  pause   - Pause the automation system"
    echo "  resume  - Resume the automation system"
    echo "  status  - Show system status"
    echo "  restart - Restart the automation system"
    exit 1
}

# Function to check if system is running
is_running() {
    if [ -f ".automation_control" ]; then
        # Check if control file indicates running state
        if grep -q '"paused": false' .automation_control 2>/dev/null; then
            return 0
        fi
    fi
    return 1
}

# Function to check if system is paused
is_paused() {
    if [ -f ".automation_control" ]; then
        if grep -q '"paused": true' .automation_control 2>/dev/null; then
            return 0
        fi
    fi
    return 1
}

# Main script logic
case "$1" in
    start)
        if is_running; then
            echo "Automation system is already running"
            exit 1
        fi
        
        echo "Starting automation system..."
        python src/main.py start &
        echo "Automation system started in background"
        ;;
        
    stop)
        echo "Stopping automation system..."
        python src/main.py stop
        echo "Automation system stopped"
        ;;
        
    pause)
        if is_paused; then
            echo "Automation system is already paused"
            exit 1
        fi
        
        echo "Pausing automation system..."
        python src/main.py pause
        echo "Automation system paused"
        ;;
        
    resume)
        if ! is_paused; then
            echo "Automation system is not paused"
            exit 1
        fi
        
        echo "Resuming automation system..."
        python src/main.py resume
        echo "Automation system resumed"
        ;;
        
    status)
        python src/main.py status
        ;;
        
    restart)
        echo "Restarting automation system..."
        python src/main.py stop
        sleep 2
        python src/main.py start &
        echo "Automation system restarted in background"
        ;;
        
    *)
        usage
        ;;
esac

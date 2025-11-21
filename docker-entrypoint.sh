#!/bin/bash
set -e

# Default command
COMMAND=${1:-start}

# Function to wait for dependencies
wait_for_dependencies() {
    echo "Waiting for dependencies..."
    # Add any dependency checks here
    echo "Dependencies ready"
}

# Function to initialize the application
initialize_app() {
    echo "Initializing automation system..."
    
    # Create necessary directories
    mkdir -p logs metrics
    
    # Check if .env file exists, copy from example if not
    if [ ! -f .env ]; then
        echo "Creating .env file from example..."
        cp .env.example .env
        echo "Please edit .env file with your configuration"
    fi
    
    # Check if config exists
    if [ ! -f config/config.yaml ]; then
        echo "Configuration file not found!"
        exit 1
    fi
    
    echo "Initialization complete"
}

# Function to start the application
start_app() {
    echo "Starting automation system..."
    exec python src/main.py start
}

# Function to run tests
run_tests() {
    echo "Running tests..."
    exec python -m pytest tests/ -v
}

# Function to run example
run_example() {
    echo "Running basic usage example..."
    exec python examples/basic_usage.py
}

# Function to show status
show_status() {
    echo "Getting system status..."
    exec python src/main.py status
}

# Function to control the system
control_system() {
    local action=$1
    echo "Controlling system: $action"
    exec python src/main.py $action
}

# Main execution
case $COMMAND in
    start)
        wait_for_dependencies
        initialize_app
        start_app
        ;;
    test)
        wait_for_dependencies
        run_tests
        ;;
    example)
        wait_for_dependencies
        initialize_app
        run_example
        ;;
    status)
        show_status
        ;;
    pause|resume|stop)
        control_system $COMMAND
        ;;
    shell)
        exec /bin/bash
        ;;
    *)
        echo "Unknown command: $COMMAND"
        echo "Available commands:"
        echo "  start    - Start the automation system (default)"
        echo "  test     - Run tests"
        echo "  example  - Run basic usage example"
        echo "  status   - Show system status"
        echo "  pause    - Pause the system"
        echo "  resume   - Resume the system"
        echo "  stop     - Stop the system"
        echo "  shell    - Start interactive shell"
        exit 1
        ;;
esac

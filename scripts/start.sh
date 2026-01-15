#!/bin/bash
################################################################################
# auto-om MCP Server Startup Script
#
# This script starts the auto-om MCP server in HTTP mode with proper
# configuration and error handling.
#
# Usage:
#   ./scripts/start.sh [options]
#
# Options:
#   --mode MODE      Transport mode: stdio or http (default: http)
#   --host HOST      Host address for HTTP mode (default: 0.0.0.0)
#   --port PORT      Port number for HTTP mode (default: 8000)
#   --config FILE    Path to configuration file (default: application.yaml)
#   --dev            Enable development mode (verbose logging)
#   --install        Install dependencies before starting
#   --help           Show this help message
################################################################################

set -e  # Exit on error

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Script directory
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(dirname "$SCRIPT_DIR")"

# Default values
MODE="http"
HOST="0.0.0.0"
PORT="8000"
CONFIG_FILE="application.yaml"
DEV_MODE=false
INSTALL_DEPS=false

# Logging functions
log_info() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

log_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

log_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

log_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# Print banner
print_banner() {
    echo -e "${BLUE}"
    echo "╔══════════════════════════════════════════════════════════════╗"
    echo "║                                                              ║"
    echo "║        auto-om - Linux Automation MCP Server                ║"
    echo "║                                                              ║"
    echo "║                   Version 0.8.0                               ║"
    echo "║                                                              ║"
    echo "╚══════════════════════════════════════════════════════════════╝"
    echo -e "${NC}"
}

# Show help message
show_help() {
    cat << EOF
Usage: $0 [OPTIONS]

Start the auto-om MCP server with the specified options.

Options:
  --mode MODE       Transport mode: stdio or http (default: http)
  --host HOST       Host address for HTTP mode (default: 0.0.0.0)
  --port PORT       Port number for HTTP mode (default: 8000)
  --config FILE     Path to configuration file (default: application.yaml)
  --dev             Enable development mode (verbose logging)
  --install         Install dependencies before starting
  --help            Show this help message

Examples:
  # Start with defaults (HTTP mode on port 8000)
  $0

  # Start in stdio mode for MCP clients
  $0 --mode stdio

  # Start on specific host and port
  $0 --host 127.0.0.1 --port 9000

  # Start with custom config
  $0 --config /path/to/config.yaml

  # Start in development mode
  $0 --dev

  # Install dependencies and start
  $0 --install

Environment Variables:
  AUTO_OM_MODE        Override default mode
  AUTO_OM_HOST        Override default host
  AUTO_OM_PORT        Override default port
  AUTO_OM_CONFIG      Override default config file

For more information, see README.md
EOF
}

# Parse command line arguments
parse_args() {
    while [[ $# -gt 0 ]]; do
        case $1 in
            --mode)
                MODE="$2"
                shift 2
                ;;
            --host)
                HOST="$2"
                shift 2
                ;;
            --port)
                PORT="$2"
                shift 2
                ;;
            --config)
                CONFIG_FILE="$2"
                shift 2
                ;;
            --dev)
                DEV_MODE=true
                shift
                ;;
            --install)
                INSTALL_DEPS=true
                shift
                ;;
            --help)
                show_help
                exit 0
                ;;
            *)
                log_error "Unknown option: $1"
                show_help
                exit 1
                ;;
        esac
    done

    # Override with environment variables if set
    MODE="${AUTO_OM_MODE:-$MODE}"
    HOST="${AUTO_OM_HOST:-$HOST}"
    PORT="${AUTO_OM_PORT:-$PORT}"
    CONFIG_FILE="${AUTO_OM_CONFIG:-$CONFIG_FILE}"
}

# Check if Python is installed
check_python() {
    log_info "Checking Python installation..."

    if ! command -v python &> /dev/null; then
        if ! command -v python3 &> /dev/null; then
            log_error "Python is not installed. Please install Python 3.11 or higher."
            exit 1
        else
            PYTHON_CMD="python3"
        fi
    else
        PYTHON_CMD="python"
    fi

    # Check Python version
    PYTHON_VERSION=$($PYTHON_CMD --version 2>&1 | awk '{print $2}')
    log_success "Python $PYTHON_VERSION found"
}

# Install dependencies
install_dependencies() {
    log_info "Installing dependencies..."

    cd "$PROJECT_ROOT"

    if [ -f "Pipfile" ]; then
        log_info "Using pipenv to install dependencies..."
        pipenv install
    elif [ -f "requirements.txt" ]; then
        log_info "Using pip to install dependencies..."
        $PYTHON_CMD -m pip install -r requirements.txt
    else
        log_warning "No Pipfile or requirements.txt found"
    fi

    log_success "Dependencies installed"
}

# Check if configuration file exists
check_config() {
    log_info "Checking configuration file..."

    cd "$PROJECT_ROOT"

    if [ ! -f "$CONFIG_FILE" ]; then
        log_error "Configuration file not found: $CONFIG_FILE"
        log_info "Creating default configuration file..."

        # Check if example config exists
        if [ -f "application.yaml.example" ]; then
            cp application.yaml.example "$CONFIG_FILE"
        else
            # Create minimal config
            cat > "$CONFIG_FILE" << EOF
# auto-om MCP Server Configuration
server:
  name: auto-om
  version: 0.8.0

# Transport mode: "stdio" or "http"
transport:
  mode: $MODE

# HTTP settings
http:
  host: $HOST
  port: $PORT

# Logging configuration
logging:
  level: INFO
  format: "%(asctime)s - %(name)s - %(levelname)s - %(message)s"

# SSH connection pool configuration
ssh_pool:
  default_timeout: 30
  max_retries: 3
  connection_timeout: 10
  retry_delay: 5
  max_connections: 10

  # Add your Linux servers here
  servers:
    # Example server (replace with your actual server details)
    # - host: "192.168.1.100"
    #   port: 22
    #   username: "your_username"
    #   password: "your_password"
    #   alias: "server1"
EOF
        fi

        log_warning "Default configuration created. Please edit $CONFIG_FILE with your server details."
    fi

    log_success "Configuration file: $CONFIG_FILE"
}

# Pre-flight checks
preflight_check() {
    log_info "Running pre-flight checks..."

    # Check if main.py exists
    if [ ! -f "$PROJECT_ROOT/main.py" ]; then
        log_error "main.py not found in $PROJECT_ROOT"
        exit 1
    fi

    # Check Python packages
    log_info "Checking required Python packages..."
    cd "$PROJECT_ROOT"

    MISSING_PACKAGES=$($PYTHON_CMD -c "
import sys
missing = []
try:
    import yaml
except ImportError:
    missing.append('pyyaml')
try:
    import paramiko
except ImportError:
    missing.append('paramiko')
try:
    import mcp
except ImportError:
    missing.append('mcp')

if missing:
    print(' '.join(missing))
    sys.exit(1)
" 2>&1 || echo "pyyaml paramiko mcp")

    if [ -n "$MISSING_PACKAGES" ]; then
        log_warning "Missing packages: $MISSING_PACKAGES"
        log_info "Installing missing packages..."
        $PYTHON_CMD -m pip install $MISSING_PACKAGES
    fi

    log_success "Pre-flight checks passed"
}

# Start the server
start_server() {
    cd "$PROJECT_ROOT"

    # Build command
    CMD="$PYTHON_CMD main.py --mode $MODE --host $HOST --port $PORT --config $CONFIG_FILE"

    if [ "$DEV_MODE" = true ]; then
        log_info "Starting in development mode..."
        export PYTHONUNBUFFERED=1
        export PYTHONPATH="$PROJECT_ROOT:$PYTHONPATH"
        $CMD
    else
        log_info "Starting auto-om MCP server..."
        log_info "Mode: $MODE"
        log_info "Endpoint: http://$HOST:$PORT"
        log_info "Config: $CONFIG_FILE"
        log_info ""
        log_info "Press Ctrl+C to stop the server"
        log_info ""

        export PYTHONUNBUFFERED=1
        export PYTHONPATH="$PROJECT_ROOT:$PYTHONPATH"
        $CMD
    fi
}

# Main execution
main() {
    print_banner
    parse_args "$@"
    check_python

    if [ "$INSTALL_DEPS" = true ]; then
        install_dependencies
    fi

    check_config
    preflight_check
    start_server
}

# Trap signals for graceful shutdown
trap 'log_warning "Shutting down..."; exit 0' INT TERM

# Run main
main "$@"

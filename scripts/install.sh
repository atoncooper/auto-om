#!/bin/bash
################################################################################
# auto-om MCP Server Installation Script
#
# This script installs all dependencies required to run the auto-om MCP server.
#
# Usage:
#   ./scripts/install.sh [options]
#
# Options:
#   --dev             Install development dependencies
#   --no-pipenv       Skip pipenv, use pip directly
#   --reinstall       Reinstall all packages
#   --help           Show this help message
################################################################################

set -e  # Exit on error

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

# Script directory
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(dirname "$SCRIPT_DIR")"

# Default values
DEV_MODE=false
USE_PIPENV=true
REINSTALL=false

# Logging
log_info() { echo -e "${BLUE}[INFO]${NC} $1"; }
log_success() { echo -e "${GREEN}[SUCCESS]${NC} $1"; }
log_warning() { echo -e "${YELLOW}[WARNING]${NC} $1"; }
log_error() { echo -e "${RED}[ERROR]${NC} $1"; }

print_banner() {
    echo -e "${BLUE}"
    echo "╔══════════════════════════════════════════════════════════════╗"
    echo "║                                                              ║"
    echo "║        auto-om - Installation Script                            ║"
    echo "║                                                              ║"
    echo "╚══════════════════════════════════════════════════════════════╝"
    echo -e "${NC}"
}

show_help() {
    cat << EOF
Usage: $0 [OPTIONS]

Install dependencies for the auto-om MCP server.

Options:
  --dev             Install development dependencies (testing, linting)
  --no-pipenv       Skip pipenv, use pip directly
  --reinstall       Reinstall all packages
  --help            Show this help message

Environment Variables:
  PYTHON_CMD        Python command to use (default: python3)
  VENV_DIR          Virtual environment directory (default: .venv)

Examples:
  # Standard installation
  $0

  # Install with development tools
  $0 --dev

  # Use pip instead of pipenv
  $0 --no-pipenv

  # Reinstall all packages
  $0 --reinstall
EOF
}

# Parse arguments
parse_args() {
    while [[ $# -gt 0 ]]; do
        case $1 in
            --dev)
                DEV_MODE=true
                shift
                ;;
            --no-pipenv)
                USE_PIPENV=false
                shift
                ;;
            --reinstall)
                REINSTALL=true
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
}

# Detect Python command
detect_python() {
    log_info "Detecting Python installation..."

    if [ -n "$PYTHON_CMD" ]; then
        if command -v "$PYTHON_CMD" &> /dev/null; then
            log_success "Using Python: $PYTHON_CMD"
            return
        fi
    fi

    if command -v python3 &> /dev/null; then
        PYTHON_CMD="python3"
    elif command -v python &> /dev/null; then
        PYTHON_CMD="python"
    else
        log_error "Python 3.11+ is not installed"
        log_info "Please install Python 3.11 or higher:"
        echo "  - Ubuntu/Debian: sudo apt-get install python3.11"
        echo "  - macOS: brew install python@3.11"
        echo "  - Windows: Download from python.org"
        exit 1
    fi

    # Check Python version
    PYTHON_VERSION=$($PYTHON_CMD --version 2>&1 | awk '{print $2}')
    PYTHON_MAJOR=$(echo $PYTHON_VERSION | cut -d. -f1)
    PYTHON_MINOR=$(echo $PYTHON_VERSION | cut -d. -f2)

    if [ "$PYTHON_MAJOR" -lt 3 ] || ([ "$PYTHON_MAJOR" -eq 3 ] && [ "$PYTHON_MINOR" -lt 11 ]); then
        log_error "Python 3.11+ is required, but found: $PYTHON_VERSION"
        exit 1
    fi

    log_success "Python $PYTHON_VERSION detected"
}

# Install pip if missing
install_pip() {
    log_info "Checking pip installation..."

    if ! $PYTHON_CMD -m pip --version &> /dev/null; then
        log_info "Installing pip..."
        curl https://bootstrap.pypa.io/get-pip.py -o /tmp/get-pip.py
        $PYTHON_CMD /tmp/get-pip.py --user
        rm /tmp/get-pip.py
    fi

    log_success "pip is available"
}

# Install pipenv if needed
install_pipenv() {
    if [ "$USE_PIPENV" = false ]; then
        return
    fi

    log_info "Checking pipenv installation..."

    if ! command -v pipenv &> /dev/null; then
        log_info "Installing pipenv..."
        $PYTHON_CMD -m pip install --user pipenv

        # Add pipenv to PATH if not already there
        if ! command -v pipenv &> /dev/null; then
            log_warning "Adding pipenv to PATH..."
            export PATH="$HOME/.local/bin:$PATH"
            echo 'export PATH="$HOME/.local/bin:$PATH"' >> ~/.bashrc
            echo 'export PATH="$HOME/.local/bin:$PATH"' >> ~/.zshrc
        fi
    fi

    log_success "pipenv is installed"
}

# Install dependencies
install_dependencies() {
    cd "$PROJECT_ROOT"

    if [ "$USE_PIPENV" = true ]; then
        if [ ! -f "Pipfile" ]; then
            log_info "Creating Pipfile..."
            cat > Pipfile << EOF
[[source]]
url = "https://pypi.org/simple"
verify_ssl = true
name = "pypi"

[[packages]]
mcp = "*"
paramiko = "*"
pyyaml = "*"

[dev-packages]
pytest = "*"
black = "*"
mypy = "*"
EOF
        fi

        log_info "Installing dependencies with pipenv..."

        if [ "$REINSTALL" = true ]; then
            pipenv install --dev --skip-lock
        else
            pipenv install
        fi

        if [ "$DEV_MODE" = true ]; then
            log_info "Installing development dependencies..."
            pipenv install --dev
        fi

    else
        if [ ! -f "requirements.txt" ]; then
            log_info "Creating requirements.txt..."
            cat > requirements.txt << EOF
mcp==1.25.0
paramiko==3.5.0
pyyaml==6.0.3
EOF

            if [ "$DEV_MODE" = true ]; then
                cat >> requirements.txt << EOF

# Development dependencies
pytest>=7.0.0
black>=23.0.0
mypy>=1.0.0
EOF
            fi
        fi

        log_info "Installing dependencies with pip..."

        if [ "$REINSTALL" = true ]; then
            $PYTHON_CMD -m pip install --force-reinstall -r requirements.txt
        else
            $PYTHON_CMD -m pip install -r requirements.txt
        fi
    fi

    log_success "Dependencies installed"
}

# Verify installation
verify_installation() {
    log_info "Verifying installation..."

    cd "$PROJECT_ROOT"

    # Check if main modules can be imported
    $PYTHON_CMD -c "
import sys
sys.path.insert(0, '.')

try:
    import yaml
    import paramiko
    import mcp
    print('✓ All core modules imported successfully')
    sys.exit(0)
except ImportError as e:
    print(f'✗ Import failed: {e}')
    sys.exit(1)
" || exit 1

    # Check if main.py exists and is valid
    if [ -f "main.py" ]; then
        log_success "main.py found"
    else
        log_error "main.py not found"
        exit 1
    fi

    # Check configuration file
    if [ -f "application.yaml" ]; then
        log_success "application.yaml found"
    else
        log_warning "application.yaml not found (will be created on first run)"
    fi
}

# Print post-installation instructions
print_post_install() {
    echo ""
    echo -e "${GREEN}╔══════════════════════════════════════════════════════════════╗${NC}"
    echo -e "${GREEN}║                    Installation Complete!                         ║${NC}"
    echo -e "${GREEN}╚══════════════════════════════════════════════════════════════╝${NC}"
    echo ""
    echo "Next steps:"
    echo ""
    echo "1. Configure your SSH servers in application.yaml:"
    echo ""
    echo "   ssh_pool:"
    echo "     servers:"
    echo "       - host: \"your-server-ip\""
    echo "         username: \"your-username\""
    echo "         password: \"your-password\""
    echo "         alias: \"server1\""
    echo ""
    echo "2. Start the server:"
    echo ""
    echo "   ./scripts/start.sh"
    echo ""
    echo "3. Or use start.bat on Windows:"
    echo ""
    echo "   scripts\\start.bat"
    echo ""
    echo "4. For more information, see README.md"
    echo ""
}

# Main execution
main() {
    print_banner
    parse_args "$@"
    detect_python
    install_pip
    install_pipenv
    install_dependencies
    verify_installation
    print_post_install
}

# Run main
main "$@"

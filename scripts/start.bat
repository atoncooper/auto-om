@echo off
################################################################################
# auto-om MCP Server Startup Script for Windows
#
# This script starts the auto-om MCP server in HTTP mode with proper
# configuration and error handling.
#
# Usage:
#   scripts\start.bat [options]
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

setlocal EnableDelayedExpansion

REM Default values
set "MODE=http"
set "HOST=0.0.0.0"
set "PORT=8000"
set "CONFIG_FILE=application.yaml"
set "DEV_MODE=0"
set "INSTALL_DEPS=0"

REM Script directory
set "SCRIPT_DIR=%~dp0"
set "PROJECT_ROOT=%SCRIPT_DIR%\.."

REM Colors (Windows 10+ supports ANSI colors)
for /F %%a in ('echo prompt $E ^| cmd') do set "BLUE=%%a"
for /F %%a in ('echo prompt $E ^| cmd') do set "GREEN=%%a"
for /F %%a in ('echo prompt $E ^| cmd') do set "RED=%%a"
for /F %%a in ('echo prompt $E ^| cmd') do set "YELLOW=%%a"
for /F %%a in ('echo prompt $E ^| cmd') do set "NC=%%a"

REM Print banner
echo %BLUE%
echo ========================================================================
echo.
echo         auto-om - Linux Automation MCP Server
echo.
echo                      Version 0.8.0
echo.
echo ========================================================================
echo %NC%

REM Parse command line arguments
:parse_args
if "%~1"=="" goto args_done
if "%~1"=="--mode" (
    set "MODE=%~2"
    shift
    shift
    goto parse_args
)
if "%~1"=="--host" (
    set "HOST=%~2"
    shift
    shift
    goto parse_args
)
if "%~1"=="--port" (
    set "PORT=%~2"
    shift
    shift
    goto parse_args
)
if "%~1"=="--config" (
    set "CONFIG_FILE=%~2"
    shift
    shift
    goto parse_args
)
if "%~1"=="--dev" (
    set "DEV_MODE=1"
    shift
    goto parse_args
)
if "%~1"=="--install" (
    set "INSTALL_DEPS=1"
    shift
    goto parse_args
)
if "%~1"=="--help" (
    goto show_help
)
echo %RED%[ERROR]%NC% Unknown option: %~1
goto show_help
:args_done

REM Override with environment variables if set
if not "%AUTO_OM_MODE%"=="" set "MODE=%AUTO_OM_MODE%"
if not "%AUTO_OM_HOST%"=="" set "HOST=%AUTO_OM_HOST%"
if not "%AUTO_OM_PORT%"=="" set "PORT=%AUTO_OM_PORT%"
if not "%AUTO_OM_CONFIG%"=="" set "CONFIG_FILE=%AUTO_OM_CONFIG%"

REM Check Python
echo [INFO] Checking Python installation...
where python >nul 2>&1
if %ERRORLEVEL% EQU 0 (
    set "PYTHON_CMD=python"
) else (
    where python3 >nul 2>&1
    if %ERRORLEVEL% EQU 0 (
        set "PYTHON_CMD=python3"
    ) else (
        echo %RED%[ERROR]%NC% Python is not installed. Please install Python 3.11 or higher.
        exit /b 1
    )
)

for /F "tokens=2" %%i in ('%PYTHON_CMD% --version 2^>^&1') do set "PYTHON_VERSION=%%i"
echo %GREEN%[SUCCESS]%NC% Python %PYTHON_VERSION% found

REM Install dependencies if requested
if "%INSTALL_DEPS%"=="1" (
    echo [INFO] Installing dependencies...
    cd /d "%PROJECT_ROOT%"

    if exist "Pipfile" (
        echo [INFO] Using pipenv to install dependencies...
        pipenv install
    ) else if exist "requirements.txt" (
        echo [INFO] Using pip to install dependencies...
        %PYTHON_CMD% -m pip install -r requirements.txt
    ) else (
        echo %YELLOW%[WARNING]%NC% No Pipfile or requirements.txt found
    )

    echo %GREEN%[SUCCESS]%NC% Dependencies installed
)

REM Check configuration
echo [INFO] Checking configuration file...
cd /d "%PROJECT_ROOT%"

if not exist "%CONFIG_FILE%" (
    echo %RED%[ERROR]%NC% Configuration file not found: %CONFIG_FILE%
    echo [INFO] Creating default configuration file...

    if exist "application.yaml.example" (
        copy application.yaml.example "%CONFIG_FILE%" >nul
    ) else (
        echo # Create minimal config
        (
            echo # auto-om MCP Server Configuration
            echo server:
            echo   name: auto-om
            echo   version: 0.8.0
            echo.
            echo # Transport mode: "stdio" or "http"
            echo transport:
            echo   mode: %MODE%
            echo.
            echo # HTTP settings
            echo http:
            echo   host: %HOST%
            echo   port: %PORT%
            echo.
            echo # Logging configuration
            echo logging:
            echo   level: INFO
            echo   format: "%%%%(asctime^)s - %%%(name^)s - %%%(levelname^)s - %%%(message^)s"
            echo.
            echo # SSH connection pool configuration
            echo ssh_pool:
            echo   default_timeout: 30
            echo   max_retries: 3
            echo   connection_timeout: 10
            echo   retry_delay: 5
            echo   max_connections: 10
            echo.
            echo   # Add your Linux servers here
            echo   servers:
            echo     # Example server
            echo     # - host: "192.168.1.100"
            echo     #   port: 22
            echo     #   username: "your_username"
            echo     #   password: "your_password"
            echo     #   alias: "server1"
        ) > "%CONFIG_FILE%"
    )

    echo %YELLOW%[WARNING]%NC% Default configuration created. Please edit %CONFIG_FILE% with your server details.
)

echo %GREEN%[SUCCESS]%NC% Configuration file: %CONFIG_FILE%

REM Pre-flight checks
echo [INFO] Running pre-flight checks...
cd /d "%PROJECT_ROOT%"

if not exist "main.py" (
    echo %RED%[ERROR]%NC% main.py not found in %PROJECT_ROOT%
    exit /b 1
)

REM Start the server
cd /d "%PROJECT_ROOT%"

echo [INFO] Starting auto-om MCP server...
echo [INFO] Mode: %MODE%
echo [INFO] Endpoint: http://%HOST%:%PORT%
echo [INFO] Config: %CONFIG_FILE%
echo.
echo Press Ctrl+C to stop the server
echo.

set "PYTHONUNBUFFERED=1"
set "PYTHONPATH=%PROJECT_ROOT%;%PYTHONPATH%"

if "%DEV_MODE%"=="1" (
    echo [INFO] Starting in development mode...
    %PYTHON_CMD% main.py --mode %MODE% --host %HOST% --port %PORT% --config %CONFIG_FILE
) else (
    %PYTHON_CMD% main.py --mode %MODE% --host %HOST% --port %PORT% --config %CONFIG_FILE%
)

goto end

:show_help
echo Usage: start.bat [OPTIONS]
echo.
echo Start the auto-om MCP server with the specified options.
echo.
echo Options:
echo   --mode MODE       Transport mode: stdio or html (default: html)
echo   --host HOST       Host address for HTTP mode (default: 0.0.0.0)
echo   --port PORT       Port number for HTTP mode (default: 8000)
echo   --config FILE     Path to configuration file (default: application.yaml)
echo   --dev             Enable development mode (verbose logging)
echo   --install         Install dependencies before starting
echo   --help            Show this help message
echo.
echo Examples:
echo   # Start with defaults
echo   start.bat
echo.
echo   # Start in stdio mode
echo   start.bat --mode stdio
echo.
echo   # Start on specific host and port
echo   start.bat --host 127.0.0.1 --port 9000
echo.
echo   # Start in development mode
echo   start.bat --dev
echo.
echo   # Install dependencies and start
echo   start.bat --install
echo.
echo Environment Variables:
echo   AUTO_OM_MODE        Override default mode
echo   AUTO_OM_HOST        Override default host
echo   AUTO_OM_PORT        Override default port
echo   AUTO_OM_CONFIG      Override default config file
echo.
echo For more information, see README.md
exit /b 0

:end
endlocal

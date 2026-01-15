"""
Main entry point for auto-om MCP server.

This module initializes and starts the MCP server with all registered tools.
Supports both stdio and HTTP/SSE transport modes.

Usage:
    python main.py                    # Run in stdio mode (default)
    python main.py --mode http        # Run in HTTP mode
    python main.py --mode http --port 9000  # Custom port
"""

import argparse
import logging
import os
import sys
from pathlib import Path

from src.core import MCPServer, TransportMode
from src.core.ssh_client import create_ssh_pool_from_config
from src.tools import CalculatorTool
from src.tools.file_mgr import register_file_tools
from src.tools.text_proc import register_text_tools
from src.tools.system_monitor import register_system_monitoring_tools
from src.tools.process_mgr import register_process_management_tools
from src.tools.network_ops import register_network_operations_tools
from src.tools.compress_ops import register_compression_operations_tools
from src.tools.package_mgr import register_package_management_tools

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    handlers=[
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger(__name__)

# Version information
__version__ = "0.8.0"


def load_config(config_path: str = "application.yaml") -> dict:
    """
    Load configuration from YAML file.

    Args:
        config_path: Path to the configuration file

    Returns:
        Configuration dictionary
    """
    import yaml

    config_file = Path(config_path)
    if config_file.exists():
        with open(config_file, "r", encoding="utf-8") as f:
            config = yaml.safe_load(f)
            logger.info(f"Loaded configuration from {config_path}")
            return config or {}
    else:
        logger.warning(f"Configuration file {config_path} not found, using defaults")
        return {}


def parse_arguments() -> argparse.Namespace:
    """
    Parse command line arguments.

    Returns:
        Parsed arguments namespace
    """
    parser = argparse.ArgumentParser(
        description="auto-om MCP Server - Linux Automation Operations Management",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python main.py                  # Run in stdio mode (default)
  python main.py --mode http      # Run in HTTP mode on default port 8000
  python main.py --mode http --port 9000 --host 127.0.0.1
  python main.py --config /path/to/config.yaml
        """
    )

    parser.add_argument(
        "--mode",
        type=str,
        choices=["stdio", "http"],
        default=os.getenv("MCP_MODE", "stdio"),
        help="Transport mode: stdio (default) or http"
    )

    parser.add_argument(
        "--host",
        type=str,
        default=os.getenv("MCP_HOST", "0.0.0.0"),
        help="Host address for HTTP mode (default: 0.0.0.0)"
    )

    parser.add_argument(
        "--port",
        type=int,
        default=int(os.getenv("MCP_PORT", "8000")),
        help="Port number for HTTP mode (default: 8000)"
    )

    parser.add_argument(
        "--config",
        type=str,
        default="application.yaml",
        help="Path to configuration file (default: application.yaml)"
    )

    parser.add_argument(
        "--version",
        action="version",
        version=f"%(prog)s {__version__}"
    )

    return parser.parse_args()


def register_tools(server: MCPServer, ssh_pool=None) -> None:
    """
    Register all available tools with the MCP server.

    Args:
        server: MCPServer instance to register tools with
        ssh_pool: Optional SSH connection pool for file management tools
    """
    # Register Calculator tool
    calculator_def = CalculatorTool.get_tool_definition()
    server.register_tool(
        name=calculator_def["name"],
        description=calculator_def["description"],
        input_schema=calculator_def["input_schema"],
        handler=CalculatorTool.execute
    )
    logger.info("Registered tool: calculator")

    # Register File Management tools if SSH pool is available
    if ssh_pool:
        file_tools = register_file_tools(ssh_pool)
        for tool_name, tool_info in file_tools.items():
            definition = tool_info["definition"]
            handler = tool_info["handler"]
            if handler:
                server.register_tool(
                    name=definition["name"],
                    description=definition["description"],
                    input_schema=definition["input_schema"],
                    handler=handler
                )
                logger.info(f"Registered tool: {tool_name}")

        # Register Text Processing tools if SSH pool is available
        text_tools = register_text_tools(ssh_pool)
        for tool_name, tool_info in text_tools.items():
            definition = tool_info["definition"]
            handler = tool_info["handler"]
            if handler:
                server.register_tool(
                    name=definition["name"],
                    description=definition["description"],
                    input_schema=definition["input_schema"],
                    handler=handler
                )
                logger.info(f"Registered tool: {tool_name}")

        # Register System Monitoring tools if SSH pool is available
        system_tools = register_system_monitoring_tools(ssh_pool)
        for tool_name, tool_info in system_tools.items():
            definition = tool_info["definition"]
            handler = tool_info["handler"]
            if handler:
                server.register_tool(
                    name=definition["name"],
                    description=definition["description"],
                    input_schema=definition["input_schema"],
                    handler=handler
                )
                logger.info(f"Registered tool: {tool_name}")

        # Register Process Management tools if SSH pool is available
        process_tools = register_process_management_tools(ssh_pool)
        for tool_name, tool_info in process_tools.items():
            definition = tool_info["definition"]
            handler = tool_info["handler"]
            if handler:
                server.register_tool(
                    name=definition["name"],
                    description=definition["description"],
                    input_schema=definition["input_schema"],
                    handler=handler
                )
                logger.info(f"Registered tool: {tool_name}")

        # Register Network Operations tools if SSH pool is available
        network_tools = register_network_operations_tools(ssh_pool)
        for tool_name, tool_info in network_tools.items():
            definition = tool_info["definition"]
            handler = tool_info["handler"]
            if handler:
                server.register_tool(
                    name=definition["name"],
                    description=definition["description"],
                    input_schema=definition["input_schema"],
                    handler=handler
                )
                logger.info(f"Registered tool: {tool_name}")

        # Register Compression Operations tools if SSH pool is available
        compression_tools = register_compression_operations_tools(ssh_pool)
        for tool_name, tool_info in compression_tools.items():
            definition = tool_info["definition"]
            handler = tool_info["handler"]
            if handler:
                server.register_tool(
                    name=definition["name"],
                    description=definition["description"],
                    input_schema=definition["input_schema"],
                    handler=handler
                )
                logger.info(f"Registered tool: {tool_name}")

        # Register Package Management tools if SSH pool is available
        package_tools = register_package_management_tools(ssh_pool)
        for tool_name, tool_info in package_tools.items():
            definition = tool_info["definition"]
            handler = tool_info["handler"]
            if handler:
                server.register_tool(
                    name=definition["name"],
                    description=definition["description"],
                    input_schema=definition["input_schema"],
                    handler=handler
                )
                logger.info(f"Registered tool: {tool_name}")
    else:
        logger.warning(
            "SSH pool not configured. File management, text processing, system monitoring, "
            "process management, network operations, compression, and package management tools "
            "will not be available. Configure ssh_pool in application.yaml to enable these tools."
        )

    logger.info("All tools registered successfully")


def main() -> None:
    """
    Main entry point for the MCP server.

    Initializes the server, registers tools, and starts listening for requests.
    """
    # Parse command line arguments
    args = parse_arguments()

    # Load configuration from file if exists
    config = load_config(args.config)

    # Determine transport mode (CLI args take precedence over config file)
    # Check if --mode was explicitly provided (not from default)
    if "--mode" in sys.argv:
        transport_mode = args.mode
    elif config.get("transport") and config.get("transport", {}).get("mode"):
        transport_mode = config.get("transport", {}).get("mode")
    else:
        transport_mode = args.mode  # Use default from argparse

    # Determine host/port for HTTP mode (CLI args take precedence)
    if "--host" in sys.argv:
        host = args.host
    elif config.get("http") and config.get("http", {}).get("host"):
        host = config.get("http", {}).get("host")
    else:
        host = args.host

    if "--port" in sys.argv:
        port = args.port
    elif config.get("http") and config.get("http", {}).get("port"):
        port = config.get("http", {}).get("port")
    else:
        port = args.port

    # Convert mode string to enum
    mode = TransportMode(transport_mode.lower())

    logger.info("Initializing auto-om MCP server...")
    logger.info(f"Transport mode: {mode.value}")
    if mode == TransportMode.HTTP:
        logger.info(f"HTTP endpoint: http://{host}:{port}/sse")

    # Initialize SSH connection pool from configuration
    ssh_pool = None
    if config.get("ssh_pool"):
        try:
            ssh_pool = create_ssh_pool_from_config(config)
            servers_count = len(ssh_pool.list_servers())
            logger.info(f"SSH connection pool initialized with {servers_count} server(s)")
        except Exception as e:
            logger.warning(f"Failed to initialize SSH pool: {e}")
            logger.warning("File management tools will not be available")
    else:
        logger.info("No SSH pool configuration found in application.yaml")
        logger.info("Add ssh_pool configuration to enable file management tools")

    # Initialize MCP server
    server = MCPServer(
        name="auto-om",
        version=__version__,
        mode=mode,
        host=host,
        port=port
    )

    # Register all tools
    register_tools(server, ssh_pool)

    # Display registered tools
    tools_info = server.get_tools_info()
    logger.info(f"Registered {len(tools_info)} tool(s): {', '.join(tools_info.keys())}")

    # Start the server (this will block)
    try:
        server.start()
    except KeyboardInterrupt:
        logger.info("Server shutdown requested by user")
        # Clean up SSH connections
        if ssh_pool:
            import asyncio
            asyncio.run(ssh_pool.close_all())
    except Exception as e:
        logger.error(f"Server error: {str(e)}")
        raise


if __name__ == "__main__":
    main()

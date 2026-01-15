"""
MCP Server implementation for auto-om.

This module provides the core MCP server functionality including tool registration,
request handling, and server lifecycle management.

Supports both stdio and HTTP/SSE transport modes.
"""

import asyncio
import logging
from enum import Enum
from typing import Any, Callable, Dict, Optional

from mcp.server import Server
from mcp.server.sse import SseServerTransport
from mcp.server.stdio import stdio_server
from mcp.types import Tool, TextContent
import uvicorn

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)


class TransportMode(str, Enum):
    """Available transport modes for MCP server."""
    STDIO = "stdio"
    HTTP = "http"


class MCPServer:
    """
    MCP Server wrapper for auto-om automation operations.

    This class manages the MCP server lifecycle, tool registration, and
    provides a clean interface for adding new tools.

    Supports both stdio and HTTP/SSE transport modes.
    """

    def __init__(
        self,
        name: str = "auto-om",
        version: str = "0.1.0",
        mode: TransportMode = TransportMode.STDIO,
        host: str = "0.0.0.0",
        port: int = 8000
    ):
        """
        Initialize the MCP server.

        Args:
            name: Server name identifier
            version: Server version string
            mode: Transport mode (stdio or http)
            host: Host address for HTTP mode
            port: Port number for HTTP mode
        """
        self.name = name
        self.version = version
        self.mode = mode
        self.host = host
        self.port = port
        self.server = Server(name)
        self._tools: Dict[str, Dict[str, Any]] = {}
        self._app: Optional[Any] = None
        self._sse_transport: Optional[SseServerTransport] = None

        # Register default handlers
        self._register_handlers()

    def _register_handlers(self) -> None:
        """Register MCP protocol handlers."""
        @self.server.list_tools()
        async def list_tools() -> list[Tool]:
            """
            List all available tools registered with this server.

            Returns:
                List of Tool objects describing available functionality
            """
            tools = []
            for tool_name, tool_info in self._tools.items():
                tools.append(Tool(
                    name=tool_name,
                    description=tool_info["description"],
                    inputSchema=tool_info["input_schema"]
                ))
            logger.info(f"Listing {len(tools)} available tools")
            return tools

        @self.server.call_tool()
        async def call_tool(name: str, arguments: dict) -> list[TextContent]:
            """
            Execute a tool by name with provided arguments.

            Args:
                name: Tool name to execute
                arguments: Tool input arguments

            Returns:
                List of TextContent with tool execution results

            Raises:
                ValueError: If tool name is not found
                Exception: If tool execution fails
            """
            if name not in self._tools:
                error_msg = f"Tool '{name}' not found. Available tools: {list(self._tools.keys())}"
                logger.error(error_msg)
                raise ValueError(error_msg)

            logger.info(f"Executing tool '{name}' with arguments: {arguments}")

            try:
                # Execute the tool handler
                handler = self._tools[name]["handler"]
                result = await handler(**arguments)

                # Return as text content
                return [TextContent(
                    type="text",
                    text=str(result)
                )]
            except Exception as e:
                error_msg = f"Tool '{name}' execution failed: {str(e)}"
                logger.error(error_msg)
                raise Exception(error_msg) from e

    def register_tool(
        self,
        name: str,
        description: str,
        input_schema: Dict[str, Any],
        handler: Callable
    ) -> None:
        """
        Register a new tool with the MCP server.

        Args:
            name: Unique tool identifier
            description: Human-readable tool description
            input_schema: JSON Schema for tool input validation
            handler: Async function to execute the tool

        Raises:
            ValueError: If tool name already exists
        """
        if name in self._tools:
            raise ValueError(f"Tool '{name}' is already registered")

        self._tools[name] = {
            "description": description,
            "input_schema": input_schema,
            "handler": handler
        }

        logger.info(f"Registered tool: {name}")

    async def _run_stdio(self) -> None:
        """
        Run the server in stdio mode.

        Uses standard input/output for communication with MCP clients.
        """
        logger.info("Starting MCP server in STDIO mode")

        async with stdio_server() as (read_stream, write_stream):
            await self.server.run(
                read_stream,
                write_stream,
                self.server.create_initialization_options()
            )

    async def _run_http(self) -> None:
        """
        Run the server in HTTP/SSE mode.

        Uses HTTP with Server-Sent Events for communication with MCP clients.
        Follows the official MCP SDK SSE transport implementation pattern.
        """
        from starlette.applications import Starlette
        from starlette.routing import Route, Mount
        from starlette.responses import Response
        from starlette.middleware.cors import CORSMiddleware

        logger.info(f"Starting MCP server in HTTP mode on {self.host}:{self.port}")

        # Create SSE transport with /messages endpoint
        # Note: using "/" prefix to ensure it's treated as a relative path
        self._sse_transport = SseServerTransport("/messages")

        async def handle_sse(request):
            """
            Handle SSE connection requests.

            This follows the official MCP SDK pattern for SSE handlers.
            """
            logger.info(f"New SSE connection from {request.client}")

            async with self._sse_transport.connect_sse(
                request.scope, request.receive, request._send
            ) as (read_stream, write_stream):
                logger.info("SSE streams established, starting MCP server")

                # Run the MCP server - this keeps the connection alive
                await self.server.run(
                    read_stream,
                    write_stream,
                    self.server.create_initialization_options()
                )

                logger.info("MCP server run completed")

            # Return Response to avoid NoneType error when client disconnects
            return Response()

        async def health_check(request):
            """Health check endpoint."""
            return Response(content="MCP Server is running", status_code=200)

        # Create routes following MCP SDK pattern
        # Route("/sse", ...) - SSE connection endpoint (GET requests)
        # Mount("/messages", ...) - Message POST endpoint (handled by SSE transport)
        routes = [
            Route("/health", endpoint=health_check, methods=["GET"]),
            Route("/sse", endpoint=handle_sse, methods=["GET"]),
            Mount("/messages", app=self._sse_transport.handle_post_message),
        ]

        self._app = Starlette(routes=routes, debug=False)

        # Add CORS support
        self._app.add_middleware(
            CORSMiddleware,
            allow_origins=["*"],
            allow_credentials=True,
            allow_methods=["*"],
            allow_headers=["*"],
        )

        # Run uvicorn server
        config = uvicorn.Config(
            app=self._app,
            host=self.host,
            port=self.port,
            log_level="info",
            access_log=True
        )
        server = uvicorn.Server(config)
        logger.info(f"HTTP server starting on http://{self.host}:{self.port}")
        logger.info(f"SSE endpoint: http://{self.host}:{self.port}/sse")
        logger.info(f"Messages endpoint: http://{self.host}:{self.port}/messages?session_id=<id>")
        await server.serve()

    async def run(self) -> None:
        """
        Start the MCP server and begin processing requests.

        This method blocks until the server is stopped.
        The transport mode is determined by the `mode` parameter.
        """
        logger.info(f"Starting MCP server '{self.name}' v{self.version} in {self.mode.value} mode")

        if self.mode == TransportMode.STDIO:
            await self._run_stdio()
        elif self.mode == TransportMode.HTTP:
            await self._run_http()
        else:
            raise ValueError(f"Invalid transport mode: {self.mode}")

    def start(self) -> None:
        """
        Synchronous entry point for starting the server.

        This is the recommended way to start the server from main.py.
        """
        asyncio.run(self.run())

    def get_tools_info(self) -> Dict[str, Dict[str, Any]]:
        """
        Get information about all registered tools.

        Returns:
            Dictionary mapping tool names to their definitions
        """
        return {
            name: {
                "description": info["description"],
                "input_schema": info["input_schema"]
            }
            for name, info in self._tools.items()
        }

"""
Core MCP server module for auto-om.

This module provides the base MCP server implementation with tool registration
and communication handling.
"""

from .server import MCPServer, TransportMode

__all__ = ["MCPServer", "TransportMode"]

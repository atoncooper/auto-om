"""
MCP tools module for auto-om.

This module contains all tool implementations that can be registered
with the MCP server.
"""

from .calculator import CalculatorTool

__all__ = ["CalculatorTool"]

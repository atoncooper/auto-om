"""
Calculator tool for MCP server.

Provides basic arithmetic operations for testing the MCP server functionality.
"""

import logging
from typing import Dict, Any

logger = logging.getLogger(__name__)


class CalculatorTool:
    """
    Basic calculator tool for arithmetic operations.

    Supports addition, subtraction, multiplication, and division.
    """

    @staticmethod
    def get_tool_definition() -> Dict[str, Any]:
        """
        Get the tool definition for MCP registration.

        Returns:
            Dictionary containing tool name, description, and input schema
        """
        return {
            "name": "calculator",
            "description": "Perform basic arithmetic operations on two numbers. "
                          "Supports addition (+), subtraction (-), multiplication (*), "
                          "and division (/).",
            "input_schema": {
                "type": "object",
                "properties": {
                    "a": {
                        "type": "number",
                        "description": "First operand"
                    },
                    "b": {
                        "type": "number",
                        "description": "Second operand"
                    },
                    "operation": {
                        "type": "string",
                        "enum": ["+", "-", "*", "/"],
                        "description": "Arithmetic operation to perform"
                    }
                },
                "required": ["a", "b", "operation"]
            }
        }

    @staticmethod
    async def execute(a: float, b: float, operation: str) -> str:
        """
        Execute the calculator operation.

        Args:
            a: First operand
            b: Second operand
            operation: Arithmetic operation (+, -, *, /)

        Returns:
            String representation of the calculation result

        Raises:
            ValueError: If operation is invalid or division by zero
        """
        logger.info(f"Calculating: {a} {operation} {b}")

        try:
            if operation == "+":
                result = a + b
            elif operation == "-":
                result = a - b
            elif operation == "*":
                result = a * b
            elif operation == "/":
                if b == 0:
                    raise ValueError("Division by zero is not allowed")
                result = a / b
            else:
                raise ValueError(f"Invalid operation: {operation}")

            logger.info(f"Result: {result}")
            return f"{a} {operation} {b} = {result}"

        except Exception as e:
            logger.error(f"Calculation error: {str(e)}")
            raise

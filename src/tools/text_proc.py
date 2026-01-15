"""
Text processing and analysis tools for Linux automation.

This module provides comprehensive text file viewing, searching, and analysis
tools via SSH, with strict read-only enforcement and security validation.

Allowed operations (read-only text processing):
- cat: View file contents
- head: View first N lines
- tail: View last N lines
- grep: Search text content with patterns
- wc: Count lines, words, bytes
- sort: Sort text lines
- uniq: Remove duplicate lines
- diff: Compare file differences
- cut: Extract columns by delimiter
- sed: Stream editor (read-only operations only)
- awk: Text analysis (read-only operations only)

Prohibited:
- sed -i or any file writing operations
- Direct file modifications
- Destructive text operations
"""

import asyncio
import logging
from typing import Any, Dict, List, Optional

from src.core.ssh_client import SSHConnectionPool

# Configure logging
logger = logging.getLogger(__name__)


class TextProcessingTool:
    """
    Collection of text processing and analysis tools for Linux automation.

    All tools enforce read-only constraints and include comprehensive
    error handling and logging.
    """

    # Maximum file size for text processing (10MB) to prevent memory issues
    MAX_FILE_SIZE = 10 * 1024 * 1024  # 10MB

    # Maximum output lines to prevent overwhelming responses
    MAX_OUTPUT_LINES = 1000

    def __init__(self, ssh_pool: SSHConnectionPool):
        """
        Initialize text processing tool with SSH connection pool.

        Args:
            ssh_pool: SSH connection pool for server communication
        """
        self.ssh_pool = ssh_pool
        logger.info("Text processing tool initialized")

    @staticmethod
    def get_tool_definitions() -> List[Dict[str, Any]]:
        """
        Get all tool definitions for text processing operations.

        Returns:
            List of tool definition dictionaries for MCP registration
        """
        return [
            TextProcessingTool._view_file_definition(),
            TextProcessingTool._head_file_definition(),
            TextProcessingTool._tail_file_definition(),
            TextProcessingTool._grep_search_definition(),
            TextProcessingTool._word_count_definition(),
            TextProcessingTool._sort_text_definition(),
            TextProcessingTool._unique_lines_definition(),
            TextProcessingTool._diff_files_definition(),
            TextProcessingTool._cut_columns_definition(),
            TextProcessingTool._sed_substitute_definition(),
            TextProcessingTool._awk_analyze_definition(),
        ]

    # ==================== Tool Definitions ====================

    @staticmethod
    def _view_file_definition() -> Dict[str, Any]:
        """Define view file tool (cat)."""
        return {
            "name": "view_file",
            "description": "View the complete contents of a text file. "
                          "For large files, use head_file or tail_file instead.",
            "input_schema": {
                "type": "object",
                "properties": {
                    "host": {
                        "type": "string",
                        "description": "Target server hostname or IP address"
                    },
                    "path": {
                        "type": "string",
                        "description": "File path to view"
                    },
                    "line_numbers": {
                        "type": "boolean",
                        "description": "Show line numbers",
                        "default": False
                    }
                },
                "required": ["host", "path"]
            }
        }

    @staticmethod
    def _head_file_definition() -> Dict[str, Any]:
        """Define head file tool."""
        return {
            "name": "head_file",
            "description": "View the first N lines of a file. "
                          "Useful for previewing file contents or checking file headers.",
            "input_schema": {
                "type": "object",
                "properties": {
                    "host": {
                        "type": "string",
                        "description": "Target server hostname or IP address"
                    },
                    "path": {
                        "type": "string",
                        "description": "File path to view"
                    },
                    "lines": {
                        "type": "integer",
                        "description": "Number of lines to show (default: 10, max: 1000)",
                        "default": 10,
                        "minimum": 1,
                        "maximum": 1000
                    }
                },
                "required": ["host", "path"]
            }
        }

    @staticmethod
    def _tail_file_definition() -> Dict[str, Any]:
        """Define tail file tool."""
        return {
            "name": "tail_file",
            "description": "View the last N lines of a file. "
                          "Useful for viewing log files or recent additions.",
            "input_schema": {
                "type": "object",
                "properties": {
                    "host": {
                        "type": "string",
                        "description": "Target server hostname or IP address"
                    },
                    "path": {
                        "type": "string",
                        "description": "File path to view"
                    },
                    "lines": {
                        "type": "integer",
                        "description": "Number of lines to show (default: 10, max: 1000)",
                        "default": 10,
                        "minimum": 1,
                        "maximum": 1000
                    }
                },
                "required": ["host", "path"]
            }
        }

    @staticmethod
    def _grep_search_definition() -> Dict[str, Any]:
        """Define grep search tool."""
        return {
            "name": "grep_search",
            "description": "Search for text patterns in files using grep. "
                          "Supports regular expressions and various output formats.",
            "input_schema": {
                "type": "object",
                "properties": {
                    "host": {
                        "type": "string",
                        "description": "Target server hostname or IP address"
                    },
                    "pattern": {
                        "type": "string",
                        "description": "Search pattern (supports regular expressions)"
                    },
                    "path": {
                        "type": "string",
                        "description": "File or directory path to search in",
                        "default": "."
                    },
                    "recursive": {
                        "type": "boolean",
                        "description": "Search recursively in directories",
                        "default": False
                    },
                    "ignore_case": {
                        "type": "boolean",
                        "description": "Case-insensitive search",
                        "default": False
                    },
                    "invert_match": {
                        "type": "boolean",
                        "description": "Show lines that do NOT match",
                        "default": False
                    },
                    "line_number": {
                        "type": "boolean",
                        "description": "Show line numbers",
                        "default": True
                    },
                    "count_only": {
                        "type": "boolean",
                        "description": "Only show count of matching lines",
                        "default": False
                    }
                },
                "required": ["host", "pattern"]
            }
        }

    @staticmethod
    def _word_count_definition() -> Dict[str, Any]:
        """Define word count tool (wc)."""
        return {
            "name": "word_count",
            "description": "Count lines, words, and bytes in files or command output.",
            "input_schema": {
                "type": "object",
                "properties": {
                    "host": {
                        "type": "string",
                        "description": "Target server hostname or IP address"
                    },
                    "path": {
                        "type": "string",
                        "description": "File path to count"
                    },
                    "lines_only": {
                        "type": "boolean",
                        "description": "Count lines only",
                        "default": False
                    },
                    "words_only": {
                        "type": "boolean",
                        "description": "Count words only",
                        "default": False
                    },
                    "bytes_only": {
                        "type": "boolean",
                        "description": "Count bytes only",
                        "default": False
                    }
                },
                "required": ["host", "path"]
            }
        }

    @staticmethod
    def _sort_text_definition() -> Dict[str, Any]:
        """Define sort text tool."""
        return {
            "name": "sort_text",
            "description": "Sort text lines in a file. "
                          "Can sort numerically, reverse order, or by specific columns.",
            "input_schema": {
                "type": "object",
                "properties": {
                    "host": {
                        "type": "string",
                        "description": "Target server hostname or IP address"
                    },
                    "path": {
                        "type": "string",
                        "description": "File path to sort"
                    },
                    "numeric": {
                        "type": "boolean",
                        "description": "Numeric sort",
                        "default": False
                    },
                    "reverse": {
                        "type": "boolean",
                        "description": "Reverse order (descending)",
                        "default": False
                    },
                    "unique": {
                        "type": "boolean",
                        "description": "Remove duplicate lines",
                        "default": False
                    },
                    "column": {
                        "type": "integer",
                        "description": "Sort by specific column (1-based)",
                        "default": 1
                    },
                    "delimiter": {
                        "type": "string",
                        "description": "Field delimiter for column sorting",
                        "default": " "
                    }
                },
                "required": ["host", "path"]
            }
        }

    @staticmethod
    def _unique_lines_definition() -> Dict[str, Any]:
        """Define unique lines tool (uniq)."""
        return {
            "name": "unique_lines",
            "description": "Filter duplicate lines from a file or sorted input. "
                          "Shows unique lines and can count duplicates.",
            "input_schema": {
                "type": "object",
                "properties": {
                    "host": {
                        "type": "string",
                        "description": "Target server hostname or IP address"
                    },
                    "path": {
                        "type": "string",
                        "description": "File path to process"
                    },
                    "count": {
                        "type": "boolean",
                        "description": "Prefix lines by count of occurrences",
                        "default": False
                    },
                    "repeated_only": {
                        "type": "boolean",
                        "description": "Only show duplicate lines",
                        "default": False
                    },
                    "unique_only": {
                        "type": "boolean",
                        "description": "Only show unique lines (no duplicates)",
                        "default": False
                    }
                },
                "required": ["host", "path"]
            }
        }

    @staticmethod
    def _diff_files_definition() -> Dict[str, Any]:
        """Define diff files tool."""
        return {
            "name": "diff_files",
            "description": "Compare two files and show differences line by line.",
            "input_schema": {
                "type": "object",
                "properties": {
                    "host": {
                        "type": "string",
                        "description": "Target server hostname or IP address"
                    },
                    "file1": {
                        "type": "string",
                        "description": "First file path"
                    },
                    "file2": {
                        "type": "string",
                        "description": "Second file path"
                    },
                    "unified": {
                        "type": "boolean",
                        "description": "Use unified diff format (default)",
                        "default": True
                    },
                    "context_lines": {
                        "type": "integer",
                        "description": "Number of context lines to show",
                        "default": 3
                    },
                    "ignore_whitespace": {
                        "type": "boolean",
                        "description": "Ignore whitespace changes",
                        "default": False
                    }
                },
                "required": ["host", "file1", "file2"]
            }
        }

    @staticmethod
    def _cut_columns_definition() -> Dict[str, Any]:
        """Define cut columns tool."""
        return {
            "name": "cut_columns",
            "description": "Extract specific columns from text files by delimiter or character position.",
            "input_schema": {
                "type": "object",
                "properties": {
                    "host": {
                        "type": "string",
                        "description": "Target server hostname or IP address"
                    },
                    "path": {
                        "type": "string",
                        "description": "File path to process"
                    },
                    "delimiter": {
                        "type": "string",
                        "description": "Field delimiter (default: tab)",
                        "default": "\t"
                    },
                    "fields": {
                        "type": "string",
                        "description": "Fields to extract (e.g., '1,3' or '1-3')"
                    },
                    "byte_ranges": {
                        "type": "string",
                        "description": "Byte ranges to extract (e.g., '1-10,20-30')"
                    },
                    "characters": {
                        "type": "string",
                        "description": "Character ranges to extract (e.g., '1-10,20-30')"
                    }
                },
                "required": ["host", "path"]
            }
        }

    @staticmethod
    def _sed_substitute_definition() -> Dict[str, Any]:
        """Define sed substitute tool."""
        return {
            "name": "sed_substitute",
            "description": "Stream editor for text substitution and transformation (READ-ONLY). "
                          "Displays the result without modifying the original file. "
                          "Supports multiple patterns and various sed commands.",
            "input_schema": {
                "type": "object",
                "properties": {
                    "host": {
                        "type": "string",
                        "description": "Target server hostname or IP address"
                    },
                    "path": {
                        "type": "string",
                        "description": "File path to process"
                    },
                    "pattern": {
                        "type": "string",
                        "description": "Search pattern (sed format: s/find/replace/)"
                    },
                    "global_flag": {
                        "type": "boolean",
                        "description": "Replace all occurrences per line (g flag)",
                        "default": False
                    },
                    "ignore_case": {
                        "type": "boolean",
                        "description": "Case-insensitive matching (I flag)",
                        "default": False
                    },
                    "print_only_matching": {
                        "type": "boolean",
                        "description": "Only print lines that match pattern",
                        "default": False
                    },
                    "delete_lines": {
                        "type": "boolean",
                        "description": "Delete lines matching pattern",
                        "default": False
                    }
                },
                "required": ["host", "path", "pattern"]
            }
        }

    @staticmethod
    def _awk_analyze_definition() -> Dict[str, Any]:
        """Define awk analyze tool."""
        return {
            "name": "awk_analyze",
            "description": "Text analysis and pattern processing using AWK (READ-ONLY). "
                          "Displays processed output without modifying the original file. "
                          "Supports field extraction, filtering, and aggregation.",
            "input_schema": {
                "type": "object",
                "properties": {
                    "host": {
                        "type": "string",
                        "description": "Target server hostname or IP address"
                    },
                    "path": {
                        "type": "string",
                        "description": "File path to process"
                    },
                    "script": {
                        "type": "string",
                        "description": "AWK script or program"
                    },
                    "field_separator": {
                        "type": "string",
                        "description": "Field separator (default: whitespace)",
                        "default": " "
                    },
                    "pattern": {
                        "type": "string",
                        "description": "Pattern to match (optional)"
                    }
                },
                "required": ["host", "path", "script"]
            }
        }

    # ==================== Tool Handlers ====================

    async def view_file(
        self,
        host: str,
        path: str,
        line_numbers: bool = False
    ) -> str:
        """
        View complete file contents.

        Args:
            host: Target server hostname or IP
            path: File path to view
            line_numbers: Show line numbers

        Returns:
            File contents as string
        """
        # Validate path
        try:
            self.ssh_pool._validate_path(path)
        except ValueError as e:
            return f"Error: {str(e)}"

        # Build cat command
        command = f"cat {path}"

        if line_numbers:
            command = f"nl -ba {path}"

        # Execute command
        result = await self.ssh_pool.execute_command_safe(
            host=host,
            command=command,
            timeout=30
        )

        if result["success"]:
            content = result["stdout"]
            if not content:
                return f"File is empty: {path}"

            # Check file size
            line_count = len(content.split('\n'))
            if line_count > self.MAX_OUTPUT_LINES:
                return (
                    f"File has {line_count} lines (exceeds display limit of {self.MAX_OUTPUT_LINES}).\n"
                    f"Use head_file or tail_file to view portions of the file.\n"
                    f"First 50 lines:\n\n" + '\n'.join(content.split('\n')[:50])
                )

            return content
        else:
            return f"Error viewing file: {result.get('error', result['stderr'])}"

    async def head_file(
        self,
        host: str,
        path: str,
        lines: int = 10
    ) -> str:
        """
        View first N lines of a file.

        Args:
            host: Target server hostname or IP
            path: File path to view
            lines: Number of lines to show

        Returns:
            First N lines of file
        """
        # Validate path
        try:
            self.ssh_pool._validate_path(path)
        except ValueError as e:
            return f"Error: {str(e)}"

        # Limit lines
        lines = min(max(1, lines), self.MAX_OUTPUT_LINES)

        command = f"head -n {lines} {path}"

        result = await self.ssh_pool.execute_command_safe(
            host=host,
            command=command,
            timeout=30
        )

        if result["success"]:
            output = result["stdout"]
            if not output:
                return f"File is empty: {path}"
            return f"First {lines} lines of {path}:\n{output}"
        else:
            return f"Error reading file: {result.get('error', result['stderr'])}"

    async def tail_file(
        self,
        host: str,
        path: str,
        lines: int = 10
    ) -> str:
        """
        View last N lines of a file.

        Args:
            host: Target server hostname or IP
            path: File path to view
            lines: Number of lines to show

        Returns:
            Last N lines of file
        """
        # Validate path
        try:
            self.ssh_pool._validate_path(path)
        except ValueError as e:
            return f"Error: {str(e)}"

        # Limit lines
        lines = min(max(1, lines), self.MAX_OUTPUT_LINES)

        command = f"tail -n {lines} {path}"

        result = await self.ssh_pool.execute_command_safe(
            host=host,
            command=command,
            timeout=30
        )

        if result["success"]:
            output = result["stdout"]
            if not output:
                return f"File is empty: {path}"
            return f"Last {lines} lines of {path}:\n{output}"
        else:
            return f"Error reading file: {result.get('error', result['stderr'])}"

    async def grep_search(
        self,
        host: str,
        pattern: str,
        path: str = ".",
        recursive: bool = False,
        ignore_case: bool = False,
        invert_match: bool = False,
        line_number: bool = True,
        count_only: bool = False
    ) -> str:
        """
        Search for text patterns using grep.

        Args:
            host: Target server hostname or IP
            pattern: Search pattern (supports regex)
            path: File or directory path
            recursive: Recursive directory search
            ignore_case: Case-insensitive search
            invert_match: Show non-matching lines
            line_number: Show line numbers
            count_only: Show only count

        Returns:
            Search results
        """
        # Validate path
        try:
            self.ssh_pool._validate_path(path)
        except ValueError as e:
            return f"Error: {str(e)}"

        # Build grep command
        cmd_parts = ["grep"]

        if recursive:
            cmd_parts.append("-r")
        if ignore_case:
            cmd_parts.append("-i")
        if invert_match:
            cmd_parts.append("-v")
        if line_number and not count_only:
            cmd_parts.append("-n")
        if count_only:
            cmd_parts.append("-c")

        # Escape special characters in pattern
        escaped_pattern = pattern.replace("'", "'\\''")
        cmd_parts.append(f"'{escaped_pattern}'")
        cmd_parts.append(path)

        command = " ".join(cmd_parts)

        result = await self.ssh_pool.execute_command_safe(
            host=host,
            command=command,
            timeout=60
        )

        if result["success"]:
            output = result["stdout"]
            if not output or output.strip() == "":
                return f"No matches found for pattern: {pattern}"

            if count_only:
                return f"Match count: {output.strip()}"
            else:
                return f"Search results for '{pattern}' in {path}:\n{output}"
        else:
            return f"Error searching: {result.get('error', result['stderr'])}"

    async def word_count(
        self,
        host: str,
        path: str,
        lines_only: bool = False,
        words_only: bool = False,
        bytes_only: bool = False
    ) -> str:
        """
        Count lines, words, and bytes in a file.

        Args:
            host: Target server hostname or IP
            path: File path to count
            lines_only: Count lines only
            words_only: Count words only
            bytes_only: Count bytes only

        Returns:
            Word count statistics
        """
        # Validate path
        try:
            self.ssh_pool._validate_path(path)
        except ValueError as e:
            return f"Error: {str(e)}"

        # Build wc command
        cmd_parts = ["wc"]

        if lines_only:
            cmd_parts.append("-l")
        elif words_only:
            cmd_parts.append("-w")
        elif bytes_only:
            cmd_parts.append("-c")

        cmd_parts.append(path)
        command = " ".join(cmd_parts)

        result = await self.ssh_pool.execute_command_safe(
            host=host,
            command=command,
            timeout=30
        )

        if result["success"]:
            return f"Word count for {path}:\n{result['stdout'].strip()}"
        else:
            return f"Error counting: {result.get('error', result['stderr'])}"

    async def sort_text(
        self,
        host: str,
        path: str,
        numeric: bool = False,
        reverse: bool = False,
        unique: bool = False,
        column: int = 1,
        delimiter: str = " "
    ) -> str:
        """
        Sort text lines in a file.

        Args:
            host: Target server hostname or IP
            path: File path to sort
            numeric: Numeric sort
            reverse: Reverse order
            unique: Remove duplicates
            column: Sort by column
            delimiter: Field delimiter

        Returns:
            Sorted output
        """
        # Validate path
        try:
            self.ssh_pool._validate_path(path)
        except ValueError as e:
            return f"Error: {str(e)}"

        # Build sort command
        cmd_parts = ["sort"]

        if numeric:
            cmd_parts.append("-n")
        if reverse:
            cmd_parts.append("-r")
        if unique:
            cmd_parts.append("-u")

        # Add column sort if specified
        if column > 1:
            cmd_parts.append(f"-k{column}")
            # Escape delimiter for shell (quote with single quotes)
            escaped_delim = delimiter.replace("'", "'\\''")
            cmd_parts.append(f"-t'{escaped_delim}'")

        cmd_parts.append(path)
        command = " ".join(cmd_parts)

        result = await self.ssh_pool.execute_command_safe(
            host=host,
            command=command,
            timeout=60
        )

        if result["success"]:
            output = result["stdout"]
            line_count = len(output.split('\n'))

            if line_count > self.MAX_OUTPUT_LINES:
                output = '\n'.join(output.split('\n')[:self.MAX_OUTPUT_LINES])
                output += f"\n... ({line_count - self.MAX_OUTPUT_LINES} more lines not shown)"

            return f"Sorted output from {path}:\n{output}"
        else:
            return f"Error sorting: {result.get('error', result['stderr'])}"

    async def unique_lines(
        self,
        host: str,
        path: str,
        count: bool = False,
        repeated_only: bool = False,
        unique_only: bool = False
    ) -> str:
        """
        Filter duplicate lines from a file.

        Args:
            host: Target server hostname or IP
            path: File path to process
            count: Show occurrence count
            repeated_only: Show only duplicates
            unique_only: Show only unique lines

        Returns:
            Filtered output
        """
        # Validate path
        try:
            self.ssh_pool._validate_path(path)
        except ValueError as e:
            return f"Error: {str(e)}"

        # Build uniq command (requires sorted input, use sh -c for pipe)
        if count:
            command = f"sort {path} | uniq -c"
        elif repeated_only:
            command = f"sort {path} | uniq -d"
        elif unique_only:
            command = f"sort {path} | uniq -u"
        else:
            command = f"sort {path} | uniq"

        result = await self.ssh_pool.execute_command_safe(
            host=host,
            command=command,
            timeout=60
        )

        if result["success"]:
            output = result["stdout"]
            if not output.strip():
                return f"No output or all lines were unique"

            if count:
                return f"Duplicate count for {path}:\n{output}"
            else:
                return f"Unique lines from {path}:\n{output}"
        else:
            return f"Error processing: {result.get('error', result['stderr'])}"

    async def diff_files(
        self,
        host: str,
        file1: str,
        file2: str,
        unified: bool = True,
        context_lines: int = 3,
        ignore_whitespace: bool = False
    ) -> str:
        """
        Compare two files and show differences.

        Args:
            host: Target server hostname or IP
            file1: First file path
            file2: Second file path
            unified: Unified diff format
            context_lines: Context lines
            ignore_whitespace: Ignore whitespace

        Returns:
            Diff output
        """
        # Validate paths
        try:
            self.ssh_pool._validate_path(file1)
            self.ssh_pool._validate_path(file2)
        except ValueError as e:
            return f"Error: {str(e)}"

        # Build diff command
        cmd_parts = ["diff"]

        if unified:
            cmd_parts.append(f"-U{context_lines}")
        if ignore_whitespace:
            cmd_parts.append("-w")

        cmd_parts.extend([file1, file2])
        command = " ".join(cmd_parts)

        result = await self.ssh_pool.execute_command_safe(
            host=host,
            command=command,
            timeout=60
        )

        if result["success"]:
            output = result["stdout"]
            if not output.strip():
                return f"Files are identical: {file1} and {file2}"
            return f"Differences between {file1} and {file2}:\n{output}"
        else:
            return f"Error comparing files: {result.get('error', result['stderr'])}"

    async def cut_columns(
        self,
        host: str,
        path: str,
        delimiter: str = "\t",
        fields: Optional[str] = None,
        byte_ranges: Optional[str] = None,
        characters: Optional[str] = None
    ) -> str:
        """
        Extract columns from text files.

        Args:
            host: Target server hostname or IP
            path: File path to process
            delimiter: Field delimiter
            fields: Field ranges
            byte_ranges: Byte ranges
            characters: Character ranges

        Returns:
            Extracted columns
        """
        # Validate path
        try:
            self.ssh_pool._validate_path(path)
        except ValueError as e:
            return f"Error: {str(e)}"

        # Build cut command
        cmd_parts = ["cut"]

        if fields:
            # Escape delimiter for shell
            escaped_delim = delimiter.replace("'", "'\\''")
            cmd_parts.append(f"-d'{escaped_delim}'")
            cmd_parts.append(f"-f{fields}")
        elif byte_ranges:
            cmd_parts.append(f"-b{byte_ranges}")
        elif characters:
            cmd_parts.append(f"-c{characters}")
        else:
            return "Error: Must specify fields, byte_ranges, or characters"

        cmd_parts.append(path)
        command = " ".join(cmd_parts)

        result = await self.ssh_pool.execute_command_safe(
            host=host,
            command=command,
            timeout=60
        )

        if result["success"]:
            output = result["stdout"]
            if not output.strip():
                return f"No output from cut command"
            return f"Extracted columns from {path}:\n{output}"
        else:
            return f"Error extracting columns: {result.get('error', result['stderr'])}"

    async def sed_substitute(
        self,
        host: str,
        path: str,
        pattern: str,
        global_flag: bool = False,
        ignore_case: bool = False,
        print_only_matching: bool = False,
        delete_lines: bool = False
    ) -> str:
        """
        Stream editor substitution (read-only display).

        Args:
            host: Target server hostname or IP
            path: File path to process
            pattern: Sed pattern
            global_flag: Global replacement (g flag)
            ignore_case: Case-insensitive
            print_only_matching: Print only matching lines
            delete_lines: Delete matching lines

        Returns:
            Processed output
        """
        # Validate path
        try:
            self.ssh_pool._validate_path(path)
        except ValueError as e:
            return f"Error: {str(e)}"

        # Build sed command
        cmd_parts = ["sed"]

        if delete_lines:
            # Delete lines matching pattern
            escaped_pattern = pattern.replace("'", "'\\''")
            cmd_parts.append(f"'{escaped_pattern}d'")
        elif print_only_matching:
            # Print only matching lines
            escaped_pattern = pattern.replace("'", "'\\''")
            cmd_parts.append(f"-n '{escaped_pattern}p'")
        else:
            # Substitute pattern
            sed_pattern = pattern
            if global_flag:
                sed_pattern += "g"
            if ignore_case:
                sed_pattern += "I"
            escaped_pattern = sed_pattern.replace("'", "'\\''")
            cmd_parts.append(f"'{escaped_pattern}'")

        cmd_parts.append(path)
        command = " ".join(cmd_parts)

        result = await self.ssh_pool.execute_command_safe(
            host=host,
            command=command,
            timeout=60
        )

        if result["success"]:
            output = result["stdout"]
            if not output.strip():
                return f"No output (all lines may have been filtered or file is empty)"

            line_count = len(output.split('\n'))
            if line_count > self.MAX_OUTPUT_LINES:
                output = '\n'.join(output.split('\n')[:self.MAX_OUTPUT_LINES])
                output += f"\n... ({line_count - self.MAX_OUTPUT_LINES} more lines not shown)"

            return f"SED processed output from {path}:\n{output}"
        else:
            return f"Error processing with SED: {result.get('error', result['stderr'])}"

    async def awk_analyze(
        self,
        host: str,
        path: str,
        script: str,
        field_separator: str = " ",
        pattern: Optional[str] = None
    ) -> str:
        """
        Text analysis using AWK.

        Args:
            host: Target server hostname or IP
            path: File path to process
            script: AWK script
            field_separator: Field separator
            pattern: Optional pattern to match

        Returns:
            Analyzed output
        """
        # Validate path
        try:
            self.ssh_pool._validate_path(path)
        except ValueError as e:
            return f"Error: {str(e)}"

        # Build awk command - use sh -c for complex quoting
        escaped_script = script.replace("'", "'\\''")
        escaped_sep = field_separator.replace("'", "'\\''")

        if pattern:
            escaped_pattern = pattern.replace("'", "'\\''")
            # Use sh -c to handle complex quoting
            awk_prog = f"{escaped_pattern} {{{escaped_script}}}"
            command = f"sh -c \"awk -F'{escaped_sep}' '{awk_prog}' {path}\""
        else:
            # Use sh -c to handle complex quoting
            command = f"sh -c \"awk -F'{escaped_sep}' '{escaped_script}' {path}\""

        result = await self.ssh_pool.execute_command_safe(
            host=host,
            command=command,
            timeout=60
        )

        if result["success"]:
            output = result["stdout"]
            if not output.strip():
                return f"No output from AWK command"

            line_count = len(output.split('\n'))
            if line_count > self.MAX_OUTPUT_LINES:
                output = '\n'.join(output.split('\n')[:self.MAX_OUTPUT_LINES])
                output += f"\n... ({line_count - self.MAX_OUTPUT_LINES} more lines not shown)"

            return f"AWK analysis of {path}:\n{output}"
        else:
            return f"Error analyzing with AWK: {result.get('error', result['stderr'])}"


def register_text_tools(ssh_pool: SSHConnectionPool) -> Dict[str, Any]:
    """
    Register all text processing tools with MCP server.

    Args:
        ssh_pool: SSH connection pool instance

    Returns:
        Dictionary mapping tool names to their handlers
    """
    tool_manager = TextProcessingTool(ssh_pool)
    tools = {}

    # Get all tool definitions
    definitions = tool_manager.get_tool_definitions()

    # Map tool names to handler methods
    tool_map = {
        "view_file": tool_manager.view_file,
        "head_file": tool_manager.head_file,
        "tail_file": tool_manager.tail_file,
        "grep_search": tool_manager.grep_search,
        "word_count": tool_manager.word_count,
        "sort_text": tool_manager.sort_text,
        "unique_lines": tool_manager.unique_lines,
        "diff_files": tool_manager.diff_files,
        "cut_columns": tool_manager.cut_columns,
        "sed_substitute": tool_manager.sed_substitute,
        "awk_analyze": tool_manager.awk_analyze,
    }

    for definition in definitions:
        tool_name = definition["name"]
        tools[tool_name] = {
            "definition": definition,
            "handler": tool_map.get(tool_name)
        }

    logger.info(f"Registered {len(tools)} text processing tools")
    return tools

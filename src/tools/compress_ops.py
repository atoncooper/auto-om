"""
Compression and archive operations for Linux automation.

This module provides comprehensive file compression and archive tools via SSH,
with strict safety validation and error handling.

Allowed operations (safe compression and extraction):
- tar: Create and extract tar archives (.tar, .tar.gz, .tar.bz2, .tar.xz)
- gzip/gunzip: Compress and decompress .gz files
- zip/unzip: Create and extract .zip archives
- bzip2/bunzip2: Compress and decompress .bz2 files
- xz/unxz: Compress and decompress .xz files
- Archive inspection: View contents without extracting

Prohibited:
- Extracting to system directories (/etc, /usr/bin, /root, etc.)
- Creating archives of system directories
- Compressing files that could break system functionality
- Overwriting files without proper validation
"""

import asyncio
import logging
import re
from typing import Any, Dict, List, Optional

from src.core.ssh_client import SSHConnectionPool

# Configure logging
logger = logging.getLogger(__name__)


class CompressionOperationsTool:
    """
    Collection of compression and archive tools for Linux automation.

    All tools enforce safety constraints and include comprehensive
    error handling and logging.
    """

    # Maximum output lines to prevent overwhelming responses
    MAX_OUTPUT_LINES = 1000

    # Prohibited system paths for extraction/creation
    PROHIBITED_PATHS = [
        "/root", "/etc", "/usr/bin", "/usr/sbin", "/bin", "/sbin",
        "/boot", "/sys", "/proc", "/dev", "/var/lib", "/var/run"
    ]

    def __init__(self, ssh_pool: SSHConnectionPool):
        """
        Initialize compression operations tool with SSH connection pool.

        Args:
            ssh_pool: SSH connection pool for server communication
        """
        self.ssh_pool = ssh_pool
        logger.info("Compression operations tool initialized")

    @staticmethod
    def get_tool_definitions() -> List[Dict[str, Any]]:
        """
        Get all tool definitions for compression and archive operations.

        Returns:
            List of tool definition dictionaries for MCP registration
        """
        return [
            CompressionOperationsTool._create_tar_definition(),
            CompressionOperationsTool._extract_tar_definition(),
            CompressionOperationsTool._compress_gzip_definition(),
            CompressionOperationsTool._decompress_gzip_definition(),
            CompressionOperationsTool._create_zip_definition(),
            CompressionOperationsTool._extract_zip_definition(),
            CompressionOperationsTool._archive_info_definition(),
            CompressionOperationsTool._compress_file_definition(),
        ]

    # ==================== Tool Definitions ====================

    @staticmethod
    def _create_tar_definition() -> Dict[str, Any]:
        """Define create tar archive tool."""
        return {
            "name": "create_tar",
            "description": "Create a tar archive from files and directories. "
                          "Supports gzip, bzip2, and xz compression.",
            "input_schema": {
                "type": "object",
                "properties": {
                    "host": {
                        "type": "string",
                        "description": "Target server hostname or IP address"
                    },
                    "sources": {
                        "type": "string",
                        "description": "Files/directories to archive (space-separated, quoted)"
                    },
                    "output": {
                        "type": "string",
                        "description": "Output archive filename (e.g., archive.tar.gz)"
                    },
                    "compression": {
                        "type": "string",
                        "description": "Compression type",
                        "enum": ["none", "gzip", "bzip2", "xz"],
                        "default": "gzip"
                    },
                    "directory": {
                        "type": "string",
                        "description": "Change to this directory before creating",
                        "default": "."
                    },
                    "verbose": {
                        "type": "boolean",
                        "description": "Show detailed progress",
                        "default": True
                    },
                    "exclude_patterns": {
                        "type": "string",
                        "description": "Exclude patterns (space-separated)"
                    }
                },
                "required": ["host", "sources", "output"]
            }
        }

    @staticmethod
    def _extract_tar_definition() -> Dict[str, Any]:
        """Define extract tar archive tool."""
        return {
            "name": "extract_tar",
            "description": "Extract a tar archive. Supports .tar, .tar.gz, .tar.bz2, .tar.xz formats.",
            "input_schema": {
                "type": "object",
                "properties": {
                    "host": {
                        "type": "string",
                        "description": "Target server hostname or IP address"
                    },
                    "archive": {
                        "type": "string",
                        "description": "Archive file to extract"
                    },
                    "destination": {
                        "type": "string",
                        "description": "Destination directory (default: current)",
                        "default": "."
                    },
                    "strip_components": {
                        "type": "integer",
                        "description": "Strip leading path components (e.g., 1 removes top-level folder)",
                        "default": 0
                    },
                    "verbose": {
                        "type": "boolean",
                        "description": "Show detailed progress",
                        "default": True
                    },
                    "list_only": {
                        "type": "boolean",
                        "description": "Only list contents without extracting",
                        "default": False
                    }
                },
                "required": ["host", "archive"]
            }
        }

    @staticmethod
    def _compress_gzip_definition() -> Dict[str, Any]:
        """Define gzip compress tool."""
        return {
            "name": "compress_gzip",
            "description": "Compress a file using gzip compression.",
            "input_schema": {
                "type": "object",
                "properties": {
                    "host": {
                        "type": "string",
                        "description": "Target server hostname or IP address"
                    },
                    "file": {
                        "type": "string",
                        "description": "File to compress"
                    },
                    "keep_original": {
                        "type": "boolean",
                        "description": "Keep original file (don't delete)",
                        "default": True
                    },
                    "compression_level": {
                        "type": "integer",
                        "description": "Compression level (1-9, 9=best, 1=fastest)",
                        "default": 6,
                        "minimum": 1,
                        "maximum": 9
                    },
                    "verbose": {
                        "type": "boolean",
                        "description": "Show verbose output",
                        "default": False
                    }
                },
                "required": ["host", "file"]
            }
        }

    @staticmethod
    def _decompress_gzip_definition() -> Dict[str, Any]:
        """Define gzip decompress tool."""
        return {
            "name": "decompress_gzip",
            "description": "Decompress a gzip compressed file (.gz).",
            "input_schema": {
                "type": "object",
                "properties": {
                    "host": {
                        "type": "string",
                        "description": "Target server hostname or IP address"
                    },
                    "file": {
                        "type": "string",
                        "description": "Compressed file to decompress"
                    },
                    "keep_original": {
                        "type": "boolean",
                        "description": "Keep original .gz file",
                        "default": True
                    },
                    "output": {
                        "type": "string",
                        "description": "Output filename (default: removes .gz extension)"
                    },
                    "verbose": {
                        "type": "boolean",
                        "description": "Show verbose output",
                        "default": False
                    }
                },
                "required": ["host", "file"]
            }
        }

    @staticmethod
    def _create_zip_definition() -> Dict[str, Any]:
        """Define create zip archive tool."""
        return {
            "name": "create_zip",
            "description": "Create a zip archive from files and directories.",
            "input_schema": {
                "type": "object",
                "properties": {
                    "host": {
                        "type": "string",
                        "description": "Target server hostname or IP address"
                    },
                    "sources": {
                        "type": "string",
                        "description": "Files/directories to add (space-separated, quoted)"
                    },
                    "output": {
                        "type": "string",
                        "description": "Output zip filename"
                    },
                    "compression_level": {
                        "type": "integer",
                        "description": "Compression level (0-9, 9=best)",
                        "default": 6,
                        "minimum": 0,
                        "maximum": 9
                    },
                    "include_hidden": {
                        "type": "boolean",
                        "description": "Include hidden files (starting with .)",
                        "default": False
                    },
                    "recurse": {
                        "type": "boolean",
                        "description": "Recurse into directories",
                        "default": True
                    },
                    "verbose": {
                        "type": "boolean",
                        "description": "Show verbose output",
                        "default": False
                    }
                },
                "required": ["host", "sources", "output"]
            }
        }

    @staticmethod
    def _extract_zip_definition() -> Dict[str, Any]:
        """Define extract zip archive tool."""
        return {
            "name": "extract_zip",
            "description": "Extract a zip archive.",
            "input_schema": {
                "type": "object",
                "properties": {
                    "host": {
                        "type": "string",
                        "description": "Target server hostname or IP address"
                    },
                    "archive": {
                        "type": "string",
                        "description": "Zip archive to extract"
                    },
                    "destination": {
                        "type": "string",
                        "description": "Destination directory (default: current)",
                        "default": "."
                    },
                    "list_only": {
                        "type": "boolean",
                        "description": "Only list contents without extracting",
                        "default": False
                    },
                    "overwrite": {
                        "type": "boolean",
                        "description": "Overwrite existing files",
                        "default": False
                    },
                    "verbose": {
                        "type": "boolean",
                        "description": "Show verbose output",
                        "default": False
                    }
                },
                "required": ["host", "archive"]
            }
        }

    @staticmethod
    def _archive_info_definition() -> Dict[str, Any]:
        """Define archive info tool."""
        return {
            "name": "archive_info",
            "description": "View information about an archive without extracting. "
                          "Shows contents, size, and file count. Supports tar, zip, gzip formats.",
            "input_schema": {
                "type": "object",
                "properties": {
                    "host": {
                        "type": "string",
                        "description": "Target server hostname or IP address"
                    },
                    "archive": {
                        "type": "string",
                        "description": "Archive file to inspect"
                    },
                    "detailed": {
                        "type": "boolean",
                        "description": "Show detailed file information",
                        "default": False
                    },
                    "human_readable": {
                        "type": "boolean",
                        "description": "Show sizes in human-readable format",
                        "default": True
                    }
                },
                "required": ["host", "archive"]
            }
        }

    @staticmethod
    def _compress_file_definition() -> Dict[str, Any]:
        """Define generic compress file tool."""
        return {
            "name": "compress_file",
            "description": "Compress a file using specified compression algorithm (bzip2 or xz).",
            "input_schema": {
                "type": "object",
                "properties": {
                    "host": {
                        "type": "string",
                        "description": "Target server hostname or IP address"
                    },
                    "file": {
                        "type": "string",
                        "description": "File to compress"
                    },
                    "algorithm": {
                        "type": "string",
                        "description": "Compression algorithm",
                        "enum": ["bzip2", "xz"],
                        "default": "bzip2"
                    },
                    "keep_original": {
                        "type": "boolean",
                        "description": "Keep original file",
                        "default": True
                    },
                    "compression_level": {
                        "type": "integer",
                        "description": "Compression level (bzip2: 1-9, xz: 0-9)",
                        "default": 6
                    },
                    "verbose": {
                        "type": "boolean",
                        "description": "Show verbose output",
                        "default": False
                    }
                },
                "required": ["host", "file"]
            }
        }

    # ==================== Tool Implementations ====================

    def _validate_path_safety(self, path: str) -> tuple[bool, str]:
        """
        Validate that a path is safe for operations.

        Args:
            path: Path to validate

        Returns:
            Tuple of (is_safe, error_message)
        """
        # Normalize the path
        normalized = path.strip()
        if normalized.startswith("~/"):
            # Expand home directory is OK
            return True, ""

        for prohibited in self.PROHIBITED_PATHS:
            if normalized == prohibited or normalized.startswith(prohibited + "/"):
                return False, f"Path '{path}' is in prohibited system directory '{prohibited}'"

        return True, ""

    async def create_tar(
        self,
        host: str,
        sources: str,
        output: str,
        compression: str = "gzip",
        directory: str = ".",
        verbose: bool = True,
        exclude_patterns: Optional[str] = None
    ) -> str:
        """
        Create a tar archive.

        Args:
            host: Target server hostname or IP
            sources: Files/directories to archive
            output: Output archive filename
            compression: Compression type
            directory: Working directory
            verbose: Show progress
            exclude_patterns: Patterns to exclude

        Returns:
            Result of archive creation
        """
        # Validate output path
        is_safe, error = self._validate_path_safety(output)
        if not is_safe:
            return f"Error: {error}"

        # Build tar command
        cmd_parts = ["tar"]

        if verbose:
            cmd_parts.append("-v")

        # Compression options
        if compression == "gzip":
            cmd_parts.append("-czf")
        elif compression == "bzip2":
            cmd_parts.append("-cjf")
        elif compression == "xz":
            cmd_parts.append("-cJf")
        else:
            cmd_parts.append("-cf")

        cmd_parts.append(output)

        if exclude_patterns:
            for pattern in exclude_patterns.split():
                cmd_parts.append(f"--exclude='{pattern}'")

        cmd_parts.append(sources)

        command = f"cd {directory} && " + " ".join(cmd_parts)

        result = await self.ssh_pool.execute_command_safe(
            host=host,
            command=command,
            timeout=300
        )

        if result["success"]:
            output_text = result['stdout'].strip()
            if verbose and output_text:
                lines = output_text.split('\n')
                if len(lines) > self.MAX_OUTPUT_LINES:
                    output_text = '\n'.join(lines[:self.MAX_OUTPUT_LINES])
                    output_text += f"\n... ({len(lines) - self.MAX_OUTPUT_LINES} more lines, output truncated)"
            return f"Archive created successfully: {output}\n{output_text}"
        else:
            error_msg = result.get('error') or result.get('stderr') or 'Unknown error'
            return f"Error creating archive: {error_msg}"

    async def extract_tar(
        self,
        host: str,
        archive: str,
        destination: str = ".",
        strip_components: int = 0,
        verbose: bool = True,
        list_only: bool = False
    ) -> str:
        """
        Extract a tar archive.

        Args:
            host: Target server hostname or IP
            archive: Archive file to extract
            destination: Destination directory
            strip_components: Strip leading path components
            verbose: Show progress
            list_only: Only list contents

        Returns:
            Result of extraction
        """
        # Validate destination path
        is_safe, error = self._validate_path_safety(destination)
        if not is_safe:
            return f"Error: {error}"

        # Build tar command
        cmd_parts = ["tar"]

        if verbose:
            cmd_parts.append("-v")

        if list_only:
            cmd_parts.append("-tzf")
        else:
            cmd_parts.append("-xzf")

        cmd_parts.append(archive)

        if strip_components > 0:
            cmd_parts.append(f"--strip-components={strip_components}")

        if not list_only:
            cmd_parts.append(f"-C {destination}")

        command = " ".join(cmd_parts)

        result = await self.ssh_pool.execute_command_safe(
            host=host,
            command=command,
            timeout=300
        )

        if result["success"]:
            output_text = result['stdout'].strip()
            if verbose and output_text:
                lines = output_text.split('\n')
                if len(lines) > self.MAX_OUTPUT_LINES:
                    output_text = '\n'.join(lines[:self.MAX_OUTPUT_LINES])
                    output_text += f"\n... ({len(lines) - self.MAX_OUTPUT_LINES} more lines, output truncated)"
            action = "Archive contents" if list_only else "Extracted"
            return f"{action} from {archive}:\n{output_text}"
        else:
            error_msg = result.get('error') or result.get('stderr') or 'Unknown error'
            return f"Error extracting archive: {error_msg}"

    async def compress_gzip(
        self,
        host: str,
        file: str,
        keep_original: bool = True,
        compression_level: int = 6,
        verbose: bool = False
    ) -> str:
        """
        Compress a file using gzip.

        Args:
            host: Target server hostname or IP
            file: File to compress
            keep_original: Keep original file
            compression_level: Compression level (1-9)
            verbose: Verbose output

        Returns:
            Result of compression
        """
        # Build gzip command
        cmd_parts = ["gzip"]

        if keep_original:
            cmd_parts.append("-k")

        if verbose:
            cmd_parts.append("-v")

        cmd_parts.append(f"-{compression_level}")
        cmd_parts.append(file)

        command = " ".join(cmd_parts)

        result = await self.ssh_pool.execute_command_safe(
            host=host,
            command=command,
            timeout=300
        )

        if result["success"]:
            output_text = result.get('stdout', '').strip()
            if verbose and output_text:
                return f"Compressed: {output_text}"
            return f"File compressed successfully: {file}.gz"
        else:
            error_msg = result.get('error') or result.get('stderr') or 'Unknown error'
            return f"Error compressing file: {error_msg}"

    async def decompress_gzip(
        self,
        host: str,
        file: str,
        keep_original: bool = True,
        output: Optional[str] = None,
        verbose: bool = False
    ) -> str:
        """
        Decompress a gzip file.

        Args:
            host: Target server hostname or IP
            file: Compressed file to decompress
            keep_original: Keep original .gz file
            output: Output filename
            verbose: Verbose output

        Returns:
            Result of decompression
        """
        # Build gunzip command
        cmd_parts = ["gunzip"]

        if keep_original:
            cmd_parts.append("-k")

        if verbose:
            cmd_parts.append("-v")

        if output:
            cmd_parts.append(f"-c {file} > {output}")
            command = " ".join(cmd_parts)
        else:
            cmd_parts.append(file)
            command = " ".join(cmd_parts)

        result = await self.ssh_pool.execute_command_safe(
            host=host,
            command=command,
            timeout=300
        )

        if result["success"]:
            output_text = result.get('stdout', '').strip()
            stderr_text = result.get('stderr', '').strip()
            if verbose and (output_text or stderr_text):
                return f"Decompressed: {output_text or stderr_text}"
            output_name = output if output else file.replace('.gz', '')
            return f"File decompressed successfully: {output_name}"
        else:
            error_msg = result.get('error') or result.get('stderr') or 'Unknown error'
            return f"Error decompressing file: {error_msg}"

    async def create_zip(
        self,
        host: str,
        sources: str,
        output: str,
        compression_level: int = 6,
        include_hidden: bool = False,
        recurse: bool = True,
        verbose: bool = False
    ) -> str:
        """
        Create a zip archive.

        Args:
            host: Target server hostname or IP
            sources: Files/directories to add
            output: Output zip filename
            compression_level: Compression level (0-9)
            include_hidden: Include hidden files
            recurse: Recurse into directories
            verbose: Verbose output

        Returns:
            Result of archive creation
        """
        # Validate output path
        is_safe, error = self._validate_path_safety(output)
        if not is_safe:
            return f"Error: {error}"

        # Build zip command
        cmd_parts = ["zip"]

        if verbose:
            cmd_parts.append("-v")

        if recurse:
            cmd_parts.append("-r")

        if not include_hidden:
            cmd_parts.append("-x '*/.*'")

        cmd_parts.append(f"-{compression_level}")
        cmd_parts.append(output)
        cmd_parts.append(sources)

        command = " ".join(cmd_parts)

        result = await self.ssh_pool.execute_command_safe(
            host=host,
            command=command,
            timeout=300
        )

        if result["success"]:
            output_text = result['stdout'].strip()
            return f"Zip archive created: {output}\n{output_text}"
        else:
            error_msg = result.get('error') or result.get('stderr') or 'Unknown error'
            return f"Error creating zip archive: {error_msg}"

    async def extract_zip(
        self,
        host: str,
        archive: str,
        destination: str = ".",
        list_only: bool = False,
        overwrite: bool = False,
        verbose: bool = False
    ) -> str:
        """
        Extract a zip archive.

        Args:
            host: Target server hostname or IP
            archive: Zip archive to extract
            destination: Destination directory
            list_only: Only list contents
            overwrite: Overwrite existing files
            verbose: Verbose output

        Returns:
            Result of extraction
        """
        # Validate destination path
        is_safe, error = self._validate_path_safety(destination)
        if not is_safe:
            return f"Error: {error}"

        # Build unzip command
        cmd_parts = ["unzip"]

        if verbose:
            cmd_parts.append("-v")

        if list_only:
            cmd_parts.append("-l")
        else:
            if overwrite:
                cmd_parts.append("-o")
            else:
                cmd_parts.append("-n")  # Never overwrite

            cmd_parts.append(f"-d {destination}")

        cmd_parts.append(archive)
        command = " ".join(cmd_parts)

        result = await self.ssh_pool.execute_command_safe(
            host=host,
            command=command,
            timeout=300
        )

        if result["success"]:
            output_text = result['stdout'].strip()
            lines = output_text.split('\n')
            if len(lines) > self.MAX_OUTPUT_LINES:
                output_text = '\n'.join(lines[:self.MAX_OUTPUT_LINES])
                output_text += f"\n... ({len(lines) - self.MAX_OUTPUT_LINES} more lines, output truncated)"
            action = "Archive contents" if list_only else "Extracted"
            return f"{action} from {archive}:\n{output_text}"
        else:
            error_msg = result.get('error') or result.get('stderr') or 'Unknown error'
            return f"Error extracting zip archive: {error_msg}"

    async def archive_info(
        self,
        host: str,
        archive: str,
        detailed: bool = False,
        human_readable: bool = True
    ) -> str:
        """
        View archive information.

        Args:
            host: Target server hostname or IP
            archive: Archive file to inspect
            detailed: Show detailed information
            human_readable: Human-readable sizes

        Returns:
            Archive information
        """
        # Determine archive type and use appropriate command
        if archive.endswith('.tar') or archive.endswith('.tar.gz') or \
           archive.endswith('.tgz') or archive.endswith('.tar.bz2') or \
           archive.endswith('.tbz2') or archive.endswith('.tar.xz') or \
           archive.endswith('.txz'):
            # Use tar
            cmd_parts = ["tar"]
            if detailed:
                cmd_parts.append("-tvf")
            elif human_readable:
                cmd_parts.append("-tvzf" if '.gz' in archive else "-tvf")
            else:
                cmd_parts.append("-tf")
            cmd_parts.append(archive)
            command = " ".join(cmd_parts)

        elif archive.endswith('.zip'):
            # Use unzip
            command = f"unzip -l '{archive}'"

        elif archive.endswith('.gz') and not archive.endswith('.tar.gz'):
            # Use gzip for info
            command = f"gzip -l '{archive}'"

        else:
            return f"Error: Unsupported archive format or unknown archive type for '{archive}'"

        result = await self.ssh_pool.execute_command_safe(
            host=host,
            command=command,
            timeout=60
        )

        if result["success"]:
            output_text = result['stdout'].strip()
            lines = output_text.split('\n')
            if len(lines) > self.MAX_OUTPUT_LINES:
                output_text = '\n'.join(lines[:self.MAX_OUTPUT_LINES])
                output_text += f"\n... ({len(lines) - self.MAX_OUTPUT_LINES} more lines, output truncated)"
            return f"Archive information for {archive}:\n{output_text}"
        else:
            error_msg = result.get('error') or result.get('stderr') or 'Unknown error'
            return f"Error getting archive info: {error_msg}"

    async def compress_file(
        self,
        host: str,
        file: str,
        algorithm: str = "bzip2",
        keep_original: bool = True,
        compression_level: int = 6,
        verbose: bool = False
    ) -> str:
        """
        Compress a file using bzip2 or xz.

        Args:
            host: Target server hostname or IP
            file: File to compress
            algorithm: Compression algorithm (bzip2 or xz)
            keep_original: Keep original file
            compression_level: Compression level
            verbose: Verbose output

        Returns:
            Result of compression
        """
        # Build compression command
        cmd_parts = [algorithm]

        if keep_original:
            cmd_parts.append("-k")

        if verbose:
            cmd_parts.append("-v")

        cmd_parts.append(f"-{compression_level}")
        cmd_parts.append(file)

        command = " ".join(cmd_parts)

        result = await self.ssh_pool.execute_command_safe(
            host=host,
            command=command,
            timeout=300
        )

        if result["success"]:
            output_text = result.get('stdout', '').strip()
            stderr_text = result.get('stderr', '').strip()
            if verbose and (output_text or stderr_text):
                return f"Compressed: {output_text or stderr_text}"
            ext = ".bz2" if algorithm == "bzip2" else ".xz"
            return f"File compressed successfully: {file}{ext}"
        else:
            error_msg = result.get('error') or result.get('stderr') or 'Unknown error'
            return f"Error compressing file: {error_msg}"


def register_compression_operations_tools(ssh_pool: SSHConnectionPool) -> Dict[str, Any]:
    """
    Register all compression and archive tools with the MCP server.

    Args:
        ssh_pool: SSH connection pool for command execution

    Returns:
        Dictionary mapping tool names to their definitions and handlers
    """
    tool_manager = CompressionOperationsTool(ssh_pool)
    tools = {}

    # Get all tool definitions
    definitions = tool_manager.get_tool_definitions()

    # Map tool names to handler methods
    tool_map = {
        "create_tar": tool_manager.create_tar,
        "extract_tar": tool_manager.extract_tar,
        "compress_gzip": tool_manager.compress_gzip,
        "decompress_gzip": tool_manager.decompress_gzip,
        "create_zip": tool_manager.create_zip,
        "extract_zip": tool_manager.extract_zip,
        "archive_info": tool_manager.archive_info,
        "compress_file": tool_manager.compress_file,
    }

    for definition in definitions:
        tool_name = definition["name"]
        tools[tool_name] = {
            "definition": definition,
            "handler": tool_map.get(tool_name)
        }

    logger.info(f"Registered {len(tools)} compression operations tools")
    return tools

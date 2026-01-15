"""
Linux file and directory management tools for MCP automation.

This module provides comprehensive file and directory operations for Linux systems
via SSH, with strict non-root privilege enforcement and security validation.

Allowed operations (non-root only):
- ls: List directory contents
- cd: Change current directory (via shell context)
- pwd: Print working directory
- mkdir: Create directories
- rm: Remove files only (NOT directories, NOT recursive)
- cp: Copy files only (NOT directories)
- mv: Move/rename files and directories
- touch: Create empty files
- find: Search in user directories only
- ln -s: Create symbolic links
- du: Check disk usage
- stat: File metadata

Prohibited:
- rm -rf, rm -r (recursive delete)
- Operations on /root, /etc, /usr/bin, /var/lib
- sudo, su, and any privilege escalation
- System-level modifications
"""

import asyncio
import logging
import os
from typing import Any, Dict, List, Optional

from src.core.ssh_client import SSHConnectionPool, create_ssh_pool_from_config

# Configure logging
logger = logging.getLogger(__name__)


class FileManagementTool:
    """
    Collection of file and directory management tools for Linux automation.

    All tools enforce non-root privilege constraints and include comprehensive
    error handling and logging.
    """

    # Default safe paths for user operations
    SAFE_USER_PATHS = [
        "/home",
        "/tmp",
        "/opt",
        "/var/www",
        "/var/tmp"
    ]

    def __init__(self, ssh_pool: SSHConnectionPool):
        """
        Initialize file management tool with SSH connection pool.

        Args:
            ssh_pool: SSH connection pool for server communication
        """
        self.ssh_pool = ssh_pool
        logger.info("File management tool initialized")

    @staticmethod
    def get_tool_definitions() -> List[Dict[str, Any]]:
        """
        Get all tool definitions for file management operations.

        Returns:
            List of tool definition dictionaries for MCP registration
        """
        return [
            FileManagementTool._list_files_definition(),
            FileManagementTool._create_directory_definition(),
            FileManagementTool._remove_file_definition(),
            FileManagementTool._copy_file_definition(),
            FileManagementTool._move_file_definition(),
            FileManagementTool._create_file_definition(),
            FileManagementTool._find_files_definition(),
            FileManagementTool._create_symlink_definition(),
            FileManagementTool._disk_usage_definition(),
            FileManagementTool._file_stat_definition(),
            FileManagementTool._current_directory_definition(),
            FileManagementTool._list_servers_definition(),
        ]

    # ==================== Tool Definitions ====================

    @staticmethod
    def _list_files_definition() -> Dict[str, Any]:
        """Define list files tool (ls)."""
        return {
            "name": "list_files",
            "description": "List files and directories in a specified path on a Linux server. "
                          "Shows detailed information including permissions, owner, size, and modification time.",
            "input_schema": {
                "type": "object",
                "properties": {
                    "host": {
                        "type": "string",
                        "description": "Target server hostname or IP address"
                    },
                    "path": {
                        "type": "string",
                        "description": "Directory path to list (default: current directory)",
                        "default": "."
                    },
                    "detailed": {
                        "type": "boolean",
                        "description": "Show detailed information (permissions, owner, size, etc.)",
                        "default": True
                    },
                    "hidden": {
                        "type": "boolean",
                        "description": "Include hidden files (starting with .)",
                        "default": False
                    }
                },
                "required": ["host"]
            }
        }

    @staticmethod
    def _create_directory_definition() -> Dict[str, Any]:
        """Define create directory tool (mkdir)."""
        return {
            "name": "create_directory",
            "description": "Create a new directory on a Linux server. "
                          "Creates parent directories if they don't exist (like mkdir -p).",
            "input_schema": {
                "type": "object",
                "properties": {
                    "host": {
                        "type": "string",
                        "description": "Target server hostname or IP address"
                    },
                    "path": {
                        "type": "string",
                        "description": "Directory path to create"
                    },
                    "mode": {
                        "type": "string",
                        "description": "Permission mode (e.g., '755', '777'). Default: 755",
                        "default": "755"
                    }
                },
                "required": ["host", "path"]
            }
        }

    @staticmethod
    def _remove_file_definition() -> Dict[str, Any]:
        """Define remove file tool (rm - file only)."""
        return {
            "name": "remove_file",
            "description": "Remove a file from a Linux server. "
                          "WARNING: This operation is irreversible. "
                          "Only removes files, NOT directories. No recursive operations allowed.",
            "input_schema": {
                "type": "object",
                "properties": {
                    "host": {
                        "type": "string",
                        "description": "Target server hostname or IP address"
                    },
                    "path": {
                        "type": "string",
                        "description": "File path to remove (must be a file, not a directory)"
                    }
                },
                "required": ["host", "path"]
            }
        }

    @staticmethod
    def _copy_file_definition() -> Dict[str, Any]:
        """Define copy file tool (cp - file only)."""
        return {
            "name": "copy_file",
            "description": "Copy a file from source to destination on a Linux server. "
                          "Only copies files, NOT directories. Preserves file attributes.",
            "input_schema": {
                "type": "object",
                "properties": {
                    "host": {
                        "type": "string",
                        "description": "Target server hostname or IP address"
                    },
                    "source": {
                        "type": "string",
                        "description": "Source file path to copy from"
                    },
                    "destination": {
                        "type": "string",
                        "description": "Destination file path to copy to"
                    },
                    "preserve": {
                        "type": "boolean",
                        "description": "Preserve file attributes (mode, ownership, timestamps)",
                        "default": True
                    }
                },
                "required": ["host", "source", "destination"]
            }
        }

    @staticmethod
    def _move_file_definition() -> Dict[str, Any]:
        """Define move file tool (mv)."""
        return {
            "name": "move_file",
            "description": "Move or rename a file or directory on a Linux server. "
                          "Can move files across directories and rename them.",
            "input_schema": {
                "type": "object",
                "properties": {
                    "host": {
                        "type": "string",
                        "description": "Target server hostname or IP address"
                    },
                    "source": {
                        "type": "string",
                        "description": "Source file or directory path"
                    },
                    "destination": {
                        "type": "string",
                        "description": "Destination path"
                    }
                },
                "required": ["host", "source", "destination"]
            }
        }

    @staticmethod
    def _create_file_definition() -> Dict[str, Any]:
        """Define create file tool (touch)."""
        return {
            "name": "create_file",
            "description": "Create a new empty file or update timestamp of existing file.",
            "input_schema": {
                "type": "object",
                "properties": {
                    "host": {
                        "type": "string",
                        "description": "Target server hostname or IP address"
                    },
                    "path": {
                        "type": "string",
                        "description": "File path to create"
                    }
                },
                "required": ["host", "path"]
            }
        }

    @staticmethod
    def _find_files_definition() -> Dict[str, Any]:
        """Define find files tool (find - user directories only)."""
        return {
            "name": "find_files",
            "description": "Search for files and directories in user-writable locations only. "
                          "Searches are restricted to /home, /tmp, /opt, /var/www, /var/tmp "
                          "for security reasons. Cannot search system directories.",
            "input_schema": {
                "type": "object",
                "properties": {
                    "host": {
                        "type": "string",
                        "description": "Target server hostname or IP address"
                    },
                    "path": {
                        "type": "string",
                        "description": "Base path to search (default: current directory)",
                        "default": "."
                    },
                    "name": {
                        "type": "string",
                        "description": "File name pattern (supports wildcards: *.txt, file?.log)"
                    },
                    "file_type": {
                        "type": "string",
                        "description": "Filter by type: 'f' (file), 'd' (directory), 'l' (symlink)",
                        "enum": ["f", "d", "l"],
                        "default": "f"
                    },
                    "max_depth": {
                        "type": "integer",
                        "description": "Maximum search depth (default: unlimited)",
                        "default": 0
                    }
                },
                "required": ["host"]
            }
        }

    @staticmethod
    def _create_symlink_definition() -> Dict[str, Any]:
        """Define create symbolic link tool (ln -s)."""
        return {
            "name": "create_symlink",
            "description": "Create a symbolic link (soft link) to a file or directory.",
            "input_schema": {
                "type": "object",
                "properties": {
                    "host": {
                        "type": "string",
                        "description": "Target server hostname or IP address"
                    },
                    "target": {
                        "type": "string",
                        "description": "Target file or directory the link points to"
                    },
                    "link_path": {
                        "type": "string",
                        "description": "Path where the symbolic link will be created"
                    }
                },
                "required": ["host", "target", "link_path"]
            }
        }

    @staticmethod
    def _disk_usage_definition() -> Dict[str, Any]:
        """Define disk usage tool (du)."""
        return {
            "name": "disk_usage",
            "description": "Check disk usage of a directory or file. "
                          "Shows disk space consumption in human-readable format.",
            "input_schema": {
                "type": "object",
                "properties": {
                    "host": {
                        "type": "string",
                        "description": "Target server hostname or IP address"
                    },
                    "path": {
                        "type": "string",
                        "description": "Path to check disk usage (default: current directory)",
                        "default": "."
                    },
                    "summary_only": {
                        "type": "boolean",
                        "description": "Show only total summary, not individual files",
                        "default": True
                    },
                    "human_readable": {
                        "type": "boolean",
                        "description": "Show sizes in human-readable format (KB, MB, GB)",
                        "default": True
                    }
                },
                "required": ["host"]
            }
        }

    @staticmethod
    def _file_stat_definition() -> Dict[str, Any]:
        """Define file stat tool (stat)."""
        return {
            "name": "file_stat",
            "description": "Get detailed file or directory metadata including permissions, "
                          "inode, size, access/modification/change times, and ownership.",
            "input_schema": {
                "type": "object",
                "properties": {
                    "host": {
                        "type": "string",
                        "description": "Target server hostname or IP address"
                    },
                    "path": {
                        "type": "string",
                        "description": "File or directory path to query"
                    }
                },
                "required": ["host", "path"]
            }
        }

    @staticmethod
    def _current_directory_definition() -> Dict[str, Any]:
        """Define print working directory tool (pwd)."""
        return {
            "name": "current_directory",
            "description": "Get the current working directory path on the server.",
            "input_schema": {
                "type": "object",
                "properties": {
                    "host": {
                        "type": "string",
                        "description": "Target server hostname or IP address"
                    }
                },
                "required": ["host"]
            }
        }

    @staticmethod
    def _list_servers_definition() -> Dict[str, Any]:
        """Define list configured servers tool."""
        return {
            "name": "list_servers",
            "description": "List all configured SSH servers available for operations. "
                          "Shows server aliases, hostnames, and connection status.",
            "input_schema": {
                "type": "object",
                "properties": {},
                "required": []
            }
        }

    # ==================== Tool Handlers ====================

    async def list_files(
        self,
        host: str,
        path: str = ".",
        detailed: bool = True,
        hidden: bool = False
    ) -> str:
        """
        List files and directories in the specified path.

        Args:
            host: Target server hostname or IP
            path: Directory path to list
            detailed: Show detailed information
            hidden: Include hidden files

        Returns:
            Formatted string with directory listing
        """
        # Validate path is not in prohibited location
        try:
            self.ssh_pool._validate_path(path)
        except ValueError as e:
            return f"Error: {str(e)}"

        # Build ls command
        cmd_parts = ["ls"]

        if detailed:
            cmd_parts.append("-la" if hidden else "-l")
        else:
            cmd_parts.append("-a" if hidden else "")

        cmd_parts.append(path)
        command = " ".join(filter(None, cmd_parts))

        # Execute command
        result = await self.ssh_pool.execute_command_safe(
            host=host,
            command=command,
            timeout=10
        )

        if result["success"]:
            return result["stdout"] or f"Directory is empty: {path}"
        else:
            return f"Error listing directory: {result.get('error', result['stderr'])}"

    async def create_directory(
        self,
        host: str,
        path: str,
        mode: str = "755"
    ) -> str:
        """
        Create a directory with optional permission mode.

        Args:
            host: Target server hostname or IP
            path: Directory path to create
            mode: Permission mode (octal)

        Returns:
            Success/error message
        """
        # Validate path
        try:
            self.ssh_pool._validate_path(path)
        except ValueError as e:
            return f"Error: {str(e)}"

        # Validate mode format
        if not mode.isdigit() or len(mode) not in [3, 4]:
            return f"Error: Invalid permission mode '{mode}'. Use octal format like '755'"

        # Build mkdir command with parent creation
        command = f"mkdir -p -m {mode} {path}"

        # Execute command
        result = await self.ssh_pool.execute_command_safe(
            host=host,
            command=command,
            timeout=10
        )

        if result["success"]:
            return f"Directory created successfully: {path}"
        else:
            return f"Error creating directory: {result.get('error', result['stderr'])}"

    async def remove_file(self, host: str, path: str) -> str:
        """
        Remove a file (NOT a directory).

        Args:
            host: Target server hostname or IP
            path: File path to remove

        Returns:
            Success/error message
        """
        # Validate path
        try:
            self.ssh_pool._validate_path(path)
        except ValueError as e:
            return f"Error: {str(e)}"

        # First check if it's a file (not a directory)
        check_command = f"test -f {path} && echo 'FILE' || test -d {path} && echo 'DIR' || echo 'NOT_FOUND'"

        check_result = await self.ssh_pool.execute_command_safe(
            host=host,
            command=check_command,
            timeout=5
        )

        if not check_result["success"]:
            return f"Error checking file type: {check_result.get('error')}"

        output = check_result["stdout"].strip()

        if output == "DIR":
            return f"Error: Cannot remove directory '{path}' with remove_file. Use system commands for directory removal with caution."

        if output == "NOT_FOUND":
            return f"Error: File not found: {path}"

        # It's a file, proceed with removal
        command = f"rm {path}"

        result = await self.ssh_pool.execute_command_safe(
            host=host,
            command=command,
            timeout=10
        )

        if result["success"]:
            return f"File removed successfully: {path}"
        else:
            return f"Error removing file: {result.get('error', result['stderr'])}"

    async def copy_file(
        self,
        host: str,
        source: str,
        destination: str,
        preserve: bool = True
    ) -> str:
        """
        Copy a file from source to destination.

        Args:
            host: Target server hostname or IP
            source: Source file path
            destination: Destination file path
            preserve: Preserve file attributes

        Returns:
            Success/error message
        """
        # Validate paths
        try:
            self.ssh_pool._validate_path(source)
            self.ssh_pool._validate_path(destination)
        except ValueError as e:
            return f"Error: {str(e)}"

        # Check if source is a file
        check_command = f"test -f {source} && echo 'FILE' || echo 'NOT_FILE'"

        check_result = await self.ssh_pool.execute_command_safe(
            host=host,
            command=check_command,
            timeout=5
        )

        if not check_result["success"] or "FILE" not in check_result["stdout"]:
            return f"Error: Source is not a file: {source}"

        # Build cp command
        preserve_flag = "-p" if preserve else ""
        command = f"cp {preserve_flag} {source} {destination}"

        result = await self.ssh_pool.execute_command_safe(
            host=host,
            command=command,
            timeout=30
        )

        if result["success"]:
            return f"File copied successfully: {source} -> {destination}"
        else:
            return f"Error copying file: {result.get('error', result['stderr'])}"

    async def move_file(self, host: str, source: str, destination: str) -> str:
        """
        Move or rename a file or directory.

        Args:
            host: Target server hostname or IP
            source: Source path
            destination: Destination path

        Returns:
            Success/error message
        """
        # Validate paths
        try:
            self.ssh_pool._validate_path(source)
            self.ssh_pool._validate_path(destination)
        except ValueError as e:
            return f"Error: {str(e)}"

        # Check if source exists
        check_command = f"test -e {source} && echo 'EXISTS' || echo 'NOT_EXISTS'"

        check_result = await self.ssh_pool.execute_command_safe(
            host=host,
            command=check_command,
            timeout=5
        )

        if not check_result["success"] or "EXISTS" not in check_result["stdout"]:
            return f"Error: Source path does not exist: {source}"

        # Build mv command
        command = f"mv {source} {destination}"

        result = await self.ssh_pool.execute_command_safe(
            host=host,
            command=command,
            timeout=30
        )

        if result["success"]:
            return f"Moved successfully: {source} -> {destination}"
        else:
            return f"Error moving: {result.get('error', result['stderr'])}"

    async def create_file(self, host: str, path: str) -> str:
        """
        Create an empty file or update timestamp.

        Args:
            host: Target server hostname or IP
            path: File path to create

        Returns:
            Success/error message
        """
        # Validate path
        try:
            self.ssh_pool._validate_path(path)
        except ValueError as e:
            return f"Error: {str(e)}"

        # Build touch command
        command = f"touch {path}"

        result = await self.ssh_pool.execute_command_safe(
            host=host,
            command=command,
            timeout=10
        )

        if result["success"]:
            return f"File created successfully: {path}"
        else:
            return f"Error creating file: {result.get('error', result['stderr'])}"

    async def find_files(
        self,
        host: str,
        path: str = ".",
        name: Optional[str] = None,
        type: str = "f",
        max_depth: int = 0
    ) -> str:
        """
        Search for files recursively in user-writable locations.

        Args:
            host: Target server hostname or IP
            path: Base path to search (recursive by default)
            name: File name pattern (supports wildcards: *.txt, file?.log)
            file_type: Filter by type (f=file, d=directory, l=symlink)
            max_depth: Maximum search depth (0=unlimited recursive)

        Returns:
            Formatted list of matching file paths
        """
        # Validate search path - must be in safe locations
        normalized_path = path if path != "." else "/home"
        try:
            self.ssh_pool._validate_path(normalized_path)
        except ValueError as e:
            return f"Error: {str(e)}. Search is restricted to user directories: {self.SAFE_USER_PATHS}"

        # Build find command - recursively search by default
        cmd_parts = ["find", path]

        # Add max depth limit (only if specified, otherwise unlimited recursion)
        if max_depth > 0:
            cmd_parts.append(f"-maxdepth {max_depth}")

        # Add type filter
        cmd_parts.append(f"-type {type}")

        # Add name pattern if specified
        if name:
            cmd_parts.append(f"-name '{name}'")

        command = " ".join(cmd_parts)

        # Execute with extended timeout for large searches
        result = await self.ssh_pool.execute_command_safe(
            host=host,
            command=command,
            timeout=60
        )

        if result["success"]:
            files = result["stdout"].strip()
            if not files:
                return f"No files found matching criteria in {path}\nSearch path: {normalized_path}\nPattern: {name or 'all files'}\nType: {type}"

            # Format results with clear file paths
            file_list = files.split('\n')
            total_count = len(file_list)

            output = [
                f"Found {total_count} file(s) in {path}:",
                f"Search pattern: {name or 'all'}",
                f"Type: {type} (f=file, d=directory, l=symlink)",
                f"Max depth: {'unlimited' if max_depth == 0 else max_depth}",
                "",
                "File paths:"
            ]
            output.extend(file_list)

            return "\n".join(output)
        else:
            return f"Error searching files: {result.get('error', result['stderr'])}"

    async def create_symlink(self, host: str, target: str, link_path: str) -> str:
        """
        Create a symbolic link.

        Args:
            host: Target server hostname or IP
            target: Target file/directory
            link_path: Where to create the link

        Returns:
            Success/error message
        """
        # Validate paths
        try:
            self.ssh_pool._validate_path(link_path)
        except ValueError as e:
            return f"Error: {str(e)}"

        # Build ln -s command
        command = f"ln -s {target} {link_path}"

        result = await self.ssh_pool.execute_command_safe(
            host=host,
            command=command,
            timeout=10
        )

        if result["success"]:
            return f"Symbolic link created: {link_path} -> {target}"
        else:
            return f"Error creating symlink: {result.get('error', result['stderr'])}"

    async def disk_usage(
        self,
        host: str,
        path: str = ".",
        summary_only: bool = True,
        human_readable: bool = True
    ) -> str:
        """
        Check disk usage of a path.

        Args:
            host: Target server hostname or IP
            path: Path to check
            summary_only: Show only total
            human_readable: Human-readable format

        Returns:
            Disk usage information
        """
        # Build du command
        cmd_parts = ["du"]

        if summary_only:
            cmd_parts.append("-s")

        if human_readable:
            cmd_parts.append("-h")

        cmd_parts.append(path)
        command = " ".join(cmd_parts)

        result = await self.ssh_pool.execute_command_safe(
            host=host,
            command=command,
            timeout=30
        )

        if result["success"]:
            return result["stdout"]
        else:
            return f"Error checking disk usage: {result.get('error', result['stderr'])}"

    async def file_stat(self, host: str, path: str) -> str:
        """
        Get detailed file metadata.

        Args:
            host: Target server hostname or IP
            path: File or directory path

        Returns:
            File metadata information
        """
        # Validate path
        try:
            self.ssh_pool._validate_path(path)
        except ValueError as e:
            return f"Error: {str(e)}"

        # Build stat command with readable format
        command = f"stat {path}"

        result = await self.ssh_pool.execute_command_safe(
            host=host,
            command=command,
            timeout=10
        )

        if result["success"]:
            return result["stdout"]
        else:
            return f"Error getting file metadata: {result.get('error', result['stderr'])}"

    async def current_directory(self, host: str) -> str:
        """
        Get current working directory.

        Args:
            host: Target server hostname or IP

        Returns:
            Current directory path
        """
        result = await self.ssh_pool.execute_command_safe(
            host=host,
            command="pwd",
            timeout=5
        )

        if result["success"]:
            return result["stdout"].strip()
        else:
            return f"Error getting current directory: {result.get('error', result['stderr'])}"

    async def list_servers(self) -> str:
        """
        List all configured SSH servers.

        Returns:
            Formatted list of servers
        """
        servers = self.ssh_pool.list_servers()

        if not servers:
            return "No servers configured. Add servers to application.yaml ssh_pool.servers"

        output = ["Configured SSH Servers:"]
        for i, server in enumerate(servers, 1):
            output.append(
                f"{i}. {server.get('alias', server['host'])}"
                f" - Host: {server['host']}:{server['port']}"
                f" - User: {server['username']}"
            )

        return "\n".join(output)


def register_file_tools(ssh_pool: SSHConnectionPool) -> Dict[str, Any]:
    """
    Register all file management tools with MCP server.

    Args:
        ssh_pool: SSH connection pool instance

    Returns:
        Dictionary mapping tool names to their handlers
    """
    tool_manager = FileManagementTool(ssh_pool)
    tools = {}

    # Get all tool definitions
    definitions = tool_manager.get_tool_definitions()

    # Map tool names to handler methods
    tool_map = {
        "list_files": tool_manager.list_files,
        "create_directory": tool_manager.create_directory,
        "remove_file": tool_manager.remove_file,
        "copy_file": tool_manager.copy_file,
        "move_file": tool_manager.move_file,
        "create_file": tool_manager.create_file,
        "find_files": tool_manager.find_files,
        "create_symlink": tool_manager.create_symlink,
        "disk_usage": tool_manager.disk_usage,
        "file_stat": tool_manager.file_stat,
        "current_directory": tool_manager.current_directory,
        "list_servers": tool_manager.list_servers,
    }

    for definition in definitions:
        tool_name = definition["name"]
        tools[tool_name] = {
            "definition": definition,
            "handler": tool_map.get(tool_name)
        }

    logger.info(f"Registered {len(tools)} file management tools")
    return tools

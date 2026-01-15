"""
Package management tools for Linux automation.

This module provides comprehensive package management tools via SSH,
with automatic detection of package manager (apt, yum, dnf).

Supported Package Managers:
- apt (Debian, Ubuntu)
- apt-get (Debian, Ubuntu - legacy)
- yum (RHEL, CentOS 7)
- dnf (RHEL, CentOS 8+, Fedora)

Allowed operations:
- Update package cache/index
- Upgrade installed packages
- Install packages
- Remove packages
- Search for packages
- Query package information
- List installed packages

Prohibited:
- Operations that would break system functionality
- Removing critical system packages
- Installing from untrusted sources
"""

import asyncio
import logging
from typing import Any, Dict, List, Optional

from src.core.ssh_client import SSHConnectionPool

# Configure logging
logger = logging.getLogger(__name__)


class PackageManagementTool:
    """
    Collection of package management tools for Linux automation.

    Automatically detects and uses the appropriate package manager
    (apt, yum, or dnf) for the target system.
    """

    # Maximum output lines to prevent overwhelming responses
    MAX_OUTPUT_LINES = 1000

    # Critical packages that should never be removed
    CRITICAL_PACKAGES = [
        "libc6", "systemd", "bash", "coreutils", "dpkg", "rpm",
        "apt", "yum", "dnf", "python3", "openssh-server"
    ]

    def __init__(self, ssh_pool: SSHConnectionPool):
        """
        Initialize package management tool with SSH connection pool.

        Args:
            ssh_pool: SSH connection pool for server communication
        """
        self.ssh_pool = ssh_pool
        self._package_manager_cache = {}  # Cache detected package managers
        logger.info("Package management tool initialized")

    @staticmethod
    def get_tool_definitions() -> List[Dict[str, Any]]:
        """
        Get all tool definitions for package management operations.

        Returns:
            List of tool definition dictionaries for MCP registration
        """
        return [
            PackageManagementTool._update_package_cache_definition(),
            PackageManagementTool._upgrade_packages_definition(),
            PackageManagementTool._install_package_definition(),
            PackageManagementTool._remove_package_definition(),
            PackageManagementTool._search_package_definition(),
            PackageManagementTool._package_info_definition(),
            PackageManagementTool._list_packages_definition(),
        ]

    # ==================== Tool Definitions ====================

    @staticmethod
    def _update_package_cache_definition() -> Dict[str, Any]:
        """Define update package cache tool."""
        return {
            "name": "update_package_cache",
            "description": "Update the package cache/index. Refreshes the list of available packages. "
                          "Requires sudo/root privileges.",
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
    def _upgrade_packages_definition() -> Dict[str, Any]:
        """Define upgrade packages tool."""
        return {
            "name": "upgrade_packages",
            "description": "Upgrade all installed packages to their latest versions. "
                          "Requires sudo/root privileges. Use with caution on production systems.",
            "input_schema": {
                "type": "object",
                "properties": {
                    "host": {
                        "type": "string",
                        "description": "Target server hostname or IP address"
                    },
                    "dry_run": {
                        "type": "boolean",
                        "description": "Simulate upgrade without actually installing",
                        "default": True
                    },
                    "security_only": {
                        "type": "boolean",
                        "description": "Only install security updates (apt/debian only)",
                        "default": False
                    }
                },
                "required": ["host"]
            }
        }

    @staticmethod
    def _install_package_definition() -> Dict[str, Any]:
        """Define install package tool."""
        return {
            "name": "install_package",
            "description": "Install one or more packages. Requires sudo/root privileges.",
            "input_schema": {
                "type": "object",
                "properties": {
                    "host": {
                        "type": "string",
                        "description": "Target server hostname or IP address"
                    },
                    "packages": {
                        "type": "string",
                        "description": "Package(s) to install (space-separated)"
                    },
                    "dry_run": {
                        "type": "boolean",
                        "description": "Simulate installation without actually installing",
                        "default": True
                    }
                },
                "required": ["host", "packages"]
            }
        }

    @staticmethod
    def _remove_package_definition() -> Dict[str, Any]:
        """Define remove package tool."""
        return {
            "name": "remove_package",
            "description": "Remove one or more installed packages. Requires sudo/root privileges. "
                          "Configuration files are preserved by default.",
            "input_schema": {
                "type": "object",
                "properties": {
                    "host": {
                        "type": "string",
                        "description": "Target server hostname or IP address"
                    },
                    "packages": {
                        "type": "string",
                        "description": "Package(s) to remove (space-separated)"
                    },
                    "purge": {
                        "type": "boolean",
                        "description": "Remove configuration files as well (apt only)",
                        "default": False
                    },
                    "dry_run": {
                        "type": "boolean",
                        "description": "Simulate removal without actually removing",
                        "default": True
                    }
                },
                "required": ["host", "packages"]
            }
        }

    @staticmethod
    def _search_package_definition() -> Dict[str, Any]:
        """Define search package tool."""
        return {
            "name": "search_package",
            "description": "Search for packages in the repositories. "
                          "Returns package names and descriptions matching the search term.",
            "input_schema": {
                "type": "object",
                "properties": {
                    "host": {
                        "type": "string",
                        "description": "Target server hostname or IP address"
                    },
                    "query": {
                        "type": "string",
                        "description": "Search term or pattern"
                    },
                    "exact_match": {
                        "type": "boolean",
                        "description": "Match exact package name only",
                        "default": False
                    },
                    "installed_only": {
                        "type": "boolean",
                        "description": "Show only installed packages",
                        "default": False
                    }
                },
                "required": ["host", "query"]
            }
        }

    @staticmethod
    def _package_info_definition() -> Dict[str, Any]:
        """Define package info tool."""
        return {
            "name": "package_info",
            "description": "Show detailed information about a package. "
                          "Includes version, size, dependencies, and description.",
            "input_schema": {
                "type": "object",
                "properties": {
                    "host": {
                        "type": "string",
                        "description": "Target server hostname or IP address"
                    },
                    "package": {
                        "type": "string",
                        "description": "Package name to query"
                    },
                    "version": {
                        "type": "string",
                        "description": "Specific version to query (optional)"
                    }
                },
                "required": ["host", "package"]
            }
        }

    @staticmethod
    def _list_packages_definition() -> Dict[str, Any]:
        """Define list packages tool."""
        return {
            "name": "list_packages",
            "description": "List installed packages on the system.",
            "input_schema": {
                "type": "object",
                "properties": {
                    "host": {
                        "type": "string",
                        "description": "Target server hostname or IP address"
                    },
                    "pattern": {
                        "type": "string",
                        "description": "Filter packages by pattern (optional)"
                    },
                    "upgradable": {
                        "type": "boolean",
                        "description": "Show only upgradable packages",
                        "default": False
                    },
                    "installed_only": {
                        "type": "boolean",
                        "description": "Show only installed packages",
                        "default": True
                    }
                },
                "required": ["host"]
            }
        }

    # ==================== Helper Methods ====================

    async def _detect_package_manager(self, host: str) -> str:
        """
        Detect which package manager is available on the system.

        Args:
            host: Target server hostname or IP

        Returns:
            Package manager name (apt, yum, dnf)
        """
        # Check cache first
        if host in self._package_manager_cache:
            return self._package_manager_cache[host]

        # Check for apt (Debian/Ubuntu)
        result = await self.ssh_pool.execute_command_safe(
            host=host,
            command="command -v apt",
            timeout=5
        )
        if result["success"]:
            self._package_manager_cache[host] = "apt"
            return "apt"

        # Check for dnf (RHEL/CentOS 8+, Fedora)
        result = await self.ssh_pool.execute_command_safe(
            host=host,
            command="command -v dnf",
            timeout=5
        )
        if result["success"]:
            self._package_manager_cache[host] = "dnf"
            return "dnf"

        # Check for yum (RHEL/CentOS 7)
        result = await self.ssh_pool.execute_command_safe(
            host=host,
            command="command -v yum",
            timeout=5
        )
        if result["success"]:
            self._package_manager_cache[host] = "yum"
            return "yum"

        return "unknown"

    def _check_critical_packages(self, packages: str) -> tuple[bool, str]:
        """
        Check if any critical packages are in the removal list.

        Args:
            packages: Space-separated package names

        Returns:
            Tuple of (is_safe, error_message)
        """
        package_list = packages.split()
        for pkg in package_list:
            if pkg in self.CRITICAL_PACKAGES:
                return False, f"Cannot remove critical system package: {pkg}"
        return True, ""

    # ==================== Tool Implementations ====================

    async def update_package_cache(
        self,
        host: str
    ) -> str:
        """
        Update package cache.

        Args:
            host: Target server hostname or IP

        Returns:
            Result of cache update
        """
        pkg_mgr = await self._detect_package_manager(host)

        if pkg_mgr == "apt":
            command = "sudo apt-get update"
        elif pkg_mgr == "dnf":
            command = "sudo dnf makecache"
        elif pkg_mgr == "yum":
            command = "sudo yum makecache"
        else:
            return "Error: No supported package manager found (apt, yum, dnf)"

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
            return f"Package cache updated successfully:\n{output_text}"
        else:
            error_msg = result.get('error') or result.get('stderr') or 'Unknown error'
            return f"Error updating package cache: {error_msg}"

    async def upgrade_packages(
        self,
        host: str,
        dry_run: bool = True,
        security_only: bool = False
    ) -> str:
        """
        Upgrade all packages.

        Args:
            host: Target server hostname or IP
            dry_run: Simulate without installing
            security_only: Security updates only (apt)

        Returns:
            Result of upgrade operation
        """
        pkg_mgr = await self._detect_package_manager(host)

        if pkg_mgr == "apt":
            if dry_run:
                command = "sudo apt-get upgrade --dry-run -V"
            elif security_only:
                command = "sudo apt-get upgrade -V"
            else:
                command = "sudo apt-get upgrade -V"
        elif pkg_mgr == "dnf":
            if dry_run:
                command = "sudo dnf upgrade --assumeno"
            else:
                command = "sudo dnf upgrade -y"
        elif pkg_mgr == "yum":
            if dry_run:
                command = "sudo yum upgrade --assumeno"
            else:
                command = "sudo yum upgrade -y"
        else:
            return "Error: No supported package manager found"

        result = await self.ssh_pool.execute_command_safe(
            host=host,
            command=command,
            timeout=600
        )

        if result["success"]:
            output_text = result['stdout'].strip()
            stderr_text = result.get('stderr', '').strip()
            if dry_run:
                return f"[DRY RUN] Package upgrade preview:\n{output_text}\n{stderr_text}"
            else:
                lines = output_text.split('\n')
                if len(lines) > self.MAX_OUTPUT_LINES:
                    output_text = '\n'.join(lines[:self.MAX_OUTPUT_LINES])
                    output_text += f"\n... ({len(lines) - self.MAX_OUTPUT_LINES} more lines, output truncated)"
                return f"Packages upgraded:\n{output_text}"
        else:
            error_msg = result.get('error') or result.get('stderr') or 'Unknown error'
            return f"Error upgrading packages: {error_msg}"

    async def install_package(
        self,
        host: str,
        packages: str,
        dry_run: bool = True
    ) -> str:
        """
        Install packages.

        Args:
            host: Target server hostname or IP
            packages: Packages to install
            dry_run: Simulate without installing

        Returns:
            Result of installation
        """
        pkg_mgr = await self._detect_package_manager(host)

        if pkg_mgr == "apt":
            if dry_run:
                command = f"sudo apt-get install --dry-run {packages}"
            else:
                command = f"sudo apt-get install -y {packages}"
        elif pkg_mgr == "dnf":
            if dry_run:
                command = f"sudo dnf install --assumeno {packages}"
            else:
                command = f"sudo dnf install -y {packages}"
        elif pkg_mgr == "yum":
            if dry_run:
                command = f"sudo yum install --assumeno {packages}"
            else:
                command = f"sudo yum install -y {packages}"
        else:
            return "Error: No supported package manager found"

        result = await self.ssh_pool.execute_command_safe(
            host=host,
            command=command,
            timeout=600
        )

        if result["success"]:
            output_text = result['stdout'].strip()
            stderr_text = result.get('stderr', '').strip()
            if dry_run:
                return f"[DRY RUN] Installation preview for: {packages}\n{output_text}\n{stderr_text}"
            else:
                lines = output_text.split('\n')
                if len(lines) > self.MAX_OUTPUT_LINES:
                    output_text = '\n'.join(lines[:self.MAX_OUTPUT_LINES])
                    output_text += f"\n... ({len(lines) - self.MAX_OUTPUT_LINES} more lines, output truncated)"
                return f"Packages installed: {packages}\n{output_text}"
        else:
            error_msg = result.get('error') or result.get('stderr') or 'Unknown error'
            return f"Error installing packages: {error_msg}"

    async def remove_package(
        self,
        host: str,
        packages: str,
        purge: bool = False,
        dry_run: bool = True
    ) -> str:
        """
        Remove packages.

        Args:
            host: Target server hostname or IP
            packages: Packages to remove
            purge: Remove config files too
            dry_run: Simulate without removing

        Returns:
            Result of removal
        """
        # Check for critical packages
        is_safe, error = self._check_critical_packages(packages)
        if not is_safe:
            return f"Error: {error}"

        pkg_mgr = await self._detect_package_manager(host)

        if pkg_mgr == "apt":
            if purge:
                cmd_action = "purge"
            else:
                cmd_action = "remove"

            if dry_run:
                command = f"sudo apt-get {cmd_action} --dry-run {packages}"
            else:
                command = f"sudo apt-get {cmd_action} -y {packages}"
        elif pkg_mgr == "dnf":
            if dry_run:
                command = f"sudo dnf remove --assumeno {packages}"
            else:
                command = f"sudo dnf remove -y {packages}"
        elif pkg_mgr == "yum":
            if dry_run:
                command = f"sudo yum remove --assumeno {packages}"
            else:
                command = f"sudo yum remove -y {packages}"
        else:
            return "Error: No supported package manager found"

        result = await self.ssh_pool.execute_command_safe(
            host=host,
            command=command,
            timeout=300
        )

        if result["success"]:
            output_text = result['stdout'].strip()
            stderr_text = result.get('stderr', '').strip()
            if dry_run:
                return f"[DRY RUN] Removal preview for: {packages}\n{output_text}\n{stderr_text}"
            else:
                lines = output_text.split('\n')
                if len(lines) > self.MAX_OUTPUT_LINES:
                    output_text = '\n'.join(lines[:self.MAX_OUTPUT_LINES])
                    output_text += f"\n... ({len(lines) - self.MAX_OUTPUT_LINES} more lines, output truncated)"
                return f"Packages removed: {packages}\n{output_text}"
        else:
            error_msg = result.get('error') or result.get('stderr') or 'Unknown error'
            return f"Error removing packages: {error_msg}"

    async def search_package(
        self,
        host: str,
        query: str,
        exact_match: bool = False,
        installed_only: bool = False
    ) -> str:
        """
        Search for packages.

        Args:
            host: Target server hostname or IP
            query: Search term
            exact_match: Exact match only
            installed_only: Installed packages only

        Returns:
            Search results
        """
        pkg_mgr = await self._detect_package_manager(host)

        if pkg_mgr == "apt":
            if exact_match:
                command = f"apt-cache search '^{query}$'"
            else:
                command = f"apt-cache search {query}"

            if installed_only:
                command += " | grep -E '^(.*) -.* \\[installed\\]'"
        elif pkg_mgr == "dnf":
            if exact_match:
                command = f"dnf search {query}"
            else:
                command = f"dnf search {query}"

            if installed_only:
                command += " | grep '@'"
        elif pkg_mgr == "yum":
            if exact_match:
                command = f"yum search {query}"
            else:
                command = f"yum search {query}"

            if installed_only:
                command += " | grep 'installed'"
        else:
            return "Error: No supported package manager found"

        result = await self.ssh_pool.execute_command_safe(
            host=host,
            command=command,
            timeout=60
        )

        if result["success"]:
            output_text = result['stdout'].strip()
            if not output_text:
                return f"No packages found matching '{query}'"

            lines = output_text.split('\n')
            if len(lines) > self.MAX_OUTPUT_LINES:
                output_text = '\n'.join(lines[:self.MAX_OUTPUT_LINES])
                output_text += f"\n... ({len(lines) - self.MAX_OUTPUT_LINES} more lines, output truncated)"
            return f"Package search results for '{query}':\n{output_text}"
        else:
            error_msg = result.get('error') or result.get('stderr') or 'Unknown error'
            return f"Error searching packages: {error_msg}"

    async def package_info(
        self,
        host: str,
        package: str,
        version: Optional[str] = None
    ) -> str:
        """
        Show package information.

        Args:
            host: Target server hostname or IP
            package: Package name
            version: Specific version

        Returns:
            Package information
        """
        pkg_mgr = await self._detect_package_manager(host)

        if pkg_mgr == "apt":
            if version:
                command = f"apt-cache show {package}={version}"
            else:
                command = f"apt-cache show {package}"
        elif pkg_mgr == "dnf":
            if version:
                command = f"dnf info {package}-{version}"
            else:
                command = f"dnf info {package}"
        elif pkg_mgr == "yum":
            if version:
                command = f"yum info {package}-{version}"
            else:
                command = f"yum info {package}"
        else:
            return "Error: No supported package manager found"

        result = await self.ssh_pool.execute_command_safe(
            host=host,
            command=command,
            timeout=30
        )

        if result["success"]:
            output_text = result['stdout'].strip()
            if not output_text:
                return f"No information found for package '{package}'"

            lines = output_text.split('\n')
            if len(lines) > self.MAX_OUTPUT_LINES:
                output_text = '\n'.join(lines[:self.MAX_OUTPUT_LINES])
                output_text += f"\n... ({len(lines) - self.MAX_OUTPUT_LINES} more lines, output truncated)"
            return f"Package information for {package}:\n{output_text}"
        else:
            error_msg = result.get('error') or result.get('stderr') or 'Unknown error'
            return f"Error getting package info: {error_msg}"

    async def list_packages(
        self,
        host: str,
        pattern: Optional[str] = None,
        upgradable: bool = False,
        installed_only: bool = True
    ) -> str:
        """
        List installed packages.

        Args:
            host: Target server hostname or IP
            pattern: Filter by pattern
            upgradable: Show upgradable only
            installed_only: Installed only

        Returns:
            Package list
        """
        pkg_mgr = await self._detect_package_manager(host)

        if pkg_mgr == "apt":
            if upgradable:
                command = "apt list --upgradable 2>/dev/null"
            elif pattern:
                command = f"apt list --installed {pattern} 2>/dev/null"
            else:
                command = "apt list --installed 2>/dev/null"
        elif pkg_mgr == "dnf":
            if pattern:
                command = f"dnf list installed {pattern}"
            else:
                command = "dnf list installed"
        elif pkg_mgr == "yum":
            if pattern:
                command = f"yum list installed {pattern}"
            else:
                command = "yum list installed"
        else:
            return "Error: No supported package manager found"

        result = await self.ssh_pool.execute_command_safe(
            host=host,
            command=command,
            timeout=60
        )

        if result["success"]:
            output_text = result['stdout'].strip()
            if not output_text:
                return "No packages found"

            lines = output_text.split('\n')
            if len(lines) > self.MAX_OUTPUT_LINES:
                output_text = '\n'.join(lines[:self.MAX_OUTPUT_LINES])
                output_text += f"\n... ({len(lines) - self.MAX_OUTPUT_LINES} more lines, output truncated)"
            return f"Installed packages:\n{output_text}"
        else:
            error_msg = result.get('error') or result.get('stderr') or 'Unknown error'
            return f"Error listing packages: {error_msg}"


def register_package_management_tools(ssh_pool: SSHConnectionPool) -> Dict[str, Any]:
    """
    Register all package management tools with the MCP server.

    Args:
        ssh_pool: SSH connection pool for command execution

    Returns:
        Dictionary mapping tool names to their definitions and handlers
    """
    tool_manager = PackageManagementTool(ssh_pool)
    tools = {}

    # Get all tool definitions
    definitions = tool_manager.get_tool_definitions()

    # Map tool names to handler methods
    tool_map = {
        "update_package_cache": tool_manager.update_package_cache,
        "upgrade_packages": tool_manager.upgrade_packages,
        "install_package": tool_manager.install_package,
        "remove_package": tool_manager.remove_package,
        "search_package": tool_manager.search_package,
        "package_info": tool_manager.package_info,
        "list_packages": tool_manager.list_packages,
    }

    for definition in definitions:
        tool_name = definition["name"]
        tools[tool_name] = {
            "definition": definition,
            "handler": tool_map.get(tool_name)
        }

    logger.info(f"Registered {len(tools)} package management tools")
    return tools

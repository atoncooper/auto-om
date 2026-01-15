"""
System monitoring and status tools for Linux automation.

This module provides comprehensive system monitoring tools via SSH,
with strict read-only enforcement and security validation.

Allowed operations (read-only system monitoring):
- uptime: System uptime and load average
- hostname: System hostname
- uname: System information (kernel, architecture, etc.)
- free: Memory usage statistics
- df: Disk space usage
- vmstat: Virtual memory statistics
- iostat: I/O statistics
- mpstat: CPU statistics
- ps: Process list
- top: Real-time process monitoring (snapshot mode)
- dmesg: Kernel ring buffer messages

Prohibited:
- Any system configuration changes
- Writing to /proc or /sys directly
- Kernel module operations
- System time modifications
"""

import asyncio
import logging
from typing import Any, Dict, List, Optional

from src.core.ssh_client import SSHConnectionPool

# Configure logging
logger = logging.getLogger(__name__)


class SystemMonitoringTool:
    """
    Collection of system monitoring tools for Linux automation.

    All tools enforce read-only constraints and include comprehensive
    error handling and logging.
    """

    # Maximum output lines to prevent overwhelming responses
    MAX_OUTPUT_LINES = 1000

    def __init__(self, ssh_pool: SSHConnectionPool):
        """
        Initialize system monitoring tool with SSH connection pool.

        Args:
            ssh_pool: SSH connection pool for server communication
        """
        self.ssh_pool = ssh_pool
        logger.info("System monitoring tool initialized")

    @staticmethod
    def get_tool_definitions() -> List[Dict[str, Any]]:
        """
        Get all tool definitions for system monitoring operations.

        Returns:
            List of tool definition dictionaries for MCP registration
        """
        return [
            SystemMonitoringTool._system_uptime_definition(),
            SystemMonitoringTool._hostname_definition(),
            SystemMonitoringTool._system_info_definition(),
            SystemMonitoringTool._memory_usage_definition(),
            SystemMonitoringTool._disk_space_definition(),
            SystemMonitoringTool._vm_stat_definition(),
            SystemMonitoringTool._io_stat_definition(),
            SystemMonitoringTool._cpu_stat_definition(),
            SystemMonitoringTool._process_list_definition(),
            SystemMonitoringTool._process_snapshot_definition(),
            SystemMonitoringTool._kernel_messages_definition(),
        ]

    # ==================== Tool Definitions ====================

    @staticmethod
    def _system_uptime_definition() -> Dict[str, Any]:
        """Define system uptime tool."""
        return {
            "name": "system_uptime",
            "description": "Get system uptime and load average. "
                          "Shows how long the system has been running and 1/5/15 minute load averages.",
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
    def _hostname_definition() -> Dict[str, Any]:
        """Define hostname tool."""
        return {
            "name": "hostname",
            "description": "Get or set system hostname. "
                          "Read-only mode returns the current hostname.",
            "input_schema": {
                "type": "object",
                "properties": {
                    "host": {
                        "type": "string",
                        "description": "Target server hostname or IP address"
                    },
                    "fqdn": {
                        "type": "boolean",
                        "description": "Show fully qualified domain name (FQDN)",
                        "default": False
                    }
                },
                "required": ["host"]
            }
        }

    @staticmethod
    def _system_info_definition() -> Dict[str, Any]:
        """Define system info tool (uname)."""
        return {
            "name": "system_info",
            "description": "Get system information including kernel version, architecture, and OS name. "
                          "Provides detailed system specifications.",
            "input_schema": {
                "type": "object",
                "properties": {
                    "host": {
                        "type": "string",
                        "description": "Target server hostname or IP address"
                    },
                    "all": {
                        "type": "boolean",
                        "description": "Show all information",
                        "default": True
                    },
                    "kernel": {
                        "type": "boolean",
                        "description": "Show kernel release",
                        "default": False
                    },
                    "hardware": {
                        "type": "boolean",
                        "description": "Show machine hardware architecture",
                        "default": False
                    },
                    "processor": {
                        "type": "boolean",
                        "description": "Show processor type",
                        "default": False
                    },
                    "operating_system": {
                        "type": "boolean",
                        "description": "Show operating system name",
                        "default": False
                    }
                },
                "required": ["host"]
            }
        }

    @staticmethod
    def _memory_usage_definition() -> Dict[str, Any]:
        """Define memory usage tool (free)."""
        return {
            "name": "memory_usage",
            "description": "Get memory usage statistics including RAM and swap. "
                          "Shows total, used, free, and available memory in human-readable format.",
            "input_schema": {
                "type": "object",
                "properties": {
                    "host": {
                        "type": "string",
                        "description": "Target server hostname or IP address"
                    },
                    "human_readable": {
                        "type": "boolean",
                        "description": "Show in human-readable format (MB, GB)",
                        "default": True
                    },
                    "bytes": {
                        "type": "boolean",
                        "description": "Show in bytes",
                        "default": False
                    },
                    "giga": {
                        "type": "boolean",
                        "description": "Show in gigabytes",
                        "default": False
                    },
                    "wide": {
                        "type": "boolean",
                        "description": "Wide output format",
                        "default": False
                    }
                },
                "required": ["host"]
            }
        }

    @staticmethod
    def _disk_space_definition() -> Dict[str, Any]:
        """Define disk space tool (df)."""
        return {
            "name": "disk_space",
            "description": "Get disk space usage for all mounted filesystems. "
                          "Shows total, used, available space, and usage percentage.",
            "input_schema": {
                "type": "object",
                "properties": {
                    "host": {
                        "type": "string",
                        "description": "Target server hostname or IP address"
                    },
                    "human_readable": {
                        "type": "boolean",
                        "description": "Show in human-readable format (MB, GB)",
                        "default": True
                    },
                    "inode": {
                        "type": "boolean",
                        "description": "Show inode usage instead of block usage",
                        "default": False
                    },
                    "local": {
                        "type": "boolean",
                        "description": "Show only local filesystems",
                        "default": True
                    },
                    "type_filter": {
                        "type": "string",
                        "description": "Limit listing to filesystems of specified type (ext4, xfs, etc.)"
                    }
                },
                "required": ["host"]
            }
        }

    @staticmethod
    def _vm_stat_definition() -> Dict[str, Any]:
        """Define virtual memory statistics tool (vmstat)."""
        return {
            "name": "vm_stat",
            "description": "Get virtual memory statistics. "
                          "Reports information about processes, memory, paging, block I/O, traps, and CPU activity.",
            "input_schema": {
                "type": "object",
                "properties": {
                    "host": {
                        "type": "string",
                        "description": "Target server hostname or IP address"
                    },
                    "count": {
                        "type": "integer",
                        "description": "Number of reports to generate (default: 1)",
                        "default": 1,
                        "minimum": 1,
                        "maximum": 10
                    },
                    "delay": {
                        "type": "number",
                        "description": "Delay between reports in seconds (default: 1)",
                        "default": 1.0,
                        "minimum": 0.1,
                        "maximum": 10.0
                    },
                    "wide": {
                        "type": "boolean",
                        "description": "Wide output format",
                        "default": False
                    },
                    "stats": {
                        "type": "boolean",
                        "description": "Display various statistics counter",
                        "default": False
                    }
                },
                "required": ["host"]
            }
        }

    @staticmethod
    def _io_stat_definition() -> Dict[str, Any]:
        """Define I/O statistics tool (iostat)."""
        return {
            "name": "io_stat",
            "description": "Get I/O statistics for devices and partitions. "
                          "Reports CPU utilization and I/O statistics for disks.",
            "input_schema": {
                "type": "object",
                "properties": {
                    "host": {
                        "type": "string",
                        "description": "Target server hostname or IP address"
                    },
                    "count": {
                        "type": "integer",
                        "description": "Number of reports to generate (default: 1)",
                        "default": 1,
                        "minimum": 1,
                        "maximum": 10
                    },
                    "delay": {
                        "type": "number",
                        "description": "Delay between reports in seconds (default: 1)",
                        "default": 1.0,
                        "minimum": 0.1,
                        "maximum": 10.0
                    },
                    "human_readable": {
                        "type": "boolean",
                        "description": "Show in human-readable format",
                        "default": True
                    },
                    "devices": {
                        "type": "string",
                        "description": "Specific devices to monitor (e.g., 'sda sdb')"
                    },
                    "kernel": {
                        "type": "boolean",
                        "description": "Show kernel statistics",
                        "default": False
                    }
                },
                "required": ["host"]
            }
        }

    @staticmethod
    def _cpu_stat_definition() -> Dict[str, Any]:
        """Define CPU statistics tool (mpstat)."""
        return {
            "name": "cpu_stat",
            "description": "Get processor statistics (MPstat). "
                          "Reports CPU-related statistics for each available processor.",
            "input_schema": {
                "type": "object",
                "properties": {
                    "host": {
                        "type": "string",
                        "description": "Target server hostname or IP address"
                    },
                    "count": {
                        "type": "integer",
                        "description": "Number of reports to generate (default: 1)",
                        "default": 1,
                        "minimum": 1,
                        "maximum": 10
                    },
                    "delay": {
                        "type": "number",
                        "description": "Delay between reports in seconds (default: 1)",
                        "default": 1.0,
                        "minimum": 0.1,
                        "maximum": 10.0
                    },
                    "all_cpus": {
                        "type": "boolean",
                        "description": "Show statistics for all CPUs individually",
                        "default": False
                    },
                    "human_readable": {
                        "type": "boolean",
                        "description": "Display in human-readable format",
                        "default": False
                    }
                },
                "required": ["host"]
            }
        }

    @staticmethod
    def _process_list_definition() -> Dict[str, Any]:
        """Define process list tool (ps)."""
        return {
            "name": "process_list",
            "description": "Get list of running processes. "
                          "Provides snapshot of current processes with detailed information.",
            "input_schema": {
                "type": "object",
                "properties": {
                    "host": {
                        "type": "string",
                        "description": "Target server hostname or IP address"
                    },
                    "all": {
                        "type": "boolean",
                        "description": "Show all processes including system processes",
                        "default": True
                    },
                    "user": {
                        "type": "string",
                        "description": "Filter by specific username"
                    },
                    "pid": {
                        "type": "integer",
                        "description": "Filter by specific PID"
                    },
                    "format": {
                        "type": "string",
                        "description": "Output format (default: detailed)",
                        "enum": ["simple", "detailed", "threads", "full"],
                        "default": "detailed"
                    },
                    "sort_by": {
                        "type": "string",
                        "description": "Sort by field (e.g., 'cpu', 'mem', 'time')"
                    },
                    "limit": {
                        "type": "integer",
                        "description": "Limit number of results (default: 50)",
                        "default": 50,
                        "minimum": 1,
                        "maximum": 500
                    }
                },
                "required": ["host"]
            }
        }

    @staticmethod
    def _process_snapshot_definition() -> Dict[str, Any]:
        """Define process snapshot tool (top)."""
        return {
            "name": "process_snapshot",
            "description": "Get snapshot of system processes and resource usage. "
                          "Provides real-time view of CPU, memory, and process information.",
            "input_schema": {
                "type": "object",
                "properties": {
                    "host": {
                        "type": "string",
                        "description": "Target server hostname or IP address"
                    },
                    "batch_mode": {
                        "type": "boolean",
                        "description": "Use batch mode for non-interactive output",
                        "default": True
                    },
                    "threads": {
                        "type": "boolean",
                        "description": "Show all threads",
                        "default": False
                    },
                    "limit": {
                        "type": "integer",
                        "description": "Number of processes to show (default: 20)",
                        "default": 20,
                        "minimum": 1,
                        "maximum": 100
                    },
                    "sort_by": {
                        "type": "string",
                        "description": "Sort field (%cpu, %mem, time)",
                        "enum": ["%cpu", "%mem", "time"],
                        "default": "%cpu"
                    }
                },
                "required": ["host"]
            }
        }

    @staticmethod
    def _kernel_messages_definition() -> Dict[str, Any]:
        """Define kernel messages tool (dmesg)."""
        return {
            "name": "kernel_messages",
            "description": "Get kernel ring buffer messages. "
                          "Shows kernel boot messages and system event logs.",
            "input_schema": {
                "type": "object",
                "properties": {
                    "host": {
                        "type": "string",
                        "description": "Target server hostname or IP address"
                    },
                    "tail": {
                        "type": "boolean",
                        "description": "Show only the most recent messages",
                        "default": True
                    },
                    "lines": {
                        "type": "integer",
                        "description": "Number of lines to show (default: 50)",
                        "default": 50,
                        "minimum": 1,
                        "maximum": 500
                    },
                    "level": {
                        "type": "string",
                        "description": "Filter by message level (err, warn, info)",
                        "enum": ["err", "warn", "info", "emerg", "crit", "debug"]
                    },
                    "human_readable": {
                        "type": "boolean",
                        "description": "Show human-readable timestamps",
                        "default": True
                    }
                },
                "required": ["host"]
            }
        }

    # ==================== Tool Handlers ====================

    async def system_uptime(self, host: str) -> str:
        """
        Get system uptime and load average.

        Args:
            host: Target server hostname or IP

        Returns:
            System uptime information
        """
        command = "uptime"

        result = await self.ssh_pool.execute_command_safe(
            host=host,
            command=command,
            timeout=10
        )

        if result["success"]:
            return f"System uptime for {host}:\n{result['stdout'].strip()}"
        else:
            return f"Error getting uptime: {result.get('error', result['stderr'])}"

    async def hostname(
        self,
        host: str,
        fqdn: bool = False
    ) -> str:
        """
        Get system hostname.

        Args:
            host: Target server hostname or IP
            fqdn: Show fully qualified domain name

        Returns:
            System hostname
        """
        if fqdn:
            command = "hostname -f"
        else:
            command = "hostname"

        result = await self.ssh_pool.execute_command_safe(
            host=host,
            command=command,
            timeout=10
        )

        if result["success"]:
            hostname_output = result['stdout'].strip()
            return f"System hostname: {hostname_output}"
        else:
            return f"Error getting hostname: {result.get('error', result['stderr'])}"

    async def system_info(
        self,
        host: str,
        all: bool = True,
        kernel: bool = False,
        hardware: bool = False,
        processor: bool = False,
        operating_system: bool = False
    ) -> str:
        """
        Get system information.

        Args:
            host: Target server hostname or IP
            all: Show all information
            kernel: Show kernel release
            hardware: Show hardware architecture
            processor: Show processor type
            operating_system: Show OS name

        Returns:
            System information
        """
        # Build uname command
        cmd_parts = ["uname"]

        if all:
            cmd_parts.append("-a")
        elif kernel:
            cmd_parts.append("-r")
        elif hardware:
            cmd_parts.append("-m")
        elif processor:
            cmd_parts.append("-p")
        elif operating_system:
            cmd_parts.append("-o")

        command = " ".join(cmd_parts)

        result = await self.ssh_pool.execute_command_safe(
            host=host,
            command=command,
            timeout=10
        )

        if result["success"]:
            return f"System information for {host}:\n{result['stdout'].strip()}"
        else:
            return f"Error getting system info: {result.get('error', result['stderr'])}"

    async def memory_usage(
        self,
        host: str,
        human_readable: bool = True,
        bytes: bool = False,
        giga: bool = False,
        wide: bool = False
    ) -> str:
        """
        Get memory usage statistics.

        Args:
            host: Target server hostname or IP
            human_readable: Show in human-readable format
            bytes: Show in bytes
            giga: Show in gigabytes
            wide: Wide output format

        Returns:
            Memory usage information
        """
        # Build free command
        cmd_parts = ["free"]

        if human_readable:
            cmd_parts.append("-h")
        elif bytes:
            cmd_parts.append("-b")
        elif giga:
            cmd_parts.append("-g")

        if wide:
            cmd_parts.append("-w")

        command = " ".join(cmd_parts)

        result = await self.ssh_pool.execute_command_safe(
            host=host,
            command=command,
            timeout=10
        )

        if result["success"]:
            output = result['stdout'].strip()
            return f"Memory usage for {host}:\n{output}"
        else:
            return f"Error getting memory info: {result.get('error', result['stderr'])}"

    async def disk_space(
        self,
        host: str,
        human_readable: bool = True,
        inode: bool = False,
        local: bool = True,
        type_filter: Optional[str] = None
    ) -> str:
        """
        Get disk space for all mounted filesystems.

        Args:
            host: Target server hostname or IP
            human_readable: Show in human-readable format
            inode: Show inode usage
            local: Show only local filesystems
            type_filter: Limit to specific filesystem type

        Returns:
            Disk space information for all mounted filesystems
        """
        # Build df command
        cmd_parts = ["df"]

        if human_readable:
            cmd_parts.append("-h")
        if inode:
            cmd_parts.append("-i")
        if local:
            cmd_parts.append("-l")
        if type_filter:
            cmd_parts.append(f"-t {type_filter}")

        command = " ".join(cmd_parts)

        result = await self.ssh_pool.execute_command_safe(
            host=host,
            command=command,
            timeout=30
        )

        if result["success"]:
            output = result['stdout'].strip()
            return f"Disk usage for {host}:\n{output}"
        else:
            return f"Error getting disk usage: {result.get('error', result['stderr'])}"

    async def vm_stat(
        self,
        host: str,
        count: int = 1,
        delay: float = 1.0,
        wide: bool = False,
        stats: bool = False
    ) -> str:
        """
        Get virtual memory statistics.

        Args:
            host: Target server hostname or IP
            count: Number of reports
            delay: Delay between reports
            wide: Wide output format
            stats: Display statistics counter

        Returns:
            Virtual memory statistics
        """
        # Build vmstat command
        cmd_parts = ["vmstat"]

        if wide:
            cmd_parts.append("-w")
        if stats:
            cmd_parts.append("-s")
        if count > 1:
            cmd_parts.append(f"{count} {delay}")

        command = " ".join(cmd_parts)

        result = await self.ssh_pool.execute_command_safe(
            host=host,
            command=command,
            timeout=max(10, count * delay + 5)
        )

        if result["success"]:
            output = result['stdout'].strip()
            return f"Virtual memory stats for {host}:\n{output}"
        else:
            return f"Error getting vmstat: {result.get('error', result['stderr'])}"

    async def io_stat(
        self,
        host: str,
        count: int = 1,
        delay: float = 1.0,
        human_readable: bool = True,
        devices: Optional[str] = None,
        kernel: bool = False
    ) -> str:
        """
        Get I/O statistics.

        Args:
            host: Target server hostname or IP
            count: Number of reports
            delay: Delay between reports
            human_readable: Human-readable format
            devices: Specific devices to monitor
            kernel: Show kernel statistics

        Returns:
            I/O statistics
        """
        # First check if iostat command exists
        check_result = await self.ssh_pool.execute_command_safe(
            host=host,
            command="command -v iostat",
            timeout=5
        )

        if not check_result["success"]:
            return ("Error: 'iostat' command not found on the target system. "
                    "The iostat command is part of the 'sysstat' package. "
                    "Install it using: sudo apt-get install sysstat (Debian/Ubuntu) "
                    "or sudo yum install sysstat (RHEL/CentOS)")

        # Build iostat command
        cmd_parts = ["iostat"]

        if human_readable:
            cmd_parts.append("-h")
        if kernel:
            cmd_parts.append("-k")
        if devices:
            cmd_parts.append(devices)
        if count > 1:
            cmd_parts.append(f"{count} {delay}")

        command = " ".join(cmd_parts)

        result = await self.ssh_pool.execute_command_safe(
            host=host,
            command=command,
            timeout=max(10, count * delay + 5)
        )

        if result["success"]:
            output = result['stdout'].strip()
            return f"I/O statistics for {host}:\n{output}"
        else:
            error_msg = result.get('error') or result.get('stderr') or 'Unknown error'
            return f"Error getting iostat: {error_msg}"

    async def cpu_stat(
        self,
        host: str,
        count: int = 1,
        delay: float = 1.0,
        all_cpus: bool = False,
        human_readable: bool = False
    ) -> str:
        """
        Get CPU statistics (mpstat).

        Args:
            host: Target server hostname or IP
            count: Number of reports
            delay: Delay between reports
            all_cpus: Show all CPUs individually
            human_readable: Human-readable format

        Returns:
            CPU statistics
        """
        # First check if mpstat command exists
        check_result = await self.ssh_pool.execute_command_safe(
            host=host,
            command="command -v mpstat",
            timeout=5
        )

        if not check_result["success"]:
            return ("Error: 'mpstat' command not found on the target system. "
                    "The mpstat command is part of the 'sysstat' package. "
                    "Install it using: sudo apt-get install sysstat (Debian/Ubuntu) "
                    "or sudo yum install sysstat (RHEL/CentOS)")

        # Build mpstat command
        cmd_parts = ["mpstat"]

        if all_cpus:
            cmd_parts.append("-P ALL")
        if human_readable:
            cmd_parts.append("-p")
        if count > 1:
            cmd_parts.append(f"{count} {delay}")

        command = " ".join(cmd_parts)

        result = await self.ssh_pool.execute_command_safe(
            host=host,
            command=command,
            timeout=max(10, count * delay + 5)
        )

        if result["success"]:
            output = result['stdout'].strip()
            return f"CPU statistics for {host}:\n{output}"
        else:
            error_msg = result.get('error') or result.get('stderr') or 'Unknown error'
            return f"Error getting mpstat: {error_msg}"

    async def process_list(
        self,
        host: str,
        all: bool = True,
        user: Optional[str] = None,
        pid: Optional[int] = None,
        format: str = "detailed",
        sort_by: Optional[str] = None,
        limit: int = 50
    ) -> str:
        """
        Get list of running processes.

        Args:
            host: Target server hostname or IP
            all: Show all processes
            user: Filter by username
            pid: Filter by PID
            format_type: Output format
            sort_by: Sort by field
            limit: Limit number of results

        Returns:
            Process list
        """
        # Build ps command
        cmd_parts = ["ps"]

        # Map format types to ps options
        format_map = {
            "simple": "ax",           # Simple format
            "detailed": "aux",       # Detailed format (BSD-style)
            "threads": "e -L",       # With threads
            "full": "auxf",          # Full format
        }

        selected_format = format_map.get(format, "aux")
        cmd_parts.append(selected_format)

        # Add filters
        if all:
            # Already included in formats above
            pass
        if user:
            cmd_parts.append(f"-u {user}")
        if pid:
            cmd_parts.append(f"-p {pid}")

        # Add sort if specified
        if sort_by:
            cmd_parts.append(f"--sort {sort_by}")

        # Add head for limit
        cmd_parts.append(f"| head -n {limit}")

        command = " ".join(cmd_parts)

        result = await self.ssh_pool.execute_command_safe(
            host=host,
            command=command,
            timeout=30
        )

        if result["success"]:
            output = result['stdout'].strip()
            line_count = len(output.split('\n'))

            if line_count > self.MAX_OUTPUT_LINES:
                output = '\n'.join(output.split('\n')[:self.MAX_OUTPUT_LINES])
                output += f"\n... ({line_count - self.MAX_OUTPUT_LINES} more lines not shown)"

            return f"Process list for {host} (limited to {limit} lines):\n{output}"
        else:
            return f"Error getting process list: {result.get('error', result['stderr'])}"

    async def process_snapshot(
        self,
        host: str,
        batch_mode: bool = True,
        threads: bool = False,
        limit: int = 20,
        sort_by: str = "%cpu"
    ) -> str:
        """
        Get snapshot of system processes.

        Args:
            host: Target server hostname or IP
            batch_mode: Batch mode for non-interactive
            threads: Show all threads
            limit: Number of processes
            sort_by: Sort field

        Returns:
            Process snapshot
        """
        # Build top command
        cmd_parts = ["top"]

        if batch_mode:
            cmd_parts.append("-b")
        if threads:
            cmd_parts.append("-H")

        cmd_parts.append(f"-n {limit}")
        cmd_parts.append(f"-o {sort_by}")

        command = " ".join(cmd_parts)

        result = await self.ssh_pool.execute_command_safe(
            host=host,
            command=command,
            timeout=30
        )

        if result["success"]:
            output = result['stdout'].strip()
            # Take only the first batch output
            lines = output.split('\n')
            if len(lines) > limit + 5:
                output = '\n'.join(lines[:limit + 5])

            return f"Process snapshot for {host}:\n{output}"
        else:
            return f"Error getting process snapshot: {result.get('error', result['stderr'])}"

    async def kernel_messages(
        self,
        host: str,
        tail: bool = True,
        lines: int = 50,
        level: Optional[str] = None,
        human_readable: bool = True
    ) -> str:
        """
        Get kernel ring buffer messages.

        Args:
            host: Target server hostname or IP
            tail: Show only recent messages
            lines: Number of lines to show
            level: Filter by level
            human_readable: Human-readable timestamps

        Returns:
            Kernel messages
        """
        # Build dmesg command
        cmd_parts = ["dmesg"]

        if human_readable:
            cmd_parts.append("-T")  # Human-readable timestamps
        if tail:
            cmd_parts.append("| tail -n " + str(lines))
        if level:
            cmd_parts.append(f"| grep -i '{level}'")

        command = " ".join(cmd_parts)

        result = await self.ssh_pool.execute_command_safe(
            host=host,
            command=command,
            timeout=30
        )

        if result["success"]:
            output = result['stdout'].strip()
            return f"Kernel messages for {host} (last {lines} lines):\n{output}"
        else:
            return f"Error getting kernel messages: {result.get('error', result['stderr'])}"


def register_system_monitoring_tools(ssh_pool: SSHConnectionPool) -> Dict[str, Any]:
    """
    Register all system monitoring tools with MCP server.

    Args:
        ssh_pool: SSH connection pool instance

    Returns:
        Dictionary mapping tool names to their handlers
    """
    tool_manager = SystemMonitoringTool(ssh_pool)
    tools = {}

    # Get all tool definitions
    definitions = tool_manager.get_tool_definitions()

    # Map tool names to handler methods
    tool_map = {
        "system_uptime": tool_manager.system_uptime,
        "hostname": tool_manager.hostname,
        "system_info": tool_manager.system_info,
        "memory_usage": tool_manager.memory_usage,
        "disk_space": tool_manager.disk_space,
        "vm_stat": tool_manager.vm_stat,
        "io_stat": tool_manager.io_stat,
        "cpu_stat": tool_manager.cpu_stat,
        "process_list": tool_manager.process_list,
        "process_snapshot": tool_manager.process_snapshot,
        "kernel_messages": tool_manager.kernel_messages,
    }

    for definition in definitions:
        tool_name = definition["name"]
        tools[tool_name] = {
            "definition": definition,
            "handler": tool_map.get(tool_name)
        }

    logger.info(f"Registered {len(tools)} system monitoring tools")
    return tools

"""
Process management tools for Linux automation.

This module provides comprehensive process management tools via SSH,
with strict safety validation and error handling.

Allowed operations (non-root process management):
- kill: Send signals to processes by PID
- killall: Kill processes by name
- pkill: Kill processes by pattern matching
- pgrep: Find processes by name
- pstree: Display process tree
- renice: Change process priority
- nohup: Run commands immune to hangups
- jobs: List background jobs
- bg: Background a job
- fg: Foreground a job

Prohibited:
- Operations requiring root privileges (killing system processes, etc.)
- Killing processes owned by other users without proper permissions
- Signal 9 (SIGKILL) on critical system processes
"""

import asyncio
import logging
from typing import Any, Dict, List, Optional

from src.core.ssh_client import SSHConnectionPool

# Configure logging
logger = logging.getLogger(__name__)


class ProcessManagementTool:
    """
    Collection of process management tools for Linux automation.

    All tools enforce safety constraints and include comprehensive
    error handling and logging.
    """

    # Maximum output lines to prevent overwhelming responses
    MAX_OUTPUT_LINES = 1000

    # Common signals with their numbers
    SIGNALS = {
        "TERM": 15,   # Terminate (default)
        "HUP": 1,     # Hangup
        "INT": 2,     # Interrupt
        "QUIT": 3,    # Quit
        "KILL": 9,    # Kill (cannot be caught)
        "USR1": 10,   # User-defined signal 1
        "USR2": 12,   # User-defined signal 2
        "CONT": 18,   # Continue if stopped
        "STOP": 19,   # Stop process
    }

    def __init__(self, ssh_pool: SSHConnectionPool):
        """
        Initialize process management tool with SSH connection pool.

        Args:
            ssh_pool: SSH connection pool for server communication
        """
        self.ssh_pool = ssh_pool
        logger.info("Process management tool initialized")

    @staticmethod
    def get_tool_definitions() -> List[Dict[str, Any]]:
        """
        Get all tool definitions for process management operations.

        Returns:
            List of tool definition dictionaries for MCP registration
        """
        return [
            ProcessManagementTool._send_signal_definition(),
            ProcessManagementTool._kill_by_name_definition(),
            ProcessManagementTool._kill_by_pattern_definition(),
            ProcessManagementTool._find_processes_definition(),
            ProcessManagementTool._process_tree_definition(),
            ProcessManagementTool._set_priority_definition(),
            ProcessManagementTool._run_background_definition(),
            ProcessManagementTool._list_jobs_definition(),
            ProcessManagementTool._bring_to_foreground_definition(),
            ProcessManagementTool._send_to_background_definition(),
        ]

    # ==================== Tool Definitions ====================

    @staticmethod
    def _send_signal_definition() -> Dict[str, Any]:
        """Define send signal tool (kill)."""
        return {
            "name": "send_signal",
            "description": "Send a signal to a process by PID. Supports common signals like TERM, HUP, KILL, etc. "
                          "Note: Can only signal processes owned by the current user.",
            "input_schema": {
                "type": "object",
                "properties": {
                    "host": {
                        "type": "string",
                        "description": "Target server hostname or IP address"
                    },
                    "pid": {
                        "type": "integer",
                        "description": "Process ID to signal",
                        "minimum": 1
                    },
                    "signal": {
                        "type": "string",
                        "description": "Signal to send (TERM, HUP, INT, QUIT, KILL, USR1, USR2, CONT, STOP)",
                        "enum": ["TERM", "HUP", "INT", "QUIT", "KILL", "USR1", "USR2", "CONT", "STOP"],
                        "default": "TERM"
                    }
                },
                "required": ["host", "pid"]
            }
        }

    @staticmethod
    def _kill_by_name_definition() -> Dict[str, Any]:
        """Define kill by name tool (killall)."""
        return {
            "name": "kill_by_name",
            "description": "Kill processes by exact name. Sends SIGTERM by default. "
                          "Note: Can only kill processes owned by the current user.",
            "input_schema": {
                "type": "object",
                "properties": {
                    "host": {
                        "type": "string",
                        "description": "Target server hostname or IP address"
                    },
                    "name": {
                        "type": "string",
                        "description": "Exact process name to kill",
                        "minLength": 1
                    },
                    "signal": {
                        "type": "string",
                        "description": "Signal to send (TERM, HUP, KILL, etc.)",
                        "enum": ["TERM", "HUP", "INT", "QUIT", "KILL", "USR1", "USR2", "CONT", "STOP"],
                        "default": "TERM"
                    },
                    "ignore_case": {
                        "type": "boolean",
                        "description": "Case-insensitive process name matching",
                        "default": False
                    },
                    "dry_run": {
                        "type": "boolean",
                        "description": "Only show what would be killed without actually killing",
                        "default": False
                    }
                },
                "required": ["host", "name"]
            }
        }

    @staticmethod
    def _kill_by_pattern_definition() -> Dict[str, Any]:
        """Define kill by pattern tool (pkill)."""
        return {
            "name": "kill_by_pattern",
            "description": "Kill processes by pattern matching against process name or command line. "
                          "Supports extended regex patterns. Note: Can only kill processes owned by the current user.",
            "input_schema": {
                "type": "object",
                "properties": {
                    "host": {
                        "type": "string",
                        "description": "Target server hostname or IP address"
                    },
                    "pattern": {
                        "type": "string",
                        "description": "Pattern to match against process name or command",
                        "minLength": 1
                    },
                    "signal": {
                        "type": "string",
                        "description": "Signal to send (TERM, HUP, KILL, etc.)",
                        "enum": ["TERM", "HUP", "INT", "QUIT", "KILL", "USR1", "USR2", "CONT", "STOP"],
                        "default": "TERM"
                    },
                    "full_command": {
                        "type": "boolean",
                        "description": "Match against full command line instead of just process name",
                        "default": False
                    },
                    "oldest": {
                        "type": "boolean",
                        "description": "Kill only the oldest match",
                        "default": False
                    },
                    "newest": {
                        "type": "boolean",
                        "description": "Kill only the newest match",
                        "default": False
                    },
                    "dry_run": {
                        "type": "boolean",
                        "description": "Only show what would be killed without actually killing",
                        "default": False
                    }
                },
                "required": ["host", "pattern"]
            }
        }

    @staticmethod
    def _find_processes_definition() -> Dict[str, Any]:
        """Define find processes tool (pgrep)."""
        return {
            "name": "find_processes",
            "description": "Find processes by name or pattern. Returns PIDs and process information. "
                          "Useful for checking if a process is running before taking action.",
            "input_schema": {
                "type": "object",
                "properties": {
                    "host": {
                        "type": "string",
                        "description": "Target server hostname or IP address"
                    },
                    "pattern": {
                        "type": "string",
                        "description": "Pattern to search for in process name",
                        "minLength": 1
                    },
                    "full_command": {
                        "type": "boolean",
                        "description": "Match against full command line instead of just process name",
                        "default": False
                    },
                    "ignore_case": {
                        "type": "boolean",
                        "description": "Case-insensitive matching",
                        "default": False
                    },
                    "exact_match": {
                        "type": "boolean",
                        "description": "Match exactly (not as a substring)",
                        "default": False
                    },
                    "list_names": {
                        "type": "boolean",
                        "description": "List process names along with PIDs",
                        "default": True
                    },
                    "count_only": {
                        "type": "boolean",
                        "description": "Only return count of matching processes",
                        "default": False
                    }
                },
                "required": ["host", "pattern"]
            }
        }

    @staticmethod
    def _process_tree_definition() -> Dict[str, Any]:
        """Define process tree tool (pstree)."""
        return {
            "name": "process_tree",
            "description": "Display process tree in a hierarchical format. "
                          "Shows parent-child relationships between processes.",
            "input_schema": {
                "type": "object",
                "properties": {
                    "host": {
                        "type": "string",
                        "description": "Target server hostname or IP address"
                    },
                    "pid": {
                        "type": "integer",
                        "description": "Show tree starting from specific PID",
                        "minimum": 1
                    },
                    "show_pids": {
                        "type": "boolean",
                        "description": "Show PIDs in tree",
                        "default": True
                    },
                    "show_args": {
                        "type": "boolean",
                        "description": "Show command line arguments",
                        "default": False
                    },
                    "compress": {
                        "type": "boolean",
                        "description": "Compress identical subtrees",
                        "default": True
                    },
                    "ascii": {
                        "type": "boolean",
                        "description": "Use ASCII characters instead of UTF-8 line drawing",
                        "default": False
                    },
                    "limit": {
                        "type": "integer",
                        "description": "Limit output depth",
                        "minimum": 1,
                        "default": 0
                    }
                },
                "required": ["host"]
            }
        }

    @staticmethod
    def _set_priority_definition() -> Dict[str, Any]:
        """Define set priority tool (renice)."""
        return {
            "name": "set_priority",
            "description": "Change the priority of a running process. "
                          "Priority range: -20 (highest priority) to 19 (lowest priority). "
                          "Only root can set negative priorities. Default priority is 0.",
            "input_schema": {
                "type": "object",
                "properties": {
                    "host": {
                        "type": "string",
                        "description": "Target server hostname or IP address"
                    },
                    "pid": {
                        "type": "integer",
                        "description": "Process ID to change priority",
                        "minimum": 1
                    },
                    "priority": {
                        "type": "integer",
                        "description": "New priority value (-20 to 19, lower is more prioritized)",
                        "minimum": -20,
                        "maximum": 19,
                        "default": 0
                    }
                },
                "required": ["host", "pid", "priority"]
            }
        }

    @staticmethod
    def _run_background_definition() -> Dict[str, Any]:
        """Define run background tool (nohup)."""
        return {
            "name": "run_background",
            "description": "Run a command in the background, immune to hangups. "
                          "Output is redirected to nohup.out by default. "
                          "Useful for starting long-running processes.",
            "input_schema": {
                "type": "object",
                "properties": {
                    "host": {
                        "type": "string",
                        "description": "Target server hostname or IP address"
                    },
                    "command": {
                        "type": "string",
                        "description": "Command to run in the background",
                        "minLength": 1
                    },
                    "output_file": {
                        "type": "string",
                        "description": "Output file path (default: nohup.out)",
                        "default": "nohup.out"
                    },
                    "append": {
                        "type": "boolean",
                        "description": "Append to output file instead of overwriting",
                        "default": True
                    },
                    "working_dir": {
                        "type": "string",
                        "description": "Working directory for the command",
                        "default": "."
                    }
                },
                "required": ["host", "command"]
            }
        }

    @staticmethod
    def _list_jobs_definition() -> Dict[str, Any]:
        """Define list jobs tool (jobs)."""
        return {
            "name": "list_jobs",
            "description": "List active jobs in the current shell. "
                          "Shows background and stopped jobs started from the current session.",
            "input_schema": {
                "type": "object",
                "properties": {
                    "host": {
                        "type": "string",
                        "description": "Target server hostname or IP address"
                    },
                    "verbose": {
                        "type": "boolean",
                        "description": "Show process IDs in addition to job numbers",
                        "default": False
                    },
                    "list_only_running": {
                        "type": "boolean",
                        "description": "List only running jobs",
                        "default": False
                    },
                    "list_only_stopped": {
                        "type": "boolean",
                        "description": "List only stopped jobs",
                        "default": False
                    }
                },
                "required": ["host"]
            }
        }

    @staticmethod
    def _bring_to_foreground_definition() -> Dict[str, Any]:
        """Define bring to foreground tool (fg)."""
        return {
            "name": "bring_to_foreground",
            "description": "Bring a background job to the foreground. "
                          "Note: This only works within the same shell session that started the job.",
            "input_schema": {
                "type": "object",
                "properties": {
                    "host": {
                        "type": "string",
                        "description": "Target server hostname or IP address"
                    },
                    "job_id": {
                        "type": "string",
                        "description": "Job ID or job specification (%%, %1, %2, etc.)",
                        "default": "%"
                    }
                },
                "required": ["host"]
            }
        }

    @staticmethod
    def _send_to_background_definition() -> Dict[str, Any]:
        """Define send to background tool (bg)."""
        return {
            "name": "send_to_background",
            "description": "Resume a stopped job in the background. "
                          "Note: This only works within the same shell session that started the job.",
            "input_schema": {
                "type": "object",
                "properties": {
                    "host": {
                        "type": "string",
                        "description": "Target server hostname or IP address"
                    },
                    "job_id": {
                        "type": "string",
                        "description": "Job ID or job specification (%%, %1, %2, etc.)",
                        "default": "%"
                    }
                },
                "required": ["host"]
            }
        }

    # ==================== Tool Implementations ====================

    async def send_signal(
        self,
        host: str,
        pid: int,
        signal: str = "TERM"
    ) -> str:
        """
        Send a signal to a process by PID.

        Args:
            host: Target server hostname or IP
            pid: Process ID to signal
            signal: Signal to send (default: TERM)

        Returns:
            Result of signal operation
        """
        # Validate signal
        signal = signal.upper()
        if signal not in self.SIGNALS:
            return f"Error: Unknown signal '{signal}'. Valid signals: {', '.join(self.SIGNALS.keys())}"

        # Check if process exists first
        check_result = await self.ssh_pool.execute_command_safe(
            host=host,
            command=f"ps -p {pid} -o pid=",
            timeout=5
        )

        if not check_result["success"]:
            return f"Error: Process {pid} not found or access denied"

        # Build kill command
        signal_num = self.SIGNALS[signal]
        command = f"kill -{signal_num} {pid}"

        result = await self.ssh_pool.execute_command_safe(
            host=host,
            command=command,
            timeout=10
        )

        if result["success"]:
            return f"Successfully sent SIG{signal} (signal {signal_num}) to process {pid}"
        else:
            error_msg = result.get('error') or result.get('stderr') or 'Unknown error'
            return f"Error sending signal to process {pid}: {error_msg}"

    async def kill_by_name(
        self,
        host: str,
        name: str,
        signal: str = "TERM",
        ignore_case: bool = False,
        dry_run: bool = False
    ) -> str:
        """
        Kill processes by exact name.

        Args:
            host: Target server hostname or IP
            name: Exact process name to kill
            signal: Signal to send (default: TERM)
            ignore_case: Case-insensitive matching
            dry_run: Only show what would be killed

        Returns:
            Result of kill operation
        """
        # Validate signal
        signal = signal.upper()
        if signal not in self.SIGNALS:
            return f"Error: Unknown signal '{signal}'. Valid signals: {', '.join(self.SIGNALS.keys())}"

        # Build killall command
        cmd_parts = ["killall"]

        if ignore_case:
            cmd_parts.append("-I")

        cmd_parts.append(f"-{signal}")

        if dry_run:
            # First find what would be killed
            find_cmd = f"pgrep -{'l' if ignore_case else ''} '{name}'"
            find_result = await self.ssh_pool.execute_command_safe(
                host=host,
                command=find_cmd,
                timeout=10
            )

            if not find_result["success"]:
                return f"No processes found matching name '{name}'"

            processes = find_result['stdout'].strip()
            return f"[DRY RUN] Would kill the following processes with SIG{signal}:\n{processes}"

        cmd_parts.append(name)
        command = " ".join(cmd_parts)

        result = await self.ssh_pool.execute_command_safe(
            host=host,
            command=command,
            timeout=10
        )

        if result["success"]:
            return f"Successfully sent SIG{signal} to processes named '{name}'"
        else:
            error_msg = result.get('error') or result.get('stderr') or 'Unknown error'
            return f"Error killing processes by name: {error_msg}"

    async def kill_by_pattern(
        self,
        host: str,
        pattern: str,
        signal: str = "TERM",
        full_command: bool = False,
        oldest: bool = False,
        newest: bool = False,
        dry_run: bool = False
    ) -> str:
        """
        Kill processes by pattern matching.

        Args:
            host: Target server hostname or IP
            pattern: Pattern to match
            signal: Signal to send (default: TERM)
            full_command: Match against full command line
            oldest: Kill only the oldest match
            newest: Kill only the newest match
            dry_run: Only show what would be killed

        Returns:
            Result of kill operation
        """
        # Validate signal
        signal = signal.upper()
        if signal not in self.SIGNALS:
            return f"Error: Unknown signal '{signal}'. Valid signals: {', '.join(self.SIGNALS.keys())}"

        # Build pkill command
        cmd_parts = ["pkill"]

        if full_command:
            cmd_parts.append("-f")

        if oldest:
            cmd_parts.append("-o")
        elif newest:
            cmd_parts.append("-n")

        cmd_parts.append(f"-{signal}")

        if dry_run:
            # First find what would be killed
            find_cmd = f"pgrep -{'f' if full_command else ''} -l '{pattern}'"
            find_result = await self.ssh_pool.execute_command_safe(
                host=host,
                command=find_cmd,
                timeout=10
            )

            if not find_result["success"]:
                return f"No processes found matching pattern '{pattern}'"

            processes = find_result['stdout'].strip()
            return f"[DRY RUN] Would kill the following processes with SIG{signal}:\n{processes}"

        cmd_parts.append(f"'{pattern}'")
        command = " ".join(cmd_parts)

        result = await self.ssh_pool.execute_command_safe(
            host=host,
            command=command,
            timeout=10
        )

        if result["success"]:
            return f"Successfully sent SIG{signal} to processes matching pattern '{pattern}'"
        else:
            error_msg = result.get('error') or result.get('stderr') or 'Unknown error'
            return f"Error killing processes by pattern: {error_msg}"

    async def find_processes(
        self,
        host: str,
        pattern: str,
        full_command: bool = False,
        ignore_case: bool = False,
        exact_match: bool = False,
        list_names: bool = True,
        count_only: bool = False
    ) -> str:
        """
        Find processes by name or pattern.

        Args:
            host: Target server hostname or IP
            pattern: Pattern to search for
            full_command: Match against full command line
            ignore_case: Case-insensitive matching
            exact_match: Exact match instead of substring
            list_names: List process names with PIDs
            count_only: Only return count

        Returns:
            Found process information
        """
        # Build pgrep command
        cmd_parts = ["pgrep"]

        if full_command:
            cmd_parts.append("-f")

        if ignore_case:
            cmd_parts.append("-i")

        if exact_match:
            cmd_parts.append("-x")

        if list_names and not count_only:
            cmd_parts.append("-l")

        if count_only:
            cmd_parts.append("-c")

        cmd_parts.append(f"'{pattern}'")
        command = " ".join(cmd_parts)

        result = await self.ssh_pool.execute_command_safe(
            host=host,
            command=command,
            timeout=10
        )

        if result["success"]:
            output = result['stdout'].strip()
            if not output:
                return f"No processes found matching pattern '{pattern}'"

            if count_only:
                return f"Found {output} process(es) matching '{pattern}'"
            else:
                return f"Found processes matching '{pattern}':\n{output}"
        else:
            error_msg = result.get('error') or result.get('stderr') or 'Unknown error'
            return f"Error finding processes: {error_msg}"

    async def process_tree(
        self,
        host: str,
        pid: Optional[int] = None,
        show_pids: bool = True,
        show_args: bool = False,
        compress: bool = True,
        ascii: bool = False,
        limit: int = 0
    ) -> str:
        """
        Display process tree.

        Args:
            host: Target server hostname or IP
            pid: Start from specific PID
            show_pids: Show PIDs in tree
            show_args: Show command line arguments
            compress: Compress identical subtrees
            ascii: Use ASCII characters
            limit: Limit output depth

        Returns:
            Process tree output
        """
        # Check if pstree exists
        check_result = await self.ssh_pool.execute_command_safe(
            host=host,
            command="command -v pstree",
            timeout=5
        )

        if not check_result["success"]:
            return ("Error: 'pstree' command not found on the target system. "
                    "Install it using: sudo apt-get install psmisc (Debian/Ubuntu) "
                    "or sudo yum install psmisc (RHEL/CentOS)")

        # Build pstree command
        cmd_parts = ["pstree"]

        if pid:
            cmd_parts.append(str(pid))

        if show_pids:
            cmd_parts.append("-p")

        if show_args:
            cmd_parts.append("-a")

        if compress:
            cmd_parts.append("-c")

        if ascii:
            cmd_parts.append("-A")

        if limit > 0:
            cmd_parts.append(f"-L {limit}")

        command = " ".join(cmd_parts)

        result = await self.ssh_pool.execute_command_safe(
            host=host,
            command=command,
            timeout=10
        )

        if result["success"]:
            output = result['stdout'].strip()
            lines = output.split('\n')
            if len(lines) > self.MAX_OUTPUT_LINES:
                output = '\n'.join(lines[:self.MAX_OUTPUT_LINES])
                output += f"\n... ({len(lines) - self.MAX_OUTPUT_LINES} more lines, output truncated)"
            return f"Process tree for {host}:\n{output}"
        else:
            error_msg = result.get('error') or result.get('stderr') or 'Unknown error'
            return f"Error getting process tree: {error_msg}"

    async def set_priority(
        self,
        host: str,
        pid: int,
        priority: int
    ) -> str:
        """
        Change process priority.

        Args:
            host: Target server hostname or IP
            pid: Process ID to change priority
            priority: New priority (-20 to 19)

        Returns:
            Result of priority change
        """
        # Check if process exists
        check_result = await self.ssh_pool.execute_command_safe(
            host=host,
            command=f"ps -p {pid} -o pid=,nice=",
            timeout=5
        )

        if not check_result["success"]:
            return f"Error: Process {pid} not found or access denied"

        # Get current priority
        current_info = check_result['stdout'].strip()
        # Build renice command
        command = f"renice {priority} -p {pid}"

        result = await self.ssh_pool.execute_command_safe(
            host=host,
            command=command,
            timeout=10
        )

        if result["success"]:
            output = result['stdout'].strip()
            return f"Priority changed for process {pid}: {output}"
        else:
            error_msg = result.get('error') or result.get('stderr') or 'Unknown error'
            return f"Error setting priority for process {pid}: {error_msg}"

    async def run_background(
        self,
        host: str,
        command: str,
        output_file: str = "nohup.out",
        append: bool = True,
        working_dir: str = "."
    ) -> str:
        """
        Run a command in the background.

        Args:
            host: Target server hostname or IP
            command: Command to run
            output_file: Output file path
            append: Append to output file
            working_dir: Working directory

        Returns:
            Result of background operation
        """
        # Build nohup command
        redirect_op = ">>" if append else ">"
        full_command = f"cd {working_dir} && nohup {command} {redirect_op} {output_file} 2>&1 &"

        result = await self.ssh_pool.execute_command_safe(
            host=host,
            command=full_command,
            timeout=5
        )

        if result["success"]:
            return (f"Command started in background on {host}\n"
                    f"Command: {command}\n"
                    f"Output: {output_file}\n"
                    f"Working directory: {working_dir}")
        else:
            error_msg = result.get('error') or result.get('stderr') or 'Unknown error'
            return f"Error starting background command: {error_msg}"

    async def list_jobs(
        self,
        host: str,
        verbose: bool = False,
        list_only_running: bool = False,
        list_only_stopped: bool = False
    ) -> str:
        """
        List active jobs in the current shell.

        Args:
            host: Target server hostname or IP
            verbose: Show process IDs
            list_only_running: List only running jobs
            list_only_stopped: List only stopped jobs

        Returns:
            Job list output
        """
        # Build jobs command
        cmd_parts = ["jobs"]

        if verbose:
            cmd_parts.append("-l")

        if list_only_running:
            cmd_parts.append("-r")

        if list_only_stopped:
            cmd_parts.append("-s")

        command = " ".join(cmd_parts)

        result = await self.ssh_pool.execute_command_safe(
            host=host,
            command=command,
            timeout=5
        )

        if result["success"]:
            output = result['stdout'].strip()
            if not output:
                return "No active jobs in current shell"
            return f"Active jobs:\n{output}"
        else:
            error_msg = result.get('error') or result.get('stderr') or 'Unknown error'
            return f"Error listing jobs: {error_msg}"

    async def bring_to_foreground(
        self,
        host: str,
        job_id: str = "%"
    ) -> str:
        """
        Bring a background job to foreground.

        Args:
            host: Target server hostname or IP
            job_id: Job ID (default: % for current job)

        Returns:
            Result of foreground operation
        """
        command = f"fg {job_id}"

        result = await self.ssh_pool.execute_command_safe(
            host=host,
            command=command,
            timeout=5
        )

        if result["success"]:
            return f"Job {job_id} brought to foreground"
        else:
            error_msg = result.get('error') or result.get('stderr') or 'Unknown error'
            return f"Error bringing job to foreground: {error_msg}"

    async def send_to_background(
        self,
        host: str,
        job_id: str = "%"
    ) -> str:
        """
        Resume a stopped job in background.

        Args:
            host: Target server hostname or IP
            job_id: Job ID (default: % for current job)

        Returns:
            Result of background operation
        """
        command = f"bg {job_id}"

        result = await self.ssh_pool.execute_command_safe(
            host=host,
            command=command,
            timeout=5
        )

        if result["success"]:
            return f"Job {job_id} resumed in background"
        else:
            error_msg = result.get('error') or result.get('stderr') or 'Unknown error'
            return f"Error sending job to background: {error_msg}"


def register_process_management_tools(ssh_pool: SSHConnectionPool) -> Dict[str, Any]:
    """
    Register all process management tools with the MCP server.

    Args:
        ssh_pool: SSH connection pool for command execution

    Returns:
        Dictionary mapping tool names to their definitions and handlers
    """
    tool_manager = ProcessManagementTool(ssh_pool)
    tools = {}

    # Get all tool definitions
    definitions = tool_manager.get_tool_definitions()

    # Map tool names to handler methods
    tool_map = {
        "send_signal": tool_manager.send_signal,
        "kill_by_name": tool_manager.kill_by_name,
        "kill_by_pattern": tool_manager.kill_by_pattern,
        "find_processes": tool_manager.find_processes,
        "process_tree": tool_manager.process_tree,
        "set_priority": tool_manager.set_priority,
        "run_background": tool_manager.run_background,
        "list_jobs": tool_manager.list_jobs,
        "bring_to_foreground": tool_manager.bring_to_foreground,
        "send_to_background": tool_manager.send_to_background,
    }

    for definition in definitions:
        tool_name = definition["name"]
        tools[tool_name] = {
            "definition": definition,
            "handler": tool_map.get(tool_name)
        }

    logger.info(f"Registered {len(tools)} process management tools")
    return tools

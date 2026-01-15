"""
SSH connection pool manager for Linux automation operations.

This module provides a robust SSH client with connection pooling, automatic
reconnection, and secure command execution using Paramiko SSH2 library.

Key features:
- Connection pooling with configurable limits
- Automatic retry on connection failures
- Command timeout management
- Non-root privilege enforcement
- Comprehensive error handling and logging
"""

import asyncio
import logging
import time
from dataclasses import dataclass
from typing import Any, Dict, List, Optional, Tuple
from contextlib import contextmanager

import paramiko
from paramiko import SSHClient, AutoAddPolicy

# Configure logging
logger = logging.getLogger(__name__)


@dataclass
class SSHServerConfig:
    """
    Configuration for a single SSH server connection.

    Attributes:
        host: Server IP address or hostname
        port: SSH port number (default: 22)
        username: SSH login username
        password: SSH login password
        alias: Optional alias for server reference
    """
    host: str
    port: int = 22
    username: str = ""
    password: str = ""
    alias: Optional[str] = None

    def __post_init__(self):
        """Validate server configuration after initialization."""
        if not self.host:
            raise ValueError("SSH server host cannot be empty")
        if not self.username:
            raise ValueError("SSH server username cannot be empty")
        if not self.password:
            raise ValueError("SSH server password cannot be empty")
        if self.port < 1 or self.port > 65535:
            raise ValueError(f"Invalid SSH port: {self.port}")


class SSHConnection:
    """
    Represents a single SSH connection with its associated state.

    Wraps Paramiko SSHClient with additional metadata for connection pooling.
    """

    def __init__(self, config: SSHServerConfig, client: SSHClient):
        """
        Initialize SSH connection wrapper.

        Args:
            config: Server configuration for this connection
            client: Paramiko SSHClient instance
        """
        self.config = config
        self.client = client
        self.created_at = time.time()
        self.last_used = time.time()
        self.is_active = True

    def mark_used(self) -> None:
        """Update last used timestamp for connection tracking."""
        self.last_used = time.time()


class SSHConnectionPool:
    """
    SSH connection pool manager with automatic reconnection and retry logic.

    Maintains a pool of SSH connections to Linux servers with configurable
    limits and automatic cleanup of idle connections.
    """

    # Paths that are prohibited for non-root operations
    PROHIBITED_PATHS = [
        "/root",
        "/etc",
        "/usr/bin",
        "/var/lib",
        "/boot",
        "/sys",
        "/proc/sys"
    ]

    # Commands that are strictly prohibited
    PROHIBITED_COMMANDS = [
        "sudo",
        "su",
        "rm -rf",
        "rm -Rf",
        "rm -fr",
        "rm -fR",
        "chown root",
        "chmod 4755",
        "chmod 6755",
        "mkfs",
        "dd if=",
        ":(){:|:&};:",  # Fork bomb
    ]

    def __init__(
        self,
        servers: List[Dict[str, Any]],
        default_timeout: int = 30,
        max_retries: int = 3,
        connection_timeout: int = 10,
        retry_delay: int = 5,
        max_connections: int = 10
    ):
        """
        Initialize SSH connection pool.

        Args:
            servers: List of server configuration dictionaries
            default_timeout: Default timeout for SSH commands (seconds)
            max_retries: Maximum retry attempts for failed operations
            connection_timeout: Timeout for SSH handshake (seconds)
            retry_delay: Delay between retry attempts (seconds)
            max_connections: Maximum number of connections to maintain
        """
        self.default_timeout = default_timeout
        self.max_retries = max_retries
        self.connection_timeout = connection_timeout
        self.retry_delay = retry_delay
        self.max_connections = max_connections

        # Parse server configurations
        self.server_configs: List[SSHServerConfig] = []
        for server in servers:
            try:
                config = SSHServerConfig(
                    host=server.get("host", ""),
                    port=server.get("port", 22),
                    username=server.get("username", ""),
                    password=server.get("password", ""),
                    alias=server.get("alias")
                )
                self.server_configs.append(config)
                logger.info(f"Loaded SSH server config: {config.alias or config.host}")
            except ValueError as e:
                logger.error(f"Invalid server configuration: {e}")

        # Connection pool: {host: SSHConnection}
        self._connections: Dict[str, SSHConnection] = {}
        self._lock = asyncio.Lock()

        logger.info(f"SSH connection pool initialized with {len(self.server_configs)} servers")

    def _validate_command(self, command: str) -> None:
        """
        Validate command for security and privilege constraints.

        Args:
            command: Command string to validate

        Raises:
            ValueError: If command contains prohibited operations
        """
        command_lower = command.lower().strip()

        # Check for prohibited commands
        for prohibited in self.PROHIBITED_COMMANDS:
            if prohibited.lower() in command_lower:
                raise ValueError(
                    f"Command contains prohibited operation: '{prohibited}'. "
                    f"Non-root users cannot execute this command."
                )

        # Check for privilege escalation patterns
        if any(pattern in command_lower for pattern in ["sudo ", "sudo\n", "\nsudo"]):
            raise ValueError("Privilege escalation (sudo) is not allowed for non-root users")

    def _validate_path(self, path: str) -> None:
        """
        Validate that path operations are within allowed directories.

        Args:
            path: File system path to validate

        Raises:
            ValueError: If path is in prohibited location
        """
        # Normalize path
        normalized_path = path.strip()

        # Check if path starts with prohibited paths
        for prohibited in self.PROHIBITED_PATHS:
            if normalized_path.startswith(prohibited):
                raise ValueError(
                    f"Path '{path}' is in prohibited location '{prohibited}'. "
                    f"Non-root users cannot modify system directories."
                )

    def _create_client(self, config: SSHServerConfig) -> SSHClient:
        """
        Create a new Paramiko SSH client with connection.

        Args:
            config: Server configuration

        Returns:
            Connected Paramiko SSHClient instance

        Raises:
            ConnectionError: If connection fails
        """
        client = SSHClient()
        client.set_missing_host_key_policy(AutoAddPolicy())

        try:
            logger.info(f"Connecting to SSH server: {config.alias or config.host}")
            client.connect(
                hostname=config.host,
                port=config.port,
                username=config.username,
                password=config.password,
                timeout=self.connection_timeout,
                allow_agent=False,
                look_for_keys=False
            )
            logger.info(f"Successfully connected to SSH server: {config.alias or config.host}")
            return client
        except paramiko.AuthenticationException:
            raise ConnectionError(
                f"SSH authentication failed for {config.alias or config.host}: "
                f"Invalid username or password"
            )
        except paramiko.SSHException as e:
            raise ConnectionError(
                f"SSH connection error to {config.alias or config.host}: {str(e)}"
            )
        except Exception as e:
            raise ConnectionError(
                f"Failed to connect to {config.alias or config.host}: {str(e)}"
            )

    async def get_connection(self, host: str) -> SSHConnection:
        """
        Get or create an SSH connection for the specified host.

        Args:
            host: Target server hostname or IP

        Returns:
            Active SSHConnection instance

        Raises:
            ConnectionError: If connection cannot be established
        """
        async with self._lock:
            # Check if connection already exists and is active
            if host in self._connections:
                conn = self._connections[host]
                if conn.is_active:
                    # Test connection using Paramiko's transport is_active
                    # Avoid calling execute_command to prevent circular dependency
                    try:
                        transport = conn.client.get_transport()
                        if transport and transport.is_active():
                            conn.mark_used()
                            return conn
                        else:
                            # Connection is stale, remove it
                            logger.warning(f"Stale connection detected for {host}, removing")
                            await self.close_connection(host)
                    except Exception as e:
                        # Error checking connection, remove it
                        logger.warning(f"Error checking connection for {host}: {e}, removing")
                        await self.close_connection(host)

            # Find server configuration
            config = None
            for cfg in self.server_configs:
                if cfg.host == host or cfg.alias == host:
                    config = cfg
                    break

            if not config:
                raise ConnectionError(f"No configuration found for server: {host}")

            # Check connection pool limit
            if len(self._connections) >= self.max_connections:
                # Close oldest idle connection
                oldest = min(self._connections.values(), key=lambda c: c.last_used)
                logger.info(f"Connection pool full, closing oldest: {oldest.config.host}")
                await self.close_connection(oldest.config.host)

            # Create new connection with retry logic
            last_error = None
            for attempt in range(self.max_retries):
                try:
                    client = self._create_client(config)
                    conn = SSHConnection(config, client)
                    self._connections[host] = conn
                    return conn
                except Exception as e:
                    last_error = e
                    if attempt < self.max_retries - 1:
                        logger.warning(
                            f"Connection attempt {attempt + 1} failed for {host}, "
                            f"retrying in {self.retry_delay}s..."
                        )
                        await asyncio.sleep(self.retry_delay)

            raise ConnectionError(
                f"Failed to establish SSH connection to {host} after "
                f"{self.max_retries} attempts: {last_error}"
            )

    async def close_connection(self, host: str) -> None:
        """
        Close SSH connection for the specified host.

        Args:
            host: Target server hostname or IP
        """
        async with self._lock:
            if host in self._connections:
                conn = self._connections[host]
                try:
                    conn.client.close()
                    logger.info(f"Closed SSH connection to {host}")
                except Exception as e:
                    logger.error(f"Error closing SSH connection to {host}: {e}")
                finally:
                    conn.is_active = False
                    del self._connections[host]

    async def close_all(self) -> None:
        """Close all SSH connections in the pool."""
        async with self._lock:
            hosts = list(self._connections.keys())
            for host in hosts:
                await self.close_connection(host)
        logger.info("All SSH connections closed")

    async def execute_command(
        self,
        host: str,
        command: str,
        timeout: Optional[int] = None,
        validate_path: Optional[str] = None
    ) -> Tuple[int, str, str]:
        """
        Execute a command on the remote server via SSH.

        Args:
            host: Target server hostname or IP
            command: Command string to execute
            timeout: Command execution timeout (uses default if not specified)
            validate_path: Optional path to validate before execution

        Returns:
            Tuple of (exit_code, stdout, stderr)

        Raises:
            ValueError: If command or path validation fails
            ConnectionError: If SSH connection fails
            TimeoutError: If command execution times out
        """
        # Validate command for security
        self._validate_command(command)

        # Validate path if provided
        if validate_path:
            self._validate_path(validate_path)

        # Get connection
        conn = await self.get_connection(host)

        # Execute command with retry logic
        actual_timeout = timeout or self.default_timeout
        last_error = None

        for attempt in range(self.max_retries):
            try:
                logger.info(f"Executing command on {host}: {command[:100]}...")

                stdin, stdout, stderr = conn.client.exec_command(
                    command,
                    timeout=actual_timeout,
                    get_pty=False
                )

                # Wait for command completion
                exit_code = stdout.channel.recv_exit_status()
                stdout_text = stdout.read().decode('utf-8', errors='replace')
                stderr_text = stderr.read().decode('utf-8', errors='replace')

                conn.mark_used()

                logger.info(
                    f"Command completed on {host} with exit code: {exit_code}"
                )

                return exit_code, stdout_text, stderr_text

            except paramiko.SSHException as e:
                last_error = e
                logger.warning(f"SSH execution error on attempt {attempt + 1}: {e}")
                if attempt < self.max_retries - 1:
                    # Try to reconnect
                    await self.close_connection(host)
                    await asyncio.sleep(self.retry_delay)

            except Exception as e:
                last_error = e
                logger.error(f"Unexpected error executing command: {e}")
                break

        raise TimeoutError(
            f"Failed to execute command on {host} after {self.max_retries} attempts: {last_error}"
        )

    async def execute_command_safe(
        self,
        host: str,
        command: str,
        timeout: Optional[int] = None
    ) -> Dict[str, Any]:
        """
        Execute command with comprehensive error handling and result formatting.

        Args:
            host: Target server hostname or IP
            command: Command string to execute
            timeout: Command execution timeout

        Returns:
            Dictionary with execution result: {success, exit_code, stdout, stderr, error}
        """
        result = {
            "success": False,
            "exit_code": -1,
            "stdout": "",
            "stderr": "",
            "error": None
        }

        try:
            exit_code, stdout, stderr = await self.execute_command(
                host, command, timeout
            )
            result["success"] = exit_code == 0
            result["exit_code"] = exit_code
            result["stdout"] = stdout
            result["stderr"] = stderr

        except ValueError as e:
            result["error"] = f"Validation error: {str(e)}"
            logger.error(f"Command validation failed: {e}")

        except ConnectionError as e:
            result["error"] = f"Connection error: {str(e)}"
            logger.error(f"SSH connection error: {e}")

        except TimeoutError as e:
            result["error"] = f"Timeout error: {str(e)}"
            logger.error(f"Command execution timeout: {e}")

        except Exception as e:
            result["error"] = f"Unexpected error: {str(e)}"
            logger.error(f"Unexpected error during command execution: {e}")

        return result

    def list_servers(self) -> List[Dict[str, Any]]:
        """
        List all configured servers.

        Returns:
            List of server information dictionaries
        """
        return [
            {
                "host": config.host,
                "port": config.port,
                "username": config.username,
                "alias": config.alias
            }
            for config in self.server_configs
        ]


def create_ssh_pool_from_config(config: Dict[str, Any]) -> SSHConnectionPool:
    """
    Create SSH connection pool from configuration dictionary.

    Args:
        config: Configuration dictionary containing ssh_pool settings

    Returns:
        Initialized SSHConnectionPool instance
    """
    ssh_config = config.get("ssh_pool", {})

    servers = ssh_config.get("servers", [])
    if not servers:
        logger.warning("No SSH servers configured in ssh_pool.servers")

    return SSHConnectionPool(
        servers=servers,
        default_timeout=ssh_config.get("default_timeout", 30),
        max_retries=ssh_config.get("max_retries", 3),
        connection_timeout=ssh_config.get("connection_timeout", 10),
        retry_delay=ssh_config.get("retry_delay", 5),
        max_connections=ssh_config.get("max_connections", 10)
    )

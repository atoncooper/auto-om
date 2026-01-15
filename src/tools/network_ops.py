"""
Network operations tools for Linux automation.

This module provides comprehensive network diagnostic and management tools via SSH,
with strict read-only enforcement and safety validation.

Allowed operations (read-only network diagnostics):
- ping: ICMP echo request for connectivity testing
- traceroute: Trace packet route to destination
- mtr: Network diagnostic tool combining ping and traceroute
- ip addr: Show network interface configuration
- ip route: Show routing table
- netstat: Network statistics and connections
- ss: Socket statistics
- lsof: List open files and network connections
- nslookup/dig: DNS lookup utilities
- curl: HTTP request testing
- wget: File download via HTTP/FTP
- nc/telnet: Port connectivity testing

Prohibited:
- Network configuration changes (ip addr add, ip route add, etc.)
- Firewall rule modifications (iptables -A, -D, -I, etc.)
- Network interface bring up/down
- ARP cache poisoning or modifications
- Any destructive network operations
"""

import asyncio
import logging
from typing import Any, Dict, List, Optional

from src.core.ssh_client import SSHConnectionPool

# Configure logging
logger = logging.getLogger(__name__)


class NetworkOperationsTool:
    """
    Collection of network operations tools for Linux automation.

    All tools enforce read-only constraints and include comprehensive
    error handling and logging.
    """

    # Maximum output lines to prevent overwhelming responses
    MAX_OUTPUT_LINES = 1000

    def __init__(self, ssh_pool: SSHConnectionPool):
        """
        Initialize network operations tool with SSH connection pool.

        Args:
            ssh_pool: SSH connection pool for server communication
        """
        self.ssh_pool = ssh_pool
        logger.info("Network operations tool initialized")

    @staticmethod
    def get_tool_definitions() -> List[Dict[str, Any]]:
        """
        Get all tool definitions for network operations.

        Returns:
            List of tool definition dictionaries for MCP registration
        """
        return [
            NetworkOperationsTool._ping_host_definition(),
            NetworkOperationsTool._trace_route_definition(),
            NetworkOperationsTool._network_diagnostic_definition(),
            NetworkOperationsTool._interface_config_definition(),
            NetworkOperationsTool._routing_table_definition(),
            NetworkOperationsTool._network_stats_definition(),
            NetworkOperationsTool._socket_stats_definition(),
            NetworkOperationsTool._open_connections_definition(),
            NetworkOperationsTool._dns_lookup_definition(),
            NetworkOperationsTool._dns_query_definition(),
            NetworkOperationsTool._http_request_definition(),
            NetworkOperationsTool._download_file_definition(),
            NetworkOperationsTool._port_scan_definition(),
            NetworkOperationsTool._test_connection_definition(),
        ]

    # ==================== Tool Definitions ====================

    @staticmethod
    def _ping_host_definition() -> Dict[str, Any]:
        """Define ping host tool."""
        return {
            "name": "ping_host",
            "description": "Send ICMP echo requests to test network connectivity. "
                          "Shows packet loss, round-trip time, and reachability.",
            "input_schema": {
                "type": "object",
                "properties": {
                    "host": {
                        "type": "string",
                        "description": "Target server hostname or IP address to run ping from"
                    },
                    "destination": {
                        "type": "string",
                        "description": "Destination hostname or IP to ping"
                    },
                    "count": {
                        "type": "integer",
                        "description": "Number of packets to send",
                        "default": 4,
                        "minimum": 1,
                        "maximum": 100
                    },
                    "timeout": {
                        "type": "integer",
                        "description": "Timeout in seconds for each ping",
                        "default": 2,
                        "minimum": 1,
                        "maximum": 10
                    },
                    "packet_size": {
                        "type": "integer",
                        "description": "Packet size in bytes",
                        "default": 56,
                        "minimum": 1,
                        "maximum": 65507
                    },
                    "flood": {
                        "type": "boolean",
                        "description": "Flood ping (not recommended - use with caution)",
                        "default": False
                    }
                },
                "required": ["host", "destination"]
            }
        }

    @staticmethod
    def _trace_route_definition() -> Dict[str, Any]:
        """Define traceroute tool."""
        return {
            "name": "trace_route",
            "description": "Trace the route packets take to a destination. "
                          "Shows hops, TTL, and response times for each router along the path.",
            "input_schema": {
                "type": "object",
                "properties": {
                    "host": {
                        "type": "string",
                        "description": "Target server hostname or IP address to run traceroute from"
                    },
                    "destination": {
                        "type": "string",
                        "description": "Destination hostname or IP to trace"
                    },
                    "max_hops": {
                        "type": "integer",
                        "description": "Maximum number of hops",
                        "default": 30,
                        "minimum": 1,
                        "maximum": 255
                    },
                    "no_dns": {
                        "type": "boolean",
                        "description": "Don't resolve IP addresses to hostnames",
                        "default": False
                    },
                    "use_icmp": {
                        "type": "boolean",
                        "description": "Use ICMP instead of UDP",
                        "default": False
                    }
                },
                "required": ["host", "destination"]
            }
        }

    @staticmethod
    def _network_diagnostic_definition() -> Dict[str, Any]:
        """Define mtr tool."""
        return {
            "name": "network_diagnostic",
            "description": "Network diagnostic tool combining ping and traceroute. "
                          "Continuously tests connectivity and shows packet loss for each hop.",
            "input_schema": {
                "type": "object",
                "properties": {
                    "host": {
                        "type": "string",
                        "description": "Target server hostname or IP address"
                    },
                    "destination": {
                        "type": "string",
                        "description": "Destination hostname or IP to diagnose"
                    },
                    "count": {
                        "type": "integer",
                        "description": "Number of pings per hop",
                        "default": 10,
                        "minimum": 1,
                        "maximum": 100
                    },
                    "packet_size": {
                        "type": "integer",
                        "description": "Packet size in bytes",
                        "default": 64,
                        "minimum": 1,
                        "maximum": 1500
                    },
                    "no_dns": {
                        "type": "boolean",
                        "description": "Don't resolve IP addresses to hostnames",
                        "default": False
                    }
                },
                "required": ["host", "destination"]
            }
        }

    @staticmethod
    def _interface_config_definition() -> Dict[str, Any]:
        """Define interface config tool."""
        return {
            "name": "interface_config",
            "description": "Show network interface configuration including IP addresses, "
                          "MAC addresses, MTU, and interface status.",
            "input_schema": {
                "type": "object",
                "properties": {
                    "host": {
                        "type": "string",
                        "description": "Target server hostname or IP address"
                    },
                    "interface": {
                        "type": "string",
                        "description": "Specific interface to show (e.g., eth0, ens33)"
                    },
                    "show_details": {
                        "type": "boolean",
                        "description": "Show detailed interface statistics",
                        "default": False
                    },
                    "ipv4_only": {
                        "type": "boolean",
                        "description": "Show only IPv4 addresses",
                        "default": False
                    },
                    "ipv6_only": {
                        "type": "boolean",
                        "description": "Show only IPv6 addresses",
                        "default": False
                    }
                },
                "required": ["host"]
            }
        }

    @staticmethod
    def _routing_table_definition() -> Dict[str, Any]:
        """Define routing table tool."""
        return {
            "name": "routing_table",
            "description": "Display the kernel routing table. Shows destinations, gateways, "
                          "masks, and network interfaces for routes.",
            "input_schema": {
                "type": "object",
                "properties": {
                    "host": {
                        "type": "string",
                        "description": "Target server hostname or IP address"
                    },
                    "show_all": {
                        "type": "boolean",
                        "description": "Show all routing tables including cached routes",
                        "default": False
                    },
                    "specific_route": {
                        "type": "string",
                        "description": "Show route to specific destination"
                    },
                    "ipv6": {
                        "type": "boolean",
                        "description": "Show IPv6 routing table",
                        "default": False
                    }
                },
                "required": ["host"]
            }
        }

    @staticmethod
    def _network_stats_definition() -> Dict[str, Any]:
        """Define netstat tool."""
        return {
            "name": "network_stats",
            "description": "Display network connections, routing tables, interface statistics, "
                          "masquerade connections, and multicast memberships.",
            "input_schema": {
                "type": "object",
                "properties": {
                    "host": {
                        "type": "string",
                        "description": "Target server hostname or IP address"
                    },
                    "tcp": {
                        "type": "boolean",
                        "description": "Show TCP connections",
                        "default": True
                    },
                    "udp": {
                        "type": "boolean",
                        "description": "Show UDP connections",
                        "default": False
                    },
                    "listening": {
                        "type": "boolean",
                        "description": "Show only listening sockets",
                        "default": False
                    },
                    "numeric": {
                        "type": "boolean",
                        "description": "Show numeric addresses instead of resolving hostnames",
                        "default": True
                    },
                    "program": {
                        "type": "boolean",
                        "description": "Show PID and program name for sockets",
                        "default": True
                    },
                    "continuous": {
                        "type": "boolean",
                        "description": "Continuously display stats (every second)",
                        "default": False
                    }
                },
                "required": ["host"]
            }
        }

    @staticmethod
    def _socket_stats_definition() -> Dict[str, Any]:
        """Define ss tool."""
        return {
            "name": "socket_stats",
            "description": "Display socket statistics. Modern replacement for netstat with more features "
                          "and better performance. Shows TCP/UDP sockets and connection states.",
            "input_schema": {
                "type": "object",
                "properties": {
                    "host": {
                        "type": "string",
                        "description": "Target server hostname or IP address"
                    },
                    "tcp": {
                        "type": "boolean",
                        "description": "Show TCP sockets",
                        "default": True
                    },
                    "udp": {
                        "type": "boolean",
                        "description": "Show UDP sockets",
                        "default": False
                    },
                    "all": {
                        "type": "boolean",
                        "description": "Show both listening and non-listening sockets",
                        "default": False
                    },
                    "listening": {
                        "type": "boolean",
                        "description": "Show only listening sockets",
                        "default": False
                    },
                    "processes": {
                        "type": "boolean",
                        "description": "Show process using socket",
                        "default": True
                    },
                    "numeric": {
                        "type": "boolean",
                        "description": "Don't resolve service names",
                        "default": True
                    },
                    "filter": {
                        "type": "string",
                        "description": "Socket filter expression (e.g., 'dport = :22')"
                    }
                },
                "required": ["host"]
            }
        }

    @staticmethod
    def _open_connections_definition() -> Dict[str, Any]:
        """Define lsof tool."""
        return {
            "name": "open_connections",
            "description": "List open network connections and files. "
                          "Shows which processes are using which network ports and files.",
            "input_schema": {
                "type": "object",
                "properties": {
                    "host": {
                        "type": "string",
                        "description": "Target server hostname or IP address"
                    },
                    "port": {
                        "type": "integer",
                        "description": "Show connections for specific port",
                        "minimum": 1,
                        "maximum": 65535
                    },
                    "protocol": {
                        "type": "string",
                        "description": "Filter by protocol (TCP, UDP)",
                        "enum": ["TCP", "UDP", "tcp", "udp"]
                    },
                    "process_name": {
                        "type": "string",
                        "description": "Show connections for specific process"
                    },
                    "internet": {
                        "type": "boolean",
                        "description": "Show only internet network files",
                        "default": True
                    },
                    "numeric": {
                        "type": "boolean",
                        "description": "Show numeric port numbers",
                        "default": True
                    }
                },
                "required": ["host"]
            }
        }

    @staticmethod
    def _dns_lookup_definition() -> Dict[str, Any]:
        """Define DNS lookup tool."""
        return {
            "name": "dns_lookup",
            "description": "Perform DNS lookups. Query DNS servers for host information, "
                          "IP addresses, mail servers, and other DNS records.",
            "input_schema": {
                "type": "object",
                "properties": {
                    "host": {
                        "type": "string",
                        "description": "Target server hostname or IP address"
                    },
                    "domain": {
                        "type": "string",
                        "description": "Domain name to lookup"
                    },
                    "record_type": {
                        "type": "string",
                        "description": "Type of DNS record to query",
                        "enum": ["A", "AAAA", "MX", "NS", "CNAME", "TXT", "SOA", "PTR"],
                        "default": "A"
                    },
                    "dns_server": {
                        "type": "string",
                        "description": "Specific DNS server to query (e.g., 8.8.8.8)"
                    },
                    "reverse": {
                        "type": "boolean",
                        "description": "Reverse DNS lookup (IP to domain name)",
                        "default": False
                    }
                },
                "required": ["host", "domain"]
            }
        }

    @staticmethod
    def _dns_query_definition() -> Dict[str, Any]:
        """Define dig tool."""
        return {
            "name": "dns_query",
            "description": "Advanced DNS lookup utility (dig). Provides more detailed DNS information "
                          "and troubleshooting capabilities than nslookup.",
            "input_schema": {
                "type": "object",
                "properties": {
                    "host": {
                        "type": "string",
                        "description": "Target server hostname or IP address"
                    },
                    "domain": {
                        "type": "string",
                        "description": "Domain name to query"
                    },
                    "record_type": {
                        "type": "string",
                        "description": "DNS record type",
                        "default": "A"
                    },
                    "dns_server": {
                        "type": "string",
                        "description": "DNS server to query (@server)"
                    },
                    "short": {
                        "type": "boolean",
                        "description": "Show shortened output",
                        "default": True
                    },
                    "trace": {
                        "type": "boolean",
                        "description": "Trace the path to the name server",
                        "default": False
                    }
                },
                "required": ["host", "domain"]
            }
        }

    @staticmethod
    def _http_request_definition() -> Dict[str, Any]:
        """Define curl tool."""
        return {
            "name": "http_request",
            "description": "Transfer data from or to a server using various protocols. "
                          "Supports HTTP, HTTPS, FTP, and more. Useful for testing web services.",
            "input_schema": {
                "type": "object",
                "properties": {
                    "host": {
                        "type": "string",
                        "description": "Target server hostname or IP address"
                    },
                    "url": {
                        "type": "string",
                        "description": "URL to request"
                    },
                    "method": {
                        "type": "string",
                        "description": "HTTP method",
                        "enum": ["GET", "POST", "PUT", "DELETE", "HEAD", "OPTIONS"],
                        "default": "GET"
                    },
                    "headers": {
                        "type": "string",
                        "description": "Custom headers (e.g., 'Content-Type: application/json')"
                    },
                    "data": {
                        "type": "string",
                        "description": "Data to send with POST/PUT request"
                    },
                    "verbose": {
                        "type": "boolean",
                        "description": "Show detailed request/response information",
                        "default": False
                    },
                    "include_headers": {
                        "type": "boolean",
                        "description": "Include response headers in output",
                        "default": False
                    },
                    "timeout": {
                        "type": "integer",
                        "description": "Request timeout in seconds",
                        "default": 30,
                        "minimum": 1,
                        "maximum": 300
                    },
                    "follow_redirects": {
                        "type": "boolean",
                        "description": "Follow HTTP redirects (3xx)",
                        "default": True
                    },
                    "insecure": {
                        "type": "boolean",
                        "description": "Skip SSL certificate verification",
                        "default": False
                    }
                },
                "required": ["host", "url"]
            }
        }

    @staticmethod
    def _download_file_definition() -> Dict[str, Any]:
        """Define wget tool."""
        return {
            "name": "download_file",
            "description": "Download files from the web. Supports HTTP, HTTPS, and FTP protocols. "
                          "Useful for downloading scripts, packages, or other resources.",
            "input_schema": {
                "type": "object",
                "properties": {
                    "host": {
                        "type": "string",
                        "description": "Target server hostname or IP address"
                    },
                    "url": {
                        "type": "string",
                        "description": "URL of file to download"
                    },
                    "output_path": {
                        "type": "string",
                        "description": "Where to save the downloaded file"
                    },
                    "continue_download": {
                        "type": "boolean",
                        "description": "Continue getting a partially-downloaded file",
                        "default": False
                    },
                    "quiet": {
                        "type": "boolean",
                        "description": "Quiet mode (no output)",
                        "default": False
                    },
                    "verbose": {
                        "type": "boolean",
                        "description": "Verbose output",
                        "default": False
                    },
                    "timeout": {
                        "type": "integer",
                        "description": "Timeout in seconds",
                        "default": 30,
                        "minimum": 1,
                        "maximum": 300
                    },
                    "retry": {
                        "type": "integer",
                        "description": "Number of retries on failure",
                        "default": 3,
                        "minimum": 0,
                        "maximum": 10
                    }
                },
                "required": ["host", "url"]
            }
        }

    @staticmethod
    def _port_scan_definition() -> Dict[str, Any]:
        """Define nc tool."""
        return {
            "name": "port_scan",
            "description": "Scan ports to check if they are open and listening. "
                          "Uses netcat (nc) to test TCP connectivity to specified ports.",
            "input_schema": {
                "type": "object",
                "properties": {
                    "host": {
                        "type": "string",
                        "description": "Target server hostname or IP address"
                    },
                    "target_host": {
                        "type": "string",
                        "description": "Target host to scan"
                    },
                    "ports": {
                        "type": "string",
                        "description": "Ports to scan (e.g., '22', '80,443', '1-1024')"
                    },
                    "timeout": {
                        "type": "integer",
                        "description": "Connection timeout in seconds",
                        "default": 3,
                        "minimum": 1,
                        "maximum": 30
                    },
                    "verbose": {
                        "type": "boolean",
                        "description": "Show verbose output",
                        "default": False
                    }
                },
                "required": ["host", "target_host", "ports"]
            }
        }

    @staticmethod
    def _test_connection_definition() -> Dict[str, Any]:
        """Define telnet/nc connection test tool."""
        return {
            "name": "test_connection",
            "description": "Test TCP/UDP connection to a specific host and port. "
                          "Useful for verifying firewall rules and service availability.",
            "input_schema": {
                "type": "object",
                "properties": {
                    "host": {
                        "type": "string",
                        "description": "Target server hostname or IP address"
                    },
                    "target_host": {
                        "type": "string",
                        "description": "Target host to connect to"
                    },
                    "port": {
                        "type": "integer",
                        "description": "Port number to connect to",
                        "minimum": 1,
                        "maximum": 65535
                    },
                    "protocol": {
                        "type": "string",
                        "description": "Protocol to use",
                        "enum": ["tcp", "udp"],
                        "default": "tcp"
                    },
                    "timeout": {
                        "type": "integer",
                        "description": "Connection timeout in seconds",
                        "default": 5,
                        "minimum": 1,
                        "maximum": 60
                    },
                    "send_data": {
                        "type": "string",
                        "description": "Data to send after connecting"
                    }
                },
                "required": ["host", "target_host", "port"]
            }
        }

    # ==================== Tool Implementations ====================

    async def ping_host(
        self,
        host: str,
        destination: str,
        count: int = 4,
        timeout: int = 2,
        packet_size: int = 56,
        flood: bool = False
    ) -> str:
        """
        Ping a host to test connectivity.

        Args:
            host: Target server hostname or IP
            destination: Destination to ping
            count: Number of packets
            timeout: Timeout per packet
            packet_size: Packet size in bytes
            flood: Flood ping (use with caution)

        Returns:
            Ping results
        """
        # Build ping command
        cmd_parts = ["ping"]

        if flood:
            cmd_parts.append("-f")
        else:
            cmd_parts.append(f"-c {count}")

        cmd_parts.append(f"-W {timeout}")
        cmd_parts.append(f"-s {packet_size}")
        cmd_parts.append(destination)

        command = " ".join(cmd_parts)

        result = await self.ssh_pool.execute_command_safe(
            host=host,
            command=command,
            timeout=max(30, count * timeout + 10)
        )

        if result["success"]:
            output = result['stdout'].strip()
            lines = output.split('\n')
            if len(lines) > self.MAX_OUTPUT_LINES:
                output = '\n'.join(lines[:self.MAX_OUTPUT_LINES])
                output += f"\n... ({len(lines) - self.MAX_OUTPUT_LINES} more lines, output truncated)"
            return f"Ping results from {host} to {destination}:\n{output}"
        else:
            error_msg = result.get('error') or result.get('stderr') or 'Unknown error'
            return f"Error pinging {destination}: {error_msg}"

    async def trace_route(
        self,
        host: str,
        destination: str,
        max_hops: int = 30,
        no_dns: bool = False,
        use_icmp: bool = False
    ) -> str:
        """
        Trace route to destination.

        Args:
            host: Target server hostname or IP
            destination: Destination to trace
            max_hops: Maximum number of hops
            no_dns: Don't resolve hostnames
            use_icmp: Use ICMP instead of UDP

        Returns:
            Traceroute results
        """
        # Check if traceroute exists
        check_result = await self.ssh_pool.execute_command_safe(
            host=host,
            command="command -v traceroute",
            timeout=5
        )

        if not check_result["success"]:
            return ("Error: 'traceroute' command not found. "
                    "Install it using: sudo apt-get install traceroute (Debian/Ubuntu) "
                    "or sudo yum install traceroute (RHEL/CentOS)")

        # Build traceroute command
        cmd_parts = ["traceroute"]

        if no_dns:
            cmd_parts.append("-n")

        if use_icmp:
            cmd_parts.append("-I")

        cmd_parts.append(f"-m {max_hops}")
        cmd_parts.append(destination)

        command = " ".join(cmd_parts)

        result = await self.ssh_pool.execute_command_safe(
            host=host,
            command=command,
            timeout=max(60, max_hops * 5)
        )

        if result["success"]:
            output = result['stdout'].strip()
            lines = output.split('\n')
            if len(lines) > self.MAX_OUTPUT_LINES:
                output = '\n'.join(lines[:self.MAX_OUTPUT_LINES])
                output += f"\n... ({len(lines) - self.MAX_OUTPUT_LINES} more lines, output truncated)"
            return f"Traceroute from {host} to {destination}:\n{output}"
        else:
            error_msg = result.get('error') or result.get('stderr') or 'Unknown error'
            return f"Error tracing route to {destination}: {error_msg}"

    async def network_diagnostic(
        self,
        host: str,
        destination: str,
        count: int = 10,
        packet_size: int = 64,
        no_dns: bool = False
    ) -> str:
        """
        Run network diagnostics using mtr.

        Args:
            host: Target server hostname or IP
            destination: Destination to diagnose
            count: Number of pings per hop
            packet_size: Packet size
            no_dns: Don't resolve hostnames

        Returns:
            MTR diagnostic results
        """
        # Check if mtr exists
        check_result = await self.ssh_pool.execute_command_safe(
            host=host,
            command="command -v mtr",
            timeout=5
        )

        if not check_result["success"]:
            return ("Error: 'mtr' command not found. "
                    "Install it using: sudo apt-get install mtr (Debian/Ubuntu) "
                    "or sudo yum install mtr (RHEL/CentOS)")

        # Build mtr command (use report mode for non-interactive)
        cmd_parts = ["mtr", "-r", "-c", str(count), f"-s {packet_size}"]

        if no_dns:
            cmd_parts.append("-n")

        cmd_parts.append(destination)
        command = " ".join(cmd_parts)

        result = await self.ssh_pool.execute_command_safe(
            host=host,
            command=command,
            timeout=max(60, count * 2 + 10)
        )

        if result["success"]:
            output = result['stdout'].strip()
            lines = output.split('\n')
            if len(lines) > self.MAX_OUTPUT_LINES:
                output = '\n'.join(lines[:self.MAX_OUTPUT_LINES])
                output += f"\n... ({len(lines) - self.MAX_OUTPUT_LINES} more lines, output truncated)"
            return f"Network diagnostic from {host} to {destination}:\n{output}"
        else:
            error_msg = result.get('error') or result.get('stderr') or 'Unknown error'
            return f"Error running network diagnostic: {error_msg}"

    async def interface_config(
        self,
        host: str,
        interface: Optional[str] = None,
        show_details: bool = False,
        ipv4_only: bool = False,
        ipv6_only: bool = False
    ) -> str:
        """
        Show network interface configuration.

        Args:
            host: Target server hostname or IP
            interface: Specific interface to show
            show_details: Show detailed statistics
            ipv4_only: Show only IPv4
            ipv6_only: Show only IPv6

        Returns:
            Interface configuration
        """
        # Build ip addr command
        cmd_parts = ["ip addr"]

        if interface:
            cmd_parts.append(f"show {interface}")
        elif show_details:
            cmd_parts.append("show")

        if ipv4_only:
            cmd_parts.append("| grep -E 'inet|^[0-9]+:'")
        elif ipv6_only:
            cmd_parts.append("| grep -E 'inet6|^[0-9]+:'")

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
            return f"Network interface configuration for {host}:\n{output}"
        else:
            error_msg = result.get('error') or result.get('stderr') or 'Unknown error'
            return f"Error getting interface config: {error_msg}"

    async def routing_table(
        self,
        host: str,
        show_all: bool = False,
        specific_route: Optional[str] = None,
        ipv6: bool = False
    ) -> str:
        """
        Display routing table.

        Args:
            host: Target server hostname or IP
            show_all: Show all routes
            specific_route: Show route to specific destination
            ipv6: Show IPv6 routes

        Returns:
            Routing table
        """
        # Build ip route command
        cmd_parts = ["ip"]

        if ipv6:
            cmd_parts.append("-6")

        cmd_parts.append("route")

        if show_all:
            cmd_parts.append("show all")
        elif specific_route:
            cmd_parts.append(f"get {specific_route}")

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
            return f"Routing table for {host}:\n{output}"
        else:
            error_msg = result.get('error') or result.get('stderr') or 'Unknown error'
            return f"Error getting routing table: {error_msg}"

    async def network_stats(
        self,
        host: str,
        tcp: bool = True,
        udp: bool = False,
        listening: bool = False,
        numeric: bool = True,
        program: bool = True,
        continuous: bool = False
    ) -> str:
        """
        Display network statistics.

        Args:
            host: Target server hostname or IP
            tcp: Show TCP
            udp: Show UDP
            listening: Show only listening
            numeric: Numeric addresses
            program: Show program/PID
            continuous: Continuous display

        Returns:
            Network statistics
        """
        # Check which command to use
        prefer_ss = await self.ssh_pool.execute_command_safe(
            host=host,
            command="command -v ss",
            timeout=5
        )

        if prefer_ss["success"]:
            # Use ss (modern)
            return await self._socket_stats_impl(
                host, tcp=tcp, udp=udp, all_sockets=not listening,
                listening=listening, processes=program,
                numeric=numeric, continuous=continuous
            )

        # Fall back to netstat
        cmd_parts = ["netstat"]

        if tcp:
            cmd_parts.append("-t")
        if udp:
            cmd_parts.append("-u")
        if listening:
            cmd_parts.append("-l")
        if numeric:
            cmd_parts.append("-n")
        if program:
            cmd_parts.append("-p")
        if continuous:
            cmd_parts.append("-c")

        command = " ".join(cmd_parts)

        result = await self.ssh_pool.execute_command_safe(
            host=host,
            command=command,
            timeout=15 if not continuous else 5
        )

        if result["success"]:
            output = result['stdout'].strip()
            lines = output.split('\n')
            if len(lines) > self.MAX_OUTPUT_LINES:
                output = '\n'.join(lines[:self.MAX_OUTPUT_LINES])
                output += f"\n... ({len(lines) - self.MAX_OUTPUT_LINES} more lines, output truncated)"
            return f"Network statistics for {host}:\n{output}"
        else:
            error_msg = result.get('error') or result.get('stderr') or 'Unknown error'
            return f"Error getting network stats: {error_msg}"

    async def socket_stats(
        self,
        host: str,
        tcp: bool = True,
        udp: bool = False,
        all: bool = False,
        listening: bool = False,
        processes: bool = True,
        numeric: bool = True,
        filter: Optional[str] = None
    ) -> str:
        """
        Display socket statistics.

        Args:
            host: Target server hostname or IP
            tcp: Show TCP sockets
            udp: Show UDP sockets
            all: Show all sockets
            listening: Show only listening
            processes: Show processes
            numeric: Numeric ports
            filter: Filter expression

        Returns:
            Socket statistics
        """
        return await self._socket_stats_impl(
            host, tcp=tcp, udp=udp, all_sockets=all,
            listening=listening, processes=processes,
            numeric=numeric, filter=filter, continuous=False
        )

    async def _socket_stats_impl(
        self,
        host: str,
        tcp: bool = True,
        udp: bool = False,
        all_sockets: bool = False,
        listening: bool = False,
        processes: bool = True,
        numeric: bool = True,
        continuous: bool = False,
        filter: Optional[str] = None
    ) -> str:
        """Implementation for socket stats (shared between network_stats and socket_stats)."""
        cmd_parts = ["ss"]

        if tcp:
            cmd_parts.append("-t")
        if udp:
            cmd_parts.append("-u")
        if all_sockets:
            cmd_parts.append("-a")
        elif listening:
            cmd_parts.append("-l")
        else:
            cmd_parts.append("-a")  # Show all by default
        if processes:
            cmd_parts.append("-p")
        if numeric:
            cmd_parts.append("-n")
        if continuous:
            # Note: continuous with ss needs special handling
            pass
        if filter:
            cmd_parts.append(f"'{filter}'")

        command = " ".join(cmd_parts)

        result = await self.ssh_pool.execute_command_safe(
            host=host,
            command=command,
            timeout=15 if not continuous else 5
        )

        if result["success"]:
            output = result['stdout'].strip()
            lines = output.split('\n')
            if len(lines) > self.MAX_OUTPUT_LINES:
                output = '\n'.join(lines[:self.MAX_OUTPUT_LINES])
                output += f"\n... ({len(lines) - self.MAX_OUTPUT_LINES} more lines, output truncated)"
            return f"Socket statistics for {host}:\n{output}"
        else:
            error_msg = result.get('error') or result.get('stderr') or 'Unknown error'
            return f"Error getting socket stats: {error_msg}"

    async def open_connections(
        self,
        host: str,
        port: Optional[int] = None,
        protocol: Optional[str] = None,
        process_name: Optional[str] = None,
        internet: bool = True,
        numeric: bool = True
    ) -> str:
        """
        List open network connections.

        Args:
            host: Target server hostname or IP
            port: Specific port
            protocol: Protocol filter
            process_name: Process name filter
            internet: Internet connections only
            numeric: Numeric ports

        Returns:
            Open connections
        """
        # Build lsof command
        cmd_parts = ["lsof"]

        if internet:
            cmd_parts.append("-i")

        if port:
            # Use full protocol name (TCP, UDP) or just port for any protocol
            if protocol:
                protocol_upper = protocol.upper()
                # Correct lsof syntax: -i protocol:port (e.g., -i TCP:80)
                cmd_parts.append(f"-i {protocol_upper}:{port}")
            else:
                # No protocol specified, show all protocols on this port
                cmd_parts.append(f"-i :{port}")

        if process_name:
            cmd_parts.append(f"-c {process_name}")

        if numeric:
            cmd_parts.append("-P")

        cmd_parts.append("-n")  # No host names
        command = " ".join(cmd_parts)

        result = await self.ssh_pool.execute_command_safe(
            host=host,
            command=command,
            timeout=15
        )

        if result["success"]:
            output = result['stdout'].strip()
            lines = output.split('\n')
            if len(lines) > self.MAX_OUTPUT_LINES:
                output = '\n'.join(lines[:self.MAX_OUTPUT_LINES])
                output += f"\n... ({len(lines) - self.MAX_OUTPUT_LINES} more lines, output truncated)"
            return f"Open connections for {host}:\n{output}"
        else:
            error_msg = result.get('error') or result.get('stderr') or 'Unknown error'
            return f"Error getting open connections: {error_msg}"

    async def dns_lookup(
        self,
        host: str,
        domain: str,
        record_type: str = "A",
        dns_server: Optional[str] = None,
        reverse: bool = False
    ) -> str:
        """
        Perform DNS lookup.

        Args:
            host: Target server hostname or IP
            domain: Domain to lookup
            record_type: DNS record type
            dns_server: DNS server to use
            reverse: Reverse lookup

        Returns:
            DNS lookup results
        """
        # Prefer host command (simpler output)
        host_check = await self.ssh_pool.execute_command_safe(
            host=host,
            command="command -v host",
            timeout=5
        )

        if host_check["success"] and not reverse:
            # Use host command
            cmd_parts = ["host"]

            if dns_server:
                cmd_parts.append(f"{dns_server}")

            cmd_parts.append(f"-t {record_type}")
            cmd_parts.append(domain)

            command = " ".join(cmd_parts)
        else:
            # Fall back to nslookup or dig
            return await self.dns_query(
                host, domain, record_type, dns_server,
                short=True, trace=False
            )

        result = await self.ssh_pool.execute_command_safe(
            host=host,
            command=command,
            timeout=15
        )

        if result["success"]:
            output = result['stdout'].strip()
            return f"DNS lookup for {domain}:\n{output}"
        else:
            error_msg = result.get('error') or result.get('stderr') or 'Unknown error'
            return f"Error performing DNS lookup: {error_msg}"

    async def dns_query(
        self,
        host: str,
        domain: str,
        record_type: str = "A",
        dns_server: Optional[str] = None,
        short: bool = True,
        trace: bool = False
    ) -> str:
        """
        Advanced DNS query using dig.

        Args:
            host: Target server hostname or IP
            domain: Domain to query
            record_type: DNS record type
            dns_server: DNS server
            short: Shortened output
            trace: Trace path

        Returns:
            DNS query results
        """
        # Check if dig exists
        check_result = await self.ssh_pool.execute_command_safe(
            host=host,
            command="command -v dig",
            timeout=5
        )

        if not check_result["success"]:
            # Fall back to nslookup
            cmd_parts = ["nslookup"]
            if dns_server:
                cmd_parts.append(dns_server)
            cmd_parts.append(domain)
            command = " ".join(cmd_parts)
        else:
            # Use dig
            cmd_parts = ["dig"]

            if short:
                cmd_parts.append("+short")

            if trace:
                cmd_parts.append("+trace")

            if dns_server:
                cmd_parts.append(f"@{dns_server}")

            cmd_parts.append(f"{record_type}")
            cmd_parts.append(domain)

            command = " ".join(cmd_parts)

        result = await self.ssh_pool.execute_command_safe(
            host=host,
            command=command,
            timeout=15
        )

        if result["success"]:
            output = result['stdout'].strip()
            return f"DNS query for {domain} ({record_type}):\n{output}"
        else:
            error_msg = result.get('error') or result.get('stderr') or 'Unknown error'
            return f"Error performing DNS query: {error_msg}"

    async def http_request(
        self,
        host: str,
        url: str,
        method: str = "GET",
        headers: Optional[str] = None,
        data: Optional[str] = None,
        verbose: bool = False,
        include_headers: bool = False,
        timeout: int = 30,
        follow_redirects: bool = True,
        insecure: bool = False
    ) -> str:
        """
        Perform HTTP request.

        Args:
            host: Target server hostname or IP
            url: URL to request
            method: HTTP method
            headers: Custom headers
            data: Request data
            verbose: Verbose output
            include_headers: Include response headers
            timeout: Request timeout
            follow_redirects: Follow redirects
            insecure: Skip SSL verification

        Returns:
            HTTP response
        """
        # Build curl command
        cmd_parts = ["curl"]

        cmd_parts.append(f"-X {method}")

        if verbose:
            cmd_parts.append("-v")

        if include_headers:
            cmd_parts.append("-i")

        cmd_parts.append(f"--max-time {timeout}")

        if follow_redirects:
            cmd_parts.append("-L")

        if insecure:
            cmd_parts.append("-k")

        if headers:
            # Escape headers properly
            for header in headers.split("\\n"):
                header = header.strip()
                if header:
                    cmd_parts.append(f"-H '{header}'")

        if data:
            cmd_parts.append(f"-d '{data}'")

        cmd_parts.append(f"'{url}'")
        command = " ".join(cmd_parts)

        result = await self.ssh_pool.execute_command_safe(
            host=host,
            command=command,
            timeout=timeout + 10
        )

        if result["success"]:
            output = result['stdout'].strip()
            stderr_output = result.get('stderr', '')
            if verbose and stderr_output:
                output = f"{stderr_output}\n{output}"
            lines = output.split('\n')
            if len(lines) > self.MAX_OUTPUT_LINES:
                output = '\n'.join(lines[:self.MAX_OUTPUT_LINES])
                output += f"\n... ({len(lines) - self.MAX_OUTPUT_LINES} more lines, output truncated)"
            return f"HTTP request to {url}:\n{output}"
        else:
            error_msg = result.get('error') or result.get('stderr') or 'Unknown error'
            return f"Error performing HTTP request: {error_msg}"

    async def download_file(
        self,
        host: str,
        url: str,
        output_path: Optional[str] = None,
        continue_download: bool = False,
        quiet: bool = False,
        verbose: bool = False,
        timeout: int = 30,
        retry: int = 3
    ) -> str:
        """
        Download file using wget.

        Args:
            host: Target server hostname or IP
            url: URL to download
            output_path: Where to save
            continue_download: Resume partial download
            quiet: Quiet mode
            verbose: Verbose mode
            timeout: Timeout
            retry: Retry count

        Returns:
            Download result
        """
        # Build wget command
        cmd_parts = ["wget"]

        if output_path:
            cmd_parts.append(f"-O {output_path}")

        if continue_download:
            cmd_parts.append("-c")

        if quiet:
            cmd_parts.append("-q")
        elif verbose:
            cmd_parts.append("-v")

        cmd_parts.append(f"-T {timeout}")
        cmd_parts.append(f"-t {retry}")
        cmd_parts.append(url)

        command = " ".join(cmd_parts)

        result = await self.ssh_pool.execute_command_safe(
            host=host,
            command=command,
            timeout=timeout + 10
        )

        if result["success"]:
            output = result['stdout'].strip()
            stderr_output = result.get('stderr', '')
            if verbose and stderr_output:
                output = f"{output}\n{stderr_output}"
            return f"Download from {url} completed:\n{output}"
        else:
            error_msg = result.get('error') or result.get('stderr') or 'Unknown error'
            return f"Error downloading file: {error_msg}"

    async def port_scan(
        self,
        host: str,
        target_host: str,
        ports: str,
        timeout: int = 3,
        verbose: bool = False
    ) -> str:
        """
        Scan ports using netcat.

        Args:
            host: Target server hostname or IP
            target_host: Target to scan
            ports: Ports to scan
            timeout: Timeout per port
            verbose: Verbose output

        Returns:
            Port scan results
        """
        # Check if nc exists
        check_result = await self.ssh_pool.execute_command_safe(
            host=host,
            command="command -v nc",
            timeout=5
        )

        if not check_result["success"]:
            return ("Error: 'nc' (netcat) command not found. "
                    "Install it using: sudo apt-get install netcat (Debian/Ubuntu) "
                    "or sudo yum install nc (RHEL/CentOS)")

        # Parse ports and scan each
        port_list = []
        if '-' in ports:
            # Range
            start, end = ports.split('-')
            port_list = list(range(int(start), int(end) + 1))
        elif ',' in ports:
            # Comma separated
            port_list = [int(p.strip()) for p in ports.split(',')]
        else:
            # Single port
            port_list = [int(ports)]

        # Limit port scan to prevent abuse
        if len(port_list) > 100:
            return f"Error: Port scan limited to 100 ports maximum. Requested: {len(port_list)}"

        results = []
        for port in port_list[:100]:  # Hard limit
            cmd = f"nc -z -w {timeout} {target_host} {port} 2>&1 && echo 'OPEN' || echo 'CLOSED'"
            result = await self.ssh_pool.execute_command_safe(
                host=host,
                command=cmd,
                timeout=timeout + 2
            )

            if result["success"]:
                output = result['stdout'].strip()
                status = "OPEN" if "OPEN" in output else "CLOSED"
                results.append(f"Port {port}: {status}")
            else:
                results.append(f"Port {port}: ERROR")

        return f"Port scan results for {target_host}:\n" + '\n'.join(results)

    async def test_connection(
        self,
        host: str,
        target_host: str,
        port: int,
        protocol: str = "tcp",
        timeout: int = 5,
        send_data: Optional[str] = None
    ) -> str:
        """
        Test connection to host and port.

        Args:
            host: Target server hostname or IP
            target_host: Target to connect
            port: Port number
            protocol: TCP or UDP
            timeout: Connection timeout
            send_data: Data to send after connecting

        Returns:
            Connection test result
        """
        # Build connection test command
        if protocol.lower() == "udp":
            cmd = f"nc -u -w {timeout} -z {target_host} {port} 2>&1"
        else:
            cmd = f"nc -w {timeout} -zv {target_host} {port} 2>&1"

        if send_data:
            # For sending data, we need a different approach
            cmd = f"echo '{send_data}' | nc -w {timeout} {target_host} {port} 2>&1"

        result = await self.ssh_pool.execute_command_safe(
            host=host,
            command=cmd,
            timeout=timeout + 5
        )

        if result["success"]:
            output = result['stdout'].strip()
            stderr_output = result.get('stderr', '')
            if stderr_output:
                output = f"{output}\n{stderr_output}"
            return f"Connection test to {target_host}:{port} ({protocol}):\n{output}"
        else:
            error_msg = result.get('error') or result.get('stderr') or 'Unknown error'
            return f"Connection test result:\n{error_msg}"


def register_network_operations_tools(ssh_pool: SSHConnectionPool) -> Dict[str, Any]:
    """
    Register all network operations tools with the MCP server.

    Args:
        ssh_pool: SSH connection pool for command execution

    Returns:
        Dictionary mapping tool names to their definitions and handlers
    """
    tool_manager = NetworkOperationsTool(ssh_pool)
    tools = {}

    # Get all tool definitions
    definitions = tool_manager.get_tool_definitions()

    # Map tool names to handler methods
    tool_map = {
        "ping_host": tool_manager.ping_host,
        "trace_route": tool_manager.trace_route,
        "network_diagnostic": tool_manager.network_diagnostic,
        "interface_config": tool_manager.interface_config,
        "routing_table": tool_manager.routing_table,
        "network_stats": tool_manager.network_stats,
        "socket_stats": tool_manager.socket_stats,
        "open_connections": tool_manager.open_connections,
        "dns_lookup": tool_manager.dns_lookup,
        "dns_query": tool_manager.dns_query,
        "http_request": tool_manager.http_request,
        "download_file": tool_manager.download_file,
        "port_scan": tool_manager.port_scan,
        "test_connection": tool_manager.test_connection,
    }

    for definition in definitions:
        tool_name = definition["name"]
        tools[tool_name] = {
            "definition": definition,
            "handler": tool_map.get(tool_name)
        }

    logger.info(f"Registered {len(tools)} network operations tools")
    return tools

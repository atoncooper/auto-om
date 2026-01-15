# Version Management

## v0.8.0
**Date:** 2025-01-15
**Status:** Development

### Changes
- Added package management tools module (src/tools/package_mgr.py)
- Implemented 7 new package management tools
- Updated main.py to register package management tools
- Automatic detection of package manager (apt, yum, dnf)
- Enhanced system package control with safety validations

### New Features
- **Package Management Tools:**
  - `update_package_cache`: Update package repository cache
  - `upgrade_packages`: Upgrade all installed packages
  - `install_package`: Install one or more packages
  - `remove_package`: Remove installed packages with safety checks
  - `search_package`: Search packages in repositories
  - `package_info`: Display detailed package information
  - `list_packages`: List installed packages

### Tool Categories Progress
| Category | Description | Status | Tools Count |
|----------|-------------|--------|-------------|
| 1 | File & Directory Management | ✅ Complete | 12 |
| 2 | Text Processing & Analysis | ✅ Complete | 11 |
| 3 | System Monitoring | ✅ Complete | 11 |
| 4 | Process Management | ✅ Complete | 10 |
| 5 | User & Permissions | ⏳ Pending | 0 |
| 6 | Network Operations | ✅ Complete | 14 |
| 7 | Compression & Archive | ✅ Complete | 8 |
| 8 | Package Management | ✅ Complete | 7 |

### Security Features
- Critical package protection (cannot remove system-critical packages)
- Dry-run mode for all installation/removal operations
- Automatic package manager detection
- Sudo requirement enforcement for safety
- Configuration file preservation by default

### Supported Package Managers
- **apt**: Debian, Ubuntu, Linux Mint
- **yum**: RHEL 7, CentOS 7
- **dnf**: RHEL 8+, CentOS 8+, Fedora

### Usage Examples
```bash
# Start server
python main.py --mode http --port 8000

# Update package cache
# {
#   "host": "192.168.138.128"
# }

# Search for a package
# {
#   "host": "192.168.138.128",
#   "query": "nginx"
# }

# Install a package (dry-run)
# {
#   "host": "192.168.138.128",
#   "packages": "nginx",
#   "dry_run": true
# }

# Upgrade all packages (dry-run)
# {
#   "host": "192.168.138.128",
#   "dry_run": true
# }

# Show package info
# {
#   "host": "192.168.138.128",
#   "package": "curl"
# }
```

### Notes
- Package management tools require SSH pool configuration
- Most operations require sudo/root privileges
- Dry-run mode is enabled by default for safety
- Critical system packages are protected from removal
- Operations are destructive only when explicitly confirmed

---

## v0.7.0
**Date:** 2025-01-15
**Status:** Development

### Changes
- Added compression and archive operations module (src/tools/compress_ops.py)
- Implemented 8 new compression and archive tools
- Updated main.py to register compression tools
- Enhanced file compression capabilities with multiple format support

### New Features
- **Tar Archive Tools:**
  - `create_tar`: Create tar archives with compression (gzip, bzip2, xz)
  - `extract_tar`: Extract tar archives with path stripping support

- **Gzip Compression:**
  - `compress_gzip`: Compress files using gzip
  - `decompress_gzip`: Decompress .gz files

- **Zip Archive Tools:**
  - `create_zip`: Create zip archives
  - `extract_zip`: Extract zip archives with overwrite control

- **Archive Utilities:**
  - `archive_info`: View archive contents without extracting
  - `compress_file`: Generic compression (bzip2, xz)

### Tool Categories Progress
| Category | Description | Status | Tools Count |
|----------|-------------|--------|-------------|
| 1 | File & Directory Management | ✅ Complete | 12 |
| 2 | Text Processing & Analysis | ✅ Complete | 11 |
| 3 | System Monitoring | ✅ Complete | 11 |
| 4 | Process Management | ✅ Complete | 10 |
| 5 | User & Permissions | ⏳ Pending | 0 |
| 6 | Network Operations | ✅ Complete | 14 |
| 7 | Compression & Archive | ✅ Complete | 8 |
| 8 | Package Management | ⏳ Pending | 0 |

### Security Features
- Prohibited path validation (cannot extract to /etc, /root, etc.)
- No overwriting without explicit permission
- Path safety checks before extraction
- Output size limits to prevent overwhelming responses

### Supported Formats
- **Tar**: .tar, .tar.gz, .tar.bz2, .tar.xz
- **Gzip**: .gz
- **Zip**: .zip
- **Bzip2**: .bz2
- **XZ**: .xz

### Usage Examples
```bash
# Start server
python main.py --mode http --port 8000

# Create tar.gz archive
# {
#   "host": "192.168.138.128",
#   "sources": "/home/user/documents",
#   "output": "backup.tar.gz",
#   "compression": "gzip"
# }

# Extract tar archive
# {
#   "host": "192.168.138.128",
#   "archive": "backup.tar.gz",
#   "destination": "/home/user/restore",
#   "strip_components": 1
# }

# Compress file with gzip
# {
#   "host": "192.168.138.128",
#   "file": "large_file.txt",
#   "keep_original": true
# }

# Create zip archive
# {
#   "host": "192.168.138.128",
#   "sources": "file1.txt file2.txt",
#   "output": "archive.zip",
#   "compression_level": 9
# }

# View archive contents
# {
#   "host": "192.168.138.128",
#   "archive": "backup.tar.gz",
#   "detailed": true
# }
```

### Notes
- Compression tools require SSH pool configuration
- All operations validate paths for safety
- Original files are preserved by default
- Supports both creation and extraction of archives
- Archive info tool supports tar, zip, and gzip formats

---

## v0.6.0
**Date:** 2025-01-15
**Status:** Development

### Changes
- Added network operations tools module (src/tools/network_ops.py)
- Implemented 14 new network diagnostic and management tools
- Updated main.py to register network operations tools
- Enhanced network testing and troubleshooting capabilities
- Added comprehensive DNS, HTTP, and connectivity testing features

### New Features
- **Network Connectivity Tools:**
  - `ping_host`: ICMP echo request for connectivity testing (ping)
  - `trace_route`: Trace packet route to destination (traceroute)
  - `network_diagnostic`: Network diagnostics combining ping and traceroute (mtr)

- **Network Interface Tools:**
  - `interface_config`: Show network interface configuration (ip addr)
  - `routing_table`: Display kernel routing table (ip route)

- **Network Connection Tools:**
  - `network_stats`: Network connections and statistics (netstat)
  - `socket_stats`: Socket statistics (ss)
  - `open_connections`: List open network connections (lsof)

- **DNS Tools:**
  - `dns_lookup`: DNS lookup utility (host/nslookup)
  - `dns_query`: Advanced DNS query (dig)

- **HTTP Testing Tools:**
  - `http_request`: HTTP request testing (curl)
  - `download_file`: Download files from web (wget)

- **Port Testing Tools:**
  - `port_scan`: Port connectivity scanning (nc)
  - `test_connection`: Test TCP/UDP connection (nc/telnet)

### Tool Categories Progress
| Category | Description | Status | Tools Count |
|----------|-------------|--------|-------------|
| 1 | File & Directory Management | ✅ Complete | 12 |
| 2 | Text Processing & Analysis | ✅ Complete | 11 |
| 3 | System Monitoring | ✅ Complete | 11 |
| 4 | Process Management | ✅ Complete | 10 |
| 5 | User & Permissions | ⏳ Pending | 0 |
| 6 | Network Operations | ✅ Complete | 14 |
| 7 | Compression & Archive | ⏳ Pending | 0 |
| 8 | Package Management | ⏳ Pending | 0 |

### Security Features
- All network operations are read-only (no configuration changes)
- Port scanning limited to 100 ports maximum to prevent abuse
- No network interface configuration modifications allowed
- No firewall rule modifications allowed
- Safe timeout values enforced for all operations
- Command validation for all network tools

### Dependencies
- paramiko==3.5.0
- mcp==1.25.0
- pyyaml==6.0.3

### System Requirements
- **traceroute**: `sudo apt-get install traceroute` (Debian/Ubuntu) or `sudo yum install traceroute` (RHEL/CentOS)
- **mtr**: `sudo apt-get install mtr` (Debian/Ubuntu) or `sudo yum install mtr` (RHEL/CentOS)
- **netcat (nc)**: `sudo apt-get install netcat` (Debian/Ubuntu) or `sudo yum install nc` (RHEL/CentOS)
- **curl**: Usually pre-installed, or `sudo apt-get install curl`
- **wget**: Usually pre-installed, or `sudo apt-get install wget`
- **iproute2**: Usually pre-installed (provides ip command)
- **net-tools**: Optional legacy tools (ifconfig, netstat)

### Usage Examples
```bash
# Start server
python main.py --mode http --port 8000

# Ping a host
# {
#   "host": "192.168.138.128",
#   "destination": "google.com",
#   "count": 5
# }

# Trace route
# {
#   "host": "192.168.138.128",
#   "destination": "8.8.8.8",
#   "max_hops": 20,
#   "no_dns": true
# }

# Show network interfaces
# {
#   "host": "192.168.138.128",
#   "show_details": true
# }

# DNS lookup
# {
#   "host": "192.168.138.128",
#   "domain": "example.com",
#   "record_type": "A"
# }

# HTTP request
# {
#   "host": "192.168.138.128",
#   "url": "https://api.github.com",
#   "method": "GET",
#   "include_headers": true
# }

# Port scan
# {
#   "host": "192.168.138.128",
#   "target_host": "192.168.1.1",
#   "ports": "22,80,443,8080"
# }

# Show network connections
# {
#   "host": "192.168.138.128",
#   "tcp": true,
#   "listening": true,
#   "numeric": true
# }
```

### Notes
- Network operations tools require SSH pool configuration
- All operations are non-destructive (diagnostic only)
- Tools automatically fall back to alternatives (e.g., ss → netstat, host → nslookup)
- Port scan limited to 100 ports to prevent abuse
- Helpful error messages guide users to install missing dependencies
- Supports both IPv4 and IPv6 operations

---

## v0.5.0
**Date:** 2025-01-15
**Status:** Development

### Changes
- Added process management tools module (src/tools/process_mgr.py)
- Implemented 10 new process management and control tools
- Updated main.py to register process management tools
- Enhanced process control capabilities with safety validations
- Added comprehensive signal handling and job management features

### New Features
- **Process Control Tools:**
  - `send_signal`: Send signals to processes by PID (kill)
  - `kill_by_name`: Kill processes by exact name (killall)
  - `kill_by_pattern`: Kill processes by pattern matching (pkill)

- **Process Search Tools:**
  - `find_processes`: Find processes by name or pattern (pgrep)
  - `process_tree`: Display process tree hierarchy (pstree)

- **Priority Management:**
  - `set_priority`: Change process priority (renice)

- **Background Job Management:**
  - `run_background`: Run commands immune to hangups (nohup)
  - `list_jobs`: List active background jobs (jobs)
  - `bring_to_foreground`: Bring background job to foreground (fg)
  - `send_to_background`: Resume stopped job in background (bg)

### Tool Categories Progress
| Category | Description | Status | Tools Count |
|----------|-------------|--------|-------------|
| 1 | File & Directory Management | ✅ Complete | 12 |
| 2 | Text Processing & Analysis | ✅ Complete | 11 |
| 3 | System Monitoring | ✅ Complete | 11 |
| 4 | Process Management | ✅ Complete | 10 |
| 5 | User & Permissions | ⏳ Pending | 0 |
| 6 | Network Operations | ⏳ Pending | 0 |
| 7 | Compression & Archive | ⏳ Pending | 0 |
| 8 | Package Management | ⏳ Pending | 0 |

### Security Features
- Process operations restricted to current user's processes only
- No root/sudo operations allowed
- Signal validation with predefined signal types (TERM, HUP, KILL, etc.)
- Dry-run mode for destructive operations (kill_by_name, kill_by_pattern)
- Pre-execution process existence checks
- Safe priority range validation (-20 to 19 for renice)
- Command validation for background jobs

### Supported Signals
- TERM (15): Terminate signal (default)
- HUP (1): Hangup signal
- INT (2): Interrupt signal
- QUIT (3): Quit signal
- KILL (9): Kill signal (cannot be caught)
- USR1 (10): User-defined signal 1
- USR2 (12): User-defined signal 2
- CONT (18): Continue stopped process
- STOP (19): Stop process

### Dependencies
- paramiko==3.5.0
- mcp==1.25.0
- pyyaml==6.0.3

### System Requirements
- **psmisc** package for `pstree` command (optional)
  - Install: `sudo apt-get install psmisc` (Debian/Ubuntu)
  - Install: `sudo yum install psmisc` (RHEL/CentOS)

### Usage Examples
```bash
# Start server
python main.py --mode http --port 8000

# Send SIGTERM to a process
# {
#   "host": "192.168.138.128",
#   "pid": 1234,
#   "signal": "TERM"
# }

# Find processes by name
# {
#   "host": "192.168.138.128",
#   "pattern": "nginx",
#   "list_names": true
# }

# Kill processes by name with dry-run
# {
#   "host": "192.168.138.128",
#   "name": "redis-server",
#   "signal": "TERM",
#   "dry_run": true
# }

# Change process priority
# {
#   "host": "192.168.138.128",
#   "pid": 1234,
#   "priority": 5
# }

# Run command in background
# {
#   "host": "192.168.138.128",
#   "command": "python long_task.py",
#   "output_file": "task.log"
# }

# Display process tree
# {
#   "host": "192.168.138.128",
#   "show_pids": true,
#   "show_args": true
# }
```

### Notes
- Process management tools require SSH pool configuration
- All process operations are restricted to processes owned by the current user
- Destructive operations support dry-run mode for safety
- Background job management (bg/fg/jobs) only works within the same SSH session
- pstree requires psmisc package installation; helpful error messages provided if missing

---

## v0.4.0
**Date:** 2025-01-15
**Status:** Development

### Changes
- Added system monitoring tools module (src/tools/system_monitor.py)
- Implemented 11 new system monitoring and analysis tools
- Updated main.py to register system monitoring tools
- Enhanced system resource visibility for Linux operations
- Added comprehensive system metrics collection capabilities

### New Features
- **System Monitoring Tools:**
  - `system_uptime`: System uptime and load average (uptime)
  - `hostname`: System hostname with FQDN option (hostname)
  - `system_info`: System and kernel information (uname)
  - `memory_usage`: Memory statistics and usage (free)
  - `disk_space`: Disk space usage by filesystem (df)
  - `vm_stat`: Virtual memory statistics (vmstat)
  - `io_stat`: I/O statistics for devices and partitions (iostat)
  - `cpu_stat`: CPU statistics per processor (mpstat)
  - `process_list`: List running processes with filtering (ps)
  - `process_snapshot`: Real-time process snapshot (top)
  - `kernel_messages`: Kernel ring buffer messages (dmesg)

### Tool Categories Progress
| Category | Description | Status | Tools Count |
|----------|-------------|--------|-------------|
| 1 | File & Directory Management | ✅ Complete | 12 |
| 2 | Text Processing & Analysis | ✅ Complete | 11 |
| 3 | System Monitoring | ✅ Complete | 11 |
| 4 | Process Management | ⏳ Pending | 0 |
| 5 | User & Permissions | ⏳ Pending | 0 |
| 6 | Network Operations | ⏳ Pending | 0 |
| 7 | Compression & Archive | ⏳ Pending | 0 |
| 8 | Package Management | ⏳ Pending | 0 |

### Security Features
- All monitoring operations are **read-only** (no system modifications)
- Output size limits (MAX_OUTPUT_LINES = 1000) to prevent overwhelming responses
- Proper command validation and sanitization
- Batch mode enabled for interactive tools (top, vmstat, etc.)
- Non-root privilege enforcement (no sudo/su required)

### Dependencies
- paramiko==3.5.0
- mcp==1.25.0
- pyyaml==6.0.3

### Usage Examples
```bash
# Start server
python main.py --mode http --port 8000

# Check system uptime
# {
#   "host": "192.168.138.128"
# }

# Get memory usage in human-readable format
# {
#   "host": "192.168.138.128",
#   "human_readable": true
# }

# List processes sorted by memory usage
# {
#   "host": "192.168.138.128",
#   "format_type": "detailed",
#   "sort_by": "-pmem",
#   "limit": 20
# }

# Get CPU statistics per processor
# {
#   "host": "192.168.138.128",
#   "per_cpu": true
# }
```

### Notes
- System monitoring tools require SSH pool configuration
- All operations are non-destructive (read-only monitoring)
- Interactive commands use batch mode (-b flag) for non-interactive output
- Supports flexible output formatting (human-readable, JSON-friendly, etc.)
- Process listing supports filtering by user, PID, and custom sorting
- **System Requirements:**
  - `iostat` and `mpstat` commands require the `sysstat` package
  - Install with: `sudo apt-get install sysstat` (Debian/Ubuntu)
  - Or: `sudo yum install sysstat` (RHEL/CentOS)
  - These commands will return helpful error messages if not installed

---

## v0.3.0
**Date:** 2025-01-15
**Status:** Development

### Changes
- Added text processing tools module (src/tools/text_proc.py)
- Implemented 11 new text processing and analysis tools
- Updated main.py to register text processing tools
- Enhanced error handling for large file processing
- Added output size limits to prevent overwhelming responses

### New Features
- **Text Processing Tools:**
  - `view_file`: View complete file contents (cat)
  - `head_file`: View first N lines
  - `tail_file`: View last N lines
  - `grep_search`: Search text patterns with regex support
  - `word_count`: Count lines, words, bytes (wc)
  - `sort_text`: Sort text lines with various options
  - `unique_lines`: Filter duplicate lines (uniq)
  - `diff_files`: Compare two files line by line
  - `cut_columns`: Extract columns by delimiter
  - `sed_substitute`: Stream editor substitution (read-only)
  - `awk_analyze`: Text analysis and pattern processing (read-only)

### Tool Categories Progress
| Category | Description | Status | Tools Count |
|----------|-------------|--------|-------------|
| 1 | File & Directory Management | ✅ Complete | 12 |
| 2 | Text Processing & Analysis | ✅ Complete | 11 |
| 3 | System Monitoring | ⏳ Pending | 0 |
| 4 | Process Management | ⏳ Pending | 0 |
| 5 | User & Permissions | ⏳ Pending | 0 |
| 6 | Network Operations | ⏳ Pending | 0 |
| 7 | Compression & Archive | ⏳ Pending | 0 |
| 8 | Package Management | ⏳ Pending | 0 |

### Security Features
- All text operations are **read-only** (no file modifications)
- Maximum file size limit: 10MB to prevent memory issues
- Maximum output lines: 1000 to prevent overwhelming responses
- Large file detection with helpful error messages
- Path validation for security
- Prohibited: sed -i, any write operations, destructive commands

### Dependencies
- paramiko==3.5.0
- mcp==1.25.0
- pyyaml==6.0.3

### Usage Examples
```bash
# Start server
python main.py --mode http --port 8000

# View file contents
# {
#   "host": "192.168.138.128",
#   "path": "/home/aton/config.txt"
# }

# Search with grep
# {
#   "host": "192.168.138.128",
#   "pattern": "error",
#   "path": "/var/log/app.log",
#   "ignore_case": true
# }

# Count words
# {
#   "host": "192.168.138.128",
#   "path": "/home/aton/document.txt"
# }
```

### Notes
- Text processing tools require SSH pool configuration
- All operations are non-destructive (read-only display)
- Large files are handled gracefully with size limits
- Supports regex patterns in grep search

---

## v0.2.0
**Date:** 2025-01-15
**Status:** Development

### Changes
- Added SSH connection pool management (src/core/ssh_client.py)
- Implemented file and directory management tools (src/tools/file_mgr.py)
- Added 12 new file management tools for Linux automation
- Updated application.yaml with SSH pool configuration
- Added paramiko dependency for SSH2 protocol support
- Enhanced main.py to support SSH pool initialization

### New Features
- **SSH Connection Pool:**
  - Configurable connection limits and timeouts
  - Automatic retry and reconnection logic
  - Connection reuse and pooling
  - Comprehensive error handling

- **File Management Tools:**
  - `list_files`: List directory contents with detailed information
  - `create_directory`: Create directories with permissions (mkdir)
  - `remove_file`: Remove files only (NOT directories, no recursive operations)
  - `copy_file`: Copy files preserving attributes
  - `move_file`: Move/rename files and directories
  - `create_file`: Create empty files or update timestamps
  - `find_files`: Search files in user-writable locations only
  - `create_symlink`: Create symbolic links (ln -s)
  - `disk_usage`: Check disk usage in human-readable format
  - `file_stat`: Get detailed file metadata (stat)
  - `current_directory`: Get current working directory (pwd)
  - `list_servers`: List all configured SSH servers

### Security Features
- Non-root privilege enforcement (no sudo/su allowed)
- Path validation to prohibit system directory operations
- Command validation to block dangerous operations
- Connection timeout and retry limits
- Prohibited paths: /root, /etc, /usr/bin, /var/lib, /boot, /sys, /proc/sys
- Prohibited commands: sudo, su, rm -rf, chown root, fork bomb

### Dependencies
- paramiko==3.5.0 (new - SSH2 protocol library)
- mcp==1.25.0
- pyyaml==6.0.3

### Configuration
Added SSH pool configuration section to application.yaml:
```yaml
ssh_pool:
  default_timeout: 30
  max_retries: 3
  connection_timeout: 10
  retry_delay: 5
  max_connections: 10
  servers:
    - host: "192.168.1.100"
      port: 22
      username: "username"
      password: "password"
      alias: "server1"
```

### Usage Examples
```bash
# Start server (file tools require SSH configuration)
python main.py

# File tools will be available if ssh_pool is configured in application.yaml
# Example tool call via Postman MCP:
# {
#   "host": "192.168.1.100",
#   "path": "/home/user/documents"
# }
```

### Notes
- File management tools are only available when SSH pool is configured
- All file operations are restricted to user-writable directories
- System directory operations are blocked for security
- Connection pooling reduces SSH connection overhead

---

## v0.1.0
**Date:** 2025-01-15
**Status:** Development

### Changes
- Initial project setup
- Created MCP server core infrastructure
- Implemented calculator tool for testing
- Added pipenv dependency management
- Created project structure (src/core, src/tools)
- Added dual transport mode support (stdio and HTTP/SSE)
- Created application.yaml configuration file
- Added command-line argument parsing

### Features
- MCP server base implementation with tool registration
- Calculator tool supporting +, -, *, / operations
- Tool listing and execution handlers
- Logging configuration
- Dual transport modes:
  - stdio: Standard input/output for local MCP clients
  - http: HTTP with Server-Sent Events for remote access
- Configuration via YAML file and command-line arguments
- Flexible deployment options

### Dependencies
- mcp==1.25.0
- pyyaml==6.0.3
- uvicorn (included with mcp)
- starlette (included with mcp)

### Usage Examples
```bash
# Run in stdio mode (default)
python main.py

# Run in HTTP mode
python main.py --mode http

# Run with custom host/port
python main.py --mode http --host 127.0.0.1 --port 9000
```

### Notes
- This is a testing/development version
- Calculator tool serves as proof-of-concept for MCP integration
- CLI arguments take precedence over configuration file values

### Documentation
- **POSTMAN.md**: Complete guide for testing HTTP/SSE mode with Postman
- See POSTMAN.md for JSON-RPC request/response examples

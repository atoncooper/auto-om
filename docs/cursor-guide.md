# Cursor IDE Integration Guide

This guide explains how to integrate and use the auto-om MCP Server with [Cursor](https://cursor.sh), the AI-powered code editor.

## Prerequisites

- Cursor IDE installed
- auto-om MCP Server running
- Python 3.11+ installed

## Installation

### 1. Install Cursor

Download and install Cursor from: https://cursor.sh/

### 2. Verify MCP Support

Cursor supports MCP (Model Context Protocol) for tool integration. Check Cursor settings:
- Open Cursor Settings (Ctrl+, or Cmd+,)
- Navigate to **MCP** or **Extensions** section

## Configuration

### Step 1: Start auto-om Server

```bash
# Navigate to project directory
cd /path/to/auto-om

# Start in HTTP mode (recommended for Cursor)
python main.py --mode http --port 8000
```

### Step 2: Configure MCP in Cursor

#### Method 1: Using MCP Settings (Recommended)

1. Open Cursor Settings (`Ctrl+,` or `Cmd+,`)
2. Search for "MCP" or "Model Context Protocol"
3. Add new MCP server:

```json
{
  "name": "auto-om",
  "url": "http://localhost:8000/sse",
  "description": "Linux Automation Operations Management"
}
```

#### Method 2: Using Configuration File

Create/edit `.cursor/mcp.json` in your project:

```json
{
  "mcpServers": {
    "auto-om": {
      "url": "http://localhost:8000/sse",
      "transport": "sse",
      "timeout": 30
    }
  }
}
```

Or for stdio mode:

```json
{
  "mcpServers": {
    "auto-om": {
      "command": "python",
      "args": [
        "/path/to/auto-om/main.py",
        "--config",
        "/path/to/auto-om/application.yaml"
      ],
      "env": {
        "PYTHONPATH": "/path/to/auto-om"
      }
    }
  }
}
```

## Usage

### Starting the Server

Use the provided start script:

```bash
# Linux/macOS
./scripts/start.sh

# Windows
scripts\start.bat
```

Or manually:

```bash
cd /path/to/auto-om
python main.py --mode http --port 8000
```

### Using auto-om in Cursor

Once configured, you can use auto-om tools directly in Cursor's AI chat:

```
User: Check the disk usage on server1

Cursor AI: I'll check the disk usage for you.

[Cursor calls disk_space tool]

Disk space for server1:
Filesystem      Size  Used Avail Use% Mounted on
/dev/sda1        50G   25G   25G  50% /
/dev/sda2       100G   40G   60G  40% /data
```

### Example Workflows

#### 1. Remote File Operations

```
User: List files in /var/www/html on server1, then create a backup

Cursor:
[Lists files]
Creating backup of /var/www/html...

[Creates tar archive]
Backup created: html-backup.tar.gz
```

#### 2. System Diagnostics

```
User: The application is slow, check system resources and top processes

Cursor:
I'll check system resources and running processes.

[Shows memory, CPU, disk usage]
[Shows top processes by resource usage]

Analysis: Memory usage is at 85%, consider optimizing or upgrading resources.
```

#### 3. Log Analysis

```
User: Search for errors in /var/log/app.log on server1 from the last hour

Cursor:
[Uses grep_search to find errors]
Found 23 error entries in the last hour:
- Connection timeout errors: 15
- Database errors: 5
- File permission errors: 3
```

#### 4. Deployment Operations

```
User: Deploy the new version - stop nginx, update files, restart nginx

Cursor:
[Stops nginx service]
[Updates application files]
[Restarts nginx service]

Deployment completed successfully. Service is running.
```

## Tool Categories Available

| Category | Tools | Quick Actions |
|----------|-------|---------------|
| 📁 Files | list_files, copy_file, move_file | "List files in /home/user" |
| 📝 Text | grep_search, word_count, sort_text | "Search for pattern in logs" |
| 📊 System | memory_usage, disk_space, process_snapshot | "Show system status" |
| ⚙️ Process | process_list, kill_by_name, set_priority | "Manage processes" |
| 🌐 Network | ping_host, dns_lookup, port_scan | "Test connectivity" |
| 📦 Package | install_package, search_package | "Manage software" |

## Cursor-Specific Features

### Inline Code Actions

Select code in Cursor and use AI to generate operations:

```
// Select this code and press Ctrl+K (Cmd+K)
// Ask: "Create a script to monitor this service"

Cursor generates:
- Monitoring script using auto-om tools
- Scheduled task setup
- Alert configuration
```

### Multi-File Operations

```
User: Update config on all servers (server1, server2, server3)

Cursor:
[Iterates through configured servers]
[Updates configuration file on each]
[Verifies changes]

Updated 3 servers successfully.
```

### Chat Context Awareness

Cursor maintains context of your conversation:

```
User: What's the status of the nginx process?

Cursor: [Shows process info]

User: Is it using too much memory?

Cursor: [Compares with total memory and other processes]
The nginx process is using 2.5% of total memory (256MB out of 10GB),
which is within normal range for web servers.
```

## Troubleshooting

### MCP Server Not Connecting

1. **Verify server is running:**
   ```bash
   curl http://localhost:8000/sse
   ```

2. **Check Cursor MCP Settings:**
   - Settings → MCP → auto-om
   - Verify URL: `http://localhost:8000/sse`

3. **Check firewall:**
   ```bash
   # Allow port 8000
   sudo ufw allow 8000
   # Or disable temporarily for testing
   sudo ufw disable
   ```

### Tools Not Appearing

1. **Restart Cursor IDE**
2. **Reload MCP servers:** Settings → MCP → Reload
3. **Check server logs:**
   ```bash
   # Check if tools are registered
   grep "Registered tool" logs/auto-om.log
   ```

### SSH Connection Issues

1. **Verify SSH configuration** in `application.yaml`:
   ```yaml
   servers:
     - host: "your-server-ip"
       username: "your-username"
       password: "your-password"
   ```

2. **Test SSH manually:**
   ```bash
   ssh username@server-ip
   ```

3. **Check firewall rules** on target server

## Keyboard Shortcuts

| Shortcut | Action |
|----------|--------|
| `Ctrl/Cmd + K` | Open AI chat |
| `Ctrl/Cmd + L` | Inline AI edit |
| `Ctrl/Cmd + I` | AI code completion |
| `Tab` | Accept AI suggestion |
| `Esc` | Reject AI suggestion |

## Best Practices

### 1. Use Descriptive Server Aliases

```yaml
# In application.yaml
servers:
  - host: "192.168.1.100"
    alias: "production-web-1"  # Better than "server1"
```

### 2. Chain Related Operations

```
User: Check logs, then restart the service if errors are found

Cursor:
[Checks logs for errors]
[Found 5 critical errors]
[Restarts service]
[Verifies service is running]
```

### 3. Use Dry-Run First

```
User: Update all packages on server1

Cursor: I'll run in dry-run mode first to show what would be updated.

[Shows package updates]
Shall I proceed with the actual update?
```

## Integration with Other Cursor Features

### Git Integration

```
User: Check files changed in git, then backup modified configs

Cursor:
[Runs git status]
[Creates backup of modified config files]
```

### Database Integration

```
User: Check database connection, then restart if needed

Cursor:
[Tests database port]
[Checks if database process is running]
[Restarts database service]
```

### Docker Integration

```
User: List Docker containers, then check resource usage

Cursor:
[List containers with docker ps]
[Checks resource usage with process_list]
```

## Advanced Usage

### Custom Tool Combinations

Create custom Cursor snippets for common operations:

```json
// cursor-snippets.json
{
  "Server Health Check": {
    "prefix": "health-check",
    "body": [
       "Check system status on ${1:server}:",
       "- Memory usage",
       "- Disk space",
       "- CPU load",
       "- Running services"
    ]
  }
}
```

### Automated Workflows

```
User: Run daily maintenance on all servers

Cursor:
[Checks disk space on all servers]
[Cleans log files]
[Updates package cache]
[Checks for security updates]
[Generates report]

Maintenance report generated for 3 servers.
```

## Next Steps

- Explore [Claude Code Guide](claude-code-guide.md) for CLI usage
- Check [Trae Guide](trae-guide.md) for mobile access
- Read [VERSION.md](../VERSION.md) for complete tool reference

## Resources

- Cursor Website: https://cursor.sh
- Cursor Documentation: https://cursor.sh/docs
- MCP Specification: https://modelcontextprotocol.io

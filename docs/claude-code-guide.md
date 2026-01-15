# Claude Code Integration Guide

This guide explains how to integrate and use the auto-om MCP Server with [Claude Code](https://claude.ai/code), Anthropic's official CLI for AI-assisted software development.

## Prerequisites

- Claude Code CLI installed
- auto-om MCP Server running
- Python 3.11+ installed

## Installation

### 1. Install Claude Code

```bash
# Using npm (recommended)
npm install -g @anthropic-ai/claude-code

# Or using pip
pip install claude-code
```

### 2. Verify Installation

```bash
claude-code --version
```

## Configuration

### Option 1: Using Claude Desktop Config (Recommended)

Create or edit the Claude Desktop configuration file:

**macOS**: `~/Library/Application Support/Claude/claude_desktop_config.json`
**Windows**: `%APPDATA%\Claude\claude_desktop_config.json`
**Linux**: `~/.config/Claude/claude_desktop_config.json`

Add the following configuration:

```json
{
  "mcpServers": {
    "auto-om": {
      "command": "python",
      "args": [
        "D:\\code\\python\\mcp\\auto-om\\main.py",
        "--config",
        "D:\\code\\python\\mcp\\auto-om\\application.yaml"
      ],
      "env": {
        "PYTHONPATH": "D:\\code\\python\\mcp\\auto-om"
      }
    }
  }
}
```

**For Linux/macOS paths:**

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

### Option 2: Using HTTP/SSE Mode

1. Start the auto-om server in HTTP mode:

```bash
cd /path/to/auto-om
python main.py --mode http --port 8000
```

2. Add to Claude Desktop config:

```json
{
  "mcpServers": {
    "auto-om": {
      "url": "http://localhost:8000/sse"
    }
  }
}
```

## Usage

### Starting the Server

```bash
# Navigate to project directory
cd /path/to/auto-om

# Start in stdio mode (for Claude Desktop)
python main.py

# Or start in HTTP mode
python main.py --mode http --port 8000
```

### Using Claude Code

Once configured, you can interact with auto-om tools directly in Claude Code:

```
You: List the files in /home/user/documents on server1

Claude: I'll use the list_files tool to show the contents of /home/user/documents on server1.

[Tool calls list_files with host="server1", path="/home/user/documents"]

Result:
drwxr-xr-x 5 user group 4096 Jan 15 10:30 .
drwxr-xr-x 3 user group 4096 Jan 14 09:00 ..
-rw-r--r-- 1 user group 1234 Jan 15 10:30 file1.txt
-rw-r--r-- 1 user group 5678 Jan 14 15:20 file2.pdf
```

### Example Conversations

#### File Management

```
You: Create a backup of /home/user/config directory as config-backup.tar.gz

Claude: I'll create a tar archive of the config directory with gzip compression.

[Tool calls create_tar with sources="/home/user/config", output="config-backup.tar.gz", compression="gzip"]

Archive created successfully: config-backup.tar.gz
```

#### System Monitoring

```
You: Check the memory usage and disk space on server1

Claude: I'll check both memory usage and disk space for you.

[Tool calls memory_usage and disk_space]

Memory usage for server1:
              total        used        free      shared  buff/cache   available
Mem:           7.6Gi       2.1Gi       4.2Gi       234Mi       1.3Gi       5.1Gi
Swap:          2.0Gi          0B       2.0Gi

Disk space for server1:
Filesystem      Size  Used Avail Use% Mounted on
/dev/sda1        50G   25G   25G  50% /
```

#### Process Management

```
You: Find all nginx processes and show their resource usage

Claude: I'll search for nginx processes and show detailed information.

[Tool calls find_processes with pattern="nginx", list_names=true, and process_snapshot]

Found processes matching 'nginx':
1234 nginx: master process /usr/sbin/nginx
5678 nginx: worker process
```

## Available Tools

Claude Code will have access to all 74+ tools organized by category:

| Category | Tool Count | Example Usage |
|----------|------------|---------------|
| File Management | 12 | "List files in /var/log" |
| Text Processing | 11 | "Search for 'error' in app.log" |
| System Monitoring | 11 | "Show CPU and memory usage" |
| Process Management | 10 | "Kill process 1234" |
| Network Operations | 14 | "Ping google.com" |
| Compression | 8 | "Extract backup.tar.gz" |
| Package Management | 7 | "Install nginx package" |

## Troubleshooting

### Server Not Starting

```bash
# Check Python version
python --version  # Should be 3.11+

# Check dependencies
pip install -r requirements.txt

# Check configuration
python main.py --config application.yaml --mode http
```

### Connection Refused

```bash
# Verify server is running
curl http://localhost:8000/sse

# Check firewall
sudo ufw allow 8000

# Verify MCP configuration
cat ~/.config/Claude/claude_desktop_config.json
```

### Tools Not Appearing

1. Restart Claude Code
2. Check server logs for errors
3. Verify SSH pool configuration in `application.yaml`

## Advanced Configuration

### Custom SSH Keys

```json
{
  "mcpServers": {
    "auto-om": {
      "command": "python",
      "args": ["/path/to/auto-om/main.py"],
      "env": {
        "PYTHONPATH": "/path/to/auto-om",
        "SSH_KEY_PATH": "/home/user/.ssh/id_rsa"
      }
    }
  }
}
```

### Multiple Servers

Configure multiple SSH servers in `application.yaml`:

```yaml
ssh_pool:
  servers:
    - host: "192.168.1.100"
      username: "admin"
      password: "${SERVER1_PASSWORD}"
      alias: "prod-server"

    - host: "192.168.1.101"
      username: "admin"
      password: "${SERVER2_PASSWORD}"
      alias: "staging-server"
```

Then use in Claude Code:

```
You: Check disk space on prod-server and staging-server
```

## Best Practices

1. **Always use dry-run mode** for destructive operations first
2. **Specify exact paths** to avoid ambiguity
3. **Use server aliases** instead of IPs when configured
4. **Check tool output** before proceeding with dependent operations
5. **Monitor system resources** before intensive operations

## Next Steps

- Read the [VERSION.md](../VERSION.md) for detailed tool documentation
- Explore [Cursor Guide](cursor-guide.md) for Cursor IDE integration
- Check [Trae Guide](trae-guide.md) for mobile/terminal usage

## Support

For issues specific to Claude Code:
- Claude Code Documentation: https://docs.anthropic.com/claude-code
- GitHub Issues: https://github.com/anthropics/claude-code/issues

For auto-om issues:
- Report issues at: https://github.com/yourusername/auto-om/issues

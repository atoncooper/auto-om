# Trae Integration Guide

This guide explains how to integrate and use the auto-om MCP Server with [Trae](https://trae.ai), the AI assistant for terminal and mobile workflows.

## Prerequisites

- Trae app installed (iOS/Android) or terminal version
- auto-om MCP Server running
- Python 3.11+ installed
- SSH access to target Linux servers

## Installation

### 1. Install Trae

#### Mobile App
- Download from App Store (iOS) or Google Play (Android)
- Search for "Trae AI" and install

#### Terminal/CLI Version
```bash
# Using npm
npm install -g trae-ai

# Or using pip
pip install trae-ai
```

### 2. Verify Installation

```bash
# CLI version
trae --version

# Mobile: Check app version in Settings
```

## Configuration

### Option 1: Using Trae Cloud (Recommended for Mobile)

1. Open Trae app
2. Go to **Settings** → **MCP Servers**
3. Add new server:
   - **Name**: auto-om
   - **URL**: `http://your-server-ip:8000/sse`
   - **Description**: Linux automation server

### Option 2: Using Local HTTP Connection

1. Start auto-om in HTTP mode:
   ```bash
   python main.py --mode http --host 0.0.0.0 --port 8000
   ```

2. In Trae, add MCP server:
   ```
   URL: http://localhost:8000/sse
   ```

### Option 3: Using ngrok (Remote Access)

For mobile access when server is behind NAT:

```bash
# Install ngrok
brew install ngrok  # macOS
# Or download from https://ngrok.com

# Start ngrok tunnel
ngrok http 8000

# Use the ngrok URL in Trae
# Example: https://abc123.ngrok.io/sse
```

## Usage

### Starting the Server

```bash
# Linux/macOS
./scripts/start.sh

# Windows
scripts\start.bat
```

### Mobile App Usage

Once configured, use auto-om tools directly in Trae chat:

#### Example 1: System Check

```
User: Check system status on server1

Trae: I'll check the system status for you.

[Tool: system_uptime]
[Tool: memory_usage]
[Tool: disk_space]

System status for server1:
✓ Uptime: 15 days, 6 hours
✓ Memory: 4.2GB free of 8GB
⚠ Disk: 85% used (25GB free of 50GB)
```

#### Example 2: Quick Diagnostics

```
User: Server is slow, investigate

Trae: Investigating performance issues...

[Tool: process_snapshot - shows top processes]
[Tool: io_stat - checks I/O wait]
[Tool: cpu_stat - checks CPU usage]

Findings:
- MySQL process using 45% CPU
- High I/O wait on /dev/sda
- Recommendation: Consider database optimization
```

#### Example 3: Emergency Response

```
User: Website is down! Help!

Trae: Let me diagnose the issue...

[Tool: ping_host - checks network]
[Tool: process_list - checks nginx]
[Tool: network_stats - checks port 80]

Diagnosis:
✓ Network is reachable
✗ Nginx process not running
[Tool: find_processes - searches for nginx]
Action: Starting nginx...

[Tool: run_background - starts nginx]
Service restored! nginx is now running.
```

### Terminal/CLI Usage

```bash
# Start interactive session
trae chat

# Or execute directly
trae "Check disk space on server1"

# Use specific MCP server
trae --mcp auto-om "List processes"
```

## Voice Commands (Mobile)

Trae supports voice input for hands-free operations:

```
"Check server status"
"Restart nginx service"
"Show me error logs"
"Install the curl package"
"Test connection to google.com"
```

## Available Tool Categories

| Category | Tools | Voice Examples |
|----------|-------|----------------|
| 📁 Files | 12 | "List files in home directory" |
| 📝 Text | 11 | "Search for errors in log file" |
| 📊 System | 11 | "Show memory usage" |
| ⚙️ Process | 10 | "Kill the stuck process" |
| 🌐 Network | 14 | "Ping my server" |
| 📦 Compression | 8 | "Extract the backup file" |
| 🔄 Packages | 7 | "Update system packages" |

## Mobile-Specific Features

### Quick Actions

Create home screen shortcuts for common tasks:

1. Open Trae
2. Start new conversation
3. Type command (e.g., "Check server status")
4. Tap **Add to Home Screen**

### Notification Alerts

Set up proactive monitoring:

```
User: Alert me if disk usage exceeds 90%

Trae: I'll monitor disk space and notify you.

[Sets up periodic check with disk_space tool]
Alert configured! You'll be notified if usage exceeds 90%.
```

### Widget Support (iOS)

Add Trae widget to home screen for quick access:
- **Small Widget**: Quick status check
- **Medium Widget**: Last 3 server commands
- **Large Widget**: Live system metrics

## Terminal Integration

### Shell Alias

Add to `~/.bashrc` or `~/.zshrc`:

```bash
# Trae aliases
alias server-status='trae "Check system status on server1"'
alias server-logs='trae "Show last 50 lines of application log"'
alias deploy-app='trae "Deploy the application to production"'
```

### Pipe Integration

```bash
# Use Trae with command output
ps aux | trae "Analyze these processes"
df -h | trae "Check which directories need cleanup"

# Chain Trae commands
trae "Find large files" | xargs rm
```

## Advanced Workflows

### 1. Automated Backup Workflow

```
User: Run daily backup workflow

Trae: Executing backup workflow...

1. [Checking disk space - disk_space]
2. [Creating database dump - run_background]
3. [Archiving files - create_tar]
4. [Transferring to backup server - copy_file]
5. [Cleaning old backups - remove_file]

Backup completed! 2.3GB archived to backup-server.
```

### 2. Incident Response

```
User: Run security diagnostics

Trae: Running security diagnostics...

1. [Checking active connections - network_stats]
2. [Checking for suspicious processes - process_list]
3. [Checking recent logins - last_command]
4. [Checking failed login attempts - grep_search]

Security Report:
✓ No suspicious connections
✓ All processes are expected
⚠ 15 failed login attempts from 192.168.1.50
Recommendation: Block this IP address
```

### 3. Performance Tuning

```
User: Optimize server performance

Trae: Analyzing and optimizing...

1. [Checking resource usage - memory_usage, disk_space]
2. [Identifying bottlenecks - process_snapshot]
3. [Cleaning temporary files - remove_file]
4. [Updating packages - upgrade_packages]
5. [Restarting services - send_signal]

Optimization complete:
- Freed 1.2GB disk space
- Restarted 2 services
- System is now running optimally
```

## Troubleshooting

### Connection Issues

**Problem**: Trae can't connect to MCP server

```bash
# Check if server is running
curl http://localhost:8000/sse

# Check firewall
sudo ufw status
sudo ufw allow 8000

# Test from external network
# Replace YOUR_IP with your actual IP
curl http://YOUR_IP:8000/sse
```

### Mobile Connection Issues

**Problem**: Can't connect from phone

1. **Check if phone and server are on same network**
2. **Use ngrok for remote access:**
   ```bash
   ngrok http 8000
   # Use the https URL in Trae
   ```

3. **Check server firewall:**
   ```bash
   # Allow from specific subnet
   sudo ufw allow from 192.168.1.0/24 to any port 8000
   ```

### Tool Not Responding

**Problem**: Tool times out or hangs

```bash
# Check server logs
tail -f /var/log/auto-om/server.log

# Verify SSH connection
ssh username@server "echo 'Connection OK'"

# Check server resources
trae "Check system resources on server1"
```

## Security Best Practices

### 1. Use HTTPS in Production

```bash
# Use reverse proxy with nginx
server {
    listen 443 ssl;
    server_name your-domain.com;

    ssl_certificate /path/to/cert.pem;
    ssl_key /path/to/key.pem;

    location /sse {
        proxy_pass http://localhost:8000;
    }
}
```

### 2. Add Authentication

```python
# Add to main.py or use middleware
from functools import wraps

def require_auth(f):
    @wraps(f)
    async def decorated(request, *args, **kwargs):
        auth_header = request.headers.get('Authorization')
        if not auth_header or auth_header != f"Bearer {API_KEY}":
            return Response(status_code=401)
        return await f(request, *args, **kwargs)
    return decorated
```

### 3. Rate Limiting

```bash
# Use nginx for rate limiting
limit_req_zone $binary_remote_addr zone=mcp:10m rate=5r/s;

location /sse {
    limit_req zone=mcp burst=10;
    proxy_pass http://localhost:8000;
}
```

## Quick Reference Cards

### Common Commands

| Task | Voice Command |
|------|--------------|
| System status | "Check server status" |
| View logs | "Show me the error logs" |
| Restart service | "Restart nginx" |
| Check disk space | "How much disk space is left" |
| Install package | "Install vim editor" |
| Kill process | "Kill the stuck python process" |
| Network test | "Ping google.com" |

### Emergency Commands

| Situation | Command |
|-----------|---------|
| Server down | "Diagnose server and restart services" |
| High CPU | "Find what's using high CPU" |
| Disk full | "Clean up temporary files" |
| Network issue | "Test network connectivity" |
| Security alert | "Check for suspicious activity" |

## Integration Examples

### With Cron Jobs

```bash
# Add to crontab
# Daily health check at 9 AM
0 9 * * * trae "Run health check on all servers" > /var/log/health.log 2>&1

# Weekly backup on Sunday at 2 AM
0 2 * * 0 trae "Run backup workflow" > /var/log/backup.log 2>&1
```

### With Monitoring Tools

```bash
# Integrate with existing monitoring
# When alert triggers, use Trae for response
if [ "$ALERT_LEVEL" == "CRITICAL" ]; then
    trae "Emergency response for $ALERT_SERVICE"
fi
```

### With Chat Platforms

```bash
# Slack integration
curl -X POST https://slack.com/api/chat.postMessage \
  -H "Authorization: Bearer $SLACK_TOKEN" \
  -d '{
    "channel": "#ops",
    "text": "Server issue detected. Running diagnostics..."
  }'

trae "Diagnose server and report to Slack"
```

## Next Steps

- Explore [Claude Code Guide](claude-code-guide.md) for desktop development
- Check [Cursor Guide](cursor-guide.md) for IDE integration
- Read [VERSION.md](../VERSION.md) for complete tool documentation

## Support

- Trae Website: https://trae.ai
- Trae Documentation: https://docs.trae.ai
- Mobile App Support: support@trae.ai

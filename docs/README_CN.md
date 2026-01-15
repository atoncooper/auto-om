# auto-om - Linux 自动化运维管理 MCP 服务器

[![Version](https://img.shields.io/badge/version-0.8.0-blue.svg)](https://github.com/atoncooper/auto-om)
[![Python](https://img.shields.io/badge/python-3.11+-green.svg)](https://www.python.org/downloads/)
[![License](https://img.shields.io/badge/license-MIT-orange.svg)](LICENSE)

[English](../README.md) | [简体中文](README_CN.md)

一个全面的 Linux 自动化运维管理模型上下文协议（MCP）服务器。该 MCP 服务器通过 SSH 连接提供了 8 个类别共 88 个工具，用于高效的 Linux 服务器管理。

## 功能特性

### 工具分类（共 88 个工具）

| 类别 | 工具数量 | 状态 |
|----------|-------------|--------|
| 📁 文件与目录管理 | 12 | ✅ 已完成 |
| 📝 文本处理与分析 | 11 | ✅ 已完成 |
| 📊 系统监控 | 11 | ✅ 已完成 |
| ⚙️ 进程管理 | 10 | ✅ 已完成 |
| 👤 用户与权限 | 0 | ⏳ 待开发 |
| 🌐 网络操作 | 14 | ✅ 已完成 |
| 📦 压缩与归档 | 8 | ✅ 已完成 |
| 🔄 软件包管理 | 7 | ✅ 已完成 |

### 核心能力

- **文件操作**：创建、复制、移动、删除文件和目录
- **文本处理**：查看、搜索、转换文本文件，支持正则表达式
- **系统监控**：实时监控 CPU、内存、磁盘、进程状态
- **进程控制**：终止、信号传递和进程优先级管理
- **网络诊断**：Ping、traceroute、DNS、HTTP 测试、端口扫描
- **压缩归档**：创建和提取 tar、zip、gzip、bzip2、xz 格式
- **软件包管理**：安装、卸载、更新软件包（支持 apt、yum、dnf）

## 安装部署

### 前置要求

- Python 3.11 或更高版本
- pip 和 pipenv
- 具有 SSH 访问权限的 Linux 服务器

### 从源码安装

```bash
# 克隆仓库
git clone https://github.com/atoncooper/auto-om.git
cd auto-om

# 使用 pipenv 安装依赖
pipenv install

# 激活虚拟环境
pipenv shell

# 或直接使用 pip 安装
pip install -r requirements.txt
```

### 使用 Docker

```bash
# 构建 Docker 镜像
docker build -t auto-om:latest .

# 或使用 docker-compose
docker-compose up -d
```

## 配置说明

创建 `application.yaml` 配置文件：

```yaml
# 传输模式："stdio" 或 "http"
transport:
  mode: http

# HTTP 设置（http 模式使用）
http:
  host: 0.0.0.0
  port: 8000

# SSH 连接池配置
ssh_pool:
  default_timeout: 30
  max_retries: 3
  connection_timeout: 10
  retry_delay: 5
  max_connections: 10

  # 添加你的 Linux 服务器
  servers:
    - host: "192.168.1.100"
      port: 22
      username: "your_username"
      password: "your_password"
      alias: "server1"
```

**⚠️ 安全警告**：生产环境中请使用环境变量存储敏感信息：

```bash
export SSH_PASSWORD="your_password"
```

然后在 YAML 中引用：
```yaml
servers:
  - host: "192.168.1.100"
    username: "your_username"
    password: "${SSH_PASSWORD}"
```

## 使用指南

### 启动服务器

```bash
# 以 stdio 模式运行（默认，用于 MCP 客户端）
python main.py

# 以 HTTP 模式运行
python main.py --mode http

# 自定义主机和端口
python main.py --mode http --host 127.0.0.1 --port 9000

# 使用自定义配置文件
python main.py --config /path/to/config.yaml
```

### Docker 使用

```bash
# 使用 docker-compose 启动
docker-compose up

# 使用 docker 启动
docker run -p 8000:8000 \
  -v $(pwd)/application.yaml:/app/application.yaml \
  auto-om:latest
```

### 文档目录

完整的 AI 开发工具集成文档：

| 工具 | 文档 | 使用场景 |
|------|---------------|----------|
| **Claude Code** | [Claude Code 集成指南](claude-code-guide.md) | 基于 CLI 的 AI 开发助手 |
| **Cursor** | [Cursor 集成指南](cursor-guide.md) | AI 驱动的代码编辑器 |
| **Trae** | [Trae 集成指南](trae-guide.md) | 移动端/终端 AI 助手 |

### AI 工具快速开始

#### Claude Code（命令行）
```bash
# 安装 Claude Code
npm install -g @anthropic-ai/claude-code

# 在 ~/.config/Claude/claude_desktop_config.json 中配置
# 然后使用：claude-code "检查 server1 的服务器状态"
```

#### Cursor（IDE）
1. 打开 Cursor 设置
2. 导航到 MCP 部分
3. 添加服务器：`http://localhost:8000/sse`
4. 在 Cursor 的 AI 聊天中开始使用工具

#### Trae（移动端）
1. 安装 Trae 应用（iOS/Android）
2. 添加 MCP 服务器：`http://your-server-ip:8000/sse`
3. 使用语音或文本命令进行服务器管理

### 快速启动

使用提供的启动脚本：

```bash
# Linux/macOS
./scripts/start.sh

# Windows
scripts\start.bat
```

## MCP 客户端集成

#### 使用 Postman MCP

1. 安装 Postman MCP 客户端
2. 添加 MCP 服务器：`http://your-server:8000/sse`
3. 工具将自动被发现

#### 使用 Claude Desktop

在 `claude_desktop_config.json` 中添加：

```json
{
  "mcpServers": {
    "auto-om": {
      "command": "python",
      "args": ["/path/to/auto-om/main.py"],
      "env": {
        "PYTHONPATH": "/path/to/auto-om"
      }
    }
  }
}
```

## 工具使用示例

### 文件管理

```json
{
  "host": "server1",
  "path": "/home/user/documents"
}
```

### 系统监控

```json
{
  "host": "server1",
  "human_readable": true
}
```

### 进程控制

```json
{
  "host": "server1",
  "pid": 1234,
  "signal": "TERM"
}
```

### 网络诊断

```json
{
  "host": "server1",
  "destination": "google.com",
  "count": 5
}
```

### 软件包管理

```json
{
  "host": "server1",
  "packages": "nginx",
  "dry_run": true
}
```

## 项目架构

```
auto-om/
├── main.py                 # 程序入口
├── application.yaml        # 配置文件
├── requirements.txt        # Python 依赖
├── Dockerfile             # 容器定义
├── docker-compose.yml     # 多容器编排
├── src/
│   ├── core/              # 核心 MCP 功能
│   │   ├── server.py      # MCP 服务器实现
│   │   └── ssh_client.py  # SSH 连接池
│   └── tools/             # 工具实现
│       ├── file_mgr.py        # 文件管理（12 个工具）
│       ├── text_proc.py        # 文本处理（11 个工具）
│       ├── system_monitor.py   # 系统监控（11 个工具）
│       ├── process_mgr.py      # 进程管理（10 个工具）
│       ├── network_ops.py      # 网络操作（14 个工具）
│       ├── compress_ops.py     # 压缩归档（8 个工具）
│       └── package_mgr.py      # 软件包管理（7 个工具）
├── VERSION.md             # 版本历史
└── README.md              # 项目说明
```

## 安全特性

- **非 root 操作**：所有操作均设计为非 root 用户执行
- **路径验证**：禁止在系统关键目录执行操作
- **命令验证**：危险命令会被阻止
- **试运行模式**：执行破坏性操作前可预览
- **连接池管理**：安全的 SSH 连接管理
- **输出限制**：防止响应过大导致问题

## 支持的 Linux 发行版

- Debian 10+
- Ubuntu 18.04+
- CentOS 7+
- RHEL 7+
- Fedora 30+

## 依赖项

- Python 3.11+
- paramiko 3.5.0（SSH2 协议）
- mcp 1.25.0（模型上下文协议）
- pyyaml 6.0.3（YAML 配置）

## 开发指南

```bash
# 安装开发依赖
pipenv install --dev

# 运行测试（如果有）
pytest tests/

# 格式化代码
black src/

# 类型检查
mypy src/
```

## 版本历史

详细的版本历史请参阅 [VERSION.md](../VERSION.md)。

## 贡献指南

1. Fork 本仓库
2. 创建特性分支
3. 提交你的更改
4. 发起 Pull Request

## 许可证

本项目采用 MIT 许可证 - 详见 [LICENSE](../LICENSE) 文件。

## 获取支持

如有问题和疑问：
- GitHub Issues: https://github.com/atoncooper/auto-om/issues
- 文档：[VERSION.md](../VERSION.md)

## 致谢

- 基于 [MCP Python SDK](https://github.com/anthropics/python-mcp-sdk) 构建
- 灵感来源于常用的 Linux 自动化工具

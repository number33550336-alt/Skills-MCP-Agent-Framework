# MCP Servers 目录

此目录用于存放 MCP (Model Context Protocol) server 项目。

## 🚀 快速开始

### 1. 添加 MCP Server

只需将 MCP server 项目克隆到此目录：

```bash
cd mcp-servers

# 示例：添加 filesystem server
git clone https://github.com/modelcontextprotocol/servers/tree/main/src/filesystem

# 示例：添加 sqlite server
git clone https://github.com/modelcontextprotocol/servers/tree/main/src/sqlite

# 示例：添加其他 MCP server
git clone https://github.com/xxx/your-mcp-server
```

### 2. 自动识别

系统会自动识别以下类型的 MCP servers：

#### ✅ Node.js MCP Servers
- 检测 `package.json`
- 自动使用 `npx` 启动
- 示例：`@modelcontextprotocol/server-filesystem`

#### ✅ Python MCP Servers
- 检测 `pyproject.toml`
- 自动使用 `uvx` 启动
- 示例：`mcp-server-sqlite`

#### ✅ 自定义配置
- 创建 `mcp.config.json` 文件
- 完全自定义启动方式

#### ✅ 可执行文件
- 检测可执行的二进制文件
- 直接运行

### 3. 零配置运行

添加后无需任何配置，直接运行 agent 即可：

```python
from agent.tools.mcp_manager import MCPManager

# 自动发现并连接所有 servers
manager = MCPManager()

# 获取所有工具
tools = manager.get_all_tools()
```

## 📝 自定义配置

如果需要自定义配置，在 server 目录下创建 `mcp.config.json`：

```json
{
  "name": "my-custom-server",
  "type": "stdio",
  "command": "python",
  "args": ["-m", "my_server"],
  "env": {
    "API_KEY": "${API_KEY}",
    "DEBUG": "true"
  },
  "description": "我的自定义 MCP server",
  "enabled": true
}
```

### 配置字段说明

- `name`: Server 名称
- `type`: 传输类型（stdio/http/sse）
- `command`: 启动命令
- `args`: 命令参数（数组）
- `env`: 环境变量（可选）
- `description`: 描述（可选）
- `enabled`: 是否启用（默认 true）

### 环境变量替换

在 `env` 中使用 `${VAR_NAME}` 格式会自动从系统环境变量中读取。

## 🔍 推荐的 MCP Servers

### 官方 Servers

```bash
# 文件系统操作
git clone https://github.com/modelcontextprotocol/servers/tree/main/src/filesystem

# SQLite 数据库
git clone https://github.com/modelcontextprotocol/servers/tree/main/src/sqlite

# Git 操作
git clone https://github.com/modelcontextprotocol/servers/tree/main/src/git

# GitHub 集成
git clone https://github.com/modelcontextprotocol/servers/tree/main/src/github

# Google Drive
git clone https://github.com/modelcontextprotocol/servers/tree/main/src/gdrive

# Slack
git clone https://github.com/modelcontextprotocol/servers/tree/main/src/slack
```

### 社区 Servers

查看更多：[Awesome MCP Servers](https://github.com/punkpeye/awesome-mcp-servers)

## 🛠️ 调试

### 手动扫描

```python
from agent.discovery.mcp_scanner import MCPScanner

scanner = MCPScanner()
servers = scanner.scan()
scanner.save_config(servers)
```

### 查看状态

```python
manager = MCPManager()
status = manager.get_server_status()
print(status)
```

### 热重载

添加新 server 后，无需重启：

```python
manager.reload()
```

## ❓ 常见问题

### Q: Server 未被识别？

**A:** 确保：
1. 项目包含 `package.json` 或 `pyproject.toml`
2. 文件中包含 "mcp" 关键字
3. 或者创建 `mcp.config.json` 文件

### Q: 如何禁用某个 Server？

**A:** 在该 server 目录下创建 `mcp.config.json`：
```json
{
  "enabled": false
}
```

### Q: 如何传递环境变量？

**A:** 在 `mcp.config.json` 中配置：
```json
{
  "env": {
    "API_KEY": "${MY_API_KEY}"
  }
}
```

然后设置系统环境变量 `MY_API_KEY`。

## 📚 更多资源

- [Model Context Protocol 官方文档](https://modelcontextprotocol.io/)
- [MCP Servers 列表](https://github.com/modelcontextprotocol/servers)
- [mcp-use 文档](https://github.com/mcp-use/mcp-use)
